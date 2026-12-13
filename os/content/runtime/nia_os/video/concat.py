"""Optional Concat backend for Content OS's existing, QA-bound edit plans.

Uses the external MCP interface only; no upstream implementation is vendored.
The source contract is pinned to v0.2.12. Native execution is recorded per run.
"""

from fractions import Fraction
import json
import math
from pathlib import Path
import re
import shutil
import time

from .concat_mcp import Client, executable
from .media import digest, probe, verify, write

VERSION = "0.2.12"
SCHEMA = "nia-concat-package/v1"
REQUIRED = {
    "concat_version",
    "project_create",
    "project_get",
    "project_save",
    "project_close",
    "project_open",
    "timeline_read",
    "media_import",
    "clip_add",
    "clip_trim",
    "clips_move",
    "clip_update",
    "clip_transform",
    "track_add",
    "captions_add",
    "export_start",
    "export_wait",
    "export_cancel",
}


def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def number(value, name, minimum=0):
    if type(value) not in (int, float) or not math.isfinite(value) or value < minimum:
        raise ValueError("Invalid " + name)
    return value


def inside(root, relative):
    path = (root / relative).resolve()
    if path == root or root not in path.parents:
        raise ValueError("Package file escapes its directory")
    return path


def media_info(path, kind):
    info = probe(path)
    streams = [
        s for s in info["streams"] if not s.get("disposition", {}).get("attached_pic")
    ]
    if kind not in {"video", "audio", "image"}:
        raise ValueError("Unsupported media kind: " + kind)
    expected = "video" if kind == "image" else kind
    stream = next((s for s in streams if s["codec_type"] == expected), None)
    if stream is None:
        raise ValueError("Media kind does not match the file")
    result = dict(
        duration=5.0 if kind == "image" else float(info["format"]["duration"])
    )
    if kind != "audio":
        sar = stream.get("sample_aspect_ratio", "1:1")
        pixel = Fraction(sar.replace(":", "/")) if sar not in ("0:1", "N/A") else 1
        rotation = next(
            (
                d["rotation"]
                for d in stream.get("side_data_list", [])
                if "rotation" in d
            ),
            int(stream.get("tags", {}).get("rotate", 0)),
        )
        ratio = float(stream["width"] * pixel / stream["height"])
        result["ratio"] = 1 / ratio if rotation % 180 == 90 else ratio
    return result


def transform(placement, size, ratio):
    width, height = size
    fitted_w = min(width, height * ratio)
    fitted_h = fitted_w / ratio
    scaled_w = placement.get("width", fitted_w)
    scale = scaled_w / fitted_w
    scaled_h = fitted_h * scale
    left = placement.get("left", (width - scaled_w) / 2)
    top = placement.get("top", (height - scaled_h) / 2)
    result = dict(
        scale=scale,
        offsetX=(left + scaled_w / 2 - width / 2) / width,
        offsetY=(top + scaled_h / 2 - height / 2) / height,
        rotation=0,
    )
    if (
        not 0.05 <= scale <= 8
        or max(abs(result["offsetX"]), abs(result["offsetY"])) > 3
    ):
        raise ValueError("Framing exceeds Concat's supported transform range")
    return result


def captions(path, duration):
    result = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").strip()):
        lines = block.splitlines()
        if len(lines) < 3 or not lines[0].isdigit():
            raise ValueError("Invalid SRT caption")
        match = re.fullmatch(
            r"(\d+):(\d{2}):(\d{2}),(\d{3}) --> (\d+):(\d{2}):(\d{2}),(\d{3})", lines[1]
        )
        if not match:
            raise ValueError("Invalid SRT timestamp")
        values = list(map(int, match.groups()))
        start, end = [
            values[i] * 3600 + values[i + 1] * 60 + values[i + 2] + values[i + 3] / 1000
            for i in (0, 4)
        ]
        if not 0 <= start < end <= duration + 0.001:
            raise ValueError("Caption exceeds the edit timeline")
        result.append(dict(start=start, end=end, text="\n".join(lines[2:])))
    return result


def prepare(cut, out):
    """Copy verified original media into a portable package; does not run Concat."""
    from .__main__ import chatcut_assets

    cut, out = cut.resolve(), out.resolve()
    plan, qa = read(cut / "plan.json"), read(cut / "qa.json")
    if qa.get("technical_pass") is not True or digest(cut / "plan.json") != qa.get(
        "plan_sha256"
    ):
        raise ValueError("The input edit plan must pass QA and remain unchanged")
    if digest(cut / "preview.mp4") != qa.get("sha256"):
        raise ValueError("The input preview changed since QA")
    if out == cut or cut in out.parents:
        raise ValueError("Keep the Concat package outside the existing cut")
    manifest = chatcut_assets(cut)
    fps, size = plan["fps"], plan["size"]
    if manifest["fps"] != fps or manifest["size"] != size:
        raise ValueError("Handoff canvas does not match the edit plan")
    if (
        type(fps) != int
        or not 1 <= fps <= 120
        or len(size) != 2
        or any(type(x) != int or x < 2 or x % 2 for x in size)
    ):
        raise ValueError("Invalid canvas or frame rate")
    duration = sum(s["frames"] for s in plan["scenes"]) / fps
    prepared, files = [], {}
    sound_index = 0
    for item in manifest["clips"]:
        source = (cut / item["file"]).resolve()
        if digest(source) != item["sha256"]:
            raise ValueError("Source changed since the edit: " + source.name)
        kind = item["type"]
        info = media_info(source, kind)
        start = number(item["fromFrame"], "start frame") / fps
        length = number(item["durationInFrames"], "frames", 1) / fps
        offset = number(item.get("sourceStartFromInSeconds", 0), "source in")
        if start + length > duration + 0.001 or (
            kind != "image" and offset + length > info["duration"] + 0.001
        ):
            raise ValueError("Clip extends beyond source or timeline")
        placement = item.get("placement", {})
        if set(placement) - {
            "width",
            "left",
            "top",
            "decibelAdjustment",
            "audioFadeIn",
            "audioFadeOut",
        }:
            raise ValueError(
                "Unsupported placement; do not silently drop editing properties"
            )
        gain = placement.get("decibelAdjustment", 0)
        if plan.get("mode") == "vlog" and kind == "audio":
            # ChatCut limits its dB floor; Concat accepts the original linear gain.
            gain = plan["sound"][sound_index]["gain_db"]
            sound_index += 1
        number(gain, "gain dB", -96)
        if gain > 24:
            raise ValueError("Gain exceeds the edit contract")
        key = item["sha256"] + source.suffix.lower()
        files[key] = dict(source=source, sha256=item["sha256"])
        patch = dict(muted=bool(item.get("mute", False)), volume=10 ** (gain / 20))
        for field, wire in (("audioFadeIn", "fadeIn"), ("audioFadeOut", "fadeOut")):
            patch[wire] = number(placement.get(field, 0), field)
            if patch[wire] > length / 2:
                raise ValueError("Audio fade exceeds half the clip")
        prepared.append(
            dict(
                file="media/" + key,
                sha256=item["sha256"],
                kind=kind,
                start=start,
                duration=length,
                source_in=offset,
                patch=patch,
                transform=(
                    None
                    if kind == "audio"
                    else transform(placement, size, info["ratio"])
                ),
            )
        )
    if not prepared:
        raise ValueError("No editable clips")
    subs = (
        captions(cut / manifest["caption_file"], duration)
        if manifest.get("caption_file")
        else []
    )
    out.mkdir(parents=True, exist_ok=False)
    (out / "media").mkdir()
    for name, item in files.items():
        target = out / "media" / name
        shutil.copyfile(item["source"], target)
        if digest(target) != item["sha256"]:
            raise ValueError("Source changed while preparing the package")
    shutil.copyfile(cut / "plan.json", out / "plan.json")
    package = dict(
        schema=SCHEMA,
        contract_version=VERSION,
        plan_sha256=digest(out / "plan.json"),
        video=dict(width=size[0], height=size[1], rateNum=fps, rateDen=1),
        duration=duration,
        clips=prepared,
        captions=subs,
        native_execution="not_run",
        editorial_review="pending",
    )
    write(out / "concat.json", package)
    return dict(
        status="prepared",
        package=str(out),
        clips=len(prepared),
        captions=len(subs),
        native_execution="not_run",
    )


def capabilities(client):
    result = client.request("tools/list", {})
    names = {t["name"] for t in result["tools"]}
    while result.get("nextCursor"):
        result = client.request("tools/list", dict(cursor=result["nextCursor"]))
        names.update(t["name"] for t in result["tools"])
    missing = REQUIRED - names
    if missing:
        raise ValueError("Missing Concat tools: " + ", ".join(sorted(missing)))
    version = client.call("concat_version", {})
    if version.get("concat") != VERSION:
        raise ValueError("Concat version differs from the verified contract " + VERSION)
    return dict(version=version, tools=sorted(names))


def doctor(out, binary=None):
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    try:
        with Client(binary, [out], out) as client:
            result = dict(
                status="mcp_ready", **capabilities(client), native_export_verified=False
            )
    except (ValueError, OSError) as error:
        write(
            out / "doctor.json",
            dict(status="blocked", error=str(error), native_export_verified=False),
        )
        raise
    write(out / "doctor.json", result)
    return result


def created(reply):
    value = reply.get("createdId")
    if not isinstance(value, str) or not value:
        raise ValueError("Concat returned no createdId")
    return value


def check_timeline(view, package, bindings):
    """Verify exact source offsets, gain, framing and captions after reopening."""
    project = view["project"]
    timeline = next(
        t for t in project["timelines"] if t["id"] == project["activeTimelineId"]
    )
    for key, value in package["video"].items():
        if timeline["video"][key] != value:
            raise ValueError("Concat changed the canvas or frame rate")
    all_clips = {c["id"]: c for c in timeline["clips"]}
    media = {m["id"]: m for m in project["media"]}
    if len(all_clips) != len(package["clips"]) + len(package["captions"]):
        raise ValueError("Concat timeline contains missing or unexpected clips")
    for expected, ids in zip(package["clips"], bindings):
        clip = all_clips[ids["clip"]]
        if Path(media[ids["media"]]["path"]).resolve() != Path(ids["file"]).resolve():
            raise ValueError("Concat changed the imported source file")
        if (
            clip["mediaId"] != ids["media"]
            or clip["trackId"] != ids["track"]
            or clip["kind"] != expected["kind"]
        ):
            raise ValueError("Concat changed a clip's source, lane or kind")
        wanted = dict(
            start=expected["start"],
            duration=expected["duration"],
            sourceStart=expected["source_in"],
            speed=1,
            **expected["patch"],
            **(expected["transform"] or {})
        )
        defaults = dict(
            muted=False,
            volume=1,
            fadeIn=0,
            fadeOut=0,
            speed=1,
            scale=1,
            offsetX=0,
            offsetY=0,
            rotation=0,
        )
        for key, value in wanted.items():
            actual = clip.get(key, defaults.get(key))
            if isinstance(value, bool):
                equal = actual is value
            else:
                equal = type(actual) in (int, float) and math.isclose(
                    actual, value, abs_tol=0.0001
                )
            if not equal:
                raise ValueError("Concat readback mismatch: " + ids["clip"] + "." + key)
    texts = sorted(
        (c for c in timeline["clips"] if c["kind"] == "text"), key=lambda c: c["start"]
    )
    for actual, expected in zip(
        texts, sorted(package["captions"], key=lambda c: c["start"])
    ):
        if (
            actual["text"]["content"] != expected["text"]
            or abs(actual["start"] - expected["start"]) > 0.0001
            or abs(actual["duration"] - (expected["end"] - expected["start"])) > 0.0001
        ):
            raise ValueError("Concat caption readback mismatch")
    return timeline["id"]


def render(package_dir, out, binary=None, timeout=1200):
    package_dir, out = package_dir.resolve(), out.resolve()
    package = read(package_dir / "concat.json")
    if package.get("schema") != SCHEMA or package.get("contract_version") != VERSION:
        raise ValueError("Unsupported Concat package")
    if digest(package_dir / "plan.json") != package["plan_sha256"]:
        raise ValueError("Packaged plan changed")
    for clip in package["clips"]:
        if digest(inside(package_dir, clip["file"])) != clip["sha256"]:
            raise ValueError("Packaged media changed")
    number(timeout, "export timeout", 1)
    binary = executable(binary)
    out.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(package_dir / "plan.json", out / "plan.json")
    project_path = out / "project"
    receipt = dict(
        status="started",
        backend="concat",
        binary_sha256=digest(binary),
        package_sha256=digest(package_dir / "concat.json"),
        project=str(project_path),
        native_export_verified=False,
        editorial_review="pending",
    )
    write(out / "concat-receipt.json", receipt)
    try:
        with Client(binary, [out, package_dir], out) as client:
            receipt.update(capabilities(client))
            client.call(
                "project_create",
                dict(location=str(out), name="project", video=package["video"]),
            )
            path = dict(path=str(project_path))
            video_track = created(client.call("track_add", dict(**path, bottom=True)))
            media, bindings = {}, []
            for clip in package["clips"]:
                key = clip["file"]
                if key not in media:
                    media[key] = created(
                        client.call(
                            "media_import",
                            dict(**path, file=str(inside(package_dir, key))),
                        )
                    )
                track = (
                    video_track
                    if clip["kind"] != "audio"
                    else created(client.call("track_add", dict(**path, bottom=True)))
                )
                reply = client.call(
                    "clip_add",
                    dict(
                        **path,
                        mediaId=media[key],
                        trackId=track,
                        start=clip["start"],
                        ripple=False
                    ),
                )
                clip_id = created(reply)
                initial = next(
                    c for c in reply["timeline"]["clips"] if c["id"] == clip_id
                )
                # Trim the tail first, then head. A head trim advances start; move
                # it back explicitly. No ripple can shift previously placed clips.
                delta = clip["source_in"] + clip["duration"] - initial["duration"]
                if abs(delta) > 1e-8:
                    client.call(
                        "clip_trim",
                        dict(
                            **path,
                            clipId=clip_id,
                            edge="end",
                            delta=delta,
                            ripple=False
                        ),
                    )
                if clip["source_in"]:
                    client.call(
                        "clip_trim",
                        dict(
                            **path,
                            clipId=clip_id,
                            edge="start",
                            delta=clip["source_in"],
                            ripple=False
                        ),
                    )
                client.call(
                    "clips_move",
                    dict(
                        **path,
                        moves=[dict(clipId=clip_id, start=clip["start"], trackId=track)]
                    ),
                )
                client.call(
                    "clip_update", dict(**path, clipId=clip_id, patch=clip["patch"])
                )
                if clip["transform"]:
                    client.call(
                        "clip_transform",
                        dict(**path, clipId=clip_id, **clip["transform"]),
                    )
                bindings.append(
                    dict(
                        clip=clip_id,
                        media=media[key],
                        track=track,
                        file=str(inside(package_dir, key)),
                    )
                )
            if package["captions"]:
                client.call(
                    "captions_add",
                    dict(**path, captions=package["captions"], offsetY=0.35),
                )
            client.call("project_save", path)
            client.call("project_close", dict(**path, save=False))
            client.call("project_open", path)
            view = client.call("project_get", path)
            write(out / "concat-project-readback.json", view)
            receipt.update(
                timeline=check_timeline(view, package, bindings),
                bindings=bindings,
                saved_and_reopened=True,
                status="project_verified",
            )
            write(out / "concat-receipt.json", receipt)
            job = client.call(
                "export_start",
                dict(
                    **path,
                    output=str(out / "preview.mp4"),
                    codec="h264",
                    crf=20,
                    preset="medium",
                    **package["video"]
                ),
            )["job"]
            receipt.update(status="exporting", export_job=job)
            write(out / "concat-receipt.json", receipt)
            deadline = time.monotonic() + timeout
            try:
                while True:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise ValueError("Concat export timed out")
                    status = client.call(
                        "export_wait",
                        dict(job=job, timeoutSeconds=min(30, max(1, int(remaining)))),
                    )
                    if status["state"] == "done":
                        break
                    if status["state"] != "running":
                        raise ValueError(
                            "Concat export did not finish: " + json.dumps(status)
                        )
            except BaseException:
                try:
                    client.call("export_cancel", dict(job=job))
                except (ValueError, OSError):
                    pass
                raise
            write(out / "concat-export.json", status)
            qa = verify(out / "preview.mp4", read(out / "plan.json"), out)
            qa["plan_sha256"] = digest(out / "plan.json")
            write(out / "qa.json", qa)
            if qa["technical_pass"] is not True:
                raise ValueError("Concat export failed QA; see qa.json")
            receipt.update(
                status="export_verified",
                native_export_verified=True,
                export_sha256=qa["sha256"],
            )
            client.call("project_close", dict(**path, save=False))
        write(out / "concat-receipt.json", receipt)
        (out / "edit-project.md").write_text(
            "# Concat 编辑工程\n\n工程：" + str(project_path) + "\n\n"
            "源素材包：" + str(package_dir) + "（继续编辑时保留 media 目录）\n\n"
            "时间线：" + receipt["timeline"] + "\n\n"
            "成片 preview.mp4；计划 plan.json；技术检查 qa.json；调用与重开证据 concat-*.json。\n"
            "技术检查通过；节奏、取景、字幕字体与个人风格仍待观看评审。\n",
            encoding="utf8",
        )
        return receipt
    except Exception as error:
        receipt.update(status="failed", error=str(error), native_export_verified=False)
        write(out / "concat-receipt.json", receipt)
        raise


def add_commands(sub):
    doctor_parser = sub.add_parser(
        "concat-doctor", help="Check the local desktop MCP contract"
    )
    doctor_parser.add_argument("out", type=Path)
    doctor_parser.add_argument("--binary")
    prepare_parser = sub.add_parser(
        "concat-prepare", help="Package a verified edit for Concat without invoking it"
    )
    prepare_parser.add_argument("cut", type=Path)
    prepare_parser.add_argument("out", type=Path)
    render_parser = sub.add_parser(
        "concat-render", help="Build, reopen, export and QA a new Concat project"
    )
    render_parser.add_argument("package", type=Path)
    render_parser.add_argument("out", type=Path)
    render_parser.add_argument("--binary")
    render_parser.add_argument("--timeout", type=int, default=1200)


def execute(args):
    if args.cmd == "concat-doctor":
        return doctor(args.out, args.binary)
    if args.cmd == "concat-prepare":
        return prepare(args.cut, args.out)
    return render(args.package, args.out, args.binary, args.timeout)

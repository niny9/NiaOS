"""Edit real footage from source-time selects, with an independent sound timeline."""

import csv
from fractions import Fraction
from pathlib import Path
import math
import re
import tempfile

from .media import digest, probe, run, write, verify
from .planner import TARGETS, VLOG_STYLES


def choose_edit(brief, requested, ratings):
    """Select only between cuts that someone assembled from the actual rushes."""
    options = brief.get("vlog_edits", {})
    if not options:
        if requested != "auto" and requested != brief.get("vlog_style"):
            raise ValueError("No such vlog edit in this brief")
        return brief
    if set(options) - set(VLOG_STYLES):
        raise ValueError("Unknown vlog style")
    chosen = (
        max(options, key=lambda style: ratings.get(style, 3))
        if requested == "auto"
        else requested
    )
    if chosen not in options:
        raise ValueError("No such vlog edit in this brief")
    cut = options[chosen]
    return dict(
        brief, shots=cut["shots"], sound=cut.get("sound", []), vlog_style=chosen
    )


def is_reference(name, roles):
    return roles.get(name) == "reference" or re.search(
        r"reference|参考|对标", name, re.I
    )


def source_path(inbox, name, roles):
    path = (inbox / name).resolve()
    try:
        rel = path.relative_to(inbox.resolve())
    except ValueError:
        raise ValueError("Vlog sources must be inside the inbox")
    if (
        is_reference(name, roles)
        or is_reference(rel.as_posix(), roles)
        or not path.is_file()
    ):
        raise ValueError("Missing source or reference-only asset: " + name)
    return path


def inspect_rushes(inbox, folder, brief):
    """Sample actual source frames at known times, before any selects exist."""
    roles = brief.get("roles", {})
    review = []
    for path in sorted(inbox.rglob("*")):
        rel = path.relative_to(inbox)
        if (
            not path.is_file()
            or any(p.startswith(".") for p in rel.parts)
            or path.suffix.lower()
            not in {".mov", ".mp4", ".mkv", ".m4v", ".webm", ".mts", ".avi"}
            or is_reference(rel.as_posix(), roles)
        ):
            continue
        path = source_path(inbox, rel.as_posix(), roles)
        media = probe(path)
        if not any(
            s["codec_type"] == "video"
            and not s.get("disposition", {}).get("attached_pic")
            for s in media["streams"]
        ):
            continue
        duration = float(media["format"]["duration"])
        samples = []
        for fraction in (0, 0.2, 0.4, 0.6, 0.8, 0.95):
            t = round(duration * fraction, 3)
            image = "rush-%03d-%d.jpg" % (len(review), len(samples))
            run(
                "ffmpeg",
                "-v",
                "error",
                "-ss",
                t,
                "-i",
                path,
                "-map",
                "0:v:0",
                "-frames:v",
                1,
                "-vf",
                "scale=384:384:force_original_aspect_ratio=decrease",
                folder / image,
            )
            if (folder / image).is_file():
                samples.append(dict(source_time=t, image=image))
        review.append(dict(file=rel.as_posix(), duration=duration, samples=samples))
    status = "awaiting_selects" if review else "awaiting_footage"
    write(folder / "review.json", dict(status=status, sources=review))
    return dict(status=status, camera_files=len(review), review="review.json")


def source_info(inbox, brief):
    files = {item["file"] for item in brief["shots"] + brief.get("sound", [])}
    sources = {}
    for name in sorted(files):
        credit = brief.get("sources", {}).get(name, {})
        if not credit.get("origin") or not credit.get("permission"):
            raise ValueError("Identify the recording and its usage rights for " + name)
        path = source_path(inbox, name, brief.get("roles", {}))
        data = probe(path)
        streams = {
            s["codec_type"]
            for s in data["streams"]
            if not s.get("disposition", {}).get("attached_pic")
        }
        sources[name] = dict(
            path=str(path),
            sha256=digest(path),
            duration=float(data["format"]["duration"]),
            streams=sorted(streams),
            **{k: credit[k] for k in ("origin", "permission")},
        )
    return sources


def time_value(value, name):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("Invalid time: " + name)
    return value


def plan_vlog(inbox, brief):
    shots = brief.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError(
            "Review the source footage and supply shots with in/out times and editorial intent"
        )
    fps = brief.get("fps", 25)
    size = brief.get("size", [720, 1280])
    if (
        type(fps) != int
        or not 1 <= fps <= 120
        or len(size) != 2
        or any(type(n) != int or n < 2 or n % 2 for n in size)
    ):
        raise ValueError("Invalid raster or fps")
    sources = source_info(inbox, brief)
    scenes = []
    cursor = 0
    for shot in shots:
        name = shot["file"]
        source = sources[name]
        start, end = time_value(shot["in"], "in"), time_value(shot["out"], "out")
        frames = round((end - start) * fps)
        focus = shot.get("focus_x", 0.5)
        if (
            "video" not in source["streams"]
            or frames < 1
            or end > source["duration"] + 0.001
            or not shot.get("reason")
            or not 0 <= focus <= 1
        ):
            raise ValueError("Invalid selected shot: " + name)
        scenes.append(
            dict(
                file=name,
                source_in=start,
                source_out=end,
                frames=frames,
                start_frame=cursor,
                focus_x=focus,
                reason=shot["reason"],
                natural_audio=shot.get("natural_audio", True),
            )
        )
        cursor += frames
    sound = []
    for cue in brief.get("sound", []):
        name = cue["file"]
        start = time_value(cue["in"], "audio source in")
        length = time_value(cue["duration"], "audio duration")
        at = time_value(cue["at"], "audio placement")
        gain = cue.get("gain_db", 0)
        if (
            "audio" not in sources[name]["streams"]
            or not length
            or start + length > sources[name]["duration"] + 0.001
            or at + length > cursor / fps + 0.001
            or not math.isfinite(gain)
            or not -96 <= gain <= 24
        ):
            raise ValueError("Invalid sound cue: " + name)
        sound.append(
            dict(file=name, source_in=start, duration=length, at=at, gain_db=gain)
        )
    channel = brief.get("channel", "xiaohongshu")
    style = brief.get("vlog_style", "vlog")
    if style not in ("vlog", *VLOG_STYLES):
        raise ValueError("Unknown vlog style")
    has_sound = bool(sound) or any(
        s["natural_audio"] and "audio" in sources[s["file"]]["streams"] for s in scenes
    )
    return dict(
        mode="vlog",
        size=size,
        fps=fps,
        sources=sources,
        scenes=scenes,
        sound=sound,
        has_sound=has_sound,
        channel=channel,
        metric=TARGETS[channel],
        selection=style,
        prediction=None,
        references=brief.get("references", []),
        duration=cursor / fps,
    )


def chatcut_manifest(plan, folder):
    """Keep each camera take and sound cue independently editable in ChatCut."""
    width, height = plan["size"]
    fps = plan["fps"]
    sources = plan["sources"]
    ratios = {}
    for name, source in sources.items():
        if digest(source["path"]) != source["sha256"]:
            raise ValueError("Source changed since the edit: " + name)
        if "video" in source["streams"]:
            video = next(
                s
                for s in probe(source["path"])["streams"]
                if s["codec_type"] == "video"
                and not s.get("disposition", {}).get("attached_pic")
            )
            sar = video.get("sample_aspect_ratio", "1:1")
            pixel = Fraction(sar.replace(":", "/")) if sar not in ("N/A", "0:1") else 1
            ratio = video["width"] * pixel / video["height"]
            rotation = next(
                (
                    d["rotation"]
                    for d in video.get("side_data_list", [])
                    if "rotation" in d
                ),
                int(video.get("tags", {}).get("rotate", 0)),
            )
            ratios[name] = float(1 / ratio if rotation % 180 == 90 else ratio)
    clips = []
    for shot in plan["scenes"]:
        name = shot["file"]
        source = sources[name]
        ratio = ratios[name]
        scaled_w = max(width, round(height * ratio))
        scaled_h = max(height, round(width / ratio))
        layout = dict(
            width=scaled_w,
            left=-round((scaled_w - width) * shot["focus_x"]),
            top=-round((scaled_h - height) / 2),
        )
        fade = min(0.025, shot["frames"] / fps / 3)
        clips.append(
            dict(
                type="video",
                file=source["path"],
                sha256=source["sha256"],
                fromFrame=shot["start_frame"],
                durationInFrames=shot["frames"],
                sourceStartFromInSeconds=shot["source_in"],
                mute=not shot["natural_audio"],
                placement=dict(**layout, audioFadeIn=fade, audioFadeOut=fade),
            )
        )
    for i, cue in enumerate(plan["sound"]):
        source = sources[cue["file"]]
        start = round(cue["at"] * fps)
        frames = round((cue["at"] + cue["duration"]) * fps) - start
        if frames < 1:
            raise ValueError("Sound cue is shorter than one editable frame")
        file, sha, offset = source["path"], source["sha256"], cue["source_in"]
        if "video" in source["streams"] or offset + frames / fps > source["duration"]:
            # ChatCut binds the item type to the actual asset type.
            filename = "cue-%03d.wav" % i
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                wav = Path(tmp) / filename
                run(
                    "ffmpeg",
                    "-v",
                    "error",
                    "-ss",
                    offset,
                    "-i",
                    file,
                    "-map",
                    "0:a:0",
                    "-vn",
                    "-af",
                    "apad",
                    "-ar",
                    48000,
                    "-t",
                    frames / fps,
                    wav,
                )
                wav.replace(folder / filename)
            file, sha, offset = filename, digest(folder / filename), 0
        fade = min(0.025, cue["duration"] / 3)
        clips.append(
            dict(
                type="audio",
                file=file,
                sha256=sha,
                fromFrame=start,
                durationInFrames=frames,
                sourceStartFromInSeconds=offset,
                placement=dict(
                    decibelAdjustment=max(-60, cue["gain_db"]),
                    audioFadeIn=fade,
                    audioFadeOut=fade,
                ),
            )
        )
    return dict(fps=fps, size=plan["size"], clips=clips)


def assemble(plan, folder):
    fps = plan["fps"]
    w, h = plan["size"]
    inputs = plan["sources"]
    sound = list(plan["sound"])
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        tmp = Path(temp)
        files = []
        for i, s in enumerate(plan["scenes"]):
            name = s["file"]
            scaled = f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-ow)*{s['focus_x']}:(ih-oh)/2,setsar=1"
            clip = tmp / f"{i}.mp4"
            run(
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-ss",
                s["source_in"],
                "-i",
                inputs[name]["path"],
                "-an",
                "-vf",
                scaled,
                "-frames:v",
                s["frames"],
                "-c:v",
                "libx264",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                clip,
            )
            files.append("file '" + clip.name + "'")
            if "audio" in inputs[name]["streams"] and s["natural_audio"]:
                sound.append(
                    dict(
                        file=name,
                        source_in=s["source_in"],
                        duration=s["frames"] / fps,
                        at=s["start_frame"] / fps,
                        gain_db=0,
                    )
                )
        (tmp / "clips.txt").write_text("\n".join(files) + "\n")
        args = [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-f",
            "concat",
            "-safe",
            "1",
            "-i",
            tmp / "clips.txt",
        ]
        filters = []
        for i, cue in enumerate(sound, 1):
            args += [
                "-ss",
                cue["source_in"],
                "-t",
                cue["duration"],
                "-i",
                inputs[cue["file"]]["path"],
            ]
            fade = min(0.025, cue["duration"] / 3)
            filters.append(
                f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,"
                f"volume={cue['gain_db']}dB,afade=t=in:d={fade},afade=t=out:st={cue['duration']-fade}:d={fade},"
                f"adelay={round(cue['at']*48000)}S:all=1[a{i}]"
            )
        if not sound:
            run(
                *args,
                "-map",
                "0:v:0",
                "-an",
                "-c:v",
                "copy",
                "-movflags",
                "+faststart",
                folder / "preview.mp4",
            )
            return
        labels = "".join(f"[a{i}]" for i in range(1, len(sound) + 1))
        filters.append(
            labels
            + f"amix=inputs={len(sound)}:normalize=0,alimiter=limit=0.94:latency=1,apad[mix]"
        )
        run(
            *args,
            "-filter_complex",
            ";".join(filters),
            "-map",
            "0:v:0",
            "-map",
            "[mix]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-ar",
            48000,
            "-ac",
            2,
            "-b:a",
            "192k",
            "-t",
            plan["duration"],
            "-movflags",
            "+faststart",
            folder / "preview.mp4",
        )


def render(inbox, folder, brief):
    if not brief.get("shots"):
        return inspect_rushes(inbox, folder, brief)
    plan = plan_vlog(inbox, brief)
    write(folder / "plan.json", plan)
    assemble(plan, folder)
    # One LosslessCut CSV per original. All times are on that file's clock.
    selects = folder / "selects"
    selects.mkdir()
    for i, name in enumerate(plan["sources"]):
        rows = [s for s in plan["scenes"] if s["file"] == name]
        if rows:
            with (selects / f"{i:02d}-{Path(name).name}.csv").open(
                "w", newline="", encoding="utf8"
            ) as f:
                csv.writer(f).writerows(
                    (s["source_in"], s["source_out"], s["reason"]) for s in rows
                )
    qa = verify(folder / "preview.mp4", plan, folder)
    qa["plan_sha256"] = digest(folder / "plan.json")
    # Compare edited picture with the timeline independently. Similar-looking
    # continuity cuts may be missed; unexpected cuts are review cues, not failures.
    try:
        from scenedetect import detect, AdaptiveDetector
    except ImportError:
        qa["cut_review"] = {"status": "unavailable", "dependency": "scenedetect"}
    else:
        detected = [
            start.get_frames()
            for start, _ in detect(
                str(folder / "preview.mp4"),
                AdaptiveDetector(min_scene_len=max(1, round(plan["fps"] * 0.2))),
            )
            if start.get_frames()
        ]
        planned = [scene["start_frame"] for scene in plan["scenes"][1:]]
        qa["cut_review"] = {
            "status": "measured",
            "detector": "PySceneDetect AdaptiveDetector",
            "tolerance_frames": 1,
            "planned": planned,
            "detected": detected,
            "unmatched_plan": [
                f for f in planned if not any(abs(f - d) <= 1 for d in detected)
            ],
            "unexpected": [
                d for d in detected if not any(abs(f - d) <= 1 for f in planned)
            ],
        }
    write(folder / "qa.json", qa)
    if not qa["technical_pass"]:
        raise ValueError("Vlog export failed QA; see qa.json")
    return dict(
        duration=qa["duration"],
        shots=len(plan["scenes"]),
        technical_pass=True,
        editorial_review="pending",
    )

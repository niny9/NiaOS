"""Run with python -m nia_os.video or the nia-video console script."""

import argparse
from contextlib import closing
import hashlib
import json
import os
import shutil
from pathlib import Path
import subprocess
import tempfile

from . import feedback
from .media import digest, encode_scene, run, verify, write
from .planner import ask_fable, candidates, model_plan, TARGETS, VARIANTS, VLOG_STYLES


def read(path):
    return json.loads(Path(path).read_text())


def select(plan, mode, db, cohort):
    channel = plan["channel"]
    ratings = feedback.preferences(db, channel)
    history = feedback.report(db, channel, cohort, 24)
    if mode == "fable":
        assessment = model_plan(plan, dict(history=history, owner_preferences=ratings))
        choices = assessment["choices"]
        prediction = assessment["prediction"]
    else:
        assessment, prediction = None, None
        choices = []
        for s in plan["scenes"]:
            default = {
                "action": "walkthrough",
                "explain": "illustrated",
                "evidence": "illustrated",
            }[s["intent"]]
            if mode == "auto":
                strategy = max(
                    s["choices"], key=lambda v: (ratings.get(v, 3), v == default)
                )
            else:
                strategy = mode
            choices.append(strategy)
    for s, strategy in zip(plan["scenes"], choices):
        s.update(s["choices"][strategy], strategy=strategy)
    plan.update(
        selection=choices[0] if len(set(choices)) == 1 else "mixed",
        selector=mode,
        preference_scores=ratings,
        fable=assessment,
        prediction=prediction,
        history_cohort=cohort,
    )
    return plan


def stamp(seconds):
    ms = round(seconds * 1000)
    return "%02d:%02d:%02d,%03d" % (
        ms // 3600000,
        ms // 60000 % 60,
        ms // 1000 % 60,
        ms % 1000,
    )


def produce(a, db):
    inbox, out, cache = a.inbox.resolve(), a.out.resolve(), a.cache.resolve()
    if any(p == inbox or inbox in p.parents for p in (out, cache)):
        raise ValueError("Keep outputs and cache outside the input folder")
    if not inbox.is_dir():
        raise ValueError("Inbox directory missing")
    cache.mkdir(exist_ok=True, parents=True)
    out.mkdir(
        parents=True, exist_ok=False
    )  # Never reuse stale deliverables or overwrite another run.
    brief = read(inbox / "brief.json") if (inbox / "brief.json").is_file() else {}
    if brief.get("mode") == "vlog":
        from .vlog import choose_edit, render

        ratings = feedback.preferences(db, brief.get("channel", "xiaohongshu"))
        requested = a.strategy
        if requested in ("auto", "fable"):
            options = brief.get("vlog_edits", {})
            choices = {
                name: [shot.get("reason", "") for shot in cut.get("shots", [])]
                for name, cut in options.items()
            } or {"current": [shot.get("reason", "") for shot in brief.get("shots", [])]}
            result, receipt = ask_fable(
                'Select an existing edit for the vlog, using the supplied shot reasons and owner ratings. '
                'If choice current has no shots, record that rushes inspection is needed. '
                'Return JSON {"choice":"exact option name","reason":"why"}. Input: '
                + json.dumps({"channel": brief.get("channel"), "choices": choices, "ratings": ratings}, ensure_ascii=False)
            )
            if result.get("choice") not in choices or not isinstance(result.get("reason"), str) or not result["reason"].strip():
                raise ValueError("Fable did not select an existing vlog edit")
            requested = "auto" if result["choice"] == "current" else result["choice"]
            write(out / "fable-selection.json", {"assessment": result, "receipt": receipt})
        return render(inbox, out, choose_edit(brief, requested, ratings))
    if a.strategy in VLOG_STYLES:
        raise ValueError("Vlog styles need a vlog brief and camera footage")
    plan = candidates(inbox, cache)
    write(out / "plan.json", plan)
    if plan["status"] != "ready":
        raise ValueError(plan["status"] + "; see plan.json")
    select(plan, "fable" if a.strategy == "auto" else a.strategy, db, a.cohort)
    write(out / "plan.json", plan)
    paths, adds, captions = [], [], []
    fps = plan["fps"]
    voice = plan["assets"][plan["voice"]]
    separate_voice = any(s["visual"] != plan["voice"] for s in plan["scenes"])
    chatcut_voice = Path(voice["path"])
    if separate_voice:
        # Frame rounding can extend beyond the source's final sample. Use the
        # actual padded audio file for exact host trim validation.
        chatcut_voice = out / "narration.wav"
        length = sum(s["frames"] for s in plan["scenes"]) / fps
        run(
            "ffmpeg",
            "-v",
            "error",
            "-i",
            voice["path"],
            "-vn",
            "-af",
            "apad",
            "-ar",
            48000,
            "-ac",
            2,
            "-t",
            length,
            chatcut_voice,
        )
    for i, s in enumerate(plan["scenes"]):
        visual = plan["assets"][s["visual"]]
        key = [
            voice["sha256"],
            visual["sha256"],
            s["start_frame"],
            s["frames"],
            s["visual_start"],
            plan["size"],
            fps,
            "v1",
        ]
        # HTML can have sibling fonts, styles or images. Re-capture rather than trust an incomplete key.
        cached = cache / (hashlib.sha256(json.dumps(key).encode()).hexdigest() + ".mov")
        clip = out / ("clip-%03d.mov" % i)
        if visual["kind"] == "html" or not cached.exists():
            with tempfile.TemporaryDirectory(dir=cache) as tmp:
                new = Path(tmp) / "clip.mov"
                encode_scene(s, voice["path"], visual, new, plan["size"], fps)
                if visual["kind"] == "html":
                    shutil.copyfile(new, clip)
                else:
                    os.replace(new, cached)
        if not clip.exists():
            shutil.copyfile(cached, clip)
        paths.append("file '%s'" % clip.name)
        captions.append(
            "%d\n%s --> %s\n%s\n"
            % (
                i + 1,
                stamp(s["start_frame"] / fps),
                stamp((s["start_frame"] + s["frames"]) / fps),
                s["text"],
            )
        )
        # Keep camera and still-image originals editable. HTML needs rendered pixels.
        captured = visual["kind"] == "html"
        one_track = voice is visual
        adds.append(
            dict(
                file=clip.name if captured else visual["path"],
                sha256=digest(clip) if captured else visual["sha256"],
                type="video" if captured or visual["kind"] == "video" else "image",
                fromFrame=s["start_frame"],
                durationInFrames=s["frames"],
                sourceStartFromInSeconds=0 if captured else s["visual_start"],
                mute=not one_track,
            )
        )
    if separate_voice:
        for item in adds:
            item["mute"] = True
        adds.append(
            dict(
                file=chatcut_voice.name,
                sha256=digest(chatcut_voice),
                type="audio",
                fromFrame=0,
                durationInFrames=sum(s["frames"] for s in plan["scenes"]),
                sourceStartFromInSeconds=0,
                mute=False,
            )
        )
    (out / "clips.txt").write_text("\n".join(paths) + "\n")
    (out / "captions.srt").write_text("\n".join(captions))
    run(
        "ffmpeg",
        "-v",
        "error",
        "-f",
        "concat",
        "-safe",
        "1",
        "-i",
        out / "clips.txt",
        "-i",
        out / "captions.srt",
        "-map",
        "0:v",
        "-map",
        "0:a",
        "-map",
        "1:s",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-c:s",
        "mov_text",
        "-disposition:s:0",
        "default",
        "-movflags",
        "+faststart",
        out / "preview.mp4",
    )
    qa = verify(out / "preview.mp4", plan, out)
    qa["plan_sha256"] = digest(out / "plan.json")
    write(out / "qa.json", qa)
    write(
        out / "chatcut.json",
        dict(fps=fps, size=plan["size"], clips=adds, caption_file="captions.srt"),
    )
    if not qa["technical_pass"]:
        raise ValueError("Export failed QA; see qa.json")
    return dict(
        technical_pass=True,
        duration=qa["duration"],
        editorial_review=qa["editorial_review"],
    )


def chatcut_assets(out):
    plan_path = out / "plan.json"
    if plan_path.exists():
        plan = read(plan_path)
        if plan.get("mode") == "vlog":
            from .vlog import chatcut_manifest

            if digest(plan_path) != read(out / "qa.json")["plan_sha256"]:
                raise ValueError("Edit plan changed since QA")
            return chatcut_manifest(plan, out)
    return read(out / "chatcut.json")


def chatcut(out, ids, project, timeline):
    manifest = chatcut_assets(out)
    bindings = read(ids)
    adds = []
    for c in manifest["clips"]:
        file = c["file"]
        if digest(out / file) != c["sha256"]:
            raise ValueError("Clip changed since export")
        asset_id = bindings[c["sha256"]]
        if not isinstance(asset_id, str) or not asset_id.strip():
            raise ValueError("Missing registered ChatCut asset")
        kind = c["type"]
        item = dict(
            type=kind,
            assetId=asset_id,
            timelineId=timeline,
            fromFrame=c["fromFrame"],
            durationInFrames=c["durationInFrames"],
        )
        if kind in {"audio", "video"}:
            item["sourceStartFromInSeconds"] = c["sourceStartFromInSeconds"]
            if c.get("mute"):
                item["audioVolume"] = 0
        if "placement" in c:
            item.update(c["placement"])
        elif kind != "audio":
            item["fit"] = "contain"
        adds.append(item)
    key = hashlib.sha256(json.dumps([project, adds]).encode()).hexdigest()
    return dict(projectId=project, adds=adds, idempotencyKey=key)


def main():
    p = argparse.ArgumentParser(description="NIA Video Editing OS")
    p.add_argument("--db", type=Path, default=Path("video-feedback.sqlite3"))
    sub = p.add_subparsers(dest="cmd", required=True)
    make = sub.add_parser("run")
    make.add_argument("inbox", type=Path)
    make.add_argument("out", type=Path)
    make.add_argument("--cache", type=Path, default=Path(".video-cache"))
    make.add_argument(
        "--strategy", choices=["auto", "fable", *VARIANTS, *VLOG_STYLES], default="auto"
    )
    make.add_argument("--cohort", default="unclassified")
    pub = sub.add_parser("register-post")
    pub.add_argument("out", type=Path)
    for k in ["post", "published", "cohort"]:
        pub.add_argument("--" + k, required=True)
    pub.add_argument("--fixture", action="store_true")
    imp = sub.add_parser("import-metrics")
    imp.add_argument("csv", type=Path)
    rep = sub.add_parser("report")
    rep.add_argument("channel", choices=TARGETS)
    rep.add_argument("cohort")
    rep.add_argument("--hours", type=int, default=24)
    rep.add_argument("--fixture", action="store_true")
    pref = sub.add_parser("rate")
    pref.add_argument("channel", choices=TARGETS)
    pref.add_argument("strategy", choices=[*VARIANTS, *VLOG_STYLES])
    pref.add_argument("score", type=int)
    pref.add_argument("--note", default="")
    load_ratings = sub.add_parser("import-ratings")
    load_ratings.add_argument("file", type=Path)
    cc = sub.add_parser("chatcut")
    cc.add_argument("out", type=Path)
    cc.add_argument("ids", type=Path)
    cc.add_argument("project")
    cc.add_argument("timeline")
    assets = sub.add_parser(
        "chatcut-assets", help="List editable camera takes and sound cues"
    )
    assets.add_argument("out", type=Path)
    verify_export = sub.add_parser(
        "check-export", help="QA a final editor export against its edit plan"
    )
    for arg in ("video", "plan", "out"):
        verify_export.add_argument(arg, type=Path)
    upload = sub.add_parser(
        "postiz-upload", help="Upload a QA-verified file via the configured Postiz CLI"
    )
    upload.add_argument("cut", type=Path)
    batch = sub.add_parser(
        "postiz-plan", help="Prepare per-account MCP arguments locally"
    )
    for arg in ("job", "accounts", "discovery", "uploads"):
        batch.add_argument(arg, type=Path)
    status = sub.add_parser(
        "postiz-status", help="Reconcile receipts with postsListTool"
    )
    for arg in ("batch", "receipts", "listing"):
        status.add_argument(arg, type=Path)
    stats = sub.add_parser(
        "postiz-metrics",
        help="Read published posts' analytics via the configured Postiz CLI",
    )
    stats.add_argument("status", type=Path)
    stats.add_argument("--days", type=int, default=7)
    pack = sub.add_parser(
        "maitian-pack", help="Build and locally validate a domestic publishing project"
    )
    for arg in ("job", "accounts", "out", "publisher"):
        pack.add_argument(arg, type=Path)
    receipt = sub.add_parser(
        "maitian-status", help="Bind MaiTian's returned URLs to this episode"
    )
    receipt.add_argument("out", type=Path)
    from . import concat, library

    library.add_commands(sub)
    concat.add_commands(sub)
    a = p.parse_args()
    try:
        if a.cmd.startswith("concat-"):
            print(
                json.dumps(
                    concat.execute(a), ensure_ascii=False, indent=2, allow_nan=False
                )
            )
            return
        if a.cmd.startswith("library-"):
            print(
                json.dumps(
                    library.execute(a), ensure_ascii=False, indent=2, allow_nan=False
                )
            )
            return
        if a.cmd.startswith(("postiz-", "maitian-")) or a.cmd in (
            "check-export",
            "chatcut-assets",
        ):
            from . import maitian, postiz

            if a.cmd == "maitian-pack":
                result = maitian.pack(a.job, a.accounts, a.out, a.publisher)
            elif a.cmd == "maitian-status":
                result = maitian.status(a.out)
            elif a.cmd == "chatcut-assets":
                result = chatcut_assets(a.out)
            elif a.cmd == "postiz-plan":
                result = postiz.prepare(a.job, a.accounts, a.discovery, a.uploads)
            elif a.cmd == "postiz-status":
                result = postiz.reconcile(
                    read(a.batch), read(a.receipts), read(a.listing)
                )
            elif a.cmd == "postiz-metrics":
                result = postiz.analytics(read(a.status), a.days)
            elif a.cmd == "postiz-upload":
                result = postiz.upload(a.cut)
            else:
                a.out.mkdir(parents=True, exist_ok=False)
                shutil.copyfile(a.plan, a.out / "plan.json")
                shutil.copyfile(a.video, a.out / "preview.mp4")
                qa = verify(a.out / "preview.mp4", read(a.out / "plan.json"), a.out)
                qa["plan_sha256"] = digest(a.out / "plan.json")
                write(a.out / "qa.json", qa)
                result = postiz.checked_cut(a.out)
            print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
            return
        with closing(feedback.connect(a.db)) as db:
            if a.cmd == "run":
                result = produce(a, db)
            elif a.cmd == "register-post":
                qa = read(a.out / "qa.json")
                if (
                    digest(a.out / "preview.mp4") != qa["sha256"]
                    or digest(a.out / "plan.json") != qa["plan_sha256"]
                ):
                    raise ValueError("Release changed since QA")
                feedback.release(
                    db,
                    read(a.out / "plan.json"),
                    qa,
                    a.post,
                    a.published,
                    a.cohort,
                    a.fixture,
                )
                result = dict(registered=a.post, fixture=a.fixture)
            elif a.cmd == "import-metrics":
                result = dict(rows=feedback.ingest(db, a.csv))
            elif a.cmd == "report":
                result = feedback.report(db, a.channel, a.cohort, a.hours, a.fixture)
            elif a.cmd == "rate":
                with db:
                    feedback.rate(db, a.channel, a.strategy, a.score, a.note)
                result = feedback.preferences(db, a.channel)
            elif a.cmd == "import-ratings":
                data = read(a.file)
                if data.get("schema") != "nia-edit-ratings/v1" or not data.get(
                    "scores"
                ):
                    raise ValueError("Invalid rating file")
                with db:
                    for name, score in data["scores"].items():
                        if type(score) is not int:
                            raise ValueError("Rating must be an integer")
                        feedback.rate(
                            db, data["channel"], name, score, data.get("note", "")
                        )
                result = feedback.preferences(db, data["channel"])
            else:
                result = chatcut(a.out, a.ids, a.project, a.timeline)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except subprocess.CalledProcessError as e:
        p.exit(1, (e.stderr or b"").decode(errors="replace")[-2200:] + "\n")
    except (ValueError, KeyError, IndexError, OSError, ImportError) as e:
        p.exit(1, str(e) + "\n")


if __name__ == "__main__":
    main()

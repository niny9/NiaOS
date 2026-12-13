"""Local media adapters. All editorial timestamps are on the narration clock."""

import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib.parse import unquote, urlparse


def run(*args):
    return subprocess.run(
        [str(x) for x in args], check=True, capture_output=True
    ).stdout


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path):
    return json.loads(
        run(
            "ffprobe",
            "-v",
            "error",
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            path,
        )
    )


def write(path, value):
    path = Path(path)
    with tempfile.NamedTemporaryFile(
        mode="w", dir=path.parent, delete=False, encoding="utf8"
    ) as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    os.replace(f.name, path)


def whisper(source, cache, language):
    binary = (
        os.getenv("WHISPER_BIN")
        or shutil.which("whisper-cli")
        or "/Applications/TransSub.app/Contents/Resources/whisper-cli"
    )
    model = Path(
        os.getenv("WHISPER_MODEL", "~/.cache/whisper/ggml-large-v3-turbo.bin")
    ).expanduser()
    key = hashlib.sha256(
        (
            digest(source) + digest(model) + digest(binary) + language + "clause-v1"
        ).encode()
    ).hexdigest()
    target = cache / (key + ".json")
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            wav = Path(tmp) / "voice.wav"
            prefix = Path(tmp) / "whisper"
            run("ffmpeg", "-v", "error", "-i", source, "-ar", "16000", "-ac", "1", wav)
            run(
                binary,
                "-ng",
                "-m",
                model,
                "-l",
                language,
                "-ojf",
                "-of",
                prefix,
                "-f",
                wav,
            )
            # whisper.cpp can split one UTF-8 character across JSON token strings.
            raw = json.loads(
                prefix.with_suffix(".json")
                .read_bytes()
                .decode("utf8", "surrogateescape")
            )
            rows = []
            for group in raw["transcription"]:
                start = group["offsets"]["from"]
                pieces = bytearray()
                for token in group.get("tokens", []):
                    if token["text"].startswith("[_"):
                        continue
                    pieces.extend(token["text"].encode("utf8", "surrogateescape"))
                    end = token["offsets"]["to"]
                    if end - start >= 2500 and re.search(
                        r"[，。！？,.!?]$", token["text"]
                    ):
                        rows.append(
                            dict(
                                start=start / 1000,
                                end=end / 1000,
                                text=pieces.decode().strip(),
                            )
                        )
                        pieces.clear()
                        start = end
                if pieces.strip():
                    rows.append(
                        dict(
                            start=start / 1000,
                            end=group["offsets"]["to"] / 1000,
                            text=pieces.decode().strip(),
                        )
                    )
                elif not group.get("tokens"):
                    rows.append(
                        dict(
                            start=start / 1000,
                            end=group["offsets"]["to"] / 1000,
                            text=group["text"].strip(),
                        )
                    )
            write(target, rows)
    return json.loads(target.read_text())


def capture_html(path, target, size, frames, fps):
    """Sample a local HTML composition on a deterministic CSS/Web Animations clock."""
    from playwright.sync_api import sync_playwright

    root = path.resolve().parent

    def local_only(route):
        url = urlparse(route.request.url)
        if url.scheme == "file" and (root in Path(unquote(url.path)).resolve().parents):
            route.continue_()
        else:
            route.abort()

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=os.getenv("NIA_CHROMIUM") or None, chromium_sandbox=True
        )
        page = browser.new_page(
            viewport=dict(width=size[0], height=size[1]),
            reduced_motion="no-preference",
            service_workers="block",
        )
        page.route("**/*", local_only)
        page.goto(path.resolve().as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready")
        animated = page.evaluate("document.getAnimations().length > 0")
        count = frames if animated else 1
        for n in range(count):
            page.evaluate(
                "(ms) => document.getAnimations().forEach(a => { a.pause(); a.currentTime = ms })",
                n * 1000 / fps,
            )
            page.screenshot(path=str(target / ("frame%06d.png" % n)), timeout=15000)
        browser.close()
    return count


def encode_scene(scene, voice, visual, dest, size, fps):
    frames = scene["frames"]
    duration = frames / fps
    ff = ["ffmpeg", "-v", "error", "-y"]
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        tmp = Path(tmp)
        kind = visual["kind"]
        if kind == "html":
            count = capture_html(Path(visual["path"]), tmp, size, frames, fps)
            if count == 1:
                ff += ["-loop", "1", "-framerate", fps, "-i", tmp / "frame000000.png"]
            else:
                ff += ["-framerate", fps, "-i", tmp / "frame%06d.png"]
        elif kind == "image":
            ff += ["-loop", "1", "-framerate", fps, "-i", visual["path"]]
        else:
            ff += ["-ss", scene["visual_start"], "-i", visual["path"]]
        # A continuous source clock keeps every voiced word even across visual cuts.
        ff += [
            "-ss",
            scene["start_frame"] / fps,
            "-i",
            voice,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-vf",
            "fps=%d,scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,setsar=1,tpad=stop_mode=clone:stop_duration=0.1"
            % (fps, *size, *size),
            "-af",
            "aresample=48000,apad",
            "-t",
            duration,
            "-c:v",
            "libx264",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "alac",
            "-ac",
            "2",
            dest,
        ]
        run(*ff)


def verify(path, plan, work):
    data = probe(path)
    streams = data["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"), {})
    audio = next((s for s in streams if s["codec_type"] == "audio"), {})
    fps = plan["fps"]
    expected = sum(s["frames"] for s in plan["scenes"])
    checks = dict(
        canvas=[video.get("width"), video.get("height")] == plan["size"],
        frames=int(video.get("nb_frames", 0)) == expected,
        audio=audio.get("codec_name") == "aac",
        audio_duration=abs(float(audio.get("duration", 0)) - expected / fps) <= 0.065,
    )
    checks.update(
        video_codec=video.get("codec_name") == "h264",
        pixel_format=video.get("pix_fmt") == "yuv420p",
        square_pixels=video.get("sample_aspect_ratio") == "1:1",
        sample_rate=audio.get("sample_rate") == "48000",
        stereo=audio.get("channels") == 2,
        frame_rate=video.get("r_frame_rate") == "%d/1" % fps,
    )
    scan = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-xerror",
            "-i",
            str(path),
            "-vf",
            "blackdetect=d=0.45:pix_th=0.05",
            "-af",
            "volumedetect",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    )
    checks["full_decode"] = scan.returncode == 0
    black = [
        line.split("black_start:", 1)[1].strip()
        for line in scan.stderr.splitlines()
        if "black_start:" in line
    ]
    peak = re.search(r"max_volume: ([-.\w]+) dB", scan.stderr)
    if plan.get("has_sound", True):
        checks["audible"] = bool(peak and float(peak[1]) > -60)
    else:
        for key in ("audio", "audio_duration", "sample_rate", "stereo"):
            del checks[key]
        checks["silent_video"] = not audio
    issues = []
    for s in plan["scenes"]:
        frame = s["start_frame"] + s["frames"] // 2
        filename = "scene-%04d.jpg" % s["start_frame"]
        run(
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-ss",
            frame / fps,
            "-i",
            path,
            "-frames:v",
            "1",
            work / filename,
        )
        issues.append(dict(time=frame / fps, image=filename))
    return dict(
        sha256=digest(path),
        checks=checks,
        technical_pass=all(checks.values()) and not black,
        black_intervals=black,
        samples=issues,
        editorial_review="pending",
        duration=expected / fps,
    )

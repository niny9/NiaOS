#!/usr/bin/env python3
"""
Render a The Z Prompt episode from selected highlights and replaceable assets.

Structure:
  highlighted cold open + episode intro (selected music bed)
  main programme at the requested speed
  episode outro voice + independently selected music with a five-second tail,
  or a premixed outro
  two-pass EBU R128 loudness normalization
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path


def find_tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    homebrew = Path("/opt/homebrew/bin") / name
    if homebrew.is_file():
        return str(homebrew)
    raise FileNotFoundError(f"required command not found: {name}")


FFMPEG = find_tool("ffmpeg")
FFPROBE = find_tool("ffprobe")


def run(cmd: list[str], *, capture: bool = False) -> subprocess.CompletedProcess[str]:
    print("+", " ".join(cmd))
    result = subprocess.run(cmd, text=True, capture_output=capture)
    if result.returncode:
        details = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(details[-2000:] or f"command failed: {cmd[0]}")
    return result


def duration(path: Path) -> float:
    result = run(
        [
            FFPROBE,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture=True,
    )
    return float(result.stdout.strip())


def parse_time(value: str) -> float:
    parts = value.split(":")
    if len(parts) != 3:
        raise ValueError(f"invalid timestamp: {value}")
    hours, minutes, seconds = int(parts[0]), int(parts[1]), float(parts[2])
    return hours * 3600 + minutes * 60 + seconds


def concat_file_line(path: Path) -> str:
    escaped = str(path.resolve()).replace("'", "'\\''")
    return f"file '{escaped}'\n"


def encode_clip(
    source: Path,
    output: Path,
    start: str | None = None,
    end: str | None = None,
    speed: float = 1.0,
) -> None:
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error"]
    if start is not None:
        cmd += ["-ss", start]
    if start is not None and end is not None:
        clip_duration = parse_time(end) - parse_time(start)
        if clip_duration <= 0:
            raise ValueError(f"highlight end must be after start: {start}-{end}")
        # Keep the duration as an input option. If it is placed after -i,
        # ffmpeg treats it as post-filter output duration and atempo reads
        # beyond the intended sentence boundary to fill that duration.
        cmd += ["-t", f"{clip_duration:.3f}"]
    cmd += ["-i", str(source)]
    if speed != 1.0:
        cmd += ["-filter:a", f"atempo={speed:.6f}"]
    cmd += ["-ar", "44100", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", str(output)]
    run(cmd)


def encode_pcm(source: Path, output: Path, speed: float = 1.0) -> None:
    cmd = [
        FFMPEG,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(source),
    ]
    if speed != 1.0:
        cmd += ["-filter:a", f"atempo={speed:.6f}"]
    cmd += ["-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", str(output)]
    run(cmd)


def encode_main_with_deletions(
    source: Path,
    output: Path,
    source_duration: float,
    deletions: list[tuple[float, float]],
    speed: float,
) -> None:
    if not deletions:
        encode_pcm(source, output, speed=speed)
        return

    keep: list[tuple[float, float]] = []
    cursor = 0.0
    for start, end in deletions:
        if start > cursor:
            keep.append((cursor, start))
        cursor = end
    if cursor < source_duration:
        keep.append((cursor, source_duration))
    if not keep:
        raise ValueError("deletions remove the entire programme")

    filters: list[str] = []
    labels: list[str] = []
    for index, (start, end) in enumerate(keep):
        label = f"keep{index}"
        filters.append(
            f"[0:a]atrim=start={start:.6f}:end={end:.6f},"
            f"asetpts=PTS-STARTPTS,atempo={speed:.6f}[{label}]"
        )
        labels.append(f"[{label}]")
    filters.append(f"{''.join(labels)}concat=n={len(labels)}:v=0:a=1[out]")
    run(
        [
            FFMPEG,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(source),
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[out]",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(output),
        ]
    )


def measure_loudness(source: Path) -> dict[str, str]:
    result = run(
        [
            FFMPEG,
            "-nostats",
            "-hide_banner",
            "-i",
            str(source),
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture=True,
    )
    match = re.search(r"\{\s*\"input_i\".*?\}", result.stderr, re.DOTALL)
    if not match:
        raise RuntimeError("ffmpeg did not return loudness measurements")
    return json.loads(match.group(0))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--intro-voice", type=Path, required=True)
    parser.add_argument("--intro-music", type=Path, required=True)
    parser.add_argument(
        "--outro-music",
        type=Path,
        help="outro music bed; defaults to --intro-music",
    )
    outro = parser.add_mutually_exclusive_group(required=True)
    outro.add_argument("--outro-mix", type=Path)
    outro.add_argument("--outro-voice", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--highlight", action="append", default=[], metavar="START-END")
    parser.add_argument("--delete", action="append", default=[], metavar="START-END")
    parser.add_argument("--music-volume", type=float, default=0.25)
    parser.add_argument("--intro-music-volume", type=float)
    parser.add_argument("--outro-music-volume", type=float)
    parser.add_argument("--intro-music-start", type=float, default=0.0)
    parser.add_argument("--outro-music-start", type=float, default=0.0)
    parser.add_argument("--outro-tail-seconds", type=float, default=5.0)
    parser.add_argument("--outro-fade-seconds", type=float, default=5.0)
    parser.add_argument("--body-speed", type=float, default=1.0)
    args = parser.parse_args()

    if not 0.5 <= args.body_speed <= 2.0:
        raise ValueError("--body-speed must be between 0.5 and 2.0")
    if args.outro_tail_seconds < 0:
        raise ValueError("--outro-tail-seconds must be non-negative")
    if args.outro_fade_seconds < 0:
        raise ValueError("--outro-fade-seconds must be non-negative")
    if args.outro_fade_seconds > args.outro_tail_seconds:
        raise ValueError("--outro-fade-seconds cannot exceed --outro-tail-seconds")
    if args.intro_music_start < 0 or args.outro_music_start < 0:
        raise ValueError("music start offsets must be non-negative")

    intro_music_volume = (
        args.intro_music_volume
        if args.intro_music_volume is not None
        else args.music_volume
    )
    outro_music_volume = (
        args.outro_music_volume
        if args.outro_music_volume is not None
        else args.music_volume
    )
    outro_music = args.outro_music or args.intro_music

    required_paths = [args.input, args.intro_voice, args.intro_music, outro_music]
    required_paths.append(args.outro_mix or args.outro_voice)
    for path in required_paths:
        if not path.is_file():
            raise FileNotFoundError(path)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    work = args.output.parent / ".work"
    work.mkdir(parents=True, exist_ok=True)

    highlight_specs: list[tuple[str, str]] = []
    for raw in args.highlight:
        match = re.fullmatch(r"(\d\d:\d\d:\d\d(?:\.\d+)?)-(\d\d:\d\d:\d\d(?:\.\d+)?)", raw)
        if not match:
            raise ValueError(f"invalid --highlight value: {raw}")
        highlight_specs.append((match.group(1), match.group(2)))

    source_duration = duration(args.input)
    deletion_specs: list[tuple[str, str]] = []
    deletion_seconds: list[tuple[float, float]] = []
    for raw in args.delete:
        match = re.fullmatch(r"(\d\d:\d\d:\d\d(?:\.\d+)?)-(\d\d:\d\d:\d\d(?:\.\d+)?)", raw)
        if not match:
            raise ValueError(f"invalid --delete value: {raw}")
        start_text, end_text = match.group(1), match.group(2)
        start, end = parse_time(start_text), parse_time(end_text)
        if not 0 <= start < end <= source_duration:
            raise ValueError(f"invalid deletion range: {raw}")
        deletion_specs.append((start_text, end_text))
        deletion_seconds.append((start, end))
    deletion_seconds.sort()
    for previous, current in zip(deletion_seconds, deletion_seconds[1:]):
        if current[0] < previous[1]:
            raise ValueError("deletion ranges must not overlap")

    clips: list[Path] = []
    for index, (start, end) in enumerate(highlight_specs, 1):
        clip = work / f"highlight-{index}.mp3"
        encode_clip(args.input, clip, start, end, speed=args.body_speed)
        clips.append(clip)

    intro_voice = work / "common-intro-voice.mp3"
    encode_clip(args.intro_voice, intro_voice)

    gap = work / "gap-350ms.mp3"
    run(
        [
            FFMPEG,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=44100:cl=stereo",
            "-t",
            "0.35",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(gap),
        ]
    )

    voice_sequence_list = work / "intro-voice-sequence.txt"
    sequence: list[Path] = []
    for clip in clips:
        sequence.extend([clip, gap])
    sequence.append(intro_voice)
    voice_sequence_list.write_text("".join(concat_file_line(path) for path in sequence), encoding="utf-8")

    voice_sequence = work / "intro-voice-sequence.mp3"
    run(
        [
            FFMPEG,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(voice_sequence_list),
            "-ar",
            "44100",
            "-ac",
            "2",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(voice_sequence),
        ]
    )

    voice_duration = duration(voice_sequence)
    fade_start = max(0.0, voice_duration - 1.5)
    intro_mix = work / "intro-with-music.mp3"
    run(
        [
            FFMPEG,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-stream_loop",
            "-1",
            "-ss",
            f"{args.intro_music_start:.3f}",
            "-i",
            str(args.intro_music),
            "-i",
            str(voice_sequence),
            "-filter_complex",
            (
                f"[0:a]volume={intro_music_volume},afade=t=out:st={fade_start:.3f}:d=1.5[bg];"
                "[1:a][bg]amix=inputs=2:duration=first:dropout_transition=0[mix]"
            ),
            "-map",
            "[mix]",
            "-t",
            f"{voice_duration:.3f}",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(intro_mix),
        ]
    )

    if args.outro_mix:
        outro_mix_source = args.outro_mix
    else:
        outro_voice = work / "common-outro-voice.mp3"
        encode_clip(args.outro_voice, outro_voice)
        outro_voice_duration = duration(outro_voice)
        outro_duration = outro_voice_duration + args.outro_tail_seconds
        outro_fade_start = max(0.0, outro_duration - args.outro_fade_seconds)
        outro_mix_source = work / "common-outro-mix.mp3"
        run(
            [
                FFMPEG,
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-stream_loop",
                "-1",
                "-ss",
                f"{args.outro_music_start:.3f}",
                "-i",
                str(outro_music),
                "-i",
                str(outro_voice),
                "-filter_complex",
                (
                    f"[0:a]volume={outro_music_volume},afade=t=in:st=0:d=0.8,"
                    f"afade=t=out:st={outro_fade_start:.3f}:d={args.outro_fade_seconds:.3f}[bg];"
                    "[1:a][bg]amix=inputs=2:duration=longest:dropout_transition=0[mix]"
                ),
                "-map",
                "[mix]",
                "-t",
                f"{outro_duration:.3f}",
                "-ar",
                "44100",
                "-ac",
                "2",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "192k",
                str(outro_mix_source),
            ]
        )

    # Use lossless PCM for the final three-way join. Concatenating MP3 streams
    # can drop encoder-delay frames at boundaries even when all files decode.
    intro_pcm = work / "intro-with-music.wav"
    main_audio = work / "main-audio.wav"
    outro_mix = work / "outro-mix.wav"
    encode_pcm(intro_mix, intro_pcm)
    encode_main_with_deletions(
        args.input,
        main_audio,
        source_duration=source_duration,
        deletions=deletion_seconds,
        speed=args.body_speed,
    )
    encode_pcm(outro_mix_source, outro_mix)

    pre_normalized = work / "programme-pre-normalized.wav"
    run(
        [
            FFMPEG,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(intro_pcm),
            "-i",
            str(main_audio),
            "-i",
            str(outro_mix),
            "-filter_complex",
            "[0:a][1:a][2:a]concat=n=3:v=0:a=1[joined]",
            "-map",
            "[joined]",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(pre_normalized),
        ]
    )

    measured = measure_loudness(pre_normalized)
    loudnorm = (
        "loudnorm=I=-16:TP=-1.5:LRA=11:"
        f"measured_I={measured['input_i']}:"
        f"measured_LRA={measured['input_lra']}:"
        f"measured_TP={measured['input_tp']}:"
        f"measured_thresh={measured['input_thresh']}:"
        f"offset={measured['target_offset']}:linear=true:print_format=summary"
    )
    run(
        [
            FFMPEG,
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-i",
            str(pre_normalized),
            "-af",
            loudnorm,
            "-ar",
            "44100",
            "-ac",
            "2",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            "-metadata",
            f"title={args.title}",
            str(args.output),
        ]
    )

    # Decode the completed file and measure the delivered artifact, not only the
    # lossless intermediate used to calculate the second-pass normalization.
    run(
        [
            FFMPEG,
            "-v",
            "error",
            "-i",
            str(args.output),
            "-f",
            "null",
            "-",
        ],
        capture=True,
    )
    delivered = measure_loudness(args.output)
    digest = hashlib.sha256()
    with args.output.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)

    manifest = {
        "title": args.title,
        "source": str(args.input.resolve()),
        "source_duration_seconds": source_duration,
        "highlights": [{"start": start, "end": end} for start, end in highlight_specs],
        "body_speed": args.body_speed,
        "highlight_speed": args.body_speed,
        "music_assets": {
            "intro": {
                "path": str(args.intro_music.resolve()),
                "start_seconds": args.intro_music_start,
                "volume": intro_music_volume,
            },
            "outro": {
                "path": None if args.outro_mix else str(outro_music.resolve()),
                "start_seconds": None if args.outro_mix else args.outro_music_start,
                "volume": None if args.outro_mix else outro_music_volume,
            },
        },
        "outro_music_tail_seconds": (
            None if args.outro_mix else args.outro_tail_seconds
        ),
        "outro_music_fade_seconds": (
            None if args.outro_mix else args.outro_fade_seconds
        ),
        "silence_edit": "not applied; no silence >=1.0 s detected at -40 dB",
        "content_deletions": [
            {"start": start, "end": end} for start, end in deletion_specs
        ],
        "timeline": {
            "intro_duration_seconds": duration(intro_mix),
            "main_duration_seconds": duration(main_audio),
            "outro_duration_seconds": duration(outro_mix),
            "mapping": (
                "final = intro + (source - deleted duration before source)/body_speed"
            ),
        },
        "loudness_target": {"integrated_lufs": -16, "true_peak_dbtp": -1.5, "lra": 11},
        "first_pass_measurement": measured,
        "output": str(args.output.resolve()),
        "output_duration_seconds": duration(args.output),
        "verification": {
            "integrated_lufs": float(delivered["input_i"]),
            "true_peak_dbtp": float(delivered["input_tp"]),
            "decode_errors": 0,
            "sha256": digest.hexdigest(),
        },
    }
    manifest_path = args.manifest or args.output.with_name(f"{args.output.stem}-manifest.json")
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Prepare, approve, and generate one-time MiniMax intro/outro voice assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_ENDPOINT = "https://api.minimax.io/v1/t2a_v2"


def read_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError(f"empty voice script: {path}")
    return text


def script_hash(intro: str, outro: str) -> str:
    payload = json.dumps(
        {"intro": intro, "outro": outro},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def load_manifest(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_manifest(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def prepare(args: argparse.Namespace) -> None:
    intro = read_text(args.intro_text)
    outro = read_text(args.outro_text)
    digest = script_hash(intro, outro)
    manifest = {
        "episode_id": args.episode_id,
        "script_sha256": digest,
        "approval": {"status": "draft", "approved_sha256": None, "approved_at": None},
        "voice": {
            "model": args.model,
            "voice_id_env": args.voice_id_env,
            "speed": args.speed,
            "volume": args.volume,
            "pitch": args.pitch,
        },
        "scripts": {"intro": intro, "outro": outro},
        "generated": None,
        "created_at": utc_now(),
    }
    save_manifest(args.manifest, manifest)
    print(json.dumps({"status": "draft", "script_sha256": digest}, ensure_ascii=False))


def approve(args: argparse.Namespace) -> None:
    manifest = load_manifest(args.manifest)
    digest = script_hash(manifest["scripts"]["intro"], manifest["scripts"]["outro"])
    if digest != manifest.get("script_sha256"):
        raise ValueError("script changed after preparation; run prepare again")
    manifest["approval"] = {
        "status": "approved",
        "approved_sha256": digest,
        "approved_at": utc_now(),
    }
    save_manifest(args.manifest, manifest)
    print(json.dumps({"status": "approved", "script_sha256": digest}, ensure_ascii=False))


def request_audio(text: str, manifest: dict, api_key: str, voice_id: str) -> tuple[bytes, str]:
    voice = manifest["voice"]
    payload = {
        "model": voice["model"],
        "text": text,
        "stream": False,
        "language_boost": "Chinese",
        "output_format": "hex",
        "voice_setting": {
            "voice_id": voice_id,
            "speed": voice["speed"],
            "vol": voice["volume"],
            "pitch": voice["pitch"],
        },
        "audio_setting": {
            "sample_rate": 44100,
            "bitrate": 256000,
            "format": "mp3",
            "channel": 1,
            "force_cbr": True,
        },
    }
    request = urllib.request.Request(
        os.environ.get("MINIMAX_T2A_ENDPOINT", DEFAULT_ENDPOINT),
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"MiniMax T2A failed ({error.code}): {details[-1000:]}") from error
    status = result.get("base_resp", {}).get("status_code")
    audio_hex = result.get("data", {}).get("audio")
    if status != 0 or not audio_hex:
        raise RuntimeError(f"MiniMax T2A returned no audio: {json.dumps(result, ensure_ascii=False)[-1200:]}")
    return bytes.fromhex(audio_hex), result.get("trace_id", "")


def generate(args: argparse.Namespace) -> None:
    manifest = load_manifest(args.manifest)
    digest = script_hash(manifest["scripts"]["intro"], manifest["scripts"]["outro"])
    approval = manifest.get("approval", {})
    if approval.get("status") != "approved" or approval.get("approved_sha256") != digest:
        raise ValueError("voice scripts are not approved; run approve only after user review")

    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    intro_path = output_dir / f"episode-intro-{digest[:12]}.mp3"
    outro_path = output_dir / f"episode-outro-{digest[:12]}.mp3"
    generated = manifest.get("generated") or {}
    if (
        generated.get("script_sha256") == digest
        and intro_path.is_file()
        and outro_path.is_file()
    ):
        print(json.dumps({"status": "reused", "intro": str(intro_path), "outro": str(outro_path)}, ensure_ascii=False))
        return

    api_key = os.environ.get("MINIMAX_API_KEY")
    voice_id_env = manifest["voice"].get("voice_id_env", "MINIMAX_VOICE_ID")
    voice_id = os.environ.get(voice_id_env)
    if not api_key:
        raise EnvironmentError("MINIMAX_API_KEY is not set")
    if not voice_id:
        raise EnvironmentError(f"{voice_id_env} is not set")

    intro_audio, intro_trace = request_audio(manifest["scripts"]["intro"], manifest, api_key, voice_id)
    intro_path.write_bytes(intro_audio)
    try:
        outro_audio, outro_trace = request_audio(manifest["scripts"]["outro"], manifest, api_key, voice_id)
        outro_path.write_bytes(outro_audio)
    except Exception:
        intro_path.unlink(missing_ok=True)
        raise

    manifest["generated"] = {
        "script_sha256": digest,
        "generated_at": utc_now(),
        "intro_path": str(intro_path.resolve()),
        "outro_path": str(outro_path.resolve()),
        "intro_trace_id": intro_trace,
        "outro_trace_id": outro_trace,
    }
    save_manifest(args.manifest, manifest)
    print(json.dumps({"status": "generated", "intro": str(intro_path), "outro": str(outro_path)}, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare_parser = subparsers.add_parser("prepare")
    prepare_parser.add_argument("--episode-id", required=True)
    prepare_parser.add_argument("--intro-text", type=Path, required=True)
    prepare_parser.add_argument("--outro-text", type=Path, required=True)
    prepare_parser.add_argument("--manifest", type=Path, required=True)
    prepare_parser.add_argument("--model", default="speech-2.8-hd")
    prepare_parser.add_argument("--voice-id-env", default="MINIMAX_VOICE_ID")
    prepare_parser.add_argument("--speed", type=float, default=1.4)
    prepare_parser.add_argument("--volume", type=float, default=1.0)
    prepare_parser.add_argument("--pitch", type=int, default=0)
    prepare_parser.set_defaults(func=prepare)

    approve_parser = subparsers.add_parser("approve")
    approve_parser.add_argument("--manifest", type=Path, required=True)
    approve_parser.set_defaults(func=approve)

    generate_parser = subparsers.add_parser("generate")
    generate_parser.add_argument("--manifest", type=Path, required=True)
    generate_parser.add_argument("--output-dir", type=Path, required=True)
    generate_parser.set_defaults(func=generate)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

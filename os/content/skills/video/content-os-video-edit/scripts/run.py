#!/usr/bin/env python3
"""Locate the installed Content OS backend and forward its original CLI."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys


def locate_core() -> Path:
    configured = os.environ.get("JIANYING_HEADLESS_ROOT")
    if configured:
        root = Path(configured).expanduser()
        if not root.is_absolute():
            raise ValueError("JIANYING_HEADLESS_ROOT must be absolute")
        candidates = [root]
    else:
        candidates = []
        for parent in Path(__file__).resolve().parents:
            candidates.extend(
                [
                    parent / "integrations/jianying-headless",  # installed Content OS
                    parent
                    / "integrations/content-os/jianying-headless",  # Nia OS source
                ]
            )
    for root in candidates:
        marker = root / "project.json"
        if marker.is_file():
            identity = json.loads(marker.read_text(encoding="utf-8"))
            if (
                identity.get("schema") == "jianying-headless-project/v1"
                and identity.get("id") == "jianying-headless"
            ):
                return root.resolve()
    raise ValueError(
        "Content OS Jianying backend missing; run scripts/content/install_jianying.py or set JIANYING_HEADLESS_ROOT"
    )


def locate_video_entry() -> Path:
    candidates = [
        Path(__file__).resolve().parents[2] / "nia-video-editing-os/scripts/run.py",
        Path.home() / ".codex/skills/nia-video-editing-os/scripts/run.py",
    ]
    for entry in candidates:
        if entry.is_file():
            return entry.resolve()
    raise ValueError(
        "NIA video editing entry missing; install nia-video-editing-os from the Content OS checkout"
    )


def main() -> int:
    args = sys.argv[1:]
    if args and args[0] == "video":
        return subprocess.run(
            [sys.executable, str(locate_video_entry()), *args[1:]]
        ).returncode
    root = locate_core()
    upstream = root / "skills/yichen-jianying-edit"
    args = sys.argv[1:]
    if args == ["paths"]:
        print(
            json.dumps(
                {
                    "core": str(root),
                    "upstream_skill": str(upstream / "SKILL.md"),
                    "sop": str(
                        Path(__file__).resolve().parents[1] / "references/sop.md"
                    ),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    routes = {
        "plan": upstream / "scripts/edit_plan.py",
        "asr": upstream / "scripts/asr_once.py",
        "setup-codec": root / "tools/build_native_codec.py",
    }
    if args and args[0] in routes:
        script = routes[args.pop(0)]
    else:
        script = upstream / "scripts/headless_draft.py"
    env = dict(os.environ, JIANYING_HEADLESS_ROOT=str(root))
    return subprocess.run([sys.executable, str(script), *args], env=env).returncode


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(2)

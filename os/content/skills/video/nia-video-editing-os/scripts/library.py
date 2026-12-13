"""Backward-compatible library search; the main entry supports all library actions."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "runtime"))
from nia_os.video.library import CATALOG, KINDS, search  # retain import users
from nia_os.video.__main__ import main

if __name__ == "__main__":
    sys.argv.insert(1, "library-search")
    main()

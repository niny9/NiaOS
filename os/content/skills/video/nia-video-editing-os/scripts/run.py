"""Run the matching NIA Video Editing OS checkout, also through a symlinked skill."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "runtime"))
from nia_os.video.__main__ import main

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Restore authentic HFE evidence pages locally; does not grant publication rights."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import urllib.request

URL = "https://storage.googleapis.com/deepmind-media/papers/hfe_tech_paper.pdf"
SHA256 = "85e79e40d23a12f8834e6f3e8608cf698388b4a9aa9570a13ce2548ff0623ba5"

def main():
    if not shutil.which("pdftoppm"):
        raise SystemExit("Install Poppler (pdftoppm) before rendering evidence pages.")
    dest=Path(__file__).resolve().parents[1]/"benchmarks/hfe/assets"
    dest.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="nia-hfe-evidence-") as tmp:
        pdf=Path(tmp)/"source.pdf"
        with urllib.request.urlopen(URL,timeout=60) as response:
            content=response.read(50*1024*1024+1)
        if len(content)>50*1024*1024 or hashlib.sha256(content).hexdigest()!=SHA256:
            raise SystemExit("Source changed or exceeded limit; re-audit instead of silently updating.")
        pdf.write_bytes(content)
        for page in [2,7,9,15,18]:
            subprocess.run(["pdftoppm","-f",str(page),"-l",str(page),"-scale-to",("6000" if page==9 else "1800"),
                "-png","-singlefile",str(pdf),str(dest/f"hfe-page-{page:02}")],check=True,timeout=60)
    print("Restored five authentic paper pages. Publication rights remain UNVERIFIED.")

if __name__=="__main__":main()

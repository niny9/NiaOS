"""Push one reviewed Content OS commit on main and verify the actual remote ref."""
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args], cwd=Path(__file__).resolve().parents[3],
                                   text=True).strip()


def main():
    for flag in ([], ["--push"]):
        url = git("remote", "get-url", *flag, "origin")
        if url.removesuffix(".git") not in ("git@github.com:niny9/NiaOS", "https://github.com/niny9/NiaOS"):
            raise SystemExit("Check origin before syncing")
    if git("branch", "--show-current") != "main" or git("status", "--porcelain", "--", "os/content"):
        raise SystemExit("Commit reviewed Content OS changes on main first")
    head = git("rev-parse", "HEAD")

    def remote():
        return git("ls-remote", "--exit-code", "origin", "refs/heads/main").split()[0]

    before = remote()
    if before != head:
        if git("show", "-s", "--format=%P", head) != before:
            raise SystemExit("Review divergence or multiple commits first")
        paths = git("diff", "--no-renames", "--name-only", before, head).splitlines()
        if not paths or any(not path.startswith("os/content/") for path in paths):
            raise SystemExit("Expected an isolated Content OS commit")
        git("push", "origin", head + ":refs/heads/main")
    if remote() != head:
        raise SystemExit("Remote tip changed, verify manually")
    print("https://github.com/niny9/NiaOS/commit/" + head)


if __name__ == "__main__":
    main()

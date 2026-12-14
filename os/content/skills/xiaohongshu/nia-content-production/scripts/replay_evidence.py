"""Offline demonstrations. Neither example measures a deployed model."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from decision_cost import matrix, compare


def cost_case():
    true = [1] * 10 + [0] * 90
    a = matrix(true, [0] * 100)
    b = matrix(true, [1] * 20 + [0] * 80)
    return dict(scope="synthetic", a=a, b=b, expensive_miss=compare(a, b, 10, 1),
                expensive_false_alarm=compare(a, b, 1, 10))


def handoff_case():
    """Rebuild a tiny local project with/without its newly tracked rule."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        # Discard any inherited repository, index and object store overrides.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)

        def git(*args):
            return subprocess.check_output(["git", "-c", "core.hooksPath=/dev/null",
                "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                "-c", "commit.gpgSign=false", *args], cwd=path, env=env)

        git("init", "-q")
        (path/"app.py").write_text("print(0)\n")
        git("add", "app.py")
        git("commit", "-qm", "baseline")
        (path/"app.py").write_text("from rules import limit\nprint(limit)\n")
        (path/"rules.py").write_text("limit = 7\n")

        def test(name, patch):
            fresh = path/name
            fresh.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=fresh, env=env, check=True)
            (fresh/"app.py").write_bytes(git("show", "HEAD:app.py"))
            subprocess.run(["git", "apply", "-"], input=patch, cwd=fresh, env=env, check=True)
            run = subprocess.run([sys.executable, "-E", "-s", "-S", "-B", "app.py"],
                                 capture_output=True, cwd=fresh)
            return dict(exit=run.returncode, output=run.stdout.decode().strip(),
                        missing=b"No module named 'rules'" in run.stderr,
                        patch_sha256=hashlib.sha256(patch).hexdigest())

        first = test("first", git("diff", "--", "app.py", "rules.py"))
        git("add", "app.py", "rules.py")
        second = test("second", git("diff", "--cached", "--", "app.py", "rules.py"))
        if not (first["missing"] and first["exit"] and second["exit"] == 0 and second["output"] == "7"):
            raise RuntimeError("Unexpected handoff replay")
        return dict(scope="local_fixture_no_agent_comparison", first=first, second=second)


if __name__ == "__main__":
    print(json.dumps(dict(cost=cost_case(), handoff=handoff_case()), indent=2))

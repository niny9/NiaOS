"""Export one validated episode to the MaiTian desktop publisher's project format."""

from pathlib import Path
import shutil
import subprocess
import tempfile

from .feedback import instant
from .media import digest, probe, write
from .postiz import checked_cut, read

# The domestic adapters pause on the platform upload page for the account owner.
FIELDS = {
    "xhs": {"title", "body", "topics"},
    "bilibili": {"title", "desc", "tags"},
    "douyin": {"title", "body", "topics"},
    "channels": {"shortTitle", "body", "topics"},
}
COVERS = {"3x4": "cover-3x4.png", "4x3": "cover-4x3.png", "16x9": "cover-16x9.jpg"}


def pack(job_path, accounts_path, out, publisher):
    job, accounts = read(job_path), read(accounts_path)
    folder = (job_path.parent / job["cut"]).resolve()
    cut = checked_cut(folder)
    if (
        job["line"] != cut["line"]
        or not job["cohort"].strip()
        or not job["name"].strip()
    ):
        raise ValueError("Match the cut to its audience, series and episode title")
    if out.exists():
        raise ValueError("Choose an unused episode directory")
    validator = publisher / "tools" / "validate.mjs"
    if not validator.is_file():
        raise ValueError(
            "Provide the MaiTian publisher checkout containing tools/validate.mjs"
        )
    platforms, bindings = {}, {}
    for target in job["targets"]:
        account = target["account"]
        profile = accounts[account]
        platform = profile["platform"]
        if profile.get("route") != "maitian" or profile["line"] != cut["line"]:
            raise ValueError("Wrong publisher or audience for " + account)
        if platform not in FIELDS or platform in platforms:
            raise ValueError("Select one domestic account per platform in this episode")
        w, h = cut["size"]
        a, b = profile["ratio"]
        if min(a, b) <= 0 or w * b != h * a:
            raise ValueError("Prepare a separate cut for " + account)
        fields = target["fields"]
        if set(fields) - FIELDS[platform]:
            raise ValueError("Unknown copy field for " + platform)
        platforms[platform] = dict(fields, covers=target.get("covers", []))
        bindings[platform] = account
    if not platforms:
        raise ValueError("Select destinations")
    if set(job.get("covers", {})) - set(COVERS):
        raise ValueError("Unknown cover format")
    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / out.name
        stage.mkdir()
        shutil.copyfile(folder / "preview.mp4", stage / "成片.mp4")
        if digest(stage / "成片.mp4") != cut["sha256"]:
            raise ValueError("Media changed during packaging")
        covers = {}
        for ratio, file in job.get("covers", {}).items():
            (stage / "封面").mkdir(exist_ok=True)
            covers[ratio] = "封面/" + COVERS[ratio]
            shutil.copyfile(job_path.parent / file, stage / covers[ratio])
            stream = probe(stage / covers[ratio])["streams"][0]
            w, h = map(int, ratio.split("x"))
            codec = "mjpeg" if COVERS[ratio].endswith(".jpg") else "png"
            if (
                stream.get("codec_name") != codec
                or stream["width"] * h != stream["height"] * w
            ):
                raise ValueError(
                    "Check the cover file format and aspect ratio: " + ratio
                )
        bundle = dict(
            version=1,
            id=out.name,
            name=job["name"],
            video="成片.mp4",
            durationSec=round(cut["duration"]),
            covers=covers,
            platforms=platforms,
        )
        if job.get("schedule"):
            bundle["schedule"] = instant(job["schedule"])
        write(stage / "publish.json", bundle)
        ledger = dict(
            cut,
            episode=out.name,
            name=job["name"],
            cohort=job["cohort"],
            accounts=bindings,
            bundle_sha256=digest(stage / "publish.json"),
        )
        write(stage / "nia-release.json", ledger)
        result = subprocess.run(
            ["node", str(validator.resolve()), str(stage)],
            text=True,
            capture_output=True,
        )
        if result.returncode:
            raise ValueError(result.stdout + result.stderr)
        stage.rename(out)
    return dict(
        status="validated_local_project",
        project=str(out),
        validator=result.stdout.strip(),
        **ledger
    )


def status(folder):
    binding = read(folder / "nia-release.json")
    if digest(folder / "成片.mp4") != binding["sha256"]:
        raise ValueError("Packaged cut changed")
    if (
        binding.get("bundle_sha256")
        and digest(folder / "publish.json") != binding["bundle_sha256"]
    ):
        raise ValueError("Publishing destinations or copy changed since packaging")
    receipts = read(folder / "发布记录.json")
    posts = []
    for platform, account in binding["accounts"].items():
        entry = receipts["platforms"].get(platform, {})
        posts.append(
            dict(
                platform=platform,
                account=account,
                state=entry.get("state", "待回执"),
                url=entry.get("url") or None,
                detail=entry.get("detail"),
            )
        )
    return dict(**binding, posts=posts, receipt_updated=receipts.get("updatedAt"))

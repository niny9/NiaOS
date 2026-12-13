"""Prepare per-account MCP calls and attribute Postiz results to the released edit."""

from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import subprocess
from urllib.parse import urlsplit

from .feedback import instant
from .media import digest


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def tool_output(value):
    return value.get("output", value) if isinstance(value, dict) else value


def checked_cut(folder):
    plan = read(folder / "plan.json")
    qa = read(folder / "qa.json")
    if (
        qa["technical_pass"] is not True
        or digest(folder / "preview.mp4") != qa["sha256"]
        or digest(folder / "plan.json") != qa["plan_sha256"]
    ):
        raise ValueError("Cut or edit plan differs from the passing QA: " + str(folder))
    if plan.get("mode") == "vlog":
        line = "vlog"
    elif plan.get("status") == "ready" and plan.get("voice") and plan.get("scenes"):
        line = "ai"
    else:
        raise ValueError("Unknown edit plan")
    return dict(
        line=line,
        size=plan["size"],
        sha256=qa["sha256"],
        style=plan["selection"],
        duration=qa["duration"],
        editorial_review=qa.get("editorial_review", "pending"),
    )


def cli_json(*args):
    result = subprocess.run(
        ["postiz", *args], check=True, capture_output=True, timeout=300
    )
    return json.loads(result.stdout)


def media_url(record):
    path = record["path"]
    url = urlsplit(path)
    if not record.get("id") or url.scheme not in ("http", "https") or not url.hostname:
        raise ValueError("Postiz upload needs a media ID and hosted URL")
    return path


def upload(folder):
    cut = checked_cut(folder)
    output = cli_json("upload", str((folder / "preview.mp4").resolve()))
    media_url(output)
    if digest(folder / "preview.mp4") != cut["sha256"]:
        raise ValueError("Cut changed during upload")
    return {cut["sha256"]: {"id": output["id"], "path": output["path"]}}


def prepare(job_path, account_path, discovery_path, uploads_path):
    from jsonschema import ValidationError, validate
    from jsonschema.exceptions import SchemaError

    job = read(job_path)
    accounts, discovery, uploads = map(
        read, (account_path, discovery_path, uploads_path)
    )
    line, cohort = job["line"], job["cohort"].strip()
    if line not in ("ai", "vlog") or not cohort or not job["targets"]:
        raise ValueError(
            "Provide a content line, topic cohort and destination accounts"
        )
    connected = {
        row["id"]: row
        for row in tool_output(discovery["integrations"])
        if not row.get("disabled")
    }
    rows, social, missing, cuts = [], [], [], {}
    seen = set()
    for target in job["targets"]:
        account = target["account"]
        if account in seen:
            raise ValueError("Duplicate destination: " + account)
        seen.add(account)
        profile = accounts[account]
        if profile.get("route", "postiz") != "postiz":
            raise ValueError("Account uses a different publisher: " + account)
        folder = (job_path.parent / target["cut"]).resolve()
        if folder not in cuts:
            cuts[folder] = checked_cut(folder)
        cut = cuts[folder]
        if line != cut["line"] or line != profile["line"]:
            raise ValueError("Content line mismatch for " + account)
        w, h = cut["size"]
        a, b = profile["ratio"]
        if min(a, b) <= 0 or w * b != h * a:
            raise ValueError("Export a reframed cut for " + account)
        platform = profile["platform"]
        copy = target["copy"].strip()
        if not copy:
            raise ValueError("Empty copy for " + account)
        row = dict(cut, account=account, platform=platform, cohort=cohort)
        rows.append(row)
        if account not in connected:
            missing.append(dict(account=account, need="connected account"))
            continue
        if connected[account]["platform"] != platform:
            raise ValueError("Account platform changed: " + account)
        config = discovery["schemas"].get(account)
        if not config or cut["sha256"] not in uploads:
            if not config:
                missing.append(dict(account=account, need="integrationSchema"))
            if cut["sha256"] not in uploads:
                missing.append(dict(account=account, need="uploaded cut"))
            continue
        if config["platform"] != platform or type(config["isPremium"]) is not bool:
            raise ValueError("Mismatched schema request for " + account)
        schema, settings = tool_output(config["result"]), target["settings"]
        fields = schema["settings"]
        if fields == "No additional settings required":
            fields = {"type": "object", "maxProperties": 0}
        try:
            validate(settings, fields)
        except (SchemaError, ValidationError) as exc:
            raise ValueError(
                "Invalid provider settings for %s: %s" % (account, exc.message)
            ) from exc
        if not isinstance(settings, dict) or len(copy) > schema["maxLength"]:
            raise ValueError("Check settings or shorten copy for " + account)
        mode = job.get("type", "draft")
        if mode not in ("draft", "schedule", "now"):
            raise ValueError("Unknown Postiz delivery type")
        date = (
            datetime.now(timezone.utc).isoformat()
            if mode == "now"
            else instant(target["date"])
        )
        date = date.replace("+00:00", "Z")
        content = "".join("<p>" + escape(part) + "</p>" for part in copy.splitlines())
        attachment = media_url(uploads[cut["sha256"]])
        if "cover_ms" in target:
            ms = target["cover_ms"]
            if type(ms) != int or not 0 <= ms < cut["duration"] * 1000:
                raise ValueError("Cover frame is outside the cut")
            attachment = dict(path=attachment, thumbnailTimestamp=ms)
        social.append(
            dict(
                integrationId=account,
                isPremium=config["isPremium"],
                date=date,
                type=mode,
                shortLink=False,
                postsAndComments=[dict(content=content, attachments=[attachment])],
                settings=[dict(key=k, value=v) for k, v in settings.items()],
            )
        )
    return dict(
        status="pending" if missing else "prepared",
        cuts=rows,
        missing=missing,
        arguments=None if missing else {"socialPost": social},
    )


def reconcile(batch, receipts, listing):
    if batch.get("status") != "prepared":
        raise ValueError("Provide the prepared batch that was submitted")
    receipts, listing = tool_output(receipts), tool_output(listing)
    if not isinstance(receipts, list):
        raise ValueError("Individual Postiz receipts needed to reconcile this batch")
    receipt_ids = [r["postId"] for r in receipts]
    if len(set(receipt_ids)) != len(receipt_ids):
        raise ValueError("Duplicate post ID in receipts")
    index = {entry["id"]: entry for entry in listing["posts"]}
    cuts = {c["account"]: c for c in batch["cuts"]}
    copy = {
        s["integrationId"]: s["postsAndComments"][0]["content"]
        for s in batch["arguments"]["socialPost"]
    }
    result = {}
    unresolved = []
    for post_id in receipt_ids:
        post = index.get(post_id)
        if not post:
            unresolved.append(post_id)
            continue
        account = post["integrationId"]
        if (
            account not in cuts
            or post["platform"] != cuts[account]["platform"]
            or account in result
            or post["content"] != copy[account]
        ):
            raise ValueError("Receipts do not match the submitted batch")
        result[account] = dict(
            **cuts[account],
            post_id=post_id,
            state=post["state"],
            provider_error=post.get("error")
        )
    return dict(
        posts=list(result.values()),
        unresolved_receipts=unresolved,
        unconfirmed_accounts=sorted(set(cuts) - set(result)),
    )


def analytics(status, days):
    if days < 1:
        raise ValueError("Observation period must be positive")
    snapshots = []
    for post in status["posts"]:
        if post["state"] != "PUBLISHED":
            continue
        try:
            metrics = cli_json("analytics:post", post["post_id"], "-d", str(days))
            if not isinstance(metrics, list) or any(
                not isinstance(m, dict)
                or "label" not in m
                or not isinstance(m.get("data"), list)
                for m in metrics
            ):
                raise ValueError("Unexpected analytics format")
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            snapshots.append(
                dict(**post, status="unavailable", reason=type(exc).__name__)
            )
            continue
        snapshots.append(
            dict(
                **post,
                days=days,
                observed_at=datetime.now(timezone.utc).isoformat(),
                status="observed" if metrics else "empty",
                metrics=metrics
            )
        )
    return dict(snapshots=snapshots)

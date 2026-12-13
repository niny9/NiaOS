"""Track the exact released cut and dated channel exports. Counts stay attributable."""

import csv
from datetime import datetime
import sqlite3

from .planner import TARGETS, VARIANTS, VLOG_STYLES

# Numerator / denominator definitions are explicit across incompatible exports.
COUNTS = {
    "instagram": ("saved_count", "total_views_count"),
    "xiaohongshu": ("saves", "views"),
    "douyin": ("completions", "views"),
    "bilibili": ("completions", "views"),
    "x": ("link_clicks", "impressions"),
}


def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(
        """
      CREATE TABLE IF NOT EXISTS release (
        channel TEXT, post TEXT, sha TEXT, published TEXT, strategy TEXT,
        cohort TEXT, prediction REAL, fixture INTEGER, PRIMARY KEY(channel,post));
      CREATE TABLE IF NOT EXISTS snapshot (
        channel TEXT, post TEXT, observed TEXT, numerator INTEGER, denominator INTEGER,
        PRIMARY KEY(channel,post,observed), FOREIGN KEY(channel,post) REFERENCES release);
      CREATE TABLE IF NOT EXISTS preference (
        channel TEXT, strategy TEXT, score INTEGER, note TEXT, PRIMARY KEY(channel,strategy));
    """
    )
    return db


def instant(text):
    from datetime import timezone

    t = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("Timestamp needs a time zone")
    return t.astimezone(timezone.utc).isoformat()


def release(db, plan, qa, post, published, cohort, fixture):
    if not qa["technical_pass"] or not post.strip() or not cohort.strip():
        raise ValueError(
            "Need a passing cut, actual channel post ID and comparable content cohort"
        )
    row = (
        plan["channel"],
        post,
        qa["sha256"],
        instant(published),
        plan["selection"],
        cohort,
        plan["prediction"],
        int(fixture),
    )
    with db:
        existing = db.execute(
            "SELECT * FROM release WHERE channel=? AND post=?", row[:2]
        ).fetchone()
        if existing and tuple(existing) != row:
            raise ValueError("Post already bound to another release")
        db.execute("INSERT OR IGNORE INTO release VALUES (?,?,?,?,?,?,?,?)", row)


def ingest(db, path):
    with path.open(encoding="utf-8-sig", newline="") as f, db:
        count = 0
        for r in csv.DictReader(f):
            channel, post, observed = (
                r["channel"],
                r["post_id"],
                instant(r["observed_at"]),
            )
            binding = db.execute(
                "SELECT published FROM release WHERE channel=? AND post=?",
                (channel, post),
            ).fetchone()
            if not binding or observed < binding["published"]:
                raise ValueError(
                    "Unregistered post or observation before publication: " + post
                )
            keys = COUNTS[channel]
            n, d = (int(r[k]) for k in keys)
            if min(n, d) < 0 or (channel != "x" and n > d):
                raise ValueError("Invalid counters")
            # Corrections to the same dated export replace just that observation.
            db.execute(
                "INSERT OR REPLACE INTO snapshot VALUES (?,?,?,?,?)",
                (channel, post, observed, n, d),
            )
            count += 1
    return count


def report(db, channel, cohort, hours, fixture=False):
    if hours <= 0:
        raise ValueError("Observation horizon must be positive")
    rows = db.execute(
        """SELECT * FROM release JOIN snapshot USING(channel,post)
      WHERE channel=? AND cohort=? AND fixture=? ORDER BY observed""",
        (channel, cohort, int(fixture)),
    )
    latest = {}
    for row in rows:
        age = (
            datetime.fromisoformat(row["observed"])
            - datetime.fromisoformat(row["published"])
        ).total_seconds() / 3600
        if hours - 1 <= age <= hours + 1:
            latest[row["post"]] = row
    output = []
    for post, row in latest.items():
        rate = row["numerator"] / row["denominator"] if row["denominator"] else None
        error = (
            rate - row["prediction"]
            if rate is not None and row["prediction"] is not None
            else None
        )
        output.append(
            dict(
                post=post,
                sha256=row["sha"],
                strategy=row["strategy"],
                n=row["numerator"],
                d=row["denominator"],
                rate=rate,
                prediction=row["prediction"],
                error=error,
                observed=row["observed"],
            )
        )
    return dict(
        channel=channel,
        metric=TARGETS[channel],
        cohort=cohort,
        hours=hours,
        fixture=fixture,
        observations=output,
        interpretation="observational; no automatic causal reweighting",
    )


def rate(db, channel, strategy, score, note):
    if (
        channel not in TARGETS
        or strategy not in (*VARIANTS, *VLOG_STYLES)
        or not 1 <= score <= 5
    ):
        raise ValueError(
            "Preference requires a supported channel, strategy and 1–5 score"
        )
    db.execute(
        "INSERT OR REPLACE INTO preference VALUES (?,?,?,?)",
        (channel, strategy, score, note),
    )


def preferences(db, channel):
    return {
        r["strategy"]: r["score"]
        for r in db.execute("SELECT * FROM preference WHERE channel=?", (channel,))
    }

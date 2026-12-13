"""Verified local media, evidence-only references, and explicit owner ratings."""

from contextlib import closing
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import sqlite3
import tempfile
from urllib.parse import quote, urlparse

from .media import digest, probe, run, write

CATALOG = (
    Path(__file__).resolve().parents[3]
    / "skills/video/nia-video-editing-os/references/library.json"
)
KINDS = (
    "reference",
    "recipe",
    "footage",
    "audio",
    "example",
    "template",
    "editor-resource",
)


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf8"))
    if data.get("schema") != "nia-edit-library/v1":
        raise ValueError("Unknown library schema")
    ids = [x["id"] for x in data["entries"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate library IDs")
    return data


def fingerprint(item):
    # A rating is for this exact content, not a future replacement with the same ID.
    fields = {
        k: item.get(k)
        for k in (
            "id",
            "title",
            "sha256",
            "source",
            "line",
            "scenes",
            "opening",
            "middle",
            "ending",
        )
    }
    return hashlib.sha256(
        json.dumps(fields, ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()


def local_path(item, workspace):
    if not item.get("local_file"):
        raise ValueError("missing_local_file")
    root = Path(workspace).resolve()
    path = (root / item["local_file"]).resolve()
    if root not in path.parents:
        raise ValueError("outside_workspace")
    if not path.is_file():
        raise ValueError("missing_local_file")
    if not item.get("sha256") or digest(path) != item["sha256"]:
        raise ValueError("file_changed")
    return path


def usable_file(item, workspace):
    if item["kind"] not in ("footage", "audio") or item.get("reuse") not in (
        "licensed",
        "original",
        "authorized",
    ):
        raise ValueError("not_reusable_media")
    if not item.get("permission") or not item.get("source"):
        raise ValueError("missing_provenance")
    return local_path(item, workspace)


def search(
    catalog,
    workspace,
    query="",
    scene=None,
    kind=None,
    line=None,
    usable=False,
    ratings=None,
):
    matches, unavailable = [], []
    for item in catalog["entries"]:
        if scene and scene not in item["scenes"]:
            continue
        if kind and item["kind"] != kind:
            continue
        if line and item["line"] not in (line, "both"):
            continue
        if query.casefold() not in json.dumps(item, ensure_ascii=False).casefold():
            continue
        if usable and (
            item["kind"] not in ("footage", "audio")
            or item.get("reuse") not in ("licensed", "original", "authorized")
        ):
            continue
        result = dict(item)
        if usable or item.get("local_file"):
            try:
                path = (
                    usable_file(item, workspace)
                    if usable
                    else local_path(item, workspace)
                )
                result.update(available=True, verified_file=str(path))
            except ValueError as exc:
                result.update(available=False, unavailable_reason=str(exc))
                if usable:
                    unavailable.append(dict(id=item["id"], reason=str(exc)))
                    continue
        rating = (
            (ratings or {}).get((item["id"], line, scene)) if line and scene else None
        )
        result["owner_rating"] = (
            rating["score"]
            if rating and rating["fingerprint"] == fingerprint(item)
            else None
        )
        matches.append(result)
    if line and scene:
        matches.sort(key=lambda x: -(x["owner_rating"] or 0))
    return dict(matches=matches, unavailable=unavailable)


def inspect_media(path, kind):
    """Decode every packet, and detect truncated MP3 files with intact duration headers."""
    info = probe(path)
    streams = [
        s for s in info["streams"] if not s.get("disposition", {}).get("attached_pic")
    ]
    expected = "video" if kind == "footage" else "audio"
    if not any(s["codec_type"] == expected for s in streams):
        raise ValueError("Media kind does not match its streams")
    duration = float(info["format"]["duration"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid media duration")
    maps = (
        ["-map", "0:v:0", "-map", "0:a:0?"] if kind == "footage" else ["-map", "0:a:0"]
    )
    progress = run(
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-i",
        path,
        *maps,
        "-progress",
        "pipe:1",
        "-f",
        "null",
        "-"
    ).decode()
    times = [int(x) / 1e6 for x in re.findall(r"out_time_us=(\d+)", progress)]
    decoded = max(times, default=0)
    if abs(decoded - duration) > max(0.25, duration * 0.01):
        raise ValueError(
            "Incomplete decode: header %.3fs, decoded %.3fs" % (duration, decoded)
        )
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    return dict(
        duration=duration,
        size=[video["width"], video["height"]] if video else None,
        streams=sorted({s["codec_type"] for s in streams}),
        decode_review="full_decode_passed",
        decoded_duration=round(decoded, 3),
    )


def ingest(catalog_path, workspace, manifest):
    catalog_path = Path(catalog_path)
    catalog = (
        load(catalog_path)
        if catalog_path.exists()
        else dict(schema="nia-edit-library/v1", entries=[])
    )
    item = dict(manifest)
    if item.get("kind") not in ("footage", "audio") or item.get("reuse") not in (
        "licensed",
        "original",
        "authorized",
    ):
        raise ValueError(
            "Only documented original, authorized or licensed media can be ingested"
        )
    for key in ("id", "title", "source", "permission", "local_file"):
        if not isinstance(item.get(key), str) or not item[key].strip():
            raise ValueError("Missing field: " + key)
    if (
        item.get("line") not in ("ai", "vlog", "both")
        or not isinstance(item.get("scenes"), list)
        or not item["scenes"]
        or any(not isinstance(s, str) or not s.strip() for s in item["scenes"])
    ):
        raise ValueError("Specify content line and scenes")
    if any(x["id"] == item["id"] for x in catalog["entries"]):
        raise ValueError("ID exists; use a new ID for a new version")
    root = Path(workspace).resolve()
    path = (root / item["local_file"]).resolve()
    if root not in path.parents or not path.is_file():
        raise ValueError("Source must exist inside workspace")
    item["local_file"] = path.relative_to(root).as_posix()
    before = digest(path)
    item.update(inspect_media(path, item["kind"]))
    if digest(path) != before:
        raise ValueError("Source changed during inspection")
    item.update(sha256=before, owner_score=None)
    catalog["entries"].append(item)
    catalog_path.parent.mkdir(parents=True, exist_ok=True)
    write(catalog_path, catalog)
    return item


def prepare(catalog, workspace, selection, out):
    """Build the standard vlog inbox from explicit source-clock selections."""
    if (
        selection.get("schema") != "nia-library-selection/v1"
        or selection.get("line") != "vlog"
    ):
        raise ValueError("Selections currently support the independent vlog line")
    out = Path(out).resolve()
    if out.exists():
        raise ValueError("Output already exists")
    entries = {i["id"]: i for i in catalog["entries"]}
    brief = {
        k: selection[k]
        for k in ("channel", "fps", "size", "vlog_style", "references")
        if k in selection
    }
    brief.update(mode="vlog", shots=[], sound=[], sources={})
    files, credits = {}, []
    for key, kind in [("shots", "footage"), ("sound", "audio")]:
        for row in selection.get(key, []):
            item = entries[row["id"]]
            if item["kind"] != kind or item["line"] not in ("vlog", "both"):
                raise ValueError("Wrong asset role or audience: " + item["id"])
            src = usable_file(item, workspace)
            filename = item["sha256"][:20] + src.suffix.lower()
            files[filename] = (src, item)
            fields = (
                ("in", "out", "reason", "focus_x", "natural_audio")
                if key == "shots"
                else ("in", "at", "duration", "gain_db")
            )
            brief[key].append(
                dict(file=filename, **{k: row[k] for k in fields if k in row})
            )
            brief["sources"][filename] = dict(
                origin=item["source"], permission=item["permission"]
            )
            if item["id"] not in [x["id"] for x in credits]:
                credits.append(
                    {
                        k: item.get(k)
                        for k in ("id", "title", "source", "permission", "sha256")
                    }
                )
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".library-", dir=out.parent) as tmp:
        tmp = Path(tmp)
        for name, (src, item) in files.items():
            shutil.copyfile(src, tmp / name)
            if digest(tmp / name) != item["sha256"]:
                raise ValueError("Source changed during copy")
        from .vlog import plan_vlog

        plan_vlog(
            tmp, brief
        )  # Validate cut bounds, audio placement, roles and raster before committing.
        write(tmp / "brief.json", brief)
        write(tmp / "library-selection.json", selection)
        write(tmp / "credits.json", credits)
        if out.exists():
            raise ValueError("Output already exists")
        tmp.rename(out)
    return dict(
        inbox=str(out),
        shots=len(brief["shots"]),
        sound=len(brief["sound"]),
        credits=str(out / "credits.json"),
    )


def rating_table(db):
    db.execute(
        "CREATE TABLE IF NOT EXISTS library_ratings (item TEXT, line TEXT, scene TEXT, fingerprint TEXT, score INTEGER, note TEXT, updated_at TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(item,line,scene))"
    )


def import_ratings(db, catalog, data):
    if (
        data.get("schema") != "nia-library-ratings/v1"
        or not isinstance(data.get("ratings"), list)
        or not data["ratings"]
    ):
        raise ValueError("No explicit ratings supplied")
    entries = {i["id"]: i for i in catalog["entries"]}
    rows, seen = [], set()
    for row in data["ratings"]:
        item = entries[row["id"]]
        line, scene = row["line"], row["scene"]
        key = (item["id"], line, scene)
        if (
            line not in ("ai", "vlog")
            or item["line"] not in ("both", line)
            or scene not in item["scenes"]
        ):
            raise ValueError("Rating audience or scene mismatch")
        if (
            type(row["score"]) is not int
            or not 1 <= row["score"] <= 5
            or row["fingerprint"] != fingerprint(item)
            or key in seen
        ):
            raise ValueError("Invalid, duplicate or stale rating")
        if not isinstance(row.get("note", ""), str):
            raise ValueError("Rating note must be text")
        seen.add(key)
        rows.append((*key, row["fingerprint"], row["score"], row.get("note", "")))
    rating_table(db)
    with db:
        db.executemany(
            "INSERT INTO library_ratings(item,line,scene,fingerprint,score,note) VALUES(?,?,?,?,?,?) ON CONFLICT(item,line,scene) DO UPDATE SET fingerprint=excluded.fingerprint,score=excluded.score,note=excluded.note,updated_at=CURRENT_TIMESTAMP",
            rows,
        )
    return dict(imported=len(rows), scope="owner_preference_only")


def preferences(path):
    if not Path(path).is_file():
        return {}
    with closing(sqlite3.connect(path)) as db:
        if not db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='library_ratings'"
        ).fetchone():
            return {}
        return {
            (i, l, s): dict(fingerprint=f, score=v, note=n)
            for i, l, s, f, v, n in db.execute(
                "SELECT item,line,scene,fingerprint,score,note FROM library_ratings"
            )
        }


def gallery(catalog, workspace, out):
    out = Path(out).resolve()
    if out.exists():
        raise ValueError("Gallery output already exists")
    cards = search(catalog, workspace)["matches"]
    for item in cards:
        item["fingerprint"] = fingerprint(item)
        item["preview"] = (
            quote(os.path.relpath(item["verified_file"], out), safe="/")
            if item.get("available") and item["kind"] in ("footage", "audio", "example")
            else None
        )
        # Only public HTTP links go into clickable source attributes.
        if urlparse(item.get("source", "")).scheme not in ("http", "https"):
            item.pop("source", None)
        item.pop("verified_file", None)
        boards = []
        for name in item.get("study_previews", []):
            path = (Path(workspace) / name).resolve()
            if Path(workspace).resolve() in path.parents and path.is_file():
                boards.append(quote(os.path.relpath(path, out), safe="/"))
        item["boards"] = boards
    template = (
        Path(__file__).with_name("library-gallery.html").read_text(encoding="utf8")
    )
    payload = json.dumps(cards, ensure_ascii=False).replace("<", "\\u003c")
    out.mkdir(parents=True)
    (out / "index.html").write_text(
        template.replace("__CATALOG_DATA__", payload), encoding="utf8"
    )
    return dict(
        gallery=str(out / "index.html"),
        entries=len(cards),
        playable=sum(bool(c["preview"]) for c in cards),
    )


def add_commands(sub):
    for name in ("search", "ingest", "prepare", "gallery", "ratings"):
        p = sub.add_parser("library-" + name)
        p.add_argument("--catalog", type=Path, default=CATALOG)
        if name in ("search", "ingest", "prepare", "gallery"):
            p.add_argument("--workspace", type=Path, default=Path.cwd())
        if name == "search":
            p.add_argument("query", nargs="?", default="")
            p.add_argument("--scene")
            p.add_argument("--kind", choices=KINDS)
            p.add_argument("--line", choices=("ai", "vlog"))
            p.add_argument("--usable", action="store_true")
        if name in ("ingest", "prepare", "ratings"):
            p.add_argument("file", type=Path)
        if name in ("prepare", "gallery"):
            p.add_argument("out", type=Path)


def execute(a):
    if a.cmd == "library-ingest":
        return ingest(a.catalog, a.workspace, json.loads(a.file.read_text()))
    catalog = load(a.catalog)
    if a.cmd == "library-search":
        return search(
            catalog,
            a.workspace,
            a.query,
            a.scene,
            a.kind,
            a.line,
            a.usable,
            preferences(a.db),
        )
    if a.cmd == "library-gallery":
        return gallery(catalog, a.workspace, a.out)
    if a.cmd == "library-prepare":
        return prepare(catalog, a.workspace, json.loads(a.file.read_text()), a.out)
    with closing(sqlite3.connect(a.db)) as db:
        return import_ratings(db, catalog, json.loads(a.file.read_text()))

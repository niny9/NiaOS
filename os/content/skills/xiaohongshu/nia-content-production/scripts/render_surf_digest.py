"""Render a verified, multi-story Nia AI briefing for Xiaohongshu."""
import argparse
import base64
from datetime import date
from html import escape
import json
from pathlib import Path
from urllib.parse import urlsplit


SKILL = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1080, 1440
TONES = {"rose", "apricot", "sage"}
MEDIA = {".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp"}
SCRIPT = """
if (new URLSearchParams(location.search).get('export') === '1') {
  document.body.classList.add('export');
} else {
  for (const wrap of document.querySelectorAll('.wrapper')) {
    const fit = () => {
      const scale = Math.min(1, wrap.clientWidth / 1080);
      wrap.firstElementChild.style.transform = 'scale(' + scale + ')';
      wrap.style.height = 1440 * scale + 'px';
    };
    new ResizeObserver(fit).observe(wrap);
    fit();
  }
}
"""


def field(record, key):
    value = record[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected text in {key}")
    return escape(value)


def headlines(record):
    lines = record["headline"]
    if len(lines) != 2 or any(not isinstance(line, str) or not line.strip() for line in lines):
        raise ValueError("Every headline must have two authored lines")
    return "<h1>" + "".join(f"<span>{escape(line)}</span>" for line in lines) + "</h1>"


def links(sources):
    if not sources:
        raise ValueError("Every story requires a source")
    anchors = []
    for source in sources:
        url = source["url"]
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("Sources must be public HTTPS URLs without credentials")
        anchors.append(f'<a href="{escape(url)}">{field(source, "label")}</a>')
    return " · ".join(anchors)


def image(path, alt):
    kind = MEDIA.get(path.suffix.lower())
    if not kind or not path.is_file():
        raise ValueError(f"Unreadable image: {path.name}")
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f'<img src="data:{kind};base64,{data}" alt="{escape(alt)}">'


def masthead(n, total, section):
    return (f'<header class="masthead"><span class="wordmark">Nia · AI 冲浪速报</span>'
            f'<span class="page-number">{n:02d} / {total:02d}　{section}</span></header>')


def footer(left, right):
    return f'<footer class="footer"><span>{left}</span><span>{right}</span></footer>'


def cover(doc, total, cat):
    tags = "".join(f"<span>{escape(tag)}</span>" for tag in doc["tags"])
    return (masthead(1, total, "周末版") + f'<p class="cover-date">{field(doc, "date_label")}</p>'
            + headlines(doc) + f'<p class="cover-deck">{field(doc, "deck")}</p>'
            f'<div class="tags">{tags}</div><div class="cover-art">{cat}'
            f'<p class="speech">{field(doc, "cover_note")}</p></div>'
            + footer("这期新闻范围", field(doc, "window")))


def directory(doc, total, cat):
    entries = []
    for i, story in enumerate(doc["stories"], 1):
        entries.append(
            f'<li><a href="#story-{i}"><span class="ordinal">{i + 2:02d}</span>'
            f'<span class="listing"><strong>{field(story, "menu")}</strong>'
            f'<small>{field(story, "menu_deck")}</small></span>'
            f'<small class="timestamp">{field(story, "date")}<br>{field(story, "publisher")}</small></a></li>'
        )
    return (masthead(2, total, "目录") + "<h1>按你手上的活翻</h1>"
            f'<p class="deck">{field(doc, "index_deck")}</p><ol class="directory">{"".join(entries)}</ol>'
            f'<div class="index-note">{cat}<p>{field(doc, "index_note")}</p></div>'
            + footer("左侧数字为图页", "原文在每则报道页底"))


def figure_markup(figure, sources, input_dir):
    citation = links(sources)
    visual = ""
    if figure.get("image"):
        path = (input_dir / figure["image"]).resolve()
        if not path.is_relative_to(input_dir):
            raise ValueError("Source images must be stored beside the spec")
        if not figure.get("alt"):
            raise ValueError("Image needs alt text")
        visual = image(path, figure["alt"])
    if figure.get("panels"):
        panels = "".join(
            f'<div><strong>{field(panel, "name")}</strong><small>{field(panel, "detail")}</small></div>'
            for panel in figure["panels"]
        )
        visual += (f'<div class="fact-visual"><div class="hero-value">{field(figure, "value")}</div>'
                   f'<p class="stat-unit">{field(figure, "unit")}</p><div class="list-strip">{panels}</div></div>')
    if not visual:
        raise ValueError("Supply a source image or an attributed figure")
    if figure.get("image") and figure.get("panels"):
        visual = '<div class="visual-pair">' + visual + '</div>'
    return (f'<figure class="evidence"><div class="visual">{visual}</div>'
            f'<figcaption>{field(figure, "credit")} · {citation}</figcaption></figure>')


def story_markup(story, n, total, cat, input_dir):
    return (masthead(n, total, field(story, "category"))
            + f'<p class="kicker">{field(story, "product")} / {field(story, "date")}</p>'
            + headlines(story) + f'<p class="deck">{field(story, "deck")}</p>'
            + figure_markup(story["figure"], story["sources"], input_dir)
            + f'<section class="facts"><h2>发生了什么</h2><p>{field(story, "fact")}</p>'
            f'<p class="scope">{field(story, "limit")}</p></section>'
            f'<aside class="editor-note">{cat}<div class="comment"><small>Nia 批注</small>'
            f'<p>{field(story, "note")}</p></div></aside>'
            + footer("公开资料整理", field(story, "footer")))


def wrap(content, classes, n, anchor=""):
    attr = f' id="{anchor}"' if anchor else ""
    return (f'<section class="wrapper"{attr}><article class="publication-page {classes}" '
            f'data-page="{n}">{content}</article></section>')


def render(spec, input_dir):
    date.fromisoformat(spec["date"])
    stories = spec["stories"]
    if not stories:
        raise ValueError("Digest needs verified stories")
    from research_desk import check_copy
    seen = set()
    for story in stories:
        fact = ''.join(story['fact'].casefold().split())
        if not fact or fact in seen:
            raise ValueError("Duplicate or missing story")
        seen.add(fact)
        links(story['sources'])
        for ref in story['sources']:
            for key in ('locator','summary','origin_group'):
                field(ref,key)
        groups = {ref['origin_group'].strip().casefold() for ref in story['sources']}
        originals = {ref['url'].split('#')[0].split('?')[0] for ref in story['sources']}
        if min(len(groups),len(originals)) < 2 or not any(ref.get('kind')=='official' for ref in story['sources']):
            raise ValueError("Primary and independent evidence required")
        for key in ('fact','limit','note'):
            field(story,key)
        if len({story[k].strip() for k in ('fact','limit','note')}) != 3:
            raise ValueError("Separate fact, limitation and judgment required")
        check_copy(json.dumps({k:v for k,v in story.items() if k!='sources'},ensure_ascii=False),
                   ' '.join(ref['summary'] for ref in story['sources']))
    if not 1 <= len(spec["tags"]) <= 3:
        raise ValueError("The cover needs one to three topic tags")
    if any(story.get("tone") not in TONES for story in stories):
        raise ValueError("Invalid story tone")
    total = len(stories) + 2
    from control import surf_identity
    identity, asset = surf_identity(review=spec.get("review_only") is True)
    cat = image(asset, "NeoOS 2.0 · " + identity["asset_status"]) if asset else ""
    rest = cat
    pages = [wrap(cover(spec, total, cat), "cover", 1), wrap(directory(spec, total, rest), "index", 2)]
    for i, story in enumerate(stories, 1):
        content = story_markup(story, i + 2, total, cat, input_dir)
        pages.append(wrap(content, f'story tone-{story["tone"]}', i + 2, f"story-{i}"))
    css = (SKILL / "assets/surf-digest.css").read_text()
    return (f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{field(spec, "title")}</title><style>{css}</style></head><body>'
            f'<main>{"".join(pages)}</main><script>{SCRIPT}</script></body></html>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, target = args.input.resolve(), args.output.resolve()
    doc = json.loads(source.read_text())
    html = render(doc, source.parent)
    target.mkdir(exist_ok=True, parents=True)
    if source in (target / "publication.html", target / "manifest.json"):
        raise ValueError("Output overlaps input")
    (target / "publication.html").write_text(html)
    manifest = {"series": "surf", "format": "digest", "page_count": 2 + len(doc["stories"]),
                "canvas_width": WIDTH, "canvas_height": HEIGHT, "status": "html_generated_not_browser_verified"}
    from control import surf_identity
    manifest["neoos"], _ = surf_identity(review=doc.get("review_only") is True)
    (target / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()

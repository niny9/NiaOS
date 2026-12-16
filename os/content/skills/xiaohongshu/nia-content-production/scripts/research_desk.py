"""Validate a reviewed, local article supplement against its original and public sources."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from urllib.parse import urlparse


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def validate(bundle, post):
    market = Path(__file__).resolve().parents[5] / 'market/content-research/content_handoff.py'
    spec = importlib.util.spec_from_file_location('market_content_handoff', market)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    report = module.validate_bundle(bundle)
    if report['status'] != 'PASS':
        raise ValueError('research_handoff_invalid')
    sources = {s['id']: s for s in bundle['sources']}
    claims = {c['id']: c for c in bundle['claims']}
    if len(post['slides']) != len(bundle['pages']) or bundle.get('release_approved') is not False:
        raise ValueError('research_page_count_or_gate_invalid')
    if not any(c.get('core') and c.get('independent_required') for c in claims.values()):
        raise ValueError('independent_review_missing')
    for slide, page in zip(post['slides'], bundle['pages']):
        if len(page['claim_ids']) != 1:
            raise ValueError('ambiguous_slide_claim')
        claim = claims[page['claim_ids'][0]]
        if (claim['text'] != slide['text'] or claim['source_ids'] != slide['source_ids']
                or page['role'] != slide['title']):
            raise ValueError('page_claim_drift')
        if claim.get('core') and (not claim.get('counterevidence') or not claim.get('reasoning')):
            raise ValueError('missing_counterevidence')
        for key in slide['source_ids']:
            s = sources[key]
            if not s.get('locator') or urlparse(s['url']).scheme != 'https':
                raise ValueError('source_locator_missing')
    return report


def bind(item, selected, column):
    """Rebind only on matching note and original passage. Never transfer approval."""
    data = copy.deepcopy(item)
    pack, post = data['research'], data['post']
    if data.get('version') != digest([post, data['case'], pack])[:16]:
        raise ValueError('research_digest_changed')
    origin = pack['sources'][0]
    if data['column'] != column or origin['url'] != selected['source_url']:
        raise ValueError('source_changed')
    original = selected['payload']
    parts = [original.get('body'), (original.get('transcript') or {}).get('text')]
    parts += [row.get('text') for row in original.get('ocr', [])]
    if not data['anchor'] or not any(data['anchor'] in (part or '') for part in parts):
        raise ValueError('source_passage_changed')
    old, new = origin['id'], str(selected['signal_id'])
    origin.update(id=new, retrieved_at=original['observed_at'])
    for obj in post['slides'] + pack['claims'] + [c['counterevidence'] for c in pack['claims'] if 'counterevidence' in c]:
        obj['source_ids'] = [new if v == old else v for v in obj['source_ids']]
    validate(pack, post)
    return post, pack, data['case']


def validate_surf_argument(bundle):
    """Check new single-story news packets after source and page binding, never approve them."""
    from datetime import date, datetime

    if bundle.get('series') != 'surf':
        raise ValueError('wrong_news_series')
    claims = {c['id']: c for c in bundle['claims']}
    sources = {s['id']: s for s in bundle['sources']}
    as_of = date.fromisoformat(bundle['as_of'])
    seen, facts, judgments = set(), set(), []
    for page in bundle['pages']:
        claim = claims[page['claim_ids'][0]]
        text = ''.join(claim['text'].casefold().split()).strip('。！？!?')
        if not text or text in seen:
            raise ValueError('repeated_news_claim')
        seen.add(text)
        if claim['kind'] == 'fact' and claim['status'] in ('reported', 'verified'):
            facts.update(claim['source_ids'])
        if claim.get('core') and claim['kind'] == 'inference':
            judgments.append(claim)
    if not any(sources[s]['kind'] == 'official' for s in facts):
        raise ValueError('news_primary_fact_missing')
    dates = [datetime.fromisoformat(sources[s]['published_at'].replace('Z', '+00:00')).date()
             for s in facts if sources[s].get('published_at')]
    if not dates or any(d > as_of for d in dates):
        raise ValueError('news_dated_source_missing')
    if not judgments:
        raise ValueError('news_decision_missing')
    for claim in judgments:
        counter = claim.get('counterevidence') or {}
        parts = [claim.get('reasoning'), counter.get('description'), claim.get('limitations')]
        if not facts.intersection(claim['source_ids']) or not counter.get('source_ids'):
            raise ValueError('news_evidence_unlinked')
        if not all(isinstance(x, str) and x.strip() for x in parts):
            raise ValueError('news_reasoning_missing')
        normalized = {''.join(x.casefold().split()).strip('。！？!?') for x in parts}
        if len(normalized) != len(parts) or seen.intersection(normalized):
            raise ValueError('news_recycled_explanation')


def check_copy(text, material):
    """Catch ungrounded quantities. A literal match alone cannot establish truth."""
    import re
    def amounts(value):
        clean = re.sub(r'https?://\S+', '', value).replace('％', '%')
        return set(re.findall(r'(?<!\d)(?<!\d\.)\d+(?:\.\d+)?(?:%|倍|万人|万元|亿美元|万|亿|元|美元|人次|天|年|月|日|小时|分钟|秒|个百分点|[kK][mM]?)', re.sub(r'(?<=\d)[ \t]+(?=\D)', '', clean)))
    if not text.strip() or not material.strip():
        raise ValueError('editorial_material_required')
    if amounts(text) - amounts(material):
        raise ValueError('editorial_quantity_unbound')
    if re.search(r'待补(?:证据|来源|数据)|待核实|来源[：:]\s*待|TODO\b|\{\{.+?\}\}', text, re.I):
        raise ValueError('editorial_unresolved_placeholder')


def review_copy(bundle, post, visible=None):
    report = validate(bundle, post)
    if bundle['series'] == 'surf':
        validate_surf_argument(bundle)
    sources = {s['id']: s for s in bundle['sources']}
    if len(sources) != len(bundle['sources']) or len({s['url'].split('#')[0] for s in sources.values()}) != len(sources):
        raise ValueError('duplicate_research_source')
    if visible is not None and len(visible) != len(post['slides']):
        raise ValueError('visible_page_count_mismatch')
    evidence = {key: s['summary'] for key, s in sources.items()}
    check_copy('\n'.join(post['titles'] + [post['body']]), '\n'.join(evidence.values()))
    seen = set()
    for i, slide in enumerate(post['slides']):
        key = ''.join(slide['text'].casefold().split())
        if key in seen:
            raise ValueError('duplicate_editorial_page')
        seen.add(key)
        copy = [slide['title'], slide['text']]
        if visible is not None:
            copy.append(visible[i])
        check_copy('\n'.join(copy), '\n'.join(evidence[k] for k in slide['source_ids']))
    return {'research': report, 'policy': 'evidence-before-html-v1',
            'review_sha256': digest([bundle, post, visible, hashlib.sha256(Path(__file__).read_bytes()).hexdigest()]),
            'human_approved': False, 'new_model_calls': 0, 'release_approved': False}

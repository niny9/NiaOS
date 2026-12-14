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

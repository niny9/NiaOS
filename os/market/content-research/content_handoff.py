#!/usr/bin/env python3
import sys
import json
import argparse
from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urlparse


def is_valid_url(url: str, allow_credentials: bool = False) -> Tuple[bool, Optional[str]]:
    """Validate URL format and check for credentials if needed."""
    if not isinstance(url, str) or not url.strip():
        return False, "URL is empty or not a string"

    try:
        parsed = urlparse(url)
        if parsed.scheme not in ['http', 'https']:
            return False, "URL must be http(s)"
        if not parsed.hostname or any(c.isspace() for c in url):
            return False, "URL must have hostname"
        if not allow_credentials and (parsed.username or parsed.password):
            return False, "URL cannot contain credentials"
        return True, None
    except Exception as e:
        return False, f"Invalid URL format: {e}"


def is_valid_iso_datetime(value: Any, require_timezone: bool = False) -> Tuple[bool, Optional[str]]:
    """Validate ISO datetime format."""
    if not isinstance(value, str):
        return False, "must be string"

    try:
        normalized = value.replace('Z', '+00:00')
        dt = datetime.fromisoformat(normalized)

        if require_timezone and dt.tzinfo is None:
            return False, "must include timezone"

        return True, None
    except (ValueError, AttributeError) as e:
        return False, f"invalid ISO format: {e}"


def is_valid_iso_date(value: Any) -> Tuple[bool, Optional[str]]:
    """Validate ISO date format (timezone optional)."""
    if not isinstance(value, str):
        return False, "must be string"

    try:
        normalized = value.replace('Z', '+00:00')
        datetime.fromisoformat(normalized)
        return True, None
    except (ValueError, AttributeError) as e:
        return False, f"invalid ISO format: {e}"


def safe_get_string(obj: Any, key: str, allow_empty: bool = False) -> Tuple[Optional[str], Optional[str]]:
    """Safely get and validate string field."""
    if not isinstance(obj, dict):
        return None, "parent is not an object"

    value = obj.get(key)
    if value is None:
        return None, f"{key} is missing"

    if not isinstance(value, str):
        return None, f"{key} must be string"

    if not allow_empty and not value.strip():
        return None, f"{key} cannot be empty"

    return value, None


def safe_get_list(obj: Any, key: str, allow_empty: bool = False) -> Tuple[Optional[List], Optional[str]]:
    """Safely get and validate list field."""
    if not isinstance(obj, dict):
        return None, "parent is not an object"

    value = obj.get(key)
    if value is None:
        return None, f"{key} is missing"

    if not isinstance(value, list):
        return None, f"{key} must be array"

    if not allow_empty and len(value) == 0:
        return None, f"{key} cannot be empty"

    return value, None


def validate_bundle(bundle: Any) -> Dict[str, Any]:
    """Validate content handoff bundle structure."""
    errors = []
    warnings = []
    checked_claims = 0

    if not isinstance(bundle, dict):
        return {
            'status': 'FAIL',
            'errors': ['bundle must be JSON object'],
            'warnings': [],
            'checked_claims': 0,
            'publication_ready': False
        }

    schema_version = bundle.get('schema_version')
    if schema_version != '1.0':
        errors.append(f"schema_version must be '1.0', got: {schema_version}")

    series = bundle.get('series')
    if series not in ['surf', 'explain', 'build']:
        errors.append(f"series must be surf/explain/build, got: {series}")

    question, err = safe_get_string(bundle, 'question')
    if err:
        errors.append(f"question: {err}")

    as_of = bundle.get('as_of')
    if as_of is None:
        errors.append("as_of is required")
    else:
        valid, err = is_valid_iso_date(as_of)
        if not valid:
            errors.append(f"as_of {err}")

    stage = bundle.get('stage')
    if stage not in ['research', 'plan', 'observed']:
        errors.append(f"stage must be research/plan/observed, got: {stage}")

    sources = bundle.get('sources')
    if not isinstance(sources, list):
        errors.append("sources must be array")
        sources = []
    elif len(sources) == 0:
        errors.append("sources cannot be empty")

    source_ids = set()
    origin_groups = {}

    for idx, source in enumerate(sources):
        if not isinstance(source, dict):
            errors.append(f"source[{idx}] must be object")
            continue

        sid = source.get('id')
        if not isinstance(sid, str) or not sid.strip():
            errors.append(f"source[{idx}] id must be non-empty string")
            continue

        if sid in source_ids:
            errors.append(f"duplicate source id: {sid}")
        else:
            source_ids.add(sid)

        url = source.get('url')
        if url is None:
            errors.append(f"source {sid}: url is required")
        else:
            valid, err = is_valid_url(url, allow_credentials=False)
            if not valid:
                errors.append(f"source {sid}: {err}")

        kind = source.get('kind')
        valid_kinds = ['official', 'paper', 'data', 'independent_test', 'expert', 'social']
        if kind not in valid_kinds:
            errors.append(f"source {sid}: kind must be one of {valid_kinds}, got: {kind}")

        origin_group, err = safe_get_string(source, 'origin_group')
        if err:
            errors.append(f"source {sid}: origin_group {err}")
        else:
            origin_groups.setdefault(origin_group, []).append(sid)

        if 'published_at' not in source:
            errors.append(f"source {sid}: published_at key is required (null allowed)")
        else:
            published_at = source.get('published_at')
            if published_at is not None:
                valid, err = is_valid_iso_datetime(published_at, require_timezone=False)
                if not valid:
                    errors.append(f"source {sid}: published_at {err}")

        retrieved_at = source.get('retrieved_at')
        if retrieved_at is None:
            errors.append(f"source {sid}: retrieved_at is required")
        else:
            valid, err = is_valid_iso_datetime(retrieved_at, require_timezone=True)
            if not valid:
                errors.append(f"source {sid}: retrieved_at {err}")

        limitations, err = safe_get_string(source, 'limitations')
        if err:
            errors.append(f"source {sid}: limitations {err}")

        if kind in ['expert', 'social']:
            author = source.get('author')
            if not isinstance(author, dict):
                errors.append(f"source {sid}: {kind} requires author object")
            else:
                author_name, err = safe_get_string(author, 'name')
                if err:
                    errors.append(f"source {sid}: author.name {err}")

                cred_status = author.get('credentials_status')
                valid_statuses = ['verified', 'self_reported', 'unknown']
                if cred_status not in valid_statuses:
                    errors.append(f"source {sid}: credentials_status must be one of {valid_statuses}")

                cred_sources = author.get('credentials_sources')
                if not isinstance(cred_sources, list):
                    errors.append(f"source {sid}: credentials_sources must be array")
                else:
                    if cred_status == 'verified' and len(cred_sources) == 0:
                        errors.append(f"source {sid}: verified credentials requires at least 1 credentials_sources")

                    for cs_idx, cs_url in enumerate(cred_sources):
                        valid, err = is_valid_url(cs_url)
                        if not valid:
                            errors.append(f"source {sid}: credentials_sources[{cs_idx}] {err}")

                if cred_status != 'verified':
                    warnings.append(f"source {sid}: credentials not verified, treat as self-reported opinion")

                domain_rel, err = safe_get_string(author, 'domain_relevance')
                if err:
                    errors.append(f"source {sid}: domain_relevance {err}")

        engagement = source.get('engagement')
        if engagement is not None:
            if not isinstance(engagement, dict):
                errors.append(f"source {sid}: engagement must be object")
            else:
                captured_at = engagement.get('captured_at')
                if captured_at is None:
                    errors.append(f"source {sid}: engagement.captured_at is required")
                else:
                    valid, err = is_valid_iso_datetime(captured_at, require_timezone=True)
                    if not valid:
                        errors.append(f"source {sid}: engagement.captured_at {err}")

                eng_url = engagement.get('url')
                if eng_url is None:
                    errors.append(f"source {sid}: engagement.url is required")
                else:
                    valid, err = is_valid_url(eng_url)
                    if not valid:
                        errors.append(f"source {sid}: engagement.url {err}")

                provider, err = safe_get_string(engagement, 'provider')
                if err:
                    errors.append(f"source {sid}: engagement.provider {err}")

                for field in ['likes', 'views', 'comments', 'bookmarks']:
                    val = engagement.get(field)
                    if val is not None:
                        if isinstance(val, bool) or not isinstance(val, (int, float)):
                            errors.append(f"source {sid}: engagement.{field} must be number or null")
                        elif isinstance(val, (int, float)):
                            if val < 0 or not (val == val):
                                errors.append(f"source {sid}: engagement.{field} must be non-negative finite number")
                            elif abs(val) == float('inf'):
                                errors.append(f"source {sid}: engagement.{field} must be finite")

    claims = bundle.get('claims')
    if not isinstance(claims, list):
        errors.append("claims must be array")
        claims = []
    elif len(claims) == 0:
        errors.append("claims cannot be empty")

    claim_ids = set()
    checked_claims = len(claims)

    for idx, claim in enumerate(claims):
        if not isinstance(claim, dict):
            errors.append(f"claim[{idx}] must be object")
            continue

        cid = claim.get('id')
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"claim[{idx}] id must be non-empty string")
            continue

        if cid in claim_ids:
            errors.append(f"duplicate claim id: {cid}")
        else:
            claim_ids.add(cid)

        text, err = safe_get_string(claim, 'text')
        if err:
            errors.append(f"claim {cid}: text {err}")

        kind = claim.get('kind')
        valid_kinds = ['fact', 'inference', 'opinion', 'plan']
        if kind not in valid_kinds:
            errors.append(f"claim {cid}: kind must be one of {valid_kinds}, got: {kind}")

        source_ids_claim = claim.get('source_ids')
        if not isinstance(source_ids_claim, list):
            errors.append(f"claim {cid}: source_ids must be array")
            source_ids_claim = []
        else:
            for sid in source_ids_claim:
                if not isinstance(sid, str):
                    errors.append(f"claim {cid}: source_ids contains non-string value")
                elif sid not in source_ids:
                    errors.append(f"claim {cid}: source_ids references unknown source {sid}")

            if kind in ['fact', 'opinion'] and len(source_ids_claim) == 0:
                errors.append(f"claim {cid}: {kind} requires at least 1 source")

            if kind == 'inference':
                if len(source_ids_claim) == 0:
                    errors.append(f"claim {cid}: inference requires at least 1 source")
                reasoning, err = safe_get_string(claim, 'reasoning')
                if err:
                    errors.append(f"claim {cid}: inference requires reasoning")

        status = claim.get('status')
        valid_statuses = ['verified', 'reported', 'hypothesis', 'unverified']
        if status not in valid_statuses:
            errors.append(f"claim {cid}: status must be one of {valid_statuses}, got: {status}")

        core = claim.get('core')
        if kind == 'fact' and status in ['hypothesis', 'unverified']:
            if core is True or core is None:
                errors.append(f"claim {cid}: core fact cannot be hypothesis/unverified")
            else:
                warnings.append(f"claim {cid}: non-core fact is {status}")

        limitations, err = safe_get_string(claim, 'limitations')
        if err:
            errors.append(f"claim {cid}: limitations {err}")

        independent_required = claim.get('independent_required', False)
        if independent_required:
            groups = set()
            for sid in source_ids_claim:
                if isinstance(sid, str):
                    for og, sids in origin_groups.items():
                        if sid in sids:
                            groups.add(og)
            if len(groups) < 2:
                errors.append(f"claim {cid}: independent_required needs 2+ origin_groups")

        numeric = claim.get('numeric')
        if numeric is not None:
            if not isinstance(numeric, dict):
                errors.append(f"claim {cid}: numeric must be object")
            else:
                value = numeric.get('value')
                if value is None:
                    errors.append(f"claim {cid}: numeric.value is required")
                elif isinstance(value, bool):
                    errors.append(f"claim {cid}: numeric.value cannot be boolean")
                elif not isinstance(value, (int, float)):
                    errors.append(f"claim {cid}: numeric.value must be number")
                elif isinstance(value, float) and (value != value or abs(value) == float('inf')):
                    errors.append(f"claim {cid}: numeric.value cannot be NaN/inf")

                for field in ['unit', 'definition', 'denominator', 'period', 'sample_scope']:
                    field_val, err = safe_get_string(numeric, field)
                    if err:
                        errors.append(f"claim {cid}: numeric.{field} {err}")

        counterevidence = claim.get('counterevidence')
        if counterevidence is not None:
            if not isinstance(counterevidence, dict):
                errors.append(f"claim {cid}: counterevidence must be object")
            else:
                counter_sids = counterevidence.get('source_ids')
                if isinstance(counter_sids, list):
                    for sid in counter_sids:
                        if isinstance(sid, str) and sid not in source_ids:
                            errors.append(f"claim {cid}: counterevidence.source_ids references unknown source {sid}")

        counter_search = claim.get('counter_search')
        if kind == 'fact' and counter_search not in ['searched', 'found']:
            warnings.append(f"claim {cid}: key fact missing counter-evidence search")

        outcome = claim.get('outcome')
        if series == 'build' and stage == 'plan' and outcome is True and status == 'verified':
            errors.append(f"claim {cid}: build stage plan cannot have verified outcome")

        if stage == 'observed' and outcome is True:
            artifact_refs = claim.get('artifact_refs')
            if not isinstance(artifact_refs, list) or len(artifact_refs) == 0:
                errors.append(f"claim {cid}: observed outcome=true requires artifact_refs")
            else:
                warnings.append(f"claim {cid}: artifact_refs present but not validated for authenticity")

    relations = bundle.get('relations')
    if relations is not None:
        if not isinstance(relations, list):
            errors.append("relations must be array")
        else:
            sequence_count = 0
            for idx, rel in enumerate(relations):
                if not isinstance(rel, dict):
                    errors.append(f"relation[{idx}] must be object")
                    continue

                from_id = rel.get('from')
                to_id = rel.get('to')

                if not isinstance(from_id, str):
                    errors.append(f"relation[{idx}]: from must be string")
                elif from_id not in claim_ids:
                    errors.append(f"relation[{idx}]: from references unknown claim {from_id}")

                if not isinstance(to_id, str):
                    errors.append(f"relation[{idx}]: to must be string")
                elif to_id not in claim_ids:
                    errors.append(f"relation[{idx}]: to references unknown claim {to_id}")

                rel_type = rel.get('type')
                valid_types = ['supports', 'contradicts', 'enables', 'constrains', 'sequence', 'hypothesis', 'causes']
                if rel_type not in valid_types:
                    errors.append(f"relation[{idx}]: type must be one of {valid_types}, got: {rel_type}")

                if rel_type == 'sequence':
                    sequence_count += 1

                label, err = safe_get_string(rel, 'label')
                if err:
                    errors.append(f"relation[{idx}]: label {err}")

                if rel_type == 'causes':
                    rel_sources = rel.get('source_ids')
                    if not isinstance(rel_sources, list) or len(rel_sources) == 0:
                        errors.append(f"relation[{idx}]: causes requires non-empty source_ids")
                    else:
                        for sid in rel_sources:
                            if isinstance(sid, str) and sid not in source_ids:
                                errors.append(f"relation[{idx}]: source_ids references unknown source {sid}")

                    causal_basis, err = safe_get_string(rel, 'causal_basis')
                    if err:
                        errors.append(f"relation[{idx}]: causes requires causal_basis")

                rel_source_ids = rel.get('source_ids')
                if rel_source_ids is not None:
                    if isinstance(rel_source_ids, list):
                        for sid in rel_source_ids:
                            if isinstance(sid, str) and sid not in source_ids:
                                errors.append(f"relation[{idx}]: source_ids references unknown source {sid}")

            if relations and len(relations) > 0 and sequence_count == len(relations):
                warnings.append("all relations are sequence, may lack analytical depth")

    pages = bundle.get('pages')
    if pages is not None:
        if not isinstance(pages, list):
            errors.append("pages must be array")
        else:
            if series == 'surf' and len(pages) > 5:
                errors.append(f"surf series pages cannot exceed 5, got {len(pages)}")

            for idx, page in enumerate(pages):
                if not isinstance(page, dict):
                    errors.append(f"page[{idx}] must be object")
                    continue

                page_claims, err = safe_get_list(page, 'claim_ids')
                if err:
                    errors.append(f"page[{idx}]: claim_ids {err}")
                else:
                    for cid in page_claims:
                        if not isinstance(cid, str):
                            errors.append(f"page[{idx}]: claim_ids contains non-string value")
                        elif cid not in claim_ids:
                            errors.append(f"page[{idx}]: claim_ids references unknown claim {cid}")

                role, err = safe_get_string(page, 'role')
                if err:
                    errors.append(f"page[{idx}]: role {err}")

                diagram = page.get('diagram_type')
                valid_diagrams = ['evidence_graph', 'matrix', 'swimlane', 'other']
                if diagram not in valid_diagrams:
                    errors.append(f"page[{idx}]: diagram_type must be one of {valid_diagrams}, got: {diagram}")

    has_research_sources = False
    if isinstance(sources, list):
        for s in sources:
            if isinstance(s, dict):
                s_kind = s.get('kind')
                if s_kind in ['paper', 'independent_test']:
                    has_research_sources = True
                    break

    if not has_research_sources:
        warnings.append("no paper/independent_test sources, research applicability requires human review")

    status = 'FAIL' if errors else 'PASS'

    if status == 'PASS':
        warnings.append("structural validation passed, claims not verified for truth or analytical depth")

    return {
        'status': status,
        'errors': errors,
        'warnings': warnings,
        'checked_claims': checked_claims,
        'publication_ready': False
    }


# Review hardening: malformed reference lists must not silently pass.
_validate_bundle_impl = validate_bundle
def validate_bundle(bundle):
    errors=[]
    def walk(value,path='bundle'):
        if isinstance(value,dict):
            for key,item in value.items():
                at=path+'.'+key
                if key in ('source_ids','claim_ids','credentials_sources','artifact_refs'):
                    if not isinstance(item,list) or any(not isinstance(x,str) or not x.strip() for x in item):
                        errors.append(at+' must contain nonempty string references')
                if key in ('core','outcome','independent_required') and not isinstance(item,bool):errors.append(at+' must be boolean')
                walk(item,at)
        elif isinstance(value,list):
            for i,item in enumerate(value):walk(item,path+'['+str(i)+']')
    walk(bundle)
    if errors:return {'status':'FAIL','errors':errors,'warnings':[],'checked_claims':0,'publication_ready':False}
    return _validate_bundle_impl(bundle)


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(description='Content handoff validator')
    parser.add_argument('--input', required=True, help='Input JSON file')
    args = parser.parse_args()

    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            bundle = json.load(f)
    except FileNotFoundError:
        result = {
            'status': 'FAIL',
            'errors': ['File not found'],
            'warnings': [],
            'checked_claims': 0,
            'publication_ready': False
        }
        print(json.dumps(result, indent=2))
        sys.exit(1)
    except json.JSONDecodeError as e:
        result = {
            'status': 'FAIL',
            'errors': [f'Invalid JSON: {e}'],
            'warnings': [],
            'checked_claims': 0,
            'publication_ready': False
        }
        print(json.dumps(result, indent=2))
        sys.exit(1)
    except (OSError, IOError) as e:
        result = {
            'status': 'FAIL',
            'errors': [f'File error: {e}'],
            'warnings': [],
            'checked_claims': 0,
            'publication_ready': False
        }
        print(json.dumps(result, indent=2))
        sys.exit(1)

    result = validate_bundle(bundle)
    print(json.dumps(result, indent=2))

    if result['status'] == 'FAIL':
        sys.exit(1)
    sys.exit(0)


if __name__ == '__main__':
    main()

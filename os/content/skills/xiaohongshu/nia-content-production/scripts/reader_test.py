"""Offline, version-bound editorial checks for the AI news column."""
import hashlib
import json
import re
from pathlib import Path


def required(record, keys):
    if not all(isinstance(record.get(k),str) and record[k].strip() for k in keys):
        raise ValueError('missing_reader_test_field')


def load_observations(root, memo):
    base=Path(root).resolve()
    items=[]
    for ref in memo.get('observations',[]):
        required(ref,['file','sha256','excerpt','boundary'])
        path=(base/ref['file']).resolve()
        if path.parent!=base or path.suffix!='.json' or path.stat().st_size>250000:
            raise ValueError('observation_scope')
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=ref['sha256']:
            raise ValueError('observation_changed')
        item=json.loads(raw)
        required(item,['name','instruction','answer','model','observed_at'])
        if not item.get('usage') or ref['excerpt'] not in item['answer']:
            raise ValueError('observation_not_supported')
        items.append(dict(item,excerpt=ref['excerpt'],boundary=ref['boundary']))
    return items


def review(post, bundle, memo, observations):
    required(memo,['reader','choice','distinctive','conflict','payoff','counterexample','failure','next_test'])
    slides=post['slides']
    if memo['conflict'] not in slides[0]['title']+'\n'+slides[0]['text'] or memo['conflict'] not in post['body'][:120]:
        raise ValueError('opening_conflict_missing')
    if memo['payoff'] not in post['body'] or not any(memo['payoff'] in s['text'] for s in slides[1:]):
        raise ValueError('reader_action_missing')
    if not any(memo['counterexample'] in s['text'] for s in slides[1:]):
        raise ValueError('counterexample_missing')
    units=memo.get('units',[])
    if len(units)!=len(slides):
        raise ValueError('page_coverage')
    seen=set()
    for unit,slide in zip(units,slides):
        required(unit,['adds','anchor'])
        key=re.sub(r'\W','',''.join(unit['anchor'].lower().split()))
        if len(key)<4 or key in seen or unit['anchor'] not in slide['text'] or unit['adds'] in seen:
            raise ValueError('repeated_or_unbound_unit')
        seen.update([key,unit['adds']])
    if not any(s['kind']=='official' and s.get('locator') for s in bundle['sources']):
        raise ValueError('first_party_evidence_missing')
    copy=post['body']+'\n'+'\n'.join(s['text'] for s in slides)
    if (memo.get('experiment') or re.search('实测|我试了|我测了',copy)) and not observations:
        raise ValueError('test_receipt_missing')
    if len({x['instruction'] for x in observations})!=len(observations):
        raise ValueError('duplicate_test')
    for item in observations:
        if item['boundary'] not in copy or item['excerpt'] not in copy:
            raise ValueError('experiment_claim_unbound')
    return dict(units=len(units), observations=len(observations), next_test=memo['next_test'],
                failure=memo['failure'], human_approved=False, observed_lift=None)


def retrospective(items):
    groups={}
    for item in items:
        if item['kind']=='performance':
            key=(item['published_id'],item['window'])
            groups[key]=dict(published_id=key[0],window=key[1],reads=item['reads'],
                             saves_per_read=item['saves']/item['reads'] if item['reads'] else None,
                             follows_per_read=item['follows']/item['reads'] if item['reads'] else None)
    return dict(windows=list(groups.values()),status='observed' if groups else 'awaiting_observations',
                failure_samples=[i['question'] for i in items if i.get('outcome')=='failure'],
                automatic_promotion=False)


def supporting_material(brief, observations, root):
    """Permit traceable quotations from recorded responses, and clock readings from a replay."""
    lines=[f"{item['model']}\n{item['excerpt']}" for item in observations]
    if 'clock_replay' in brief:
        import csv
        from datetime import datetime, timedelta
        ref=brief['clock_replay']
        p=Path(root)/'times.csv'
        if p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=ref['sha256']:
            raise ValueError('changed_clock_inputs')
        with p.open(encoding='utf-8') as f:
            for row in csv.DictReader(f):
                base=datetime.strptime(row['landing'],'%H:%M')
                arrive=base+timedelta(minutes=int(row['minutes']))
                if arrive.strftime('%H:%M')!=row['arrival']:
                    raise ValueError('invalid_clock_replay')
                for key in ['pickup','closing','landing','arrival']:
                    datetime.strptime(row[key],'%H:%M')
                    lines.append(row[key])
    return '\n'.join(lines)

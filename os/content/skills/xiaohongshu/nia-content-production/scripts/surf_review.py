"""Local editorial jobs for one Xiaohongshu AI news draft. Never grants approval."""
from pathlib import Path
import json
import hashlib
import re
import os
import tempfile
import sys
import subprocess
if __name__=="__main__":sys.path.insert(0,str(Path(__file__).resolve().parent))
import research_desk as desk
import copy_review
import reader_test

SCOPE = ('personal_nia_ai', 'xhs', 'notes')


def store(path, obj):
    data = json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2)
    if path.is_file() and path.read_text() == data:
        return
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
        f.write(data)
    os.replace(f.name, path)


def review_evidence(bundle, post, screens):
    visible=[]
    for slide, screen in zip(post['slides'], screens, strict=True):
        if set(screen) != {'section','lines'} or '\n'.join(screen['lines']) != slide['text']:
            raise ValueError('unaudited_visual_copy')
        visible.append(screen['section']+'\n'+slide['text'])
    result=desk.review_copy(bundle, post, visible)
    refs={s['id']:s for s in bundle['sources']}
    for c in bundle['claims']:
        if not c.get('core'):
            continue
        against=c['counterevidence']['source_ids']
        if not against or any(i not in refs for i in against):
            raise ValueError('missing_counter_source')
        if len({refs[i]['origin_group'] for i in c['source_ids']})<2:
            raise ValueError('same_origin_only')
    return result


def review_language(post, screens):
    parts=post['titles']+[post['body']]+[s['title']+'\n'+s['text'] for s in post['slides']]
    text='\n'.join(parts+[s['section'] for s in screens])
    if re.search(r'\d{1,2}\s*月\s*\d{1,2}\s*日|20\d\d[./年-]|(?<![a-z])Nia(?![a-z])',text,re.I):
        raise ValueError('remove_repeated_signature_or_dateline')
    issues=copy_review.inspect_copy(text)
    if issues:
        raise ValueError('revise_copy:'+str(issues[:3]))
    return {'characters':len(text),'body_sha256':desk.digest(post),'copy_findings':issues}


def review_decision(bundle, memo):
    keys=['reader_question','alternative','decision','failure_signal','outcome','source_limit']
    values=[memo.get(k,'').strip() for k in keys]
    if not all(values) or len(set(values))!=len(values):
        raise ValueError('incomplete_decision')
    if not {c['kind'] for c in bundle['claims']}.issuperset({'fact','inference','plan'}):
        raise ValueError('distinguish_reported_facts_judgment_and_test')
    return {'decision_sha256':desk.digest(memo),'status':'proposal','observed_lift':None}


def check_editorial_text(post, material, checker):
    """Use the installed offline linter on the complete manuscript, without external URLs."""
    lines = post['titles'] + [post['body']] + [
        slide['title'] + '\n' + slide['text'] for slide in post['slides']]
    text = '\n'.join(lines)
    reports = {}
    with tempfile.TemporaryDirectory() as work:
        copy = Path(work) / 'editorial.txt'
        notes = Path(work) / 'material.txt'
        copy.write_text(text, encoding='utf-8')
        notes.write_text(material, encoding='utf-8')
        tests = {'language': ['scan', str(copy), '--profile', 'analysis', '--require-material'],
                 'facts': ['check-facts', str(copy), '--source', str(notes)]}
        for label, args in tests.items():
            result = subprocess.run([sys.executable, '-I', '-B', str(checker), *args, '--json'],
                                    env={'LANG':'en_US.UTF-8'}, capture_output=True,
                                    text=True, timeout=25, check=False)
            if result.returncode or json.loads(result.stdout).get('pass') is not True:
                raise ValueError('manuscript_' + label + '_blocked')
            reports[label] = 'passed'
    return dict(reports, manuscript_sha256=hashlib.sha256(text.encode()).hexdigest(),
                evidence_sha256=hashlib.sha256(material.encode()).hexdigest())


def worker(role, payload):
    return {'reader':reader_test.review,'evidence':review_evidence,'language':review_language,'decision':review_decision,'manuscript':check_editorial_text}[role](*payload)


def preflight(folder, scope, checker):
    if tuple(scope)!=SCOPE:
        raise ValueError('wrong_account_channel_or_column')
    root=Path(folder)
    load=lambda k:json.loads((root/(k+'.json')).read_text())
    bundle,post,screens,memo=[load(k) for k in ('research-bundle','post','layout-copy','decision')]
    if bundle['series']!='surf':
        raise ValueError('wrong_column')
    checker = Path(checker).resolve(strict=True)
    if checker.name != 'deai.py':
        raise ValueError('unexpected_manuscript_checker')
    blacklist = checker.parent.parent / 'references' / 'blacklist.json'
    material = '\n'.join(s['title'] + '\n' + s['summary'] for s in bundle['sources'])
    modules=[Path(__file__),Path(reader_test.__file__),Path(desk.__file__),Path(copy_review.__file__),
             Path(desk.__file__).resolve().parents[5]/'market/content-research/content_handoff.py']
    policy=desk.digest([hashlib.sha256(p.read_bytes()).hexdigest() for p in modules])
    reports={}
    jobs={'evidence':[bundle,post,screens],'language':[post,screens],'decision':[bundle,memo]}
    brief=memo.get('reader_test',{})
    observations=reader_test.load_observations(root,brief)
    material+='\n'+reader_test.supporting_material(brief,observations,root)
    jobs['reader']=[post,bundle,brief,observations]
    # Each child only gets its assigned inputs, cannot grant a publishing right and has no API environment.
    jobs['manuscript'] = [post, material, str(checker)]
    for role,payload in jobs.items():
        checks = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (checker, blacklist)] if role == 'manuscript' else []
        key=desk.digest([scope,role,policy,checks,payload])
        receipt=root/('review-'+role+'.json')
        try:
            old=json.loads(receipt.read_text())
            valid=(old['key']==key and old['proof']==desk.digest([key,old['result']]))
        except (ValueError,TypeError,KeyError,OSError):
            valid=False
        if not valid:
            proc=subprocess.run([sys.executable,'-I','-B',str(Path(__file__).resolve()),role],
                text=True,input=json.dumps(payload,ensure_ascii=False),capture_output=True,
                env={'LANG':'en_US.UTF-8'},timeout=25)
            if proc.returncode:
                raise ValueError(role+': '+(proc.stderr.strip() or 'local review failed').splitlines()[-1][:200])
            result=json.loads(proc.stdout)
            old={'result':result,'key':key,'proof':desk.digest([key,result])}
            store(receipt,old)
        reports[role]={'proof':old['proof'],'reused':valid}
    return {'roles':reports,'revision':desk.digest([r['proof'] for r in reports.values()]),
            'copy_id':desk.digest([scope,post,screens]),'scope':scope,'new_model_calls':0,'human_approved':False,'publication_allowed':False}



def follow_up(scope, revision, feedback):
    """Record owner changes separately from verified analytics. Never infer approval."""
    if tuple(scope)!=SCOPE or not re.fullmatch('[a-f0-9]{64}', revision):
        raise ValueError('unknown_revision')
    queue=[]
    seen=set()
    observations={}
    for item in feedback:
        if tuple(item['scope'])!=SCOPE or item['revision']!=revision:
            raise ValueError('feedback_mismatch')
        if not item['source_ref'].strip() or not item['question'].strip():
            raise ValueError('missing_provenance')
        kind=item['kind']
        action={'owner_edit':'revise_and_recheck','reader_question':'research_external_evidence',
                'performance':'compare_same_window'}[kind]
        if kind=='performance':
            if item.get('window') not in ('24h','7d') or not item.get('published_id'):
                raise ValueError('missing_publication')
            if not all(type(item.get(k)) is int and item[k]>=0 for k in ('reads','saves','follows')):
                raise ValueError('incomplete_observation')
            slot=(item['published_id'],item['window'])
            observation=tuple(item[k] for k in ('reads','saves','follows'))
            if slot in observations and observations[slot]!=observation:
                raise ValueError('conflicting_observation')
            observations[slot]=observation
        key=desk.digest([revision,kind,item['source_ref'],item['question'].strip(),item.get('window')])
        if key not in seen:
            seen.add(key)
            queue.append({'action':action,'key':key,'input':item})
    return dict(queue=queue, retrospective=reader_test.retrospective(feedback), human_approved=False, publication_allowed=False,
                model_calls=0, automatically_generate=False)


def review_folder(folder, scope, checker):
    root=Path(folder)
    note=preflight(root,scope,checker)
    if (root/'feedback.json').is_file():
        record=json.loads((root/'feedback.json').read_text())
        queue=follow_up(scope,record['revision'],record['items'])
        identifiers = {note['revision'], note['copy_id']}
        if (root/'package.json').is_file():
            identifiers.add(hashlib.sha256((root/'package.json').read_bytes()).hexdigest())
        if (record['revision'] in identifiers or record.get('copy_id') == note['copy_id']) and any(
                i['action']=='revise_and_recheck' for i in queue['queue']):
            raise ValueError('revision_requested')
        store(root/'follow-up.json',queue)
    return note


if __name__=='__main__' and sys.argv[1:2]==['review']:
    import argparse
    cli=argparse.ArgumentParser()
    cli.add_argument('folder',type=Path)
    cli.add_argument('checker',type=Path)
    cli.add_argument('scope',nargs=3)
    args=cli.parse_args(sys.argv[2:])
    print(json.dumps(review_folder(args.folder,args.scope,args.checker)))
elif __name__=='__main__':
    print(json.dumps(worker(sys.argv[1],json.load(sys.stdin)),ensure_ascii=False))

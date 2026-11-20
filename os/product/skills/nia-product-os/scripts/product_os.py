"""Local PM evidence contracts. Standard library only; never calls enterprise APIs."""
import argparse, copy, hashlib, json, math, os, re, tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
METRIC_KEYS = ('name','unit','population','numerator','denominator','dedup_key','join_grain','window_days','timezone','event_version','filters','proxy')

class Invalid(ValueError): pass

def require(ok, msg):
    if not ok: raise Invalid(msg)

def nonempty(x): return isinstance(x, str) and bool(x.strip())

def metric(m):
    require(isinstance(m, dict), 'metric contract required')
    require(all(k in m for k in METRIC_KEYS), 'metric contract incomplete')
    require(all(nonempty(m[k]) for k in METRIC_KEYS if k not in ('proxy','window_days','filters')), 'metric fields cannot be blank')
    require(type(m['proxy']) is bool and type(m['window_days']) is int and m['window_days']>0 and isinstance(m['filters'],dict), 'invalid metric types')
    return {k:m[k] for k in METRIC_KEYS}

def route(d):
    for k in ('can_self_deliver','own_system_change','external_system_change'):
        require(type(d.get(k)) is bool, 'explicit boolean required: '+k)
    require(nonempty(d.get('reason')) and nonempty(d.get('decided_by')), 'record human decision and reason')
    require(not(d['can_self_deliver'] and (d['own_system_change'] or d['external_system_change'])), 'self delivery conflicts with system changes')
    if d['external_system_change']: branch='BRD'
    elif d['own_system_change']: branch='PRD'
    elif d['can_self_deliver']: branch='SELF'
    else: raise Invalid('insufficient ownership/dependency information')
    return {'branch':branch,'reason':d['reason'],'decided_by':d['decided_by'],'basis':'local adaptation of three visible branches; original four-dimensional tree unavailable'}

def validate(d):
    require(d.get('schema_version')==1 and nonempty(d.get('project_id')), 'schema_version=1 and project_id required')
    src=d.get('sources',[])
    require(isinstance(src,list) and all(isinstance(s,dict) and nonempty(s.get('id')) and nonempty(s.get('reference')) for s in src), 'invalid sources')
    ids=[s['id'] for s in src]; require(len(ids)==len(set(ids)), 'duplicate source ids')
    for f in d.get('facts',[]):
        require(nonempty(f.get('claim')) and f.get('source_ids') and set(f['source_ids'])<=set(ids), 'fact missing evidence')
        require(f.get('status') in ('planned','reported','verified','unresolved'), 'invalid fact status')
        require(nonempty(f.get('observed_at')), 'observation date required; event_date may be null')
        if f['status']=='verified': require(nonempty(f.get('verification_ref')), 'verified needs independent receipt')
    if 'metric' in d: metric(d['metric'])
    if 'decision' in d: route(d['decision'])
    return {'valid':True,'facts':len(d.get('facts',[])),'sources':len(ids)}

def gate(d, target):
    validate(d); missing=[]; notes=[]
    if target=='matrix':
        r=d.get('research',{})
        if not (r.get('reviewed') is True and r.get('source_ids') and set(r['source_ids'])<={s['id'] for s in d['sources']} and nonempty(r.get('needs'))): missing.append('reviewed user research with needs and source IDs')
        if not d.get('prior_art',{}).get('checked'): notes.append('内部查重未完成；不得声称无重复建设')
    elif target=='document':
        if 'decision' not in d: missing.append('human Flow A decision')
        elif route(d['decision'])['branch']=='SELF': missing.append('SELF branch skips PRD/BRD; use prototype + experiment')
    elif target=='experiment':
        for k in ('hypothesis','okr','budget','assignment_unit','primary_metric','mde','duration_days','guardrails'):
            if k not in d.get('experiment',{}) or d['experiment'][k] in (None,'',[]): missing.append('experiment.'+k)
        if 'metric' not in d: missing.append('baseline metric contract')
    elif target=='coordination':
        for k in ('archive_ref','stakeholders'):
            if not d.get(k): missing.append(k)
    elif target=='delivery':
        for k in ('trd_ref','git_branch'):
            if not nonempty(d.get(k)): missing.append(k)
    elif target=='test':
        if d.get('deployment',{}).get('status')!='success' or not nonempty(d.get('deployment',{}).get('receipt')): missing.append('successful deployment receipt')
    elif target=='retest':
        try: retest(d['baseline'], d['retest'])
        except (KeyError,Invalid) as e: missing.append(str(e))
    else: raise Invalid('unknown gate')
    return {'target':target,'ready':not missing,'missing':missing,'notes':notes}

def retest(b, r):
    bm,rm=metric(b.get('metric')),metric(r.get('metric'))
    mismatch=[k for k in METRIC_KEYS if bm[k]!=rm[k]]
    require(not mismatch, 'retest rejected; contract changed: '+','.join(mismatch))
    for x in (b,r):
        require(nonempty(x.get('period_start')) and nonempty(x.get('source_ref')), 'period and source reference required')
        n=x.get('numerator'); den=x.get('denominator')
        require(type(n) in (int,float) and type(den) in (int,float) and math.isfinite(n) and math.isfinite(den) and 0<=n<=den and den>0, 'valid rate counts required')
    delta=r['numerator']/r['denominator']-b['numerator']/b['denominator']
    return {'comparable':True,'change_pp':delta*100,'proxy':bm['proxy'],'conclusion':'descriptive change only; no causal lift or significance computed','display_name':bm['name']}

def calibration(d):
    require(d.get('validated') is True and nonempty(d.get('experiment_ref')) and nonempty(d.get('analysis_ref')), 'calibration needs reviewed experiment analysis')
    result=retest(d['baseline'],d['retest'])
    require(result['proxy'] is False, 'proxy movement cannot validate business ROI')
    require(d.get('causal_design_reviewed') is True, 'before/after alone cannot validate ROI')
    for k in ('expected_increment','observed_increment','total_cost'):
        require(type(d.get(k)) in (int,float) and math.isfinite(d[k]), 'numeric '+k+' required')
    require(d['total_cost']>0 and nonempty(d.get('money_unit')), 'positive total cost and money_unit required')
    return {'discount_factor':d['observed_increment']/d['expected_increment'] if d['expected_increment'] else None,'roi':(d['observed_increment']-d['total_cost'])/d['total_cost'],'unit_requirement':'increments and cost must use the same monetary unit','write_back':['L2 diagnostic baseline','L3 ROI matrix'],'experiment_ref':d['experiment_ref']}

def asset_review(d):
    required=('task','original_judgment','ai_help','human_changes','user_of_result','observed_change')
    require(all(nonempty(d.get(k)) for k in required), 'actual task trace required')
    fields=('manual_baseline_minutes','preparation_minutes','execution_minutes','verification_minutes','rework_minutes','maintenance_minutes','model_cost')
    valid=all(type(d.get(k)) in (int,float) and math.isfinite(d[k]) and d[k]>=0 for k in fields)
    comparable=valid and d.get('equal_quality') is True
    return {'net_minutes_saved':d['manual_baseline_minutes']-sum(d[k] for k in fields[1:-1]) if comparable else None,'time_claim':'measured' if comparable else '待验证','model_cost':d.get('model_cost'),'reuse':d.get('reuse_evidence','待验证'),'business_effect':d.get('business_effect','待验证'),'career_benefit':d.get('career_benefit','待验证')}

def save_new(path, data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8') as f: json.dump(data,f,ensure_ascii=False,indent=2); f.write('\n')

def record(state,event):
    validate(state)
    require(nonempty(event.get('id')) and nonempty(event.get('artifact_ref')) and nonempty(event.get('observed_at')), 'event needs id, artifact reference, observation date')
    require(event.get('status') in ('planned','reported','verified','failed','blocked'), 'invalid event status')
    if event['status']=='verified': require(nonempty(event.get('verification_ref')), 'verification receipt required')
    for old in state.get('events',[]):
        if old['id']==event['id']:
            require(old==event, 'event ID conflict; append correction using a new ID')
            return state
    result=copy.deepcopy(state);result.setdefault('events',[]).append(copy.deepcopy(event));return result

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    c=sub.add_parser('catalog');c.add_argument('--id')
    for name in ('validate','route','calibrate','asset-review'):
        c=sub.add_parser(name);c.add_argument('input')
    c=sub.add_parser('gate');c.add_argument('input');c.add_argument('target',choices=['matrix','document','experiment','coordination','delivery','test','retest'])
    c=sub.add_parser('retest');c.add_argument('input')
    c=sub.add_parser('record');c.add_argument('input');c.add_argument('event');c.add_argument('--out',required=True)
    a=p.parse_args()
    try:
        if a.command=='catalog':
            result=json.loads((BASE/'references/catalog.json').read_text())
            if a.id:
                result=next((x for x in result['recipes'] if x['id']==a.id),None);require(result is not None,'unknown recipe')
        else:
            d=json.loads(Path(a.input).read_text())
            if a.command=='validate': result=validate(d)
            elif a.command=='route': result=route(d.get('decision',d))
            elif a.command=='gate': result=gate(d,a.target)
            elif a.command=='retest': result=retest(d['baseline'],d['retest'])
            elif a.command=='calibrate': result=calibration(d)
            elif a.command=='asset-review': result=asset_review(d)
            else:
                result=record(d,json.loads(Path(a.event).read_text()));save_new(a.out,result)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        if result.get('ready') is False: return 2
        return 0
    except (Invalid, KeyError, TypeError, json.JSONDecodeError, OSError) as e:
        print(json.dumps({'error':str(e)},ensure_ascii=False));return 2
if __name__=='__main__': raise SystemExit(main())

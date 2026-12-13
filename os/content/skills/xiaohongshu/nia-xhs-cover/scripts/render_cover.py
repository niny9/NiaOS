"""Reusable cover composition; original photo bytes remain unchanged."""
import argparse
import hashlib
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

SERIES = {'surf': 'AI 冲浪速报', 'explain': '文科生拆 AI', 'build': 'Build in Public'}
PHASE = {'template': '版式样张', 'planned': '计划', 'in_progress': '进行中', 'result': '结果'}
EXTS = {'.png', '.jpg', '.jpeg', '.webp', '.gif'}

def esc(value):
    return html.escape(value, quote=True)

def source_url(value):
    if not isinstance(value, str):
        raise ValueError('source_url must be a string')
    if value:
        u = urlsplit(value)
        if u.scheme not in ('http', 'https') or not u.hostname or u.username or u.password or any(c.isspace() for c in value):
            raise ValueError('source_url requires a credential-free HTTP(S) URL')
    return value

def validate(spec):
    if not isinstance(spec, dict) or spec.get('series') not in SERIES or spec.get('phase') not in PHASE:
        raise ValueError('series and phase are required; see references/input.md')
    title = spec.get('title')
    lines = title.splitlines() if isinstance(title, str) else title
    if not isinstance(lines, list) or not 1 <= len(lines) <= 3 or any(not isinstance(x, str) or not x.strip() for x in lines):
        raise ValueError('title must have 1–3 nonempty string lines')
    if any(sum(2 if ord(c) > 0x2e80 else 1 for c in x) > 28 for x in lines):
        raise ValueError('title line too long; edit the title instead of shrinking it')
    spec = dict(spec, title=lines)
    for key in ('subtitle', 'author', 'evidence_caption', 'photo', 'evidence', 'event_date'):
        if key in spec and not isinstance(spec[key], str):
            raise ValueError(key + ' must be a string')
    for key in ('subtitle', 'evidence_caption'):
        if len(spec.get(key, '')) > 65:
            raise ValueError(key + ' too long for a cover')
    if len(spec.get('author', 'Nia')) > 36:
        raise ValueError('author too long')
    for key in ('title', 'subtitle', 'author', 'evidence_caption'):
        if any(x.lower() in str(spec.get(key, '')).lower() for x in ('niaos', 'nia content os')):
            raise ValueError('private system name in publication text')
    pos = spec.get('image_position', '50% 40%')
    if not isinstance(pos, str) or not re.fullmatch(r'(?:100|\d{1,2})(?:\.\d+)?% (?:100|\d{1,2})(?:\.\d+)?%', pos) or any(float(x[:-1]) > 100 for x in pos.split()):
        raise ValueError('image_position must be two percentages in [0,100]')
    spec['image_position'] = pos
    spec['source_url'] = source_url(spec.get('source_url', ''))
    if spec.get('event_date'):
        date.fromisoformat(spec['event_date'])
    if spec['series'] == 'surf' and spec['phase'] != 'template':
        if not spec.get('event_date') or not spec['source_url'] or not spec.get('evidence'):
            raise ValueError('news requires event_date, source_url, and original evidence; otherwise use template')
    return spec

STYLE = '''
:root{--paper:#F7F7F7;--ink:#111111;--muted:#53565B;--grey:#D9DCE0;--accent:#E7CCD9;--white:#FFFFFF;--font:"Helvetica Neue","PingFang SC",sans-serif}
*{box-sizing:border-box}html,body{margin:0;overflow-x:clip}body{background:var(--grey);font-family:var(--font);color:var(--ink)}
.preview{position:relative;margin:24px auto;width:min(100%,1080px)}
.cover{position:relative;width:1080px;height:1440px;background:var(--paper);transform-origin:top left}
h1,p{margin:0}h1{font-size:100px;line-height:1.12;font-weight:650;letter-spacing:-3px;overflow-wrap:anywhere}
.line{display:block}.series{position:absolute;top:44px;right:64px;font-size:26px;color:var(--muted)}
.phase{font-size:28px;color:var(--muted)}.signature{font-size:28px;line-height:1.3}
.photo{display:block;object-fit:cover}.evidence{object-fit:contain;background:var(--white)}
.explain h1{position:absolute;top:112px;left:64px;right:64px;max-height:336px}
.explain .photo{position:absolute;right:64px;top:470px;width:462px;height:906px}
.explain .subtitle{position:absolute;top:560px;left:64px;width:400px;font-size:36px;line-height:1.5}
.explain .signature{position:absolute;left:64px;bottom:100px;width:390px}
.explain .phase{position:absolute;left:64px;top:470px;border-top:5px solid var(--accent);padding-top:18px}
.build .series{background:var(--paper);padding:10px 16px}.build .photo{width:1080px;height:810px}.build .lower{position:absolute;top:810px;left:0;right:0;bottom:0;padding:46px 64px;display:flex;flex-direction:column;gap:22px}
.build h1{font-size:96px}.build .phase{border-left:7px solid var(--accent);padding-left:18px}
.build .subtitle{font-size:32px;line-height:1.4}.build .signature{margin-top:auto}
.surf h1{position:absolute;top:140px;left:64px;right:64px}
.surf .phase{position:absolute;top:64px;left:64px;border-left:7px solid var(--accent);padding-left:18px}
.surf .evidence{position:absolute;top:520px;left:64px;width:952px;height:530px}
.surf .subtitle{position:absolute;top:430px;left:64px;right:64px;font-size:34px;line-height:1.4}
.surf .caption{position:absolute;top:1090px;left:64px;right:64px;font-size:32px;line-height:1.4}
.surf .source{position:absolute;bottom:64px;left:64px;right:64px;font-size:24px;line-height:1.5;overflow-wrap:anywhere;color:var(--muted)}
.no-photo{position:absolute;right:64px;top:560px;font-size:220px;font-weight:300;color:var(--muted)}
.build .no-photo{position:static;height:810px;display:grid;place-items:center;font-size:270px;background:var(--grey)}
a{color:inherit}:focus-visible{outline:3px solid var(--ink);outline-offset:4px}
body.export .preview{margin:0;width:1080px}body.export .cover{transform:none!important}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
'''
SCRIPT = '''
if(new URLSearchParams(location.search).get('export')==='1'){document.body.classList.add('export')}
else{const w=document.querySelector('.preview'),p=document.querySelector('.cover');const fit=()=>{const s=Math.min(1,w.clientWidth/1080);p.style.transform='scale('+s+')';w.style.height=(1440*s)+'px'};new ResizeObserver(fit).observe(w);fit()}
'''

def render(spec):
    style = STYLE + (Path(__file__).resolve().parents[1] / "assets/editorial-cover.css").read_text()
    series, phase = spec['series'], PHASE[spec['phase']]
    title = ''.join('<span class="line">' + esc(x) + '</span>' for x in spec['title'])
    photo = spec.get('photo') or (spec.get('evidence') if series == 'build' else None)
    image = ('<img class="photo" src="'+esc(photo)+'" alt="作者提供的原始照片" style="object-position:'+spec['image_position']+'">') if photo else '<div class="no-photo" aria-hidden="true">N.</div>'
    subtitle='<p class="subtitle">'+esc(spec.get('subtitle',''))+'</p>'
    author='<p class="signature">'+esc(spec.get('author','Nia / AI Product Builder'))+'</p>'
    badge='<p class="phase">'+esc(phase)+'</p>'
    label='<p class="series">'+SERIES[series]+'</p>'
    if series=='explain':
        content=label+'<h1>'+title+'</h1>'+image+badge+subtitle+author
    elif series=='build':
        content=image+label+'<div class="lower">'+badge+'<h1>'+title+'</h1>'+subtitle+author+'</div>'
    else:
        evidence = '<img class="evidence" src="'+esc(spec['evidence'])+'" alt="'+esc(spec.get('evidence_caption','原始资料'))+'">' if spec.get('evidence') else ''
        notice='版式样张 / 待核验事件' if spec['phase']=='template' else spec['event_date']
        url=spec.get('source_url','')
        source='<p class="source">'+esc(notice)+(('<br><a href="'+esc(url)+'">'+esc(url)+'</a>') if url else '')+'</p>'
        content=badge+label+'<h1>'+title+'</h1>'+subtitle+evidence+'<p class="caption">'+esc(spec.get('evidence_caption',''))+'</p>'+source
    return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(' '.join(spec['title']))+'</title><style>'+style+'</style></head><body><main class="preview"><article class="cover nia-editorial-cover '+series+'">'+content+'</article></main><script>'+SCRIPT+'</script></body></html>'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--output',required=True);args=ap.parse_args()
    src=Path(args.input).resolve();out=Path(args.output).resolve()
    spec=validate(json.loads(src.read_text()))
    inputs=[src]
    assets={}
    for key in ('photo','evidence'):
        if spec.get(key):
            p=(src.parent/spec[key]).resolve()
            if not p.is_file() or p.suffix.lower() not in EXTS:raise ValueError('missing or unsupported '+key)
            inputs.append(p);assets[key]=p
    outputs={out/'cover.html',out/'spec.json',out/'manifest.json'}
    if outputs.intersection(inputs):raise ValueError('output would overwrite input')
    out.mkdir(parents=True,exist_ok=True)
    clean={k:v for k,v in spec.items() if k in {'series','phase','title','subtitle','author','source_url','event_date','evidence_caption','image_position'}}
    for key,p in assets.items():
        content=p.read_bytes();name=hashlib.sha256(content).hexdigest()[:20]+p.suffix.lower();dest=out/'assets'/name;dest.parent.mkdir(exist_ok=True)
        if dest.resolve()!=p:dest.write_bytes(content)
        clean[key]='assets/'+name
    (out/'cover.html').write_text(render(clean))
    (out/'spec.json').write_text(json.dumps(clean,ensure_ascii=False,indent=2))
    manifest={'series':spec['series'],'phase':spec['phase'],'dimensions':{'width':1080,'height':1440},'canvas_width':1080,'canvas_height':1440,'medium':'image','visual_profile':'nia-editorial-cover','thumbnail_dimensions':{'width':270,'height':360},'input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'source_url':spec.get('source_url'),'local_only_photo':bool(assets),'status':'html_generated_not_browser_verified','public_release':'unverified','expected_outputs':['cover.html','cover.png','thumbnail.png','browser-qa.json']}
    (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    print(json.dumps({'html':str(out/'cover.html'),'status':manifest['status']},ensure_ascii=False))

if __name__=='__main__':main()

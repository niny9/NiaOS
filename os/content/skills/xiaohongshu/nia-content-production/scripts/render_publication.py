"""Fable-generated publication renderer, corrected after executable review."""
import argparse
import base64
import html
import json
from pathlib import Path
from urllib.parse import urlsplit
import publication_layouts as layouts
import analysis_layouts as analysis

NAMES={'surf':'AI 冲浪速报','explain':'文科生拆 AI','build':'Build in Public'}
PHASE={'template':'版式样张','planned':'计划','in_progress':'进行中','result':'结果'}
MIME={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.gif':'image/gif'}

def e(x):return html.escape(x,quote=True)

def validate(data):
    if not isinstance(data,dict) or data.get('series') not in NAMES or data.get('phase') not in PHASE:raise ValueError('series/phase invalid')
    pages=data.get('pages')
    if not isinstance(pages,list) or not pages:raise ValueError('pages must be nonempty array')
    external=data.get('external_cover_pages',0)
    if type(external) is not int or external not in (0,1):raise ValueError('external_cover_pages must be 0 or 1')
    if any(p.get('layout') for p in pages if isinstance(p,dict)):
        story=data.get('story')
        if not isinstance(story,dict) or any(not isinstance(story.get(k),str) or not story[k].strip() for k in ('audience','thesis','promise','evidence_basis')):
            raise ValueError('a content-led story contract is required before layout')
    for i,p in enumerate(pages):
        if not isinstance(p,dict) or not isinstance(p.get('title'),str) or not p['title'].strip():raise ValueError('page needs title')
        if len(p['title'])>50 or p['title'].count('\n')>2:raise ValueError('title too long')
        for k in ('text','image','image_alt','source_url','source_label'):
            if k in p and not isinstance(p[k],str):raise ValueError(k+' must be string')
        if len(p.get('text',''))>240:raise ValueError('body too long; split page')
        items=p.get('items',[]);rows=p.get('rows',[])
        if not isinstance(items,list) or len(items)>6 or any(not isinstance(x,str) or len(x)>90 for x in items):raise ValueError('items must be up to 6 short strings')
        if p.get('layout') not in analysis.LAYOUTS and (not isinstance(rows,list) or len(rows)>4 or any(not isinstance(r,list) or not 1<=len(r)<=3 or any(not isinstance(c,str) or len(c)>70 for c in r) for r in rows)):raise ValueError('table limited to 4 rows / 3 columns; split dense tables')
        for k in ('title','text','items','rows','source_label','image_alt'):
            if any(x in str(p.get(k,'')).lower() for x in ('niaos','nia content os')):raise ValueError('private name in publication text')
        for item in p.get('sources',[]):
            if not isinstance(item,dict) or not isinstance(item.get('label'),str) or not isinstance(item.get('url'),str):raise ValueError('sources require label and URL')
            u=urlsplit(item['url'])
            if u.scheme not in ('http','https') or not u.hostname or u.username or u.password:raise ValueError('invalid source URL')
        if p.get('layout') in analysis.LAYOUTS:analysis.validate_page(p)
        elif p.get('layout'):layouts.validate_layout(p)
        if 'proof_pair' in p:
            pair = p['proof_pair']
            if p.get('layout') != 'comparison-matrix' or not isinstance(pair, list) or len(pair) != 2:
                raise ValueError('proof_pair requires two images on a comparison matrix')
            for proof in pair:
                if not isinstance(proof, dict) or any(not isinstance(proof.get(key), str) or not proof[key].strip() for key in ('image', 'label', 'alt')):
                    raise ValueError('proof_pair requires image, label and alt text')
        if p.get('source_url'):
            u=urlsplit(p['source_url'])
            if u.scheme not in ('http','https') or not u.hostname or u.username or u.password or any(c.isspace() for c in p['source_url']):raise ValueError('source requires credential-free HTTP(S) URL')

STYLE='''
:root{--paper:#F7F7F7;--ink:#111111;--muted:#53565B;--grey:#D9DCE0;--pink:#E7CCD9;--white:#FFFFFF;--font:"Helvetica Neue","PingFang SC",sans-serif}
*{box-sizing:border-box}html,body{margin:0;overflow-x:clip}body{background:var(--grey);font-family:var(--font);color:var(--ink)}
.wrapper{position:relative;width:min(100%,1080px);margin:24px auto}.publication-page{position:relative;width:1080px;height:1440px;padding:64px;background:var(--paper);transform-origin:top left;display:flex;flex-direction:column;gap:34px}
h1,p,ol{margin:0}h1{font-size:76px;line-height:1.18;letter-spacing:-2px;font-weight:600;overflow-wrap:anywhere}.body{font-size:46px;line-height:1.55;white-space:pre-line}.header,.footer{font-size:26px;line-height:1.4;color:var(--muted)}.header{display:flex;justify-content:space-between;gap:20px}.footer{margin-top:auto;overflow-wrap:anywhere}.content{display:flex;flex-direction:column;gap:32px;min-width:0}
img{max-width:100%;height:420px;object-fit:contain;display:block}ol{padding-left:52px;font-size:42px;line-height:1.5}li+li{margin-top:20px}table{width:100%;border-collapse:collapse;font-size:36px;line-height:1.45;table-layout:fixed}td{padding:22px 16px;border-bottom:2px solid var(--grey);vertical-align:top;overflow-wrap:anywhere}tr:first-child td{border-top:5px solid var(--ink)}
.surf h1{font-size:88px}.surf .header{border-bottom:6px solid var(--ink);padding-bottom:24px}.surf .content{border-left:8px solid var(--pink);padding-left:30px}
.explain h1{border-left:8px solid var(--pink);padding-left:30px}.explain table{background:var(--white)}
.build .journal{display:grid;grid-template-columns:125px minmax(0,1fr);gap:32px;flex:1;min-height:0}.build .stage{font-size:30px;line-height:1.6;border-top:8px solid var(--pink);padding-top:24px}.build h1{font-size:72px}.build .content{gap:30px}.build ol{list-style-type:decimal}.build img{height:370px}
a{color:inherit}:focus-visible{outline:3px solid var(--ink);outline-offset:4px}body.export .wrapper{width:1080px;margin:0}body.export .publication-page{transform:none!important}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
'''
SCRIPT='''
function drawArgumentGraphs(){
 const ns='http://www.w3.org/2000/svg';
 document.querySelectorAll('.argument-graph').forEach((g,gi)=>{
  const svg=g.querySelector('svg'), W=g.offsetWidth,H=g.offsetHeight; svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.replaceChildren();
  const add=(tag,attrs,parent=svg)=>{const el=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>el.setAttribute(k,v));parent.append(el);return el};
  const defs=add('defs',{}),marker=add('marker',{id:'tip'+gi,viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:7,markerHeight:7,orient:'auto'},defs);add('path',{d:'M 0 0 L 10 5 L 0 10 z',fill:'#53565B'},marker);
  const nodes=Object.fromEntries([...g.querySelectorAll('[data-node-id]')].map(n=>[n.dataset.nodeId,n]));
  JSON.parse(g.dataset.edges).forEach((e,ei)=>{
   const a=nodes[e.from],b=nodes[e.to];if(!a||!b)return;
   let x1=a.offsetLeft+a.offsetWidth/2,y1=a.offsetTop+a.offsetHeight,x2=b.offsetLeft+b.offsetWidth/2,y2=b.offsetTop;
   if(a.offsetTop===b.offsetTop){const right=b.offsetLeft>a.offsetLeft;x1=a.offsetLeft+(right?a.offsetWidth:0);x2=b.offsetLeft+(right?0:b.offsetWidth);y1=a.offsetTop+a.offsetHeight/2;y2=b.offsetTop+b.offsetHeight/2;}
   else if(b.offsetTop<a.offsetTop){y1=a.offsetTop;y2=b.offsetTop+b.offsetHeight;}
   const path=add('path',{d:`M${x1},${y1} L${x2},${y2}`,stroke:'#53565B','stroke-width':2,fill:'none','marker-end':`url(#tip${gi})`});
   if(e.type==='hypothesis')path.setAttribute('stroke-dasharray','7 6');
   const types={supports:'支持',contradicts:'反证',enables:'促成',constrains:'限制',sequence:'先后',hypothesis:'假设',causes:'因果'};
   const text=add('text',{x:(x1+x2)/2,y:(y1+y2)/2-8,'text-anchor':'middle',class:'graph-label'});text.textContent=types[e.type]+' · '+e.source_ids.join('/');const second=add('tspan',{x:(x1+x2)/2,dy:25},text);second.textContent=e.label;
  });
 });
 document.querySelectorAll('[data-ip-target]').forEach(c=>{const article=c.closest('article');const node=[...article.querySelectorAll('[data-node-id]')].find(n=>n.dataset.nodeId===c.dataset.ipTarget);if(node)node.setAttribute('data-ip-highlight','true');});
}
window.addEventListener('load',drawArgumentGraphs);document.fonts.ready.then(drawArgumentGraphs);

if(new URLSearchParams(location.search).get('export')==='1')document.body.classList.add('export');
else{document.querySelectorAll('.wrapper').forEach(w=>{const p=w.firstElementChild;const fit=()=>{const s=Math.min(1,w.clientWidth/1080);p.style.transform='scale('+s+')';w.style.height=(1440*s)+'px'};new ResizeObserver(fit).observe(w);fit()})}
'''

EDITORIAL_LAYOUTS = analysis.LAYOUTS | {'action-sheet'}


def visual_profile(page, default):
    profile = page.get('visual_profile', default)
    if profile in ('default', None):
        profile = 'nia-editorial'
    if profile == 'nia-editorial':
        return 'soft-editorial' if page.get('layout') in EDITORIAL_LAYOUTS else 'editorial-compat'
    if profile == 'soft-editorial' and page.get('layout') not in EDITORIAL_LAYOUTS:
        raise ValueError(f"soft-editorial does not support {page.get('layout')!r}; use nia-editorial")
    if profile not in ('soft-editorial', 'legacy'):
        raise ValueError(f'Unknown visual profile: {profile!r}')
    return profile


def page_html(p,index,series,phase,input_dir,profile=None):
    if series == "surf" and p.get("ip"):
        from control import surf_identity
        _, asset = surf_identity(review=phase == "template")
        p = dict(p, ip=dict(p["ip"], variant="NeoOS2", image=str(asset)) if asset else None)
    if profile is None:
        profile = visual_profile(p, 'nia-editorial')
    if profile == 'soft-editorial':
        from editorial_visuals import render_page
        return render_page(p,index,series,phase,input_dir)
    result = base_page_html(p,index,series,phase,input_dir)
    if profile == 'editorial-compat':
        return result.replace('<article class="publication-page ', '<article class="publication-page nia-editorial-compat ', 1)
    return result


def base_page_html(p,index,series,phase,input_dir):
    if p.get('layout') in analysis.LAYOUTS:
        return analysis.render_page(p,index,series,phase,input_dir)
    if p.get('layout'):
        return layouts.render_layout(p,index,series,phase,input_dir)
    title='<h1>'+e(p['title']).replace('\n','<br>')+'</h1>'
    content=''
    if p.get('image'):
        path=(input_dir/p['image']).resolve()
        if not path.is_file() or path.suffix.lower() not in MIME:raise ValueError('unsupported or missing image')
        encoded=base64.b64encode(path.read_bytes()).decode()
        content+='<img src="data:'+MIME[path.suffix.lower()]+';base64,'+encoded+'" alt="'+e(p.get('image_alt','原始资料'))+'">'
    if p.get('text'):content+='<p class="body">'+e(p['text'])+'</p>'
    if p.get('rows'):content+='<table aria-label="'+e(p['title'])+'"><tbody>'+''.join('<tr>'+''.join('<td>'+e(c)+'</td>' for c in row)+'</tr>' for row in p['rows'])+'</tbody></table>'
    if p.get('items'):content+='<ol>'+''.join('<li>'+e(x)+'</li>' for x in p['items'])+'</ol>'
    header='<header class="header"><span>'+NAMES[series]+'</span><span>'+PHASE[phase]+'</span></header>'
    source=('<a href="'+e(p['source_url'])+'">'+e(p.get('source_label') or p['source_url'])+'</a>') if p.get('source_url') else 'Nia / AI Product Builder'
    if p.get('sources'):source=' / '.join('<a href="'+e(x['url'])+'">'+e(x['label'])+'</a>' for x in p['sources'])
    footer='<footer class="footer">'+source+'</footer>'
    if series=='build':body=header+'<div class="journal"><aside class="stage">'+PHASE[phase]+'</aside><div class="content">'+title+content+'</div></div>'+footer
    else:body=header+title+'<div class="content">'+content+'</div>'+footer
    return '<div class="wrapper"><article class="publication-page '+series+'" data-page="'+str(index)+'">'+body+'</article></div>'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--output',required=True);ap.add_argument('--medium',choices=['image','video'],default='image');args=ap.parse_args()
    src=Path(args.input).resolve();out=Path(args.output).resolve();data=json.loads(src.read_text());validate(data)
    if data['phase'] != 'template' and not data.get('research_bundle'):
        raise ValueError('research_bundle_required_before_html')
    if data.get('research_bundle'):
        from control import check_research_file,resolve_path
        bundle,check=check_research_file(resolve_path(data['research_bundle'],src.parent))
        if check['status']!='PASS':raise ValueError('research bundle failed: '+str(check['errors']))
        if bundle['series']!=data['series']:raise ValueError('research bundle series mismatch')
        if data['phase'] != 'template':
            from research_desk import check_copy, digest
            sources = {s['id']: s for s in bundle['sources']}
            claims = {c['id']: c for c in bundle['claims']}
            if len(data['pages']) != len(bundle['pages']):
                raise ValueError('research_page_count_mismatch')
            for page, binding in zip(data['pages'], bundle['pages']):
                tied = [claims[k] for k in binding['claim_ids']]
                refs = {k for c in tied for k in c['source_ids']}
                urls = {sources[k]['url'] for k in refs}
                shown = {s['url'] for s in page.get('sources', [])}
                if page.get('source_url'):
                    shown.add(page['source_url'])
                if not refs or not shown.issubset(urls) or page['title'] != binding['role']:
                    raise ValueError('research_page_binding_mismatch')
                visible = json.dumps(page, ensure_ascii=False)
                if not all(c['text'] in visible for c in tied):
                    raise ValueError('research_claim_text_changed')
                check_copy(visible, ' '.join(sources[k]['summary'] for k in refs))
            review_sha = digest([bundle,data])
    protected={src}|({resolve_path(data['research_bundle'],src.parent)} if data.get('research_bundle') else set())|{(src.parent/p['image']).resolve() for p in data['pages'] if p.get('image')}
    if protected.intersection({out/'publication.html',out/'manifest.json'}):raise ValueError('output would overwrite input')
    profiles = [visual_profile(p, data.get('visual_profile', 'nia-editorial')) for p in data['pages']]
    skin_style = ''
    if any(p.get('proof_pair') and profile != 'soft-editorial' for p, profile in zip(data['pages'], profiles)):
        raise ValueError('proof_pair requires editorial rendering')
    if 'soft-editorial' in profiles:
        from editorial_visuals import STYLE as skin_style
    if 'editorial-compat' in profiles:
        skin_style += (Path(__file__).resolve().parents[1] / 'assets/editorial-compat.css').read_text()
    height=1920 if args.medium=='video' else 1440
    pages=''.join(page_html(p,i+1,data['series'],data['phase'],src.parent,profile)
                  for i,(p,profile) in enumerate(zip(data['pages'],profiles)))
    document='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+NAMES[data['series']]+'</title><style>'+(STYLE+layouts.STYLE+analysis.STYLE+skin_style).replace('height:1440px','height:'+str(height)+'px')+'</style></head><body>'+pages+'<script>'+SCRIPT.replace('1440*s',str(height)+'*s')+'</script></body></html>'
    out.mkdir(parents=True,exist_ok=True);(out/'publication.html').write_text(document)
    manifest={'series':data['series'],'phase':data['phase'],'visual_profile':data.get('visual_profile','nia-editorial'),'rendered_profiles':profiles,'page_count':len(data['pages']),'external_cover_pages':data.get('external_cover_pages',0),'publication_page_count':len(data['pages'])+data.get('external_cover_pages',0),'canvas_width':1080,'canvas_height':height,'medium':args.medium,'contains_embedded_local_images':any(p.get('image') or p.get('photo') or p.get('ip') or p.get('proof_pair') or any(x.get('image') for x in p.get('panels',[])) for p in data['pages']),'local_only_photo':any(p.get('image') or p.get('photo') or any(x.get('image') for x in p.get('panels',[])) for p in data['pages']),'status':'html_generated_not_browser_verified','image_provenance':'local_originals_or_declared_generated_ip; see input spec','public_release':'unverified'}
    if data['phase'] != 'template':
        manifest['editorial_sha256']=review_sha
    (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));print(json.dumps(manifest))

if __name__=='__main__':main()

"""Capture real Chromium pixels; technical QA is distinct from editorial approval."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

def export(directory,kind):
    root=Path(directory).resolve()
    filename='cover.html' if kind=='cover' else 'publication.html'
    manifest=json.loads((root/'manifest.json').read_text())
    report={'browser':'Playwright Chromium','kind':kind,'technical_status':'FAIL','editorial_approval':'UNVERIFIED','responsive':[],'pages':[],'errors':[]}
    width=manifest.get('canvas_width',1080);height=manifest.get('canvas_height',1440)
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        page=browser.new_page(viewport={'width':width,'height':height},device_scale_factor=1)
        page.on('pageerror',lambda x:report['errors'].append(str(x)))
        page.goto((root/filename).as_uri()+'?export=1',wait_until='load');page.evaluate('document.fonts.ready')
        selector='.cover' if kind=='cover' else '.publication-page'
        count=page.locator(selector).count()
        if count<1:raise ValueError('no export canvas')
        for i in range(count):
            canvas=page.locator(selector).nth(i)
            check=canvas.evaluate('''c=>{const r=c.getBoundingClientRect();return {width:r.width,height:r.height,overflow:[...c.querySelectorAll('*')].filter(x=>((x.children.length===0&&x.textContent.trim())||x.matches('h1,p,li,td,header,footer'))).filter(x=>{const b=x.getBoundingClientRect();return b.width&&b.height&&(b.left<r.left-1||b.right>r.right+1||b.top<r.top-1||b.bottom>r.bottom+1||x.scrollWidth>x.clientWidth+2||(getComputedStyle(x).maxHeight!=='none'&&x.scrollHeight>parseFloat(getComputedStyle(x).maxHeight)+2))}).map(x=>x.textContent.slice(0,100)),images:[...c.querySelectorAll('img')].map(x=>({ok:x.complete&&x.naturalWidth>0,alt:x.alt}))}}''')
            if check['overflow'] or any(not x['ok'] for x in check['images']) or round(check['width'])!=width or round(check['height'])!=height:
                report['pages'].append(check);(root/'browser-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));raise ValueError('export overflow/image/canvas failure: '+str(check))
            name='cover.png' if kind=='cover' else 'page-'+str(i+1).zfill(2)+'.png'
            canvas.screenshot(path=str(root/name));check['file']=name;report['pages'].append(check)
        for w in (270,320,375,414,768,1280,1440,1920):
            page.set_viewport_size({'width':w,'height':max(360,round(height*w/width))})
            page.goto((root/filename).as_uri(),wait_until='load');page.evaluate('document.fonts.ready');page.wait_for_timeout(60)
            check=page.evaluate('''()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,overflow:document.documentElement.scrollWidth>innerWidth+1,scale:document.querySelector('.cover,.publication-page').getBoundingClientRect().width})''')
            report['responsive'].append(check)
            if check['overflow']:raise ValueError('horizontal overflow '+str(check))
            if w==270:
                for i in range(count):
                    name='thumbnail.png' if kind=='cover' else 'thumbnail-'+str(i+1).zfill(2)+'.png'
                    page.locator(selector).nth(i).screenshot(path=str(root/name))
        browser.close()
    if report['errors']:raise ValueError(report['errors'])
    report['technical_status']='PASS';(root/'browser-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    manifest['status']='browser_technical_checks_passed';manifest['editorial_approval']='unverified';manifest['public_release']='unverified';(root/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    print(json.dumps({'directory':str(root),'canvases':count,'technical_status':'PASS','editorial_approval':'UNVERIFIED'}))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--directory',required=True);ap.add_argument('--kind',choices=['cover','publication'],default='cover');a=ap.parse_args();export(a.directory,a.kind)

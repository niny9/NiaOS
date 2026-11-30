import asyncio,json,hashlib
from pathlib import Path
from playwright.async_api import async_playwright
h=Path(__file__).resolve().parents[1]/'benchmarks/hfe'
async def main():
 async with async_playwright() as p:
  browser=await p.chromium.launch(headless=True)
  rows=[]
  for w,hh in [(1440,900),(1280,800),(1920,1080),(390,844)]:
   page=await browser.new_page(viewport={'width':w,'height':hh},device_scale_factor=1)
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   await page.goto((h/'hfe.html').as_uri());await page.evaluate('document.fonts.ready');await page.wait_for_timeout(150)
   for i in range(8):
    await page.evaluate('(i)=>window.showSlide(i)',i);await page.wait_for_timeout(70)
    d=await page.evaluate("""()=>{const s=document.querySelector('.slide.active'),b=s.getBoundingClientRect(),n=document.querySelector('.nav-footer').getBoundingClientRect(),source=s.querySelector('.source').getBoundingClientRect();return {page:window.currentSlide+1,stage:{x:b.x,y:b.y,w:b.width,h:b.height},overflow:[...s.querySelectorAll('h1,h2,p,button,input,figure,.constructed,.sample-results,.interactive-result')].filter(e=>e.getBoundingClientRect().bottom>(innerWidth>700?source.top-12:b.bottom-12)&&getComputedStyle(e).display!=='none'&&e.getBoundingClientRect().height>0).map(e=>({text:e.innerText.slice(0,90),bottom:e.getBoundingClientRect().bottom})),overlaps:[...s.querySelectorAll('button')].filter(e=>getComputedStyle(e).visibility!=='hidden').flatMap(button=>[...s.querySelectorAll('h1,h2,p,figcaption,.sample-results strong,.sample-results small')].filter(e=>!e.contains(button)&&!button.contains(e)&&e.getBoundingClientRect().height>0).filter(e=>{const a=button.getBoundingClientRect(),b=e.getBoundingClientRect();return Math.min(a.right,b.right)-Math.max(a.left,b.left)>2&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>2}).map(e=>({button:button.innerText,text:e.innerText.slice(0,70)}))),images:[...s.querySelectorAll('img')].map(e=>({src:e.getAttribute('src'),ok:e.complete&&e.naturalWidth>0})),horizontalOverflow:document.documentElement.scrollWidth>innerWidth}}""")
    d.update(viewport=[w,hh]);rows.append(d)
    out=h/'renders/aesthetic-final';out.mkdir(parents=True,exist_ok=True)
    if w>700 or i==0:await page.screenshot(path=str(out/(f'{w}x{hh}-{i+1}.png' if w>700 else f'{w}x{hh}-full.png')),full_page=w<701)
   rows.append({'viewport':[w,hh],'js_errors':errors});await page.close()
  await browser.close()
 (h/'aesthetic-browser-qa.json').write_text(json.dumps({'html_sha256':hashlib.sha256((h/'hfe.html').read_bytes()).hexdigest(),'tokens_sha256':hashlib.sha256((h/'tokens.css').read_bytes()).hexdigest(),'rows':rows},ensure_ascii=False,indent=2))
 print(json.dumps([x for x in rows if x.get('overflow') or x.get('overlaps') or x.get('horizontalOverflow') or x.get('js_errors')],ensure_ascii=False)[:4500])
asyncio.run(main())

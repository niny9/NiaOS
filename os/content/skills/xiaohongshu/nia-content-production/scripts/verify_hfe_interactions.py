import asyncio,json,hashlib,math
from pathlib import Path
from playwright.async_api import async_playwright
h=Path(__file__).resolve().parents[1]/'benchmarks/hfe'
async def main():
 checks=[]
 async with async_playwright() as p:
  b=await p.chromium.launch(headless=True)
  c=await b.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce')
  await c.route('http://**/*',lambda r:r.abort());await c.route('https://**/*',lambda r:r.abort())
  page=await c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  await page.goto((h/'hfe.html').as_uri()+'#4')
  assert await page.evaluate('currentSlide')==3;checks.append('initial hash preserved')
  await page.keyboard.press('ArrowRight');assert await page.evaluate('currentSlide')==4
  await page.go_back();assert await page.evaluate('currentSlide')==3;checks.append('keyboard / history navigation')
  await page.evaluate('showSlide(2)')
  for count in range(7):
   await page.locator('#correct-slider').fill(str(count));expected=(math.comb(count,4)/15 if count>=4 else 0)**4*100
   assert abs(float((await page.locator('#prob-family').inner_text()).strip('%'))-expected)<0.006
   assert await page.locator('.grid-item').count()==24
  checks.append('all seven finite-pool demonstration states agree with independent combinatorics')
  await page.locator('#correct-slider').fill('5');await page.locator('#correct-slider').focus();await page.keyboard.press('ArrowRight');assert await page.evaluate('currentSlide')==2;checks.append('slider keys do not turn pages')
  await page.locator('#research-open').click();assert await page.locator('#research-dialog').evaluate('(e)=>e.open')
  await page.keyboard.press('ArrowRight');assert await page.evaluate('currentSlide')==2
  await page.keyboard.press('Escape');assert await page.locator('#research-open').evaluate('(e)=>e===document.activeElement');checks.append('research dialog blocks background navigation and returns focus')
  await page.evaluate('showSlide(1)');await page.locator('#answer-toggle').click();assert await page.locator('#answer').is_visible();await page.locator('#answer-toggle').click();assert not await page.locator('#answer').is_visible();checks.append('paper answer reveal')
  await page.locator('[data-image]').first.click();assert await page.locator('#modal-img').evaluate('(e)=>e.complete&&e.naturalWidth>0')
  await page.locator('#zoom-btn').click();assert await page.locator('#image-scroll').evaluate('(e)=>e.classList.contains("zoomed")')
  await page.keyboard.press('Escape');assert await page.locator('[data-image]').first.evaluate('(e)=>e===document.activeElement');checks.append('original-image zoom / escape / focus return')
  await page.evaluate('showSlide(6)');await page.locator('[data-check="exist"]').click();assert '误判通过' in await page.locator('#validation-result').inner_text();await page.locator('[data-check="date"]').click();assert '拦截' in await page.locator('#validation-result').inner_text();checks.append('constructed validator detects changed date criterion')
  await page.locator('#record-btn').click();assert await page.locator('.nav-footer').evaluate('(e)=>getComputedStyle(e).visibility')=='hidden';assert await page.locator('.slide.active .source').is_visible();await page.keyboard.press('Escape');assert await page.locator('.nav-footer').is_visible();checks.append('recording mode preserves provenance and Escape restores controls')
  await page.set_viewport_size({'width':390,'height':844});assert await page.locator('.slide:visible').count()==8;assert await page.locator('.slide[inert]').count()==0
  assert await page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert await page.locator('.slide p').first.evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)')>=19;checks.append('mobile shows all eight pages with readable body / no horizontal overflow')
  await page.set_viewport_size({'width':1440,'height':900});await page.wait_for_function("document.querySelectorAll('.slide[inert]').length===7");assert await page.locator('.slide:visible').count()==1;assert await page.locator('.slide[inert]').count()==7;checks.append('resize restores desktop visibility and inert state')
  assert not errors;checks.append('no JavaScript errors; images load with external network blocked')
  await b.close()
 result={'html_sha256':hashlib.sha256((h/'hfe.html').read_bytes()).hexdigest(),'tokens_sha256':hashlib.sha256((h/'tokens.css').read_bytes()).hexdigest(),'checks':checks,'status':'PASS','scope':'technical interactions only; not aesthetic or author approval'}
 (h/'interaction-qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
asyncio.run(main())

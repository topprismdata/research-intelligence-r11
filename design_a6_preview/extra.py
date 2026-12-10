from playwright.sync_api import sync_playwright
from pathlib import Path
import json, datetime
D=Path('/mnt/data/roi_a4_review'); ROOT=D.parent

def measure(p,selectors):
 return p.evaluate('''(selectors)=>selectors.map(sel=>{let e=document.querySelector(sel);if(!e)return {selector:sel,missing:true};let s=getComputedStyle(e),r=e.getBoundingClientRect(),q=e,background='rgba(0, 0, 0, 0)';while(q){let c=getComputedStyle(q).backgroundColor;if(c!=='rgba(0, 0, 0, 0)'&&c!=='transparent'){background=c;break}q=q.parentElement};function lum(c){let t=c.match(/[\\d.]+/g).slice(0,3).map(Number).map(x=>{x/=255;return x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*t[0]+.7152*t[1]+.0722*t[2]};let a=lum(s.color),b=lum(background);return {selector:sel,text:e.innerText.slice(0,150),fg:s.color,bg:background,ratio:(Math.max(a,b)+.05)/(Math.min(a,b)+.05),font:s.fontSize,weight:s.fontWeight,rect:{x:r.x,y:r.y,w:r.width,h:r.height},visible:r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth}})''',selectors)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']); results=[]
 for n,src in [('A1',ROOT/'ROI_R12_Design_A_Prototype.html'),('A3',D/'A3_baseline.html'),('A6',D/'A6.html')]:
  c=b.new_context(viewport={'width':1440,'height':900},device_scale_factor=1);c.route('http**',lambda r:r.abort());p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  entry='file://';attempt=None
  try:
   p.goto(src.as_uri(),wait_until='load',timeout=5000);p.locator('#a-title').wait_for(timeout=3000)
  except Exception as e:
   attempt=str(e);entry='set_content';p.close();p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(src.read_text(),wait_until='load')
  p.evaluate('document.fonts.ready');assert p.locator('.agent').is_hidden()
  home=measure(p,['#a-title','.a-hold','.a-hold b','.a-table .a-name','.a-table .a-status','.a-table .a-sub','.a-table .a-date','.a-row-next','.a-preview h2','.a-preview .a-primary','.a-foot']);heights=p.locator('.a-table tbody tr').evaluate_all('(els)=>els.map(e=>e.getBoundingClientRect().height)')
  p.locator('#a-row-O002').click();p.locator('#a-priority').select_option('重点');p.locator('#a-row-O002').click();p.get_by_role('button',name='打开完整证据　→').click(); assert p.locator('.agent').is_hidden();detail=measure(p,['#a-title','.a-detail-content .a-status','.a-detail-content .a-date','.a-detail-content a','.a-detail-content .a-callout b','.a-detail-content .a-callout p','.a-detail-content dd','.a-detail-content .a-sub']);
  p.locator('#a-back').click();assert p.locator('#a-priority').input_value()=='重点' and p.evaluate('document.activeElement.id')=='a-row-O002';p.keyboard.press('Tab');p.keyboard.press('Shift+Tab'); focus=p.evaluate('({id:document.activeElement.id,outline:getComputedStyle(document.activeElement).outline,focusVisible:document.activeElement.matches(":focus-visible")})');p.screenshot(path=str(D/f'{n}_focus_1440x900.png'))
  p.locator('#a-search').fill('zzzzzzzzzzzz');assert p.get_by_text('没有符合筛选条件的记录',exact=True).is_visible();p.screenshot(path=str(D/f'{n}_empty_1440x900.png'));p.get_by_role('button',name='清除筛选条件' if False else '清除筛选',exact=True).click();assert p.locator('#a-count').inner_text()=='24 / 24';p.screenshot(path=str(D/f'{n}_all_1440x900.png'));all_heights=p.locator('.a-table tbody tr').evaluate_all('(els)=>els.map(e=>e.getBoundingClientRect().height)');
  p.close();p=c.new_page();p.set_viewport_size({'width':390,'height':844});p.set_content(src.read_text(),wait_until='load');p.locator('#a-row-O002').click();p.get_by_role('button',name='打开完整证据　→').click();mobile=measure(p,['nav','.top','.tabs','#a-title','.a-hold','.a-mobile-detail','.a-detail-content .a-status','.a-detail-content .a-date','.a-detail-content a']);p.screenshot(path=str(D/f'{n}_mobile_extra_390x844.png'))
  results.append(dict(variant=n,entry=entry,file_attempt_error=attempt,home=home,detail=detail,mobile=mobile,home_row_heights=heights,all_row_heights=all_heights,focus=focus,agent_default_closed=True,errors=errors,time=datetime.datetime.now(datetime.timezone.utc).isoformat()));c.close()
 b.close()
(D/'extra_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print(json.dumps([{k:r[k] for k in ['variant','entry','file_attempt_error','home_row_heights','all_row_heights','focus','errors']} for r in results],ensure_ascii=False,indent=2))

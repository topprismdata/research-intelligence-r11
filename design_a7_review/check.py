from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json,hashlib
src=Path(sys.argv[1]); out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True); results=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);print(b.version)
 for width,height in [(390,844),(1024,768),(1440,900)]:
  c=b.new_context(viewport={'width':width,'height':height});c.route('http**',lambda r:r.abort());p=c.new_page();p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  def start():
   global p
   p.close();p=c.new_page();p.set_default_timeout(5000);p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(src.read_text(),wait_until='load')
  def key(sel):
   x=p.locator(sel).first;x.focus();x.press('Enter')
  def focus():return p.evaluate('''()=>{let e=document.activeElement,r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,t=document.elementFromPoint(x,y);return {id:e.id,tag:e.tagName,text:e.innerText?.slice(0,80),rect:[r.x,r.y,r.width,r.height],visible:e!==document.body&&r.width>0&&r.height>0&&r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight&&x>=0&&x<innerWidth&&y>=0&&y<innerHeight&&(t===e||e.contains(t)),outline:getComputedStyle(e).outline,agent:!!e.closest('.agent')}}''')
  def check(name,fn):
   try: a=fn();results.append(dict(viewport=[width,height],test=name,**a));print(width,name,a['pass'])
   except Exception as e:results.append(dict(viewport=[width,height],test=name,**{'pass':False,'error':str(e)}));print(width,name,'ERROR',str(e)[:150])
  def snap(name):
   if width==1440 or (width==390 and name=='detail'):p.screenshot(path=str(out/f'{name}_{width}x{height}.png'))
  def home(sel):
   start();snap('today');key(sel);f=focus();return {'pass':f['visible'] and p.locator('#a-title').inner_text()=='候选列表','focus':f}
  check('home header Enter',lambda:home('.a-topline button'))
  check('home preview Enter',lambda:home('.a-preview .a-primary'))
  def nav():
   start();key('.navbtn[title="机会管理"]');f=focus();return {'pass':f['visible'] and p.locator('#a-title').inner_text()=='候选列表','focus':f}
  check('navigation Enter',nav)
  def detail():
   start();key('.a-topline button');p.locator('#a-priority').select_option('重点');p.locator('#a-row-O002').click();snap('list');key('.a-preview .a-primary');snap('detail')
  def back(close):
   detail();key('[aria-label="关闭 O002"]' if close else '#a-back');f=focus();snap('focus');return {'pass':f['visible'] and p.locator('#a-priority').input_value()=='重点' and p.locator('#a-count').inner_text()=='2 / 24','focus':f,'filter':p.locator('#a-priority').input_value()}
  check('explicit return',lambda:back(False));check('active tab close',lambda:back(True))
  def empty():
   start();key('.a-topline button');p.locator('#a-search').fill('zzzzzzzz');snap('empty');key('.a-empty button');f=focus();return {'pass':f['visible'] and p.locator('#a-count').inner_text()=='24 / 24','focus':f}
  check('empty clear',empty)
  def agent():
   detail();key('.a-topline button');steps=[focus()];
   for _ in range(12):p.keyboard.press('Tab');steps.append(focus())
   p.keyboard.press('Escape');f=focus();return {'pass':all(x['agent'] and x['visible'] for x in steps) and f['visible'] and not f['agent'] and p.locator('.agent').is_hidden(),'steps':steps,'after':f}
  check('agent modal focus Escape',agent)
  def closeAgent(which):
   detail();trigger=p.locator('.a-topline button');trigger.focus();trigger.press('Enter');p.keyboard.press('Shift+Tab');first=focus();
   if which=='button':key('.agenttop button')
   else:p.keyboard.press('Escape')
   f=focus();return {'pass':first['agent'] and first['visible'] and f['visible'] and f['text'].strip()=='询问当前记录' and p.locator('.agent').is_hidden(),'before':first,'after':f}
  check('Agent close button trigger restoration',lambda:closeAgent('button'));check('Agent Escape trigger restoration',lambda:closeAgent('escape'))
  def absent():
   detail();key('#a-back');p.locator('#a-search').fill('zzzzzzzz');assert p.locator('#a-count').inner_text()=='0 / 24';key('#tabs .worktab .link');key('[aria-label="关闭 O002"]');f=focus();return {'pass':f['visible'] and p.locator('#a-count').inner_text()=='0 / 24' and '尚未选中候选' in p.locator('#a-preview').inner_text(),'focus':f}
  check('close absent record fallback',absent)
  def scrollBack(close):
   start();key('.a-topline button');p.locator('#a-row-O007').click();before=p.locator('#a-table-wrap').evaluate('(e)=>e.scrollTop');outer=p.locator('#body').evaluate('(e)=>e.scrollTop');key('#a-row-O007 + .a-row-meta .a-row-action');key('[aria-label="关闭 O007"]' if close else '#a-back');after=p.locator('#a-table-wrap').evaluate('(e)=>e.scrollTop');outer2=p.locator('#body').evaluate('(e)=>e.scrollTop');f=focus();return {'pass':f['visible'] and f['id']=='a-row-O007' and ((before>0 and abs(before-after)<=2) or (outer>0 and abs(outer-outer2)<=100)),'table_scroll':[before,after],'body_scroll':[outer,outer2],'focus':f}
  if width==1440:check('nonzero scroll explicit return',lambda:scrollBack(False));check('nonzero scroll active close',lambda:scrollBack(True))
  def geometry():
   start();rects=p.locator('.a-table tbody tr').evaluate_all('(es)=>es.map(e=>{let r=e.getBoundingClientRect();return [r.top,r.bottom]})');home=p.evaluate('({width:innerWidth,doc:document.documentElement.scrollWidth,body:document.querySelector("#body").scrollWidth,client:document.querySelector("#body").clientWidth})');
   detail();geo=p.evaluate('({width:innerWidth,doc:document.documentElement.scrollWidth,body:document.querySelector("#body").scrollWidth,client:document.querySelector("#body").clientWidth})');return {'pass':home['width']==home['doc'] and geo['width']==geo['doc'] and home['body']==home['client'] and geo['body']==geo['client'] and (width!=1440 or all(r[0]>=0 and r[1]<=height for r in rects)),'home':home,'detail':geo,'home_rows':rects}
  check('geometry and 6 home rows',geometry)
  print('errors',errors);results.append({'viewport':[width,height],'test':'page errors','pass':not errors,'errors':errors});c.close()
 b.close()
(out/'results.json').write_text(json.dumps({'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'entry':'set_content','results':results},ensure_ascii=False,indent=2))

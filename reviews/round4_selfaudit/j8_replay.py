import json, hashlib, datetime, subprocess, re, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
branches=[('DISCOVERED','EXPIRED'),('SCREENED','DECLINED'),('SCREENED','EXPIRED'),('SELECTED','EXPIRED')]+[(s,'TERMINATED') for s in ['AUTHORIZED','TEAM_CONFIRMED','ACTIVE','DELIVERED','EVALUATED','REHEARSED']]
rows=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for v in (11,12):
  f=root/f'ROI_R{v}_package'/f'Research_Intelligence_R{v}_Prototype.html'; html=f.read_bytes(); js=re.findall(r'<script[^>]*>(.*?)</script>',html.decode(),re.S)[0]
  with tempfile.TemporaryDirectory() as tmp:
   j=Path(tmp)/'script.js';j.write_text(js); node=subprocess.run(['node','--check',str(j)],capture_output=True,text=True)
  for i,(s,t) in enumerate(branches,1):
   tid=f'ROI-R{v}-R4-EXIT-{i:02}'; src='DEMO-'+s; target='DEMO-'+t; errors=[]; console=[]; stamp=now(); p=b.new_page(viewport={'width':1536,'height':1024});p.route('**/*',lambda r:r.abort());p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda m:console.append({'type':m.type,'text':m.text}));log={'test_id':tid,'time':stamp,'setup':'direct JS synthetic source-state injection; not preceding UI path','selector':'button role / exact name: 模拟 '+target,'source':src,'target':target,'node_exit':node.returncode,'node_stderr':node.stderr}; rc=1
   try:
    p.set_content(html.decode(),wait_until='load');p.evaluate('''src=>{mode='demo';let x=LK[0];x.state=src;x.result=null;x.events=[];route='lifecycle';lifecycleId=x.id;render()}''',src)
    log['before']=p.evaluate('''()=>({state:LK[0].state,events:LK[0].events})'''); loc=p.get_by_role('button',name='模拟 '+target,exact=True);log['selector_count']=loc.count();log['onclick']=loc.get_attribute('onclick');loc.click(timeout=3000)
    log['after_click']=p.evaluate('''()=>({state:LK[0].state,events:LK[0].events,terminal_text:document.body.innerText.includes('演练终态')})''');p.evaluate('''()=>lcStep(LK[0].id,LK[0].state,'NEXT')''');log['after_next']=p.evaluate('''()=>({state:LK[0].state,events:LK[0].events})'''); a=log['after_click'];e=a['events'];assert log['before']['state']==src and a['state']==target and len(e)==1 and e[0]['from']==src and e[0]['to']==target and e[0]['mode']=='SIMULATED' and a['terminal_text'] and log['after_next']['state']==target and log['after_next']['events']==e and not errors and node.returncode==0;rc=0
   except Exception as e:log['exception']=repr(e)
   finally:
    log['page_errors']=errors;log['console']=console;log['exit_status']=rc;p.close()
   lf=out/(tid+'.json');lf.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n');rows.append({'test_id':tid,'WP':'UNKNOWN (local prototype self-test; no authorized TRS WP binding)','protocol_version':'Round4 exit replay v1; D12 evidence field structure; not a D12 gate','source_revision':sha(html),'environment_identity':f'Chromium {b.version}; Playwright set_content; 1536x1024; network aborted; current developer session','branch':[src,target],'expected':{'state':target,'one_event_from':src,'one_event_to':target,'terminal_no_change':True,'page_errors':[]},'actual':{k:log.get(k) for k in ('before','selector_count','onclick','after_click','after_next','page_errors','exception')},'exit_status':rc,'raw_artifact':lf.name,'raw_artifact_sha256':sha(lf.read_bytes()),'time':stamp,'limitations':'direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution','executor':'current ChatGPT developer self-audit session; human identity not asserted','independent_reviewer':'UNASSIGNED','status':'PASS_REPORTED' if rc==0 else 'FAIL_REPORTED'})
 b.close()
(out/'j8_results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n');print('rows',len(rows),'passed',sum(r['exit_status']==0 for r in rows));sys.exit(int(any(r['exit_status'] for r in rows)))

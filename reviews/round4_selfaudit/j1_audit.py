import json,sys,hashlib,collections,csv,re
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
D=lambda p:json.JSONDecoder().raw_decode(p.read_text().split('const D=',1)[1])[0]
H={v:next((root/'r3').rglob(f'*R{v}_Prototype.html')) for v in (10,11,12)}
C={v:next((root/'r3').rglob(f'*R{v}_Browser_Checks.json')) for v in (10,11,12)}
O={10:root/'orig10',11:root/'orig11',12:root/'r1/ROI_R12_package'}
orig={v:O[v]/f'ROI_R{v}_Browser_Checks.json' for v in O}; origH={v:next(O[v].glob(f'*R{v}_Prototype.html')) for v in O}
Dcur={v:D(H[v]) for v in H}; Dold={v:D(origH[v]) for v in H}
R=Dcur[12]; old=Dold[11]; seed=R['seed']['opportunities']; e=R['r12']; p12=H[12].parent
reg=read(p12/'ROI_R12_Opportunity_Registry.json'); market=read(p12/'ROI_R12_Market_Evidence.json'); snap=read(p12/'ROI_R12_Snapshot.json')
# Each probe has an explicit narrow condition. It is new observation, never proof that historical execution happened.
static={
(10,17):(Dcur[10]['seed']==Dold[10]['seed']==read(O[10]/'ROI_Opportunity_Seed_v0.1.json'),'D.seed == original HTML seed == original seed JSON'),
(11,2):(len(read(H[11].parent/'ROI_R11_Knowledge_Seed.json'))==9 if isinstance(read(H[11].parent/'ROI_R11_Knowledge_Seed.json'),list) else False,'knowledge seed file'),
(11,11):(bool(re.search(r"id:'DEMO-LC1'.*?id:'DEMO-LC2'",H[11].read_text())),'two synthetic IDs only; independent real candidates not asserted'),
(11,18):(Dcur[11]['metrics']==Dold[10]['metrics'] and len(Dcur[11]['metrics'])==43,'D.metrics exact equality to original R10, count 43'),
(12,1):(seed[:15]==old['seed']['opportunities'],'D.seed.opportunities[0:15] exact dict equality to original R11'),
(12,2):(R['sources']==old['sources'] and R['metrics']==old['metrics'],'D.sources,D.metrics exact equality to original R11'),
(12,3):(all(R[k]==old[k] for k in ('execution','workforce','decision')),'D.execution/workforce/decision exact equality to original R11; not executable behavior'),
(12,4):(len(seed)==len(set(x['opportunity_id'] for x in seed))==24,'D.seed.opportunities unique IDs/count 24'),
(12,5):(all(x['eligibility']=='UNKNOWN' and all(x.get(k) is None for k in ('project_id','team_id','actual_progress','actual_cost','actual_receipt')) for x in seed),'24 UNKNOWN, five actual/project/team fields null per row; external authenticity not tested'),
(12,6):(len(e['leads'])==16 and sum(x['decision']=='ADMIT_CANDIDATE' for x in e['leads'])==9,'D.r12.leads: 16,9 admitted,7 other'),
(12,7):(snap['nominal_cash_subset'] is not None and len(snap['cash_subset_ids'])==4,'Snapshot nominal_cash_subset=null,cash_subset_ids=[],RETRACTED'),
(12,8):(all(x.get('evidence') and x.get('external_milestones') for x in seed[15:]),'D.seed.opportunities[15:24] nonempty evidence and external_milestones; no external source verification'),
(12,9):(sum(bool(x.get('geography_evidence')) for x in seed)==3,'D.seed.opportunities: 3 geography_evidence,21 absent/null'),
(12,10):(R['seed']==reg and R['r12']==market and R['r12']['summary']==snap,'D.seed==Registry; D.r12==Market Evidence; D.r12.summary==Snapshot'),

}
# Override R11 knowledge record count via embedded data (standalone seed may have wrapper).
K=json.JSONDecoder().raw_decode(H[11].read_text().split('const R11K=',1)[1])[0];static[11,2]=(len(K)==9,'const R11K count='+str(len(K)))
# JS observations, each from a fresh document. Return [boolean, concrete value].
probes={
(11,11):"()=>{setMode('demo');let a=LK[0],b=LK[1],before=JSON.stringify(b);lcStep(a.id,a.state,'NEXT');return [a.id!==b.id&&a.events!==b.events&&JSON.stringify(b)===before,{first:a,second:b,before}]}" ,
(12,15):"()=>{go('map');maprole='reward';render();let x=document.getElementById('body').innerText;let n=document.querySelectorAll('#body svg.map circle.dot').length;return [n===2,{pin_count:n,excerpt:x.slice(0,400)}]}" ,
(12,16):"()=>{go('map');let a=R12S.cash_subset_ids;let x=[...document.querySelectorAll('button')].map(b=>b.innerText);return [a.length===4&&x.some(s=>s.includes('四项组成')),{ids:a,button_labels:x.filter(s=>s.includes('组成'))}]}" ,
(10,1):"()=>[route==='overview'&&!!document.querySelector('h1'),[route,document.querySelector('h1')?.textContent]]",
(10,2):"()=>{go('opportunities');filters.priority='重点';render();return [filterRows().length===2,filterRows().map(x=>x.opportunity_id)]}",
(10,3):"()=>{go('opportunities');filters.priority='重点';render();quick('当前查询');let s=JSON.stringify(chat[context()]);return [s.includes('当前查询 2 条'),s]}",
(10,4):"()=>{let b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='查看全部机会');b.click();return [filterRows().length===15,[route,filterRows().length]]}",
(10,5):"()=>{go('opportunities');filters.priority='重点';drill(null,'test');let a=filterRows().length;restoreList();return [a===15&&filters.priority==='重点'&&filterRows().length===2,[a,filters,filterRows().length]]}",
(10,7):"()=>{openRecord('O001');tab='奖励与日期';openRecord('O002');openRecord('O001');return [tab==='奖励与日期',[selected,tab]]}",
(10,8):"()=>{openRecord('O001');let p=makeProposal();decideProposal(p.id,true);applyProposal(p.id);return [p.status==='HOLD'&&p.receipt===null,p]}",
(10,11):"()=>{setMode('demo');changeCap(3);let p=makeProposal();decideProposal(p.id,true);applyProposal(p.id);return [p.receipt!==null,p]}",
(10,12):"()=>{setMode('demo');changeCap(3);let p=makeProposal();changeCap(4);decideProposal(p.id,true);applyProposal(p.id);return [p.receipt===null&&p.status!=='APPLIED_SIMULATED',{p,demoRevision}]}",
(10,13):"()=>{setMode('demo');go('projects');return [DP.length===2,DP.map(x=>x.id)]}",
(10,14):"()=>{setMode('demo');selectProject('DEMO-P2');quick('进度');let m=pmetrics(activeProject()),a=JSON.stringify(chat[context()]);return [context().includes('DEMO-P2')&&a.includes('计划 '+m.plan+'%')&&a.includes('已验收 '+m.actual+'%'),{context:context(),m,a}]}",
(10,15):"()=>{setMode('demo');go('workforce');let x=document.getElementById('body').innerText;return [x.includes('DEMO-P1')&&x.includes('DEMO-P2')&&x.includes('合成'),x.slice(0,500)]}",
(10,20):"()=>{setMode('demo');changeCap(3);go('decisions');let b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='生成模拟改期提案');b.click();let p=proposals.at(-1);return [[...document.querySelectorAll('button')].some(b=>b.textContent.trim()==='模拟批准'),p]}",
(10,21):"()=>{setMode('demo');go('projects');let b=[...document.querySelectorAll('button')].find(x=>x.getAttribute('onclick')===\"selectProject('DEMO-P2')\");b.click();return [route==='project'&&demoProjectId==='DEMO-P2',[route,demoProjectId]]}",
(11,1):"()=>[route==='overview'&&O.length===15&&!!document.querySelector('h1'),[route,O.length,document.querySelector('h1')?.textContent]]",
(11,3):"()=>{go('assets');knowledgeQ=R11K[0].title;document.getElementById('krows').innerHTML=knowledgeRows();return [document.querySelectorAll('#krows tbody tr').length>=1&&document.querySelectorAll('#krows tbody tr').length<9,document.querySelectorAll('#krows tbody tr').length]}",
(11,4):"()=>{go('history');kbListAsk();let n=R11K.filter(x=>x.kind==='历史竞赛').length;let a=document.getElementById('kblistanswer').innerText;return [a.startsWith(n+' 条'),a]}",
(11,5):'()=>{openKnowledge(R11K[0].id);let x=document.getElementById(\'body\');return [x.innerText.includes(R11K[0].limits)&&!!x.querySelector(\'a[href="\'+R11K[0].url+\'"]\'),{id:knowledgeId,limits:R11K[0].limits,url:R11K[0].url}]}',
(11,6):"()=>{openKnowledge(R11K[0].id);kbAsk();let a=document.getElementById('ctx').innerText;return [a.includes(R11K[0].id)&&document.getElementById('kbanswer').innerText.includes(R11K[0].finding),a]}",
(11,7):"()=>{let k=R11K.find(k=>k.opportunities.length);openRecord(k.opportunities[0]);return [document.getElementById('body').innerText.includes(k.title),{selected,title:k.title}]}",
(11,8):"()=>{setMode('demo');go('projects');return [document.getElementById('body').innerText.includes('独立于资源情景')&&LK.length===2,{ids:LK.map(x=>x.id),dp:DP.map(x=>x.id)}]}",
(11,9):"()=>{setMode('demo');let x=LK[0];lcStep(x.id,x.state,'PASS');return [x.events.length===0&&x.state==='DEMO-DISCOVERED',x]}",
(11,10):"()=>{setMode('demo');let x=LK[0];for(let i=0;i<6;i++)lcStep(x.id,x.state,'NEXT');lcStep(x.id,x.state,'PASS');lcStep(x.id,x.state,'NEXT');lcStep(x.id,x.state,'NEXT');return [x.state==='DEMO-CLOSED'&&x.events.some(e=>e.receipt?.kind==='INTERNAL_REHEARSAL_ONLY'),x]}",
(11,12):"()=>{setMode('demo');let x=LK[0];for(let i=0;i<6;i++)lcStep(x.id,x.state,'NEXT');lcStep(x.id,x.state,'REJECT');let n=x.events.length;lcStep(x.id,x.state,'NEXT');return [x.state==='DEMO-EVALUATED'&&x.events.length===n,x]}",
(11,13):"()=>{setMode('demo');let x=LK[0];for(let i=0;i<6;i++)lcStep(x.id,x.state,'NEXT');lcStep(x.id,x.state,'REJECT');lcStep(x.id,x.state,'CLOSE_NEGATIVE');return [x.state==='DEMO-CLOSED'&&x.result==='REJECT',x]}",
(11,14):"()=>{setMode('demo');let x=LK[0];for(let i=0;i<6;i++)lcStep(x.id,x.state,'NEXT');lcStep(x.id,x.state,'REJECT');lcStep(x.id,x.state,'CLOSE_NEGATIVE');selectLC(x.id);return [document.getElementById('body').innerText.includes('跳过'),document.getElementById('body').innerText.slice(0,500)]}",
(11,15):"()=>{setMode('demo');let x=LK[0];for(let i=0;i<6;i++)lcStep(x.id,x.state,'NEXT');lcStep(x.id,x.state,'REJECT');lcStep(x.id,x.state,'CLOSE_NEGATIVE');let o=x.events.at(-1).outcome;return [o.external_submission===false&&o.research_result==='REJECT'&&!x.events.some(e=>e.receipt),o]}",
(11,16):"()=>{let x=LK[0];lcStep(x.id,x.state,'NEXT');selectLC(x.id);return [x.events.length===0&&route==='overview',[route,x]]}",
(11,19):"()=>{go('history');let n=document.querySelectorAll('#krows tbody tr').length;return [n===4,n]}",
(11,20):"()=>{go('history');go('assets');let n=document.querySelectorAll('#krows tbody tr').length;return [n===9,[n,knowledgeKind]]}",
(12,11):"()=>{let b=[...document.querySelectorAll('.kpi')].filter(x=>x.innerText.includes('候选'));return [b.some(x=>x.querySelector('strong')?.innerText==='24'),b.map(x=>x.innerText)]}",
(12,12):"()=>{go('opportunities');return [filterRows().length===24&&document.querySelectorAll('#opptable tbody tr').length===24,[filterRows().length,document.querySelectorAll('#opptable tbody tr').length]]}",
(12,13):"()=>{go('opportunities');filters.priority='重点';render();return [filterRows().length===2,filterRows().map(x=>x.opportunity_id)]}",
(12,14):'()=>{go(\'opportunities\');filters.priority=\'重点\';go(\'map\');maprole=\'organizer\';render();let b=document.querySelector(\'circle[aria-label^="美国 "]\');b.dispatchEvent(new MouseEvent(\'click\',{bubbles:true}));let a=filterRows().map(x=>x.opportunity_id);return [a.join(\',\')===\'O018,O023\'&&filters.priority===\'全部\',{a,filters}]}',
(12,17):"()=>{calendarRange='90';go('calendar');let a=[...document.querySelectorAll('#body tbody tr')].filter(x=>x.innerText.includes('Verifiable Quantum Circuit Compilation')).map(x=>x.innerText);return [a.length===3&&!a.some(x=>x.includes('2026-11-20')),a]}",
(12,18):"()=>{go('changes');let x=document.getElementById('body').innerText;return [x.includes('未纳入')&&x.includes('RESTRICTED_STAGE')&&x.includes('UNRESOLVED'),x.slice(0,600)]}",
(12,19):"()=>{openRecord('O016');let x=document.getElementById('body').innerText;return [D.r12.new_opportunities[0].external_milestones.every(m=>x.includes(m.date))&&D.r12.new_opportunities[0].evidence.every(e=>x.includes(e.summary)),{id:selected,excerpt:x.slice(-1500)}]}",
(12,20):"()=>{go('map');let b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='查看地域待补证 21');b.click();return [filterRows().length===21,[route,filterRows().length]]}",
(12,21):"()=>{go('opportunities');quick('当前查询');let s=JSON.stringify(chat[context()]);return [s.includes('当前查询 24 条'),s]}",
(12,22):"()=>{setMode('demo');let x=document.getElementById('body').innerText;return [x.includes('合成')&&!x.includes('R12 情报增量'),x.slice(0,500)]}",
(12,23):"()=>{setMode('demo');go('map');let x=document.getElementById('body').innerText;return [!x.includes('全球机构地域抽样')&&!x.includes('查看地域待补证')&&!x.includes('Twilio'),x.slice(0,500)]}",
}
# General claims for which original expected selectors/route sets/observation windows were not retained.
unknown={
(10,6):'历史地图点/目标ID未指定；HTML L51 有多个图层与下钻，无法确定原断言',
(10,9):'首页容量同步历史预期值、点击序列未保存；HTML L55-60',
(10,10):'方案同步历史预期及操作序列未保存；HTML L55-67',
(10,16):'real mode isolation 未给出检查对象及边界；HTML L74,L80 仅可定位模式分支',
(10,18):'原记录 errors=[]，没有观测区间、完整日志及入口绑定；不能复原历史无 pageerror',
(10,19):'历史 file:// 策略错误原文忠实；环境及当次入口未绑定，当前未重跑 file://',
(10,22):'real route smoke 未列路由、检查条件及日志；不能以路由存在证明原测试',
(10,23):'demo route smoke 未列路由、检查条件及日志；不能以路由存在证明原测试',
(10,24):'历史 no UI page errors 无观测区间及日志；不能重证',
(11,17):'R10 capacity sync regression 未列确切入口、初值、期望及日志；HTML L55-67',
(11,21):'原 errors=[]；无历史浏览器原始日志、观测范围',
(12,24):'13个工作视图未列路由和每个渲染断言；不能复原冒烟范围',
(12,25):'原 page_errors=[]；无历史观测区间与原始日志',
}
rows=[]; log={}; transcript=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for v in (10,11,12):
  arr=read(C[v])['checks']; prior=read(orig[v])['checks']; assert len(arr)==len(prior)
  for i,x in enumerate(arr,1):
   key=(v,i); tid=x['test_id']; same=x['actual']==prior[i-1]; digest=x['raw_artifact_sha256']==sha(orig[v]); transcript.append({'test_id':tid,'actual_equal_original':same,'raw_digest_matches':digest,'original_sha256':sha(orig[v]),'current_status':x['current_revision_status'],'historical_status':x['status'],'field_count':len(x),'actual':x['actual']})
   desc=x['actual']['test']; base=f"r3/{C[v].relative_to(root/'r3')}#/checks/{i-1}/actual; {orig[v].relative_to(root)}#/checks/{i-1}"
   if key in static and key not in probes:
    ok,detail=static[key]; log[tid]={'kind':'static','ok':ok,'actual':detail}; verdict='MATCH' if ok else 'MISMATCH'; note='' if ok else '当前字节与历史PASS主张不符（奖金撤回，预期差异）；保留历史，不应当前晋级'
   elif key in probes:
    page=b.new_page(viewport={'width':1536,'height':1024}); errors=[];page.route('**/*',lambda r:r.abort());page.on('pageerror',lambda ex:errors.append(str(ex)))
    try:
     page.set_content(H[v].read_text(),wait_until='load'); result=page.evaluate(probes[key]);ok=bool(result[0]);detail=result[1]; log[tid]={'kind':'current target probe','expression':probes[key],'ok':ok,'actual':detail,'page_errors':errors}
     verdict='MATCH' if ok and not errors else 'MISMATCH';note='' if verdict=='MATCH' else '当前针对性探针未满足旧描述；见原始输出，不改工件；须按当前语义重订或重测'
    except Exception as ex:
     log[tid]={'kind':'current target probe','expression':probes[key],'error':repr(ex),'page_errors':errors};verdict='UNVERIFIABLE';note='新探针无法完成，需检查选择器/断言；不能把探针错误当作产品失败'
    finally:page.close()
   else:
    verdict='UNVERIFIABLE';note=unknown.get(key,'未保存原测试定义/运行日志');log[tid]={'kind':'not run','reason':note}
   if not same:verdict='MISMATCH';note='actual 与原检查 JSON 不同；需纠正转录'
   if not digest:verdict='MISMATCH';note='raw_artifact_sha256 与原检查 JSON 摘要不一致；需纠正定位/摘要'
   # Current narrower probe cannot restore specific historical semantics. Mark explicit ambiguity for stale status and two independent candidates.
   if key==(10,12):verdict='UNVERIFIABLE';note='当前拒绝执行但因UNKNOWN先行HOLD，旧STALE路径未触发；原测试断言未保存；不可宣称原机制重现'
   if key==(12,21):verdict='UNVERIFIABLE';note='当前只重测同查询计数24；原称“数据缺口”未定义具体缺口/入口，需原断言'
   if key==(12,19) and verdict=='MATCH':verdict='UNVERIFIABLE';note='仅O016节点/证据渲染实测，历史“完整”未给出覆盖对象范围；需原断言'
   if key in [(10,11),(10,20)]:note='现为HOLD，receipt=null，批准按钮不出现；第2轮有意撤回旧演练路径；保留历史，不改工件'
   if key in [(12,7),(12,15),(12,16)]:note='第2轮有意撤回奖金聚合/下钻；历史PASS与当前撤销状态不符；保留历史，不改工件'
   rows.append([tid,verdict,base+f'; J1_observations.json#/{tid}', 'python j1_audit.py /tmp/roi4 .',note])
 b.close()
(out/'J1_observations.json').write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n');(out/'J1_transcription.json').write_text(json.dumps(transcript,ensure_ascii=False,indent=2)+'\n')
with (out/'J1.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['test_id','verdict','evidence_locator','command_used','note']);w.writerows(rows)
print('rows',len(rows),collections.Counter(x[1] for x in rows),'transcriptions',sum(x['actual_equal_original'] for x in transcript),'digests',sum(x['raw_digest_matches'] for x in transcript));print('nonmatch:',[(x[0],x[1],x[-1]) for x in rows if x[1]!='MATCH']);print('probe errors:',[(k,v.get('actual'),v.get('error')) for k,v in log.items() if v.get('ok') is False or 'error' in v])

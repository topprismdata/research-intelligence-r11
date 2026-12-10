import csv, hashlib,json,re,sys,collections,difflib
from pathlib import Path
root=Path(sys.argv[1]);out=Path(sys.argv[2]);r1=root/'r1';r2=root/'r2';r3=root/'r3';o11=root/'orig11';o10=root/'orig10'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
D=lambda p:json.JSONDecoder().raw_decode(p.read_text().split('const D=',1)[1])[0]
H={v:next(r3.rglob(f'*R{v}_Prototype.html')) for v in [10,11,12]}; C={v:next(r3.rglob(f'*R{v}_Browser_Checks.json')) for v in [10,11,12]}; A={v:next(r3.rglob(f'*R{v}_Change_and_Acceptance.md')) for v in [10,11,12]}
P=r3/'ROI_R12_package'; s=read(P/'ROI_R12_Snapshot.json'); e=read(P/'ROI_R12_Market_Evidence.json'); o=read(P/'ROI_R12_Opportunity_Registry.json'); origP=r1/'ROI_R12_package'; ia=r3/'ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md'; r8=r3/'ROI_design_docs/ROI_Web_Agent_Integration_Design_v0.1.md'; r9=r3/'ROI_design_docs/ROI_R09_Product_Review.md'; r11orig=o11/'Research_Intelligence_R11_Prototype.html'
def current_path(rel):
 if rel=='ROI_design_docs/ROI_R10_Browser_Checks.json':rel='review/ROI_R10_Browser_Checks.json'
 return r3/rel
# Complete patch-hunk audit, including retained context and newly added content. No patches applied to source files.
patchlog=[]; covered={2:set(),3:set()}; hrows=[]
for n,base,dest in [(2,r1,r2),(3,r2,r3)]:
 df=r3/f'review/round{n}_exact_changes.diff'; lines=df.read_text().splitlines(keepends=True); i=0; serial=0
 assert df.read_bytes()==(r2/'review/round2_exact_changes.diff').read_bytes() if n==2 else True
 while i<len(lines):
  if lines[i].startswith('Binary addition:'):
   item=lines[i].strip().split();covered[n].add(item[2]);assert sha(r3/item[2])==item[-1];i+=1;continue
  if not lines[i].startswith('--- '):raise ValueError((i,lines[i][:50]))
  of=lines[i][4:].strip(); nf=lines[i+1][4:].strip(); i+=2
  if n==2:of=of.removeprefix('original/');nf=nf.removeprefix('rectified/')
  if of.startswith('supplied_R11/'):oldpath=o11/of.split('/',1)[1]
  elif of=='/dev/null':oldpath=None
  else:oldpath=base/of
  newpath=dest/nf;curpath=current_path(nf)
  ob=oldpath.read_bytes() if oldpath else b''; nb=newpath.read_bytes(); old=ob.decode().splitlines(keepends=True);new=nb.decode().splitlines(keepends=True);current=curpath.read_bytes().decode().splitlines(keepends=True); curset=set(current)
  covered[n].add(nf); covered[n].add(of)
  rebuilt=[];pos=0;fileh=[]
  while i<len(lines) and lines[i].startswith('@@ '):
   j=i; m=re.match(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',lines[i]);a,ac,b,bc=map(int,[m.group(1),m.group(2) or 1,m.group(3),m.group(4) or 1]); i+=1; orig=[];replacement=[];added=[];removed=[]
   while i<len(lines) and not lines[i].startswith(('@@ ','--- ','Binary addition:')):
    l=lines[i];
    if l[0] in ' -':orig.append(l[1:])
    if l[0] in ' +':replacement.append(l[1:])
    if l[0]=='+':added.append(l[1:])
    if l[0]=='-':removed.append(l[1:])
    if l[0] not in ' +-':raise ValueError((i,l[:100]))
    i+=1
   ap=a-1 if ac else a;bp=b-1 if bc else b
   oldok=orig==old[ap:ap+ac];newok=replacement==new[bp:bp+bc];rebuilt.extend(old[pos:ap]);rebuilt.extend(replacement);pos=ap+ac
   retained=sum(1 for l in added if l in curset); serial+=1; ident=f'R{n}-H{serial:02}';status='YES' if retained==len(added) else ('PARTIAL' if retained else 'NO')
   # Exact line presence is lexical (not a semantic judgement); duplicate/context-only lines can be coincidentally present.
   note=f'added lines present {retained}/{len(added)}; exact line test, not semantic equivalence'
   if status!='YES':note+='; superseded/edited later, see file-level semantic ledger'
   entry={'change_id':ident,'diff':str(df.relative_to(r3)),'diff_lines':[j+1,i],'old_path':of,'new_path':nf,'current_path':str(curpath.relative_to(r3)),'old_range':[a,ac],'new_range':[b,bc],'old_slice_exact':oldok,'new_slice_exact':newok,'added_count':len(added),'added_present_round3':retained,'exact_added_lines_round3':status,'removed_count':len(removed),'removed_still_exact_lines':sum(l in curset for l in removed)};patchlog.append(entry);fileh.append(entry)
   hrows.append([ident,nf,lines[j].strip(),status,f'review/round{n}_exact_changes.diff:L{j+1}-{i}; {curpath.relative_to(r3)}',note])
  rebuilt.extend(old[pos:]); exact=''.join(rebuilt).encode()==nb
  for x in fileh:x['full_reconstructed_file_byte_equal']=exact
  print(n,nf,'hunks',len(fileh),'byte replay',exact)
# Byte inventory across every file, including changes not present in diff. Package metadata/moves declared separately.
def inventory(x):return {str(p.relative_to(x)):p for p in x.rglob('*') if p.is_file()}
inv=[]
for n,b,d in [(2,r1,r2),(3,r2,r3)]:
 x,y=inventory(b),inventory(d)
 for k in sorted(x.keys()|y.keys()):
  a=x.get(k);z=y.get(k)
  if a and z and a.read_bytes()==z.read_bytes():continue
  kind='MODIFIED' if a and z else ('ADDED' if z else 'REMOVED'); tracked=k in covered[n];classification='DIFF_TRACKED' if tracked else 'NOT_IN_DIFF';reason=''
  if not tracked:
   if k=='MANIFEST.sha256' or k in [f'review/round{n}_exact_changes.diff',f'review/round{n}_rectification_report.md',f'review/round{n}_local_checks.json']:reason='new/rebuilt manifest or audit artifact; disclosed in report'
   elif 'Preview.png' in k and n==2:
    pair=(r2/'review/historical_R12_previews'/Path(k).name) if a else (r1/'ROI_R12_package'/Path(k).name);reason='declared screenshot move; exact bytes='+str(pair.read_bytes()==(a or z).read_bytes())
   elif k=='ROI_R11_package/ROI_R11_Knowledge_Seed.json':reason='restored from supplied R11, byte equal='+str(z.read_bytes()==(o11/Path(k).name).read_bytes())
   elif k=='review/original_R11_Review_Package.zip':reason='declared original archive restored; same bytes='+str(z.read_bytes()==Path('/mnt/data/Research_Intelligence_R11_Review_Package(1).zip').read_bytes())
   else:reason='UNEXPLAINED_DELTA'
  inv.append({'round':n,'path':k,'change':kind,'old_sha256':sha(a) if a else None,'new_sha256':sha(z) if z else None,'diff_status':classification,'explanation':reason})
# semantic checklist; all quoted claims are sourced from actual reports, not expanded governance claims
sem=[]
def add(id,p,claim,ok,loc,note=''):
 sem.append([id,str(p.relative_to(r3)) if isinstance(p,Path) else p,claim,('YES' if ok is True else 'NO' if ok is False else 'PARTIAL'),loc,note])
def text(p):return p.read_text()
def contains(p,*a):return all(k in text(p) for k in a)
def line(p,s):return next((i for i,l in enumerate(text(p).splitlines(),1) if s in l),-1)
def loc(p,s):return f'{p.relative_to(r3)}:L{line(p,s)}'
retracted=lambda x:x['nominal_cash_subset'] is None and x['cash_subset_ids']==[] and x['cash_subset_status']=='RETRACTED' and '无对应 metric_id' in x['cash_subset_scope'] and '定义本身亦未获得 metric_id' in x['cash_subset_scope']
add('R2-01',P/'ROI_R12_Snapshot.json','撤回奖金头条',retracted(s),'#/nominal_cash_subset; #/cash_subset_ids; #/cash_subset_status; #/cash_subset_scope')
add('R2-02',P/'ROI_R12_Market_Evidence.json','撤回派生严格资格标记',retracted(e['summary']) and all(x.get('strict_r12_cash_scheme') is None and x['strict_r12_cash_scheme_status']=='RETRACTED' for x in e['new_opportunities']),'#/summary; #/new_opportunities/0..8')
add('R2-03',P/'ROI_R12_Opportunity_Registry.json','保留逐条原始奖励事实',all(x.get('strict_r12_cash_scheme') is None and x['strict_r12_cash_scheme_status']=='RETRACTED' for x in o['opportunities'][15:]) and all({k:v for k,v in x.items() if k not in ('strict_r12_cash_scheme','strict_r12_cash_scheme_status')}=={k:v for k,v in y.items() if k not in ('strict_r12_cash_scheme','strict_r12_cash_scheme_status')} for x,y in zip(o['opportunities'],read(origP/'ROI_R12_Opportunity_Registry.json')['opportunities'])),'#/opportunities/0..23 excluding only retraction fields')
add('R2-04',H[12],'HTML 驾驶舱/地图/趋势',retracted(D(H[12])['r12']['summary']) and '185000' not in text(H[12]) and contains(H[12],'function r12cash(){return notice','maprole===\'organizer\'?g:[]',"panel('奖金口径',r12cash())"),loc(H[12],'const D=')+'; '+loc(H[12],'function market12')+'; '+loc(H[12],'function r12cash')+'; '+loc(H[12],"panel('奖金口径',r12cash())"))
add('R2-05',A[12],'撤回奖金头条',contains(A[12],'严格子集：已撤销','无对应 metric_id','定义本身亦未获得 metric_id'),loc(A[12],'严格子集：已撤销'))
fields={'test_id','WP','protocol_version','source_revision','environment_identity','expected','actual','status','exit_status','raw_artifact_sha256','raw_artifact','time','limitations','executor','independent_reviewer','current_revision_status','blocked'}
for v in [10,11,12]:
 a=read(C[v])['checks'];orig=read(({10:o10,11:o11,12:origP}[v])/C[v].name)['checks'];expected_counts={10:{'PASS_REPORTED':23,'INCONCLUSIVE':1},11:{'PASS_REPORTED':21},12:{'PASS_REPORTED':25}}[v]
 ok=collections.Counter(x['status'] for x in a)==expected_counts and all(set(x)==fields and x['independent_reviewer']=='UNASSIGNED' and x['actual']==y and x['current_revision_status']=='NOT_RUN' and x['blocked'] for x,y in zip(a,orig)) and len(a)==len(orig)
 # R12 locator resolves to modified current file, not original digest. Fields present but locator unresolved without original evidence zip.
 if v==12 and all(x['raw_artifact']==str(C[v].relative_to(r3)) for x in a):note='17字段及状态正确；raw_artifact 路径指向改写后JSON，sha却是原始JSON，需明确指向原始证据ZIP!路径（本轮不修）';ok=None
 else:note='字段存在不等于事实齐备；历史运行绑定未知'
 add(f'R{2 if v!=11 else 3}-C{v}',C[v],'每条17字段，独立复核者 UNASSIGNED',ok,f'#/checks/0..{len(a)-1}',note)
 add(f'R{2 if v!=11 else 3}-V{v}',A[v],'项目裁决（评审意见，非执行授权）',contains(A[v],'approved_scope:','blocked_scope:','理由:','证据:','条件:','复审点: 2026-12-07','正式实施交接: HOLD'),loc(A[v],'approved_scope:')+'; '+loc(A[v],'复审点:'))
for v in [11,12]:
 h=H[v];m=re.search(r'^const lcBranches=(.*);$',text(h),re.M); branches=json.loads(m.group(1).replace("'",'"'));expected=[('DISCOVERED','EXPIRED'),('SCREENED','DECLINED'),('SCREENED','EXPIRED'),('SELECTED','EXPIRED')]+[(k,'TERMINATED') for k in ['AUTHORIZED','TEAM_CONFIRMED','ACTIVE','DELIVERED','EVALUATED','REHEARSED']]; expected={('DEMO-'+a,'DEMO-'+b) for a,b in expected}; actual={(a,b) for a,bs in branches.items() for b in bs};
 add(f'R3-L{v}a',h,'分支表、按钮及事件详情仍使用裸名。本轮三者统一',actual==expected and contains(h,'next=action;','教学分支 '+"'+action+'"),loc(h,'const lcBranches=')+'; '+loc(h,'next=action;')+'; '+loc(h,'let ev={id:'))
 add(f'R3-L{v}b',h,'退出终态不可继续推进',contains(h,'else return flash(\'不允许的状态转换\')','演练终态；该演示状态不可再次推进'),loc(h,"else return flash('不允许的状态转换')")+'; '+loc(h,'function lcPage')+'; J8 j8_results.json (10 rows per version)')
 add(f'R3-L{v}c',h,'非 D07 权威迁移，不构成 D08 职责分离验证',contains(h,'非 D07 权威迁移','不构成 D08 职责分离验证'),loc(h,'function lcPage')+'; '+loc(h,'function lcSummary'))
for v in [10,11,12]:
 h=H[v]; ln=text(h).splitlines(); prop=next(l for l in ln if l.startswith('function makeProposal')); dec=next(l for l in ln if l.startswith('function decideProposal')); app=next(l for l in ln if l.startswith('function applyProposal'))
 add(f'R{2 if v!=11 else 3}-P{v}a',h,'status:HOLD,required_authorization:UNKNOWN,expiry:UNKNOWN',all(k in prop for k in ["status:'HOLD'","required_authorization:'UNKNOWN'","expiry:'UNKNOWN'"]),loc(h,'function makeProposal'))
 add(f'R{2 if v!=11 else 3}-P{v}b',h,'原批准/应用入口增加 UNKNOWN 拒绝条件',all(all(k in l for k in ["p.required_authorization==='UNKNOWN'","p.expiry==='UNKNOWN'"]) for l in [dec,app]),loc(h,'function decideProposal')+'; '+loc(h,'function applyProposal'))
 add(f'R{2 if v!=11 else 3}-P{v}c',h,'UI 显示 R08 缺失字段及 UNKNOWN',contains(h,'R08 契约缺口：proposal_id / state','scope、constraints、evidence、max cost、side effects'),loc(h,'function proposalRows'))
add('R2-04R',r3/'review/round3_rectification_report.md','修正图示（教学投影，非 D07 权威迁移',contains(r3/'review/round3_rectification_report.md','DEMO-SCREENED   ──→ DEMO-DECLINED / DEMO-EXPIRED','DEMO-TERMINATED'), 'review/round3_rectification_report.md:L20-29')
add('R3-02A','review/original_R11_Review_Package.zip','原包以原始字节存于 review/original_R11_Review_Package.zip',sha(r3/'review/original_R11_Review_Package.zip')=='61eb082ab17f1bc1c97bfc03b10c371bd1f185d1c0d2f471578d3d78d21772a9','SHA-256; current archive bytes == supplied archive')
add('R3-02B',H[11],'未修改其内嵌知识、机会等数据',next(l for l in H[11].read_bytes().splitlines() if l.startswith(b'const D='))==next(l for l in r11orig.read_bytes().splitlines() if l.startswith(b'const D=')) and json.JSONDecoder().raw_decode(text(H[11]).split('const R11K=',1)[1])[0]==json.JSONDecoder().raw_decode(text(r11orig).split('const R11K=',1)[1])[0] and (H[11].parent/'ROI_R11_Knowledge_Seed.json').read_bytes()==(o11/'ROI_R11_Knowledge_Seed.json').read_bytes(),loc(H[11],'const D=')+'; '+loc(H[11],'const R11K='))
add('R3-A1',ia,'原始快照/决策文件存在声明撤回',contains(ia,'原始 `ROI_Performance_Seed_Snapshot_v0.1.json` 与 `ROI_Decision_Demo_v0.1.json` 未随包交付','R08 HTML 亦缺失','不是经独立源文件验证的事实'),loc(ia,'本轮读取的设计输入')+'; '+f'{ia.relative_to(r3)}:L140')
add('R3-A2',ia,'三个数不宣称为已核验指标',contains(ia,'K01-02=15、K02-01=35、K03-02 重点=2 为历史种子自洽值','原始快照未获独立验证'),loc(ia,'上方显示候选记录'))
add('R3-A3',ia,'第7/138行及首屏声明逐字修改',len(re.findall(r'原始 `ROI_Performance_Seed_Snapshot_v0.1.json` 与 `ROI_Decision_Demo_v0.1.json` 未随包交付',text(ia)))==2,loc(ia,'本轮读取的设计输入')+'; '+f'{ia.relative_to(r3)}:L140')
add('R3-B',ia,'单文件离线原型范围 NOT_APPLICABLE，替代验收',contains(ia,'IA-T17 在单文件离线原型范围 NOT_APPLICABLE','替代检查当前 NOT_RUN','不承担访问控制','生产'),loc(ia,'IA-T17 在单文件离线原型范围'),'仅核对条款存在，不裁决降级合法性（J6）')
rows=re.findall(r'^\| IA\d+ .*?\| (P[01]) \|$',text(ia),re.M)
add('R3-C1',ia,'28业务视图+IA29全局搜索工具。P0=19',collections.Counter(rows)=={'P0':19,'P1':10} and contains(ia,'28 个业务视图及 1 个工具入口','P0=19（18 业务+1 工具）','覆盖判定：','仅计导航覆盖，不计功能覆盖'),loc(ia,'八个一级入口')+'; IA01–IA29 table L28-56; '+loc(ia,'首个 HTML 原型只需覆盖'))
for id,p,needle in [('R3-C2',r8,'28'),('R3-C3',r9,'28 业务视图')]:
 add(id,p,'R08/R09原文引用已纠正',contains(p,needle,'P0=19','P1=10') if p==r8 else contains(p,'28 业务视图+1 工具入口','19 个 P0'),loc(p,needle))
for v in [10,11,12]:add(f'R3-C{v}',A[v],'R10/R11/R12验收附记统一分母',contains(A[v],'P0=19（18业务+1工具）','P1=10'),loc(A[v],'P0=19'))
add('R3-06',C[10],'R10 检查记录归位',not (r3/'ROI_design_docs/ROI_R10_Browser_Checks.json').exists() and C[10].relative_to(r3)==Path('review/ROI_R10_Browser_Checks.json') and all(x['raw_artifact_sha256']==sha(o10/C[10].name) and 'baseline/Research_Intelligence_R10_Review_Package.zip!' in x['raw_artifact'] for x in read(C[10])['checks']),'#/checks/0..23/raw_artifact; original nested R10 JSON sha256')
tr1=inventory(r1/'TRS_v0.9.0-rc2');tr3=inventory(r3/'TRS_v0.9.0-rc2');add('R3-T','TRS_v0.9.0-rc2/','原始R11、TRS和历史截图字节不变',tr1.keys()==tr3.keys() and all(tr1[k].read_bytes()==tr3[k].read_bytes() for k in tr1),'21 files including MANIFEST; 20 payload files; byte compare against r1')
for p in sorted((origP).glob('*Preview.png')): dest=r3/'review/historical_R12_previews'/p.name;add('R2-S'+str(len([x for x in sem if x[0].startswith('R2-S')])+1),dest,'五张旧截图移至 review/historical_R12_previews，字节不变',p.read_bytes()==dest.read_bytes(),'SHA-256 '+sha(dest))
add('R3-S6','review/original_R11_Review_Package.zip','旧截图仅为历史证据',all((o11/p.name).read_bytes()==p.read_bytes() for p in o11.glob('*Preview.png')) and sha(r3/'review/original_R11_Review_Package.zip')==sha(Path('/mnt/data/Research_Intelligence_R11_Review_Package(1).zip')),'embedded original R11 4 PNG; original R10 5 PNG nested inside immutable archive')
# stale current-report language: structural changes landed but not all descriptions were updated.
add('R2-REPORT10',A[10],'旧模拟批准/应用测试只能作为历史申报',None,loc(A[10],'| F03 |')+'; '+loc(A[10],'实际按钮路径')+'; '+loc(A[10],'历史检查仅 PASS_REPORTED'),'F03表仍写“沙盒模拟批准/拒绝、应用计划及回执”；F04仍称改期回执已贯通；后文历史限定存在但局部没有明确历史版本标签，建议单独标旧路径已撤回')
add('R2-DIFF47','review/round2_exact_changes.diff','完整逐字前后',None,'L1216-1850; R2-H47','旧R10检查JSON无末尾换行，diff L1847 出现 -}+ 拼接；严格重放失败，内存拆分后可重建，不改原diff')
add('R3-LOG',r3/'review/round3_local_checks.json','每个版本10条退出边实际按钮点击',None,'#/0/actual/branches; #/1/actual/branches','汇总记录存在；缺逐条原日志与完整执行绑定，见J8；本轮补测不回填历史')
add('R2-Q5','review/round2_rectification_report.md','原评审稿实际为 FAIL_REPORTED，与 D12 一致',contains(r3/'review/round2_rectification_report.md','原评审稿实际为 FAIL_REPORTED') and (r1/'review/round1_review.md').read_bytes()==(r3/'review/round1_review.md').read_bytes(),'review/round2_rectification_report.md:L6; review/round1_review.md byte equal')
add('R2-Q4','review/round2_rectification_report.md','4项完全未映射 M04/M05/M09/M15；2项部分映射 M07',contains(r3/'review/round2_rectification_report.md','4项完全未映射 M04/M05/M09/M15；2项部分映射 M07','不更改指标字典或创建指标') and (r1/'ROI_design_docs/ROI_Metric_Dictionary_v0.1.csv').read_bytes()==(r3/'ROI_design_docs/ROI_Metric_Dictionary_v0.1.csv').read_bytes(),'review/round2_rectification_report.md:L7; ROI_design_docs/ROI_Metric_Dictionary_v0.1.csv byte equal')
add('R3-02C','review/round3_rectification_report.md','R11工件缺失阻断从当前清单删除',contains(r3/'review/round3_rectification_report.md','R11工件缺失阻断从当前清单删除') and 'R11 独立工件缺失' not in text(r3/'review/round3_rectification_report.md').split('## 8. 当前关闭与阻断台账')[1].split('## 9.')[0],'review/round3_rectification_report.md:L71; L94-101','核对当前清单文本，不裁决J4')
# verify local recorded source hash binding and report/manifests externally in dedicated output
manifest=[]
for directory,name in [(r3,'MANIFEST.sha256'),(r3/'ROI_R11_package','ROI_R11_MANIFEST.sha256'),(r3/'ROI_R12_package','ROI_R12_MANIFEST.sha256'),(r3/'TRS_v0.9.0-rc2','MANIFEST.sha256'),(o11,'MANIFEST.sha256'),(o10,'ROI_R10_MANIFEST.sha256')]:
 f=directory/name; matches=[]
 for l in f.read_text().splitlines():
  h,k=l.split(None,1); p=directory/k.strip().lstrip('*');matches.append({'name':k,'match':p.is_file() and sha(p)==h})
 manifest.append({'file':str(f.relative_to(root)),'sha256':sha(f),'count':len(matches),'failed':[x for x in matches if not x['match']]})
for id,m in enumerate(manifest[:4],1):add(f'R3-M{id}',m['file'].removeprefix('r3/'),'新MANIFEST',not m['failed'],f"{m['count']} entries; SHA-256 {m['sha256']}")
for name,data in [('J2_hunks.tsv',hrows),('J2.tsv',sem)]:
 with (out/name).open('w') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['change_id','file','claimed_effect','present_in_round3_bytes','evidence_locator','note']);w.writerows(data)
for name,data in [('J2_hunk_replay.json',patchlog),('J2_inventory.json',inv),('J2_manifest_checks.json',manifest)]: (out/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('hunks',len(patchlog),'old/new/replay exact',sum(x['old_slice_exact'] and x['new_slice_exact'] and x['full_reconstructed_file_byte_equal'] for x in patchlog));print('r2 retained',collections.Counter(x['exact_added_lines_round3'] for x in patchlog if x['change_id'].startswith('R2-')));print('r3 retained',collections.Counter(x['exact_added_lines_round3'] for x in patchlog if x['change_id'].startswith('R3-')));print('semantic',len(sem),collections.Counter(x[3] for x in sem));print('non-YES',[(x[0],x[3],x[-1]) for x in sem if x[3]!='YES']);print('inventory not diff',[(x['round'],x['path'],x['explanation']) for x in inv if x['diff_status']=='NOT_IN_DIFF']);print('manifests',manifest)

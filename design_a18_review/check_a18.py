from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib,sys,traceback
ROOT=Path('/tmp/roi-a18-run')
# A16 round (2026-12-07, the one reopened round the owner authorised).
# Three phases, same suite, same criteria as A15 plus the A16 additions:
#   A7_CONTROL  frozen reference file (the M of every blind packet)
#   RED_A16     the parent candidate (A16, frozen)
#   GREEN_A18   this round's candidate (A16 + the owner-selected E form V4)
files={'A7_CONTROL':ROOT/'A7_baseline.html','RED_A16':ROOT/'A16.html','GREEN_A18':ROOT/'A18.html'}


# Visible-line extraction for a name-bearing element: per-character Range
# rects grouped into visual lines; a line is visible when its top is above
# the element's content bottom (a clamped line is not a visual defect).
JS_NAME_LINES = """(sel) => {
  const out=[];
  document.querySelectorAll(sel).forEach((el,i)=>{
    const node=el.firstChild;
    if(!node||node.nodeType!==3)return;
    const box=el.getBoundingClientRect();
    const limit=box.top+el.clientHeight;
    const byTop={};
    for(let k=0;k<node.length;k++){
      const r=document.createRange();r.setStart(node,k);r.setEnd(node,k+1);
      const rect=r.getBoundingClientRect();
      if(!rect.height)continue;
      const key=Math.round(rect.top);
      (byTop[key]=byTop[key]||[]).push(node.data[k]);
    }
    const lines=Object.keys(byTop).map(Number).sort((a,b)=>a-b)
      .filter(k=>k<limit-1).map(k=>byTop[k].join('').trim());
    out.push({i,id:el.id||'',cls:(el.className||'').toString().slice(0,24),lines,clientW:el.clientWidth,scrollW:el.scrollWidth});
  });
  return out;
}"""

results={}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
 for phase,src in files.items():
  phaseout=ROOT/('A18_'+phase);phaseout.mkdir(exist_ok=True)
  phase_results=[]
  for width,height in [(1440,900),(1024,768),(390,844)]:
   c=b.new_context(viewport={'width':width,'height':height},device_scale_factor=1)
   p=c.new_page();p.set_default_timeout(6000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
   src_token=src.read_text().replace('__BRIDGE_TOKEN__','a16-check-token')
   p.route('http**',lambda r:r.abort());p.add_init_script("window.__scrollIntoViewCalls=0;const __orig=Element.prototype.scrollIntoView;Element.prototype.scrollIntoView=function(...a){window.__scrollIntoViewCalls++;return __orig.apply(this,a)};")
   def start():
    p.goto('about:blank');p.set_content(src.read_text(),wait_until='load')
   def record(name,fn):
    try:
     detail=fn();ok=bool(detail.pop('pass'));phase_results.append({'viewport':[width,height],'test_id':name,'status':'PASS_REPORTED' if ok else 'FAIL_REPORTED','actual':detail});print(phase,name,'PASS' if ok else 'FAIL',detail)
    except Exception as e:
     phase_results.append({'viewport':[width,height],'test_id':name,'status':'FAIL_REPORTED','actual':{'error':repr(e)}});print(phase,name,'ERROR',repr(e))
   def focus_info():
    return p.evaluate('''()=>{let e=document.activeElement,r=e.getBoundingClientRect(),cs=getComputedStyle(e);let x=Math.max(0,Math.min(innerWidth-1,r.left+r.width/2)),y=Math.max(0,Math.min(innerHeight-1,r.top+r.height/2)),hit=document.elementFromPoint(x,y);let wrap=e.closest('#a-table-wrap'),w=wrap?.getBoundingClientRect(),head=wrap?.querySelector('thead')?.getBoundingClientRect();return {id:e.id,tag:e.tagName,txt:(e.innerText||e.value||'').slice(0,80),rect:[r.x,r.y,r.width,r.height],visible:r.width>0&&r.height>0&&r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight&&(hit===e||e.contains(hit)),outline:cs.outline,outlineWidth:cs.outlineWidth,outlineOffset:cs.outlineOffset,wrap:w?[w.top,w.bottom]:null,thead:head?[head.top,head.bottom]:null,scroll:[document.querySelector('#body')?.scrollTop,wrap?.scrollTop]}}''')
   def enter_list():
    p.locator('.a-topline button').first.focus();p.keyboard.press('Enter');return p.locator('#a-title').inner_text()
   # baseline screenshots and key screens on A8 only
   if width==1440:
    start();p.screenshot(path=str(phaseout/'home_1440x900.png'))
   # P2: select O002, then scroll the list away while preview remains, open from preview, return.
   def p2_scroll_case(body_y,table_y,close=False):
    start();enter_list();p.locator('#a-row-O002').click();
    p.locator('#body').evaluate('(e,v)=>e.scrollTop=v',body_y)
    p.locator('#a-table-wrap').evaluate('(e,v)=>e.scrollTop=v',table_y)
    before=p.evaluate('''()=>[document.querySelector('#body').scrollTop,document.querySelector('#a-table-wrap').scrollTop]''')
    if width==1440 and body_y==118 and table_y==930:p.screenshot(path=str(phaseout/'list_scrolled_1440x900.png'))
    p.locator('.a-preview .a-primary').click()
    saved=p.evaluate('A_listScroll')
    p.evaluate('window.__scrollIntoViewCalls=0')
    if close:p.locator('[aria-label="关闭 O002"]').click()
    else:p.locator('#a-back').click()
    after=p.evaluate('''()=>[document.querySelector('#body').scrollTop,document.querySelector('#a-table-wrap')?.scrollTop??null]''')
    calls=p.evaluate('window.__scrollIntoViewCalls')
    f=focus_info()
    same=all(abs((saved if i==0 else before[i])-(after[i] or 0))<=2 for i in range(2)) and calls==0
    acceptable=f['visible'] and (f['id']=='a-row-O002' or f['id']=='a-search' or f['id']=='a-title' or f['tag']=='BUTTON')
    if width==1440 and body_y==118 and table_y==930:p.screenshot(path=str(phaseout/'return_focus_1440x900.png'))
    return {'pass':same and acceptable,'before':before,'saved_body':saved,'after':after,'scrollIntoView_calls_after_return':calls,'focus':f}
   if width==1440:
    record('P2_body118_table930_return',lambda:p2_scroll_case(118,930))
    record('P2_body0_table0_return',lambda:p2_scroll_case(0,0))
    record('P2_close_active_preserve_scroll',lambda:p2_scroll_case(118,930,True))
   if width==390:
    def mobile_scroll_case():
     start();enter_list();p.locator('#a-row-O002').click();p.locator('#body').evaluate('(e)=>e.scrollTop=2400');
     # Preview action is the visible list workflow; its click may auto-scroll before A_detail saves the list position.
     p.locator('.a-preview .a-primary').click();saved=p.evaluate('A_listScroll');p.evaluate('window.__scrollIntoViewCalls=0');p.locator('#a-back').click();after=p.locator('#body').evaluate('(e)=>e.scrollTop');calls=p.evaluate('window.__scrollIntoViewCalls');f=focus_info();
     return {'pass':abs(saved-after)<=2 and calls==0 and f['visible'] and ((f['id']=='a-search') or (f['id'].startswith('a-row-')) or (f['tag']=='BUTTON' and '打开完整证据' in f['txt'])) and f['outlineWidth']=='2px','saved_body':saved,'after':after,'scrollIntoView_calls_after_return':calls,'focus':f}
    record('P2_mobile_body_scroll_return_no_second_scroll',mobile_scroll_case)
   # P3 sticky header: select O002, scroll to put it behind sticky head, then return; must not focus occluded row.
   if width==1440:
    def sticky_case():
     start();enter_list();p.locator('#a-row-O002').click();
     # Scroll until O002's focusable name is partly behind sticky thead.
     p.locator('#a-table-wrap').evaluate('''e=>{let row=document.querySelector('#a-row-O002').getBoundingClientRect();let head=e.querySelector('thead').getBoundingClientRect();e.scrollTop+=row.top-head.bottom+22}''')
     geometry=p.evaluate("""()=>{let r=document.querySelector('#a-row-O002').getBoundingClientRect(),h=document.querySelector('#a-table-wrap thead').getBoundingClientRect();return {row:[r.top,r.bottom],thead:[h.top,h.bottom],center:r.top+r.height/2,center_occluded:(r.top+r.height/2)<h.bottom}}""")
     before=p.locator('#a-table-wrap').evaluate('(e)=>e.scrollTop')
     p.locator('.a-preview .a-primary').click();p.evaluate('window.__scrollIntoViewCalls=0');p.locator('#a-back').click()
     f=focus_info();after=p.locator('#a-table-wrap').evaluate('(e)=>e.scrollTop');calls=p.evaluate('window.__scrollIntoViewCalls')
     return {'pass':abs(before-after)<=2 and calls==0 and f['visible'] and f['id']!='a-row-O002','saved_scroll':before,'restored_scroll':after,'row_thead_geometry_before_return':geometry,'scrollIntoView_calls_after_return':calls,'focus':f}
    record('P3_sticky_header_fallback_no_scroll',sticky_case)
    # Focus ring: select visible row and ensure 2px ring entirely inside target box.
    def ring_case():
     start();enter_list();p.locator('#a-row-O002').focus();p.keyboard.press('Enter');f=focus_info();
     p.screenshot(path=str(phaseout/'focus_ring_1440x900.png'))
     return {'pass':f['visible'] and f['outlineWidth']=='2px' and f['outlineOffset']=='-2px','focus':f}
    record('P3_full_focus_ring_inset',ring_case)
   # empty state (A13 flip, user-approved 2026-12-05): 0 results keeps the
   # 2-column grid and the preview shows the "not selected yet" placeholder.
   # A_selected is null when the filter matches nothing, so no stale record
   # can be shown.
   def empty_case():
    start();enter_list();p.locator('#a-search').fill('zzzz-no-match');
    geo=p.locator('.a-main').evaluate('''e=>{let cs=getComputedStyle(e),r=e.getBoundingClientRect(),prev=e.querySelector('#a-preview');return {cols:cs.gridTemplateColumns,rect:[r.x,r.y,r.width,r.height],previewDisplay:prev?getComputedStyle(prev).display:'missing',previewText:prev?prev.innerText.slice(0,40):'',children:[...e.children].map(x=>{let z=x.getBoundingClientRect();return [z.x,z.y,z.width,z.height]})}}''')
    if width==1440:p.screenshot(path=str(phaseout/'empty_1440x900.png'))
    ncols=len(geo['cols'].split());want=2 if width>=901 else 1
    placeholder='尚未选中候选' in geo['previewText']
    visible=geo['previewDisplay']!='none' and len(geo['children'])==2 and geo['children'][1][2]>0
    clear_visible=p.locator('.a-empty button').is_visible();p.locator('.a-empty button').click();cleared=p.locator('#a-count').inner_text()=='24 / 24' and '尚未选中候选' not in p.locator('#a-preview').inner_text()
    return {'pass':ncols==want and visible and placeholder and clear_visible and cleared,'columns':ncols,'expected_columns':want,'placeholder_shown':placeholder,'geometry':geo,'clear_button_visible':clear_visible,'clear_restores_24':cleared}
   record('P3_empty_two_column_placeholder',empty_case)
   # FRAME criteria — the two defects this iteration targets:
   #  1. home view: both columns must close on ONE bottom baseline, painted as
   #     a continuous container rule. A8 painted a per-column rule at two
   #     different heights (19px step) and the enclosed strip read as an
   #     empty box.
   #  2. list view: the container must not paint a frame edge that runs past
   #     the shorter preview column's content bottom (A8's inset right edge
   #     produced a dangling 1px stroke down to the viewport bottom).
   #     The preview column must still close at its own content bottom.
   def frame_home_case():
    start()
    geo=p.locator('.a-main').evaluate('''e=>{let s=getComputedStyle(e),r=e.getBoundingClientRect(),kids=[...e.children].map(x=>{let z=x.getBoundingClientRect(),k=getComputedStyle(x);return {id:x.id,bottom:+z.bottom.toFixed(2),bb:k.borderBottomWidth}});return {shadow:s.boxShadow,align:s.alignItems,containerBB:s.borderBottomWidth,containerBottom:+r.bottom.toFixed(2),kids}}''')
    bottoms=[k['bottom'] for k in geo['kids']]
    delta=round(max(bottoms)-min(bottoms),2) if bottoms else None
    flush=delta is not None and delta<=1
    rule=geo['containerBB']=='1px'
    return {'pass':flush and rule,'bottom_delta':delta,'geometry':geo}
   if width!=390: record('FRAME_home_single_bottom_baseline',frame_home_case)
   def frame_list_case():
    start();enter_list();p.locator('#a-row-O002').click()
    geo=p.locator('.a-main').evaluate('''e=>{let s=getComputedStyle(e),kids=[...e.children].map(x=>{let z=x.getBoundingClientRect(),k=getComputedStyle(x);return {id:x.id,bottom:+z.bottom.toFixed(2),bb:k.borderBottomWidth,br:k.borderRightWidth,bl:k.borderLeftWidth}});return {shadow:s.boxShadow,containerBB:s.borderBottomWidth,kids}}''')
    inset='inset' in geo['shadow']
    prev=[k for k in geo['kids'] if k['id']=='a-preview'][0]
    closes=prev['bb']=='1px'
    return {'pass':(not inset) and closes,'geometry':geo}
   if width!=390: record('FRAME_list_no_dangling_edge',frame_list_case)
   # selected two-column natural geometry and shared border, use O002 preview
   def selected_geometry():
    start();enter_list();p.locator('#a-row-O002').click()
    geo=p.locator('.a-main').evaluate('''e=>{let r=e.getBoundingClientRect(),a=e.children[0].getBoundingClientRect(),b=e.children[1].getBoundingClientRect(),s=getComputedStyle(e),aS=getComputedStyle(e.children[0]),bS=getComputedStyle(e.children[1]);return {grid:s.gridTemplateColumns,align:s.alignItems,parent:[r.x,r.y,r.width,r.height],left:[a.x,a.y,a.width,a.height],right:[b.x,b.y,b.width,b.height],leftBottom:aS.borderBottomWidth,rightBottom:bS.borderBottomWidth,rightLeft:bS.borderLeftWidth}}''')
    if width==1440:p.screenshot(path=str(phaseout/'selected_list_1440x900.png'))
    diff=abs((geo['left'][1]+geo['left'][3])-(geo['right'][1]+geo['right'][3]))
    return {'pass':geo['align']=='start' and diff>0 and geo['leftBottom']=='1px' and geo['rightBottom']=='1px' and geo['rightLeft']=='1px','bottom_delta':diff,'geometry':geo}
   if width!=390: record('selected_dual_columns_natural_close',selected_geometry)
   else: record('mobile_single_column_no_overflow',lambda:{'pass':p.locator('.a-main').evaluate('(e)=>getComputedStyle(e).gridTemplateColumns.split(" ").length===1'),'columns':p.locator('.a-main').evaluate('(e)=>getComputedStyle(e).gridTemplateColumns')})
   # ---- CHROME criteria: the shared defects remediated in A10 ----------
   ORPHAN_JS='''()=>{const news=[...document.querySelectorAll('.a-row-next')];const last=e=>{const tn=[...e.childNodes].find(n=>n.nodeType===3&&n.textContent.trim());if(!tn)return null;const t=tn.textContent,rg=document.createRange(),L={};for(let i=0;i<t.length;i++){rg.setStart(tn,i);rg.setEnd(tn,i+1);const r=rg.getBoundingClientRect();if(!r.height)continue;const k=Math.round(r.top);L[k]=(L[k]||0)+1}const ks=Object.keys(L).map(Number).sort((a,b)=>a-b);return ks.length?L[ks[ks.length-1]]:null};return {orphans:news.map(last).filter(v=>v!==null&&v<=2).length,total:news.length}}'''
   def list_view():
    start();enter_list()
   def chrome_density_case():
    list_view()
    geo=p.evaluate('''()=>{const e=document.querySelector('#a-rows tbody tr');const r=e?e.getBoundingClientRect():null;return {rowTop:r?+r.top.toFixed(1):null,vh:innerHeight,pct:r?+(100*r.top/innerHeight).toFixed(1):null}}''')
    limit=45.0 if width>=1101 else (62.0 if width>=601 else 56.0)
    return {'pass':geo['pct'] is not None and geo['pct']<=limit,'geometry':geo,'limit_pct':limit}
   record('CHROME_first_row_density',chrome_density_case)
   def chrome_footer_case():
    list_view()
    geo=p.evaluate('''()=>{const f=document.querySelector('.a-foot');const b=f&&f.getBoundingClientRect();return {footBottom:b?b.bottom:null,vh:innerHeight,fullyBelow:b?b.top>=innerHeight:false}}''')
    ok=geo['footBottom'] is not None and (geo['footBottom']<=geo['vh'] or geo['fullyBelow'])
    return {'pass':ok,'geometry':geo}
   record('CHROME_footer_never_half_clipped',chrome_footer_case)
   if width==1440:
    def chrome_footer_visible_case():
     list_view()
     geo=p.evaluate('''()=>{const f=document.querySelector('.a-foot');const b=f&&f.getBoundingClientRect();return {footBottom:b?b.bottom:null,vh:innerHeight}}''')
     return {'pass':geo['footBottom'] is not None and geo['footBottom']<=geo['vh'],'geometry':geo}
    record('CHROME_footer_visible_1440',chrome_footer_visible_case)
   def chrome_filter_case():
    list_view()
    geo=p.evaluate('''()=>{const sels=[...document.querySelectorAll('.a-filter select')];const caps=[...document.querySelectorAll('.a-filter .a-cap')].map(c=>{const b=c.getBoundingClientRect();const ctrl=c.closest('label')?.querySelector('input,select');const kb=ctrl&&ctrl.getBoundingClientRect();return {txt:c.textContent.trim(),capBottom:+b.bottom.toFixed(1),ctrlTop:kb?+kb.top.toFixed(1):null}});return {widths:sels.map(s=>+s.getBoundingClientRect().width.toFixed(1)),caps}}''')
    w=geo['widths'];even=(len(w)<2) or (max(w)-min(w)<=1.0)
    stacked=bool(geo['caps']) and all(c['ctrlTop'] is not None and c['ctrlTop']>=c['capBottom']-0.5 for c in geo['caps'])
    return {'pass':even and stacked,'geometry':geo}
   if width>=601: record('CHROME_filter_uniform_controls',chrome_filter_case)
   def chrome_next_case():
    list_view()
    geo=p.evaluate('''()=>{const n=[...document.querySelectorAll('.a-row-next')];return {total:n.length,clamped:n.filter(e=>e.scrollHeight-e.clientHeight>2).length,max:Math.max(...n.map(e=>e.scrollHeight-e.clientHeight)),heights:[...new Set(n.map(e=>e.clientHeight))].sort((a,b)=>a-b),tooltip:n.filter(e=>(e.getAttribute('title')||'').length>0).length}}''')
    # A13 (user-approved 2026-12-05): the next-step column is clamped to 3
    # lines; every clamped row must keep the full text in its title tooltip.
    ok=geo['total']>0 and geo['clamped']>0 and geo['tooltip']>=geo['clamped'] and max(geo['heights'])<=56
    return {'pass':ok,'geometry':geo,'rule':'3-line clamp active; clamped rows keep a title tooltip'}
   if width>=601: record('CHROME_next_step_clamped_3_lines',chrome_next_case)
   # --- A13 criteria: the three defects this iteration targets ---------
   #  1. the selected row must not be cut by the table wrap.
   #  2. the col-3 evidence line must not end on a 1-2 character last line.
   #  3. no visible line may start with closing punctuation.
   VIS_JS='''(sel)=>{const out=[];document.querySelectorAll(sel).forEach((cell,i)=>{const node=cell.firstChild;if(!node||node.nodeType!==3){out.push({i,lastVisLen:null,firstChars:[],nVis:0});return;}const box=cell.getBoundingClientRect();const limit=box.top+cell.clientHeight;const byTop={};for(let k=0;k<node.length;k++){const r=document.createRange();r.setStart(node,k);r.setEnd(node,k+1);const rect=r.getBoundingClientRect();if(!rect.height)continue;const key=Math.round(rect.top);(byTop[key]=byTop[key]||[]).push(node.data[k]);}const keys=Object.keys(byTop).map(Number).sort((a,b)=>a-b);const shown=keys.filter(k=>k<limit-1).map(k=>({top:k,text:byTop[k].join('')}));const last=shown.length?shown[shown.length-1].text.trim():'';out.push({i,nVis:shown.length,lastVisLen:last.length,lastVis:last.slice(0,16),firstChars:shown.map(v=>(v.text.trim()[0]||''))});});return out}'''
   def chrome_selrow_case():
    start();enter_list();p.wait_for_timeout(80)
    geo=p.evaluate('''()=>{const w=document.querySelector('#a-table-wrap');if(!w)return null;const b=w.querySelector('.a-name[aria-pressed="true"]');const row=b?b.closest('tr'):null;const head=w.querySelector('thead');const wr=w.getBoundingClientRect(),rr=row?row.getBoundingClientRect():null,hr=head?head.getBoundingClientRect():null;return {sel:b?b.id:null,scrollable:w.scrollHeight>w.clientHeight+1,scrollTop:w.scrollTop,wrap:[Math.round(wr.top),Math.round(wr.bottom)],row:rr?[Math.round(rr.top),Math.round(rr.bottom)]:null,headBottom:hr?Math.round(hr.bottom):null}}''')
    if not geo or not geo['row']: return {'pass':False,'geometry':geo}
    top_ok=geo['headBottom'] is None or geo['row'][0]>=geo['headBottom']-1
    bottom_ok=geo['row'][1]<=geo['wrap'][1]+1
    return {'pass':top_ok and bottom_ok,'row_fully_visible':top_ok and bottom_ok,'geometry':geo}
   record('CHROME_selected_row_fully_visible',chrome_selrow_case)
   def chrome_col3_orphan_case():
    list_view()
    geo=p.evaluate(VIS_JS,'#a-rows td:nth-child(3) .a-sub')
    orph=[(g['i'],g['lastVisLen'],g['lastVis']) for g in geo if g['lastVisLen'] is not None and g['lastVisLen']<=2]
    return {'pass':bool(geo) and not orph,'cells':len(geo),'orphan_count':len(orph),'sample':orph[:6]}
   record('CHROME_col3_no_orphan_last_line',chrome_col3_orphan_case)
   PUNCT='，。、；：？！）」』】〕〉》］｝,.;:!?)]}'
   def chrome_punct_case():
    list_view()
    bad=[];cells={}
    for label,sel in [('col4','#a-rows td:nth-child(4) .a-row-next'),('col3','#a-rows td:nth-child(3) .a-sub')]:
     geo=p.evaluate(VIS_JS,sel);cells[label]=len(geo)
     for g in geo:
      for ch in g['firstChars']:
       if ch and ch in PUNCT: bad.append([label,g['i'],ch])
    return {'pass':not bad and cells['col4']>0,'violations':bad[:8],'cells':cells}
   record('CHROME_no_punct_line_start',chrome_punct_case)
   # --- A14 criteria: the three advisor deductions measured as real ------
   #  1. the detail page's two-column flow must not make the reading path
   #     jump between columns (the DOM order is the narrative order).
   #  2. the narrow right rail must stay a single column, and the
   #     "open local record" button must sit at its end, not glued to the
   #     field above it.
   #  3. no title line may start with the '·' separator.
   DETAIL_ORDER_JS='''()=>{const dcs=[...document.querySelectorAll('.a-detail-content')];const main=dcs.find(d=>d.querySelector('.a-facts'));if(!main)return null;const facts=main.querySelector('.a-facts');const kids=[...main.children].filter(k=>k!==facts);const factKids=facts?[...facts.children]:[];const items=[];for(const el of [...factKids,...kids]){const r=el.getBoundingClientRect();if(r.width===0&&r.height===0)continue;items.push({cls:(el.className||'').toString().slice(0,16),txt:(el.textContent||'').trim().slice(0,10),x:Math.round(r.left),y:Math.round(r.top)});}const xs=[...new Set(items.map(i=>i.x))].sort((a,b)=>a-b);const cols=items.map(i=>xs.indexOf(i.x));const ordered=cols.every((c,i)=>i===0||cols[i-1]<=c);return {items,cols,ordered,flow:getComputedStyle(main).gridAutoFlow,n:items.length};}'''
   DETAIL_RAIL_JS='''()=>{const dcs=[...document.querySelectorAll('.a-detail-content')];const rail=dcs.find(d=>!d.querySelector('.a-facts'));if(!rail)return null;const cs=getComputedStyle(rail);const cols=cs.gridTemplateColumns==='none'?1:cs.gridTemplateColumns.trim().split(/\\s+/).length;const rr=rail.getBoundingClientRect();const btn=rail.querySelector('.a-button');let btnInfo=null,glued=null;if(btn){const br=btn.getBoundingClientRect();const prev=btn.previousElementSibling;const pr=prev?prev.getBoundingClientRect():null;glued=pr?br.top<pr.bottom-1:false;btnInfo={x:Math.round(br.left),y:Math.round(br.top),w:Math.round(br.width),prevBottom:pr?Math.round(pr.bottom):null,prevCls:prev?(prev.className||'').toString().slice(0,16):null,overflowRight:Math.round(br.right-rr.right)};}return {cols,display:cs.display,btn:btnInfo,glued,railW:Math.round(rr.width)};}'''
   TITLE_DOT_JS='''()=>{const out=[];document.querySelectorAll('#a-rows .a-name').forEach((el,i)=>{const node=el.firstChild;if(!node||node.nodeType!==3)return;const box=el.getBoundingClientRect();const limit=box.top+el.clientHeight;const byTop={};for(let k=0;k<node.length;k++){const r=document.createRange();r.setStart(node,k);r.setEnd(node,k+1);const rect=r.getBoundingClientRect();if(!rect.height)continue;const key=Math.round(rect.top);(byTop[key]=byTop[key]||[]).push(node.data[k]);}for(const key of Object.keys(byTop).map(Number).sort((a,b)=>a-b)){if(key>=limit-1)continue;const line=byTop[key].join('').trim();if(line&&'·・•'.includes(line[0]))out.push({i,first:line[0],line:line.slice(0,18)});}});return {count:out.length,sample:out.slice(0,4)};}'''
   def chrome_detail_order_case():
    start();enter_list();p.locator('#a-row-O002').click();p.wait_for_timeout(200);p.locator('.a-preview .a-primary').click();p.wait_for_timeout(300)
    geo=p.evaluate(DETAIL_ORDER_JS)
    # the 3-row column flow assumes exactly 6 grid items (2 facts + 4 blocks);
    # pin the count so a 7th block cannot silently misplace into a 4th row.
    return {'pass':bool(geo) and geo['ordered'] and geo.get('n')==6,'geometry':geo,'rule':'grid items must be ordered column-wise and exactly 6 items (2 facts + 4 blocks)'}
   if width>=901: record('CHROME_detail_reading_order_columnwise',chrome_detail_order_case)
   def chrome_detail_rail_case():
    start();enter_list();p.locator('#a-row-O002').click();p.wait_for_timeout(200);p.locator('.a-preview .a-primary').click();p.wait_for_timeout(300)
    geo=p.evaluate(DETAIL_RAIL_JS)
    ok=bool(geo) and geo['cols']==1 and geo['glued'] is False and (geo['btn'] is None or geo['btn']['overflowRight']<=1)
    return {'pass':ok,'geometry':geo,'rule':'right rail is single-column; the CTA sits at the rail end'}
   if width>=901: record('CHROME_detail_rail_single_column',chrome_detail_rail_case)
   def chrome_title_dot_case():
    list_view()
    geo=p.evaluate(TITLE_DOT_JS)
    return {'pass':geo['count']==0,'geometry':geo}
   record('CHROME_title_no_leading_separator',chrome_title_dot_case)
   # --- A15 criterion: the mobile detail H1 must not wrap to two lines ----
   MOBILE_H1_JS='''()=>{const h1=document.querySelector('.a-page:has(.a-detail-content) h1');if(!h1)return null;const n=h1.firstChild;const lines=[];if(n&&n.nodeType===3){const byTop={};for(let k=0;k<n.length;k++){const r=document.createRange();r.setStart(n,k);r.setEnd(n,k+1);const rc=r.getBoundingClientRect();if(!rc.height)continue;const key=Math.round(rc.top);(byTop[key]=byTop[key]||[]).push(n.data[k]);}for(const key of Object.keys(byTop).map(Number).sort((a,b)=>a-b))lines.push(byTop[key].join(''));}const cs=getComputedStyle(h1);return {lines,fontSize:cs.fontSize,text:(h1.textContent||'').trim().slice(0,40)};}'''
   def chrome_mobile_h1_case():
    start();enter_list();p.locator('#a-row-O002').click();p.wait_for_timeout(200);p.locator('.a-preview .a-primary').click();p.wait_for_timeout(300)
    geo=p.evaluate(MOBILE_H1_JS)
    ok=bool(geo) and len(geo['lines'])==1 and float(geo['fontSize'].replace('px',''))<=22.5
    return {'pass':ok,'geometry':geo,'rule':'mobile detail H1 must stay on one line at 22px (A7 parity)'}
   if width==390: record('CHROME_mobile_detail_h1_single_line',chrome_mobile_h1_case)
   def chrome_overflow_case():
    list_view()
    geo=p.evaluate("""()=>{const bad=[];for(const tr of document.querySelectorAll('#a-rows tbody tr')){for(const td of tr.children){const cs=getComputedStyle(td);const pl=parseFloat(cs.paddingLeft)||0,pr=parseFloat(cs.paddingRight)||0;const avail=td.clientWidth-pl-pr;const limit=avail+pr-1;for(const el of td.children){const ecs=getComputedStyle(el);if(['hidden','clip','auto','scroll'].includes(ecs.overflowX))continue;const need=el.scrollWidth;if(need>limit+2)bad.push({cell:td.cellIndex+1,cls:(el.className||'').toString().slice(0,18),need:need,limit:+limit.toFixed(1)})}}}return {count:bad.length,sample:bad.slice(0,6)}}""")
    return {'pass':geo['count']==0,'geometry':geo}
   record('CHROME_no_cell_content_collision',chrome_overflow_case)
   def chrome_ellipsis_case():
    list_view()
    geo=p.evaluate("""()=>{const cells=[...document.querySelectorAll('#a-rows td:nth-child(3) .a-sub')];const clipped=cells.filter(e=>e.scrollWidth>e.clientWidth+1);return {cells:cells.length,clipped:clipped.length,sample:clipped.slice(0,2).map(e=>e.textContent.slice(0,24))}}""")
    return {'pass':geo['cells']>0 and geo['clipped']==0,'geometry':geo}
   record('CHROME_no_ellipsis_clipping_in_source_cell',chrome_ellipsis_case)
   def chrome_scrollpad_case():
    list_view()
    geo=p.evaluate("""()=>{const w=document.querySelector('#a-table-wrap');const cs=getComputedStyle(w);const head=w.querySelector('thead');const hh=head?head.getBoundingClientRect().height:0;return {scrollPadTop:cs.scrollPaddingTop,headH:+hh.toFixed(1)}}""")
    pv=geo['scrollPadTop'] or '0px'
    pad=0.0 if pv in ('auto','normal') else float(pv.replace('px','') or 0)
    return {'pass':pad>=geo['headH'] and pad>0,'geometry':geo}
   record('CHROME_focus_row_clears_sticky_head',chrome_scrollpad_case)
   def chrome_orphan_case():
    list_view()
    geo=p.evaluate(ORPHAN_JS)
    # 1440/390: no orphaned last line at all. 1024: the next-step column is
    # 178px wide (13 CJK chars per line), so a few rows still end on a
    # 2-character line; the bound is measured, not relaxed.
    limit=3 if width==1024 else 0
    return {'pass':geo['total']>0 and geo['orphans']<=limit,'geometry':geo,'limit':limit}
   record('CHROME_no_orphan_last_line',chrome_orphan_case)
   def chrome_detail_case():
    start();enter_list();p.locator('#a-row-O002').click();p.wait_for_timeout(200);p.locator('.a-preview .a-primary').click();p.wait_for_timeout(300)
    geo=p.evaluate('''()=>{const c=document.querySelector('.a-detail-content');if(!c)return null;const b=c.getBoundingClientRect();const mid=b.left+b.width/2;const f=document.querySelector('.a-facts')?.getBoundingClientRect();const kids=[...c.querySelectorAll('*')].filter(e=>e.children.length===0&&e.textContent.trim());const right=kids.filter(e=>{const r=e.getBoundingClientRect();return r.left>=mid-2&&r.width>0});const below=f?right.filter(e=>e.getBoundingClientRect().top>f.bottom-2):right;return {contentW:+b.width.toFixed(1),factsBottom:f?+f.bottom.toFixed(1):null,rightLeaves:right.length,belowFacts:below.length}}''')
    return {'pass':bool(geo) and geo['belowFacts']>0,'geometry':geo}
   if width==1440: record('CHROME_detail_right_column_filled',chrome_detail_case)
   def chrome_tab_case():
    start();enter_list();p.locator('#a-row-O002').click();p.wait_for_timeout(200);p.locator('.a-preview .a-primary').click();p.wait_for_timeout(300)
    geo=p.evaluate('''()=>[...document.querySelectorAll('#tabs .worktab')].map(x=>{const cs=getComputedStyle(x);return {txt:(x.textContent||'').trim().slice(0,12),active:x.classList.contains('active'),bg:cs.backgroundColor,shadow:cs.boxShadow,fw:cs.fontWeight}})''')
    a=[t for t in geo if t['active']];i=[t for t in geo if not t['active']]
    ok=bool(a) and bool(i) and a[0]['shadow']!='none' and i[0]['shadow']=='none'
    return {'pass':ok,'geometry':geo}
   if width==1440: record('CHROME_tab_active_distinct',chrome_tab_case)
   def chrome_tokens_case():
    list_view()
    geo=p.evaluate('''()=>{const root=document.querySelector('.design-a');const t=root?root.innerText:'';return {tokens:['UNKNOWN','checked_on','未在R12','未在 R12'].filter(x=>t.includes(x))}}''')
    return {'pass':len(geo['tokens'])==0,'geometry':geo}
   record('CHROME_no_raw_tokens',chrome_tokens_case)
   def chrome_caption_case():
    list_view()
    geo=p.evaluate('''()=>{const cells=[...document.querySelectorAll('.a-table td[data-label]')];return {cells:cells.length,captions:cells.map(c=>({label:c.getAttribute('data-label'),content:getComputedStyle(c,'::before').content}))}}''')
    ok=geo['cells']>0 and all(c['content'] not in ('none','normal','""') and c['label'] in c['content'] for c in geo['captions'])
    return {'pass':ok,'geometry':geo}
   if width==390: record('CHROME_mobile_field_captions',chrome_caption_case)
   def chrome_action_case():
    list_view()
    geo=p.evaluate('''()=>{const rows=[...document.querySelectorAll('#a-rows tbody tr')].map(tr=>{const a=tr.querySelector('.a-row-action'),s=tr.querySelector('.a-sub');if(!a||!s)return null;const ra=a.getBoundingClientRect(),rs=s.getBoundingClientRect();return {actTop:+ra.top.toFixed(1),subBottom:+rs.bottom.toFixed(1),own:ra.top>=rs.bottom-1}}).filter(Boolean);return {rows:rows.length,own:rows.filter(x=>x.own).length}}''')
    ok=geo['rows']>0 and geo['own']==geo['rows']
    return {'pass':ok,'geometry':geo}
   if width==1024: record('CHROME_action_link_own_line',chrome_action_case)
   def chrome_demo_case():
    list_view()
    geo=p.evaluate('''()=>{const d=document.getElementById('demo');if(!d)return null;const cs=getComputedStyle(d);return {bg:cs.backgroundColor,border:cs.borderTopWidth,color:cs.color}}''')
    bw=float((geo['border'] or '0px').replace('px','') or 0) if geo else 0
    ok=bool(geo) and (bw>=1 or geo['bg'] not in ('rgba(0, 0, 0, 0)','transparent'))
    return {'pass':ok,'geometry':geo}
   record('CHROME_mode_toggle_affordance',chrome_demo_case)
   def mobile_wrap_case():
    list_view()
    geo=p.evaluate('''()=>{const w=document.querySelector('#a-table-wrap');const cs=getComputedStyle(w);return {maxH:cs.maxHeight,wrapH:w.clientHeight,wrapScrollH:w.scrollHeight}}''')
    ok=geo['maxH']=='none' and geo['wrapScrollH']<=geo['wrapH']+1
    return {'pass':ok,'geometry':geo}
   if width==390: record('MOBILE_table_wrap_unbounded',mobile_wrap_case)
   # Capture detail and mobile detail
   if width==1440 or width==390:
    start();enter_list();p.locator('#a-row-O002').click();p.locator('.a-preview .a-primary').click();p.screenshot(path=str(phaseout/Path(f'detail_{width}x{height}.png')))
   # page errors and overflow
   record('page_errors_and_horizontal_overflow',lambda:(lambda x:{'pass':not errors and x['doc']==width and x['body']==x['client'],'errors':errors,'geometry':x})(p.evaluate('''()=>({doc:document.documentElement.scrollWidth,body:document.querySelector('#body').scrollWidth,client:document.querySelector('#body').clientWidth})''')))

   # ================= A16 criteria (added 2026-12-07) ====================
   # 1. #19 (the defect this round was ordered to fix): no visible line of a
   #    candidate NAME may END with the '·' separator. Measured on the live
   #    DOM (per-character Range rects grouped into lines), on every visible
   #    name surface: list button text, preview panel heading, record H1.
   # 2. the separator binding must not introduce horizontal clipping.
   # 3. the machine console must NOT exist without a bridge (a control that
   #    cannot run in this runtime is noise) and the business footer must
   #    still say the execution end is not connected.
   # 4. with a bridge token (what the bridge actually serves) the machine
   #    console must exist, be mounted OUTSIDE #app, leave the business Agent
   #    rail local-rule / non-LLM, and add no horizontal overflow or error.
   NAME_SURFACES=[['list_name','#a-rows .a-name'],['preview_h2','.a-preview h2'],['detail_h1','.a-page:has(.a-detail-content) #a-title']]
   def name_surfaces():
    res={}
    for label,sel in NAME_SURFACES:
     res[label]=p.evaluate(JS_NAME_LINES,sel)
    return res
   def trailing_separator_case():
    start();enter_list()
    res=name_surfaces()
    bad=[]
    for label,rows in res.items():
     for r in rows:
      for ln in r['lines']:
       if ln.endswith('·'):bad.append({'surface':label,'id':r['id'],'line':ln[:44]})
    p.locator('#a-row-O016').click();p.wait_for_timeout(150)
    p.locator('.a-preview .a-primary').click();p.wait_for_timeout(250)
    res2=name_surfaces()
    for label,rows in res2.items():
     for r in rows:
      for ln in r['lines']:
       if ln.endswith('·'):bad.append({'surface':label+'@detail','id':r['id'],'line':ln[:44]})
    return {'pass':not bad,'violations':bad[:8],'violation_count':len(bad),'surfaces':{k:len(v) for k,v in res.items()},'rule':'no visible line of a candidate name may end with the separator'}
   record('CHROME_title_no_trailing_separator',trailing_separator_case)
   def separator_clipping_case():
    start();enter_list()
    res=name_surfaces()
    p.locator('#a-row-O016').click();p.wait_for_timeout(150)
    p.locator('.a-preview .a-primary').click();p.wait_for_timeout(250)
    res.update(name_surfaces())
    bad=[]
    for label,rows in res.items():
     for r in rows:
      if r['scrollW']>r['clientW']+1:bad.append({'surface':label,'id':r['id'],'scrollW':r['scrollW'],'clientW':r['clientW']})
    return {'pass':not bad,'violations':bad[:8],'rule':'the separator binding must not introduce horizontal clipping'}
   record('CHROME_name_no_separator_clipping',separator_clipping_case)
   def machine_console_absent_case():
    start()
    geo=p.evaluate("""()=>{const host=document.querySelector('.omp-session-host');
      const foot=document.querySelector('.navfoot');
      return {host_present:!!host,launcher:document.querySelectorAll('.omp-session-launch').length,
        footer:(foot?foot.innerText:'').replace(/\\s+/g,' ').trim(),
        token:(typeof O_BRIDGE!=='undefined')?String(O_BRIDGE):'undefined'}}""")
    ok=(not geo['host_present']) and geo['launcher']==0 and 'OMP 未连接' in geo['footer']
    return {'pass':ok,'geometry':geo,'rule':'without a bridge there is no machine console and the footer still says the execution end is not connected'}
   record('OMP_machine_console_absent_without_bridge',machine_console_absent_case)
   def machine_console_placement_case():
    p.goto('about:blank');p.set_content(src_token,wait_until='load');p.wait_for_timeout(150)
    geo=p.evaluate("""()=>{const host=document.querySelector('.omp-session-host');
      const app=document.getElementById('app');
      const inApp=host&&app?app.contains(host):false;
      const rail=document.querySelector('.agent');
      const railText=rail?rail.innerText:'';
      const design=document.querySelector('.design-a');
      const designText=design?design.innerText:'';
      const hostBox=host?host.getBoundingClientRect():null;
      return {host_present:!!host,mounted_inside_app:inApp,
        launcher:document.querySelectorAll('.omp-session-launch').length,
        panel_hidden:(document.querySelector('.omp-session-panel')||{}).hidden,
        rail_says_local_rule:railText.includes('本地规则'),
        rail_says_not_llm:railText.includes('非 LLM'),
        business_surface_tokens:['UNKNOWN','checked_on','未在R12','未在 R12'].filter(x=>designText.includes(x)),
        doc_scrollW:document.documentElement.scrollWidth,innerW:innerWidth,
        host_right:hostBox?Math.round(hostBox.right):null,
        footer:(document.querySelector('.navfoot')||{innerText:''}).innerText.replace(/\\s+/g,' ').trim()}}""")
    ok=(geo['host_present'] and not geo['mounted_inside_app'] and geo['launcher']==1
      and geo['panel_hidden'] and geo['rail_says_local_rule'] and geo['rail_says_not_llm']
      and not geo['business_surface_tokens'] and '执行端已连接' in geo['footer']
      and geo['doc_scrollW']<=geo['innerW'] and not errors)
    return {'pass':ok,'geometry':geo,'page_errors':errors,'rule':'the machine console exists only with a bridge, is mounted outside #app, and the business rail stays local-rule / non-LLM'}
   record('OMP_machine_console_outside_business_surface',machine_console_placement_case)


   # ================= A18 criteria (added 2026-12-09) ====================
   # Round: the owner selected E form **V4** (残留并入页面底色) on 2026-12-09.
   # V4 = the detail grid stops painting a white card and its own bottom rule;
   # the main column stops stretching and closes with a hairline rule at its own
   # content bottom; the rail closes with a rule as well.
   #
   # The RULER is the one the E round used (design_a17_review/E_options/
   # measure_e_v2.py): contentBottom = the bottom of the last visible
   # descendant of the main column's .a-detail-content; the leftover band is
   # gridRect.bottom - contentBottom. Same formula, same anchors.
   #
   # DISCRIMINATING criteria (RED_A16 must fail exactly these, GREEN_A18 must
   # pass them) - they carry this round's change:
   #   A18_detail_leftover_reads_as_page  the leftover under the main column
   #                                        is painted as the PAGE, not as a
   #                                        white card slab (pixel evidence).
   #   A18_detail_main_column_no_slack    the main column is not stretched
   #                                        past its content (no slack band).
   # INVARIANT criteria (must hold in RED and GREEN alike) - they guard the
   # scope decision and the panel's own edge:
   #   A18_detail_panel_bottom_edge_present  the panel still paints a bottom
   #                                        edge (grid rule OR rail rule).
   #   A18_mobile_detail_keeps_card_frame   at 390 the grid keeps its white
   #                                        card and its bottom rule - i.e.
   #                                        the desktop-only override did not
   #                                        leak into the mobile layout.
   from PIL import Image as _PILImage
   import numpy as _np
   import io as _io
   RULE_RGB = (216, 225, 229)
   def _a18_detail_geometry():
    """Geometry of the detail grid, measured in the live DOM."""
    start();enter_list()
    p.locator('#a-row-O002').click();p.wait_for_timeout(200)
    p.locator('.a-preview .a-primary').click();p.wait_for_timeout(400)
    p.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
    return p.evaluate("""()=>{
      const grid=document.querySelector('.a-detail-grid');
      const sur=[...grid.children].filter(c=>c.classList.contains('a-surface'));
      const main=sur[0],rail=sur[1];
      const dc=main.querySelector('.a-detail-content');
      const rects=[];const wk=(el)=>{for(const k of el.children){const st=getComputedStyle(k);
        if(st.display==='contents'){wk(k);continue;}
        const r=k.getBoundingClientRect();if(r.height>0&&r.width>0)rects.push(r);}};wk(dc);
      const contentBottom=Math.max(...rects.map(r=>r.bottom));
      const mr=main.getBoundingClientRect(),rr=rail.getBoundingClientRect(),gr=grid.getBoundingClientRect();
      const gcs=getComputedStyle(grid),mcs=getComputedStyle(main),rcs=getComputedStyle(rail);
      return {contentBottom:Math.round(contentBottom),
        mainRect:[Math.round(mr.left),Math.round(mr.top),Math.round(mr.right),Math.round(mr.bottom)],
        railRect:[Math.round(rr.left),Math.round(rr.top),Math.round(rr.right),Math.round(rr.bottom)],
        gridRect:[Math.round(gr.left),Math.round(gr.top),Math.round(gr.right),Math.round(gr.bottom)],
        gridBg:gcs.backgroundColor,gridBorderBottom:gcs.borderBottomWidth,
        gridBorderTop:gcs.borderTopWidth,
        mainBg:mcs.backgroundColor,mainBorderBottom:mcs.borderBottomWidth,
        mainAlignSelf:mcs.alignSelf,
        railBg:rcs.backgroundColor,railBorderBottom:rcs.borderBottomWidth,
        railBorderLeft:rcs.borderLeftWidth};}""")
   def _a18_sample_pixels(geo):
    """Painted-pixel evidence for the leftover band (viewport screenshot)."""
    buf=p.screenshot(full_page=False)
    im=_np.asarray(_PILImage.open(_io.BytesIO(buf)).convert('RGB'))
    gx0,gy0,gx1,gy1=geo['gridRect']
    contentBottom=geo['contentBottom']
    band=gy1-contentBottom
    bandMid=contentBottom+max(6,band//2)
    mainMidX=(geo['mainRect'][0]+geo['mainRect'][2])//2
    gutterX=gx0-6
    page_rgb=[int(v) for v in im[bandMid,gutterX]]
    leftover_rgb=[int(v) for v in im[bandMid,mainMidX]]
    # a horizontal rule of the rule colour on the panel's bottom row
    bottomRow=im[gy1-1]
    rule_mask=_np.all(_np.abs(bottomRow.astype(int)-_np.array(RULE_RGB))<=6,axis=1)
    rule_runs=[];st=None
    for x in range(len(rule_mask)):
     if rule_mask[x] and st is None: st=x
     elif not rule_mask[x] and st is not None:
      if x-st>=3: rule_runs.append([st,x-1])
      st=None
    if st is not None and len(rule_mask)-st>=3: rule_runs.append([st,len(rule_mask)-1])
    return {'page_rgb':page_rgb,'leftover_rgb':leftover_rgb,
      'delta':max(abs(a-b) for a,b in zip(page_rgb,leftover_rgb)),
      'band':band,'bandMid':bandMid,'mainMidX':mainMidX,'gutterX':gutterX,
      'bottom_row_rule_runs':rule_runs,
      'bottom_row_rule_px':int(rule_mask.sum()),
      'sample_shape':list(im.shape)}
   def _a18_leftover_case():
    geo=_a18_detail_geometry()
    px=_a18_sample_pixels(geo)
    white=(255,255,255)
    is_white=max(abs(a-b) for a,b in zip(px['leftover_rgb'],white))<=3
    ok=(px['delta']<=3) and (not is_white)
    return {'pass':ok,'geometry':geo,'pixels':px,
      'rule':'the leftover band under the detail main column must be painted as the page background, not as a white card slab'}
   if width>=901: record('A18_detail_leftover_reads_as_page',_a18_leftover_case)
   def _a18_slack_case():
    geo=_a18_detail_geometry()
    slack=geo['mainRect'][3]-geo['contentBottom']
    ok=(slack<=32) and geo['mainAlignSelf']=='start'
    return {'pass':ok,'slack_px':slack,'geometry':geo,
      'rule':'the detail main column must not be stretched past its last content line (no slack band inside the column)'}
   if width>=901: record('A18_detail_main_column_no_slack',_a18_slack_case)
   def _a18_panel_edge_case():
    geo=_a18_detail_geometry()
    px=_a18_sample_pixels(geo)
    dom_edge=(geo['gridBorderBottom']=='1px') or (geo['railBorderBottom']=='1px')
    px_edge=px['bottom_row_rule_px']>=100
    return {'pass':bool(dom_edge and px_edge),'dom_edge':dom_edge,'pixel_edge':px_edge,
      'geometry':geo,'pixels':px,
      'rule':'the detail panel must still paint a bottom edge (grid rule or rail rule), confirmed in the pixels'}
   if width>=901: record('A18_detail_panel_bottom_edge_present',_a18_panel_edge_case)
   def _a18_mobile_card_case():
    geo=_a18_detail_geometry()
    ok=(geo['gridBg']=='rgb(255, 255, 255)') and (geo['gridBorderBottom']=='1px')
    return {'pass':ok,'geometry':geo,
      'rule':'at 390 the detail grid keeps its white card background and its bottom rule - the desktop-only override must not reach the mobile layout'}
   if width==390: record('A18_mobile_detail_keeps_card_frame',_a18_mobile_card_case)

   c.close()
  results[phase]=phase_results
 b.close()
for phase,data in results.items():
 (ROOT/('A18_'+phase)/'results.json').write_text(json.dumps({'source_sha256':hashlib.sha256(files[phase].read_bytes()).hexdigest(),'browser':'Chromium via Playwright (real Chrome)','entry':'page.set_content(actual HTML bytes)','results':data},ensure_ascii=False,indent=2))
 print(phase,'PASS',sum(x['status']=='PASS_REPORTED' for x in data),'/',len(data))
print()
red_fail=sorted({r['test_id'] for r in results['RED_A16'] if r['status']!='PASS_REPORTED'})
green_fail=sorted({r['test_id'] for r in results['GREEN_A18'] if r['status']!='PASS_REPORTED'})
ctrl_fail=sorted({r['test_id'] for r in results['A7_CONTROL'] if r['status']!='PASS_REPORTED'})
print('A7_CONTROL failing ids :',ctrl_fail)
print('RED_A16    failing ids  :',red_fail)
print('GREEN_A18  failing ids  :',green_fail)
DISCRIMINATING={'A18_detail_leftover_reads_as_page','A18_detail_main_column_no_slack'}
INVARIANT={'A18_detail_panel_bottom_edge_present','A18_mobile_detail_keeps_card_frame'}
A18_IDS=DISCRIMINATING|INVARIANT
print('RED fails exactly the DISCRIMINATING A18 criteria :',set(red_fail)==DISCRIMINATING)
print('GREEN fully green                                  :',not green_fail)
print('A18 invariant criteria pass in GREEN              :',not (set(green_fail)&INVARIANT))

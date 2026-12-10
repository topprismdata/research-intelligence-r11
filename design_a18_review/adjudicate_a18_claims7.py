"""Seventh adjudication pass: the seven claims that still lack a measurement.

A1 (seat A, D4, M): "the top-right control group rendering as plain text".
A2 (seat A, D5, M): "the focus ring on FrontierOR Challenge is thinner/lighter
    than K's with a weaker selected-row cue at 1024 (left bar plus tint only,
    no enclosing outline)".
A3 (seat A, D5, K): "mobile relies on a truncated overflow rather than a scroll
    affordance".
B1 (seat B, D3, M): "the empty-state footnote reads '资格 UNKNOWN 不表示符合资格'
    while every badge reads '资格待确认'".
B2 (seat B, D3, M): "the single-column detail pushes 外部事件节点 to the fold".
B3 (seat B, D5, M): "at 1024 the selected row itself falls below the fold while
    the preview panel shows it".
C1 (seat C, D5, M): "the 排序 select is tight against the viewport edge".

INSTRUMENT NOTES
-----------------
A2 is a COMPARATIVE claim about the focus ring, so it must be measured on both
candidates with the same probe: the active element's outline
style/width/colour/offset, and the selected row's own outline/border.

B3 is about the LIST view at 1024: the selected row's rect vs innerHeight,
and the preview panel's rect vs innerHeight.

C1 is about a control's distance from the viewport edge.

Writes a18_claims_measured7.json next to this script.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SRCS = {
    'K_A18': REPO / 'design_a18_review' / 'A18.html',
    'M_A7': REPO / 'design_a16_review' / 'A7_baseline.html',
    'P_A16': REPO / 'design_a16_review' / 'A16.html',
}

# A1 — the top-right control group's own border / weight state
TOPRIGHT = """()=>{
  const btns=[...document.querySelectorAll('button')].filter(b=>{
    const t=(b.innerText||'').trim();return t==='候选台账'||t==='演示沙盒';});
  return btns.map(b=>{const cs=getComputedStyle(b);const r=b.getBoundingClientRect();
    return {txt:(b.innerText||'').trim(),cls:(b.className||'').toString(),
      border:cs.borderTopWidth+' '+cs.borderTopStyle+' '+cs.borderTopColor,
      bg:cs.backgroundColor,color:cs.color,fw:cs.fontWeight,shadow:cs.boxShadow,
      rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]};});}"""

# A2 — the focus ring and the selected row's cue
FOCUS = """()=>{
  const e=document.activeElement;
  let ring=null;
  if(e&&e!==document.body){const cs=getComputedStyle(e);const r=e.getBoundingClientRect();
    ring={id:e.id,tag:e.tagName,outline:cs.outlineStyle+' '+cs.outlineWidth+' '+cs.outlineColor,
      outlineOffset:cs.outlineOffset,rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]};}
  const sel=document.querySelector('.a-row.selected,#a-row-O002');
  let selInfo=null;
  if(sel){const cs=getComputedStyle(sel);const r=sel.getBoundingClientRect();
    const before=getComputedStyle(sel,'::before');
    selInfo={id:sel.id,cls:(sel.className||'').toString(),
      outline:cs.outlineStyle+' '+cs.outlineWidth+' '+cs.outlineColor,
      borderLeft:cs.borderLeftWidth+' '+cs.borderLeftStyle+' '+cs.borderLeftColor,
      background:cs.backgroundColor,boxShadow:cs.boxShadow,
      beforeContent:before.content,beforeBorder:before.borderLeftWidth+' '+before.borderLeftStyle+' '+before.borderLeftColor,
      rect:[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)],
      belowFoldPx:Math.max(0,Math.round(r.bottom-innerHeight))};}
  return {ring:ring,selected:selInfo,innerH:innerHeight};}"""

# A3 — mobile overflow: is there a scroll affordance, or a clipped overflow?
OVERFLOW = """()=>{
  const de=document.documentElement;const body=document.getElementById('body');
  const wrap=document.getElementById('a-table-wrap');
  const wide=[...document.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect();
    return r.width>0&&r.right>innerWidth+1;}).slice(0,6).map(e=>({tag:e.tagName,
    cls:(e.className||'').toString().slice(0,28),right:Math.round(e.getBoundingClientRect().right),
    text:(e.innerText||'').trim().slice(0,20)}));
  return {docScrollH:de.scrollHeight,docClientH:de.clientHeight,docOverflowPx:de.scrollHeight-de.clientHeight,
    bodyScrollH:body?body.scrollHeight:null,bodyClientH:body?body.clientHeight:null,
    bodyOverflowPx:body?body.scrollHeight-body.clientHeight:null,
    docScrollable:de.scrollHeight>de.clientHeight+1,
    bodyScrollable:body?(body.scrollHeight>body.clientHeight+1):null,
    wrapMaxH:wrap?getComputedStyle(wrap).maxHeight:null,
    elementsWiderThanViewport:wide,innerW:innerWidth,innerH:innerHeight};}"""

# B1 — the empty state's footnote text and the badge vocabulary
EMPTY = """()=>{
  const inp=document.querySelector('#a-search');
  if(inp){inp.value='zzzz-no-match';inp.dispatchEvent(new Event('input',{bubbles:true}));}
  const empty=document.querySelector('.a-empty');
  const et=empty?(empty.innerText||''):null;
  const badges=[...document.querySelectorAll('.a-badge,.a-unknown-label,.a-qual')]
    .map(e=>(e.innerText||'').trim()).filter(Boolean);
  return {emptyText:et?et.replace(/\\s+/g,' ').trim():null,
    emptyPresent:!!empty,
    badges:[...new Set(badges)].slice(0,8),
    footnoteCandidates:[...document.querySelectorAll('.a-empty *,#a-body *')]
      .filter(e=>e.children.length===0&&(e.innerText||'').includes('不表示符合资格'))
      .map(e=>(e.innerText||'').replace(/\\s+/g,' ').trim()).slice(0,3)};}"""

# B2 — the detail view: is 外部事件节点 below the fold?
DETAIL_FOLD = """()=>{
  const d=document.querySelector('.design-a');
  const t=d?(d.innerText||''):'';
  const nodes=[...document.querySelectorAll('*')].filter(e=>e.children.length===0&&(e.innerText||'').includes('外部事件节点'));
  const hit=nodes.map(e=>{const r=e.getBoundingClientRect();
    return {text:(e.innerText||'').trim().slice(0,24),top:Math.round(r.top),bottom:Math.round(r.bottom),
      belowFoldPx:Math.max(0,Math.round(r.bottom-innerHeight))};});
  const blocks=[...document.querySelectorAll('.a-detail-content .a-block')]
    .map(e=>{const r=e.getBoundingClientRect();return {head:(e.querySelector('dt,h3,dt')?e.querySelector('dt,h3,dt').innerText:'').trim().slice(0,16),
      top:Math.round(r.top),bottom:Math.round(r.bottom),belowFoldPx:Math.max(0,Math.round(r.bottom-innerHeight))};});
  return {eventNode:hit,blocks:blocks.slice(0,10),innerH:innerHeight,
    hasEventText:t.includes('外部事件节点')};}"""

# B3 + C1 — the list view: the selected row vs the fold, and the sort select's edge distance
LIST_FOLD = """()=>{
  const sel=document.querySelector('#a-row-O002');
  const sr=sel?sel.getBoundingClientRect():null;
  const prev=document.querySelector('#a-preview,.a-preview');
  const pr=prev?prev.getBoundingClientRect():null;
  const sels=[...document.querySelectorAll('select')];
  const s=sels.find(x=>{const t=(x.innerText||'');return t.includes('日期')||t.includes('排序');});
  const ss=s?s.getBoundingClientRect():null;
  const wrap=document.getElementById('a-table-wrap');
  const wr=wrap?wrap.getBoundingClientRect():null;
  return {selectedRow:(sr?[Math.round(sr.top),Math.round(sr.bottom)]:null),
    selectedBelowFoldPx:sr?Math.max(0,Math.round(sr.bottom-innerHeight)):null,
    selectedVisibleInWrap:(sr&&wr)?(sr.bottom>wr.top+1&&sr.top<wr.bottom-1):null,
    previewPanel:(pr?[Math.round(pr.top),Math.round(pr.bottom)]:null),
    previewBelowFoldPx:pr?Math.max(0,Math.round(pr.bottom-innerHeight)):null,
    sortSelect:(ss?[Math.round(ss.left),Math.round(ss.right),Math.round(ss.width)]:null),
    sortSelectGapToRightEdge:ss?Math.round(innerWidth-ss.right):null,
    sortSelectGapToLeftEdge:ss?Math.round(ss.left):null,
    innerH:innerHeight,innerW:innerWidth};}"""


def run(pg, src, viewport):
    pg.set_viewport_size(viewport)
    pg.goto(src.resolve().as_uri(), wait_until='load')
    pg.wait_for_timeout(250)
    out = {}
    try:
        pg.get_by_role('button', name='机会管理', exact=True).click(timeout=5000)
        pg.wait_for_timeout(300)
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(350)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
        out['topright'] = pg.evaluate(TOPRIGHT)
        out['listfold'] = pg.evaluate(LIST_FOLD)
        out['overflow'] = pg.evaluate(OVERFLOW)
        out['empty'] = pg.evaluate(EMPTY)
        # reset the search box, then the focus probe with real Tab presses
        pg.evaluate("()=>{const i=document.querySelector('#a-search');if(i){i.value='';i.dispatchEvent(new Event('input',{bubbles:true}));}}")
        pg.wait_for_timeout(200)
        pg.evaluate("()=>document.activeElement&&document.activeElement.blur()")
        for _ in range(16):
            pg.keyboard.press('Tab')
            pg.wait_for_timeout(60)
            info = pg.evaluate("()=>{const e=document.activeElement;return e?(e.id||e.className||e.tagName):'';}")
            if isinstance(info, str) and info.startswith('a-row-'):
                break
        pg.wait_for_timeout(200)
        out['focus'] = pg.evaluate(FOCUS)
    except Exception as e:
        out['_list_error'] = repr(e)
    try:
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(200)
        pg.locator('.a-preview .a-primary').click()
        pg.wait_for_timeout(450)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
        out['detailfold'] = pg.evaluate(DETAIL_FOLD)
    except Exception as e:
        out['_detail_error'] = repr(e)
    return out


res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    for tag, src in SRCS.items():
        for vname, vp in (('1440', {'width': 1440, 'height': 900}),
                          ('1024', {'width': 1024, 'height': 768}),
                          ('390', {'width': 390, 'height': 844})):
            ctx = b.new_context(viewport=vp, device_scale_factor=1)
            pg = ctx.new_page()
            pg.set_default_timeout(8000)
            pg.route('http**', lambda r: r.abort())
            res[f'{tag}@{vname}'] = run(pg, src, vp)
            ctx.close()
    b.close()

(HERE / 'a18_claims_measured7.json').write_text(
    json.dumps(res, indent=1, ensure_ascii=False,
               default=lambda o: o.item() if hasattr(o, 'item') else str(o)),
    encoding='utf-8')


def g(tag, vp, where):
    return res[f'{tag}@{vp}'].get(where, {})


print('=== A1  top-right control group (候选台账 / 演示沙盒) ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    print(f'  {tag:6s}  {g(tag, "1440", "topright")}')

print('=== A2  focus ring + selected-row cue ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '1024'):
        d = g(tag, v, 'focus')
        print(f'  {tag:6s}@{v}  ring={d.get("ring")}')
        print(f'         selected={d.get("selected")}')

print('=== A3  mobile overflow / scroll affordance ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = g(tag, '390', 'overflow')
    print(f'  {tag:6s}  docOverflow={d.get("docOverflowPx")} bodyOverflow={d.get("bodyOverflowPx")} '
          f'docScrollable={d.get("docScrollable")} bodyScrollable={d.get("bodyScrollable")} '
          f'wrapMaxH={d.get("wrapMaxH")}')
    print(f'         widerThanViewport={d.get("elementsWiderThanViewport")}')

print('=== B1  empty state text + badge vocabulary ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = g(tag, '1440', 'empty')
    print(f'  {tag:6s}  emptyText={d.get("emptyText")!r}')
    print(f'         badges={d.get("badges")} footnotes={d.get("footnoteCandidates")}')

print('=== B2  detail: 外部事件节点 vs the fold ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = g(tag, '1440', 'detailfold')
    print(f'  {tag:6s}  eventNode={d.get("eventNode")} hasEventText={d.get("hasEventText")} innerH={d.get("innerH")}')
    print(f'         blocks={d.get("blocks")}')

print('=== B3 / C1  list: selected row vs fold, sort select edge gap ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1024', '1440', '390'):
        d = g(tag, v, 'listfold')
        print(f'  {tag:6s}@{v}  selRow={d.get("selectedRow")} selBelowFold={d.get("selectedBelowFoldPx")} '
              f'prevPanel={d.get("previewPanel")} prevBelowFold={d.get("previewBelowFoldPx")} '
              f'sortSelect={d.get("sortSelect")} gapRight={d.get("sortSelectGapToRightEdge")} '
              f'gapLeft={d.get("sortSelectGapToLeftEdge")}')

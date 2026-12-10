"""Fifth adjudication pass: the two measurements that needed correcting.

CORRECTION 1 — the filter-row orphan test
-----------------------------------------
The previous probe looked for the controls in '.a-filter, .a-topline, .a-bar'
and matched the FIRST of those selectors, which turned out to be a wrapper
holding only the back button — so it reported a single control and could
not decide "orphaned onto its own row" at all. The filter row is
`.a-page .a-filter`; the probe must target that element specifically and
enumerate its direct controls.

The orphan test: a control is ORPHANED when its top differs from the row's
other controls' tops. The row's own top is the modal top of the controls.

CORRECTION 2 — the "empty lower half" fraction
----------------------------------------------
The previous probe computed
    emptyFraction = emptyBelowMain / (grid.height - grid.top)
`grid.height` is already the FULL height of the grid, so subtracting `top`
made the denominator the CONTENT height, not the panel height. The fraction
therefore came out far too large (0.53 for a 97px remainder in a 455px
panel). The correct denominator is the panel's full height.

Both corrections are about the MEASUREMENT, not the verdict: the raw numbers
(band px, slack px, control tops) were recorded correctly and are unchanged.

Writes a18_claims_measured5.json next to this script.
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

FILTER_PROBE = """()=>{
  const bar=document.querySelector('.a-page .a-filter');
  if(!bar)return {no_filter_bar:true};
  const ctrls=[...bar.querySelectorAll('input,select,button')].map(e=>{const r=e.getBoundingClientRect();
    const cs=getComputedStyle(e);
    return {tag:e.tagName,type:e.type||'',txt:(e.innerText||e.value||e.placeholder||'').trim().slice(0,12),
      top:Math.round(r.top),left:Math.round(r.left),w:Math.round(r.width),
      border:cs.borderTopWidth+' '+cs.borderTopStyle};});
  const tops=ctrls.map(c=>c.top);
  const modalTop=tops.length?tops.slice().sort((a,b)=>a-b)[Math.floor(tops.length/2)]:null;
  const orphans=ctrls.filter(c=>c.top!==modalTop).map(c=>({txt:c.txt,top:c.top,left:c.left}));
  const r=bar.getBoundingClientRect();
  return {barRect:[Math.round(r.top),Math.round(r.bottom),Math.round(r.height)],
    controls:ctrls,modalTop:modalTop,orphanControls:orphans,
    rowsUsed:tops.length?new Set(tops).size:0};}"""

DETAIL_PROBE = """()=>{
  const grid=document.querySelector('.a-detail-grid');
  if(!grid)return {no_grid:true};
  const sur=[...grid.children].filter(c=>c.classList.contains('a-surface'));
  const main=sur[0];
  const dc=main.querySelector('.a-detail-content');
  const rects=[];const wk=(el)=>{for(const k of el.children){const st=getComputedStyle(k);
    if(st.display==='contents'){wk(k);continue;}
    const r=k.getBoundingClientRect();if(r.height>0&&r.width>0)rects.push(r);}};wk(dc);
  const cb=Math.max(...rects.map(r=>r.bottom));
  const gr=grid.getBoundingClientRect(),mr=main.getBoundingClientRect();
  const panelH=gr.height;
  const emptyBelow=Math.round(gr.bottom-cb);
  return {panelTop:Math.round(gr.top),panelBottom:Math.round(gr.bottom),panelHeight:Math.round(panelH),
    contentBottom:Math.round(cb),contentHeight:Math.round(cb-gr.top),
    emptyBelowMainLine:emptyBelow,
    emptyFractionOfPanel:+(emptyBelow/panelH).toFixed(3),
    emptyFractionOfContent:+(emptyBelow/Math.max(1,cb-gr.top)).toFixed(3),
    mainBottom:Math.round(mr.bottom),mainColumnHeight:Math.round(mr.height)};}"""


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
        out['filter'] = pg.evaluate(FILTER_PROBE)
    except Exception as e:
        out['filter'] = {'error': repr(e)}
    try:
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(200)
        pg.locator('.a-preview .a-primary').click()
        pg.wait_for_timeout(450)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
        out['detail'] = pg.evaluate(DETAIL_PROBE)
    except Exception as e:
        out['detail'] = {'error': repr(e)}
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

(HERE / 'a18_claims_measured5.json').write_text(
    json.dumps(res, indent=1, ensure_ascii=False,
               default=lambda o: o.item() if hasattr(o, 'item') else str(o)),
    encoding='utf-8')


def g(tag, vp, where):
    return res[f'{tag}@{vp}'].get(where, {})


print('=== CORRECTION 1  filter row: controls and orphans ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '1024', '390'):
        d = g(tag, v, 'filter')
        if 'controls' not in d:
            print(f'  {tag:6s}@{v}  {d}')
            continue
        print(f'  {tag:6s}@{v}  bar={d["barRect"]} rowsUsed={d["rowsUsed"]} '
              f'orphans={d["orphanControls"]}')
        print(f'         controls={[(c["txt"], c["top"], c["left"]) for c in d["controls"]]}')

print('=== CORRECTION 2  detail panel emptiness, correct denominator ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = g(tag, '1440', 'detail')
    print(f'  {tag:6s} panelHeight={d.get("panelHeight")} contentHeight={d.get("contentHeight")} '
          f'emptyBelow={d.get("emptyBelowMainLine")} '
          f'fractionOfPanel={d.get("emptyFractionOfPanel")} '
          f'fractionOfContent={d.get("emptyFractionOfContent")}')

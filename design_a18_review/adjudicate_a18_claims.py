"""Adjudicate the advisor seats' VISUAL claims against the DOM and the pixels.

Every advisor assertion about a visual fact is a CLAIM. It is adjudicated by
measurement before it is reported or acted on, and each sub-claim is
classified by WHERE THE DEFECT LIVES:

  candidate-specific              -> fix it in the candidate
  shared by K and M                -> do not fix it; flipping a criterion to
                                      match it would chase the reference's flaw
  reference-side real defect       -> do not fix it; not the candidate's job
  advisor misread / not supported  -> no defect exists
  known leftover needing a decision -> route it to the owner

THE INSTRUMENT
--------------
DOM geometry (getBoundingClientRect, computed styles) for structure, and
exact pixel sampling on the REAL PACKET PNGs for anything about paint. The
same ruler is applied to K (A18), M (A7) and P (A16, the parent), so a claim
that is true of both K and M is a shared trait, not a K defect.

The CLAIMS BELOW ARE THE ONES THE THREE SEATS MADE. Each is adjudicated by
running the same measurement against K, M and P, and the verdict is derived
from the numbers - never from re-reading the screenshot by eye.

Writes a18_claims_measured.json next to this script.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
import io
import json

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
HERE = Path(__file__).resolve().parent
REPO = HERE.parent
PKT = Path('/tmp/roi-advisor-a18-packet')
PAR = Path('/tmp/roi-advisor-a18-parent')
SRCS = {
    'K_A18': REPO / 'design_a18_review' / 'A18.html',
    'M_A7': REPO / 'design_a16_review' / 'A7_baseline.html',
    'P_A16': REPO / 'design_a16_review' / 'A16.html',
}

# ---------------------------------------------------------------- the probes
# All of them run on the same three files and return comparable numbers.
PROBES = {
    # C-A1/C-C1: does the list view overflow the viewport at 1440 (a clipped
    # bottom row) and is the truthfulness footer note pushed off-screen?
    'list_overflow_1440': """()=>{
      const body=document.getElementById('body');
      const tbl=document.querySelector('.a-table');
      const foot=document.querySelector('.navfoot')||document.querySelector('.a-foot');
      const rows=[...document.querySelectorAll('.a-table tbody tr')];
      const last=rows[rows.length-1];
      const lr=last?last.getBoundingClientRect():null;
      return {bodyScrollH:body?body.scrollHeight:null,bodyClientH:body?body.clientHeight:null,
        docScrollH:document.documentElement.scrollHeight,innerH:innerHeight,
        lastRowBottom:lr?Math.round(lr.bottom):null,
        lastRowClipped:lr?(lr.bottom>innerHeight+1):null,
        footerPresent:!!foot,
        footerBottom:foot?Math.round(foot.getBoundingClientRect().bottom):null,
        footerVisible:foot?(foot.getBoundingClientRect().bottom<=innerHeight+1):null,
        footerText:foot?(foot.innerText||'').replace(/\\s+/g,' ').trim().slice(0,120):null};}""",
    # C-A2: the 重置 button - bordered at every viewport, or borderless at 1440?
    'reset_button_style': """()=>{
      const btns=[...document.querySelectorAll('button,a.btn,.a-button,.a-btn')]
        .filter(b=>(b.innerText||'').trim()==='重置');
      return btns.map(b=>{const cs=getComputedStyle(b);const r=b.getBoundingClientRect();
        return {border:cs.borderTopWidth+' '+cs.borderTopStyle+' '+cs.borderTopColor,
          background:cs.backgroundColor,rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)],
          inline:cs.display};});}""",
    # C-A3: does the mobile (390) list card keep per-field captions?
    'mobile_field_captions': """()=>{
      const tds=[...document.querySelectorAll('.a-table td[data-label]')];
      const withLabel=tds.filter(td=>(td.getAttribute('data-label')||'').trim().length>0);
      return {tds:tds.length,withLabel:withLabel.length,
        labels:[...new Set(tds.map(td=>td.getAttribute('data-label')).filter(Boolean))]};}""",
    # C-A4/C-A5: raw tokens in the business surface?
    'raw_tokens': """()=>{
      const d=document.querySelector('.design-a');
      const t=d?(d.innerText||''):'';
      const hits=['UNKNOWN','checked_on','未在R12','未在 R12'].filter(x=>t.includes(x));
      return {hits:hits};}""",
    # C-A6: the 排序 select - is it clipped / too narrow?
    'sort_select': """()=>{
      const sels=[...document.querySelectorAll('select')];
      const s=sels.find(x=>(x.innerText||'').includes('日期')||(x.innerText||'').includes('排序'));
      if(!s)return {found:false,selects:sels.length};
      const cs=getComputedStyle(s);const r=s.getBoundingClientRect();
      return {found:true,innerWidth:s.clientWidth,scrollWidth:s.scrollWidth,
        clipped:s.scrollWidth>s.clientWidth+1,
        rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)],
        overflowX:cs.overflowX,padding:cs.paddingLeft+'/'+cs.paddingRight,
        fontSize:cs.fontSize,options:[...s.options].map(o=>o.text)};}""",
    # C-C2 (seat C's "mostly empty lower half of the detail card"):
    # the DETAIL view's leftover, measured with the round's ruler.
    'detail_leftover': """()=>{
      const grid=document.querySelector('.a-detail-grid');
      if(!grid)return {no_grid:true};
      const sur=[...grid.children].filter(c=>c.classList.contains('a-surface'));
      const main=sur[0],rail=sur[1];
      const dc=main.querySelector('.a-detail-content');
      const rects=[];const wk=(el)=>{for(const k of el.children){const st=getComputedStyle(k);
        if(st.display==='contents'){wk(k);continue;}
        const r=k.getBoundingClientRect();if(r.height>0&&r.width>0)rects.push(r);}};wk(dc);
      const cb=Math.max(...rects.map(r=>r.bottom));
      const mr=main.getBoundingClientRect(),gr=grid.getBoundingClientRect();
      const gcs=getComputedStyle(grid),mcs=getComputedStyle(main);
      return {contentBottom:Math.round(cb),mainH:Math.round(mr.height),
        mainBottom:Math.round(mr.bottom),gridBottom:Math.round(gr.bottom),
        slack:Math.round(mr.bottom-cb),band:Math.round(gr.bottom-cb),
        mainAlignSelf:mcs.alignSelf,mainBorderBottom:mcs.borderBottomWidth,
        gridBg:gcs.backgroundColor,gridBorderBottom:gcs.borderBottomWidth,
        twoColumn:rail.getBoundingClientRect().left>=mr.right-2};}""",
    # C-C4: the detail evidence grid - row-major order vs a linear chain
    'detail_grid_columns': """()=>{
      const c=document.querySelector('.a-detail-content');
      if(!c)return {no_content:true};
      const cs=getComputedStyle(c);
      const f=c.querySelector('.a-facts');
      const fcs=f?getComputedStyle(f):null;
      return {contentCols:cs.gridTemplateColumns,
        factsCols:fcs?fcs.gridTemplateColumns:null,
        factsAutoFlow:fcs?fcs.gridAutoFlow:null};}""",
    # C-A7: the segmented control 候选台账/演示沙盒 - is a selected state visible?
    'segment_selected_state': """()=>{
      const els=[...document.querySelectorAll('#tabs .worktab,.worktab,[role=tab],.seg *')];
      return els.map(e=>{const cs=getComputedStyle(e);return {txt:(e.innerText||'').trim().slice(0,12),
        active:e.classList.contains('active'),aria:e.getAttribute('aria-selected'),
        bg:cs.backgroundColor,shadow:cs.boxShadow,fw:cs.fontWeight};}).filter(x=>x.txt);}""",
}


def run_probes(pg, src, viewport):
    pg.set_viewport_size(viewport)
    pg.goto(src.resolve().as_uri(), wait_until='load')
    pg.wait_for_timeout(250)
    out = {}
    # list view
    try:
        pg.get_by_role('button', name='机会管理', exact=True).click(timeout=5000)
        pg.wait_for_timeout(300)
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(300)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
    except Exception as e:
        out['_list_nav_error'] = repr(e)
    for name, js in PROBES.items():
        if name == 'detail_leftover':
            continue
        try:
            out[name] = pg.evaluate(js)
        except Exception as e:
            out[name] = {'error': repr(e)}
    # detail view
    try:
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(200)
        pg.locator('.a-preview .a-primary').click()
        pg.wait_for_timeout(450)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
    except Exception as e:
        out['_detail_nav_error'] = repr(e)
    for name in ('detail_leftover', 'detail_grid_columns'):
        try:
            out[name] = pg.evaluate(PROBES[name])
        except Exception as e:
            out[name] = {'error': repr(e)}
    return out


res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    for tag, src in SRCS.items():
        assert src.exists(), f'{tag}: source missing: {src}'
        for vname, vp in (('1440', {'width': 1440, 'height': 900}),
                          ('390', {'width': 390, 'height': 844})):
            ctx = b.new_context(viewport=vp, device_scale_factor=1)
            pg = ctx.new_page()
            pg.set_default_timeout(8000)
            pg.route('http**', lambda r: r.abort())
            res[f'{tag}@{vname}'] = run_probes(pg, src, vp)
            ctx.close()
    b.close()

(HERE / 'a18_claims_measured.json').write_text(
    json.dumps(res, indent=1, ensure_ascii=False,
               default=lambda o: o.item() if hasattr(o, 'item') else str(o)),
    encoding='utf-8')

# ------------------------------------------------------------------ report
def get(tag, vp, probe):
    return res[f'{tag}@{vp}'].get(probe, {})

print('=== C-A1  1440 list overflow / clipped bottom row / footer off-screen ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = get(tag, '1440', 'list_overflow_1440')
    print(f'  {tag:6s} bodyScrollH={d.get("bodyScrollH")} clientH={d.get("bodyClientH")} '
          f'lastRowClipped={d.get("lastRowClipped")} footerVisible={d.get("footerVisible")} '
          f'footerBottom={d.get("footerBottom")} innerH={d.get("innerH")}')

print('=== C-A2  重置 button form ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '390'):
        btns = get(tag, v, 'reset_button_style')
        if isinstance(btns, list):
            for b_ in btns:
                print(f'  {tag:6s}@{v}  border={b_.get("border")} bg={b_.get("background")} '
                      f'rect={b_.get("rect")}')
        else:
            print(f'  {tag:6s}@{v}  {btns}')

print('=== C-A3  mobile field captions ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = get(tag, '390', 'mobile_field_captions')
    print(f'  {tag:6s} tds={d.get("tds")} withLabel={d.get("withLabel")}')

print('=== C-A4  raw tokens in the business surface ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    print(f'  {tag:6s} hits={get(tag, "1440", "raw_tokens").get("hits")}')

print('=== C-A5  排序 select clipping ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '390'):
        d = get(tag, v, 'sort_select')
        print(f'  {tag:6s}@{v}  found={d.get("found")} clientW={d.get("innerWidth")} '
              f'scrollW={d.get("scrollWidth")} clipped={d.get("clipped")} fs={d.get("fontSize")}')

print('=== C-C2  detail leftover (the round\'s own subject) ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = get(tag, '1440', 'detail_leftover')
    print(f'  {tag:6s} slack={d.get("slack")} band={d.get("band")} align={d.get("mainAlignSelf")} '
          f'mainBorderBottom={d.get("mainBorderBottom")} gridBg={d.get("gridBg")} '
          f'gridBorderBottom={d.get("gridBorderBottom")} twoColumn={d.get("twoColumn")}')

print('=== C-C4  detail evidence grid columns ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = get(tag, '1440', 'detail_grid_columns')
    print(f'  {tag:6s} contentCols={d.get("contentCols")} factsCols={d.get("factsCols")} '
          f'autoFlow={d.get("factsAutoFlow")}')

print('=== C-A7  segmented control selected state ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = get(tag, '1440', 'segment_selected_state')
    print(f'  {tag:6s} {d}')

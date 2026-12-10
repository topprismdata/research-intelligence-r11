"""Second adjudication pass: the claims the first probe did not settle.

OPEN CLAIMS AND THEIR INSTRUMENTS
-----------------------------------
1. Seat B (D4/D5, K): "at 1024 the table begins mid-sequence (GenAI as first
   row, Dis-Chem/Starlight absent) under a header still claiming 24 / 24,
   which reads as a broken or truncated render" and "the missing leading rows
   and a preview panel whose last line is cut at the fold".
   => measure the table wrap's scrollTop, the first VISIBLE row, the header's
      count text, and the preview panel's last line position at 1024.

2. Seat B / C (M, D5) and seat A (M, D5): "重置 is orphaned onto its own row".
   => measure every filter control's top at 390; a control is orphaned when
      its top differs from the row's other controls' tops.

3. Seat A (K, D4): "the desktop localizes '台账核验日期' while mobile shows the
   raw '台账 checked_on'".
   => scan the business surface for raw tokens at 390 as well as 1440.

4. Seat A (M, D1): "the list view overflows the viewport so the bottom row is
   sliced in half and the truthfulness footer note is pushed off-screen".
   => the first probe's lastRowClipped flag fired for ALL THREE files, so it
      cannot discriminate; it must be replaced by the DOCUMENT overflow
      (documentElement.scrollHeight vs innerHeight) and by whether the
      data-as-of footer is inside the viewport.

5. Seat C (K, D2) / seat B: "the narrow 排序 select on the 390 view is clipped".
   => scrollWidth vs clientWidth plus the option texts (a native select can
      truncate its displayed text without overflowing).

6. Seat C (K, D4): "a mostly empty lower half of the detail card".
   => the detail panel's own geometry: how much of the panel's height below
      the main column's last content line is empty, for K, M and P.

Writes a18_claims_measured2.json next to this script.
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

PROBES = {
    # 1 — the 1024 table-wrap state and the preview panel's last line
    'table_wrap_state': """()=>{
      const wrap=document.getElementById('a-table-wrap');
      const rows=[...document.querySelectorAll('.a-table tbody tr')];
      const visible=rows.filter(r=>{const b=r.getBoundingClientRect();
        const w=wrap.getBoundingClientRect();
        return b.bottom>w.top+1&&b.top<w.bottom-1;});
      const ids=visible.map(r=>r.id||'');
      const names=visible.map(r=>{const n=r.querySelector('.a-name');return n?(n.innerText||'').trim().slice(0,26):'';});
      const counts=[...document.querySelectorAll('.a-summary strong,.a-stat strong,.a-summary span')]
        .map(e=>(e.innerText||'').trim()).filter(Boolean).slice(0,6);
      const prev=document.querySelector('#a-preview,.a-preview');
      let lastLine=null;
      if(prev){const leaves=[...prev.querySelectorAll('*')].filter(e=>e.children.length===0&&(e.innerText||'').trim());
        const last=leaves[leaves.length-1];
        if(last){const r=last.getBoundingClientRect();lastLine={text:(last.innerText||'').trim().slice(0,40),
          bottom:Math.round(r.bottom),top:Math.round(r.top)};}}
      return {wrapScrollTop:wrap?Math.round(wrap.scrollTop):null,
        wrapScrollH:wrap?Math.round(wrap.scrollHeight):null,wrapClientH:wrap?Math.round(wrap.clientHeight):null,
        totalRows:rows.length,visibleRowCount:visible.length,
        firstVisibleId:ids[0]||null,firstVisibleName:names[0]||null,
        visibleIds:ids,visibleNames:names,summaryCounts:counts,
        previewLastLine:lastLine,innerH:innerHeight};}""",
    # 2 — every filter control's top at this viewport
    'filter_controls': """()=>{
      const bar=document.querySelector('.a-filter,.a-topline,.a-bar');
      if(!bar)return {no_bar:true};
      const ctrls=[...bar.querySelectorAll('input,select,button')].map(e=>{const r=e.getBoundingClientRect();
        return {tag:e.tagName,type:e.type||'',txt:(e.innerText||e.value||e.placeholder||'').trim().slice(0,14),
          top:Math.round(r.top),left:Math.round(r.left),w:Math.round(r.width)};});
      return {barRect:(()=>{const r=bar.getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom)];})(),
        controls:ctrls};}""",
    # 3 — raw tokens anywhere in the business surface
    'raw_tokens_all': """()=>{
      const d=document.querySelector('.design-a');
      const t=d?(d.innerText||''):'';
      const all=['UNKNOWN','checked_on','未在R12','未在 R12','台账 checked_on'];
      return {hits:all.filter(x=>t.includes(x)),
        sample:t.split('\\n').map(s=>s.trim()).filter(s=>s.includes('checked_on')||s.includes('UNKNOWN')).slice(0,4)};}""",
    # 4 — document overflow vs the viewport, and the data-as-of footer's position
    'document_overflow': """()=>{
      const de=document.documentElement;
      const body=document.getElementById('body');
      const foot=[...document.querySelectorAll('*')].filter(e=>{
        const t=(e.innerText||'').trim();
        return t.length<60&&t.includes('截至')&&e.children.length===0;})[0];
      const fb=foot?foot.getBoundingClientRect():null;
      return {docScrollH:de.scrollHeight,docClientH:de.clientHeight,innerH:innerHeight,
        docOverflowPx:de.scrollHeight-de.clientHeight,
        bodyScrollH:body?body.scrollHeight:null,bodyClientH:body?body.clientHeight:null,
        bodyOverflowPx:body?body.scrollHeight-body.clientHeight:null,
        footerText:foot?(foot.innerText||'').trim():null,
        footerTop:fb?Math.round(fb.top):null,footerBottom:fb?Math.round(fb.bottom):null,
        footerInViewport:fb?(fb.top>=0&&fb.bottom<=innerHeight+1):null};}""",
    # 5 — the sort select: real clipping vs a narrow native control
    'sort_select_detail': """()=>{
      const sels=[...document.querySelectorAll('select')];
      const s=sels.find(x=>{const t=(x.innerText||'');return t.includes('日期')||t.includes('排序')||t.includes('优先级');});
      if(!s)return {found:false,count:sels.length};
      const cs=getComputedStyle(s);const r=s.getBoundingClientRect();
      return {found:true,clientW:s.clientWidth,scrollW:s.scrollWidth,overflow:cs.overflow,
        textOverflow:cs.textOverflow,appearance:cs.appearance,
        rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)],
        options:[...s.options].map(o=>o.text),selectedText:s.options[s.selectedIndex]?s.options[s.selectedIndex].text:null};}""",
    # 6 — the detail panel's empty lower region (seat C's "mostly empty lower half")
    'detail_panel_emptiness': """()=>{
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
      const rail=sur[1].getBoundingClientRect();
      // empty region of the panel BELOW the main column's last content line,
      // split into the left half (below the main column) and the right half
      // (below the rail's content)
      const emptyBelowMain=Math.round(gr.bottom-cb);
      return {gridTop:Math.round(gr.top),gridBottom:Math.round(gr.bottom),
        contentBottom:Math.round(cb),mainBottom:Math.round(mr.bottom),railBottom:Math.round(rail.bottom),
        emptyBelowMainLine:emptyBelowMain,
        panelHeight:Math.round(gr.height),
        mainColumnHeight:Math.round(mr.height),
        contentHeight:Math.round(cb-gr.top),
        emptyFraction:+(emptyBelowMain/Math.max(1,gr.height-gr.top)).toFixed(3)};}""",
}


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
    except Exception as e:
        out['_nav_error'] = repr(e)
    for name in ('table_wrap_state', 'filter_controls', 'raw_tokens_all',
                 'document_overflow', 'sort_select_detail'):
        try:
            out[name] = pg.evaluate(PROBES[name])
        except Exception as e:
            out[name] = {'error': repr(e)}
    try:
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(200)
        pg.locator('.a-preview .a-primary').click()
        pg.wait_for_timeout(450)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
    except Exception as e:
        out['_detail_error'] = repr(e)
    try:
        out['detail_panel_emptiness'] = pg.evaluate(PROBES['detail_panel_emptiness'])
    except Exception as e:
        out['detail_panel_emptiness'] = {'error': repr(e)}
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

(HERE / 'a18_claims_measured2.json').write_text(
    json.dumps(res, indent=1, ensure_ascii=False,
               default=lambda o: o.item() if hasattr(o, 'item') else str(o)),
    encoding='utf-8')


def g(tag, vp, probe):
    return res[f'{tag}@{vp}'].get(probe, {})


print('=== 1  1024 table wrap / first visible row / preview last line ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = g(tag, '1024', 'table_wrap_state')
    print(f'  {tag:6s} wrapScrollTop={d.get("wrapScrollTop")} scrollH={d.get("wrapScrollH")} '
          f'clientH={d.get("wrapClientH")} visible={d.get("visibleRowCount")}/{d.get("totalRows")} '
          f'first={d.get("firstVisibleName")!r}')
    print(f'         summaryCounts={d.get("summaryCounts")}')
    print(f'         previewLastLine={d.get("previewLastLine")} innerH={d.get("innerH")}')

print('=== 2  filter control tops (orphan test) ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('390', '1024'):
        d = g(tag, v, 'filter_controls')
        if 'controls' not in d:
            print(f'  {tag:6s}@{v}  {d}')
            continue
        tops = sorted({c['top'] for c in d['controls']})
        print(f'  {tag:6s}@{v}  barRows={d.get("barRect")} tops={tops} '
              f'controls={[(c["txt"], c["top"]) for c in d["controls"]]}')

print('=== 3  raw tokens (390) ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = g(tag, '390', 'raw_tokens_all')
    print(f'  {tag:6s} hits={d.get("hits")} sample={d.get("sample")}')

print('=== 4  document overflow + footer visibility ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '1024'):
        d = g(tag, v, 'document_overflow')
        print(f'  {tag:6s}@{v}  docOverflow={d.get("docOverflowPx")} bodyOverflow={d.get("bodyOverflowPx")} '
              f'footerInViewport={d.get("footerInViewport")} footerText={d.get("footerText")!r}')

print('=== 5  sort select detail ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '390'):
        d = g(tag, v, 'sort_select_detail')
        print(f'  {tag:6s}@{v}  clientW={d.get("clientW")} scrollW={d.get("scrollW")} '
              f'options={d.get("options")} selected={d.get("selectedText")!r}')

print('=== 6  detail panel emptiness (seat C "mostly empty lower half") ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = g(tag, '1440', 'detail_panel_emptiness')
    print(f'  {tag:6s} panelH={d.get("panelHeight")} contentH={d.get("contentHeight")} '
          f'emptyBelowMain={d.get("emptyBelowMainLine")} emptyFraction={d.get("emptyFraction")} '
          f'mainBottom={d.get("mainBottom")} gridBottom={d.get("gridBottom")} railBottom={d.get("railBottom")}')

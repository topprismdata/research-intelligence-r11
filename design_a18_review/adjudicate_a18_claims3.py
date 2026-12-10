"""Third adjudication pass: the exact wording of three claims.

1. Seat B (K, D4): "at 1024 the table begins mid-sequence (GenAI as first row,
   Dis-Chem/Starlight absent) under a header still claiming 24 / 24".
   => the queue header's own text, and the FULL list of visible row names.
   The header may well say "6/24", which would mean it states the visible
   count explicitly and the "still claiming 24 / 24" descriptor is wrong.

2. Seat A (K, D4): "the desktop localizes '台账核验日期' while mobile shows the
   raw '台账 checked_on'".
   => the DETAIL view's text for both '台账核验日期' and 'checked_on', at 1440
   and 390, for K, M and P. The first pass scanned the LIST view only.

3. Seat B (K, D5): "the 1024 two-column view is compromised by ... a preview
   panel whose last line is cut at the fold" / Seat C (M, D5): "the preview
   panel text clipping at the bottom of the 1024 view".
   => how many pixels of the preview panel's last line are below the fold,
   for K, M and P. If both are cut, the trait is shared.

Writes a18_claims_measured3.json next to this script.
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

LIST_PROBE = """()=>{
  const wrap=document.getElementById('a-table-wrap');
  const w=wrap.getBoundingClientRect();
  const rows=[...document.querySelectorAll('.a-table tbody tr')];
  const vis=rows.filter(r=>{const b=r.getBoundingClientRect();return b.bottom>w.top+1&&b.top<w.bottom-1;});
  // the queue heading and any count text near it
  const heads=[...document.querySelectorAll('.a-title,.a-title-note,.a-summary,.a-summary strong,.a-summary span,.a-kicker')]
    .map(e=>(e.innerText||'').replace(/\\s+/g,' ').trim()).filter(Boolean).slice(0,12);
  const foot=[...document.querySelectorAll('*')].filter(e=>e.children.length===0&&(e.innerText||'').includes('截至'))
    .map(e=>(e.innerText||'').replace(/\\s+/g,' ').trim());
  return {visibleNames:vis.map(r=>{const n=r.querySelector('.a-name');return n?(n.innerText||'').trim().slice(0,30):'';}),
    visibleIds:vis.map(r=>r.id||''),visibleCount:vis.length,totalRows:rows.length,
    wrapScrollTop:Math.round(wrap.scrollTop),
    headings:heads,footers:foot.slice(0,4)};}"""

DETAIL_PROBE = """()=>{
  const d=document.querySelector('.design-a');
  const t=d?(d.innerText||''):'';
  const lines=t.split('\\n').map(s=>s.trim()).filter(Boolean);
  const dateLines=lines.filter(s=>s.includes('台账')||s.includes('checked_on')||s.includes('核验日期'));
  const raw=['UNKNOWN','checked_on','未在R12','未在 R12'].filter(x=>t.includes(x));
  const prev=document.querySelector('#a-preview,.a-preview');
  let lastLine=null;
  if(prev){const leaves=[...prev.querySelectorAll('*')].filter(e=>e.children.length===0&&(e.innerText||'').trim());
    const last=leaves[leaves.length-1];
    if(last){const r=last.getBoundingClientRect();lastLine={text:(last.innerText||'').trim().slice(0,40),
      top:Math.round(r.top),bottom:Math.round(r.bottom),belowFoldPx:Math.max(0,Math.round(r.bottom-innerHeight))};}}
  return {rawTokens:raw,dateLines:dateLines.slice(0,6),previewLastLine:lastLine,innerH:innerHeight};}"""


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
        out['list'] = pg.evaluate(LIST_PROBE)
    except Exception as e:
        out['list'] = {'error': repr(e)}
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

(HERE / 'a18_claims_measured3.json').write_text(
    json.dumps(res, indent=1, ensure_ascii=False,
               default=lambda o: o.item() if hasattr(o, 'item') else str(o)),
    encoding='utf-8')


def g(tag, vp, where, probe):
    # res[tag@vp][where] IS already the probe's result dict
    return res[f'{tag}@{vp}'].get(where, {})


print('=== 1  queue header text and visible rows at 1024 ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = g(tag, '1024', 'list', 'list')
    print(f'  {tag:6s} wrapScrollTop={d.get("wrapScrollTop")} visible={d.get("visibleCount")}/{d.get("totalRows")}')
    print(f'         names={d.get("visibleNames")}')
    print(f'         headings={d.get("headings")}')
    print(f'         footers={d.get("footers")}')

print('=== 2  detail-view date label / raw tokens ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '390'):
        d = g(tag, v, 'detail', 'detail')
        print(f'  {tag:6s}@{v}  rawTokens={d.get("rawTokens")} dateLines={d.get("dateLines")}')

print('=== 3  preview panel last line vs the fold ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1024', '1440'):
        d = g(tag, v, 'detail', 'detail')
        pl = d.get('previewLastLine')
        print(f'  {tag:6s}@{v}  {pl}')

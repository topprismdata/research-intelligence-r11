"""Fourth adjudication pass: the last four open claims.

1. Seat B (K, D4): "at 1024 the table begins mid-sequence ... under a header
   still claiming 24 / 24, which reads as a broken or truncated render".
   Seat A (K, D1) read the same element as "待核验队列 6/24 条".
   => find EVERY text on the page that contains a "N/24" or "N / 24" form.
      If the page states the visible count itself, the "claims 24/24" part is
      a misreading of a total-count stat strip.

2. Seat B (K, D5) / Seat C (M, D5): "a preview panel whose last line is cut
   at the fold" / "the preview panel text clipping at the bottom of the
   1024 view".
   => the LIST view's preview panel (#a-preview) at 1024 and 1440: its last
      text line's bottom vs innerHeight, for K, M and P.

3. Seat A (M, D3) and Seat B (M, D4): "the 候选台账/演示沙盒 switch shows no
   visible selected state".
   => every element whose text contains 候选台账 or 演示沙盒, with its
      computed background / shadow / weight, for K, M and P.

4. Seat A (M, D4): "the top-right control group rendering as plain text".
   => the elements in the top-right region of the header bar.

Writes a18_claims_measured4.json next to this script.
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
  // 1 — every "N/24"-style text
  const slash=[];
  const walk=(el)=>{for(const n of el.childNodes){if(n.nodeType===3){const t=(n.nodeValue||'').trim();
      if(/\\d+\\s*\\/\\s*\\d+/.test(t))slash.push(t);}else if(n.nodeType===1)walk(n);}};
  walk(document.body);
  const heads=[...document.querySelectorAll('.a-title,.a-title-note,.a-summary,.a-summary strong,.a-summary span')]
    .map(e=>(e.innerText||'').replace(/\\s+/g,' ').trim()).filter(Boolean);
  // 2 — the list view's preview panel, last text line vs the fold
  const prev=document.querySelector('#a-preview,.a-preview');
  let prevInfo=null;
  if(prev){const r=prev.getBoundingClientRect();
    const leaves=[...prev.querySelectorAll('*')].filter(e=>e.children.length===0&&(e.innerText||'').trim());
    const last=leaves[leaves.length-1];
    const lr=last?last.getBoundingClientRect():null;
    prevInfo={panelTop:Math.round(r.top),panelBottom:Math.round(r.bottom),
      panelH:Math.round(r.height),
      lastText:last?(last.innerText||'').trim().slice(0,40):null,
      lastBottom:lr?Math.round(lr.bottom):null,
      lastBelowFoldPx:lr?Math.max(0,Math.round(lr.bottom-innerHeight)):null,
      innerH:innerHeight};}
  // 3 — the segmented control
  const segs=[];
  const all=[...document.querySelectorAll('button,a,div,span,label')];
  for(const e of all){const t=(e.innerText||'').trim();
    if(e.children.length===0&&(t.includes('候选台账')||t.includes('演示沙盒')||t.includes('演示'))){
      const cs=getComputedStyle(e);const r=e.getBoundingClientRect();
      segs.push({txt:t.slice(0,14),tag:e.tagName,cls:(e.className||'').toString().slice(0,30),
        active:e.classList.contains('active'),bg:cs.backgroundColor,shadow:cs.boxShadow,
        fw:cs.fontWeight,color:cs.color,rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]});}}
  // 4 — the top-right control group of the header bar
  const bar=document.querySelector('.design-a nav,.design-a .top,nav');
  const right=[];
  if(bar){for(const e of bar.querySelectorAll('button,a,.navbtn')){const r=e.getBoundingClientRect();
      const cs=getComputedStyle(e);
      right.push({txt:(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,14),
        left:Math.round(r.left),border:cs.borderTopWidth+' '+cs.borderTopStyle,
        bg:cs.backgroundColor,fw:cs.fontWeight});}}
  right.sort((a,b)=>b.left-a.left);
  return {slashTexts:slash.slice(0,10),headings:heads,preview:prevInfo,seg:segs.slice(0,8),
    rightControls:right.slice(0,6)};}"""


def run(pg, src, viewport):
    pg.set_viewport_size(viewport)
    pg.goto(src.resolve().as_uri(), wait_until='load')
    pg.wait_for_timeout(250)
    out = {}
    try:
        pg.get_by_role('button', name='机会管理', exact=True).click(timeout=5000)
        pg.wait_for_timeout(300)
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(400)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
        out['list'] = pg.evaluate(LIST_PROBE)
    except Exception as e:
        out['list'] = {'error': repr(e)}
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

(HERE / 'a18_claims_measured4.json').write_text(
    json.dumps(res, indent=1, ensure_ascii=False,
               default=lambda o: o.item() if hasattr(o, 'item') else str(o)),
    encoding='utf-8')


def g(tag, vp):
    return res[f'{tag}@{vp}'].get('list', {})


print('=== 1  "N/24"-style texts on the page ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '1024'):
        d = g(tag, v)
        print(f'  {tag:6s}@{v}  slashTexts={d.get("slashTexts")}')

print('=== 1b headings (the queue title / count) ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    d = g(tag, '1440')
    print(f'  {tag:6s}  {d.get("headings")}')

print('=== 2  list preview panel last line vs the fold ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '1024', '390'):
        p = g(tag, v).get('preview')
        print(f'  {tag:6s}@{v}  {p}')

print('=== 3  候选台账 / 演示沙盒 segmented control ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    print(f'  {tag:6s}  {g(tag, "1440").get("seg")}')

print('=== 4  top-right header controls ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    print(f'  {tag:6s}  {g(tag, "1440").get("rightControls")}')

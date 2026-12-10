"""Sixth adjudication pass: the last two load-bearing descriptions.

1. Seat B (K, D4): "under a header still claiming 24 / 24, which reads as a
   broken or truncated render".
   => WHERE does the "24 / 24" text live, and what does it count? If it is a
      dataset-level stat strip (24 登记候选 / 24 资格待确认), it does NOT
      claim that 24 rows are visible, and the "still claiming" descriptor
      misreads it. Report the element, its full text and its neighbours.

2. Seat B (K, D2): "the 1440 search input is narrow relative to the filter
   row"; Seat A (M, D2): "搜索候选 ~2x wider than 拟议优先级, 排序 select so
   narrow that '按日期' crowds the chevron".
   => the actual pixel widths of every filter control at 1440, for K, M and P.
      A seat's "narrow"/"2x wider" is a ratio claim: it must be computed, not
      eyeballed.

3. Seat C (K, D2/D5): "the 排序 select on the 390 view is clipped" /
   "visibly truncated".
   => a native <select> does not report text truncation through
      scrollWidth > clientWidth (the browser ellipsizes inside the control),
      so the clipping test must ALSO measure the rendered option text width
      against the control's inner width.

Writes a18_claims_measured6.json next to this script.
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

PROBE = """()=>{
  // 1 — the "24 / 24" element and its context
  const slash=[];
  const walk=(el)=>{for(const n of el.childNodes){if(n.nodeType===3){const t=(n.nodeValue||'').trim();
      if(/\\d+\\s*\\/\\s*\\d+/.test(t)){
        const host=el;
        slash.push({text:t,tag:host.tagName,cls:(host.className||'').toString().slice(0,30),
          hostText:(host.innerText||'').replace(/\\s+/g,' ').trim().slice(0,90),
          parentText:(host.parentElement?(host.parentElement.innerText||''):'').replace(/\\s+/g,' ').trim().slice(0,120)});
      }}else if(n.nodeType===1)walk(n);}};
  walk(document.querySelector('.design-a'));
  // 2 — every filter control's width
  const bar=document.querySelector('.a-page .a-filter');
  const ctrls=bar?[...bar.querySelectorAll('input,select,button')].map(e=>{const r=e.getBoundingClientRect();
    const cs=getComputedStyle(e);
    return {tag:e.tagName,txt:(e.innerText||e.value||e.placeholder||'').trim().slice(0,12),
      w:Math.round(r.width),left:Math.round(r.left),
      fs:cs.fontSize,pad:cs.paddingLeft+'/'+cs.paddingRight};}):[];
  // 3 — the sort select: does the rendered text fit inside the control?
  const sels=[...document.querySelectorAll('select')];
  const s=sels.find(x=>{const t=(x.innerText||'');return t.includes('日期')||t.includes('排序');});
  let sel=null;
  if(s){const cs=getComputedStyle(s);const r=s.getBoundingClientRect();
    const opt=s.options[s.selectedIndex];
    // measure the option's text width with the same font, in a canvas
    const cv=document.createElement('canvas').getContext('2d');
    cv.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;
    const tw=cv.measureText(opt?opt.text:'').width;
    const inner=r.width-(parseFloat(cs.paddingLeft)||0)-(parseFloat(cs.paddingRight)||0);
    sel={clientW:s.clientWidth,scrollW:s.scrollWidth,overflowReported:s.scrollWidth>s.clientWidth+1,
      renderedTextWidth:Math.round(tw),innerWidth:Math.round(inner),
      chevronReserve:Math.round(inner-tw),textFits:tw<=inner,
      optionText:opt?opt.text:null,font:cs.font};}
  return {slashElems:slash.slice(0,6),filterControls:ctrls,sortSelect:sel};}"""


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
        out['data'] = pg.evaluate(PROBE)
    except Exception as e:
        out['data'] = {'error': repr(e)}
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

(HERE / 'a18_claims_measured6.json').write_text(
    json.dumps(res, indent=1, ensure_ascii=False,
               default=lambda o: o.item() if hasattr(o, 'item') else str(o)),
    encoding='utf-8')


def g(tag, vp):
    return res[f'{tag}@{vp}'].get('data', {})


print('=== 1  what the "24 / 24" text is ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for e in g(tag, '1440').get('slashElems', []):
        print(f'  {tag:6s} text={e["text"]!r} tag={e["tag"]} cls={e["cls"]!r}')
        print(f'         hostText={e["hostText"]!r}')
        print(f'         parentText={e["parentText"]!r}')

print('=== 2  filter control widths ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '390'):
        cs = g(tag, v).get('filterControls', [])
        if not cs:
            print(f'  {tag:6s}@{v}  (none)')
            continue
        widths = {c['txt']: c['w'] for c in cs}
        print(f'  {tag:6s}@{v}  {widths}')
        if '名称、ID、领域' in widths and '重置' in widths:
            print(f'         search vs reset ratio = {widths["名称、ID、领域"]/widths["重置"]:.2f}x')

print('=== 3  sort select: does the text fit? ===')
for tag in ('K_A18', 'M_A7', 'P_A16'):
    for v in ('1440', '390'):
        s = g(tag, v).get('sortSelect')
        print(f'  {tag:6s}@{v}  {s}')

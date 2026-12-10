"""Reconcile two ways of expressing 'E' that disagree on the pixel diff.

  old injection (measure_band.py):  .a-detail-grid > .a-surface:first-of-type{...}
  V5 built file:                    .design-a .a-detail-grid>.a-surface:first-child{...}

Diff both against A16 and against each other, and check which selector the
browser actually applied (computed border-width / background of the main card).
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np, io
CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
A16=Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a16_review/A16.html')
V5=Path('/tmp/roi-a9-x/E_V5_stretched_card.html')
OLD_CSS='.a-detail-grid > .a-surface:first-of-type{background:#fff;border:1px solid var(--a-rule);border-radius:4px}'
PROBE="""()=>{
 const grid=document.querySelector('.a-detail-grid');
 const kids=[...grid.children];
 const s=kids.filter(c=>c.classList.contains('a-surface'));
 const main=s[0];
 const cs=getComputedStyle(main);
 const mr=main.getBoundingClientRect();
 // which child index is the main card among ALL element children?
 return {kidTags:kids.map(k=>k.tagName+'.'+(k.className||'').toString().split(' ')[0]),
   nKids:kids.length,
   border:[cs.borderTopWidth,cs.borderRightWidth,cs.borderBottomWidth,cs.borderLeftWidth].join(' '),
   bg:cs.backgroundColor, radius:cs.borderRadius,
   rect:[Math.round(mr.left),Math.round(mr.top),Math.round(mr.right),Math.round(mr.bottom)]};}"""
shots={}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME)
    def capture(src, css, tag):
        ctx=b.new_context(viewport={'width':1440,'height':900})
        pg=ctx.new_page(); pg.route('http**',lambda r:r.abort())
        pg.goto(src.resolve().as_uri(),wait_until='load')
        pg.get_by_role('button',name='机会管理',exact=True).click(timeout=4000)
        pg.locator('#a-row-O002').click(); pg.wait_for_timeout(300)
        pg.locator('.a-preview .a-primary').click(); pg.wait_for_timeout(400)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
        if css: pg.add_style_tag(content=css); pg.wait_for_timeout(250)
        g=pg.evaluate(PROBE)
        buf=pg.screenshot()
        shots[tag]=np.asarray(Image.open(io.BytesIO(buf)).convert('RGB')).astype(int)
        print(f'{tag}: {g}')
        ctx.close()
    capture(A16,None,'A16')
    capture(A16,OLD_CSS,'OLD_injection')
    capture(V5,None,'V5_file')
    b.close()
base=shots['A16']
for tag in ('OLD_injection','V5_file'):
    m=(np.abs(base-shots[tag]).max(axis=2)>0)
    rows=np.where(m.any(axis=1))[0]; cols=np.where(m.any(axis=0))[0]
    print(f'{tag} vs A16: {int(m.sum())} px bbox=({cols.min()},{rows.min()})-({cols.max()},{rows.max()})')
m=(np.abs(shots['OLD_injection']-shots['V5_file']).max(axis=2)>0)
rows=np.where(m.any(axis=1))[0]; cols=np.where(m.any(axis=0))[0]
print(f'OLD_injection vs V5_file: {int(m.sum())} px bbox=({cols.min()},{rows.min()})-({cols.max()},{rows.max()})')

"""Re-measure the A7 reference's band cross-section with the CORRECTED anchor
(the first fill run right of the 1px rule), because the A7 row in the §3.3
table was originally written under the same two-point sampling method."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np, io, json
CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
A7=Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a16_review/A7_baseline.html')
PROBE="""()=>{
 const grid=document.querySelector('.a-detail-grid');
 const s=[...grid.children].filter(c=>c.classList.contains('a-surface'));
 const main=s[0], rail=s[1];
 const dc=main.querySelector('.a-detail-content');
 const rects=[];const wk=(el)=>{for(const k of el.children){const st=getComputedStyle(k);
   if(st.display==='contents'){wk(k);continue;}
   const r=k.getBoundingClientRect();if(r.height>0&&r.width>0)rects.push(r);}};wk(dc);
 const mr=main.getBoundingClientRect(), rr=rail.getBoundingClientRect();
 return {contentBottom:Math.round(Math.max(...rects.map(r=>r.bottom))),
   mainLeft:Math.round(mr.left),mainRight:Math.round(mr.right),
   railLeft:Math.round(rr.left),railRight:Math.round(rr.right),
   railBottom:Math.round(rr.bottom)};}"""
def runs_row(row,minlen=3):
    row=[tuple(int(v) for v in row[i]) for i in range(len(row))]
    out=[];s=0
    for x in range(1,len(row)):
        if row[x]!=row[s]:
            if x-s>=minlen: out.append((s,x-1,row[s]))
            s=x
    out.append((s,len(row)-1,row[s]))
    return [o for o in out if o[1]-o[0]+1>=minlen]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME)
    for w in (1440,1024):
        ctx=b.new_context(viewport={'width':w,'height':900})
        pg=ctx.new_page(); pg.route('http**',lambda r:r.abort())
        pg.goto(A7.resolve().as_uri(),wait_until='load')
        pg.get_by_role('button',name='机会管理',exact=True).click(timeout=4000)
        pg.locator('#a-row-O002').click(); pg.wait_for_timeout(300)
        pg.locator('.a-preview .a-primary').click(); pg.wait_for_timeout(400)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
        g=pg.evaluate(PROBE)
        im=np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
        band=g['railBottom']-g['contentBottom']
        y=g['contentBottom']+max(2,band//2)
        rr=runs_row(im[y])
        # find the rail's first fill segment: the first run at/after railLeft
        # that is >=4px wide and is not the 1px separator colour
        fill=None
        for r in rr:
            if r[0]>=g['railLeft'] and r[1]-r[0]+1>=4:
                fill=r; break
        if fill is None:
            print('   runs:',rr); raise SystemExit(1)
        left_x=g['mainLeft']+30
        print(f'A7@{w}: contentBottom={g["contentBottom"]} railBottom={g["railBottom"]} band={band}')
        print(f'   left  x={left_x} {tuple(int(v) for v in im[y,left_x])}')
        print(f'   right x={fill[0]}-{fill[1]} (w={fill[1]-fill[0]+1}) {fill[2]}  [first fill right of the 1px rule]')
        print(f'   all runs: {[(a,b2,c) for a,b2,c in rr if b2-a>=3]}')
        ctx.close()
    b.close()

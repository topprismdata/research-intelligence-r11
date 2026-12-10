"""Vertical painted profile of the detail grid: where does content end, and
what colour fills each column below it?

This settles two questions the earlier record left open:
  (1) is the leftover really "a white band spanning the detail area", or is
      it only the LEFT column's in-block slack (the right column being a
      separate painted surface)?
  (2) what colour actually fills each column in that region?
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np, io

CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SRC=Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a16_review/A16.html')

PROBE="""()=>{
 const grid=document.querySelector('.a-detail-grid');
 const s=[...grid.children].filter(c=>c.classList.contains('a-surface'));
 const main=s[0], rail=s[1];
 const dc=main.querySelector('.a-detail-content');
 const rects=[];const wk=(el)=>{for(const k of el.children){const st=getComputedStyle(k);
   if(st.display==='contents'){wk(k);continue;}
   const r=k.getBoundingClientRect();if(r.height>0&&r.width>0)rects.push(r);}};wk(dc);
 const mr=main.getBoundingClientRect(), rr=rail.getBoundingClientRect();
 const gr=grid.getBoundingClientRect();
 // ink rows (any non-background pixel) inside the main column
 const inkRows=[];
 const mr2=main.getBoundingClientRect();
 for(let y=Math.round(mr2.top);y<Math.round(mr2.bottom);y++){
   inkRows.push(y);
 }
 return {mainTop:Math.round(mr.top),mainBottom:Math.round(mr.bottom),
  mainLeft:Math.round(mr.left),mainRight:Math.round(mr.right),
  contentBottom:Math.round(Math.max(...rects.map(r=>r.bottom))),
  railTop:Math.round(rr.top),railBottom:Math.round(rr.bottom),
  railLeft:Math.round(rr.left),railRight:Math.round(rr.right),
  gridTop:Math.round(gr.top),gridBottom:Math.round(gr.bottom)};}"""

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME)
    ctx=b.new_context(viewport={'width':1440,'height':900})
    pg=ctx.new_page(); pg.route('http**', lambda r: r.abort())
    pg.goto(SRC.resolve().as_uri(), wait_until='load')
    pg.get_by_role('button',name='机会管理',exact=True).click(timeout=4000)
    pg.locator('#a-row-O002').click(); pg.wait_for_timeout(300)
    pg.locator('.a-preview .a-primary').click(); pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
    g=pg.evaluate(PROBE)
    im=np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
    print('geometry:', g)
    # vertical profile at three x anchors
    anchors={'main_left_x':g['mainLeft']+40,'rail_inner_x':g['railLeft']+40,'rail_far_x':g['railRight']-40}
    for name,x in anchors.items():
        col=im[:,x]
        runs=[];st=g['gridTop']
        for y in range(g['gridTop']+1,g['gridBottom']+2):
            if tuple(int(v) for v in col[y])!=tuple(int(v) for v in col[st]):
                runs.append((st,y-1,tuple(int(v) for v in col[st]))); st=y
        runs.append((st,g['gridBottom'],tuple(int(v) for v in col[st])))
        print(f'\n-- vertical runs at {name} (x={x}) --')
        for y0,y1,c in runs:
            if y1-y0>=2: print(f'   y {y0:4d}-{y1:4d} ({y1-y0+1:3d}px) {c}')
    # horizontal profile at the mid-band row and just below the rail's inner card
    for y in (g['contentBottom']+20, g['contentBottom']+60, g['railBottom']-6):
        row=im[y]; runs=[];st=0
        for x in range(1,len(row)):
            if tuple(int(v) for v in row[x])!=tuple(int(v) for v in row[st]):
                if x-st>=3: runs.append((st,x-1,tuple(int(v) for v in row[st])))
                st=x
        print(f'\n-- horizontal runs at y={y} --')
        for x0,x1,c in runs:
            if x1-x0>=3: print(f'   x {x0:4d}-{x1:4d} ({x1-x0+1:3d}px) {c}')
    ctx.close(); b.close()

"""V5 stroke inventory: does the STRETCHED main card's border draw a box
around the empty band (the 'empty bordered box' failure)?

Compares V5 (stretched, border) against V2 (align-self:start, border):
in V2 the card ends at the content (372) so the border closes the content;
in V5 the card is stretched to 453 so the border encloses 96px of empty space.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np, io

CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
RULE=(216,225,229)
SRCS={'V0_A16':Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a16_review/A16.html'),
      'V2_main_card':Path('/tmp/roi-a9-x/E_V2_main_card.html'),
      'V5_stretched_card':Path('/tmp/roi-a9-x/E_V5_stretched_card.html')}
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
 return {contentBottom:Math.round(Math.max(...rects.map(r=>r.bottom))),
   mainTop:Math.round(mr.top),mainBottom:Math.round(mr.bottom),
   mainLeft:Math.round(mr.left),mainRight:Math.round(mr.right),
   railBottom:Math.round(rr.bottom),gridBottom:Math.round(gr.bottom)};}"""

def rule_h(im,y0,y1,x0,x1):
    sub=im[y0:y1,x0:x1]
    rule=np.all(np.abs(sub.astype(int)-np.array(RULE))<=6,axis=2)
    out=[]
    for y in range(sub.shape[0]):
        xs=np.where(rule[y])[0]
        if len(xs)>=3:
            groups=[];st=xs[0];pr=xs[0]
            for x in xs[1:]:
                if x!=pr+1: groups.append((st+x0,pr+x0));st=x
                pr=x
            groups.append((st+x0,pr+x0))
            for g in groups:
                if g[1]-g[0]+1>=3: out.append((y+y0,g[0],g[1]))
    return out

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME)
    for tag,src in SRCS.items():
        ctx=b.new_context(viewport={'width':1440,'height':900})
        pg=ctx.new_page(); pg.route('http**',lambda r:r.abort())
        pg.goto(src.resolve().as_uri(),wait_until='load')
        pg.get_by_role('button',name='机会管理',exact=True).click(timeout=4000)
        pg.locator('#a-row-O002').click(); pg.wait_for_timeout(300)
        pg.locator('.a-preview .a-primary').click(); pg.wait_for_timeout(400)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
        g=pg.evaluate(PROBE)
        im=np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
        hs=rule_h(im,g['mainTop']-4,g['gridBottom']+4,g['mainLeft'],g['mainRight']+4)
        print(f'\n== {tag} == contentBottom={g["contentBottom"]} mainBottom={g["mainBottom"]} gridBottom={g["gridBottom"]}')
        # vertical run at x = mainRight (the card's right border)
        x=g['mainRight']
        col=im[:,x]
        vr=[];st=g['mainTop']-4
        for y in range(g['mainTop']-3,g['gridBottom']+5):
            if tuple(int(v) for v in col[y])!=tuple(int(v) for v in col[st]):
                if y-st>=3: vr.append((st,y-1,tuple(int(v) for v in col[st])))
                st=y
        print('   horizontal rule runs in main column:')
        for y,x0,x1 in hs:
            if y>=g['contentBottom']-40: print(f'      y={y} x {x0}-{x1} len={x1-x0+1}')
        print('   vertical run at mainRight x=%d:'%x, vr)
        # is the card interior between the content bottom and the card bottom EMPTY?
        if g['mainBottom']>g['contentBottom']:
            region=im[g['contentBottom']+4:g['mainBottom']-3, g['mainLeft']+4:g['mainRight']-3]
            nonwhite=int((np.abs(region.astype(int)-255).max(axis=2)>8).sum())
            print(f'   empty band inside card: {region.shape[0]}px tall, {nonwhite} non-bg px '
                  f'({"EMPTY BOX" if nonwhite==0 else "has content"})')
        ctx.close()
    b.close()

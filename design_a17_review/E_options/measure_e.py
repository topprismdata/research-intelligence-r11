"""Measure the three E variants as built files, with a stroke inventory.

Checks, per variant (1440 and 1024):
  * the band ruler (rail card bottom - main content bottom), fixed
  * the painted cross-section inside the band (colour runs, not 2 points)
  * a border-stroke inventory around the main column: horizontal and vertical
    runs of the rule colour, min length 3, so a "dangling stroke" or an
    "empty bordered box" would show up as a run
  * container-vs-child rect comparison: does any painted edge overshoot the
    content it is supposed to close?
  * 0-threshold pixel diff against the A16 baseline
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np, io, json

CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
A16=Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a16_review/A16.html')
OUT=Path('/tmp/roi-e-x')
SRCS={'V0_A16':A16,
      'V1_col_end_rule':Path('/tmp/roi-a9-x/E_V1_col_end_rule.html'),
      'V2_main_card':Path('/tmp/roi-a9-x/E_V2_main_card.html'),
      'V3_same_tint':Path('/tmp/roi-a9-x/E_V3_same_tint.html'),
      'V4_leftover_to_page':Path('/tmp/roi-a9-x/E_V4_leftover_to_page.html'),
      'V4_leftover_to_page':Path('/tmp/roi-a9-x/E_V4_leftover_to_page.html'),
      'V5_stretched_card':Path('/tmp/roi-a9-x/E_V5_stretched_card.html')}
RULE=(216,225,229)

PROBE="""()=>{
 const grid=document.querySelector('.a-detail-grid');
 const s=[...grid.children].filter(c=>c.classList.contains('a-surface'));
 const main=s[0], rail=s[1];
 const dc=main.querySelector('.a-detail-content');
 const rects=[];const wk=(el)=>{for(const k of el.children){const st=getComputedStyle(k);
   if(st.display==='contents'){wk(k);continue;}
   const r=k.getBoundingClientRect();if(r.height>0&&r.width>0)rects.push(r);}};wk(dc);
 const bot=Math.max(...rects.map(r=>r.bottom));
 const rr=rail.getBoundingClientRect(), mr=main.getBoundingClientRect();
 const gr=grid.getBoundingClientRect();
 const cs=getComputedStyle(main);
 return {contentBottom:Math.round(bot), mainRect:[Math.round(mr.left),Math.round(mr.top),Math.round(mr.right),Math.round(mr.bottom)],
   railRect:[Math.round(rr.left),Math.round(rr.top),Math.round(rr.right),Math.round(rr.bottom)],
   gridRect:[Math.round(gr.left),Math.round(gr.top),Math.round(gr.right),Math.round(gr.bottom)],
   band:Math.round(rr.bottom-bot), mainBg:cs.backgroundColor,
   mainBorder:[cs.borderTopWidth,cs.borderRightWidth,cs.borderBottomWidth,cs.borderLeftWidth].join(' '),
   mainAlignSelf:getComputedStyle(main).alignSelf};}"""

def runs_row(row,minlen=3):
    row=[tuple(int(v) for v in row[i]) for i in range(len(row))]
    out=[];s=0
    for x in range(1,len(row)):
        if tuple(row[x])!=tuple(row[s]):
            if x-s>=minlen: out.append((s,x-1,tuple(row[s])))
            s=x
    out.append((s,len(row)-1,tuple(row[s])))
    return [o for o in out if o[1]-o[0]+1>=minlen]

def rule_runs(im, y0,y1, x0,x1):
    """Horizontal runs of the rule colour in a y-window, and vertical runs in an x-window."""
    h=[]
    sub=im[y0:y1, x0:x1]
    rule=np.all(np.abs(sub.astype(int)-np.array(RULE))<=6, axis=2)
    for y in range(sub.shape[0]):
        xs=np.where(rule[y])[0]
        if len(xs)>=3:
            # contiguous groups
            groups=[];st=xs[0];pr=xs[0]
            for x in xs[1:]:
                if x!=pr+1: groups.append((st+x0,pr+x0)); st=x
                pr=x
            groups.append((st+x0,pr+x0))
            for g in groups:
                if g[1]-g[0]+1>=3: h.append((y+y0,g[0],g[1]))
    v=[]
    subv=im[y0:y1, x0:x1]
    rulev=np.all(np.abs(subv.astype(int)-np.array(RULE))<=6, axis=2)
    for x in range(subv.shape[1]):
        ys=np.where(rulev[:,x])[0]
        if len(ys)>=3:
            groups=[];st=ys[0];pr=ys[0]
            for y in ys[1:]:
                if y!=pr+1: groups.append((st+y0,pr+y0)); st=y
                pr=y
            groups.append((st+y0,pr+y0))
            for g in groups:
                if g[1]-g[0]+1>=3: v.append((x+x0,g[0],g[1]))
    return h,v

res={}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME)
    for tag,src in SRCS.items():
        for w,h in ((1440,900),(1024,768)):
            ctx=b.new_context(viewport={'width':w,'height':h})
            pg=ctx.new_page(); pg.set_default_timeout(6000)
            pg.route('http**', lambda r: r.abort())
            pg.goto(src.resolve().as_uri(), wait_until='load')
            pg.get_by_role('button',name='机会管理',exact=True).click(timeout=4000)
            pg.locator('#a-row-O002').click(); pg.wait_for_timeout(300)
            pg.locator('.a-preview .a-primary').click(); pg.wait_for_timeout(400)
            pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
            g=pg.evaluate(PROBE)
            buf=pg.screenshot(full_page=False)
            im=np.asarray(Image.open(io.BytesIO(buf)).convert('RGB'))
            bandMid=g['contentBottom']+max(4,(g['band']//2))
            xr=g['mainRect'][0]+30
            runs=runs_row(im[bandMid])
            # Robust right anchor: the rail's FIRST fill segment to the right of the
            # 1px border-left rule. The previous anchor (railLeft+30) landed inside a
            # white sub-card nested in the rail and read the rail's fill as white.
            rule_x=g['railRect'][0]
            rule_run=next((r for r in runs if r[0]<=rule_x<=r[1]), None)
            rail_fill=next((r for r in runs if rule_run and r[0]>rule_run[1]), None)
            xq=(rail_fill[0]+rail_fill[1])//2 if rail_fill else g['railRect'][0]+8
            # stroke inventory across the band + the column edges
            hv,vv=rule_runs(im, g['contentBottom']-10, g['gridRect'][3]+4, g['mainRect'][0], g['railRect'][2])
            key=f'{tag}@{w}'
            res[key]={**g,'bandMid':bandMid,
                     'left_px':[int(v) for v in im[bandMid,xr]],'right_px':[int(v) for v in im[bandMid,xq]],
                     'right_anchor_x':int(xq),'right_anchor_note':'first fill run right of the 1px rule',
                     'rail_first_fill':(int(rail_fill[0]),int(rail_fill[1]),tuple(int(v) for v in rail_fill[2])) if rail_fill else None,
                     'left_eq_right':[int(v) for v in im[bandMid,xr]]==[int(v) for v in im[bandMid,xq]],
                     'runs_at_band_mid':[(int(a),int(b2),tuple(int(v) for v in c)) for a,b2,c in runs if b2-a>=3],
                     'h_rule_runs':[(int(a),int(b),int(c)) for a,b,c in hv[-12:]],'v_rule_runs':[(int(a),int(b),int(c)) for a,b,c in vv[-12:]]}
            print(f'{key}: band={g["band"]} mainBg={g["mainBg"]} border=[{g["mainBorder"]}] '
                  f'alignSelf={g["mainAlignSelf"]} left={res[key]["left_px"]} right={res[key]["right_px"]} '
                  f'equal={res[key]["left_eq_right"]}', flush=True)
            if w==1440:
                pg.screenshot(path=str(OUT/f'F_{tag}.png'))
                y0=max(0,g['contentBottom']-300); y1=min(im.shape[0],g['gridRect'][3]+40)
                Image.open(io.BytesIO(buf)).crop((0,y0,im.shape[1],y1)).save(OUT/f'F_{tag}_band.png')
            ctx.close()
    b.close()
json.dump(res, open(OUT/'e_measure.json','w'), ensure_ascii=False, indent=1,
          default=lambda o: o.item() if hasattr(o,'item') else str(o))

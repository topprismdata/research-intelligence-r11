"""Measure the #20 band with the ruler written down in REJECTED_A17.md §3.4.

    band(c)   = rail card bottom  -  bottom of the main column's last descendant
    total blank (visible) = rows inside the main content area that carry neither
                              text nor a rule, PLUS band

Also measures the height provenance (natural vs stretched) of both cards, which
is what explains WHY the band exists, and runs a 0-threshold pixel diff for each
counterfactual so a "no visual change" claim cannot rest on geometry alone.

Run:  python3 measure_band.py
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
import io

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SRC = Path('/tmp/roi-a9-x/A16.html')

PROBE = """()=>{
 const grid=document.querySelector('.a-detail-grid');
 const s=[...grid.children].filter(c=>c.classList.contains('a-surface'));
 const main=s[0], rail=s[1];
 const dc=main.querySelector('.a-detail-content');
 const rects=[];const wk=(el)=>{for(const k of el.children){const st=getComputedStyle(k);
   if(st.display==='contents'){wk(k);continue;}
   const r=k.getBoundingClientRect();if(r.height>0&&r.width>0)rects.push(r);}};wk(dc);
 const top=Math.min(...rects.map(r=>r.top)), bot=Math.max(...rects.map(r=>r.bottom));
 // rows with ink (text glyphs) inside the main content area
 const textRows=new Set();
 for(const el of document.querySelectorAll('.a-detail-content *')){
   for(const n of el.childNodes){ if(n.nodeType!==3)continue;
     for(let k=0;k<n.length;k++){const r=document.createRange();r.setStart(n,k);r.setEnd(n,k+1);
       const b=r.getBoundingClientRect(); if(b.height){const y=Math.round(b.top);
         for(let d=0;d<Math.ceil(b.height);d++)textRows.add(y+d);}}}}
 // rows carrying a rule (block top border)
 const ruleRows=new Set();
 for(const el of document.querySelectorAll('.a-detail-content .a-block, .a-detail-content dl')){
   const r=el.getBoundingClientRect();const cs=getComputedStyle(el);
   if(parseFloat(cs.borderTopWidth)>0) ruleRows.add(Math.round(r.top));}
 let blank=0;
 for(let y=Math.round(top);y<Math.round(bot);y++)
   if(!textRows.has(y)&&!ruleRows.has(y)) blank++;
 const rr=rail.getBoundingClientRect(), mr=main.getBoundingClientRect();
 const nat=(card)=>{const cs=getComputedStyle(card);
   const sum=[...card.children].reduce((a,k)=>a+k.getBoundingClientRect().height,0);
   return Math.round(sum+(parseFloat(cs.paddingTop)||0)+(parseFloat(cs.paddingBottom)||0)
     +(parseFloat(cs.borderTopWidth)||0)+(parseFloat(cs.borderBottomWidth)||0));};
 return {blankInContent:blank, band:Math.round(rr.bottom-bot),
   total:blank+Math.round(rr.bottom-bot),
   mainH:Math.round(mr.height), railH:Math.round(rr.height),
   mainNatural:nat(main), railNatural:nat(rail),
   gridAlign:getComputedStyle(grid).alignItems};}"""

OPTIONS = {
    'A16 baseline': '',
    'B both align-items:start': '.a-detail-grid{align-items:start !important}',
    'D rail align-self:start': '.a-detail-grid > .a-surface:last-of-type{align-self:start}',
    'E main card visible border': '.a-detail-grid > .a-surface:first-of-type'
                                   '{background:#fff;border:1px solid var(--a-rule);border-radius:4px}',
}

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    for w, h in ((1440, 900), (1024, 768)):
        shots = {}
        for tag, css in OPTIONS.items():
            c = b.new_context(viewport={'width': w, 'height': h})
            p = c.new_page()
            p.route('http**', lambda r: r.abort())
            p.goto('about:blank')
            p.set_content(SRC.read_text(), wait_until='load')
            p.wait_for_timeout(200)
            p.locator('.a-topline button').first.focus()
            p.keyboard.press('Enter')
            p.wait_for_selector('.a-table')
            p.wait_for_timeout(250)
            p.locator('#a-row-O002').click()
            p.wait_for_timeout(200)
            p.locator('.a-preview .a-primary').click()
            p.wait_for_timeout(400)
            if css:
                p.add_style_tag(content=css)
                p.wait_for_timeout(200)
            g = p.evaluate(PROBE)
            shots[tag] = p.screenshot(full_page=False)
            print(f"@{w} {tag:28s} blank={g['blankInContent']:3d} band={g['band']:3d} "
                  f"total={g['total']:3d} main={g['mainH']}/{g['mainNatural']} "
                  f"rail={g['railH']}/{g['railNatural']} align={g['gridAlign']}")
            c.close()
        base = np.asarray(Image.open(io.BytesIO(shots['A16 baseline'])).convert('RGB')).astype(int)
        for tag in OPTIONS:
            if tag == 'A16 baseline':
                continue
            x = np.asarray(Image.open(io.BytesIO(shots[tag])).convert('RGB')).astype(int)
            m = (np.abs(base - x).max(axis=2) > 0)
            if m.sum() == 0:
                print(f"    pixel diff {tag}: 0 px -> NO visual change")
            else:
                rows = np.where(m.any(axis=1))[0]
                cols = np.where(m.any(axis=0))[0]
                print(f"    pixel diff {tag}: {int(m.sum())} px "
                      f"bbox=({cols.min()},{rows.min()})-({cols.max()},{rows.max()})")
    b.close()

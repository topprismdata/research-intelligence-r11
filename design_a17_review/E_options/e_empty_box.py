"""Empty-box interior check: is the region a frame encloses actually empty?

This is the check that decides V5 (stretched card): a border painted on a
STRETCHED card encloses the leftover band, so the screen shows an empty white
box — the "empty bordered box" reviewers report. The frozen criterion suite
is fully green on that variant, because it measures text and geometry, not
"is the region inside this frame empty".

The archived `v5_stroke.py` prints this to stdout only — no artifact was
archived. This version measures it for EVERY variant and writes
e_empty_box.json, so each variant's interior emptiness is on record.

For each variant it reports:
  * the card's own border widths (read back from computed style),
  * the interior region between the content bottom and the card bottom,
    measured INSIDE the card's own borders,
  * the count of non-background pixels in that region.

Writes e_empty_box.json next to this script.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np, io, json

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
HERE = Path(__file__).resolve().parent
A16 = HERE.parent.parent / 'design_a16_review' / 'A16.html'
SRCS = {
    'V0_A16': A16,
    'V1_col_end_rule': HERE / 'E_V1_col_end_rule.html',
    'V2_main_card': HERE / 'E_V2_main_card.html',
    'V3_same_tint': HERE / 'E_V3_same_tint.html',
    'V4_leftover_to_page': HERE / 'E_V4_leftover_to_page.html',
    'V5_stretched_card': HERE / 'E_V5_stretched_card.html',
}

PROBE = """()=>{
 const grid=document.querySelector('.a-detail-grid');
 const s=[...grid.children].filter(c=>c.classList.contains('a-surface'));
 const main=s[0], rail=s[1];
 const dc=main.querySelector('.a-detail-content');
 const rects=[];const wk=(el)=>{for(const k of el.children){const st=getComputedStyle(k);
   if(st.display==='contents'){wk(k);continue;}
   const r=k.getBoundingClientRect();if(r.height>0&&r.width>0)rects.push(r);}};wk(dc);
 const mr=main.getBoundingClientRect(), rr=rail.getBoundingClientRect();
 const gr=grid.getBoundingClientRect();
 const cs=getComputedStyle(main);
 return {contentBottom:Math.round(Math.max(...rects.map(r=>r.bottom))),
   mainTop:Math.round(mr.top),mainBottom:Math.round(mr.bottom),
   mainLeft:Math.round(mr.left),mainRight:Math.round(mr.right),
   railBottom:Math.round(rr.bottom),gridBottom:Math.round(gr.bottom),
   mainBg:cs.backgroundColor,
   borderTop:parseFloat(cs.borderTopWidth)||0, borderRight:parseFloat(cs.borderRightWidth)||0,
   borderBottom:parseFloat(cs.borderBottomWidth)||0, borderLeft:parseFloat(cs.borderLeftWidth)||0};}"""


def rule_h(im, y0, y1, x0, x1):
    """Horizontal runs of the rule colour (exact match, tolerance <= 6)."""
    sub = im[y0:y1, x0:x1]
    rule = np.all(np.abs(sub.astype(int) - np.array((216, 225, 229))) <= 6, axis=2)
    out = []
    for y in range(sub.shape[0]):
        xs = np.where(rule[y])[0]
        if len(xs) >= 3:
            groups, st, pr = [], xs[0], xs[0]
            for x in xs[1:]:
                if x != pr + 1:
                    groups.append((st + x0, pr + x0)); st = x
                pr = x
            groups.append((st + x0, pr + x0))
            for g in groups:
                if g[1] - g[0] + 1 >= 3:
                    out.append((y + y0, g[0], g[1]))
    return out


res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    for tag, src in SRCS.items():
        assert src.exists(), f'{tag}: source missing: {src}'
        ctx = b.new_context(viewport={'width': 1440, 'height': 900})
        pg = ctx.new_page(); pg.set_default_timeout(6000)
        pg.route('http**', lambda r: r.abort())
        pg.goto(src.resolve().as_uri(), wait_until='load')
        pg.get_by_role('button', name='机会管理', exact=True).click(timeout=4000)
        pg.locator('#a-row-O002').click(); pg.wait_for_timeout(300)
        pg.locator('.a-preview .a-primary').click(); pg.wait_for_timeout(400)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
        g = pg.evaluate(PROBE)
        im = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
        framed = (g['borderTop'] + g['borderRight'] +
                  g['borderBottom'] + g['borderLeft']) > 0
        full_frame = all(v > 0 for v in (g['borderTop'], g['borderRight'],
                                         g['borderBottom'], g['borderLeft']))
        entry = {**g, 'framed': framed, 'full_frame': full_frame}
        # interior region: below the content, above the card bottom, inside the card's borders
        if g['mainBottom'] > g['contentBottom']:
            y0 = g['contentBottom'] + 4
            y1 = g['mainBottom'] - 3
            x0 = g['mainLeft'] + 4
            x1 = g['mainRight'] - 3
            if y1 > y0 and x1 > x0:
                region = im[y0:y1, x0:x1]
                # "Ink" must be measured against the region's OWN background, not
                # against hardcoded white: a variant with a transparent card shows
                # the page tint there, which is background, not content.
                colours, counts = np.unique(region.reshape(-1, 3), axis=0, return_counts=True)
                dom = colours[int(np.argmax(counts))]
                nonbg = int((np.abs(region.astype(int) - dom).max(axis=2) > 8).sum())
                entry.update({
                    'interior_px_height': int(y1 - y0),
                    'interior_bg_rgb': [int(v) for v in dom],
                    'interior_distinct_colours': int(len(colours)),
                    'interior_nonbg_px': nonbg,
                    # An "empty box" needs a frame on ALL FOUR sides and a region
                    # tall enough to read as a box, not just padding.
                    'empty_box': bool(full_frame and (y1 - y0) >= 20 and nonbg == 0),
                    'interior_note': ('region below the content and above the card bottom, '
                                      'measured inside the card borders; ink is counted '
                                      'against the region\'s own dominant colour'),
                })
        hs = rule_h(im, g['mainTop'] - 4, g['gridBottom'] + 4, g['mainLeft'], g['mainRight'] + 4)
        entry['h_rule_runs'] = [[int(y), int(a), int(b)] for y, a, b in hs
                                if y >= g['contentBottom'] - 40]
        res[tag] = entry
        print(f'{tag}: framed={framed} border=({g["borderTop"]},{g["borderRight"]},'
              f'{g["borderBottom"]},{g["borderLeft"]}) contentBottom={g["contentBottom"]} '
              f'mainBottom={g["mainBottom"]} interior_h={entry.get("interior_px_height")} '
              f'nonbg={entry.get("interior_nonbg_px")} empty_box={entry.get("empty_box")}')
        ctx.close()
    b.close()

json.dump(res, open(HERE / 'e_empty_box.json', 'w'), ensure_ascii=False, indent=1,
          default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('wrote', HERE / 'e_empty_box.json')

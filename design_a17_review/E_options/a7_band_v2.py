"""A7 reference band cross-section, with the SAME corrected anchor as measure_e_v2.

The A16/A17 records claim the A7 reference shows the SAME left-white /
right-tinted band as A16 ("共有特征"). The archived `a7_recheck.py` computes
that, but (a) it prints to stdout only — no artifact is archived — and (b) its
left anchor is a fixed mainLeft+30 while its right anchor comes from the
minlen=3 enumeration, where the 1px rail rule is absent (same latent defect as
measure_e.py).

This version resolves BOTH anchors from the minlen=1 enumeration, asserts
they were found, and writes a7_band_v2.json.

Writes a7_band_v2.json next to this script.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np, io, json

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
HERE = Path(__file__).resolve().parent
A7 = HERE.parent.parent / 'design_a16_review' / 'A7_baseline.html'

PROBE = """()=>{
 const grid=document.querySelector('.a-detail-grid');
 const s=[...grid.children].filter(c=>c.classList.contains('a-surface'));
 const main=s[0], rail=s[1];
 const dc=main.querySelector('.a-detail-content');
 const rects=[];const wk=(el)=>{for(const k of el.children){const st=getComputedStyle(k);
   if(st.display==='contents'){wk(k);continue;}
   const r=k.getBoundingClientRect();if(r.height>0&&r.width>0)rects.push(r);}};wk(dc);
 const mr=main.getBoundingClientRect(), rr=rail.getBoundingClientRect();
 return {contentBottom:Math.round(Math.max(...rects.map(r=>r.bottom))),
   mainRect:[Math.round(mr.left),Math.round(mr.top),Math.round(mr.right),Math.round(mr.bottom)],
   mainH:Math.round(mr.height),railH:Math.round(rr.height),
   railLeft:Math.round(rr.left),railRight:Math.round(rr.right),
   railBottom:Math.round(rr.bottom)};}"""


def runs_row(row, minlen=1):
    row = [tuple(int(v) for v in row[i]) for i in range(len(row))]
    out, s = [], 0
    for x in range(1, len(row)):
        if tuple(row[x]) != tuple(row[s]):
            if x - s >= minlen:
                out.append((s, x - 1, tuple(row[s])))
            s = x
    out.append((s, len(row) - 1, tuple(row[s])))
    return [o for o in out if o[1] - o[0] + 1 >= minlen]


res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    for w in (1440, 1024):
        ctx = b.new_context(viewport={'width': w, 'height': 900})
        pg = ctx.new_page(); pg.set_default_timeout(6000)
        pg.route('http**', lambda r: r.abort())
        pg.goto(A7.resolve().as_uri(), wait_until='load')
        pg.get_by_role('button', name='机会管理', exact=True).click(timeout=4000)
        pg.locator('#a-row-O002').click(); pg.wait_for_timeout(300)
        pg.locator('.a-preview .a-primary').click(); pg.wait_for_timeout(400)
        pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
        g = pg.evaluate(PROBE)
        im = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
        band = g['railBottom'] - g['contentBottom']
        y = g['contentBottom'] + max(2, band // 2)
        allruns = runs_row(im[y])
        rule_x = g['railLeft']
        rule_run = next((r for r in allruns if r[0] <= rule_x <= r[1]), None)
        assert rule_run is not None, f'A7@{w}: no run covers the rule at x={rule_x}'
        assert rule_run[1] - rule_run[0] + 1 <= 2, f'A7@{w}: rule run not a hairline: {rule_run}'
        fill = next((r for r in allruns if r[0] > rule_run[1]), None)
        assert fill is not None, f'A7@{w}: no fill run right of the rule'
        main_fill = next((r for r in allruns if r[0] <= g['mainRect'][0] + 2 <= r[1]), None)
        assert main_fill is not None, f'A7@{w}: no main-column fill run'
        xq = (fill[0] + fill[1]) // 2
        xl = (main_fill[0] + main_fill[1]) // 2
        res[f'A7@{w}'] = {
            **g, 'band': band, 'bandMid': y,
            'left_px': [int(v) for v in im[y, xl]],
            'right_px': [int(v) for v in im[y, xq]],
            'left_anchor_x': int(xl), 'right_anchor_x': int(xq),
            'main_first_fill': (int(main_fill[0]), int(main_fill[1]), tuple(int(v) for v in main_fill[2])),
            'rail_first_fill': (int(fill[0]), int(fill[1]), tuple(int(v) for v in fill[2])),
            'rule_run': (int(rule_run[0]), int(rule_run[1]), tuple(int(v) for v in rule_run[2])),
            'left_eq_right': [int(v) for v in im[y, xl]] == [int(v) for v in im[y, xq]],
            'runs_at_band_mid': [(int(a), int(b2), tuple(int(v) for v in c))
                                  for a, b2, c in allruns if b2 - a >= 3],
        }
        print(f'A7@{w}: band={band} left={res[f"A7@{w}"]["left_px"]} '
              f'right={res[f"A7@{w}"]["right_px"]} equal={res[f"A7@{w}"]["left_eq_right"]}')
        ctx.close()
    b.close()

json.dump(res, open(HERE / 'a7_band_v2.json', 'w'), ensure_ascii=False, indent=1,
          default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('wrote', HERE / 'a7_band_v2.json')

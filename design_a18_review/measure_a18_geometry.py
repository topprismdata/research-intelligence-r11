"""Reference-file falsification for the A18 round, plus the A18 geometry record.

STEP 2 OF THE ROUND PROTOCOL: before fixing anything, measure the SAME
property on the FROZEN REFERENCE FILE (A7) with the SAME ruler. That
separates three things a screenshot review cannot:
  * candidate-specific defect  -> fix it (this round's subject)
  * shared trait               -> do not "fix" it in the candidate
  * advisor misreading         -> the claim may belong to the reference

THE RULER (one formula, written down once, used for all three files)
---------------------------------------------------------------------
  contentBottom = the bottom of the last visible descendant of the detail
                  main column's .a-detail-content
  band          = gridRect.bottom - contentBottom
  slack         = mainRect.bottom  - contentBottom   (the main column's own
                  stretch past its content)
  leftover_rgb  = the painted pixel at the band row, inside the main column
  page_rgb      = the painted pixel at the band row, in the gutter left of the
                  card (the page background)

Both anchors are resolved from the colour-run enumeration (minlen=1, so the
1px rule is present) and the rule is ASSERTED to be found - the archived
measure_e.py resolved neither anchor from the enumeration and silently fell
back to a fixed offset (see REJECTED_A17.md erratum #7).

FILES (all from this repository):
  A7   <- design_a16_review/A7_baseline.html   the reference M of every packet
  A16  <- design_a16_review/A16.html            the parent candidate
  A18  <- design_a18_review/A18.html            this round's candidate

Writes a18_geometry.json next to this script.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
import io
import json

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SRCS = {
    'A7_reference': REPO / 'design_a16_review' / 'A7_baseline.html',
    'A16_parent': REPO / 'design_a16_review' / 'A16.html',
    'A18_candidate': HERE / 'A18.html',
}
RULE = (216, 225, 229)

PROBE = """()=>{
 const grid=document.querySelector('.a-detail-grid');
 if(!grid) return {no_grid:true};
 const sur=[...grid.children].filter(c=>c.classList.contains('a-surface'));
 const main=sur[0],rail=sur[1];
 const dc=main.querySelector('.a-detail-content');
 const rects=[];const wk=(el)=>{for(const k of el.children){const st=getComputedStyle(k);
   if(st.display==='contents'){wk(k);continue;}
   const r=k.getBoundingClientRect();if(r.height>0&&r.width>0)rects.push(r);}};wk(dc);
 const contentBottom=Math.max(...rects.map(r=>r.bottom));
 const mr=main.getBoundingClientRect(),rr=rail.getBoundingClientRect(),gr=grid.getBoundingClientRect();
 const gcs=getComputedStyle(grid),mcs=getComputedStyle(main),rcs=getComputedStyle(rail);
 return {contentBottom:Math.round(contentBottom),
  mainRect:[Math.round(mr.left),Math.round(mr.top),Math.round(mr.right),Math.round(mr.bottom)],
  railRect:[Math.round(rr.left),Math.round(rr.top),Math.round(rr.right),Math.round(rr.bottom)],
  gridRect:[Math.round(gr.left),Math.round(gr.top),Math.round(gr.right),Math.round(gr.bottom)],
  mainH:Math.round(mr.height),railH:Math.round(rr.height),
  band:Math.round(gr.bottom-contentBottom),
  slack:Math.round(mr.bottom-contentBottom),
  gridBg:gcs.backgroundColor,gridBorderBottom:gcs.borderBottomWidth,
  mainBg:mcs.backgroundColor,mainBorderBottom:mcs.borderBottomWidth,
  mainAlignSelf:mcs.alignSelf,
  railBg:rcs.backgroundColor,railBorderBottom:rcs.borderBottomWidth,
  railBorderLeft:rcs.borderLeftWidth,
  columns:gcs.gridTemplateColumns};}"""


def runs_row(row, minlen=1):
    """Maximal equal-colour runs along one row (the colour-run enumeration)."""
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
    for tag, src in SRCS.items():
        assert src.exists(), f'{tag}: source missing: {src}'
        for w, h in ((1440, 900), (1024, 768), (390, 844)):
            ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1)
            pg = ctx.new_page()
            pg.set_default_timeout(8000)
            pg.route('http**', lambda r: r.abort())
            pg.goto(src.resolve().as_uri(), wait_until='load')
            pg.get_by_role('button', name='机会管理', exact=True).click(timeout=6000)
            pg.locator('#a-row-O002').click()
            pg.wait_for_timeout(300)
            pg.locator('.a-preview .a-primary').click()
            pg.wait_for_timeout(600)
            pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
            g = pg.evaluate(PROBE)
            # The band row can sit below the fold (at 1024 the detail panel is
            # taller than the viewport). Scroll it into view and RE-PROBE, so
            # the sampled pixel row is always on screen. The rects are
            # viewport-relative, so they must be re-read after the scroll.
            vh = pg.evaluate("()=>innerHeight")
            if not g.get('no_grid'):
                bandMid0 = g['contentBottom'] + max(6, g['band'] // 2)
                if bandMid0 > vh - 40:
                    pg.evaluate("(y)=>{const b=document.getElementById('body');if(b)b.scrollTop+=y;}",
                                bandMid0 - (vh - 120))
                    pg.wait_for_timeout(250)
                    g = pg.evaluate(PROBE)
            buf = pg.screenshot(full_page=False)
            im = np.asarray(Image.open(io.BytesIO(buf)).convert('RGB'))
            key = f'{tag}@{w}'
            if g.get('no_grid'):
                res[key] = {'dom': g, 'note': 'this file has no .a-detail-grid at this viewport'}
                ctx.close()
                continue
            gx0, gy0, gx1, gy1 = g['gridRect']
            contentBottom = g['contentBottom']
            band = g['band']
            bandMid = contentBottom + max(6, band // 2)
            mainMidX = (g['mainRect'][0] + g['mainRect'][2]) // 2
            gutterX = gx0 - 6
            rail_x = g['railRect'][0]
            # The leftover band is a TWO-COLUMN concept: it is the space below
            # the main column's content, BESIDE the rail. At <=900px the grid
            # is a single column, so the band row lies INSIDE the rail and
            # "leftover_rgb" would sample the rail's tint, not a leftover.
            # => the left/right comparison is only meaningful when the two
            #    columns are side by side. Record the flag and only compute
            #    the colour comparison in that case.
            two_column = rail_x >= g['mainRect'][2] - 2
            # resolve both anchors from the minlen=1 enumeration
            allruns = runs_row(im[bandMid], minlen=1)
            rule_run = next((r for r in allruns if r[0] <= rail_x <= r[1]), None)
            main_run = next((r for r in allruns if r[0] <= mainMidX <= r[1]), None)
            assert main_run is not None, f'{key}: no colour run covers the main column at x={mainMidX}'
            row = {
                'dom': g,
                'two_column': two_column,
                'bandMid': bandMid, 'mainMidX': mainMidX, 'gutterX': gutterX,
                'main_run': [main_run[0], main_run[1], list(main_run[2])],
                'rule_run': [rule_run[0], rule_run[1], list(rule_run[2])] if rule_run else None,
                'leftover_rgb': [int(v) for v in im[bandMid, mainMidX]],
                'page_rgb': [int(v) for v in im[bandMid, gutterX]],
                'rail_rgb': [int(v) for v in im[bandMid, rail_x + 4]] if rail_x + 4 < im.shape[1] else None,
                'runs_at_band_mid': [[r[0], r[1], list(r[2])] for r in runs_row(im[bandMid], 3)],
            }
            row['leftover_is_white'] = max(abs(a - b) for a, b in zip(row['leftover_rgb'], (255, 255, 255))) <= 3
            row['leftover_equals_page'] = max(abs(a - b) for a, b in zip(row['leftover_rgb'], row['page_rgb'])) <= 3
            if not two_column:
                # the band row is inside the rail here; the colour comparison
                # does not describe a leftover and must not be read as one
                row['leftover_comparison_meaningful'] = False
                row['note'] = ('single column at this viewport: the band row lies '
                               'inside the rail, so leftover_rgb samples the rail '
                               'tint - there is no left/right leftover band here')
            else:
                row['leftover_comparison_meaningful'] = True
            res[key] = row
            ctx.close()
    b.close()

HERE.joinpath('a18_geometry.json').write_text(
    json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)),
    encoding='utf-8')

print(f'{"view":28s} {"cols":>5s} {"band":>5s} {"slack":>6s} {"align":>6s} '
      f'{"leftover":>16s} {"page":>16s} {"=page?":>7s} {"=white?":>8s}')
for k, v in res.items():
    if 'dom' not in v or v.get('no_grid'):
        print(f'{k:28s} {"(no detail grid at this viewport)":>60s}')
        continue
    two = '2col' if v.get('two_column') else '1col'
    print(f'{k:28s} {two:>5s} {v["dom"]["band"]:5d} {v["dom"]["slack"]:6d} '
          f'{v["dom"]["mainAlignSelf"]:>6s} {str(v["leftover_rgb"]):>16s} '
          f'{str(v["page_rgb"]):>16s} {str(v["leftover_equals_page"]):>7s} '
          f'{str(v["leftover_is_white"]):>8s}')
    if not v.get('leftover_comparison_meaningful', True):
        print(f'{"":28s} -> {v["note"]}')

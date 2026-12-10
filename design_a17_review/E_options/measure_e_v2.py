"""E-variant measurement, v2 — the probe whose results the A17 record quotes.

WHY v2 EXISTS (see REJECTED_A17.md §4 erratum #7):
  The archived `measure_e.py` (sha 08c3c985…) LOOKS like it resolves the right
  anchor robustly ("first fill run right of the 1px rule"), but it does not:

    runs_row(im[bandMid])            <- default minlen=3
    rule_run = next(r for r in runs if r[0] <= rule_x <= r[1])

  The 1px border-left rule is 1px wide, so the minlen=3 enumeration DROPS it.
  `rule_run` is therefore None on every row, `rail_fill` is None, and the code
  silently falls back to `xq = railRect[0] + 8` — a FIXED OFFSET, the very
  error class the comment claims to have removed. In the archived artifact that
  fallback lands inside the rail's grey segment, so the colours happen to come
  out right while the stated mechanism never executes (rail_first_fill is null
  in all 12 rows). The left anchor had the same shape: a fixed mainRect[0]+30.

  v2 resolves BOTH anchors from the minlen=1 colour-run enumeration (the only
  list in which the 1px rule is present), and ASSERTS that the rule and the
  fill segment were actually found, so the failure mode above cannot recur
  silently.

ALSO FIXED IN v2:
  * sources are read from THIS REPOSITORY (E_options/E_V*.html), not from
    /tmp/roi-a9-x/ — the archived artifact must be reproducible from the
    archived tree alone.
  * V5 is included (the archived e_measure.json had no V5 rows at all, yet the
    record quotes V5 geometry).
  * mainH / railH are recorded (the record's "主栏高" column had no archived
    source either).

Writes e_measure_v2.json next to this script.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np, io, json

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
HERE = Path(__file__).resolve().parent
A16 = HERE.parent.parent / 'design_a16_review' / 'A16.html'
OUT = HERE

SRCS = {
    'V0_A16': A16,
    'V1_col_end_rule': HERE / 'E_V1_col_end_rule.html',
    'V2_main_card': HERE / 'E_V2_main_card.html',
    'V3_same_tint': HERE / 'E_V3_same_tint.html',
    'V4_leftover_to_page': HERE / 'E_V4_leftover_to_page.html',
    'V5_stretched_card': HERE / 'E_V5_stretched_card.html',
}
RULE = (216, 225, 229)

PROBE = """()=>{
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
 return {contentBottom:Math.round(bot),
   mainRect:[Math.round(mr.left),Math.round(mr.top),Math.round(mr.right),Math.round(mr.bottom)],
   mainH:Math.round(mr.height),railH:Math.round(rr.height),
   railRect:[Math.round(rr.left),Math.round(rr.top),Math.round(rr.right),Math.round(rr.bottom)],
   gridRect:[Math.round(gr.left),Math.round(gr.top),Math.round(gr.right),Math.round(gr.bottom)],
   band:Math.round(rr.bottom-bot), mainBg:cs.backgroundColor,
   mainBorder:[cs.borderTopWidth,cs.borderRightWidth,cs.borderBottomWidth,cs.borderLeftWidth].join(' '),
   mainAlignSelf:getComputedStyle(main).alignSelf};}"""


def runs_row(row, minlen=3):
    """Maximal equal-colour runs along one row (the colour-run enumeration)."""
    row = [tuple(int(v) for v in row[i]) for i in range(len(row))]
    out, s = [], 0
    for x in range(1, len(row)):
        if tuple(row[x]) != tuple(row[s]):
            if x - s >= minlen:
                out.append((s, x - 1, tuple(row[s])))
            s = x
    out.append((s, len(row) - 1, tuple(row[s])))
    return [o for o in out if o[1] - o[0] + 1 >= minlen]


def rule_runs(im, y0, y1, x0, x1):
    """Horizontal / vertical runs of the rule colour (exact match, tol <= 6)."""
    h = []
    sub = im[y0:y1, x0:x1]
    rule = np.all(np.abs(sub.astype(int) - np.array(RULE)) <= 6, axis=2)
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
                    h.append((y + y0, g[0], g[1]))
    v = []
    subv = im[y0:y1, x0:x1]
    rulev = np.all(np.abs(subv.astype(int) - np.array(RULE)) <= 6, axis=2)
    for x in range(subv.shape[1]):
        ys = np.where(rulev[:, x])[0]
        if len(ys) >= 3:
            groups, st, pr = [], ys[0], ys[0]
            for y in ys[1:]:
                if y != pr + 1:
                    groups.append((st + y0, pr + y0)); st = y
                pr = y
            groups.append((st + y0, pr + y0))
            for g in groups:
                if g[1] - g[0] + 1 >= 3:
                    v.append((x + x0, g[0], g[1]))
    return h, v


res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    for tag, src in SRCS.items():
        assert src.exists(), f'{tag}: source missing: {src}'
        for w, h in ((1440, 900), (1024, 768)):
            ctx = b.new_context(viewport={'width': w, 'height': h})
            pg = ctx.new_page(); pg.set_default_timeout(6000)
            pg.route('http**', lambda r: r.abort())
            pg.goto(src.resolve().as_uri(), wait_until='load')
            pg.get_by_role('button', name='机会管理', exact=True).click(timeout=4000)
            pg.locator('#a-row-O002').click(); pg.wait_for_timeout(300)
            pg.locator('.a-preview .a-primary').click(); pg.wait_for_timeout(400)
            pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
            g = pg.evaluate(PROBE)
            buf = pg.screenshot(full_page=False)
            im = np.asarray(Image.open(io.BytesIO(buf)).convert('RGB'))
            bandMid = g['contentBottom'] + max(4, (g['band'] // 2))
            # The capture must be the SAME BYTES as the archived screenshot this
            # round measured, otherwise the v2 numbers describe a different
            # rendering than the archived PNGs (and e_diffs.py would diff against
            # a file this probe never produced). Verified: the v2 capture is
            # byte-identical to F_<tag>.png for all six variants.
            archived_png = HERE / f'F_{tag}.png'
            if w == 1440 and archived_png.exists():
                assert buf == archived_png.read_bytes(), (
                    f'{tag}: v2 capture differs from the archived {archived_png.name}')

            # --- anchors, resolved from the minlen=1 enumeration --------------
            # The 1px rule is present ONLY in this list.
            allruns = runs_row(im[bandMid], minlen=1)
            rule_x = g['railRect'][0]
            rule_run = next((r for r in allruns if r[0] <= rule_x <= r[1]), None)
            assert rule_run is not None, f'{tag}@{w}: no run covers the 1px rule at x={rule_x}'
            # The rule is a hairline: 1px normally, 2px when a variant paints its own
            # card border immediately left of the rail rule (V5's border-right abuts
            # the rail's border-left at x=951/952). Anything wider is a fill, not a
            # separator, and must not be used as the separator anchor.
            assert rule_run[1] - rule_run[0] + 1 <= 2, f'{tag}@{w}: rule run is not a hairline: {rule_run}'
            rail_fill = next((r for r in allruns if r[0] > rule_run[1]), None)
            assert rail_fill is not None, f'{tag}@{w}: no fill run right of the rule'
            assert rail_fill[0] > rule_x, f'{tag}@{w}: fill run not right of the rule'
            xq = (rail_fill[0] + rail_fill[1]) // 2
            main_fill = next((r for r in allruns if r[0] <= g['mainRect'][0] + 2 <= r[1]), None)
            assert main_fill is not None, f'{tag}@{w}: no main-column fill run'
            # Clamp the sample point INTO the main column. When the column tint
            # equals the page tint (V4), the fill run legitimately starts left of
            # the column; the midpoint of the raw run would then be outside the
            # column and would read the page margin instead of the column.
            lo = max(int(main_fill[0]), int(g['mainRect'][0]))
            hi = min(int(main_fill[1]), int(g['mainRect'][2]) - 1)
            assert lo <= hi, f'{tag}@{w}: main fill run does not intersect the column'
            xl = (lo + hi) // 2
            # The sampled pixel MUST equal the resolved fill colour, otherwise the
            # anchor and the colour it is claimed to read are not the same thing.
            assert tuple(int(v) for v in im[bandMid, xl]) == tuple(int(v) for v in main_fill[2]), (
                f'{tag}@{w}: left anchor pixel != resolved main fill colour')
            assert tuple(int(v) for v in im[bandMid, xq]) == tuple(int(v) for v in rail_fill[2]), (
                f'{tag}@{w}: right anchor pixel != resolved rail fill colour')

            hv, vv = rule_runs(im, g['contentBottom'] - 10, g['gridRect'][3] + 4,
                               g['mainRect'][0], g['railRect'][2])
            key = f'{tag}@{w}'
            res[key] = {
                **g, 'bandMid': bandMid,
                'left_px': [int(v) for v in im[bandMid, xl]],
                'right_px': [int(v) for v in im[bandMid, xq]],
                'left_anchor_x': int(xl), 'right_anchor_x': int(xq),
                'anchor_note': ('both anchors resolved from the minlen=1 colour-run enumeration; '
                                'left = main column fill run, right = first fill run right of the 1px rule'),
                'main_first_fill': (int(main_fill[0]), int(main_fill[1]), tuple(int(v) for v in main_fill[2])),
                'rail_first_fill': (int(rail_fill[0]), int(rail_fill[1]), tuple(int(v) for v in rail_fill[2])),
                'rule_run': (int(rule_run[0]), int(rule_run[1]), tuple(int(v) for v in rule_run[2])),
                'left_eq_right': [int(v) for v in im[bandMid, xl]] == [int(v) for v in im[bandMid, xq]],
                'runs_at_band_mid': [(int(a), int(b2), tuple(int(v) for v in c))
                                      for a, b2, c in allruns if b2 - a >= 3],
                # The minlen=3 list above drops the 1px separator, so a reviewer
                # could not re-derive the anchors from the artifact alone.
                # The raw minlen=1 list is kept so the anchor resolution is
                # recomputable from the artifact itself.
                'runs_at_band_mid_raw': [(int(a), int(b2), tuple(int(v) for v in c))
                                          for a, b2, c in allruns],
                # Extent of the main-column fill run CLAMPED to the column, so a
                # run that legitimately extends into the page margin (a variant
                # whose column tint equals the page tint) is still auditable.
                'main_fill_extent_clamped': (max(int(main_fill[0]), int(g['mainRect'][0])),
                                             min(int(main_fill[1]), int(g['mainRect'][2]) - 1)),
                'main_fill_merges_with_page_tint': bool(int(main_fill[0]) < int(g['mainRect'][0])),
                'h_rule_runs': [(int(a), int(b), int(c)) for a, b, c in hv[-12:]],
                'v_rule_runs': [(int(a), int(b), int(c)) for a, b, c in vv[-12:]],
            }
            print(f'{key}: band={g["band"]} mainH={g["mainH"]} mainBg={g["mainBg"]} '
                  f'border=[{g["mainBorder"]}] alignSelf={g["mainAlignSelf"]} '
                  f'left={res[key]["left_px"]} right={res[key]["right_px"]} '
                  f'equal={res[key]["left_eq_right"]}', flush=True)
            if w == 1440:
                # No new PNGs: the capture is asserted byte-identical to the
                # archived F_<tag>.png (see the assertion above), so writing a
                # second copy would only add duplicates to the archive.
                pass
            ctx.close()
    b.close()

json.dump(res, open(OUT / 'e_measure_v2.json', 'w'), ensure_ascii=False, indent=1,
          default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('wrote', OUT / 'e_measure_v2.json')

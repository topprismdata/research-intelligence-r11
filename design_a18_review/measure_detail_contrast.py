"""The A18 round's visual claim, measured on the PACKET captures.

THE CLAIM UNDER TEST
--------------------
The owner chose V4 (残留并入页面底色): the leftover under the detail main
column should read as PAGE rather than as a white card slab next to the
tinted rail. V4 removes the grid's own white background, so the leftover
becomes the page background, and the main column closes with a hairline rule
at its own content bottom instead of being stretched down to the panel's base.

WHAT THIS SCRIPT MEASURES (on the real packet PNGs, not on a re-render)
----------------------------------------------------------------------
For the detail view at 1440 (view 4), in each of the three files:

  * the exact colour of the pixel row just below the main column's last
    content line, in the main column's x-range  -> the "leftover" colour
  * the same row in the gutter left of the card   -> the "page" colour
  * the same row inside the rail                 -> the "rail" colour
  * the pixel difference leftover-vs-page and leftover-vs-rail

and, for the two panels that differ, the exact per-row colour-run structure
of the band row.

WHY THE PIXELS, NOT THE CSS
----------------------------
The claim is about what a reviewer SEES. A CSS assertion can be satisfied
while the picture is unchanged, and vice versa. This script reads the pixels
that the advisor seats read.

The row is located from the DOM-anchored geometry recorded in
a18_geometry.json (contentBottom, mainRect, railRect, gridRect), so the row
is the same row the criterion suite uses - one ruler, one definition.

Writes a18_detail_contrast.json next to this script.
"""
from pathlib import Path
from PIL import Image
import numpy as np
import json

HERE = Path(__file__).resolve().parent
PKT = Path('/tmp/roi-advisor-a18-packet')
PAR = Path('/tmp/roi-advisor-a18-parent')
GEO = json.loads((HERE / 'a18_geometry.json').read_text(encoding='utf-8'))

FILES = {
    'A18_candidate': PKT / 'K_4_detail_1440.png',
    'A16_parent': PAR / 'P_4_detail_1440.png',
    'A7_reference': PKT / 'M_4_detail_1440.png',
}
GEO_KEY = {
    'A18_candidate': 'A18_candidate@1440',
    'A16_parent': 'A16_parent@1440',
    'A7_reference': 'A7_reference@1440',
}


def runs_row(row, minlen=1):
    out, s = [], 0
    for x in range(1, len(row)):
        if tuple(row[x]) != tuple(row[s]):
            if x - s >= minlen:
                out.append((s, x - 1, tuple(row[s])))
            s = x
    out.append((s, len(row) - 1, tuple(row[s])))
    return [o for o in out if o[1] - o[0] + 1 >= minlen]


def delta(a, b):
    return max(abs(int(x) - int(y)) for x, y in zip(a, b))


res = {}
for tag, path in FILES.items():
    assert path.exists(), f'{tag}: capture missing: {path}'
    im = np.asarray(Image.open(path).convert('RGB'))
    g = GEO[GEO_KEY[tag]]
    dom = g['dom']
    main = dom['mainRect']
    rail = dom['railRect']
    grid = dom['gridRect']
    contentBottom = dom['contentBottom']
    band = dom['band']
    bandMid = contentBottom + max(6, band // 2)
    mainMidX = (main[0] + main[2]) // 2
    gutterX = grid[0] - 6
    railMidX = (rail[0] + rail[2]) // 2
    allruns = runs_row(im[bandMid], minlen=1)
    rule_run = next((r for r in allruns if r[0] <= rail[0] <= r[1]), None)
    row = {
        'file': str(path),
        'band_row': bandMid,
        'main_mid_x': mainMidX,
        'gutter_x': gutterX,
        'rail_mid_x': railMidX,
        'leftover_rgb': [int(v) for v in im[bandMid, mainMidX]],
        'page_rgb': [int(v) for v in im[bandMid, gutterX]],
        'rail_rgb': [int(v) for v in im[bandMid, railMidX]],
        'leftover_vs_page': delta(im[bandMid, mainMidX], im[bandMid, gutterX]),
        'leftover_vs_rail': delta(im[bandMid, mainMidX], im[bandMid, railMidX]),
        'page_vs_rail': delta(im[bandMid, gutterX], im[bandMid, railMidX]),
        'rule_run_at_rail_edge': [rule_run[0], rule_run[1], list(rule_run[2])] if rule_run else None,
        'runs_at_band_row': [[r[0], r[1], list(r[2])] for r in runs_row(im[bandMid], 3)],
        'dom': dom,
    }
    row['leftover_is_page'] = row['leftover_vs_page'] <= 3
    row['leftover_is_white'] = delta(im[bandMid, mainMidX], (255, 255, 255)) <= 3
    res[tag] = row

(HERE / 'a18_detail_contrast.json').write_text(
    json.dumps(res, indent=1,
               default=lambda o: o.item() if hasattr(o, 'item') else str(o)),
    encoding='utf-8')

print(f'{"file":16s} {"leftover":>16s} {"page":>16s} {"rail":>16s} '
      f'{"lv-page":>8s} {"lv-rail":>8s} {"=page?":>7s} {"=white?":>8s}')
for tag, r in res.items():
    print(f'{tag:16s} {str(r["leftover_rgb"]):>16s} {str(r["page_rgb"]):>16s} '
          f'{str(r["rail_rgb"]):>16s} {r["leftover_vs_page"]:8d} {r["leftover_vs_rail"]:8d} '
          f'{str(r["leftover_is_page"]):>7s} {str(r["leftover_is_white"]):>8s}')

print()
print('READING:')
print('  A16_parent   : the leftover is WHITE while the page is page-grey and the rail is')
print('                 tinted => a white slab next to a tinted rail (the defect).')
print('  A18_candidate: the leftover equals the PAGE => it reads as page, not as a card.')
print('  A7_reference : the reference has a much smaller band; measured with the same ruler.')

ok = (res['A18_candidate']['leftover_is_page']
      and not res['A18_candidate']['leftover_is_white']
      and res['A16_parent']['leftover_is_white']
      and not res['A16_parent']['leftover_is_page'])
print()
print('CLAIM SUPPORTED BY THE PIXELS' if ok else 'CLAIM NOT SUPPORTED')
assert ok, 'the pixel evidence does not support the chosen form'

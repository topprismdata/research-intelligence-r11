"""Recompute the E-variant pixel diffs FROM THE ARCHIVED SCREENSHOTS.

The A17 record quotes a "@1440 像素差" column (738 / 31 538 / 326 038 /
327 056 / 31 694 px), but the archived probe `measure_e.py` never computed a
diff at all — its docstring claims "0-threshold pixel diff against the A16
baseline" and its code contains no diff (see erratum #7). The diffs were
produced by an ad-hoc step whose script was never archived, so the column was
not reproducible from the archive.

This script makes it reproducible: it diffs the ARCHIVED PNGs
(F_<tag>.png, captured by measure_e.py) against the archived baseline
F_V0_A16.png, at threshold 0, and records count + bbox per variant.

It also records the SHAPE of each diff (row clusters) so a reader can tell a
one-line rule from a repainted area without opening the images.

Writes e_diffs.json next to this script.
"""
from pathlib import Path
import numpy as np, json
from PIL import Image

HERE = Path(__file__).resolve().parent
BASE = HERE / 'F_V0_A16.png'
VARIANTS = ['V1_col_end_rule', 'V2_main_card', 'V3_same_tint',
            'V4_leftover_to_page', 'V5_stretched_card']

base = np.asarray(Image.open(BASE).convert('RGB')).astype(int)
assert base.ndim == 3

out = {}
for tag in VARIANTS:
    p = HERE / f'F_{tag}.png'
    assert p.exists(), f'missing archived screenshot: {p}'
    im = np.asarray(Image.open(p).convert('RGB')).astype(int)
    assert im.shape == base.shape, f'{tag}: shape {im.shape} != baseline {base.shape}'
    d = (np.abs(base - im).max(axis=2) > 0)
    n = int(d.sum())
    # Sub-pixel rendering noise: a pixel whose channels differ by <= 2 is an
    # anti-aliasing artefact of the same glyph, not a painted difference.
    # It is counted separately so the diff figure can be read as "painted
    # difference" without discarding the raw total.
    delta = np.abs(base - im).max(axis=2)
    noise = int(((delta > 0) & (delta <= 2)).sum())
    entry = {'diff_pixels': n, 'baseline': BASE.name, 'candidate': p.name,
             'diff_pixels_excluding_aa_noise': n - noise,
             'antialiasing_noise_px': noise}
    if n:
        rows = np.where(d.any(axis=1))[0]
        cols = np.where(d.any(axis=0))[0]
        entry['bbox'] = [int(cols.min()), int(rows.min()), int(cols.max()), int(rows.max())]
        # contiguous row clusters, so "one rule" vs "a repainted block" is visible
        clusters, st, pr = [], int(rows[0]), int(rows[0])
        for r in rows[1:]:
            r = int(r)
            if r != pr + 1:
                clusters.append([st, pr]); st = r
            pr = r
        clusters.append([st, pr])
        entry['row_clusters'] = [
            {'y0': a, 'y1': b, 'height': b - a + 1,
             'x0': int(np.where(d[a:b + 1].any(axis=0))[0].min()),
             'x1': int(np.where(d[a:b + 1].any(axis=0))[0].max())}
            for a, b in clusters]
    out[tag] = entry
    print(f'{tag}: {n} px  bbox={entry.get("bbox")}  '
          f'clusters={len(entry.get("row_clusters", []))}')

json.dump(out, open(HERE / 'e_diffs.json', 'w'), ensure_ascii=False, indent=1,
          default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('wrote', HERE / 'e_diffs.json')

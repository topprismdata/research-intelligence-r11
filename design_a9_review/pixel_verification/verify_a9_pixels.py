"""Pixel verification for the A9 frame fix — full-image stroke inventory.

Instrument (per advisor-claim-pixel-adjudication):
  * exact border-colour match (216,225,229) with tolerance <= 6
  * vertical runs listed with a MINIMUM LENGTH OF 3 px (a >=30 px threshold
    would be longer than the 19 px strip being adjudicated and would produce
    a false "no vertical line" reading)
  * every vertical run in the whole image is listed, not just a sampled
    column, so a dangling edge cannot hide at an unchecked x
  * per-view exact diff (threshold 0) between candidates

A vertical border-colour run that extends BELOW the bottom rule of the
element it belongs to is the defect class this iteration targets.  The
inventory therefore reports, for every run, its x position and y span, so
each candidate's outer frame can be read directly.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

SHOTS = Path('/tmp/roi-a9-x/shots')
BORDER = np.array([216, 225, 229])
TOL = 6
MIN_V = 3        # vertical run minimum length (px)
MIN_H = 60       # horizontal rule minimum length (px)

VIEWS = [
    ('1_home_1440', 1440), ('2_list_1440', 1440), ('3_empty_1440', 1440),
    ('7_focus_1440', 1440), ('8_list_1024', 1024),
    ('9_list_390', 390), ('10_detail_390', 390),
]
CANDS = ['A7', 'A8', 'A9']


def arr(p):
    return np.array(Image.open(p).convert('RGB')).astype(int)


def v_runs(img, min_len=MIN_V):
    """All vertical border-colour runs in the image."""
    m = (np.abs(img - BORDER).max(axis=2) <= TOL)
    out = []
    for x in range(m.shape[1]):
        col = m[:, x]
        if not col.any():
            continue
        d = np.diff(col.astype(np.int8))
        s = list(np.where(d == 1)[0] + 1)
        e = list(np.where(d == -1)[0] + 1)
        if col[0]:
            s.insert(0, 0)
        if col[-1]:
            e.append(len(col))
        for a, b in zip(s, e):
            if b - a >= min_len:
                out.append((x, a, b - 1, b - a))
    return out


def h_runs(img, min_len=MIN_H):
    """All horizontal border-colour runs in the image."""
    m = (np.abs(img - BORDER).max(axis=2) <= TOL)
    out = []
    for y in range(m.shape[0]):
        row = m[y]
        if not row.any():
            continue
        d = np.diff(row.astype(np.int8))
        s = list(np.where(d == 1)[0] + 1)
        e = list(np.where(d == -1)[0] + 1)
        if row[0]:
            s.insert(0, 0)
        if row[-1]:
            e.append(len(row))
        for a, b in zip(s, e):
            if b - a >= min_len:
                out.append((y, a, b - 1, b - a))
    return out


def outer_edges(img):
    """Left and right content edges: the x of the outermost vertical strokes."""
    vr = v_runs(img, 40)
    if not vr:
        return None, None
    xs = sorted({v[0] for v in vr})
    return xs[0], xs[-1]


report = {}
for view, width in VIEWS:
    print('=' * 24, view)
    entry = {}
    for cand in CANDS:
        p = SHOTS / f'{cand}_{view}.png'
        if not p.exists():
            print(f'  {cand}: MISSING {p.name}')
            continue
        img = arr(p)
        H, W = img.shape[:2]
        vr = v_runs(img)
        hr = h_runs(img)
        # vertical runs on the two outer content edges only
        lx, rx = outer_edges(img)
        left = [v for v in vr if v[0] == lx]
        right = [v for v in vr if v[0] == rx]
        entry[cand] = {
            'size': [W, H],
            'left_edge_x': lx, 'right_edge_x': rx,
            'left_edge_runs': left, 'right_edge_runs': right,
            'all_vertical_runs': vr,
            'horizontal_rules': hr,
        }
        print(f'  {cand}: left_edge_x={lx} runs={[(v[1], v[2], v[3]) for v in left]}')
        print(f'        right_edge_x={rx} runs={[(v[1], v[2], v[3]) for v in right]}')
        # horizontal rules near the bottom
        bot = [h for h in hr if h[0] > H * 0.75]
        print(f'        bottom rules: {[(h[0], h[1], h[3]) for h in bot]}')
    # exact diffs
    for a, b in (('A9', 'A8'), ('A9', 'A7')):
        pa, pb = SHOTS / f'{a}_{view}.png', SHOTS / f'{b}_{view}.png'
        if not (pa.exists() and pb.exists()):
            continue
        A, B = arr(pa), arr(pb)
        if A.shape != B.shape:
            print(f'  {a} vs {b}: SIZE DIFF')
            continue
        d = (np.abs(A - B).max(axis=2) > 0)
        n = int(d.sum())
        if n == 0:
            print(f'  {a} vs {b}: IDENTICAL')
            entry[f'diff_{a}_vs_{b}'] = 0
        else:
            ys, xs = np.where(d)
            print(f'  {a} vs {b}: diffpx={n} bbox=x[{xs.min()},{xs.max()}] y[{ys.min()},{ys.max()}]')
            entry[f'diff_{a}_vs_{b}'] = n
    report[view] = entry

def jsonable(o):
    """numpy scalars are not JSON-serialisable; convert to plain Python."""
    if isinstance(o, dict):
        return {k: jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    return o


Path('/tmp/roi-a9-x/pixel_verification.json').write_text(
    json.dumps(jsonable(report), ensure_ascii=False, indent=1), encoding='utf-8')
print('\nwrote /tmp/roi-a9-x/pixel_verification.json')

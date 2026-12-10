"""Exact per-view pixel diff for the A16 blind packet.

Per the advisor-claim adjudication discipline: before attributing any A-vs-B
contrast to a candidate, run the exact diff and learn WHICH views actually
differ. A view with 0 differing pixels cannot support any A-vs-B contrast,
whatever a reviewer wrote about it.

Three comparisons:
  K(A16) vs M(A7)      - what the blind reviewers actually saw as different
  K(A16) vs RED(A15)   - what this round's change actually altered
"""
from pathlib import Path
from PIL import Image
import numpy as np
import json

PKT = Path('/tmp/roi-advisor-a16-packet')
PKT2 = Path('/tmp/roi-advisor-a15-packet')   # the A15 round's packet (K = A15)


def diff(a_path, b_path):
    A = np.asarray(Image.open(a_path).convert('RGB')).astype(np.int16)
    B = np.asarray(Image.open(b_path).convert('RGB')).astype(np.int16)
    if A.shape != B.shape:
        return {'shape_mismatch': [list(A.shape), list(B.shape)]}
    d = np.abs(A - B).max(axis=2)
    mask = d > 0
    n = int(mask.sum())
    if n == 0:
        return {'diff_pixels': 0}
    rows = np.where(mask.any(axis=1))[0]
    cols = np.where(mask.any(axis=0))[0]
    # contiguous row clusters
    clusters = []
    start = prev = int(rows[0])
    for r in rows[1:]:
        r = int(r)
        if r != prev + 1:
            clusters.append((start, prev))
            start = r
        prev = r
    clusters.append((start, prev))
    cl = []
    for s, e in clusters:
        band = mask[s:e + 1]
        cidx = np.where(band.any(axis=0))[0]
        cl.append({'rows': [s, e], 'x': [int(cidx.min()), int(cidx.max())],
                   'pixels': int(band.sum())})
    return {'diff_pixels': n,
            'bbox': [int(cols.min()), int(rows.min()), int(cols.max()), int(rows.max())],
            'row_clusters': cl[:12]}


out = {}
for i in range(1, 9):
    for suffix in ('home_1440', 'list_selected_1440', 'list_empty_1440', 'detail_1440',
                   'list_390', 'detail_390', 'focus_1440', 'list_1024'):
        k = PKT / f'K_{i}_{suffix}.png'
        m = PKT / f'M_{i}_{suffix}.png'
        if not k.exists() or not m.exists():
            continue
        out[f'K_vs_M_{i}_{suffix}'] = diff(k, m)

# what did THIS round change? compare the A16 packet with the A15 round's packet
# (same capture script, same views; K was A15 there).
for i in range(1, 9):
    for suffix in ('home_1440', 'list_selected_1440', 'list_empty_1440', 'detail_1440',
                   'list_390', 'detail_390', 'focus_1440', 'list_1024'):
        a = PKT / f'K_{i}_{suffix}.png'
        b = PKT2 / f'K_{i}_{suffix}.png'
        if not a.exists() or not b.exists():
            continue
        out[f'A16_vs_A15packet_{i}_{suffix}'] = diff(a, b)

Path('/tmp/roi-a16-x/packet_diffs.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
print('=== K(A16) vs M(A7): which views actually differ ===')
for k, v in out.items():
    if not k.startswith('K_vs_M'):
        continue
    if v.get('diff_pixels') == 0:
        print(f'  {k[7:]:38s} IDENTICAL (0 px)')
    else:
        print(f'  {k[7:]:38s} {v["diff_pixels"]:6d} px  bbox={v["bbox"]} clusters={len(v["row_clusters"])}')
print()
print('=== A16 vs the A15 round packet (this round\'s visible delta) ===')
for k, v in out.items():
    if not k.startswith('A16_vs'):
        continue
    if v.get('diff_pixels') == 0:
        print(f'  {k[15:]:38s} IDENTICAL (0 px)')
    else:
        print(f'  {k[15:]:38s} {v["diff_pixels"]:6d} px  bbox={v["bbox"]} clusters={v["row_clusters"][:4]}')

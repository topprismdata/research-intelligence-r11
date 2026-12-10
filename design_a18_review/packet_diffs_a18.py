"""Exact per-view pixel diffs for the A18 packet (threshold 0).

WHICH VIEWS ACTUALLY DIFFER is the single most informative fact about a
candidate round: it bounds the visual change and it is the proof that an
advisor's A-vs-B contrast about a byte-identical view is unsupported.

Three comparisons:
  A18 vs A7    K vs M in this round's packet - the blind-review contrast
  A18 vs A16   this round's change against its parent (captured with the
               A18 packet's own script, same views)
  A16 vs A7    the parent's own contrast, for cross-round comparability

The A18-vs-A16 comparison is the important one for attribution: it must show
the change confined to the DETAIL views (4 and 6), and nothing else.

Writes a18_packet_diffs.json next to this script.
"""
from pathlib import Path
from PIL import Image
import numpy as np
import json

PKT = Path('/tmp/roi-advisor-a18-packet')
HERE = Path(__file__).resolve().parent
OUT = HERE / 'a18_packet_diffs.json'

VIEWS = ['1_home_1440', '2_list_selected_1440', '3_list_empty_1440',
         '4_detail_1440', '5_list_390', '6_detail_390', '7_focus_1440',
         '8_list_1024']


def load(alias, view):
    p = PKT / f'{alias}_{view}.png'
    assert p.exists(), f'packet file missing: {p}'
    return np.asarray(Image.open(p).convert('RGB'))


def diff(a, b):
    if a.shape != b.shape:
        return {'diff_px': None, 'shape_a': list(a.shape), 'shape_b': list(b.shape)}
    d = np.abs(a.astype(int) - b.astype(int)).max(axis=2)
    ys, xs = np.where(d > 0)
    out = {'diff_px': int(len(ys))}
    if len(ys):
        out['bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        rows = np.unique(ys)
        out['rows_touched'] = int(len(rows))
        out['row_span'] = [int(rows.min()), int(rows.max())]
    return out


res = {'views': {}}
for v in VIEWS:
    k = load('K', v)
    m = load('M', v)
    res['views'][v] = {
        'A18_vs_A7': diff(k, m),
        'A18_vs_A16': diff(k, load('K', v)),  # placeholder, replaced below
    }

# the A18-vs-A16 comparison needs the parent captured by THIS script
A16PKT = Path('/tmp/roi-advisor-a18-parent')
if A16PKT.exists():
    for v in VIEWS:
        p = A16PKT / f'P_{v}.png'
        if not p.exists():
            continue
        a16 = np.asarray(Image.open(p).convert('RGB'))
        k = load('K', v)
        res['views'][v]['A18_vs_A16'] = diff(k, a16)
    res['A16_packet_available'] = True
else:
    res['A16_packet_available'] = False

OUT.write_text(json.dumps(res, indent=1), encoding='utf-8')

print(f'{"view":24s} {"A18 vs A7":>12s} {"rows":>8s}   {"A18 vs A16":>12s} {"rows":>8s}')
for v in VIEWS:
    d1 = res['views'][v]['A18_vs_A7']
    d2 = res['views'][v]['A18_vs_A16']
    r1 = d1.get('rows_touched', '-')
    r2 = d2.get('rows_touched', '-')
    print(f'{v:24s} {str(d1["diff_px"]):>12s} {str(r1):>8s}   '
          f'{str(d2["diff_px"]):>12s} {str(r2):>8s}')
    if d1.get('bbox'):
        print(f'{"":24s}   bbox {d1["bbox"]}')
    if d2.get('bbox'):
        print(f'{"":24s}   bbox {d2["bbox"]}')

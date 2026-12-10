"""Cross-round packet comparison: A18's packet vs A16's packet.

WHY
---
The A18 round's central attribution claim is that its change touches the
detail view only. The A16 round's packet is an INDEPENDENT capture of the
parent candidate, made by a different round's script, so comparing the two
packets corroborates the attribution without reusing any measurement from
this round.

It also checks the protocol requirement that the reference file is THE SAME
file every round: the M images of the two packets must be byte-identical.

READING THE OUTPUT
-------------------
  A18 K vs A16 K   the candidate's own change, as captured by two different
                   rounds' scripts. Only the detail view may differ.
  A18 M vs A16 M   the reference file's captures across the two rounds. Any
                   non-zero value here would mean the reference changed, which
                   would break cross-round comparability.

Writes a18_cross_round_packet.json next to this script.
"""
from pathlib import Path
from PIL import Image
import numpy as np
import json

HERE = Path(__file__).resolve().parent
A18_PKT = HERE / 'packet'
A16_PKT = HERE.parent / 'design_a16_review' / 'packet'

VIEWS = ['1_home_1440', '2_list_selected_1440', '3_list_empty_1440',
         '4_detail_1440', '5_list_390', '6_detail_390', '7_focus_1440',
         '8_list_1024']


def diff(a, b):
    if a.shape != b.shape:
        return {'diff_px': None, 'shape_a': list(a.shape), 'shape_b': list(b.shape)}
    d = np.abs(a.astype(int) - b.astype(int)).max(axis=2)
    ys, xs = np.where(d > 0)
    out = {'diff_px': int(len(ys))}
    if len(ys):
        out['bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        out['rows_touched'] = int(len(np.unique(ys)))
    return out


res = {'views': {}}
for v in VIEWS:
    row = {}
    for alias in ('K', 'M'):
        pa = A18_PKT / f'{alias}_{v}.png'
        pb = A16_PKT / f'{alias}_{v}.png'
        assert pa.exists(), f'missing this round\'s packet file: {pa}'
        assert pb.exists(), f'missing the A16 round\'s packet file: {pb}'
        ia = np.asarray(Image.open(pa).convert('RGB'))
        ib = np.asarray(Image.open(pb).convert('RGB'))
        row[f'{alias}_A18_vs_A16'] = diff(ia, ib)
    res['views'][v] = row

changed = [v for v in VIEWS if res['views'][v]['K_A18_vs_A16']['diff_px']]
ref_changed = [v for v in VIEWS if res['views'][v]['M_A18_vs_A16']['diff_px']]
res['views_changed_in_candidate'] = changed
res['views_changed_in_reference'] = ref_changed
res['only_the_detail_view_changed'] = changed == ['4_detail_1440']
res['reference_unchanged_across_rounds'] = ref_changed == []
res['detail_view_diff_px'] = res['views']['4_detail_1440']['K_A18_vs_A16']['diff_px']

(HERE / 'a18_cross_round_packet.json').write_text(json.dumps(res, indent=1), encoding='utf-8')

print(f'{"view":24s} {"K(A18) vs K(A16)":>16s} {"M(A18) vs M(A16)":>16s}')
for v in VIEWS:
    k = res['views'][v]['K_A18_vs_A16']['diff_px']
    m = res['views'][v]['M_A18_vs_A16']['diff_px']
    print(f'{v:24s} {str(k):>16s} {str(m):>16s}')
print()
print('views changed in the candidate :', changed)
print('views changed in the reference :', ref_changed)
print('only the detail view changed   :', res['only_the_detail_view_changed'])
print('reference unchanged across rounds:', res['reference_unchanged_across_rounds'])
print('detail-view diff px            :', res['detail_view_diff_px'])

assert res['only_the_detail_view_changed'], \
    'the candidate differs from its parent in a view other than the detail view'
assert res['reference_unchanged_across_rounds'], \
    'the reference file\'s captures changed between rounds - comparability is broken'
print()
print('CROSS-ROUND PACKET CHECK: OK')

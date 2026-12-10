"""Aggregate 3 blind-advisor outputs and apply the frozen release gate.

Usage: python3 roi-a8-aggregate.py adv_r1.txt adv_r2.txt adv_r3.txt
Each file must contain one advisor's strict output block.

Gate (frozen, applied to K only): per-dimension average across advisors,
then K_MEAN >= 9.00 AND K_MIN >= 8.5 (equal weight, 5 dimensions).
M is calibration context only. Absolute scores are NOT comparable across rounds.
"""
import re
import sys
from pathlib import Path

DIMS = ['D1', 'D2', 'D3', 'D4', 'D5']


def parse(text):
    out = {}
    for cand in ('K', 'M'):
        m = re.search(rf'CANDIDATE {cand}\n(.*?)(?=CANDIDATE |\Z)', text, re.S)
        if not m:
            raise ValueError(f'missing CANDIDATE {cand} block')
        block = m.group(1)
        scores = {}
        for d in DIMS:
            dm = re.search(rf'^{d}:\s*([0-9]+(?:\.[0-9]+)?)', block, re.M)
            if not dm:
                raise ValueError(f'missing {d} score for {cand}')
            scores[d] = float(dm.group(1))
        out[cand] = scores
    return out


def fmt(v):
    return f'{v:.2f}'


def main():
    advisors = []
    for p in sys.argv[1:]:
        advisors.append((Path(p).name, parse(Path(p).read_text())))
    if not advisors:
        sys.exit('no advisor files given')

    print(f'advisors parsed: {[n for n, _ in advisors]}\n')
    header = 'advisor      ' + '  '.join(f'{d:>4}' for d in DIMS) + '   MEAN   MIN'
    for cand in ('K', 'M'):
        print(f'=== CANDIDATE {cand} ===')
        print(header)
        per_dim = {d: [] for d in DIMS}
        for name, scores in advisors:
            row = scores[cand]
            mean = sum(row[d] for d in DIMS) / 5
            mn = min(row[d] for d in DIMS)
            print(f'{name:<12}' + '  '.join(f'{row[d]:>4.1f}' for d in DIMS) + f'  {fmt(mean)}  {mn:.1f}')
            for d in DIMS:
                per_dim[d].append(row[d])
        avgs = {d: sum(per_dim[d]) / len(per_dim[d]) for d in DIMS}
        spread = {d: max(per_dim[d]) - min(per_dim[d]) for d in DIMS}
        print(f'{"AVG":<12}' + '  '.join(f'{avgs[d]:>4.2f}' for d in DIMS))
        print(f'{"spread":<12}' + '  '.join(f'{spread[d]:>4.1f}' for d in DIMS))
        gate_mean = sum(avgs.values()) / 5
        gate_min = min(avgs.values())
        verdict = 'PASS' if (gate_mean >= 9.00 and gate_min >= 8.5) else 'FAIL'
        print(f'{cand}_AGG_MEAN={fmt(gate_mean)}  {cand}_AGG_MIN={gate_min:.2f}  GATE={verdict} '
              f'(rule: mean>=9.00 AND min>=8.5)\n')
        if cand == 'K':
            print(f'>>> K (=A9) GATE: {verdict}  mean={fmt(gate_mean)} min={gate_min:.2f}')


if __name__ == '__main__':
    main()

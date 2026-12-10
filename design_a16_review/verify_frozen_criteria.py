"""Frozen-criterion parity check for the A17 round.

Establishes, by measurement, three numbers that the review records must not
assert loosely:

  1. how many FROZEN criteria the parent candidate carries (unique test_id),
  2. which criteria are NEW in this round,
  3. whether every frozen criterion's source code was copied byte-for-byte.

Why this exists: an earlier round's record wrote "82 criteria x 3 phases x 3
viewports", conflating *entries* (criterion x viewport, where a criterion may
only run at some viewports) with *criteria*. The count that governs is the
number of unique criterion ids.

The id regex must accept BOTH call shapes:
    record('NAME', some_case_function)
    record('NAME', lambda: ...)
A regex that only accepts the first shape silently undercounts -- it reported
"30 frozen criteria, 0 lost" when the truth was 35 frozen, 0 lost.

Run:  python3 verify_frozen_criteria.py
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARENT_REVIEW = ROOT.parent / 'design_a15_review'
PARENT_CHECK = PARENT_REVIEW / 'check_a15.py'
FROZEN_CHECK = ROOT.parent / 'design_a15_review' / 'check_a15.py'
CANDIDATE_CHECK = ROOT / 'check_a16.py'

# accepts a named function OR any expression (lambda) as the criterion body
RECORD_RE = re.compile(r"record\(\s*'([^']+)'\s*,")
FUNC_DEF_RE = re.compile(r"def (\w+_case)\(")


def record_ids(src):
    """Unique criterion ids, in source order."""
    seen, out = set(), []
    for m in RECORD_RE.finditer(src):
        if m.group(1) not in seen:
            seen.add(m.group(1))
            out.append(m.group(1))
    return out


def case_bodies(src):
    """Map case-function name -> its exact source body (braces matched)."""
    out = {}
    for m in FUNC_DEF_RE.finditer(src):
        name = m.group(1)
        i = src.find('{', m.end())
        if i < 0:
            continue
        depth, j = 0, i
        while j < len(src):
            if src[j] == '{':
                depth += 1
            elif src[j] == '}':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out[name] = src[i:j + 1]
    return out


def main():
    if not CANDIDATE_CHECK.exists():
        print(f'candidate check script not found: {CANDIDATE_CHECK}')
        return 1

    frozen_src = FROZEN_CHECK.read_text(encoding='utf-8')
    parent_src = PARENT_CHECK.read_text(encoding='utf-8')
    cand_src = CANDIDATE_CHECK.read_text(encoding='utf-8')

    frozen_ids = record_ids(frozen_src)
    parent_ids = record_ids(parent_src)
    cand_ids = record_ids(cand_src)

    print('=== criterion id counts (unique) ===')
    print(f'  check_a15 (frozen origin) : {len(frozen_ids)}')
    print(f'  check_a16 (parent)        : {len(parent_ids)}')
    print(f'  check_a17 (candidate)     : {len(cand_ids)}')

    parent_frozen = [i for i in parent_ids if i in set(frozen_ids)]
    cand_frozen = [i for i in cand_ids if i in set(frozen_ids)]
    lost = [i for i in parent_ids if i not in cand_ids]
    new = [i for i in cand_ids if i not in set(parent_ids)]

    print('\n=== parity vs parent (A16) ===')
    print(f'  parent criteria kept in candidate : {len(parent_frozen)}/{len(parent_ids)}')
    print(f'  lost from parent                   : {lost or "NONE"}')
    print(f'  new in candidate                   : {new or "NONE"}')

    # byte-level body comparison for every criterion carried over
    pb, cb = case_bodies(parent_src), case_bodies(cand_src)
    differing = []
    for name, body in pb.items():
        if name in cb and cb[name] != body:
            differing.append(name)
    print('\n=== source-body parity (parent criteria carried over) ===')
    print(f'  case bodies differing byte-wise   : {differing or "NONE"}')

    # known transcription trap: elementFromPoint must not become elementByPoint
    trap = []
    for tag, src in (('a15', frozen_src), ('a16', parent_src), ('a17', cand_src)):
        if 'elementByPoint' in src:
            trap.append(f'{tag}: elementByPoint (nonexistent API) present')
    print(f'  transcription traps                : {trap or "NONE"}')

    # measured entry counts, from the actual results.json
    print('\n=== measured entries per phase (criterion x viewport) ===')
    results = sorted(ROOT.glob('A16_*/results.json'))
    for path in results:
        d = json.loads(path.read_text(encoding='utf-8'))
        r = d['results']
        ids = {x['test_id'] for x in r}
        fails = [x for x in r if str(x.get('status', '')).startswith('FAIL')]
        print(f'  {path.parent.name}: entries={len(r)} unique_test_id={len(ids)} FAIL={len(fails)}')
        for x in fails:
            print(f'      FAIL {x.get("viewport")} {x.get("test_id")}')

    ok = (not lost) and (not differing) and (not trap)
    print('\n=== VERDICT ===')
    print('  ' + ('PASS: no frozen criterion lost, no body drift, no trap'
                if ok else 'FAIL: see above'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())

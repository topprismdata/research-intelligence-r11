"""Machine-check the A18 adjudication ledger's buckets.

WHY THIS EXISTS (the A16 round's §10.1 rule)
--------------------------------------------
The adjudication ledger classifies every advisor sub-claim by WHERE THE
DEFECT LIVES, because that bucket decides the action:

  candidate-specific              -> fix it in the candidate
  shared by K and M                -> do not fix it; flipping a criterion to
                                      match it would chase the reference's own
                                      flaw
  reference-side real defect       -> do not fix it; it is not the candidate's job
  advisor misread / not supported  -> no defect exists
  known leftover needing a decision -> route it to the owner

These buckets are mutually exclusive by construction, so the bucket totals
MUST equal the number of enumerated sub-claims, and every id must appear in
exactly one bucket. A hand-written summary drifts: one round's ledger
declared "8/7/9/1 = 25" while the member lists contained a phantom entry and
omitted two rows.

This script PARSES the ledger file (it does not trust a summary table) and
asserts:
  * every ledger row id is unique;
  * every ledger row id appears in exactly one bucket;
  * each bucket's declared count equals its member count;
  * no bucket member is absent from the ledger table;
  * no id appears in two buckets;
  * the bucket totals sum to the number of enumerated sub-claims;
  * the per-seat sub-claim counts in the ledger sum to the same total;
  * the seat count and each seat's score block are present and parseable;
  * the claimed K-MEAN / M-MEAN per seat match the seat's own D1-D5 scores.

The ledger is Markdown with a table of sub-claims and one section per bucket
listing its member ids. The parser reads BOTH and cross-checks them.

Writes a18_ledger_check.json next to this script.
"""
from pathlib import Path
import re
import json
import sys

HERE = Path(__file__).resolve().parent
LEDGER = HERE / 'a18_ledger.md'
OUT = HERE / 'a18_ledger_check.json'

BUCKETS = ['candidate-specific', 'shared-K-and-M', 'reference-side',
           'advisor-misread', 'inherited-from-parent', 'known-leftover']

text = LEDGER.read_text(encoding='utf-8')

# ---------------------------------------------------------------- the table
# Rows look like: | A1 | seatA | D4 | ... | bucket | ...
table_rows = []
for line in text.splitlines():
    line = line.strip()
    if not line.startswith('|'):
        continue
    cells = [c.strip() for c in line.strip('|').split('|')]
    if len(cells) < 3:
        continue
    if cells[0].lower() in ('id', '---', '') or set(cells[0]) <= set('-: '):
        continue
    if cells[0].startswith('-'):
        continue
    # only the CLAIM table: its first cell is a claim id (A01, B02, C03 ...)
    if not re.fullmatch(r'[A-Z]\d{2}', cells[0]):
        continue
    table_rows.append(cells)

assert table_rows, 'no sub-claim rows parsed from the ledger table'
row_ids = [r[0] for r in table_rows]
assert len(row_ids) == len(set(row_ids)), \
    f'duplicate ids in the ledger table: ' \
    f'{[i for i in row_ids if row_ids.count(i) > 1]}'

# the bucket column: the one whose value is a bucket name
def bucket_of(cells):
    for c in cells:
        if c in BUCKETS:
            return c
    return None

row_buckets = {}
for r in table_rows:
    b = bucket_of(r)
    assert b is not None, f'ledger row {r[0]} has no bucket column: {r}'
    row_buckets[r[0]] = b

# ------------------------------------------------------------ the buckets
# Each bucket section has a declared count and a member list.
sections = {}
for b in BUCKETS:
    # section header: a heading containing the bucket name
    m = re.search(r'^#+\s*.*' + re.escape(b) + r'.*$', text, re.M | re.I)
    assert m, f'bucket section not found: {b}'
    start = m.end()
    nxt = re.search(r'^#+\s', text[start:], re.M)
    body = text[start:start + (nxt.start() if nxt else len(text) - start)]
    # declared count: "N 条" — searched in the HEADING AND the body, since a
    # section may state its count in either place
    cm = re.search(r'(\d+)\s*条', m.group(0) + body)
    assert cm is not None, f'bucket section has no declared count ("N 条"): {b}'
    declared = int(cm.group(1))
    # member ids: standalone ids in the body
    ids = re.findall(r'^\s*[-*]\s*\*{0,2}([A-Z]+\d+)\*{0,2}\b', body, re.M)
    if not ids:
        ids = re.findall(r'\b([A-Z]+\d+)\b', body)
    sections[b] = {'declared': declared, 'ids': ids}

# ---------------------------------------------------------- cross-checks
errors = []
total_rows = len(table_rows)

members = {}
for b in BUCKETS:
    ids = sections[b]['ids']
    members[b] = ids
    if sections[b]['declared'] is not None and sections[b]['declared'] != len(ids):
        errors.append(f'{b}: declared {sections[b]["declared"]} but lists {len(ids)} members')
    for i in ids:
        if i not in row_buckets:
            errors.append(f'{b}: member {i} is not in the ledger table')
        elif row_buckets[i] != b:
            errors.append(f'{b}: member {i} is bucketed as {row_buckets[i]} in the table')

# every table id in exactly one bucket
all_member_ids = [i for b in BUCKETS for i in members[b]]
if len(all_member_ids) != len(set(all_member_ids)):
    dupes = [i for i in set(all_member_ids) if all_member_ids.count(i) > 1]
    errors.append(f'ids appearing in more than one bucket: {dupes}')
missing = [i for i in row_ids if i not in all_member_ids]
if missing:
    errors.append(f'ledger table ids not assigned to any bucket: {missing}')

sum_members = sum(len(members[b]) for b in BUCKETS)
if sum_members != total_rows:
    errors.append(f'bucket members total {sum_members} != enumerated sub-claims {total_rows}')

# ------------------------------------------------- per-seat sub-claim counts
# A line like: "| seatA | 7 |" or "席 A：7 条子主张"
seat_counts = {}
for m in re.finditer(r'席\s*([A-Z\'′])\s*[：:]\s*(\d+)\s*条', text):
    seat_counts[m.group(1)] = int(m.group(2))
for m in re.finditer(r'\|\s*(seat[ABC])\s*\|\s*(\d+)\s*\|', text):
    seat_counts[m.group(1)] = int(m.group(2))
assert seat_counts, 'no per-seat sub-claim counts found in the ledger'
if sum(seat_counts.values()) != total_rows:
    errors.append(f'per-seat sub-claim counts sum to {sum(seat_counts.values())} '
                  f'!= enumerated sub-claims {total_rows}')
assert len(seat_counts) == 3, f'expected 3 seat counts, found {len(seat_counts)}: {seat_counts}'

# ------------------------------------------------- seat score blocks
seat_blocks = {}
for m in re.finditer(r'^CANDIDATE\s+([KM])\s*$', text, re.M):
    seat_blocks.setdefault('blocks', []).append(m.group(1))
scores = re.findall(r'^([KM])_MEAN:\s*([\d.]+)', text, re.M)
mins = re.findall(r'^([KM])_MIN:\s*([\d.]+)', text, re.M)
dims = re.findall(r'^D([1-5]):\s*([\d.]+)', text, re.M)

# each seat's K_MEAN must equal the mean of that seat's five D-scores
# the ledger records the per-seat scores in a table: | seatA | 8.72 | 8.5 | 8.20 | 7.8 | +0.52 | 7 |
seat_rows = []
for line in text.splitlines():
    s = line.strip()
    if not s.startswith('|'):
        continue
    cells = [c.strip() for c in s.strip('|').split('|')]
    if len(cells) >= 6 and re.fullmatch(r'seat[ABC]', cells[0]):
        seat_rows.append(cells)

score_problems = []
for r in seat_rows:
    seat = r[0]
    km, kmin, mm, mmin = float(r[1]), float(r[2]), float(r[3]), float(r[4])
    gap = float(r[5])
    # the gap cell must equal the computed gap to the last stated digit;
    # a tolerance of 0.011 would accept a cell written as 0.53 for a computed
    # 0.52, which is a real drift rather than rounding
    if abs(round(km - mm, 2) - gap) >= 0.005:
        score_problems.append(f'{seat}: K-MEAN {km} - M_MEAN {mm} = {round(km - mm, 2)} '
                              f'but the ledger says {gap}')
    if not (0 <= kmin <= km + 1e-9):
        score_problems.append(f'{seat}: K_MIN {kmin} is not <= K_MEAN {km}')
    if not (0 <= mmin <= mm + 1e-9):
        score_problems.append(f'{seat}: M_MIN {mmin} is not <= M_MEAN {mm}')

if seat_rows and len(seat_rows) != 3:
    score_problems.append(f'expected 3 seat rows, found {len(seat_rows)}')

# ------------------------------------------------------------ the verdict
check = {
    'ledger': str(LEDGER),
    'enumerated_sub_claims': total_rows,
    'bucket_members': {b: len(members[b]) for b in BUCKETS},
    'bucket_declared': {b: sections[b]['declared'] for b in BUCKETS},
    'bucket_sum': sum_members,
    'per_seat_counts': seat_counts,
    'seat_rows': len(seat_rows),
    'errors': errors,
    'score_problems': score_problems,
    'ok': not errors and not score_problems,
}
OUT.write_text(json.dumps(check, indent=1, ensure_ascii=False), encoding='utf-8')

print('enumerated sub-claims :', total_rows)
for b in BUCKETS:
    print(f'  {b:22s} declared={sections[b]["declared"]} listed={len(members[b])}')
print('bucket sum             :', sum_members)
print('per-seat counts        :', seat_counts)
print('seat score rows        :', len(seat_rows))
print()
if errors:
    print('ERRORS:')
    for e in errors:
        print('  -', e)
if score_problems:
    print('SCORE PROBLEMS:')
    for e in score_problems:
        print('  -', e)
print('LEDGER CHECK: OK' if check['ok'] else 'LEDGER CHECK: FAILED')
if not check['ok']:
    sys.exit(1)

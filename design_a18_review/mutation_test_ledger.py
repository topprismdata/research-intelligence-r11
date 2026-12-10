"""Mutation-test the A18 ledger checker.

A gate that has never failed is not a gate. Each mutation corrupts a COPY of
the ledger in one specific way and asserts that check_ledger_a18.py REJECTS
it. A mutation that the checker accepts is a hole in the checker, and the
test fails.

DISCIPLINE
----------
* Every mutation works on a COPY of the ledger in a scratch directory; the
  archived ledger is never modified.
* Every mutation must be REJECTED BY ITS OWN CHECK, not merely by an
  unrelated one. The runner asserts that the checker exits non-zero AND that
  the reported error mentions the thing that was broken.
* A mutation whose regex does not match the file is a NO-OP and would fake a
  pass, so every mutation asserts that its pattern matched exactly once
  before the mutated copy is used.
* Restoration is byte-exact: the copy is recreated from the archived file for
  every mutation, so no mutation can inherit a previous one's damage.

Writes a18_ledger_mutation.json next to this script.
"""
from pathlib import Path
import re
import shutil
import subprocess
import json
import sys
import hashlib

HERE = Path(__file__).resolve().parent
LEDGER = HERE / 'a18_ledger.md'
CHECK = HERE / 'check_ledger_a18.py'
SCRATCH = Path('/tmp/roi-a18-ledger-mut')
OUT = HERE / 'a18_ledger_mutation.json'

ARCHIVED = LEDGER.read_bytes()
ARCHIVED_SHA = hashlib.sha256(ARCHIVED).hexdigest()

# (name, pattern, replacement, expected substring in the checker's error)
MUTATIONS = [
    # the claim table's bucket column is flipped for one row
    ('wrong_bucket_one_row',
     r'\| A13 \| A \| D5·M \| 无标签的移动卡片使日期与资格难以区分 \| 同 A03 的缺陷（M tds=0） \| reference-side \|',
     '| A13 | A | D5·M | 无标签的移动卡片使日期与资格难以区分 | 同 A03 的缺陷（M tds=0） | advisor-misread |',
     'A13'),
    # a claim row is deleted entirely
    ('claim_row_deleted',
     r'\| C08 \| C \| D5·M \| 排序 select 紧贴视口边缘 \| M@390 该 select 右缘距视口右缘 63px ⇒ 不「紧贴」 \| advisor-misread \|\n',
     '',
     'C08'),
    # a claim row's id is duplicated
    ('duplicate_claim_id',
     r'\| C08 \| C \| D5·M \|',
     '| A16 | C | D5·M |',
     'duplicate'),
    # a bucket's declared count no longer matches its member list
    ('bucket_count_wrong',
     r'### 桶 C：reference-side（参考件一侧的真实缺陷，不修）— 17 条子主张',
     '### 桶 C：reference-side（参考件一侧的真实缺陷，不修）— 18 条子主张',
     'declared'),
    # a bucket member that is not in the claim table
    ('phantom_bucket_member',
     r'- C07\n',
     '- C07\n- Z99\n',
     'Z99'),
    # a claim row assigned to two buckets
    ('claim_in_two_buckets',
     r'- B12\n',
     '- B12\n- A12\n',
     'more than one bucket'),
    # the per-seat counts no longer sum to the enumerated total
    ('seat_count_sum_wrong',
     '席 A：16 条子主张 · 席 B：16 条子主张 · 席 C：8 条子主张',
     '席 A：16 条子主张 · 席 B：16 条子主张 · 席 C：9 条子主张',
     'sum to'),
    # a seat's K-MEAN gap no longer equals K_MEAN - M_MEAN
    ('seat_gap_wrong',
     r'\| seatA \| 8\.94 \| 8\.7 \| 8\.42 \| 8\.1 \| \+0\.52 \| 16 \|',
     '| seatA | 8.94 | 8.7 | 8.42 | 8.1 | +0.99 | 16 |',
     'but the ledger says'),
    # a seat's K_MIN is above its K_MEAN
    ('seat_min_above_mean',
     r'\| seatA \| 8\.94 \| 8\.7 \| 8\.42 \| 8\.1 \| \+0\.52 \| 16 \|',
     '| seatA | 8.94 | 9.9 | 8.42 | 8.1 | +0.52 | 16 |',
     'K_MIN'),
    # a seat row is removed (only two seats)
    ('seat_row_removed',
     r'\| seatC \| 8\.50 \| 8\.3 \| 8\.30 \| 8\.1 \| \+0\.20 \| 8 \|\n',
     '',
     '3 seat rows'),
    # a claim row's bucket cell is emptied
    ('empty_bucket_cell',
     r'\| A01 \| A \| D1·M \| 1440 列表溢出视口，底行被切，真实性脚注被挤出屏外 \| M bodyOverflow=118px、footerInViewport=False；K 为 0px/True \| reference-side \|',
     '| A01 | A | D1·M | 1440 列表溢出视口，底行被切，真实性脚注被挤出屏外 | M bodyOverflow=118px、footerInViewport=False；K 为 0px/True |  |',
     'no bucket column'),
]

SCRATCH.mkdir(parents=True, exist_ok=True)
results = []
all_caught = True

for name, pattern, repl, expect in MUTATIONS:
    text = ARCHIVED.decode('utf-8')
    hits = re.findall(pattern, text, re.M)
    assert len(hits) == 1, f'{name}: pattern matched {len(hits)} times, expected 1'
    mutated = re.sub(pattern, repl, text, count=1, flags=re.M)
    assert mutated != text, f'{name}: the mutation changed nothing'
    work = SCRATCH / name
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    (work / 'a18_ledger.md').write_text(mutated, encoding='utf-8')
    shutil.copyfile(CHECK, work / 'check_ledger_a18.py')
    r = subprocess.run([sys.executable, str(work / 'check_ledger_a18.py')],
                       capture_output=True, text=True, cwd=str(work), timeout=120)
    caught = r.returncode != 0
    mentions = expect.lower() in (r.stdout + r.stderr).lower()
    ok = caught and mentions
    all_caught &= ok
    results.append({'mutation': name, 'caught': caught,
                    'error_mentions_the_broken_thing': mentions,
                    'exit_code': r.returncode, 'expected_substring': expect})
    print(f'{name:28s} caught={caught} mentions={mentions} '
          f'exit={r.returncode}', flush=True)
    if not ok:
        print('  --- checker output ---')
        print((r.stdout + r.stderr)[-1200:])

# the archived ledger must still verify (the mutations ran on copies only)
r = subprocess.run([sys.executable, str(CHECK)], capture_output=True, text=True,
                   cwd=str(HERE), timeout=120)
control_ok = r.returncode == 0
all_caught &= control_ok
results.append({'mutation': 'CONTROL (archived ledger unchanged)', 'caught': control_ok,
                'error_mentions_the_broken_thing': True, 'exit_code': r.returncode})
print(f'{"CONTROL":28s} caught={control_ok} exit={r.returncode}')

# and the archived ledger's bytes must be untouched
after_sha = hashlib.sha256(LEDGER.read_bytes()).hexdigest()
untouched = after_sha == ARCHIVED_SHA
print(f'archived ledger sha unchanged: {untouched} ({ARCHIVED_SHA[:16]})')
all_caught &= untouched

OUT.write_text(json.dumps({'total_mutations': len(MUTATIONS),
                            'all_caught': all_caught,
                            'archived_sha256': ARCHIVED_SHA,
                            'results': results}, indent=1, ensure_ascii=False),
               encoding='utf-8')
print()
print('ALL MUTATIONS CAUGHT' if all_caught else 'A MUTATION WAS NOT CAUGHT')
assert all_caught, 'the ledger checker let a corruption through'

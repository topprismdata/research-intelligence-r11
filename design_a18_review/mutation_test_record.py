"""Mutation-test the A18 record cross-check.

Same discipline as the ledger mutation test: every mutation corrupts a COPY
of a record, the checker must REJECT it, and the rejection must be caused by
the check that covers that corruption (the runner asserts the error mentions
the broken thing).

A pattern that does not match is a NO-OP that would fake a pass, so every
mutation asserts its pattern matched exactly once.

Runs on copies in a scratch directory; the archived records are never
modified, and their digests are re-verified afterwards.

Writes a18_record_mutation.json next to this script.
"""
from pathlib import Path
import os
import re
import shutil
import subprocess
import json
import sys
import hashlib

HERE = Path(__file__).resolve().parent
SCRATCH = Path('/tmp/roi-a18-record-mut')
OUT = HERE / 'a18_record_mutation.json'

REVIEW = HERE / 'Review.md'
LEDGER = HERE / 'a18_ledger.md'
CHECK = HERE / 'check_record_a18.py'
# artifacts the checker reads must be present next to the copies:
# every JSON artifact, the candidate HTML, the three archived seat files,
# the packet directory (with its manifest), the three phase directories and
# the parent/reference HTML copies. The checker's package-completeness
# assertions (§11) read all of these, so a copy missing them would fail for
# the wrong reason and every mutation would "pass" spuriously.
ARTIFACTS = [p for p in HERE.iterdir()
              if (p.suffix == '.json' and p.name != 'a18_record_mutation.json')
              or p.name in ('A18.html', 'adv_a18_a.txt', 'adv_a18_b.txt',
                            'adv_a18_c.txt', 'A7_baseline.html', 'A16_parent.html',
                            'records_digest_a18.py')]
ARTIFACT_DIRS = ['packet', 'A18_A7_CONTROL', 'A18_RED_A16', 'A18_GREEN_A18']
ARCHIVED = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
            (REVIEW, LEDGER)}

# (name, which record, pattern, replacement, expected substring)
MUTATIONS = [
    ('review_wrong_a18_sha', 'review',
     r'`9357eb42981a6e0eeeb2cecafed305f7831278097bb425bd458158a4772d7974`',
     '`9357eb42981a6e0eeeb2cecafed305f7831278097bb425bd458158a4772d7975`',
     'A18 sha256'),
    ('review_wrong_phase_count', 'review',
     r'\| \*\*89/89\*\* \| 0 \| 无 \|',
     '| **88/89** | 0 | 无 |',
     'GREEN_A18'),
    ('review_wrong_red_count', 'review',
     r'\*\*85/89\*\*',
     '**84/89**',
     'RED_A16'),
    ('review_wrong_control_count', 'review',
     r'\| \*\*49/89\*\* \| 40 \|',
     '| **50/89** | 40 |',
     'A7_CONTROL'),
    ('review_wrong_view4_diff', 'review',
     r'327 056 px，bbox',
     '327 057 px，bbox',
     'view-4 diff'),
    ('review_wrong_identity_count', 'review',
     r'\*\*146 609 px\*\*',
     '**146 608 px**',
     '146 609'),
    ('review_wrong_subclaim_total', 'review',
     r'40 条子主张分\*\*六\*\*桶',
     '41 条子主张分**六**桶',
     'sub-claims'),
    ('review_wrong_mutation_count', 'review',
     r'\*\*11/11 全部被抓住\*\*',
     '**12/12 全部被抓住**',
     'mutation-test result'),
    ('review_wrong_seat_mean', 'review',
     r'\| \*\*均值\*\* \| \*\*8\.57\*\* \|',
     '| **均值** | **8.58** |',
     'K mean'),
    ('review_wrong_band', 'review',
     r'\| \*\*A18 候选\*\* \| 97 \| \*\*17\*\* \|',
     '| **A18 候选** | 96 | **17** |',
     'band/slack'),
    ('ledger_wrong_seat_mean', 'ledger',
     r'\| seatA \| 8\.94 \| 8\.7 \| 8\.42 \| 8\.1 \| \+0\.52 \| 16 \|',
     '| seatA | 8.94 | 8.7 | 8.42 | 8.1 | +0.53 | 16 |',
     'K_MEAN'),
    ('ledger_wrong_bucket_count', 'ledger',
     r'reference-side（参考件一侧的真实缺陷，不修）— 17 条子主张',
     'reference-side（参考件一侧的真实缺陷，不修）— 16 条子主张',
     'declared'),
    ('ledger_wrong_seat_count', 'ledger',
     r'席 A：16 条子主张 · 席 B：16 条子主张 · 席 C：8 条子主张',
     '席 A：15 条子主张 · 席 B：16 条子主张 · 席 C：8 条子主张',
     'prose'),
]

SCRATCH.mkdir(parents=True, exist_ok=True)
results = []
all_caught = True

for name, target, pattern, repl, expect in MUTATIONS:
    src = REVIEW if target == 'review' else LEDGER
    text = src.read_text(encoding='utf-8')
    hits = re.findall(pattern, text, re.M)
    assert len(hits) == 1, f'{name}: pattern matched {len(hits)} times, expected 1'
    mutated = re.sub(pattern, repl, text, count=1, flags=re.M)
    assert mutated != text, f'{name}: the mutation changed nothing'

    work = SCRATCH / name
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    for p in ARTIFACTS:
        shutil.copyfile(p, work / p.name)
    for d in ARTIFACT_DIRS:
        shutil.copytree(HERE / d, work / d)
    shutil.copyfile(CHECK, work / 'check_record_a18.py')
    (work / 'Review.md').write_text(
        (mutated if target == 'review' else REVIEW.read_text(encoding='utf-8')),
        encoding='utf-8')
    (work / 'a18_ledger.md').write_text(
        (mutated if target == 'ledger' else LEDGER.read_text(encoding='utf-8')),
        encoding='utf-8')

    env = dict(os.environ)
    env['ROI_A16_HTML'] = str(HERE.parent / 'design_a16_review' / 'A16.html')
    env['ROI_REF_DIR'] = str(HERE.parent / 'design_a16_review')
    r = subprocess.run([sys.executable, str(work / 'check_record_a18.py')],
                       capture_output=True, text=True, cwd=str(work), timeout=120,
                       env=env)
    caught = r.returncode != 0
    mentions = expect.lower() in (r.stdout + r.stderr).lower()
    ok = caught and mentions
    all_caught &= ok
    results.append({'mutation': name, 'caught': caught,
                    'error_mentions_the_broken_thing': mentions,
                    'exit_code': r.returncode, 'expected_substring': expect})
    print(f'{name:32s} caught={caught} mentions={mentions} exit={r.returncode}', flush=True)
    if not ok:
        print('  --- checker output ---')
        print((r.stdout + r.stderr)[-1000:])

# ------------------------------------------------------------------
# ARTIFACT-LEVEL mutations: the §11 package-completeness assertions
# (packet present + digests match, the three phases' raw results present and
# consistent, the parent/reference copies byte-identical) must themselves be
# non-vacuous. These mutate a COPY of an artifact and require the checker to
# reject it.
# ------------------------------------------------------------------
ARTIFACT_MUTATIONS = [
    ('packet_png_deleted', 'delete', 'packet/K_1_home_1440.png',
     'packet manifest'),
    ('packet_manifest_digest_corrupted', 'digest', 'packet/packet_manifest.sha256',
     'does not match its manifest digest'),
    ('phase_results_fail_ids', 'status', 'A18_RED_A16/results.json',
     'passing records'),
    # a STATUS SWAP: one FAIL becomes PASS and one PASS becomes FAIL, so the
    # pass count AND the failing set are both unchanged. Only the per-record
    # status digest can see it - this mutation proves that check is real.
    ('phase_results_status_swap', 'swap', 'A18_RED_A16/results.json',
     'per-record status digest'),
    ('parent_html_altered', 'bytes', 'A16_parent.html',
     'not byte-identical to the repository original'),
    ('reference_html_altered', 'bytes', 'A7_baseline.html',
     'not byte-identical to the repository original'),
]

for name, kind, rel, expect in ARTIFACT_MUTATIONS:
    work = SCRATCH / name
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    for p in ARTIFACTS:
        shutil.copyfile(p, work / p.name)
    for d in ARTIFACT_DIRS:
        shutil.copytree(HERE / d, work / d)
    shutil.copyfile(CHECK, work / 'check_record_a18.py')
    (work / 'Review.md').write_text(REVIEW.read_text(encoding='utf-8'), encoding='utf-8')
    (work / 'a18_ledger.md').write_text(LEDGER.read_text(encoding='utf-8'), encoding='utf-8')

    target = work / rel
    if kind == 'delete':
        target.unlink()
    elif kind == 'digest':
        lines = target.read_text(encoding='utf-8').splitlines()
        out = []
        for ln in lines:
            if ln.strip().endswith('K_1_home_1440.png'):
                d0, n0 = ln.split(None, 1)
                ln = '0' * 64 + '  ' + n0
            out.append(ln)
        target.write_text('\n'.join(out) + '\n', encoding='utf-8')
    elif kind == 'status':
        raw = json.loads(target.read_text(encoding='utf-8'))
        for rec in raw['results']:
            if rec['test_id'] == 'A18_detail_leftover_reads_as_page':
                rec['status'] = 'PASS_REPORTED'
                break
        target.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding='utf-8')
    elif kind == 'swap':
        # one FAIL -> PASS and one PASS -> FAIL: the pass count and the
        # failing set both stay the same, so ONLY the per-record status
        # digest can detect this
        raw = json.loads(target.read_text(encoding='utf-8'))
        flipped_fail = False
        flipped_pass = False
        for rec in raw['results']:
            if not flipped_fail and str(rec['status']).startswith('FAIL'):
                rec['status'] = 'PASS_REPORTED'
                flipped_fail = True
            elif not flipped_pass and str(rec['status']).startswith('PASS'):
                rec['status'] = 'FAIL_REPORTED'
                flipped_pass = True
            if flipped_fail and flipped_pass:
                break
        assert flipped_fail and flipped_pass, 'the swap mutation changed nothing'
        target.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding='utf-8')
    elif kind == 'bytes':
        b = bytearray(target.read_bytes())
        b[-1] = (b[-1] + 1) % 256
        target.write_bytes(bytes(b))

    env = dict(os.environ)
    env['ROI_A16_HTML'] = str(HERE.parent / 'design_a16_review' / 'A16.html')
    env['ROI_REF_DIR'] = str(HERE.parent / 'design_a16_review')
    r = subprocess.run([sys.executable, str(work / 'check_record_a18.py')],
                       capture_output=True, text=True, cwd=str(work), timeout=120,
                       env=env)
    caught = r.returncode != 0
    mentions = expect.lower() in (r.stdout + r.stderr).lower()
    ok = caught and mentions
    all_caught &= ok
    results.append({'mutation': name, 'kind': 'artifact', 'caught': caught,
                    'error_mentions_the_broken_thing': mentions,
                    'exit_code': r.returncode, 'expected_substring': expect})
    print(f'{name:38s} caught={caught} mentions={mentions} exit={r.returncode}', flush=True)
    if not ok:
        print('  --- checker output ---')
        print((r.stdout + r.stderr)[-1200:])

# control: the archived records must still verify
r = subprocess.run([sys.executable, str(CHECK)], capture_output=True, text=True,
                   cwd=str(HERE), timeout=120)
control_ok = r.returncode == 0
all_caught &= control_ok
results.append({'mutation': 'CONTROL (archived records unchanged)', 'caught': control_ok,
                'error_mentions_the_broken_thing': True, 'exit_code': r.returncode})
print(f'{"CONTROL":32s} caught={control_ok} exit={r.returncode}')

# the archived records' bytes must be untouched
untouched = all(hashlib.sha256(p.read_bytes()).hexdigest() == h
                for p, h in ((REVIEW, ARCHIVED['Review.md']),
                             (LEDGER, ARCHIVED['a18_ledger.md'])))
print(f'archived record bytes unchanged: {untouched}')
all_caught &= untouched

OUT.write_text(json.dumps({'total_mutations': len(MUTATIONS) + len(ARTIFACT_MUTATIONS),
                            'all_caught': all_caught,
                            'results': results}, indent=1, ensure_ascii=False),
               encoding='utf-8')
print()
print('ALL MUTATIONS CAUGHT' if all_caught else 'A MUTATION WAS NOT CAUGHT')
assert all_caught, 'the record checker let a corruption through'

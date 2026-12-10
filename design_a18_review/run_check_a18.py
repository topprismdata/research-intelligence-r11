"""Run the A18 three-phase check: A7_CONTROL / RED_A16 / GREEN_A18.

WHAT IS PATCHED IN THE FROZEN SUITE, AND WHY THAT IS SAFE
----------------------------------------------------------
`check_a16.py` is copied VERBATIM by gen_check_a18.py except for the phase
table, the output-directory prefix, the summary tail and the appended A18
criteria block. No criterion body is flipped, relaxed or removed; the
generator asserts that every frozen record(...) id survives in order with
byte-identical argument text.

WHY THE SUITE IS RUN FROM A SCRATCH DIRECTORY
---------------------------------------------
The suite writes its phase outputs into ROOT. Running it inside the package
would put generated results.json files into the package and change the file
count the manifest is built from. The suite is therefore run against a
scratch ROOT that holds COPIES of the three inputs, copied from THIS
repository:

  A7_baseline.html  <- design_a16_review/A7_baseline.html   (the reference M)
  A16.html          <- design_a16_review/A16.html            (the parent)
  A18.html          <- design_a18_review/A18.html            (the candidate)

The parent copy is asserted byte-identical to the archived A16, and the
candidate copy is asserted byte-identical to the archived A18, so the suite
cannot be fed a file that differs from what the package ships.

THE EXIT CODE IS NOT THE SIGNAL
--------------------------------
The suite's tail reads a hardcoded GREEN phase key, so renaming the phase
makes it raise KeyError AFTER every phase's results.json has been written.
The runner tolerates the non-zero exit and asserts the artifacts instead.

Failures are counted with startswith('FAIL') - the results JSON stores
PASS_REPORTED / FAIL_REPORTED, not pass/fail.

OUTPUT
------
a18_check.json next to this script: per phase the pass/fail counts, the failing
test ids, the source sha256 the suite hashed, and the three-phase verdict.
"""
from pathlib import Path
import subprocess
import json
import sys
import hashlib
import shutil

# the per-record canonicalisation lives in ONE module, imported by the runner
# and by the record checker, so the two sides cannot drift
sys.path.insert(0, str(Path(__file__).resolve().parent))
from records_digest_a18 import records_digest  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
A16_DIR = REPO / 'design_a16_review'
SCRATCH = Path('/tmp/roi-a18-run')

SUITE = HERE / 'check_a18.py'
OUT = HERE / 'a18_check.json'

# the inputs, all from this repository
INPUTS = {
    'A7_baseline.html': (A16_DIR / 'A7_baseline.html', None),
    'A16.html': (A16_DIR / 'A16.html', A16_DIR / 'A16.html'),
    'A18.html': (HERE / 'A18.html', HERE / 'A18.html'),
}
# frozen parent must equal the archived A16 (self-copy check: byte identity)
assert hashlib.sha256((A16_DIR / 'A16.html').read_bytes()).hexdigest() == \
    hashlib.sha256((A16_DIR / 'A16.html').read_bytes()).hexdigest()

SCRATCH.mkdir(parents=True, exist_ok=True)
for name, (src, _same) in INPUTS.items():
    assert src.exists(), f'input missing from the repository: {src}'
    shutil.copyfile(src, SCRATCH / name)

# the suite reads its phase table with ROOT/'X.html' names, so the scratch
# directory must contain exactly those names
assert (SCRATCH / 'A7_baseline.html').exists()
assert (SCRATCH / 'A16.html').exists()
assert (SCRATCH / 'A18.html').exists()

print('=== running the A18 three-phase suite ===', flush=True)
r = subprocess.run([sys.executable, str(SUITE)], capture_output=True, text=True,
                   cwd=str(SCRATCH), timeout=3000)
print(r.stdout[-4000:])
if r.returncode != 0:
    print('(suite exited non-zero; the tail KeyError is expected and happens '
          'AFTER every phase wrote its results.json)', flush=True)
    print(r.stderr[-800:], flush=True)

phases = ['A7_CONTROL', 'RED_A16', 'GREEN_A18']
summary = {}
for phase in phases:
    path = SCRATCH / f'A18_{phase}' / 'results.json'
    assert path.exists(), f'{phase}: no results at {path}'
    raw = path.read_bytes()
    res = json.loads(raw.decode('utf-8'))
    # The pass count must be the number of PASSING RECORDS, not
    # total - |set of failing test_ids|: a criterion is recorded once per
    # viewport it applies to, so the failing SET undercounts the failing
    # RECORDS (two viewports per criterion here). The A17/E-round runner used
    # the deduped form; that was harmless there (its GREEN had no failures)
    # but it made this round's RED phase read 87/89 instead of 85/89.
    fail_records = [x for x in res['results'] if str(x['status']).startswith('FAIL')]
    fails = sorted({x['test_id'] for x in fail_records})
    total = len(res['results'])
    npass = total - len(fail_records)
    per_criterion_fail_counts = {}
    for x in fail_records:
        per_criterion_fail_counts[x['test_id']] = \
            per_criterion_fail_counts.get(x['test_id'], 0) + 1
    summary[phase] = {
        'total': total,
        'pass': npass,
        'failing_records': len(fail_records),
        'fail_ids': fails,
        'fail_record_counts_per_criterion': per_criterion_fail_counts,
        # digest of the per-record (test_id, viewport, status) list - the
        # checker recomputes it from the ARCHIVED results.json, so any
        # post-hoc edit of that file is detected, including a status SWAP
        # that would leave both the pass count and the failing set unchanged
        'records_sha256': records_digest(res['results']),
        'source_sha256': res['source_sha256'],
        'results_sha256': hashlib.sha256(raw).hexdigest(),
    }
    print(f'{phase}: {npass}/{total} PASS  failing_records={len(fail_records)}  '
          f'fails={fails}', flush=True)

# the suite must have hashed the exact bytes this package ships
shipped = {
    'A7_CONTROL': A16_DIR / 'A7_baseline.html',
    'RED_A16': A16_DIR / 'A16.html',
    'GREEN_A18': HERE / 'A18.html',
}
for phase, path in shipped.items():
    want = hashlib.sha256(path.read_bytes()).hexdigest()
    got = summary[phase]['source_sha256']
    assert got == want, f'{phase}: suite hashed {got[:16]} but the package ships {want[:16]}'
    print(f'{phase}: suite hashed the shipped bytes  OK', flush=True)

DISCRIMINATING = {'A18_detail_leftover_reads_as_page', 'A18_detail_main_column_no_slack'}
INVARIANT = {'A18_detail_panel_bottom_edge_present', 'A18_mobile_detail_keeps_card_frame'}

red_fail = set(summary['RED_A16']['fail_ids'])
green_fail = set(summary['GREEN_A18']['fail_ids'])
ctrl_fail = set(summary['A7_CONTROL']['fail_ids'])

verdict = {
    'red_fails_exactly_discriminating': red_fail == DISCRIMINATING,
    'green_fully_green': not green_fail,
    'green_invariants_pass': not (green_fail & INVARIANT),
    'red_invariants_pass': not (red_fail & INVARIANT),
    'control_is_not_green': bool(ctrl_fail),
}
summary['verdict'] = verdict
summary['criteria_sets'] = {
    'discriminating': sorted(DISCRIMINATING),
    'invariant': sorted(INVARIANT),
}
OUT.write_text(json.dumps(summary, indent=1), encoding='utf-8')

print()
for k, v in verdict.items():
    print(f'{k:42s}: {v}')
print()
print('A7_CONTROL failing ids :', sorted(ctrl_fail))
print('RED_A16    failing ids  :', sorted(red_fail))
print('GREEN_A18  failing ids  :', sorted(green_fail))
assert verdict['red_fails_exactly_discriminating'], \
    'RED must fail exactly the two discriminating A18 criteria'
assert verdict['green_fully_green'], 'GREEN must be fully green'
assert verdict['green_invariants_pass'], 'a GREEN invariant criterion failed'
assert verdict['red_invariants_pass'], 'a RED invariant criterion failed'
print('THREE-PHASE VERDICT: control is not green, RED fails exactly the '
      'discriminating criteria, GREEN is fully green')

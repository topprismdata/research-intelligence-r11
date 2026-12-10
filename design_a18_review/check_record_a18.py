"""Cross-check the A18 records' SELF-DESCRIBED numbers against the artifacts.

WHY
---
A record that states numbers the artifacts do not support is a false record,
no matter how green the suite is. This script extracts the numbers the
records assert about themselves and compares them with the machine artifacts
in this package. It is the A17 "record self-description must be machine
checkable" rule applied to the A18 round.

WHAT IT CHECKS
--------------
For Review.md and a18_ledger.md, each of these claims is located by its own
context (never by a bare number pattern), and the number is compared with the
artifact that must support it:

  1. Review.md: the A16 sha256 and the A18 sha256 == the files on disk.
  2. Review.md: the three-phase counts == a18_check.json.
  3. Review.md: the pixel-identity counts (0/0/0/146609) == a18_identity.json.
  4. Review.md: the per-view diff counts == a18_packet_diffs.json.
  5. Review.md + a18_ledger.md: the ledger's totals == a18_ledger_check.json.
  6. Review.md + a18_ledger.md: the seat scores == the archived seat files.
  7. Review.md: the mutation-test result == a18_ledger_mutation.json.
  8. a18_ledger.md: the per-bucket counts == the bucket member lists.
  9. Review.md: the band/slack table == a18_geometry.json.
 10. Review.md: the "40 sub-claims / six buckets" statement == the ledger.

A claim is checked by EXTRACTING its number and comparing with the artifact
value - never by asking "is this number one of the known values?", because
that form cannot see a number that belongs to no known set.

Writes a18_record_check.json next to this script.
"""
from pathlib import Path
import json
import os
import re
import hashlib
import sys

# the same canonicalisation the runner used - ONE module, so the two sides
# cannot drift (see records_digest_a18.py)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from records_digest_a18 import records_digest  # noqa: E402

HERE = Path(__file__).resolve().parent
REVIEW = HERE / 'Review.md'
LEDGER = HERE / 'a18_ledger.md'

J = lambda name: json.loads((HERE / name).read_text(encoding='utf-8'))
check = J('a18_check.json')
ident = J('a18_identity.json')
diffs = J('a18_packet_diffs.json')
ledger_check = J('a18_ledger_check.json')
mutation = J('a18_ledger_mutation.json')
geo = J('a18_geometry.json')
contrast = J('a18_detail_contrast.json')

review = REVIEW.read_text(encoding='utf-8')
ledger = LEDGER.read_text(encoding='utf-8')

errors = []
notes = []


def need(cond, msg):
    if not cond:
        errors.append(msg)


# ---------------------------------------------------------- 1. the shas
# The A16 parent lives in the sibling package by default; ROI_A16_HTML lets a
# scratch copy of this checker point at the same file (used by the mutation
# test, which runs the checker outside the repository).
A16_HTML = Path(os.environ.get('ROI_A16_HTML',
                                str(HERE.parent / 'design_a16_review' / 'A16.html')))
a16_sha = hashlib.sha256(A16_HTML.read_bytes()).hexdigest()
a18_sha = hashlib.sha256((HERE / 'A18.html').read_bytes()).hexdigest()
need(a16_sha in review, 'Review.md does not state the actual A16 sha256')
need(a18_sha in review, 'Review.md does not state the actual A18 sha256')
need(a16_sha == '894e4e6e6fc2a131dad9dafb940110ac359fed58836492c5e61c544c4b3f88f9',
     'A16 bytes changed')
notes.append(f'A16 sha {a16_sha[:16]} / A18 sha {a18_sha[:16]}')

# ------------------------------------------ 2. the three-phase counts
for phase in ('A7_CONTROL', 'RED_A16', 'GREEN_A18'):
    d = check[phase]
    # find the ROW that mentions the phase, then read the N/N in that row
    row = next((ln for ln in review.splitlines()
                if ln.strip().startswith('|') and phase in ln), None)
    need(row is not None, f'Review.md: no phase row for {phase}')
    if row:
        m = re.search(r'(\d+)/(\d+)', row)
        need(m is not None, f'Review.md {phase}: no N/N in its row')
        if m:
            need(int(m.group(1)) == d['pass'],
                 f'Review.md {phase}: says {m.group(1)} pass, artifact says {d["pass"]}')
            need(int(m.group(2)) == d['total'],
                 f'Review.md {phase}: says total {m.group(2)}, artifact says {d["total"]}')
notes.append('three-phase counts match a18_check.json')

# the RED failure set must be exactly the two discriminating criteria
need(set(check['RED_A16']['fail_ids']) == set(check['criteria_sets']['discriminating']),
     'RED failure set is not exactly the discriminating criteria')
need(check['GREEN_A18']['fail_ids'] == [], 'GREEN is not fully green')
need(check['verdict']['red_fails_exactly_discriminating'] is True, 'verdict disagrees')
need(check['verdict']['green_fully_green'] is True, 'verdict disagrees')

# ---------------------------------- 3. the pixel-identity claims (C1/C2/C3)
need(ident['@1440']['A18_vs_V4_archived'] == 0, 'C1 at 1440 is not 0 px')
need(ident['@1024']['A18_vs_V4_archived'] == 0, 'C1 at 1024 is not 0 px')
need(ident['@390']['A18_vs_A16'] == 0, 'C2 at 390 is not 0 px')
need(ident['@390']['V4_archived_vs_A16'] == 146609,
     f'C3 at 390 is {ident["@390"]["V4_archived_vs_A16"]}, Review.md says 146 609')
for txt in ('146 609', '**0 px**'):
    need(txt in review, f'Review.md does not mention the identity count {txt!r}')
# the C3 count must be EXTRACTED from its own row, for the same reason
c3 = re.search(r'\*\*C3\*\*[^\n|]*\|\s*\d+\s*\|\s*\*\*([\d ]+) px\*\*', review)
need(c3 is not None, 'Review.md does not state the C3 count in its own row')
if c3:
    need(int(c3.group(1).replace(' ', ''))
         == ident['@390']['V4_archived_vs_A16'],
         f'Review.md says the C3 count is {c3.group(1)}, the artifact says '
         f'{ident["@390"]["V4_archived_vs_A16"]}')
notes.append('C1/C2/C3 pixel-identity numbers match a18_identity.json')

# ------------------------------------------ 4. the per-view diff counts
v = diffs['views']['4_detail_1440']['A18_vs_A16']
need(v['diff_px'] == 327056, f'view 4 A18-vs-A16 diff is {v["diff_px"]}, Review says 327 056')
need(v['bbox'] == [214, 275, 951, 727], f'view 4 bbox is {v["bbox"]}')
for view in diffs['views']:
    if view != '4_detail_1440':
        need(diffs['views'][view]['A18_vs_A16']['diff_px'] == 0,
             f'view {view} differs between A18 and A16, but Review says 7 views are identical')
# The count must be EXTRACTED from its context, not merely present somewhere in
# the file: Review.md states the same number in two places, and a presence
# check would pass if only one of them drifted.
dm = re.search(r'（([\d ]+) px，bbox', review)
need(dm is not None, 'Review.md does not state the view-4 diff count')
if dm:
    need(int(dm.group(1).replace(' ', '')) == v['diff_px'],
         f'Review.md says {dm.group(1)} px for the view-4 diff, the artifact says {v["diff_px"]}')
bm = re.search(r'bbox\s*`?\[(\d+),?\s*(\d+),?\s*(\d+),?\s*(\d+)\]', review)
need(bm is not None, 'Review.md does not state the view-4 bbox')
if bm:
    need([int(x) for x in bm.groups()] == v['bbox'],
         f'Review.md says bbox {bm.groups()}, the artifact says {v["bbox"]}')
notes.append('per-view diff numbers match a18_packet_diffs.json')

# ---------------------------------------- 5. the ledger's own totals
need(ledger_check['enumerated_sub_claims'] == 40, 'ledger total is not 40')
need(ledger_check['bucket_sum'] == 40, 'bucket sum is not 40')
need(ledger_check['ok'] is True, 'the ledger machine check is not ok')
need(ledger_check['seat_rows'] == 3, 'the ledger does not have 3 seat rows')
# the sub-claim total must be EXTRACTED from its context, not merely present
# somewhere in the file ("40" also appears in many unrelated places)
mt = re.search(r'(\d+)\s*条子主张分', review)
need(mt is not None, 'Review.md does not state the sub-claim total')
if mt:
    need(int(mt.group(1)) == ledger_check['enumerated_sub_claims'],
         f'Review.md says {mt.group(1)} sub-claims, the ledger says '
         f'{ledger_check["enumerated_sub_claims"]}')
lt_row = next((ln for ln in ledger.splitlines()
               if ln.strip().startswith('|') and '**均值**' in ln), None)
need(lt_row is not None, 'the ledger does not state its total row')
if lt_row:
    cells = [c.strip().replace('**', '') for c in lt_row.strip().strip('|').split('|')]
    nums = [c for c in cells if re.fullmatch(r'\d+', c)]
    need(str(ledger_check['enumerated_sub_claims']) in nums,
         f'the ledger total row {nums} disagrees with the ledger check '
         f'({ledger_check["enumerated_sub_claims"]})')
notes.append('ledger totals match a18_ledger_check.json')

# ---------------------------------------- 6. the seat scores
SEATS = {'seatA': 'adv_a18_a.txt', 'seatB': 'adv_a18_b.txt', 'seatC': 'adv_a18_c.txt'}
seat_means = {}
for seat, fname in SEATS.items():
    txt = (HERE / fname).read_text(encoding='utf-8')
    km = float(re.search(r'^K_MEAN:\s*([\d.]+)', txt, re.M).group(1))
    kmin = float(re.search(r'^K_MIN:\s*([\d.]+)', txt, re.M).group(1))
    mm = float(re.search(r'^M_MEAN:\s*([\d.]+)', txt, re.M).group(1))
    mmin = float(re.search(r'^M_MIN:\s*([\d.]+)', txt, re.M).group(1))
    seat_means[seat] = (km, kmin, mm, mmin)
    # the ledger's seat row must quote these values
    row = re.search(rf'^\| {seat} \|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|', ledger, re.M)
    need(row is not None, f'the ledger has no row for {seat}')
    if row:
        cells = [c.strip() for c in row.groups()]
        need(abs(float(cells[0]) - km) < 0.005, f'{seat} K_MEAN in ledger != the seat file')
        need(abs(float(cells[1]) - kmin) < 0.005, f'{seat} K_MIN in ledger != the seat file')
        need(abs(float(cells[2]) - mm) < 0.005, f'{seat} M_MEAN in ledger != the seat file')
        need(abs(float(cells[3]) - mmin) < 0.005, f'{seat} M_MIN in ledger != the seat file')
        # the gap cell must equal the computed gap to the last stated digit.
        # A tolerance of 0.011 would accept a cell written as 0.53 for a
        # computed 0.52 - that is a real drift, not rounding.
        need(abs(float(cells[4].replace('+', '')) - round(km - mm, 2)) < 0.005,
             f'{seat} K-M gap in ledger != K_MEAN - M_MEAN')
        need(int(cells[5]) == ledger_check['per_seat_counts'][seat[-1]],
             f'{seat} sub-claim count in ledger != the ledger check')
# the mean row must be the actual mean of the three seats
mean_km = sum(s[0] for s in seat_means.values()) / 3
mean_mm = sum(s[2] for s in seat_means.values()) / 3
need(f'{mean_km:.2f}' in review, f'Review.md does not state the seat K mean {mean_km:.2f}')
need(f'{mean_mm:.2f}' in review, f'Review.md does not state the seat M mean {mean_mm:.2f}')
notes.append('seat scores in both records == the archived seat files')

# --------------------------------- 6b. the ledger's PROSE per-seat counts
# The ledger states each seat's sub-claim count twice: in the score table's
# last column and in a prose line under §1. The ledger checker parses the
# prose line and the table separately; nothing asserted that the two agree
# with each other, so a drift between them would pass both gates. This is the
# gap the record mutation test found.
prose = dict(re.findall(r'席\s*([A-C])\s*[：:]\s*(\d+)\s*条', ledger))
need(bool(prose), 'the ledger has no prose per-seat sub-claim counts')
for seat, n in prose.items():
    need(int(n) == ledger_check['per_seat_counts'][seat],
         f'the ledger prose says seat {seat} has {n} sub-claims, but the ledger '
         f'check says {ledger_check["per_seat_counts"][seat]}')
need(sum(int(v) for v in prose.values()) == ledger_check['enumerated_sub_claims'],
     'the ledger prose per-seat counts do not sum to the enumerated total')
notes.append('the ledger prose per-seat counts == the ledger check')

# ---------------------------------------- 7. the mutation test
need(mutation['all_caught'] is True, 'the ledger mutation test did not catch everything')
need(mutation['total_mutations'] == 11, f'the mutation test has {mutation["total_mutations"]} mutations, not 11')
# the mutation count must be EXTRACTED, not merely present
mm = re.search(r'(\d+)/(\d+)\s*全部被抓住', review)
need(mm is not None, 'Review.md does not state the mutation-test result')
if mm:
    need(int(mm.group(1)) == mutation['total_mutations'],
         f'Review.md says {mm.group(1)} mutations, the artifact says {mutation["total_mutations"]}')
    need(int(mm.group(2)) == mutation['total_mutations'],
         'the mutation-test denominator does not match the artifact')
notes.append('mutation-test result matches a18_ledger_mutation.json')

# ---------------------------------------- 8. the per-bucket counts
for b, declared in ledger_check['bucket_declared'].items():
    if declared is None:
        continue
    listed = ledger_check['bucket_members'][b]
    need(declared == listed, f'bucket {b}: declared {declared} != {listed} members')
    # the count must also appear in the ledger's own bucket section
    need(f'{declared} 条子主张' in ledger or declared == 0,
         f'bucket {b}: the declared count {declared} is not written in the ledger')
notes.append('bucket counts == their member lists')

# ---------------------------------------- 9. the band/slack table
G = {'A7': 'A7_reference@1440', 'A16': 'A16_parent@1440', 'A18': 'A18_candidate@1440'}
need(geo[G['A7']]['dom']['band'] == 17, 'A7 band is not 17')
need(geo[G['A16']]['dom']['band'] == 97, 'A16 band is not 97')
need(geo[G['A18']]['dom']['band'] == 97, 'A18 band is not 97')
need(geo[G['A7']]['dom']['slack'] == 16, 'A7 slack is not 16')
need(geo[G['A16']]['dom']['slack'] == 96, 'A16 slack is not 96')
need(geo[G['A18']]['dom']['slack'] == 17, 'A18 slack is not 17')
need(contrast['A18_candidate']['leftover_is_page'] is True,
     'the A18 leftover is not the page colour')
need(contrast['A16_parent']['leftover_is_white'] is True,
     'the A16 leftover is not white')
need(contrast['A7_reference']['leftover_is_white'] is True,
     'the A7 leftover is not white')
need(contrast['A18_candidate']['leftover_vs_page'] == 0, 'the A18 leftover is not exactly the page')
notes.append('band/slack/colour numbers match a18_geometry.json + a18_detail_contrast.json')

# ---------------------------------------- 10. the geometry table in Review.md
for label, key, band, slack in (('A7', 'A7_reference@1440', 17, 16),
                                ('A16', 'A16_parent@1440', 97, 96),
                                ('A18', 'A18_candidate@1440', 97, 17)):
    row = next((ln for ln in review.splitlines()
                if ln.strip().startswith('| 1440 |') and label in ln), None)
    need(row is not None, f'Review.md has no 1440 geometry row for {label}')
    if row:
        # strip markdown emphasis before comparing the cell values
        cells = [c.strip().replace('**', '') for c in row.strip().strip('|').split('|')]
        nums = [c for c in cells if re.fullmatch(r'\d+', c)]
        need(str(band) in nums and str(slack) in nums,
             f'Review.md {label} row: band/slack do not match the artifact '
             f'(expected {band}/{slack}, row cells={cells})')
notes.append('the geometry table in Review.md == the artifacts')

# ------------------------------- 11. the package must carry its own evidence
# The E round was corrected once for exactly this: the criterion suite and its
# results lived only in /tmp, so the archived package could not reproduce the
# round from itself. These assertions forbid that state.
PKT = HERE / 'packet'
need(PKT.is_dir(), 'the package has no packet/ directory')
pngs = sorted(PKT.glob('*.png'))
need(len(pngs) == 16, f'the packet holds {len(pngs)} PNGs, expected 16')
pm = PKT / 'packet_manifest.sha256'
need(pm.exists(), 'the packet has no packet_manifest.sha256')
if pm.exists():
    listed = {}
    for line in pm.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        listed[name.strip()] = digest
    need(len(listed) == 16, f'the packet manifest lists {len(listed)} entries, expected 16')
    on_disk = {p.name for p in pngs}
    need(set(listed) == on_disk,
         f'the packet manifest and the packet directory disagree: '
         f'manifest-only={sorted(set(listed) - on_disk)}, '
         f'disk-only={sorted(on_disk - set(listed))}')
    for p in pngs:
        need(hashlib.sha256(p.read_bytes()).hexdigest() == listed.get(p.name),
             f'packet file {p.name} does not match its manifest digest')

# the three phases' RAW results (per-criterion actual) must be in the package
for phase in ('A7_CONTROL', 'RED_A16', 'GREEN_A18'):
    rp = HERE / f'A18_{phase}' / 'results.json'
    need(rp.exists(), f'the package does not carry {phase}\'s raw results.json')
    if rp.exists():
        raw = json.loads(rp.read_text(encoding='utf-8'))
        need(len(raw['results']) == check[phase]['total'],
             f'{phase}: the archived results.json has {len(raw["results"])} records, '
             f'the summary says {check[phase]["total"]}')
        need(raw['source_sha256'] == check[phase]['source_sha256'],
             f'{phase}: the archived results.json hashes different source bytes')
        fails = sorted({x['test_id'] for x in raw['results']
                        if str(x['status']).startswith('FAIL')})
        need(fails == check[phase]['fail_ids'],
             f'{phase}: the archived failure ids differ from the summary')
        # compare the FULL per-record status list, not only the failing set:
        # a criterion is recorded at several viewports, so flipping one
        # viewport's status leaves the failing SET unchanged - the set
        # comparison would not see it.
        archived_pairs = sorted((x['test_id'], tuple(x['viewport']), str(x['status']))
                                for x in raw['results'])
        need(len(archived_pairs) == check[phase]['total'],
             f'{phase}: the archived results.json holds {len(archived_pairs)} records, '
             f'the summary says {check[phase]["total"]}')
        need(len(set(archived_pairs)) == len(archived_pairs),
             f'{phase}: the archived results.json contains duplicate '
             '(test_id, viewport) records')
        # The archived file's OWN pass count must equal the summary's. A
        # criterion is recorded at several viewports, so flipping ONE
        # viewport's status leaves the failing SET unchanged - the set
        # comparison above cannot see it, but the pass count moves.
        archived_pass = sum(1 for x in raw['results']
                            if str(x['status']).startswith('PASS'))
        need(archived_pass == check[phase]['pass'],
             f'{phase}: the archived results.json holds {archived_pass} passing '
             f'records, the summary says {check[phase]["pass"]}')
        # TRUE per-record reconciliation: recompute the digest of the
        # canonical (test_id, viewport, status) list from the ARCHIVED file
        # and compare it with the digest the runner wrote into the summary.
        # This is sensitive to a status SWAP (one record FAIL->PASS while
        # another goes PASS->FAIL), which leaves BOTH the pass count and the
        # failing set unchanged - neither of the checks above can see it.
        archived_digest = records_digest(raw['results'])
        need(archived_digest == check[phase]['records_sha256'],
             f'{phase}: the archived results.json per-record status digest is '
             f'{archived_digest[:16]}, the summary says '
             f'{check[phase]["records_sha256"][:16]}')

# the reference and the parent must be IN the package, byte-identical
# ROI_REF_DIR points at the sibling package that holds the originals; the
# mutation test runs this checker outside the repository, so it needs the
# override (the packaged copies are what it compares them against).
REF_DIR = Path(os.environ.get('ROI_REF_DIR',
                               str(HERE.parent / 'design_a16_review')))
for name, src in (('A7_baseline.html', REF_DIR / 'A7_baseline.html'),
                  ('A16_parent.html', REF_DIR / 'A16.html')):
    p = HERE / name
    need(p.exists(), f'the package does not carry {name}')
    if p.exists():
        need(hashlib.sha256(p.read_bytes()).hexdigest()
             == hashlib.sha256(src.read_bytes()).hexdigest(),
             f'{name} in the package is not byte-identical to the repository original')

# the cross-round packet check must have run and must agree with the summary
xp = HERE / 'a18_cross_round_packet.json'
need(xp.exists(), 'the package does not carry the cross-round packet check')
if xp.exists():
    x = json.loads(xp.read_text(encoding='utf-8'))
    need(x['only_the_detail_view_changed'] is True,
         'the cross-round packet check does not confirm that only the detail view changed')
    need(x['reference_unchanged_across_rounds'] is True,
         'the cross-round packet check does not confirm the reference is unchanged')
    need(x['detail_view_diff_px'] == diffs['views']['4_detail_1440']['A18_vs_A16']['diff_px'],
         'the cross-round diff and the in-round diff disagree')
notes.append('the package carries the packet, the raw per-phase results and the parent/reference')

out = {
    'errors': errors,
    'notes': notes,
    'ok': not errors,
}
(HERE / 'a18_record_check.json').write_text(
    json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
for n in notes:
    print('OK  ', n)
if errors:
    print()
    print('ERRORS:')
    for e in errors:
        print('  -', e)
print()
print('RECORD CROSS-CHECK: OK' if not errors else 'RECORD CROSS-CHECK: FAILED')
sys.exit(0 if not errors else 1)

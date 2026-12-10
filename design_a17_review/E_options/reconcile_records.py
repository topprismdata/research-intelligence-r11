"""Reconcile the E-variant NUMBERS in the two records against the ARCHIVED artifacts.

Every figure quoted in
  design_a17_review/REJECTED_A17.md  §3.5 (erratum #7 table) and
  design_a16_review/Review.md         §5.2 (variant table)
is re-read from the archived artifacts and compared.

Run from anywhere:  python3 reconcile_records.py
Exit code 0 = every claim matches its artifact; 1 = at least one does not.
"""
from pathlib import Path
import json, re, sys

HERE = Path(__file__).resolve().parent
A16_DIR = HERE.parent.parent / 'design_a16_review'
A15_DIR = HERE.parent.parent / 'design_a15_review'
A17_DIR = HERE.parent.parent / 'design_a17_review'

meas = json.load(open(HERE / 'e_measure_v2.json'))
diffs = json.load(open(HERE / 'e_diffs.json'))
boxes = json.load(open(HERE / 'e_empty_box.json'))
a7 = json.load(open(HERE / 'a7_band_v2.json'))

# the record's variant table: tag -> (mainH@1440, band, diff px, left, right)
RECORD = {
    'V0_A16': (453, 96, None, (255, 255, 255), (248, 250, 251)),
    'V1_col_end_rule': (373, 96, 738, (255, 255, 255), (248, 250, 251)),
    'V2_main_card': (374, 95, 31538, (255, 255, 255), (248, 250, 251)),
    'V3_same_tint': (453, 96, 326038, (248, 250, 251), (248, 250, 251)),
    'V4_leftover_to_page': (373, 97, 327056, (245, 247, 248), (248, 250, 251)),
    'V5_stretched_card': (453, 95, 31694, (255, 255, 255), (248, 250, 251)),
}

checks = []


def chk(name, ok, detail=''):
    checks.append((name, bool(ok), detail))


for tag, (mainH, band, dpx, left, right) in RECORD.items():
    m = meas[f'{tag}@1440']
    chk(f'{tag}: mainH {mainH}', m['mainH'] == mainH, f"artifact={m['mainH']}")
    chk(f'{tag}: band {band}', m['band'] == band, f"artifact={m['band']}")
    chk(f'{tag}: left {left}', tuple(m['left_px']) == left, f"artifact={m['left_px']}")
    chk(f'{tag}: right {right}', tuple(m['right_px']) == right, f"artifact={m['right_px']}")
    if dpx is not None:
        chk(f'{tag}: pixel diff {dpx}', diffs[tag]['diff_pixels'] == dpx,
            f"artifact={diffs[tag]['diff_pixels']}")
    else:
        chk(f'{tag}: baseline (no diff expected)', tag not in diffs, 'baseline not in diff set')

# V5 is the only empty box; V1/V2/V4 frame only padding
chk('V5 is the empty box', boxes['V5_stretched_card']['empty_box'] is True,
    f"interior={boxes['V5_stretched_card']['interior_px_height']}px "
    f"nonbg={boxes['V5_stretched_card']['interior_nonbg_px']}")
chk('V5 interior is 88px', boxes['V5_stretched_card']['interior_px_height'] == 88,
    f"artifact={boxes['V5_stretched_card']['interior_px_height']}")
for tag in ('V1_col_end_rule', 'V2_main_card', 'V4_leftover_to_page'):
    chk(f'{tag} is NOT an empty box', boxes[tag]['empty_box'] is False,
        f"interior={boxes[tag]['interior_px_height']}px")
for tag in ('V0_A16', 'V3_same_tint'):
    chk(f'{tag} paints no frame', boxes[tag]['framed'] is False,
        f"border={boxes[tag]['borderTop']},{boxes[tag]['borderRight']},"
        f"{boxes[tag]['borderBottom']},{boxes[tag]['borderLeft']}")

# A7 reference: band 16, left white / right tinted (the shared-trait claim)
for w in (1440, 1024):
    a = a7[f'A7@{w}']
    chk(f'A7@{w}: band 16', a['band'] == 16, f"artifact={a['band']}")
    chk(f'A7@{w}: left white', tuple(a['left_px']) == (255, 255, 255), f"artifact={a['left_px']}")
    chk(f'A7@{w}: right tinted', tuple(a['right_px']) == (248, 250, 251), f"artifact={a['right_px']}")

# V1's diff is a single 1px rule, with zero anti-aliasing noise
v1 = diffs['V1_col_end_rule']
chk('V1 diff is one row cluster', len(v1['row_clusters']) == 1, str(v1['row_clusters']))
chk('V1 diff row is 1px tall', v1['row_clusters'][0]['height'] == 1,
    str(v1['row_clusters'][0]))
chk('V1 diff has no anti-aliasing noise', v1['antialiasing_noise_px'] == 0,
    f"artifact={v1['antialiasing_noise_px']}")

# the records must actually contain the table numbers we just verified
a17_text = (A17_DIR / 'REJECTED_A17.md').read_text(encoding='utf-8')
a16_text = (A16_DIR / 'Review.md').read_text(encoding='utf-8')
for label, txt in (('REJECTED_A17.md', a17_text), ('Review.md', a16_text)):
    for tag, (mainH, band, dpx, _, _) in RECORD.items():
        if dpx is None:
            continue
        chk(f'{label}: contains {dpx} px for {tag}', f'{dpx:,}'.replace(',', ' ') in txt
            or str(dpx) in txt, '')

# The stale "68 entries" count must no longer be ASSERTED. It may still appear
# inside the dated correction note (quoting the retired wording is required by
# the erratum discipline), so the check is on the count CLAIM specifically:
# no line may assert "68 个登记项" / "68/68 OK" outside the quoted retired claim.
for label, txt in (('REJECTED_A17.md', a17_text), ('Review.md', a16_text)):
    asserted = [ln for ln in txt.splitlines()
                if ('68 个登记项' in ln or '68/68 OK' in ln)
                and '早期版本写' not in ln]
    chk(f'{label}: "68 entries" is no longer asserted',
        not asserted, '; '.join(asserted)[:200])
chk('Review.md: asserts 71 entries', '71 个登记项' in a16_text, '')
chk('Review.md: asserts 71/71 OK', '71/71 OK' in a16_text, '')

# --- The prose must not contradict itself about which package is which.
# GATE-GROUP: count-rules
# (erratum #8, self-check: the record asserted "本包 manifest = 92 条" inside
# design_a16_review, where 本包 means the a16 package = 71 entries, two lines
# before asserting 71/71. Both numbers were individually true; the LABELS were
# contradictory, and no manifest gate can see that.)
# Rule: a manifest count claim must be attributed to a package that ACTUALLY
# has that many entries. Counts that are not manifest counts (判据/席位子主张/
# 条目 per phase) are scoped out by requiring the line to mention a manifest.
A16_N = len([l for l in (A16_DIR / 'MANIFEST.sha256').read_text(encoding='utf-8')
              .splitlines() if l.strip()])
A17_N = len([l for l in (A17_DIR / 'MANIFEST.sha256').read_text(encoding='utf-8')
              .splitlines() if l.strip()])
A15_N = len([l for l in (A15_DIR / 'MANIFEST.sha256').read_text(encoding='utf-8')
              .splitlines() if l.strip()])
# real entry counts of the three packages, and the nested packet manifest
REAL_COUNTS = {A15_N, A16_N, A17_N, 16}
# a line asserting a manifest count may legitimately be a QUOTED retired count
# (the erratum discipline requires quoting the old wording verbatim).
#
# The exemption is scoped to an EXPLICIT retired set, not to "anything inside
# 「」": a quoted span may only carry a count that is a retired count of a real
# package. A quoted span carrying an ARBITRARY number is still checked.
#
# Historical counts that are NOT inside quotes are matched against a PINNED
# set, not against a loose "this clause looks historical" heuristic: the only
# such count in these records is the a17 manifest's PRE-REBUILD entry count.
HIST_COUNTS = {90}          # the a17 package's manifest entry count before the rebuild
# counts that may legitimately appear inside a quoted (retired) span
QUOTED_OK = {68}           # the retired A16 entry count quoted in Review.md
QUOTED = re.compile(r'「[^」]*」')
# the lines that carry a manifest entry count. 'manifest' is matched
# case-insensitively: L308 names the manifest via the path 'MANIFEST.sha256'.
COUNT_SCOPE = ('manifest', '登记摘要', '重建后')
# count shapes that ARE manifest entry counts (other 条/项 counts — 判据数,
# 席位子主张数, 条目 per phase — are not, and are deliberately not matched),
# each with the rule that makes it legitimate
COUNT_RULES = [
    (re.compile(r'(\d+)\s*/\s*(\d+)\s*OK'), lambda n: n in REAL_COUNTS),
    (re.compile(r'(\d+)\s*个登记项'), lambda n: n in REAL_COUNTS),
    (re.compile(r'登记\s*(\d+)\s*项'), lambda n: n in REAL_COUNTS),
    (re.compile(r'重建后\s*\**\s*(\d+)\s*条'), lambda n: n in REAL_COUNTS),
    (re.compile(r'原始\s*(\d+)\s*条'), lambda n: n in HIST_COUNTS),
    (re.compile(r'其余\s*(\d+)\s*条登记摘要'), lambda n: n == A16_N - 1),
]


def _scan_count_line(label, ln, bad):
    """Check every count on one line; quoted spans get the narrow exemption."""
    # split the line into quoted and unquoted parts
    pos = 0
    for qm in QUOTED.finditer(ln):
        _scan_counts(label, ln[pos:qm.start()], False, bad)
        _scan_counts(label, qm.group(0), True, bad)
        pos = qm.end()
    _scan_counts(label, ln[pos:], False, bad)


def _scan_counts(label, text, quoted, bad):
    for pat, ok in COUNT_RULES:
        for m in pat.finditer(text):
            n = int(m.group(1))
            if quoted:
                # inside quotes, only a retired count of a real package is allowed
                if n in QUOTED_OK or n in REAL_COUNTS:
                    continue
                bad.append(f'quoted "{m.group(0)}" is not a retired package count')
                continue
            if not ok(n):
                bad.append(f'"{m.group(0)}" names no package with that many entries')


for label, txt, own_n in (('Review.md', a16_text, A16_N),
                          ('REJECTED_A17.md', a17_text, A17_N)):
    bad = []
    for ln in txt.splitlines():
        if not any(s in ln.lower() for s in COUNT_SCOPE):
            continue
        _scan_count_line(label, ln, bad)
    chk(f'{label}: every manifest count claim names a real package count',
        not bad, '; '.join(bad)[:250])

# --- Each count claim must name the package it is ABOUT.
# GATE-GROUP: count-attribution
# The previous check enumerated the KNOWN counts and asked "is this one of
# them?" — so a claim of a count that is NOT any package's count (e.g.
# 「本包 manifest = 72 条」) was invisible. The claimed number is now EXTRACTED
# and compared against the count of the package the line names.
PKG_ON_LINE = [('A15', A15_N), ('A16', A16_N), ('A17', A17_N)]
for label, txt, own_n in (('Review.md', a16_text, A16_N),
                          ('REJECTED_A17.md', a17_text, A17_N)):
    bad = []
    for ln in txt.splitlines():
        if 'manifest' not in ln.lower():
            continue
        # which package does this line talk about?
        named = [n for tag, n in PKG_ON_LINE if tag in ln]
        if '本包' in ln:
            named.append(own_n)
        if not named:
            continue   # no attribution derivable — covered by the other gates
        # the numbers this line claims, in the manifest-count shapes
        claimed = set()
        for pat, _ in COUNT_RULES:
            for m in pat.finditer(QUOTED.sub(' ', ln)):
                claimed.add(int(m.group(1)))
        for n in claimed:
            if n not in named and n not in QUOTED_OK and n not in HIST_COUNTS:
                bad.append(f'claims {n} but the line names {named}: {ln.strip()[:80]}')
    chk(f'{label}: a count claim names the package it is about',
        not bad, '; '.join(bad)[:250])

# 本包 must mean this document's OWN package. The claimed number is EXTRACTED
# (not looked up among the known counts) — enumerating the known counts made a
# claim of an UNKNOWN count (e.g. 「本包 manifest = 72 条」) invisible.
for label, txt, own_n in (('Review.md', a16_text, A16_N),
                          ('REJECTED_A17.md', a17_text, A17_N)):
    bad = []
    for ln in txt.splitlines():
        if 'manifest' not in ln.lower() or '本包' not in ln:
            continue
        scan = QUOTED.sub(' ', ln)
        claimed = set()
        for pat, _ in COUNT_RULES:
            for m in pat.finditer(scan):
                claimed.add(int(m.group(1)))
        for n in claimed:
            if n not in (own_n, QUOTED_OK, HIST_COUNTS) and n != 16:
                bad.append(f'claims {n} but 本包={own_n}: {ln.strip()[:90]}')
    chk(f'{label}: 本包 manifest count == its own package ({own_n})',
        not bad, '; '.join(bad)[:250])

# --- The manifest counts asserted in prose must match the real manifests.
# GATE-GROUP: count-universal
# These are UNIVERSAL over the count shapes on manifest-scope lines, not
# existence tests: an existence test is satisfied by ONE correct occurrence
# anywhere, so a wrong count elsewhere in the same document went unnoticed.
ALLOWED_COUNTS = REAL_COUNTS | HIST_COUNTS | {A16_N - 1}


def _scoped_counts(txt):
    out = set()
    for ln in txt.splitlines():
        if not any(s in ln.lower() for s in COUNT_SCOPE):
            continue
        for pat, _ in COUNT_RULES:
            for m in pat.finditer(QUOTED.sub(' ', ln)):
                out.add(int(m.group(1)))
    return out


_a17_counts = _scoped_counts(a17_text)
_a16_counts = _scoped_counts(a16_text)
chk('REJECTED_A17.md: every manifest count claim is a known package count',
    not [n for n in _a17_counts if n not in ALLOWED_COUNTS],
    f'claims={sorted(_a17_counts)} unknown={[n for n in _a17_counts if n not in ALLOWED_COUNTS]}')
chk('Review.md: every manifest count claim is a known package count',
    not [n for n in _a16_counts if n not in ALLOWED_COUNTS],
    f'claims={sorted(_a16_counts)} unknown={[n for n in _a16_counts if n not in ALLOWED_COUNTS]}')
chk(f'REJECTED_A17.md: asserts the a17 manifest count {A17_N}',
    f'{A17_N} 条' in a17_text and f'{A17_N}/{A17_N} OK' in a17_text, '')
chk(f'Review.md: asserts the a16 manifest count {A16_N}',
    f'{A16_N} 个登记项' in a16_text and f'{A16_N}/{A16_N} OK' in a16_text, '')

# --- Package integrity: the a17 manifest must describe the a17 tree exactly.
# GATE-GROUP: manifest-integrity
# (erratum #8: the manifest went stale in two ways and nothing caught it.)
import hashlib

A17_ROOT = A17_DIR
manifest_path = A17_ROOT / 'MANIFEST.sha256'
listed = {}
for line in manifest_path.read_text(encoding='utf-8').splitlines():
    digest, _, name = line.partition('  ')
    if name:
        listed[name] = digest
on_disk = sorted(
    p.relative_to(A17_ROOT).as_posix()
    for p in A17_ROOT.rglob('*')
    if p.is_file() and p.name != 'MANIFEST.sha256'
)
chk('a17 manifest: no unregistered file on disk',
    not [n for n in on_disk if n not in listed],
    '; '.join([n for n in on_disk if n not in listed])[:200])
chk('a17 manifest: no registered file missing from disk',
    not [n for n in listed if n not in on_disk],
    '; '.join([n for n in listed if n not in on_disk])[:200])
bad_digest = [
    n for n, d in listed.items()
    if (A17_ROOT / n).exists()
    and hashlib.sha256((A17_ROOT / n).read_bytes()).hexdigest() != d
]
chk('a17 manifest: every registered digest matches disk', not bad_digest,
    '; '.join(bad_digest)[:200])
chk('a17 manifest: does not list itself', 'MANIFEST.sha256' not in listed, '')

# --- The "82/82 PASS" claim must have an ARCHIVED GENERATOR for all five
# GATE-GROUP: archived-generator
# variants, and the archived result bytes must be reproducible from the package.
# (erratum #8: V4/V5 had no archived generator at all.)
repro = json.load(open(HERE / 'repro_suite.json'))
chk('repro_suite.json covers all five variants', len(repro) == 5, f"count={len(repro)}")
for tag in ('E_V1_col_end_rule', 'E_V2_main_card', 'E_V3_same_tint',
            'E_V4_leftover_to_page', 'E_V5_stretched_card'):
    r = repro.get(tag, {})
    chk(f'{tag}: archived suite result exists', (HERE / f'suite_{tag}.json').exists(), '')
    chk(f'{tag}: 82/82 PASS', r.get('pass') == 82 and r.get('total') == 82
        and not r.get('fail_ids'), f"artifact={r.get('pass')}/{r.get('total')}")
    chk(f'{tag}: suite hashed the shipped candidate bytes',
        r.get('suite_hashed_matches_shipped_candidate') is True, '')
    chk(f'{tag}: archived result bytes reproduced from the package',
        r.get('archived_bytes_reproduced') is True, '')

# The runner must cover all five variants (the archived run_variants.py did not).
# The VARIANTS LIST is parsed, not the whole file: the runner's docstring also
# mentions V4/V5, so a plain substring search would pass even if the list had
# dropped a variant — which is exactly the defect this check exists for.
import ast

runner_path = HERE / 'run_variants_v2.py'
runner_src = runner_path.read_text(encoding='utf-8')
runner_variants = []
for node in ast.walk(ast.parse(runner_src)):
    if isinstance(node, ast.Assign) and any(
            getattr(t, 'id', None) == 'VARIANTS' for t in node.targets):
        runner_variants = [e.value for e in node.value.elts
                           if isinstance(e, ast.Constant)]
for tag in ('E_V1_col_end_rule', 'E_V2_main_card', 'E_V3_same_tint',
            'E_V4_leftover_to_page', 'E_V5_stretched_card'):
    chk(f'runner VARIANTS list covers {tag}', tag in runner_variants,
        f'list={runner_variants}')
chk('runner VARIANTS list has exactly five entries', len(runner_variants) == 5,
    f'list={runner_variants}')
chk('runner takes its inputs from the repository (no /tmp input)',
    'SCRATCH' in runner_src and 'shutil.copyfile' in runner_src, '')

# ============================================================================
# SELF-REFERENCE GATES (run last, AFTER the check count is final)
# ============================================================================
# (erratum #8, self-check: the records claimed "91/91" and "七种变异" while the
# gate actually ran more checks and the harness ran more mutations. Neither
# line contains the token 'manifest', so no manifest-scoped gate could see
# them. These gates make the records' SELF-DESCRIBED numbers verifiable.)
#
# The claim patterns are SPECIFIC — a bare N/N OK would also match manifest
# counts (61/61, 71/71, 92/92, 16/16) and the quoted retired count (68/68).
# Each pattern below matches only the sentence that states the GATE's count.
# The number of gate GROUPS claimed in the records must equal the number of
# groups this file actually contains (counted from the GATE-GROUP markers) —
# otherwise 「加装 N 组闸门」 is a hand-written number nothing verifies.
GATE_GROUPS = [ln.split(':', 1)[1].strip() for ln in
               Path(__file__).read_text(encoding='utf-8').splitlines()
               if ln.startswith('# GATE-GROUP:')]
GROUP_CLAIM_PATTERNS = [
    ('REJECTED_A17.md', a17_text, re.compile(r'加装\s*(\d+)\s*组闸门')),
    ('Review.md', a16_text, re.compile(r'加装\s*(\d+)\s*组闸门')),
]

GATE_CLAIM_PATTERNS = [
    ('REJECTED_A17.md', a17_text, re.compile(r'现 \*\*(\d+) 项、(\d+)/(\d+) OK\*\*')),
    ('REJECTED_A17.md', a17_text, re.compile(r'还原后 \*\*(\d+)/(\d+) OK\*\*')),
    ('Review.md', a16_text, re.compile(r'守住（\*\*(\d+)/(\d+) OK\*\*')),
]
gate_claims = []
for label, txt, pat in GATE_CLAIM_PATTERNS:
    for m in pat.finditer(txt):
        gate_claims.append((label, int(m.group(1)), int(m.group(2))))

MUT_CLAIM_PATTERNS = [
    ('REJECTED_A17.md', a17_text, re.compile(r'\*\*(\d+) 种变异\*\*全部被闸门抓住')),
    ('Review.md', a16_text, re.compile(r'\*\*(\d+) 种变异\*\*全部被抓住')),
]
mut_claims = []
for label, txt, pat in MUT_CLAIM_PATTERNS:
    for m in pat.finditer(txt):
        mut_claims.append((label, int(m.group(1))))

group_claims = []
for label, txt, pat in GROUP_CLAIM_PATTERNS:
    for m in pat.finditer(txt):
        group_claims.append((label, int(m.group(1))))

MUT_JSON = HERE / 'mutation_test.json'
M = None
if MUT_JSON.exists():
    M = json.load(open(MUT_JSON))['total_mutations']

# This block appends exactly: 1 (per gate claim) + 1 (at least one gate claim)
# + 1 (per group claim) + 1 (per mutation claim) + 1 (harness result) checks.
K = len(gate_claims) + 1 + len(group_claims) + len(mut_claims) + 1
N_CHECKS = len(checks) + K

for label, n, d in gate_claims:
    chk(f'{label}: gate check count claimed == real ({N_CHECKS})',
        n == N_CHECKS and d == N_CHECKS, f'claimed={n}/{d} real={N_CHECKS}')
chk('records: a gate check count is claimed at all',
    len(gate_claims) >= 2, f'found {len(gate_claims)}')
for label, n in group_claims:
    chk(f'{label}: gate group count claimed == real ({len(GATE_GROUPS)})',
        n == len(GATE_GROUPS), f'claimed={n} real={len(GATE_GROUPS)} '
        f'groups={GATE_GROUPS}')
for label, n in mut_claims:
    chk(f'{label}: mutation count claimed == harness count ({M})',
        n == M, f'claimed={n} real={M}')
if MUT_JSON.exists():
    mut = json.load(open(MUT_JSON))
    chk('mutation_test.json: every mutation was caught', mut.get('all_caught') is True,
        f"caught={mut.get('caught')}/{mut.get('total_mutations')}")
else:
    chk('mutation_test.json exists (the mutation count must be machine-derived)',
        False, 'run tools/mutation_test.py')

failed = [(n, d) for n, ok, d in checks if not ok]
print(f'{len(checks) - len(failed)}/{len(checks)} checks OK')
for n, d in failed:
    print(f'  FAIL: {n}' + (f'  [{d}]' if d else ''))
sys.exit(1 if failed else 0)

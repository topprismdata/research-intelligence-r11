#!/usr/bin/env python3
"""Mutation-test the a17 gates: prove each check can actually FAIL.

WHY THIS FILE EXISTS (see design_a17_review/REJECTED_A17.md §4, 更正第八次)
--------------------------------------------------------------------------
A gate that cannot fail is decoration. The eighth correction added real gates
to `design_a17_review/E_options/reconcile_records.py`; this harness is what
proves they bite, and — just as importantly — it makes the **number of
mutations** a machine-derived fact instead of a number typed by hand into the
record (which is how "七种变异" became a stale claim).

WHY IT LIVES IN tools/, NOT INSIDE THE GATED PACKAGE
----------------------------------------------------
The harness writes `design_a17_review/E_options/mutation_test.json`, which IS
part of the a17 package — so writing it changes that package's file count and
therefore its manifest. Putting the harness itself in tools/ keeps the script
outside the package it gates. The remaining bootstrap step (the copy's file
count differs from the real package's until the manifest is rebuilt) is
handled in bootstrap_copy by syncing the COPY's prose to the COPY's manifest.

MUTATIONS ARE REGEX-BASED
-------------------------
Several mutations target numbers that are not known until the gate runs (the
gate's own check count, the a17 manifest count). Those are expressed as regex
substitutions, and EVERY mutation asserts that its pattern actually matched —
a mutation whose pattern did not match would leave the tree unchanged and
silently "pass", which is the failure mode this harness exists to prevent.

WHAT IT DOES
------------
1. Copies the whole repository to a scratch directory (byte-identical copy).
2. Makes the COPY self-consistent (copy-local placeholder + copy-local
   manifest rebuild + copy-local prose count sync) so the gate has a green
   baseline to mutate against.
3. For each mutation in MUTATIONS:
     a. applies it to the copy (asserting the pattern matched),
     b. runs the gate suite -> must FAIL (the gate caught it),
     c. restores the mutated file byte-for-byte.
4. Asserts the copy returns to a passing state.
5. Writes `design_a17_review/E_options/mutation_test.json`: every mutation,
   whether it was caught, and the totals. The output is DETERMINISTIC (no
   timestamps, no absolute paths), so re-running on an unchanged tree yields
   byte-identical output and does not churn the package manifest.

Exit code: 0 all mutations caught / 1 otherwise
"""

from pathlib import Path
import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
GATE_REL = 'design_a17_review/E_options/reconcile_records.py'
OUT_REL = 'design_a17_review/E_options/mutation_test.json'

# Each mutation: (name, relative path, kind, pattern, replacement, rebase)
# kind 'prose'  -> regex substitution in a record document
# kind 'bytes'  -> literal replacement in a package artifact
# kind 'append' -> append text to a file
# kind 'delete' -> delete a file
#
# `rebase` = rebuild the COPY's manifest after applying the mutation.
#   True  -> the manifest is made consistent with the mutated tree, so the
#            digest gate CANNOT fire and ONLY the mutation's intended gate
#            can catch it. This is the strong form of the test.
#   False -> the manifest is left as-is, because the mutation's whole point
#            is a manifest/tree divergence (added, deleted or bogus entry).
MUTATIONS = [
    # --- package integrity -------------------------------------------------
    ('tamper_registered_file_bytes', 'design_a17_review/E_options/e_diffs.json',
     'bytes', '"diff_pixels": 738', '"diff_pixels": 739', True),
    ('delete_registered_file', 'design_a17_review/E_options/suite_E_V4_leftover_to_page.json',
     'delete', None, None, False),
    ('add_unregistered_file', 'design_a17_review/E_options/stray_unregistered.txt',
     'append', None, 'stray\n', False),
    ('falsify_repro_pass_count', 'design_a17_review/E_options/repro_suite.json',
     'bytes', '"pass": 82', '"pass": 81', True),
    ('falsify_repro_byte_reproduced_flag', 'design_a17_review/E_options/repro_suite.json',
     'bytes', '"archived_bytes_reproduced": true', '"archived_bytes_reproduced": false', True),
    ('runner_drops_variant', 'design_a17_review/E_options/run_variants_v2.py',
     'bytes', "'E_V4_leftover_to_page',", '', True),
    ('manifest_bogus_entry', 'design_a17_review/MANIFEST.sha256',
     'append', None, '0' * 64 + '  E_options/does_not_exist.json\n', False),
    # --- prose: which package a count belongs to ---------------------------
    ('own_package_claims_other_package_count', 'design_a16_review/Review.md',
     'prose', r'> - \*\*A17 包\*\*（`\.\./design_a17_review`）manifest 已重建（\*\*(\d+) 条',
     '> - 本包 manifest 已重建（**\\1 条', True),
    ('own_package_claims_third_package_count', 'design_a16_review/Review.md',
     'prose', r'>   \*\*A16 本包\*\* manifest 因本条追记同步重建（\*\*\d+/\d+ OK\*\*',
     '>   **A16 本包** manifest 因本条追记同步重建（**61/61 OK**', True),
    # the a17 doc's own manifest count, claimed for 本包 (= the a17 package);
    # the mutation swaps it for the A16 package's count
    ('own_package_claims_other_count_in_a17_doc', 'design_a17_review/REJECTED_A17.md',
     'prose', r'本包 manifest 重建后 \*\*\d+ 条、\d+/\d+ OK\*\*',
     '本包 manifest 重建后 **71 条、71/71 OK**', True),
    # --- prose: wrong counts ------------------------------------------------
    ('wrong_own_package_count', 'design_a16_review/Review.md',
     'prose', r'manifest 从其自身目录复算 \*\*\d+/\d+ OK\*\*',
     'manifest 从其自身目录复算 **70/70 OK**', True),
    ('stale_manifest_count', 'design_a17_review/REJECTED_A17.md',
     'prose', r'重建后 \*\*\d+ 条、\d+/\d+ OK\*\*', '重建后 **95 条、95/95 OK**', True),
    ('count_assertion_removed', 'design_a17_review/REJECTED_A17.md',
     'prose', r'重建后 \*\*\d+ 条、\d+/\d+ OK\*\*', '重建后 **若干条**', True),
    ('bogus_nested_count', 'design_a16_review/Review.md',
     'prose', r'嵌套 packet manifest \d+/\d+ OK', '嵌套 packet manifest 44/44 OK', True),
    ('wrong_registration_count', 'design_a16_review/Review.md',
     'prose', r'manifest 实际登记 \d+ 项', 'manifest 实际登记 55 项', True),
    ('wrong_rebuilt_count', 'design_a17_review/REJECTED_A17.md',
     'prose', r'重建后 \*\*\d+ 条、\d+/\d+ OK\*\*', '重建后 **44 条、44/44 OK**', True),
    ('wrong_original_count', 'design_a17_review/REJECTED_A17.md',
     'prose', r'\*\*重建前的原始 \d+ 条 manifest 路径表\*\*',
     '**重建前的原始 43 条 manifest 路径表**', True),
    # --- prose: the gate's OWN claimed counts -------------------------------
    ('wrong_gate_check_count', 'design_a17_review/REJECTED_A17.md',
     'prose', r'现 \*\*\d+ 项、\d+/\d+ OK\*\*', '现 **91 项、91/91 OK**', True),
    ('wrong_mutation_count', 'design_a17_review/REJECTED_A17.md',
     'prose', r'\*\*\d+ 种变异\*\*全部被闸门抓住', '**7 种变异**全部被闸门抓住', True),
    # --- prose: historical-quote escape hatches -----------------------------
    ('retraction_marker_abused_for_wrong_count', 'design_a17_review/REJECTED_A17.md',
     'prose', r'(逐条比对)，', '逐条比对（97/97 OK)，', True),
    ('wrong_count_same_clause_as_historical_marker', 'design_a17_review/REJECTED_A17.md',
     'prose', r'(逐条比对)，', '逐条比对，88/88 OK', True),
    ('wrong_count_behind_early_version_marker', 'design_a16_review/Review.md',
     'prose', r'(manifest 实际登记 \d+ 项)，', r'\g<0>（77/77 OK），', True),
]


def run_gate(root: Path) -> tuple[int, str]:
    r = subprocess.run([sys.executable, str(root / GATE_REL)],
                       capture_output=True, text=True, cwd=str(root))
    return r.returncode, r.stdout


def a17_entry_count(root: Path) -> int:
    """The number of files the a17 manifest WILL have once rebuilt.

    Counted from the files on disk (excluding the manifest itself), NOT from
    the current manifest — during bootstrap the copy's manifest is rebuilt
    after the prose is synced, so the manifest still holds the pre-bootstrap
    count at that moment.
    """
    pkg = root / 'design_a17_review'
    return len([p for p in pkg.rglob('*')
                if p.is_file() and p.name != 'MANIFEST.sha256'])


def sync_copy_prose(root: Path) -> None:
    """Make the COPY's prose agree with the COPY's manifest entry count.

    The harness output file lives inside the a17 package, so the copy has one
    more file than the real package until the real manifest is rebuilt. The
    prose states that count, so it must be synced in the copy for the baseline
    to be green. Copy-local only.
    """
    n = a17_entry_count(root)
    for rel in ('design_a17_review/REJECTED_A17.md', 'design_a16_review/Review.md'):
        p = root / rel
        txt = p.read_text(encoding='utf-8')
        txt = re.sub(r'\*\*\d+ 条、\d+/\d+ OK\*\*',
                     f'**{n} 条、{n}/{n} OK**', txt)
        p.write_text(txt, encoding='utf-8')


def bootstrap_copy(root: Path, n: int) -> None:
    """Give the COPY a self-consistent gate baseline (copy-local only).

    The copy ALWAYS gets a freshly written placeholder for the harness output,
    even when the real package already has one: the real file records the
    PREVIOUS run's results, and the copy's baseline must not inherit them
    (a stale "19/22 caught" would make the baseline red before any mutation
    is applied).
    """
    out = root / OUT_REL
    out.write_text(json.dumps({
        'harness': 'tools/mutation_test.py',
        'gate': GATE_REL,
        'positive_control': 'bootstrap',
        'total_mutations': n,
        'caught': n,
        'all_caught': True,
        'mutations': [{'name': f'bootstrap_{i}', 'caught': True, 'first_failure': ''}
                      for i in range(n)],
    }, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    # ORDER MATTERS: sync the prose to the copy's file count FIRST, then
    # rebuild the copy's manifest — otherwise the manifest's digests for the
    # two prose files are stale by construction.
    sync_copy_prose(root)
    subprocess.run([sys.executable, str(root / 'tools/rebuild_manifest.py'),
                    str(root / 'design_a17_review')], capture_output=True, text=True,
                   cwd=str(root))


def apply_mutation(root: Path, name: str, rel: str, kind: str, pattern, replacement):
    """Returns a callable that restores the file byte-for-byte."""
    p = root / rel
    if kind == 'delete':
        assert p.exists(), f'{name}: file to delete does not exist: {rel}'
        original = p.read_bytes()
        p.unlink()
        return lambda: p.write_bytes(original)
    if kind == 'append':
        # the target may not exist yet (the "add an unregistered file" case)
        original = p.read_bytes() if p.exists() else None
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open('a', encoding='utf-8') as f:
            f.write(replacement)

        def _restore_append():
            if original is None:
                p.unlink(missing_ok=True)
            else:
                p.write_bytes(original)
        return _restore_append
    original = p.read_bytes()
    text = original.decode('utf-8')
    if kind == 'prose':
        new_text, n = re.subn(pattern, replacement, text, count=1)
        assert n == 1, f'{name}: pattern did not match in {rel}: {pattern}'
    else:
        assert pattern in text, f'{name}: target text not found in {rel}'
        new_text = text.replace(pattern, replacement, 1)
    p.write_text(new_text, encoding='utf-8')
    return lambda: p.write_bytes(original)


def main() -> int:
    n_declared = len(MUTATIONS)
    results = []
    with tempfile.TemporaryDirectory(prefix='a17-mut-') as tmp:
        root = Path(tmp) / 'repo'
        shutil.copytree(REPO, root, symlinks=True,
                        ignore=shutil.ignore_patterns('.git', '__pycache__'))

        bootstrap_copy(root, n_declared)
        code, out = run_gate(root)
        if code != 0:
            print('BASELINE FAILED — copy could not be made self-consistent:',
                  file=sys.stderr)
            print(out[-3000:], file=sys.stderr)
            return 1
        control_pass = out.strip().splitlines()[0]

        for name, rel, kind, pattern, replacement, rebase in MUTATIONS:
            restore = apply_mutation(root, name, rel, kind, pattern, replacement)
            try:
                if rebase:
                    # make the copy's manifest agree with the mutated tree, so
                    # the digest gate cannot fire and only the mutation's
                    # INTENDED gate can catch it
                    subprocess.run([sys.executable, str(root / 'tools/rebuild_manifest.py'),
                                    str(root / 'design_a17_review')],
                                   capture_output=True, text=True, cwd=str(root))
                code, out = run_gate(root)
                caught = code != 0
                detail = ''
                if caught:
                    for ln in out.splitlines():
                        if ln.startswith('  FAIL:'):
                            detail = ln.strip()[:160]
                            break
            finally:
                restore()
            results.append({'name': name, 'caught': caught, 'first_failure': detail})

        code, out = run_gate(root)
        if code != 0:
            print('RESTORE CONTROL FAILED — tree did not return to a passing state:',
                  file=sys.stderr)
            print(out[-3000:], file=sys.stderr)
            return 1

    n = len(results)
    n_caught = sum(1 for r in results if r['caught'])
    tree = ast.parse(Path(__file__).read_text(encoding='utf-8'))
    declared = None
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(
                getattr(t, 'id', None) == 'MUTATIONS' for t in node.targets):
            declared = len(node.value.elts)
    assert declared == n, f'MUTATIONS list length mismatch: {declared} vs {n}'

    payload = {
        'harness': 'tools/mutation_test.py',
        'gate': GATE_REL,
        'positive_control': control_pass,
        'total_mutations': n,
        'caught': n_caught,
        'all_caught': n_caught == n,
        'mutations': results,
    }
    (REPO / OUT_REL).write_text(json.dumps(payload, ensure_ascii=False, indent=1) + '\n',
                                encoding='utf-8')

    print(f'mutations: {n_caught}/{n} caught')
    for r in results:
        mark = 'OK  ' if r['caught'] else 'MISS'
        print(f'  {mark} {r["name"]}' + (f'  [{r["first_failure"]}]' if r['first_failure'] else ''))
    print(f'wrote {OUT_REL}')
    print('NOTE: rebuild design_a17_review/MANIFEST.sha256 (the output file is '
          'part of that package) and re-run reconcile_records.py.')
    return 0 if n_caught == n else 1


if __name__ == '__main__':
    sys.exit(main())

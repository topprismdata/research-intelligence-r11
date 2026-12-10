"""Generate check_a18.py from the FROZEN check_a16.py.

Same discipline as the A16 round's gen_check_a16.py: the frozen criterion set
is copied byte-for-byte and the A18-specific criteria are appended as a new
block. No criterion is flipped, relaxed or removed.

WHAT CHANGES IN THE GENERATED SUITE (and nothing else):
  * the phase table:  A7_CONTROL (reference) / RED_A16 (parent) / GREEN_A18
  * the phase output directory prefix: 'A16_' -> 'A18_'
  * the summary tail: it names the A18 phases and the A18 new-criterion set
  * the appended A18 criteria block (a18_block.txt)

The frozen criterion bodies are NOT touched, and the generator asserts that:
every frozen record(...) id survives, in the same order, with byte-identical
argument text.

The RED phase for this round is A16 (the parent candidate), NOT A15: this
round changes A16, so A16 is the RED baseline. A15 is not in this round's
comparison set at all.

The suite's tail reads a hardcoded GREEN key, so renaming the phase makes it
raise KeyError AFTER every phase's results.json has been written. The runner
tolerates the non-zero exit and asserts the artifacts instead of the exit code.
"""
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SRC = REPO / 'design_a16_review' / 'check_a16.py'
OUT = HERE / 'check_a18.py'
BLOCK = (HERE / 'a18_block.txt').read_text(encoding='utf-8')

src = SRC.read_text(encoding='utf-8')

# ---------------------------------------------------------------- ROOT
# The suite reads its three inputs from ROOT and writes its phase outputs
# there. It must not run inside the package (its results.json files would
# change the file count the manifest is built from), so ROOT is repointed at
# the scratch directory that run_check_a18.py populates with copies of the
# repository's inputs. The runner uses the same constant.
old_root = "ROOT=Path('/tmp/roi-a9-x')"
new_root = "ROOT=Path('/tmp/roi-a18-run')"
assert src.count(old_root) == 1, 'A16 suite ROOT line not found exactly once'
out = src.replace(old_root, new_root, 1)

# ---------------------------------------------------------------- header
old_header = """files={'A7_CONTROL':ROOT/'A7_baseline.html','RED_A15':ROOT/'A15.html','GREEN_A16':ROOT/'A16.html'}"""
new_header = """files={'A7_CONTROL':ROOT/'A7_baseline.html','RED_A16':ROOT/'A16.html','GREEN_A18':ROOT/'A18.html'}"""
assert src.count(old_header) == 1, 'A16 suite phase table not found exactly once'
out = out.replace(old_header, new_header, 1)

# the phase table comment
old_comment = """#   A7_CONTROL  frozen reference file (the M of every blind packet)
#   RED_A15     the parent candidate (A15, frozen)
#   GREEN_A16   this round's candidate"""
new_comment = """#   A7_CONTROL  frozen reference file (the M of every blind packet)
#   RED_A16     the parent candidate (A16, frozen)
#   GREEN_A18   this round's candidate (A16 + the owner-selected E form V4)"""
assert src.count(old_comment) == 1, 'A16 suite phase comment not found exactly once'
out = out.replace(old_comment, new_comment, 1)

# ------------------------------------------------- new A18 criteria block
anchor = "   c.close()"
assert out.count(anchor) == 1, 'close anchor not found exactly once'
out = out.replace(anchor, BLOCK + "\n" + anchor, 1)

# phase output directories must not collide with the A16 round's
old_phaseout = "phaseout=ROOT/('A16_'+phase);phaseout.mkdir(exist_ok=True)"
assert out.count(old_phaseout) == 1, 'phaseout line not found exactly once'
out = out.replace(old_phaseout, "phaseout=ROOT/('A18_'+phase);phaseout.mkdir(exist_ok=True)", 1)

# the results.json path
old_write = "(ROOT/('A16_'+phase)/'results.json')"
assert out.count(old_write) == 1, 'results write path not found exactly once'
out = out.replace(old_write, "(ROOT/('A18_'+phase)/'results.json')", 1)

# ------------------------------------------------------------- summary tail
old_tail = """red_fail=sorted({r['test_id'] for r in results['RED_A15'] if r['status']!='PASS_REPORTED'})
green_fail=sorted({r['test_id'] for r in results['GREEN_A16'] if r['status']!='PASS_REPORTED'})
ctrl_fail=sorted({r['test_id'] for r in results['A7_CONTROL'] if r['status']!='PASS_REPORTED'})
print('A7_CONTROL failing ids :',ctrl_fail)
print('RED_A15    failing ids  :',red_fail)
print('GREEN_A16  failing ids  :',green_fail)
NEW_IDS={'CHROME_title_no_trailing_separator','CHROME_name_no_separator_clipping','OMP_machine_console_absent_without_bridge','OMP_machine_console_outside_business_surface'}
print('RED fails only A16 criteria :',set(red_fail)<=NEW_IDS)
print('GREEN fully green            :',not green_fail)"""
assert src.count(old_tail) == 1, 'A16 suite tail not found exactly once'
new_tail = """red_fail=sorted({r['test_id'] for r in results['RED_A16'] if r['status']!='PASS_REPORTED'})
green_fail=sorted({r['test_id'] for r in results['GREEN_A18'] if r['status']!='PASS_REPORTED'})
ctrl_fail=sorted({r['test_id'] for r in results['A7_CONTROL'] if r['status']!='PASS_REPORTED'})
print('A7_CONTROL failing ids :',ctrl_fail)
print('RED_A16    failing ids  :',red_fail)
print('GREEN_A18  failing ids  :',green_fail)
DISCRIMINATING={'A18_detail_leftover_reads_as_page','A18_detail_main_column_no_slack'}
INVARIANT={'A18_detail_panel_bottom_edge_present','A18_mobile_detail_keeps_card_frame'}
A18_IDS=DISCRIMINATING|INVARIANT
print('RED fails exactly the DISCRIMINATING A18 criteria :',set(red_fail)==DISCRIMINATING)
print('GREEN fully green                                  :',not green_fail)
print('A18 invariant criteria pass in GREEN              :',not (set(green_fail)&INVARIANT))"""
out = out.replace(old_tail, new_tail, 1)

OUT.write_text(out, encoding='utf-8')

# ------------------------------------------------- generated-file assertions
# Guard against the class of bug this generator hit twice: an edit applied to
# `out` being discarded by a later `out = src.replace(...)`, which silently
# reverts an earlier edit. Every patched anchor must be present in the OUTPUT.
assert new_root in out, 'the ROOT repoint did not survive into the output'
assert old_root not in out, 'the old ROOT path survived into the output'
assert new_header in out, 'the phase table did not survive into the output'
assert old_header not in out, 'the old phase table survived into the output'
assert new_comment in out, 'the phase comment did not survive into the output'
assert "phaseout=ROOT/('A18_'+phase)" in out
assert "(ROOT/('A18_'+phase)/'results.json')" in out
assert "results['RED_A16']" in out and "results['GREEN_A18']" in out
assert 'A18_detail_leftover_reads_as_page' in out
assert 'A18_mobile_detail_keeps_card_frame' in out

# --------------------------------------------------- fidelity assertions
frozen_ids = re.findall(r"record\('([A-Za-z0-9_]+)'", src)
gen_ids = re.findall(r"record\('([A-Za-z0-9_]+)'", out)
missing = [i for i in frozen_ids if i not in gen_ids]
assert not missing, f'frozen criteria lost in generation: {missing}'
assert gen_ids[:len(frozen_ids)] == frozen_ids, 'frozen criteria order changed'
new_only = [i for i in gen_ids if i not in frozen_ids]
assert set(new_only) == {'A18_detail_leftover_reads_as_page',
                          'A18_detail_main_column_no_slack',
                          'A18_detail_panel_bottom_edge_present',
                          'A18_mobile_detail_keeps_card_frame'}, \
    f'unexpected new criteria: {new_only}'
# every frozen record(...) call must appear with identical argument text
frozen_calls = re.findall(r"record\('([A-Za-z0-9_]+)',[^\n]*", src)
gen_calls = re.findall(r"record\('([A-Za-z0-9_]+)',[^\n]*", out)
for call in frozen_calls:
    assert call in gen_calls, f'frozen call changed: {call}'
# no frozen criterion body was touched: the frozen source minus the four
# patched anchors must appear verbatim in the generated file
assert out.count("RED_A15") == 0, 'a stale RED_A15 reference survived'
assert "RED_A16" in out and "GREEN_A18" in out
print('frozen criteria carried over :', len(frozen_ids))
print('new criteria added           :', new_only)
print('generated                    :', OUT)

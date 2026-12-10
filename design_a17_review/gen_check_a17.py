"""Generate check_a17.py from the frozen check_a16.py.

Same discipline as gen_check_a16.py (which generated check_a16.py from the
frozen check_a15.py):

  * the phase table is rewritten for the A17 round;
  * every frozen criterion block is copied byte-for-byte;
  * the A17-specific criterion is appended as a new block;
  * the generator ASSERTS that no frozen criterion id was lost, that their
    order is unchanged, and that every frozen record(...) call text is
    untouched.

The id extractor accepts BOTH call shapes:
    record('NAME', some_case_function)
    record('NAME', lambda: ...)
A regex that only accepts the first shape silently undercounts the frozen set
(it reported "30 frozen, 0 lost" when the truth was 35 frozen, 0 lost).
"""
import re
from pathlib import Path

SRC = Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a16_review/check_a16.py')
OUT = Path('/tmp/roi-a17-x/check_a17.py')
A17_BLOCK = Path('/tmp/roi-a17-x/a17_block.txt').read_text(encoding='utf-8')

src = SRC.read_text(encoding='utf-8')

# ---------------------------------------------------------------- header
old_header = """files={'A7_CONTROL':ROOT/'A7_baseline.html','RED_A15':ROOT/'A15.html','GREEN_A16':ROOT/'A16.html'}"""
new_header = """#   A7_CONTROL  frozen reference file (the M of every blind packet)
#   RED_A16     the parent candidate (A16)
#   GREEN_A17   this round's candidate (A16 + the #20 width rebalance)
files={'A7_CONTROL':ROOT/'A7_baseline.html','RED_A16':ROOT/'A16.html','GREEN_A17':ROOT/'A17.html'}"""
assert src.count(old_header) == 1, 'A16 suite phase table not found exactly once'
out = src.replace(old_header, new_header, 1)

# also repoint the output root of the phase dirs if the A16 script writes them
out = out.replace("A16_'+phase", "A17_'+phase")
out = out.replace("A16_A7_CONTROL", "A17_A7_CONTROL")
out = out.replace("A16_RED_A15", "A17_RED_A16")
out = out.replace("A16_GREEN_A16", "A17_GREEN_A17")

# ------------------------------------------------- new A17 criterion block
# insert the new block right before the phase-loop tail (after the last record)
marker = "   c.close()\n  results[phase]=phase_results"
assert out.count(marker) == 1, 'phase-tail marker not found exactly once'
out = out.replace(marker, A17_BLOCK + "\n" + marker, 1)

# ------------------------------------------------- fidelity assertions
def ids(text):
    """Criterion ids in source order; accepts named-function AND lambda bodies."""
    seen, res = set(), []
    for m in re.finditer(r"record\(\s*'([^']+)'\s*,", text):
        if m.group(1) not in seen:
            seen.add(m.group(1))
            res.append(m.group(1))
    return res


def calls(text):
    """Full record(...) call texts, for byte comparison."""
    return re.findall(r"record\(\s*'[^']+'\s*,[^\n]*", text)


src_ids, out_ids = ids(src), ids(out)
missing = [i for i in src_ids if i not in set(out_ids)]
assert not missing, f'frozen criteria lost in generation: {missing}'

src_set, out_set = set(src_ids), set(out_ids)
new_ids = [i for i in out_ids if i not in src_set]
assert new_ids == ['CHROME_detail_main_column_slack'], f'unexpected new criteria: {new_ids}'

# every frozen record(...) call must appear unchanged in the output
out_calls = calls(out)
for c in calls(src):
    assert c in out_calls, f'frozen call changed: {c}'

# frozen criterion order must be preserved (new one appended at the end)
assert out_ids[:len(src_ids)] == src_ids, 'frozen criteria order changed'

# the frozen criterion SOURCE BODIES must be byte-identical
def bodies(text):
    out = {}
    for m in re.finditer(r"def (\w+_case)\(", text):
        name = m.group(1)
        i = text.find('{', m.end())
        depth, j = 0, i
        while j < len(text):
            if text[j] == '{':
                depth += 1
            elif text[j] == '}':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out[name] = text[i:j + 1]
    return out


sb, ob = bodies(src), bodies(out)
drift = [k for k, v in sb.items() if k in ob and ob[k] != v]
assert not drift, f'frozen case bodies drifted: {drift}'

# the known transcription trap must not reappear
assert 'elementByPoint' not in out, 'elementByPoint (nonexistent API) present'

OUT.write_text(out, encoding='utf-8')
print(f'frozen criteria carried over : {len(src_ids)}')
print(f'new criteria                 : {new_ids}')
print(f'frozen case bodies           : byte-identical ({len(sb)} cases, 0 drift)')
print(f'frozen record() calls        : unchanged')
print(f'elementFromPoint occurrences : {out.count("elementFromPoint")}')
print(f'written                      : {OUT}')

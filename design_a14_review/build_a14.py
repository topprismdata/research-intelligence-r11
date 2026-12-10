"""Build A14 = A13 + the three measured fixes from the A13 advisor ledger
(/tmp/roi-a9-x/a14_ledger.md).

Gate status: the 9.00 / 8.5 threshold was approved by the user on 2026-12-06;
A13 scored 8.82 (3-advisor mean) => FAILED the gate. A14 targets the three
advisor deductions that measured as REAL:

  1. detail reading path jumps between columns  (advisor B, D2)
     A13's main `.a-detail-content` is a 2-column grid in ROW-major flow, so the
     narrative order (qualification -> deadline -> date basis -> source ->
     recheck -> event nodes) is read as three horizontal pairs. A14 scopes the
     two-column grid to the main content (`:has(.a-facts)`) and fills it
     column-major with 3 explicit rows, so the DOM order (which already is the
     narrative order) reads down the left column, then down the right.
  2. the "open local record" button is glued to the 市场状态 field (advisor B, D4)
     The A12 payload's `.a-detail-content{grid-template-columns:1fr 1fr}` also
     matched the 463px RIGHT RAIL, splitting it into 2 x 205.7px columns: the
     CTA landed in row 3 column 1 (top y516) immediately under 市场状态 (bottom
     y515). A14 restores the rail to a single column, so the CTA sits at the
     end of the rail.
  3. a leading '·' at the start of a title line (advisor B, D2)
     One occurrence at 1024 (pre-existing: A12 measures the same). A14 joins
     the space before '·' to the preceding word with U+2060 WORD JOINER in the
     list title, so the break can only happen after '·'.

Not changed (measured, decided):
  * the next-step column stays at the 3-line clamp (user decision 2026-12-06);
    the frozen criterion `CHROME_next_step_clamped_3_lines` is NOT flipped.
  * the 查看证据 action links: all 24 rows share one left edge (spread 0) -> the
    "ragged" claim is not supported.
  * the 1024 boundary footnote stays below the fold (the truthfulness boundary
    is already carried by the always-visible HOLD banner).
"""
from pathlib import Path
import re
import hashlib

SRC = Path('/tmp/roi-a9-x/A13.html')
OUT = Path('/tmp/roi-a9-x/A14.html')

a13 = SRC.read_text(encoding='utf-8')

# ------------------------------------------------- enumerated CSS edits
CSS_REPLACEMENTS = [
    # 1 + 2. scope the two-column detail grid to the main content and let the
    #      narrow right rail fall back to a single column.
    ('.design-a .a-page .a-detail-content{display:grid;'
     'grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 16px;align-content:start}\n',
     '.design-a .a-page .a-detail-content:has(.a-facts){display:grid;'
     'grid-template-columns:minmax(0,1fr) minmax(0,1fr);grid-template-rows:repeat(3,auto);'
     'grid-auto-flow:column;gap:0 16px;align-content:start}\n'
     '.design-a .a-page .a-detail-content:not(:has(.a-facts)){display:block;'
     'grid-template-columns:none;grid-auto-flow:row}\n', 1),
]

# ------------------------------------------------- enumerated JS edits
EDITS = [
    # 3a. the title helper: join the space before '·' to the preceding word so
    #     the separator can never start a line.
    ('function A_rows(rows,home=false){',
     "const A_title=s=>E(s).replace(/(\\s)·/g,'$1\\u2060·');\n"
     'function A_rows(rows,home=false){'),
    # 3b. use it for the visible title text in the list (the only place the
    #     title wraps). The title attribute (tooltip) keeps the plain string.
    ('aria-pressed="${(home?\'O002\':A_selected)===o.opportunity_id}" '
     'onclick="${home?`A_fromHome(\'${o.opportunity_id}\')`:`A_pick(\'${o.opportunity_id}\')`}">'
     '${E(o.name)}</button>',
     'aria-pressed="${(home?\'O002\':A_selected)===o.opportunity_id}" '
     'onclick="${home?`A_fromHome(\'${o.opportunity_id}\')`:`A_pick(\'${o.opportunity_id}\')`}">'
     '${A_title(o.name)}</button>'),
]

ms = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', a13, re.S))
assert len(ms) == 2, 'expected exactly two script blocks'
script2 = ms[1].group(1)

m = re.search(r'(A8_style\.textContent=)(.*?)(;document\.head\.appendChild)', script2, re.S)
assert m, 'A8_style CSS literal not found'
old_literal = m.group(2)
assert old_literal.startswith("'") and old_literal.endswith("'"), 'unexpected literal form'
css = old_literal[1:-1].replace('\\n', '\n')
assert repr(css) == old_literal, 'payload decode is not lossless (repr round-trip mismatch)'


def rules_only(text):
    """Strip CSS comments so assertions test declarations, not prose."""
    return re.sub(r'/\*.*?\*/', '', text, flags=re.S)


for old, new, count in CSS_REPLACEMENTS:
    n = css.count(old)
    assert n == count, f'CSS replace count {n} (expected {count}): {old[:70]!r}'
    css = css.replace(old, new)

# the header comment must describe the A14 payload
old_header = ('/* A13 payload - ROI R12 A-iteration.\n'
              '   Base: A10 shared-chrome remediation.\n'
              '   A13 (user-approved 2026-12-05):\n'
              '   - empty state keeps the 2-column grid; the preview shows the\n'
              '     "not selected yet" placeholder (A_selected is null when the\n'
              '     filter matches nothing, so no stale record can be shown).\n'
              '   - next-step column: 3-line clamp restored (head A7 rule clamp 3 /\n'
              '     max-height 54px); the full text stays reachable in the title tooltip.\n'
              '   - word-break:normal restores A7 CJK breaking (keep-all made CJK chunks\n'
              '     unbreakable and pushed punctuation to line starts).\n'
              '   - col-3 .a-sub: text-wrap:balance evens out the 2 clamped lines.\n'
              '   Retained from A10: 2px/-2px inset focus ring, scroll-margin,\n'
              '   return-focus, chrome density, filter bar, tab/mode tokens. */')
new_header = ('/* A14 payload - ROI R12 A-iteration.\n'
              '   Base: A13 (user-approved 2026-12-05: empty-state flip, 3-line\n'
              '   next-step clamp) + the three advisor deductions measured as real:\n'
              '   - detail two-column flow scoped to the main content (:has(.a-facts)),\n'
              '     filled column-major over 3 rows so the reading path does not jump\n'
              '     between columns; the narrow right rail returns to a single column\n'
              '     so the "open local record" button sits at the end of the rail.\n'
              '   - (title word-joiner lives in the adapter JS, not here)\n'
              '   Retained from A13/A10: empty-state placeholder, 3-line next-step clamp,\n'
              '   word-break:normal, col-3 text-wrap:balance, 2px/-2px inset focus ring,\n'
              '   scroll-margin, return-focus, chrome density, filter bar, tokens. */')
assert css.count(old_header) == 1, 'A13 payload header not found exactly once'
css = css.replace(old_header, new_header)

# ------------------------------------------------------------ assertions
r = rules_only(css)
assert '.a-detail-content:has(.a-facts)' in r, 'scoped detail rule missing'
assert '.a-detail-content:not(:has(.a-facts))' in r, 'rail single-column rule missing'
assert 'grid-auto-flow:column' in r, 'column-major flow missing'
assert r.count('.a-detail-content:has(.a-facts){display:grid;'
               'grid-template-columns:minmax(0,1fr) minmax(0,1fr)') == 1, 'scoped detail grid missing'
assert '.a-page .a-detail-content{display:grid' not in r, 'unscoped detail rule must be gone'

new_literal = repr(css)
script2 = script2.replace(old_literal, new_literal, 1)

for old, new in EDITS:
    n = script2.count(old)
    assert n == 1, f'edit anchor count {n} (expected 1): {old[:60]!r}'
    script2 = script2.replace(old, new, 1)

# the helper must be referenced exactly once (the list title)
assert script2.count('A_title(o.name)') == 1, 'A_title must be used once'
assert script2.count('const A_title=') == 1, 'A_title must be defined once'

# ----------------------------------------------------------- assemble
out = a13[:ms[1].start(1)] + script2 + a13[ms[1].end(1):]

# ------------------------------------------------------ byte-scope proof
ms_out = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', out, re.S))
assert len(ms_out) == 2
assert out[:ms_out[1].start(1)] == a13[:ms[1].start(1)], 'bytes before script #2 changed'
assert out[ms_out[1].end(1):] == a13[ms[1].end(1):], 'bytes after script #2 changed'
assert ms_out[0].group(1) == ms[0].group(1), 'script #1 must stay byte-identical'
assert out != a13

OUT.write_text(out, encoding='utf-8')
print('A13 sha256', hashlib.sha256(a13.encode()).hexdigest())
print('A14 sha256', hashlib.sha256(out.encode()).hexdigest())
print('script #1 byte-identical   : YES')
print('CSS replacements           :', len(CSS_REPLACEMENTS))
print('JS edits applied           :', len(EDITS))
print('bytes outside script #2     : IDENTICAL')

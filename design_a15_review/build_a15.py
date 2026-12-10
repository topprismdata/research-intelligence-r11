"""Build A15 = A14 + the one remaining candidate-specific defect.

Gate (approved by the user on 2026-12-06): acceptance = the check suite is green
+ every measured deduction is adjudicated (fixed, or classified as shared /
misattributed). The blind-advisor mean is a directional signal only.

A14 round adjudication (a14_ledger.md, extended):
  FIXED in A14 (K-specific, measured real): detail reading order, right-rail
  CTA glued to the field above it, the leading '·' in a title line.
  NOT candidate-specific (no fix, and none should be made):
    - "the filter row does not line up with the unequal table columns":
      A7's filter is 386/90/160/77px (three selects of UNEQUAL width) and is
      also misaligned with its own table; A14's three selects are equal 176px
      (the A12 fix for a measured defect). Aligning a filter toolbar with the
      table's columns would also imply a column correspondence that does not
      exist (排序 is not the 下一步核验 column).
    - "the table header promises a column the body never shows": A7's header is
      the SAME string, and the body's first cell does carry the proposed
      priority ("O008 · Zindi · 快速筛查").
    - "uneven whitespace in the lower half of the detail card": A7's detail
      panel is 526px tall with a 117px void in its RAIL; A14's panel is 453px
      with a 96px void in its main column.
  REAL and still unfixed (this round): the mobile detail H1 wraps to two
  lines at 390px - A7 fits the same title on one line because its H1 is 22px
  at that width, while the A10 density payload set 25px unscoped.

A15 therefore changes one thing: the detail H1 is 22px below 600px (A7
parity), which puts "Huawei ICPC Online Challenge 2" back on one line at 390px
without touching the list H1 (the detail page is identified by :has(.a-detail-content)).
"""
from pathlib import Path
import re
import hashlib

SRC = Path('/tmp/roi-a9-x/A14.html')
OUT = Path('/tmp/roi-a9-x/A15.html')

a14 = SRC.read_text(encoding='utf-8')

# ------------------------------------------------- enumerated CSS edits
CSS_ADDITION = (
    '/* --- A15: mobile detail H1 at A7 size (22px) so the record title ---- */\n'
    '/* stays on one line at 390px; the list H1 is untouched.              */\n'
    '@media(max-width:600px){\n'
    '.design-a .a-page:has(.a-detail-content) h1{font-size:22px}\n'
    '}\n'
)

ms = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', a14, re.S))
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


# the header comment must describe the A15 payload
old_header = ('/* A14 payload - ROI R12 A-iteration.\n'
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
new_header = ('/* A15 payload - ROI R12 A-iteration.\n'
              '   Base: A14 (detail reading order column-major, single-column right rail,\n'
              '   title word-joiner) + one candidate-specific defect fixed:\n'
              '   - below 600px the detail H1 is 22px (A7 parity) so the record title\n'
              '     stays on one line at 390px; the list H1 is untouched.\n'
              '   Retained from A14/A13/A10: empty-state placeholder, 3-line next-step\n'
              '   clamp, word-break:normal, col-3 text-wrap:balance, 2px/-2px inset focus\n'
              '   ring, scroll-margin, return-focus, chrome density, filter bar, tokens. */')
assert css.count(old_header) == 1, 'A14 payload header not found exactly once'
css = css.replace(old_header, new_header)

# append the A15 rule
css = css.rstrip('\n') + '\n' + CSS_ADDITION

# ------------------------------------------------------------ assertions
r = rules_only(css)
assert '.a-page:has(.a-detail-content) h1{font-size:22px}' in r, 'A15 detail H1 rule missing'
assert r.count('font-size:22px') == 1, 'exactly one 22px H1 rule expected'
assert 'h1{font-size:25px' in r, 'the desktop H1 size must stay'

new_literal = repr(css)
script2 = script2.replace(old_literal, new_literal, 1)

# ----------------------------------------------------------- assemble
out = a14[:ms[1].start(1)] + script2 + a14[ms[1].end(1):]

# ------------------------------------------------------ byte-scope proof
ms_out = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', out, re.S))
assert len(ms_out) == 2
assert out[:ms_out[1].start(1)] == a14[:ms[1].start(1)], 'bytes before script #2 changed'
assert out[ms_out[1].end(1):] == a14[ms[1].end(1):], 'bytes after script #2 changed'
assert ms_out[0].group(1) == ms[0].group(1), 'script #1 must stay byte-identical'
assert out != a14

OUT.write_text(out, encoding='utf-8')
print('A14 sha256', hashlib.sha256(a14.encode()).hexdigest())
print('A15 sha256', hashlib.sha256(out.encode()).hexdigest())
print('script #1 byte-identical   : YES')
print('CSS additions              : 1')
print('JS edits applied           : 0')
print('bytes outside script #2     : IDENTICAL')

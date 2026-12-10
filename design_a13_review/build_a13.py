"""Build A13 = A12 + the A13 fixes (ROI R12 A-iteration, item 3).

Unconditional (measured on A12 with exp_a13.py):
  1. selected-row visibility - the selected row's bottom was cut by the
     table wrap (1440: 20px, 1024: ~286px). Fix = wrap-only scroll adjust
     (no scrollIntoView, so the P2/P3 __scrollIntoViewCalls==0 assertions
     stay satisfied).
  2. CJK line breaking - the payload's `word-break:keep-all` (an A8
     regression vs A7) made CJK chunks unbreakable, so overflow-wrap
     forced breaks that pushed punctuation to line starts. `normal`
     removes every punct-start (1440: 1->0, 1024: 3->0).
  3. col-3 orphan last line - `text-wrap:balance` on the 2-line clamped
     .a-sub evens the lines (orphans 3/5/3 -> 0 at 1440/1024/390).

User-approved (2026-12-05):
  4. empty state - keep the 2-column grid and show the "not selected yet"
     placeholder in the preview (A_selected is null when the filter
     matches nothing, so no stale record can be shown).
  5. next-step column - restore the 3-line clamp (head A7 rule: clamp 3 /
     max-height 54px); the full text stays reachable in the title tooltip.
"""
from pathlib import Path
import re
import hashlib

SRC = Path('/tmp/roi-a9-x/A12.html')
OUT = Path('/tmp/roi-a9-x/A13.html')

a12 = SRC.read_text(encoding='utf-8')

# ------------------------------------------------- enumerated CSS edits
# (old, expected count) - the payload is edited by exact literal.
CSS_DELETIONS = [
    # 4. empty state: drop the single-column collapse
    ('.design-a .a-page:has(.a-empty) .a-main{grid-template-columns:minmax(0,1fr)}\n', 1),
    # 4. empty state: drop the hidden stale preview
    ('.design-a .a-page:has(.a-empty) .a-main>#a-preview{display:none}\n', 1),
    # 5. next step: drop the filter-page unclamp (both media blocks)
    ('.design-a .a-page:has(.a-filter) .a-table td:nth-child(4) .a-row-next'
     '{display:block;overflow:visible;-webkit-line-clamp:none;max-height:none;text-wrap:balance}\n', 2),
    # 5. next step: drop the 4-line / 76px clamp so the head A7 clamp applies
    ('.design-a .a-page:not(:has(.a-filter)) .a-table td:nth-child(4) .a-row-next'
     '{-webkit-line-clamp:4;max-height:76px}\n', 1),
]

CSS_REPLACEMENTS = [
    # 2. keep-all -> normal (A7 behaviour)
    # 5b. text-wrap:balance is kept (A12 had it inside the unclamp rule; the
    #     clamp decision must not drop the line balancing, or the col-4
    #     orphan criterion regresses on the full text).
    ('.design-a .a-page .a-table td:nth-child(4) .a-row-next'
     '{word-break:keep-all;overflow-wrap:break-word;line-break:strict}\n',
     '.design-a .a-page .a-table td:nth-child(4) .a-row-next'
     '{word-break:normal;overflow-wrap:break-word;line-break:strict;text-wrap:balance}\n', 1),
]

CSS_ADDITION = (
    '/* --- A13: col-3 last line evens out inside the 2-line clamp ------- */\n'
    '.design-a .a-page .a-table td:nth-child(3) .a-sub{text-wrap:balance}\n'
)

# ------------------------------------------------- enumerated JS edits
EDITS = [
    # 1a. flag + list hook: after a fresh list render, pull the selected
    #     row into the wrap's visible area. The flag is consumed by the
    #     A_list call that A_back triggers, so the P2/P3 scroll restore
    #     is never overridden.
    ('function A_list(){let a=filterRows();',
     'var A_skipSelScroll=false;\n'
     'function A_list(){A_skipSelScroll?A_skipSelScroll=false:queueMicrotask(A_selScroll);'
     'let a=filterRows();'),
    # 1b. the scroll helper itself: wrap-only, no scrollIntoView.
    ('function A_filter(){',
     'function A_selScroll(){'
     "const w=document.getElementById('a-table-wrap');if(!w)return;"
     "const b=w.querySelector('.a-name[aria-pressed=\"true\"]');if(!b)return;"
     "const row=b.closest('tr');if(!row)return;"
     "const head=w.querySelector('thead');"
     'const wr=w.getBoundingClientRect(),rr=row.getBoundingClientRect();'
     'const top=head?head.getBoundingClientRect().bottom:wr.top;'
     'if(rr.bottom>wr.bottom-8)w.scrollTop+=rr.bottom-wr.bottom+8;'
     'else if(rr.top<top+8)w.scrollTop-=top-rr.top+8}'
     '\nfunction A_filter(){'),
    # 1c. filter hook: the selection can change with the result set.
    ('A_preview(A_rec());if(!agentClosed)renderAgent()}',
     'A_preview(A_rec());A_selScroll();if(!agentClosed)renderAgent()}'),
    # 1d. back hook: protect the saved scroll restore (P2/P3).
    ("function A_back(){\n  A_baseGo('opportunities');",
     "function A_back(){\n  A_skipSelScroll=true;\n  A_baseGo('opportunities');"),
]

ms = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', a12, re.S))
assert len(ms) == 2, 'expected exactly two script blocks'
script2 = ms[1].group(1)

m = re.search(r'(A8_style\.textContent=)(.*?)(;document\.head\.appendChild)', script2, re.S)
assert m, 'A8_style CSS literal not found'
old_literal = m.group(2)
assert old_literal.startswith("'") and old_literal.endswith("'"), 'unexpected literal form'
css = old_literal[1:-1].replace('\\n', '\n')
# the payload literal is a Python repr: prove the decode is lossless, so a
# silently mangled payload cannot reach the artifact
assert repr(css) == old_literal, 'payload decode is not lossless (repr round-trip mismatch)'


def rules_only(text):
    """Strip CSS comments so assertions test declarations, not prose."""
    return re.sub(r'/\*.*?\*/', '', text, flags=re.S)


for old, count in CSS_DELETIONS:
    n = css.count(old)
    assert n == count, f'CSS delete count {n} (expected {count}): {old[:70]!r}'
    css = css.replace(old, '')

for old, new, count in CSS_REPLACEMENTS:
    n = css.count(old)
    assert n == count, f'CSS replace count {n} (expected {count}): {old[:70]!r}'
    css = css.replace(old, new)

# the header comment must describe the A13 payload
old_header = ('/* A10 payload - ROI R12 A-iteration, item 1: shared-chrome remediation.\n'
              '   Carried over verbatim from A9 (frozen-criteria dependent):\n'
              '   empty-state single column + hidden stale preview, the 2px/-2px inset\n'
              '   focus ring, scroll-margin and return-focus. */')
new_header = ('/* A13 payload - ROI R12 A-iteration.\n'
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
assert css.count(old_header) == 1, 'A10 payload header not found exactly once'
css = css.replace(old_header, new_header)

# append the col-3 balance rule right after the col-4 breaking rule
anchor = ('.design-a .a-page .a-table td:nth-child(4) .a-row-next'
          '{word-break:normal;overflow-wrap:break-word;line-break:strict;text-wrap:balance}\n')
assert css.count(anchor) == 1
css = css.replace(anchor, anchor + CSS_ADDITION)

# ------------------------------------------------------------ assertions
r = rules_only(css)
assert ':has(.a-empty)' not in r, 'empty-state rules must be gone'
assert 'keep-all' not in r, 'keep-all must be gone'
assert '-webkit-line-clamp:4' not in r, '4-line clamp must be gone'
# the desktop unclamp must be gone; the mobile card layout keeps its own
# unclamp (max-width:600px) on purpose
assert r.count('-webkit-line-clamp:none') == 1, 'only the mobile unclamp may remain'
assert ('.design-a .a-page .a-table .a-row-next{display:block;overflow:visible;'
        '-webkit-line-clamp:none;max-height:none}') in r, 'mobile unclamp missing'
assert 'text-wrap:balance' in r and 'td:nth-child(3) .a-sub' in r
assert 'word-break:normal' in r

new_literal = repr(css)
script2 = script2.replace(old_literal, new_literal, 1)

for old, new in EDITS:
    n = script2.count(old)
    assert n == 1, f'edit anchor count {n} (expected 1): {old[:60]!r}'
    script2 = script2.replace(old, new, 1)

# ----------------------------------------------------------- assemble
out = a12[:ms[1].start(1)] + script2 + a12[ms[1].end(1):]

# ------------------------------------------------------ byte-scope proof
ms_out = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', out, re.S))
assert len(ms_out) == 2
assert out[:ms_out[1].start(1)] == a12[:ms[1].start(1)], 'bytes before script #2 changed'
assert out[ms_out[1].end(1):] == a12[ms[1].end(1):], 'bytes after script #2 changed'
assert ms_out[0].group(1) == ms[0].group(1), 'script #1 must stay byte-identical'
assert out != a12

OUT.write_text(out, encoding='utf-8')
print('A12 sha256', hashlib.sha256(a12.encode()).hexdigest())
print('A13 sha256', hashlib.sha256(out.encode()).hexdigest())
print('script #1 byte-identical   : YES')
print('CSS deletions/replacements :', len(CSS_DELETIONS), '/', len(CSS_REPLACEMENTS))
print('JS edits applied           :', len(EDITS))
print('bytes outside script #2     : IDENTICAL')

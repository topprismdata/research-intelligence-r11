"""Build A9 = A7 baseline + the A8 adapter script, with A9's revised CSS payload.

Discipline (same as build_a8.py):
  * A9 is derived from A7_baseline.html; only script block #2 differs.
  * A9 vs A8 differs ONLY inside the injected A8_style CSS literal
    (adapter lineage unchanged: same JS, same style element id).
  * A9 keeps A8's intended improvements: empty-state single column with the
    stale preview hidden, 2px inset focus ring, scroll-margin, return-focus.
  * A9 reverts A8's container-level frame geometry, which DOM-measurement
    (not inference) shows to be the single root cause of BOTH reported
    K-specific visual defects:

      A8 CSS (reverted in A9):
        .design-a .a-main{align-items:start;border-bottom:0;
                           box-shadow:inset 1px 0 var(--a-rule),
                                      inset -1px 0 var(--a-rule)}
        .design-a .a-main>.a-surface{align-self:start;min-width:0;
                                     border-bottom:1px solid var(--a-rule)}
        @media(max-width:900px){.design-a .a-main{box-shadow:inset ...}}

      Measured mechanism (DOM, 1440x900):
        - The container-level inset -1px 0 right edge is painted over the
          container's FULL height (261.2 -> 970.08 in the list view), while
          the opaque preview column only covers it down to its own content
          bottom (793.81). The exposed remainder is the dangling 1px stroke
          at x = viewport-27 (y 793->899 at 1440 list, 526->720 at 1024
          list, 829->848 on the home view).
        - Per-surface bottom borders land on two different baselines
          (home: queue 848.36 vs preview 830.05) because align-items:start
          lets the preview keep its content height, and the container's own
          border-bottom was removed. The 19px step plus the exposed stroke
          encloses an empty region that reads as an "empty bordered box".

      A9 (restored A7 frame geometry):
        - No container-level inset shadow, so nothing is painted past the
          shorter column's content bottom.
        - The container keeps its own 1px bottom border and the home grid
          keeps align-items:stretch, so the home columns close flush on ONE
          baseline (the geometry M=A7 was credited with by all 3 advisors).
        - The list view is governed by A7's existing
          .a-page:has(.a-filter) rules (align-items:start + per-surface
          1px bottom borders + central divider), so each column closes at
          its own content bottom, exactly as in A7, and the frozen A8
          criterion selected_dual_columns_natural_close (align=start,
          bottom delta > 0, both borders 1px, divider 1px) still holds.

  * A9's remaining A8 deltas versus A7 are exactly: min-width:0 on the
    surfaces, the empty-state single column + hidden stale preview, and the
    focus-ring / scroll-margin / return-focus rules.
"""
from pathlib import Path
import re, hashlib

SRC_A7 = Path('/tmp/roi-a8-x/A7_baseline.html')
SRC_A8 = Path('/tmp/roi-a8-x/A8.html')
OUT = Path('/tmp/roi-a9-x/A9.html')
OUT.parent.mkdir(parents=True, exist_ok=True)

a7 = SRC_A7.read_text(encoding='utf-8')
a8 = SRC_A8.read_text(encoding='utf-8')

# ---- the A9 CSS payload -------------------------------------------------
css_a9 = """
/* A9: keep A8's empty-state, focus-ring, scroll-margin and return-focus
   behaviour. Revert A8's container-level frame shadow and its forced
   align-items:start on the home grid: the container inset edge was painted
   past the shorter preview column (dangling 1px stroke) and the per-surface
   bottom borders landed on two different baselines (19px step on home).
   The A7 frame is restored: one container bottom rule, columns closing at
   their own content bottom, no edge painted past the content. */
.design-a .a-main>.a-surface{min-width:0}
.design-a .a-page:has(.a-empty) .a-main{grid-template-columns:minmax(0,1fr)}
.design-a .a-page:has(.a-empty) .a-main>#a-preview{display:none}
.design-a .a-page .a-table .a-name:focus-visible{outline:2px solid #176590;outline-offset:-2px;border-radius:2px;box-shadow:inset 0 0 0 1px rgba(23,101,144,.16)}
.design-a .a-page .a-table .a-name{scroll-margin:0}
.design-a .a8-return-focus{outline:2px solid #176590!important;outline-offset:-2px!important;box-shadow:inset 0 0 0 1px rgba(23,101,144,.16)!important}
"""

# ---- sanity: the payload we are reverting really carried the defect -----
m = re.search(r'(A8_style\.textContent=)(.*?)(;document\.head\.appendChild)', a8, re.S)
assert m, 'A8_style CSS literal not found'
old_literal = m.group(2)
assert 'inset -1px 0 var(--a-rule)' in old_literal, 'expected A8 container inset right edge'
assert '.a-main>.a-surface{align-self:start' in old_literal, 'expected A8 per-surface align-self'
assert '.a-empty' in css_a9 and 'a8-return-focus' in css_a9, 'A9 must keep A8 behaviour rules'

def rules_only(css):
    """Strip CSS comments so assertions test declarations, not prose."""
    return re.sub(r'/\*.*?\*/', '', css, flags=re.S)

new_literal = repr(css_a9)
assert 'align-items:start' not in rules_only(css_a9), 'A9 must not force align-items:start on .a-main'
assert 'inset -1px 0' not in rules_only(css_a9), 'A9 must not paint a container inset right edge'

ms_a8 = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', a8, re.S))
ms_a7 = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', a7, re.S))
assert len(ms_a8) == 2 and len(ms_a7) == 2

script2 = ms_a8[1].group(1)
assert old_literal in script2
script2_new = script2.replace(old_literal, new_literal, 1)

# rebuild from A7 baseline: replace only script #2
start, end = ms_a7[1].span(1)
out = a7[:start] + script2_new + a7[end:]

# ---- byte-scope assertions ---------------------------------------------
ms_out = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', out, re.S))
assert len(ms_out) == 2
assert ms_out[0].group(1) == ms_a7[0].group(1), 'script #1 must be byte-identical to A7'
assert out[:ms_out[1].start(1)] == a7[:ms_a7[1].start(1)], 'prefix outside script #2 changed'
assert out[ms_out[1].end(1):] == a7[ms_a7[1].end(1):], 'suffix outside script #2 changed'
assert out.replace(new_literal, old_literal, 1) == a8, 'A9 must differ from A8 only in the CSS payload'
assert script2_new.split('const A8_style=')[0] == script2.split('const A8_style=')[0], \
    'adapter JS must be byte-identical to A8'

OUT.write_text(out, encoding='utf-8')
print('A7  sha256', hashlib.sha256(a7.encode()).hexdigest())
print('A8  sha256', hashlib.sha256(a8.encode()).hexdigest())
print('A9  sha256', hashlib.sha256(out.encode()).hexdigest())
print('non-adapter bytes unchanged (A7 vs A9): YES')
print('adapter JS byte-identical (A8 vs A9): YES')
print('A9 vs A8 differ only in CSS payload: YES')

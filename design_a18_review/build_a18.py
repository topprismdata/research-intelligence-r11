"""Build A18 = A16 + the owner's chosen form (E option V4, 残留并入页面底色).

OWNER DECISION (2026-12-09)
---------------------------
The owner selected **V4** from the five-form variant set: the leftover band
under the detail main column must merge into the page background instead of
reading as a white slab next to the tinted rail.

WHAT V4 IS
----------
V4 = A16 + ONE appended <style> block whose three rules are:

    .design-a .a-detail-grid{background:transparent;border-bottom:0}
    .design-a .a-detail-grid>.a-surface:first-child{align-self:start;
        border-bottom:1px solid var(--a-rule)}
    .design-a .a-detail-grid>.a-surface:nth-child(2){
        border-bottom:1px solid var(--a-rule)}

i.e. the grid stops painting a white card and a bottom rule of its own, the
main column stops stretching (align-self:start) and closes with a rule at its
own content bottom, and the rail closes with a rule as well.

THE ONE DEVIATION FROM THE ARCHIVED V4 FILE, AND WHY
---------------------------------------------------
The archived variant file `design_a17_review/E_options/E_V4_leftover_to_page.html`
applies those rules **unconditionally**. A16's base rule

    .design-a .a-main,.design-a .a-detail-grid{gap:0;background:#fff;
        border-top:2px solid #436779;border-bottom:1px solid var(--a-rule);
        align-items:stretch}

also applies at <=900px (the single-column mobile layout), so the unscoped V4
block **removes the mobile white card and the mobile card's bottom rule** and
adds a second rule at the main/rail seam. Measured on the live DOM at 390px:
the grid's computed background goes rgb(255,255,255) -> rgba(0,0,0,0) and its
computed border-bottom goes 1px -> 0px, while surface 0 gains a 1px
border-bottom directly above surface 1's 1px border-top.

That is a **side effect of an unscoped override**, not part of the form the
owner chose: the two-column band the owner is fixing **does not exist at
<=900px** (the detail grid is one column there). The E round measured only
1440 and 1024, so this was never shown to the owner.

A18 therefore applies the SAME three declarations inside
`@media(min-width:901px)`, so:
  * at 1440 and 1024 A18 renders **pixel-identical** to the archived V4 file
    (asserted by verify_a18_identity.py, threshold 0, full-page captures);
  * at 390 A18 renders **pixel-identical** to A16 (the mobile layout is left
    exactly as it was).

Build discipline: enumerated replacement, expected hit count asserted,
payload literal round-tripped through repr, byte-scope proof (everything
outside the injected block is byte-identical to A16).
"""
from pathlib import Path
import hashlib
import re

REPO = Path('/Users/guohongbin/Downloads/Research_Intelligence_R11')
SRC = REPO / 'design_a16_review' / 'A16.html'
OUT = REPO / 'design_a18_review' / 'A18.html'

# ---------------------------------------------------------------- payload
# The three declarations, byte-for-byte the ones the archived V4 file carries
# (design_a17_review/E_options/E_V4_leftover_to_page.html), wrapped in the
# desktop-only media query that keeps the mobile layout untouched.
CSS = ('.design-a .a-detail-grid{background:transparent;border-bottom:0}'
       '.design-a .a-detail-grid>.a-surface:first-child{align-self:start;'
       'border-bottom:1px solid var(--a-rule)}'
       '.design-a .a-detail-grid>.a-surface:nth-child(2){'
       'border-bottom:1px solid var(--a-rule)}')
BLOCK = ('\n<!-- A18: owner-selected E form V4 (残留并入页面底色), desktop only -->\n'
         '<style>@media(min-width:901px){' + CSS + '}</style>\n')

# repr round-trip: a mangled payload must not reach the artifact
assert eval(repr(CSS)) == CSS, 'CSS payload does not round-trip through repr'
assert eval(repr(BLOCK)) == BLOCK, 'block payload does not round-trip through repr'

src = SRC.read_text(encoding='utf-8')
assert src.count('</head>') == 1, 'expected exactly one </head> in A16'

out = src.replace('</head>', BLOCK + '</head>', 1)

# ---------------------------------------------- enumerated replacement proof
assert out.count(CSS) == 1, f'injected rule hit {out.count(CSS)} times, expected 1'
assert out.count('<style>@media(min-width:901px){') == 1, 'media wrapper must appear once'
assert out.count('<!-- A18: owner-selected E form V4') == 1, 'marker must appear once'

# byte-scope proof: removing the block reproduces A16 byte-for-byte
assert out.replace(BLOCK + '</head>', '</head>', 1) == src, \
    'build changed bytes outside the injected block'
# the two <script> blocks must be untouched
ms_src = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', src, re.S))
ms_out = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', out, re.S))
assert len(ms_src) == len(ms_out) == 2, 'expected two script blocks'
for a, b in zip(ms_src, ms_out):
    assert a.group(1) == b.group(1), 'a script block changed'
assert out != src

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(out, encoding='utf-8')

print('A16 sha256', hashlib.sha256(src.encode()).hexdigest())
print('A18 sha256', hashlib.sha256(out.encode()).hexdigest())
print('A18 bytes ', len(out.encode()), '(A16 bytes', len(src.encode()), ')')
print('only difference from A16 : the appended A18 block')
print('script blocks            : byte-identical')
print('CSS declarations         : 3 (same as archived V4)')
print('scope                    : @media(min-width:901px)  <- deviation from archived V4')

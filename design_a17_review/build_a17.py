"""Build A17 = A16 + the #20 two-column width rebalance.

Decision of record: the owner chose "两栏宽度再平衡" for item #20 (the detail
main column's leftover whitespace).

Why a NEW candidate and not an edit of A16: A16's bytes are already the
source of the A16 blind-advisor packet (the 16 PNGs were captured from
A16.html). Editing A16 would invalidate that packet's provenance, so A17 is a
separate artifact whose parent is A16.

What changes (exactly one CSS declaration pair, inside the existing
@media(min-width:901px) block, so mobile is untouched):

  .a-detail-content:has(.a-facts){ ... grid-template-columns:minmax(0,1fr) minmax(0,1fr) ... }
  ->
  .a-detail-content:has(.a-facts){ ... grid-template-columns:minmax(0,1.35fr) minmax(0,.65fr) ... }

Why this ratio (measured, not guessed -- see item20_ruler.json / item20_sweep.json):
  the leftover whitespace in the MAIN column is a function of the INNER
  2-column grid only; the outer .a-detail-grid ratio barely moves it.

    inner ratio | main slack @1440 | @1024 | col2 width @1024
    -------------|------------------|--------|------------------
    1fr / 1fr    | 124              | 124    | 253   (baseline)
    1.2 / 0.8    | 104              | 88     | 202
    1.35 / 0.65  |  87              | 71     | 164   <-- chosen
    1.45 / 0.55  |  51              | 51     | 139
    1.5 / 0.5    |  51              | 44     | 126

  1.45/0.55 and 1.5/0.5 buy ~20px more but squeeze the second column to
  139/126px, where long Chinese lines wrap excessively. 1.35/0.65 cuts the
  main-column leftover by ~30% while keeping the narrow column readable.

Invariants asserted by this script:
  * the replaced rule occurs EXACTLY once in the parent (enumerated replacement)
  * the replacement string is byte-unique in the parent
  * everything OUTSIDE the replaced span is byte-identical to the parent
  * the mobile (max-width:900px) blocks are byte-identical to the parent
  * the produced file contains the new rule exactly once and the old one zero times
"""
import hashlib
import re
from pathlib import Path

SRC = Path('/tmp/roi-a9-x/A16.html')
DST = Path('/tmp/roi-a17-x/A17.html')

OLD = ('.design-a .a-page .a-detail-content:has(.a-facts){display:grid;'
       'grid-template-columns:minmax(0,1fr) minmax(0,1fr);'
       'grid-template-rows:repeat(3,auto);grid-auto-flow:column;gap:0 16px;align-content:start}')
NEW = ('.design-a .a-page .a-detail-content:has(.a-facts){display:grid;'
       'grid-template-columns:minmax(0,1.35fr) minmax(0,.65fr);'
       'grid-template-rows:repeat(3,auto);grid-auto-flow:column;gap:0 16px;align-content:start}')

src = SRC.read_text(encoding='utf-8')

# --- enumerated replacement: exactly one occurrence expected -------------
count = src.count(OLD)
assert count == 1, f'expected exactly 1 occurrence of the target rule, found {count}'
assert src.count(NEW) == 0, 'the new rule already exists in the parent'

i = src.index(OLD)
before, after = src[:i], src[i + len(OLD):]
out = before + NEW + after

# --- byte-scope proof ---------------------------------------------------
assert out[:i] == before, 'prefix drift'
assert out[i + len(NEW):] == after, 'suffix drift'
assert len(out) == len(src) - len(OLD) + len(NEW)

# the mobile media blocks must be untouched: compare every @media(max-width:900px) block
def media_blocks(text):
    return re.findall(r'@media\(max-width:900px\)\{.*?\n\}', text, re.S)


assert media_blocks(src) == media_blocks(out), 'a mobile media block changed'
assert out.count(NEW) == 1 and out.count(OLD) == 0

DST.parent.mkdir(parents=True, exist_ok=True)
DST.write_text(out, encoding='utf-8')

print('parent  sha256:', hashlib.sha256(src.encode()).hexdigest())
print('A17     sha256:', hashlib.sha256(out.encode()).hexdigest())
print('bytes outside the replaced span: IDENTICAL')
print('mobile @media(max-width:900px) blocks: IDENTICAL')
print(f'one declaration changed: grid-template-columns {OLD.split(";")[1].split(":")[1]} -> {NEW.split(";")[1].split(":")[1]}')

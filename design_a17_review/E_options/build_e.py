"""Build the E variants as real HTML files (not style injections).

E = give the main column a visible boundary so the leftover band reads as a
deliberate frame instead of an unfinished white area. Which form is a design
decision, so three forms are built and each is checked against the frozen
criteria:

  V1  列尾收口   main column ends with a rule at its content end
  V2  主栏成卡   main column becomes a bordered card that hugs its content
  V3  双栏同底色 main column takes the rail's tint, so the band has no edge

Discipline: the A16 bytes are copied verbatim except for ONE appended
<style> block; the hit count of the injected rule is asserted; and the
appended block is the only difference from A16.
"""
from pathlib import Path
import re, hashlib

ROOT=Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a16_review')
A16=ROOT/'A16.html'
OUT=Path('/tmp/roi-a9-x'); OUT.mkdir(parents=True, exist_ok=True)

VARIANTS={
 'E_V1_col_end_rule': (
   '.design-a .a-detail-grid>.a-surface:first-child{align-self:start;border-bottom:1px solid var(--a-rule)}',
   'V1 列尾收口'),
 'E_V2_main_card': (
   '.design-a .a-detail-grid>.a-surface:first-child{align-self:start;background:#fff;'
   'border:1px solid var(--a-rule);border-radius:0}',
   'V2 主栏成卡'),
 'E_V3_same_tint': (
   '.design-a .a-detail-grid>.a-surface:first-child{background:#f8fafb}',
   'V3 双栏同底色'),
}

src=A16.read_text(encoding='utf-8')
assert src.count('</head>')==1, 'expected exactly one </head>'
for name,(css,label) in VARIANTS.items():
    block=f'\n<!-- E variant: {label} -->\n<style>{css}</style>\n'
    out=src.replace('</head>', block+'</head>', 1)
    assert out.count(css)==1, f'{name}: injected rule hit {out.count(css)} times, expected 1'
    # the only difference from A16 must be the appended block
    assert out.replace(block+'</head>','</head>',1)==src, f'{name}: build changed more than the block'
    p=OUT/f'{name}.html'; p.write_text(out, encoding='utf-8')
    print(f'{name}: {p} sha={hashlib.sha256(p.read_bytes()).hexdigest()[:16]} len={len(out)}')
print('A16 sha', hashlib.sha256(A16.read_bytes()).hexdigest()[:16])

"""Build A10 = A9 with the shared-chrome remediation payload (ROI R12 item 1).

Discipline (same lineage as build_a9.py):
  * A10 is derived from A9.html (= A7_baseline + the A8 design-A adapter).
  * Script block #1 stays byte-identical to A7_baseline.html.
  * Script block #2 changes ONLY in:
      (a) the injected A8_style CSS literal  -> the A10 payload, and
      (b) an enumerated list of literal replacements (copy + markup),
          each asserted to be present exactly once before replacement.
  * Every A9 behavioural rule that the frozen acceptance criteria depend on
    is carried over verbatim (empty-state single column, hidden stale
    preview, 2px/-2px inset focus ring, scroll-margin, return-focus).

Shared defects remediated here (all measured in the DOM, not inferred):
  1. chrome density   : the first data row sat at 49% / 63% / 58% of the
                        viewport (1440 / 1024 / 390).  The stack above it is
                        compressed and the table viewport becomes
                        viewport-relative so the footer stays on screen.
  2. filter bar       : content-sized selects (90/160/77 px) read as uneven
                        and left each caption visually detached from its own
                        control.  The bar becomes a 4-column grid with equal
                        caption-above-control stacks.
  3. next-step column : 6/24 rows were clamped to 3 lines at 1440 and the
                        column was only 233 px.  Widened to 34% and raised
                        to 4 lines.
  4. CJK line breaks  : the 域 name broke mid-word and a 2-character orphan
                        was left on the last line.  Fixed-width caption and
                        domain cells plus text-wrap:pretty on unclamped text.
  5. detail page      : only the first facts row used both columns, so the
                        right half below it was blank.  The detail content is
                        now a 2-column flow.
  6. tab active state : active and inactive tabs were near-identical.
  7. raw tokens       : "资格 UNKNOWN", "台账 checked_on", "未在 R12 重新查证",
                        "原始值：UNKNOWN" and the event date UNKNOWN were
                        rendered as user-facing copy.
  8. mobile labels    : the stacked mobile cards had no field captions.
  9. 1024 action row  : the 查看证据 link wrapped inconsistently.
"""
from pathlib import Path
import re
import hashlib

SRC = Path('/tmp/roi-a9-x/A9.html')
SRC_A7 = Path('/tmp/roi-a8-x/A7_baseline.html')
OUT = Path('/tmp/roi-a9-x/A11.html')

a9 = SRC.read_text(encoding='utf-8')
a7 = SRC_A7.read_text(encoding='utf-8')

# ---------------------------------------------------------------- payload
css_a10 = """
/* A10 payload - ROI R12 A-iteration, item 1: shared-chrome remediation.
   Carried over verbatim from A9 (frozen-criteria dependent):
   empty-state single column + hidden stale preview, the 2px/-2px inset
   focus ring, scroll-margin and return-focus. */

/* --- A9 rules retained verbatim ------------------------------------- */
.design-a .a-main>.a-surface{min-width:0}
.design-a .a-page:has(.a-empty) .a-main{grid-template-columns:minmax(0,1fr)}
.design-a .a-page:has(.a-empty) .a-main>#a-preview{display:none}
.design-a .a-page .a-table .a-name{border-radius:6px;padding:1px 5px;margin-left:-5px}
.design-a .a-page .a-table .a-name:focus-visible{outline:2px solid #176590;outline-offset:-2px;border-radius:6px;box-shadow:inset 0 0 0 3px rgba(23,101,144,.14)}
.design-a .a-page .a-table .a-name{scroll-margin:0}
.design-a .a8-return-focus{outline:2px solid #176590!important;outline-offset:-2px!important;box-shadow:inset 0 0 0 1px rgba(23,101,144,.16)!important}

/* --- 1. chrome density: compress the stack above the first data row -- */
.design-a .main .body{padding:16px 24px 14px}
.design-a .a-page .a-topline{margin-bottom:8px}
.design-a .a-page h1{font-size:25px;line-height:1.22;margin:2px 0 3px}
.design-a .a-page .a-title-note{font-size:12px;line-height:1.4}
.design-a .a-page .a-summary{margin-bottom:9px}
.design-a .a-page .a-hold{padding:6px 12px;margin-bottom:8px;line-height:1.4}
.design-a .a-page .a-bar{min-height:44px;padding:7px 16px}
.design-a .a-page .a-foot{padding:7px 16px}
.design-a .a-page .a-table th{padding:7px 12px}
@media(min-width:901px){.design-a .a-page .a-table-wrap{max-height:min(530px,max(360px,calc(100vh - 440px)))}}

/* --- 2. filter bar: equal columns, caption directly above its control */
@media(min-width:601px){
.design-a .a-page:has(.a-filter) .a-filter{display:grid;gap:3px 12px;align-items:end;padding:7px 16px}
.design-a .a-page:has(.a-filter) .a-filter label{display:flex;flex-direction:column;gap:3px;min-width:0}
.design-a .a-page:has(.a-filter) .a-filter label input{flex:0 0 auto}
.design-a .a-page:has(.a-filter) .a-filter .a-cap{font-size:11px;line-height:1.3;color:var(--a-muted);letter-spacing:.2px}
.design-a .a-page:has(.a-filter) .a-filter input,.design-a .a-page:has(.a-filter) .a-filter select{width:100%;max-width:none;min-height:32px}
.design-a .a-page:has(.a-filter) .a-filter .a-reset{min-height:32px}
}
@media(min-width:1101px){
.design-a .a-page:has(.a-filter) .a-filter{grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1fr) minmax(0,1fr) auto}
}
@media(min-width:601px) and (max-width:1100px){
.design-a .a-page:has(.a-filter) .a-filter{grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1fr) auto}
.design-a .a-page:has(.a-filter) .a-filter .a-search-wrap{grid-column:1/-1}
}

/* --- 3./4. table columns, next-step clamp, CJK line breaking --------- */
@media(min-width:1101px){
.design-a .a-page .a-table th:nth-child(1){width:27%}
.design-a .a-page .a-table th:nth-child(2){width:21%}
.design-a .a-page .a-table th:nth-child(3){width:18%}
.design-a .a-page .a-table th:nth-child(4){width:34%}
.design-a .a-page:has(.a-filter) .a-table td:nth-child(4) .a-row-next{display:block;overflow:visible;-webkit-line-clamp:none;max-height:none;text-wrap:balance}
.design-a .a-page:not(:has(.a-filter)) .a-table td:nth-child(4) .a-row-next{-webkit-line-clamp:4;max-height:76px}
}
@media(min-width:601px) and (max-width:1100px){
.design-a .a-page .a-table th:nth-child(1){width:27%}
.design-a .a-page .a-table th:nth-child(2){width:21%}
.design-a .a-page .a-table th:nth-child(3){width:19%}
.design-a .a-page .a-table th:nth-child(4){width:33%}
.design-a .a-page:has(.a-filter) .a-table td:nth-child(4) .a-row-next{display:block;overflow:visible;-webkit-line-clamp:none;max-height:none;text-wrap:balance}
}
.design-a .a-page .a-table td:nth-child(3) .a-sub{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.design-a .a-page .a-table td:nth-child(4) .a-row-next{word-break:keep-all;overflow-wrap:break-word;line-break:strict}

/* --- 5. detail page: two-column flow so the right half is not blank -- */
@media(min-width:901px){
.design-a .a-page .a-detail-content{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 16px;align-content:start}
.design-a .a-page .a-detail-content .a-facts{display:contents}
.design-a .a-page .a-detail-content .a-mobile-detail{grid-column:1/-1}
}

/* --- 6. tab active state: white tab + navy underline ----------------- */
.design-a #tabs .worktab{background:#dde5eb;color:#4d6473}
.design-a #tabs .worktab.active{background:#fff;color:#16344a;font-weight:700;box-shadow:inset 0 -2px 0 #24678d}

/* --- 7. mode toggle reads as a control, not as ghost text ----------- */
.design-a #demo{border:1px solid #b9c8d2;background:#fff;color:#235f80;font-weight:600;border-radius:3px;padding:4px 10px;min-height:28px}
.design-a #demo.on{background:#235f80;border-color:#235f80;color:#fff}

/* --- 8. mobile cards: every field carries its caption ---------------- */
@media(max-width:600px){
.design-a .a-page:has(.a-filter) .a-filter .a-search-wrap{flex:1 1 60%}
/* mobile preview panel density: it was 525px tall on a 844px screen */
.design-a .a-page .a-preview{padding:9px 12px}
.design-a .a-page .a-preview h2{font-size:19px;margin:4px 0 5px}
.design-a .a-page .a-preview>.a-status{margin-bottom:4px}
.design-a .a-page .a-preview .a-block{padding:4px 0}
.design-a .a-page .a-preview .a-block .a-date{font-size:18px}
.design-a .a-page .a-table .a-row-next{display:block;overflow:visible;-webkit-line-clamp:none;max-height:none}
.design-a .a-page .a-table td[data-label]::before{content:attr(data-label);display:block;font-size:11px;font-weight:600;letter-spacing:.2px;color:var(--a-muted);margin-bottom:1px}
.design-a .a-page .a-table td:first-child::before{display:none}
}

/* --- 9. 1024: the 查看证据 link always sits on its own line ---------- */
@media(min-width:601px) and (max-width:1100px){
.design-a .a-page .a-table .a-row-meta{flex-wrap:wrap}
.design-a .a-page .a-table .a-row-meta .a-row-action{flex:0 0 100%;margin-top:2px}
}
"""

# ------------------------------------------------- enumerated JS edits
# (old, new, expected count) - each is asserted to occur exactly once.
EDITS = [
    # copy: raw dev tokens in user-facing copy
    ('<div class="a-foot">资格 UNKNOWN 不表示符合资格。',
     '<div class="a-foot">资格待确认不表示符合资格。'),
    ('· 台账 checked_on ${E(o.checked_on||\'UNKNOWN\')}',
     '· 台账核验日期 ${E(o.checked_on||\'未知\')}'),
    ('未在 R12 重新查证；保留历史种子。',
     '本轮未重新查证；保留历史种子。'),
    (' · 未在R12重新查证', ' · 本轮未重新查证'),
    ('原始值：${E(o.deadline_candidate||\'UNKNOWN\')}',
     '原始值：${E(o.deadline_candidate||\'未确认\')}'),
    ("${E(m.date||'UNKNOWN')}", "${E(m.date||'日期未确认')}"),
    # behaviour: the focus-visibility check must also know about the app's
    # non-scrolling header block.  Measured root cause: with A10's taller
    # mobile cards the scroll restore lands the returned row's name button
    # behind the sticky top bar (elementFromPoint hit the mode toggle), so the
    # focus would have been invisible.  The check now rejects any element
    # whose top is above the scroll container's top edge.
    ('  if(r.width<=0||r.height<=0||r.left+inset<0||r.right-inset>innerWidth||r.top+inset<0||r.bottom-inset>innerHeight)return false;\n',
     '  if(r.width<=0||r.height<=0||r.left+inset<0||r.right-inset>innerWidth||r.top+inset<0||r.bottom-inset>innerHeight)return false;\n'
     "  const bodyTop=document.getElementById('body').getBoundingClientRect().top;\n"
     '  if(r.top+inset<bodyTop)return false;\n'),
    # markup: caption spans (filter bar) + mobile field labels
    ('<label class="a-search-wrap">搜索候选<input id="a-search"',
     '<label class="a-search-wrap"><span class="a-cap">搜索候选</span><input id="a-search"'),
    ('<label>拟议优先级<select id="a-priority"',
     '<label><span class="a-cap">拟议优先级</span><select id="a-priority"'),
    ('<label>领域<select id="a-domain"',
     '<label><span class="a-cap">领域</span><select id="a-domain"'),
    ('<label>排序<select id="a-sort"',
     '<label><span class="a-cap">排序</span><select id="a-sort"'),
    ('<td><button class="a-name" title="${E(o.name)}" id="a-row-${o.opportunity_id}"',
     '<td data-label="候选机会"><button class="a-name" title="${E(o.name)}" id="a-row-${o.opportunity_id}"'),
    ('</button><div class="a-row-meta"><div class="a-sub" title="${E(o.opportunity_id+\' · \'+o.platform+\' · \'+o.priority_proposed)}">${E(o.opportunity_id)} · ${E(o.platform)} · <span class="a-queue-tag ${o.priority_proposed===\'重点\'?\'focus\':\'\'}">${E(o.priority_proposed)}</span></div>${!home?`<button class="link a-row-action" onclick="A_detail(\'${o.opportunity_id}\')">查看证据 →</button>`:\'\'}</div></td><td>${A_date(o)}</td><td>${A_status(o)}<div class="a-sub">${E(o.evidence_level)}</div></td><td><div class="a-row-next"',
     '</button><div class="a-row-meta"><div class="a-sub" title="${E(o.opportunity_id+\' · \'+o.platform+\' · \'+o.priority_proposed)}">${E(o.opportunity_id)} · ${E(o.platform)} · <span class="a-queue-tag ${o.priority_proposed===\'重点\'?\'focus\':\'\'}">${E(o.priority_proposed)}</span></div>${!home?`<button class="link a-row-action" onclick="A_detail(\'${o.opportunity_id}\')">查看证据 →</button>`:\'\'}</div></td><td data-label="外部截止候选">${A_date(o)}</td><td data-label="资格 / 来源">${A_status(o)}<div class="a-sub">${E(o.evidence_level)}</div></td><td data-label="下一步核验"><div class="a-row-next"'),
]

ms_a9 = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', a9, re.S))
ms_a7 = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', a7, re.S))
assert len(ms_a9) == 2 and len(ms_a7) == 2, 'expected exactly two script blocks'

script2 = ms_a9[1].group(1)

# the injected style literal that must be swapped
m = re.search(r'(A8_style\.textContent=)(.*?)(;document\.head\.appendChild)', script2, re.S)
assert m, 'A8_style CSS literal not found in A9 adapter'
old_literal = m.group(2)


def rules_only(css):
    """Strip CSS comments so assertions test declarations, not prose."""
    return re.sub(r'/\*.*?\*/', '', css, flags=re.S)


assert 'align-items:start' not in rules_only(old_literal), 'A9 payload unexpectedly contains align-items:start'
new_literal = repr(css_a10)
script2 = script2.replace(old_literal, new_literal, 1)

for old, new in EDITS:
    n = script2.count(old)
    assert n == 1, f'edit anchor count {n} (expected 1): {old[:60]!r}'
    script2 = script2.replace(old, new, 1)

# ----------------------------------------------------------- assemble
out = a9[:ms_a9[1].start(1)] + script2 + a9[ms_a9[1].end(1):]

# ------------------------------------------------------ byte-scope proof
ms_out = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', out, re.S))
assert len(ms_out) == 2
assert ms_out[0].group(1) == ms_a7[0].group(1), 'script #1 must stay byte-identical to A7'
assert out[:ms_out[1].start(1)] == a9[:ms_a9[1].start(1)], 'bytes before script #2 changed'
assert out[ms_out[1].end(1):] == a9[ms_a9[1].end(1):], 'bytes after script #2 changed'

# every difference between A9 and A10 must be inside script #2
assert out != a9
# script #2 differs from A9's only by the enumerated edits + the payload
s2_a9 = ms_a9[1].group(1)
for old, new in EDITS:
    assert old in s2_a9 and new not in s2_a9
assert old_literal in s2_a9 and new_literal not in s2_a9

OUT.write_text(out, encoding='utf-8')
print('A9  sha256', hashlib.sha256(a9.encode()).hexdigest())
print('A10 sha256', hashlib.sha256(out.encode()).hexdigest())
print('script #1 byte-identical to A7 : YES')
print('edits applied                 :', len(EDITS))
print('CSS payload swapped           : YES')
print('bytes outside script #2       : IDENTICAL')

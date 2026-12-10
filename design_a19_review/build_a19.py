"""Build A19 = A18 + 三项所有者裁决的修复（F1 / F2 / F3）。

所有者裁决（2026-12-10，见 scope_decision.md）
---------------------------------------------
* **F1 修**  —— `renderAgent` 补一处空值守卫（`knowledgeDetail()` 早有守卫，缺的是它）。
* **F2 全修** —— 按 (前景,背景) 组合逐处改**源色值**（不是注入覆盖）。
* **F3 修 · 换标签** —— `h3` → `h2`，**只限 pipeline/perfpipe**。

构建纪律（承自 roi-design-a-candidate-round §5 / §6）
------------------------------------------------------
* **枚举替换**：每一处替换都断言命中次数（且断言为 1）。
* **载荷 repr 往返**：`repr(payload)` 必须能还原成同一串，防止载荷被改写。
* **字节域证明**：把三处替换**反向**执行后必须逐字节还原 A18 —— 即 A19 只改了这些点。
* **作用域最小**：F3 只改 `pipeline()` 里那一个 `<h3>` 模板；perfpipe 复用同一函数
  （`case'perfpipe':return pipeline()`），故一处即覆盖两条路由；全文另有 3 处 `<h3>`
  （assets/history 的 2 处、detail 的 1 处）**不在跳级范围内，一律不动**。

F2 为什么必须改源色值而不是注入覆盖
----------------------------------
实测：按选择器一刀切覆写（`th{color:…!important}`）只覆盖 359/368，残留 9 个 ——
其中 8 个 `th` 原本**合规**（由另一条规则管辖、表背景也不同），被一刀切打到 4.38。
改源规则里的色值则只影响该规则**实际管辖**的元素。
"""
import hashlib
import re
from pathlib import Path

REPO = Path('/Users/guohongbin/Downloads/Research_Intelligence_R11')
SRC = REPO / 'design_a18_review' / 'A18.html'
OUT = REPO / 'design_a19_review' / 'A19.html'

# ---------------------------------------------------------------- F1 载荷
# renderAgent 的 knowledge-record 分支：knowledgeId 为 null 时 k 是 undefined，
# E(k.title) 抛 TypeError。守卫写法与同文件 knowledgeDetail() 的 `if(!k)return …`
# 同一思路：没有对应知识项就不渲染知识上下文（清空 ctx 并提前返回）。
F1_OLD = ("else if(real()&&route==='knowledge-record'){"
          "let k=R11K.find(k=>k.id===knowledgeId);"
          "document.getElementById('ctx').innerHTML=")
F1_NEW = ("else if(real()&&route==='knowledge-record'){"
          "let k=R11K.find(k=>k.id===knowledgeId);"
          "if(!k){document.getElementById('ctx').innerHTML='';return;}"
          "document.getElementById('ctx').innerHTML=")

# ---------------------------------------------------------------- F2 载荷
# 5 条源规则的色值替换。新值由 plan_f2.py 实算：把前景压暗到「在其管辖元素出现的
# 全部背景上都 >= 4.5」。改源色值而非注入覆盖 —— 见模块 docstring。
F2_EDITS = [
    ('.footer{font-size:10px;color:#7e92a0;margin-top:14px;display:flex;justify-content:space-between;gap:10px}',
     '.footer{font-size:10px;color:#62727d;margin-top:14px;display:flex;justify-content:space-between;gap:10px}'),
    ('th{background:#f3f6f8;text-align:left;color:#637a8b;font-size:11px;font-weight:600;white-space:nowrap}',
     'th{background:#f3f6f8;text-align:left;color:#5d7383;font-size:11px;font-weight:600;white-space:nowrap}'),
    ('.kpi span{font-size:11px;color:#657c8b}',
     '.kpi span{font-size:11px;color:#627887}'),
    ('.badge.warn{background:#fbefda;color:#976319}',
     '.badge.warn{background:#fbefda;color:#956219}'),
    ('.lcstage small{color:#718797}',
     '.lcstage small{color:#5e707d}'),
]

# ---------------------------------------------------------------- F3 载荷
# pipeline() 的卡片标题。perfpipe 复用 pipeline()，故这一处同时覆盖两条路由。
# 全文另外 3 处 <h3>（assets/history ×2、detail ×1）**不动**：实测它们的标题层级
# 分别是 [1] 与 [1,2,…,2]，没有跳级；改它们只会制造无谓的像素变动。
F3_OLD = '<div class="row between"><h3>${E(k)}</h3>${badge(v)}</div>'
F3_NEW = '<div class="row between"><h2>${E(k)}</h2>${badge(v)}</div>'

PAYLOADS = [F1_OLD, F1_NEW] + [x for pair in F2_EDITS for x in pair] + [F3_OLD, F3_NEW]
for pl in PAYLOADS:
    assert eval(repr(pl)) == pl, 'payload does not round-trip through repr'

src = SRC.read_text(encoding='utf-8')

# --------------------------------------------------- 枚举替换（命中数断言）
out = src

n = out.count(F1_OLD)
assert n == 1, f'F1 anchor hit {n} times, expected 1'
out = out.replace(F1_OLD, F1_NEW, 1)
assert out.count(F1_NEW) == 1, 'F1 replacement must appear once'
assert out.count(F1_OLD) == 0, 'F1 anchor must be gone'

for old_rule, new_rule in F2_EDITS:
    n = out.count(old_rule)
    assert n == 1, f'F2 anchor hit {n} times, expected 1: {old_rule[:40]}'
    out = out.replace(old_rule, new_rule, 1)
    assert out.count(new_rule) == 1, f'F2 replacement must appear once: {new_rule[:40]}'
    assert out.count(old_rule) == 0, f'F2 old rule must be gone: {old_rule[:40]}'

n = out.count(F3_OLD)
assert n == 1, f'F3 anchor hit {n} times, expected 1'
out = out.replace(F3_OLD, F3_NEW, 1)
assert out.count(F3_NEW) == 1, 'F3 replacement must appear once'
assert out.count(F3_OLD) == 0, 'F3 anchor must be gone'

# 其余 <h3> 必须原样保留（作用域最小）
assert out.count('<h3>${E(o.domain)}</h3>') == 1, 'assets card h3 must stay'
assert out.count('<h3>历届赛事</h3>') == 1, 'history card h3 must stay'
assert out.count('<h3>外部事件节点</h3>') == 1, 'detail h3 must stay'

# ------------------------------------------------------ 字节域证明（反向还原）
back = out
back = back.replace(F1_NEW, F1_OLD, 1)
for old_rule, new_rule in reversed(F2_EDITS):
    back = back.replace(new_rule, old_rule, 1)
back = back.replace(F3_NEW, F3_OLD, 1)
assert back == src, 'build changed bytes outside the three enumerated edits'

# 换标签后 pipeline 的卡片标题是 h2、其余三处仍是 h3
assert out.count('<h2>${E(k)}</h2>') == 1
assert out.count('<h3>') == 3, 'exactly three h3 templates must remain'
assert out != src

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(out, encoding='utf-8')

print('A18 sha256', hashlib.sha256(src.encode()).hexdigest())
print('A19 sha256', hashlib.sha256(out.encode()).hexdigest())
print('A19 bytes ', len(out.encode()), '(A18 bytes', len(src.encode()), ')')
print('edits      : F1 guard ×1, F2 colour ×5, F3 h3->h2 ×1  (共 7 处)')
print('inverse    : byte-identical to A18  => 只改了这 7 处')
print('h3 remaining: 3 (assets/history ×2, detail ×1) —— 不在跳级范围内')

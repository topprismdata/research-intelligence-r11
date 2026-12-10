"""生成 A19 的判据套件 check_a19.py —— 从**冻结的** check_a18.py 生成。

为什么从 check_a18.py 生成（而不是从 check_a16.py）
---------------------------------------------------
A18 是**当前冻结态**，它的套件就是现行的冻结判据集。A19 继承它，再加本轮的
5 条判据（3 条 DISCRIMINATING + 2 条 INVARIANT），不得重写既有判据。

相位（§8 三阶段：同一套脚本、同一批判据、三个目标）
--------------------------------------------------
    A7_CONTROL  冻结参考件（A7，每轮盲评包的 M）
    RED_A18     父候选（A18，冻结态）
    GREEN_A19   本轮候选（A18 + 所有者裁决的三项修复）

生成纪律（§8.4：生成器必须自证自己的补丁存活）
----------------------------------------------
* 每一处替换都断言**命中次数为 1**；
* 生成后**逐条断言**：新锚点在输出里、旧锚点不在输出里；
* 冻结判据 id **及其顺序**必须保持（冻结 id 序列是新 id 序列的子序列）；
* 冻结的 `record('ID', ...)` 调用逐条不得改动；
* 对比度尺 MEASURE_FN **运行时从冻结包的门禁源码抽取**注入 ⇒ 「尺子只写一次」，
  且生成的套件自带该尺（包自足，不依赖外部文件）。

用法
----
    python3 gen_check_a19.py
"""
import hashlib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SRC = REPO / 'design_a18_review' / 'check_a18.py'      # 冻结的 A18 套件
GATE = REPO / 'design_a18_review' / 'gate' / 'gate_a18_file_nav.py'
OUT = HERE / 'check_a19.py'
BLOCK_TMPL = (HERE / 'a19_block.txt').read_text(encoding='utf-8')

# ---- 尺子：从冻结包的门禁源码抽取原文 --------------------------------------
_gate = GATE.read_text(encoding='utf-8')
MEASURE_FN = _gate.split('MEASURE_FN = r"""')[1].split('"""')[0]
assert 'WCAG' in MEASURE_FN and 'effBg' in MEASURE_FN, '抽到的尺子不像对比度尺'
assert '"""' not in MEASURE_FN, '尺子里含三引号，不能用 r\"\"\" 包裹'
GATE_MEASURE_SHA = hashlib.sha256(MEASURE_FN.encode()).hexdigest()

BLOCK = BLOCK_TMPL.replace('__MEASURE_FN__', MEASURE_FN)
assert '__MEASURE_FN__' not in BLOCK, '占位符未被替换'
assert MEASURE_FN in BLOCK, '尺子未注入判据块'

src = SRC.read_text(encoding='utf-8')


def sub(text, old, new, tag):
    n = text.count(old)
    assert n == 1, f'{tag}: 命中 {n} 次（期望 1）'
    return text.replace(old, new, 1)


# ---------------------------------------------------------------- 头部
old_root = "ROOT=Path('/tmp/roi-a18-run')"
new_root = "ROOT=Path('/tmp/roi-a19-run')"

old_comment = ("# A16 round (2026-12-07, the one reopened round the owner authorised).\n"
               "# Three phases, same suite, same criteria as A15 plus the A16 additions:\n"
               "#   A7_CONTROL  frozen reference file (the M of every blind packet)\n"
               "#   RED_A16     the parent candidate (A16, frozen)\n"
               "#   GREEN_A18   this round's candidate (A16 + the owner-selected E form V4)")
new_comment = ("# A19 round (2026-12-10; owner-decided scope: F1 route guard / F2 contrast AA / F3 heading order).\n"
               "# Three phases, same suite, same criteria as A18 plus the A19 additions:\n"
               "#   A7_CONTROL  frozen reference file (the M of every blind packet)\n"
               "#   RED_A18     the parent candidate (A18, frozen)\n"
               "#   GREEN_A19   this round's candidate (A18 + the owner's three fixes)")

old_a18_comment = ("   # DISCRIMINATING criteria (RED_A16 must fail exactly these, GREEN_A18 must\n"
                   "   # pass them) - they carry this round's change:")
new_a18_comment = ("   # A18's DISCRIMINATING criteria (the A18 round's own change; in THIS suite they\n"
                   "   # are INVARIANT - RED_A18 and GREEN_A19 must both pass them):")

old_files = ("files={'A7_CONTROL':ROOT/'A7_baseline.html','RED_A16':ROOT/'A16.html',"
             "'GREEN_A18':ROOT/'A18.html'}")
new_files = ("files={'A7_CONTROL':ROOT/'A7_baseline.html','RED_A18':ROOT/'A18.html',"
             "'GREEN_A19':ROOT/'A19.html'}")

old_phaseout = "phaseout=ROOT/('A18_'+phase)"
new_phaseout = "phaseout=ROOT/('A19_'+phase)"

old_write = "(ROOT/('A18_'+phase)/'results.json')"
new_write = "(ROOT/('A19_'+phase)/'results.json')"

# ---------------------------------------------------------------- 判据块
anchor = "   c.close()"
assert src.count(anchor) == 1, '插入锚点 c.close() 必须唯一'

# ---------------------------------------------------------------- 尾部
# 旧尾部**从冻结文件推导**（不手抄，避免空白/缩进抄错）
old_tail = src[src.index('red_fail=sorted('):]
assert old_tail.startswith('red_fail=sorted('), '旧尾部起点不对'
assert "results['RED_A16']" in old_tail and 'GREEN_A18' in old_tail, '旧尾部内容不对'

new_tail = """red_fail=sorted({r['test_id'] for r in results['RED_A18'] if r['status']!='PASS_REPORTED'})
green_fail=sorted({r['test_id'] for r in results['GREEN_A19'] if r['status']!='PASS_REPORTED'})
ctrl_fail=sorted({r['test_id'] for r in results['A7_CONTROL'] if r['status']!='PASS_REPORTED'})
print('A7_CONTROL failing ids :',ctrl_fail)
print('RED_A18    failing ids  :',red_fail)
print('GREEN_A19  failing ids  :',green_fail)
DISCRIMINATING={'A19_route_no_crash','A19_contrast_aa','A19_no_heading_jump'}
INVARIANT={'A19_invariant_pipeline_cards','A19_invariant_footer_present'}
A19_IDS=DISCRIMINATING|INVARIANT
# 失败**记录数**与去重后的**判据 id 数**分别报告（§8.3：记录数 != 判据数）
def _rec_fail(rs): return [r for r in rs if r['status']!='PASS_REPORTED']
red_rec=_rec_fail(results['RED_A18']); green_rec=_rec_fail(results['GREEN_A19'])
print('failing RECORDS : RED',len(red_rec),' GREEN',len(green_rec),' CTRL',len(_rec_fail(results['A7_CONTROL'])))
print('failing criterion IDS: RED',red_fail,' GREEN',green_fail)
ok_exact=set(red_fail)==DISCRIMINATING
ok_green=not green_fail
ok_red_inv=not (set(red_fail)&INVARIANT)
ok_grn_inv=not (set(green_fail)&INVARIANT)
print('red_fails_exactly_discriminating :',ok_exact)
print('green_fully_green                :',ok_green)
print('red_invariants_pass              :',ok_red_inv)
print('green_invariants_pass            :',ok_grn_inv)
# CONTROL(A7 基线) 必须失败全部 DISCRIMINATING 判据 —— 否则这套判据不具判别力。
# 注意：A7 基线还会额外失败一批更早轮次（A18_/CHROME_/P2_/P3_）的判据，那是预期的
# （基线早于那些判据），**不能**断言成「恰好只失败 DISCRIMINATING」——只能断言
# 「DISCRIMINATING 全在其中」。
ok_ctrl_disc=DISCRIMINATING<=set(ctrl_fail)
print('control_fails_all_discriminating   :',ok_ctrl_disc)
assert ok_exact,'RED 必须恰好失败 DISCRIMINATING 的 A19 判据'
assert ok_green,'GREEN 必须全绿'
assert ok_red_inv,'RED 必须通过 INVARIANT 判据'
assert ok_grn_inv,'GREEN 必须通过 INVARIANT 判据'
assert ok_ctrl_disc,'CONTROL(A7 基线) 必须失败全部 DISCRIMINATING 判据（否则判据不具判别力）'
"""

# ---------------------------------------------------------------- 组装
CANON_FN = '# --- A19: 逐记录表的唯一规范化实现（由 gen_check_a19.py 从 a19_records.py 逐字注入）\n#     套件据此把逐记录摘要写进 results.json，核对方独立复算并比对。\ndef canonical_digest(records):\n    """返回逐记录表的规范摘要（hex）。records 为 check 套件写出的记录列表。"""\n    rows = []\n    for r in records:\n        vp = r.get(\'viewport\') or []\n        vp_s = f\'{vp[0]}x{vp[1]}\' if len(vp) >= 2 else str(vp)\n        rows.append([str(r.get(\'test_id\')), vp_s, str(r.get(\'status\'))])\n    rows.sort(key=lambda x: (x[0], x[1], x[2]))\n    return hashlib.sha256(json.dumps(rows, ensure_ascii=False,\n                                     separators=(\',\', \':\')).encode()).hexdigest()\n\n\n# ---- 固定测试向量：任何一方改了规范化口径都会与它不符 ---------------------\nVECTOR = [\n    {\'test_id\': \'B01\', \'viewport\': [390, 844], \'status\': \'FAIL_REPORTED\'},\n    {\'test_id\': \'A01\', \'viewport\': [1440, 900], \'status\': \'PASS_REPORTED\'},\n    {\'test_id\': \'A01\', \'viewport\': [390, 844], \'status\': \'FAIL_REPORTED\'},\n]\nVECTOR_DIGEST = canonical_digest(VECTOR)\n# 顺序无关性：同样三条、换个顺序，摘要必须相同\nassert canonical_digest(list(reversed(VECTOR))) == VECTOR_DIGEST, \\\n    \'canonical_digest must be order-independent\'\n# 状态互换必须改变摘要\n_swapped = [dict(VECTOR[0]), dict(VECTOR[1]), dict(VECTOR[2])]\n_swapped[0][\'status\'] = \'PASS_REPORTED\'\n_swapped[2][\'status\'] = \'FAIL_REPORTED\'\nassert canonical_digest(_swapped) != VECTOR_DIGEST, \\\n    \'canonical_digest must react to a status swap\'\n'

out = src
out = sub(out, 'import json,hashlib,sys,traceback',
           'import json,hashlib,sys,traceback\n' + CANON_FN, 'canonical_digest 注入')
out = sub(out, old_root, new_root, 'ROOT')
out = sub(out, old_comment, new_comment, 'phase comment')
out = sub(out, old_a18_comment, new_a18_comment, 'A18 判据注释')
out = sub(out, old_files, new_files, 'files')
out = sub(out, old_phaseout, new_phaseout, 'phaseout')
out = sub(out, "'results':data}", "'results':data,'canonical_digest':canonical_digest(data)}",
           'results.json 加 canonical_digest')
out = sub(out, old_write, new_write, 'results path')
out = sub(out, anchor, BLOCK + "\n" + anchor, '判据块插入')
out = sub(out, old_tail, new_tail, '尾部')

# ------------------------------------------------- §8.4 补丁存活自证
for new_anchor, tag in [(new_root, 'ROOT'), (new_comment, 'phase comment'),
                         (new_a18_comment, 'A18 判据注释'),
                         (new_files, 'files'), (new_phaseout, 'phaseout'),
                         (new_write, 'results path')]:
    assert new_anchor in out, f'{tag} 的补丁没有存活进输出'
for old_anchor, tag in [(old_root, 'ROOT'), (old_comment, 'phase comment'),
                         (old_a18_comment, 'A18 判据注释'),
                         (old_files, 'files'), (old_phaseout, 'phaseout'),
                         (old_write, 'results path')]:
    assert old_anchor not in out, f'{tag} 的旧值仍存活在输出里'
assert "results['RED_A18']" in out and "results['GREEN_A19']" in out
assert "RED_A16" not in out, 'a stale RED_A16 reference survived'
assert "GREEN_A18" not in out, 'a stale GREEN_A18 reference survived'
assert MEASURE_FN in out, '尺子没有进入生成的套件'
assert 'def canonical_digest(records):' in out, 'canonical_digest 没有进入生成的套件'
assert "'canonical_digest':canonical_digest(data)" in out, 'results.json 未写入 canonical_digest'
for cid in ('A19_route_no_crash', 'A19_contrast_aa', 'A19_no_heading_jump',
            'A19_invariant_pipeline_cards', 'A19_invariant_footer_present'):
    assert cid in out, f'新判据 {cid} 缺失'
assert out.count("   c.close()") == 1, '插入锚点数量变了'

# ------------------------------------------------- 冻结判据 id 与顺序不变
ids_of = lambda t: re.findall(r"record\('([A-Za-z0-9_]+)'", t)
frozen_ids = ids_of(src)
new_ids = ids_of(out)
it = iter(new_ids)
assert all(any(x == y for y in it) for x in frozen_ids), '冻结判据 id 的相对顺序变了'
missing = [i for i in frozen_ids if i not in new_ids]
assert not missing, f'冻结判据在生成中丢失: {missing}'
new_only = [i for i in new_ids if i not in frozen_ids]
assert set(new_only) == {'A19_route_no_crash', 'A19_contrast_aa', 'A19_no_heading_jump',
                          'A19_invariant_pipeline_cards', 'A19_invariant_footer_present'}, \
    f'新增判据集合不符: {new_only}'

# 冻结的 record 调用逐条不得改动
frozen_calls = re.findall(r"record\('([A-Za-z0-9_]+)',\s*([A-Za-z0-9_]+)\)", src)
new_calls = dict(re.findall(r"record\('([A-Za-z0-9_]+)',\s*([A-Za-z0-9_]+)\)", out))
for cid, fn in frozen_calls:
    assert new_calls.get(cid) == fn, f'冻结判据调用被改动: {cid}'

OUT.write_text(out, encoding='utf-8')
print('frozen suite  :', SRC)
print('generated     :', OUT)
print('gate MEASURE_FN sha256 :', GATE_MEASURE_SHA)
print('frozen criterion ids   :', len(frozen_ids))
print('new criterion ids      :', new_only)
print('record() calls frozen  :', len(frozen_calls), '(逐条核对未改动)')
print('generated sha256       :', hashlib.sha256(out.encode()).hexdigest())

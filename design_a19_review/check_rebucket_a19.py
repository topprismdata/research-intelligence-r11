"""A19 复桶校验器：核对 `adjudication_rebucket_A19.json` 的实测事实**支持**账本/评审记录的复桶结论。

为什么要有这个
--------------
2026-12-10 的复桶把 C01 从 `candidate-specific` 改判为 `shared-K-and-M`，并改写了
「K 侧候选特有缺陷 = 1 条」→「= 0 条」这个**结论句**。结论必须由**可复算的实测**支撑，
不能只是文字。所以本校验器把两件事绑在一起：

  1. 归档的实测产物 `adjudication_rebucket_A19.json` 内部**自洽**，且数值等于复桶时引用的那组数；
  2. 账本 `a19_ledger.md` 的 C01 行**确实**引着这组数、且落在改判后的桶里。

任何一边被改动而另一边没跟上 ⇒ 报错。

核对项
------
  1. C01：K 与 P 的行内偏移图案**完全相同**；K ≠ M；两侧 spread 相同；具体落点数值
  2. A05：24 条记录的「原始值：」逐条 **K == M == P**
  3. A07：K/P 的 `.a-facts` 为 `display:contents`，M 为 `display:grid`；M 左卡更高
  4. A04 / B04 / C09：`checked_on` 只在 M 侧
  5. A03 / A06 / B03 / B06 / C08：空态脚注 K/P「资格待确认」、M「资格 UNKNOWN」
  6. A08 / B08 / C05：390 端 `td[data-label]` 只在 K/P 侧
  7. 账本 C01 行：桶 = `shared-K-and-M`，且行内引着上面这组实测数值（防账本与产物漂移）

变异测试
--------
    翻转产物里的每一个事实 / 把账本 C01 改回旧桶 —— 每个都必须被抓到。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE / 'adjudication_rebucket_A19.json'
LEDGER = HERE / 'a19_ledger.md'


def load_artifact(path=None):
    return json.loads((path or ART).read_text(encoding='utf-8'))


def ledger_c01_row(text=None):
    text = text if text is not None else LEDGER.read_text(encoding='utf-8')
    for line in text.splitlines():
        if line.strip().startswith('| C01 |'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            return cells
    return None


def check(art=None, ledger_text=None):
    """跑全部核对；返回 (错误列表, 信息列表)。"""
    art = art if art is not None else load_artifact()
    errors = []
    msgs = []
    v = art.get('verdicts') or {}
    if not v:
        errors.append('产物缺少 verdicts 段')
        return errors, msgs

    # ---- 1. C01
    c = v.get('C01') or {}
    if c.get('K_equals_P') is not True:
        errors.append(f'C01: K 与 P 的行内偏移图案应完全相同，实测 K_equals_P={c.get("K_equals_P")}')
    if c.get('K_equals_M') is not False:
        errors.append(f'C01: K 与 M 的图案应不同（否则不是共享 trait），实测 K_equals_M={c.get("K_equals_M")}')
    if c.get('K_distinctOffs') != [31, 50]:
        errors.append(f'C01: K 的行内落点应为 [31, 50]，实测 {c.get("K_distinctOffs")}')
    if c.get('M_distinctOffs') != [29, 48]:
        errors.append(f'C01: M 的行内落点应为 [29, 48]，实测 {c.get("M_distinctOffs")}')
    if c.get('K_offSpread') != 19 or c.get('M_offSpread') != 19:
        errors.append(f'C01: 两侧 spread 应同为 19px，实测 K={c.get("K_offSpread")} M={c.get("M_offSpread")}')
    if c.get('K_counts') != {'31': 12, '50': 12}:
        errors.append(f'C01: K 的落点分布应为 12/12，实测 {c.get("K_counts")}')
    if c.get('M_counts') != {'29': 16, '48': 8}:
        errors.append(f'C01: M 的落点分布应为 16/8，实测 {c.get("M_counts")}')

    # ---- 2. A05
    a5 = v.get('A05') or {}
    if a5.get('K_equals_M') is not True:
        errors.append(f'A05: 24 条记录的「原始值：」应 K == M，实测 {a5.get("K_equals_M")}')
    if a5.get('K_equals_P') is not True:
        errors.append(f'A05: 应 K == P，实测 {a5.get("K_equals_P")}')
    hw = a5.get('halfwidth_colon_records') or {}
    if hw.get('K') != hw.get('M') or hw.get('K') != hw.get('P'):
        errors.append(f'A05: 含半角冒号的记录集合三侧应一致，实测 {hw}')

    # ---- 3. A07
    a7 = v.get('A07') or {}
    for side, want in (('K', 'contents'), ('P', 'contents'), ('M', 'grid')):
        got = (a7.get(side) or {}).get('factsDisplay')
        if got != [want]:
            errors.append(f'A07: {side} 的 .a-facts display 应为 [{want}]，实测 {got}')
    km = a7.get('K') or {}
    mm = a7.get('M') or {}
    if not (isinstance(mm.get('leftCardH'), int) and isinstance(km.get('leftCardH'), int)
            and mm['leftCardH'] > km['leftCardH']):
        errors.append(f'A07: M 左卡应比 K 高（M 单列长条），实测 M={mm.get("leftCardH")} K={km.get("leftCardH")}')

    # ---- 4. checked_on
    co = v.get('checked_on') or {}
    if co.get('M') != 24 or co.get('K') != 0 or co.get('P') != 0:
        errors.append(f'A04/B04/C09: checked_on 应只在 M 侧 24 条，实测 {co}')

    # ---- 5. 空态脚注
    ec = v.get('empty_caveat') or {}
    for side in ('K', 'P'):
        t = ec.get(side) or ''
        if '资格待确认' not in t:
            errors.append(f'A03/A06/B03/B06/C08: {side} 空态脚注应含「资格待确认」，实测 {t!r}')
    mt = ec.get('M') or ''
    if '资格 UNKNOWN' not in mt:
        errors.append(f'A03/A06/B03/B06/C08: M 空态脚注应含「资格 UNKNOWN」，实测 {mt!r}')

    # ---- 6. 移动端标签
    lb = v.get('labels390') or {}
    for side in ('K', 'P'):
        d = lb.get(side) or {}
        if d.get('labelled') != 96 or d.get('tds') != 96:
            errors.append(f'A08/B08/C05: {side}@390 应 96/96 带标签，实测 {d}')
    md = lb.get('M') or {}
    if md.get('labelled') != 0:
        errors.append(f'A08/B08/C05: M@390 应 0 条带标签，实测 {md}')

    # ---- 7. 账本 C01 行：桶 + 引用的数值
    cells = ledger_c01_row(ledger_text)
    if cells is None:
        errors.append('账本里找不到 C01 行')
    else:
        if 'shared-K-and-M' not in cells:
            errors.append(f'账本 C01 行应在 shared-K-and-M 桶，实测桶列={cells[-1]!r}')
        row = ' '.join(cells)
        for token in ('31', '50', '29', '48', '19px'):
            if token not in row:
                errors.append(f'账本 C01 行未引用实测数值 {token!r} ⇒ 账本与产物漂移')
    return errors, msgs


# ------------------------------------------------------------- 变异测试
def mutation_self_test():
    base = load_artifact()
    errs, _ = check()
    assert not errs, f'未变异的产物/账本本就不干净: {errs[:3]}'
    print('REBUCKET SELFTEST: unmutated clean')
    import copy
    bad = 0
    base_ledger = LEDGER.read_text(encoding='utf-8')

    def mutate(path, value):
        a = copy.deepcopy(base)
        node = a
        parts = path.split('.')
        for p in parts[:-1]:
            node = node[p]
        node[parts[-1]] = value
        return a

    cases = [
        ('M1 翻转 C01 的 K≡P', lambda: check(mutate('verdicts.C01.K_equals_P', False))),
        ('M2 改 C01 的 K 落点', lambda: check(mutate('verdicts.C01.K_distinctOffs', [31, 51]))),
        ('M3 改 C01 的 M 落点', lambda: check(mutate('verdicts.C01.M_distinctOffs', [29, 49]))),
        ('M4 翻转 A05 的 K==M', lambda: check(mutate('verdicts.A05.K_equals_M', False))),
        ('M5 改 A07 的 M .a-facts', lambda: check(mutate('verdicts.A07.M.factsDisplay', ['contents']))),
        ('M6 改 checked_on 计数', lambda: check(mutate('verdicts.checked_on.M', 0))),
        ('M7 改空态脚注', lambda: check(mutate('verdicts.empty_caveat.M', '资格待确认不表示符合资格。'))),
        ('M8 改移动端标签数', lambda: check(mutate('verdicts.labels390.M.labelled', 96))),
    ]
    for name, fn in cases:
        e, _ = fn()
        hit = bool(e)
        print(f'  {name:28s}: {"caught" if hit else "*** NOT CAUGHT ***"}  {e[:1]}')
        bad += 0 if hit else 1

    # M9 账本漂移：C01 行改回旧桶（必须只改 C01 行，勿动 §0 的分桶定义表）
    row = [l for l in base_ledger.splitlines() if l.strip().startswith('| C01 |')][0]
    bad_row = row.replace('| shared-K-and-M |', '| candidate-specific |')
    assert bad_row != row, 'C01 行未找到 shared-K-and-M 桶列'
    bad_ledger = base_ledger.replace(row, bad_row)
    e, _ = check(base, bad_ledger)
    hit = any('shared-K-and-M' in x for x in e)
    print(f'  {"M9 账本 C01 改回旧桶":28s}: {"caught" if hit else "*** NOT CAUGHT ***"}  {e[:1]}')
    bad += 0 if hit else 1

    # M10 账本漂移：C01 行删掉实测数值
    stripped = base_ledger.replace(row, '| C01 | C | D2·K | 席位主张 | 席位描述与实测不符 | shared-K-and-M |')
    e, _ = check(base, stripped)
    hit = any('漂移' in x for x in e)
    print(f'  {"M10 账本删掉实测数值":28s}: {"caught" if hit else "*** NOT CAUGHT ***"}  {e[:1]}')
    bad += 0 if hit else 1

    print(f'\n  rebucket mutations uncaught: {bad}')
    assert bad == 0, 'mutation self-test found an uncaught mutation'
    return 0


def main():
    if '--self-test' in sys.argv:
        return mutation_self_test()
    errs, _ = check()
    if errs:
        print('REBUCKET PROBLEMS:')
        for e in errs:
            print('  -', e)
        return 1
    print('REBUCKET CROSS-CHECK: OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())

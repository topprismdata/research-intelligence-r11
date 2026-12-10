"""A19 裁决账本校验器（机器可证，非「报计数」）。

承自 roi-design-a-candidate-round §9.5–§9.8：
  * 账本必须被**解析**（不信摘要表）；
  * 断言**强制**（不得用 `if declared is not None` 之类守卫把断言跳过）——
    「一个被守卫包住的断言在被喂坏输入时会被跳过」＝报告与闸门的差别；
  * 每个断言的错误信息必须**指名被破坏的东西**，否则「因崩溃而被抓到」的变异
    会被误记成「被正确的检查抓到」；
  * §9.8 交叉核对：账本里的每席分数必须与**席位原话文件**一致。

用法
----
    python3 check_ledger_a19.py            # 校验 a19_ledger.md
    python3 check_ledger_a19.py --self-test  # 变异测试：每个变异必须被对应检查抓到
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = HERE / 'a19_ledger.md'
SEAT_FILES = {'seatA': HERE / 'adv_a19_a.txt',
              'seatB': HERE / 'adv_a19_b.txt',
              'seatC': HERE / 'adv_a19_c.txt'}

BUCKETS = ['candidate-specific', 'shared-K-and-M', 'reference-side',
           'advisor-misread', 'inherited-from-parent', 'known-leftover']

# 可采信性闸门与分数交叉核对共用的席位判决文件
CA_SEAT_FILES = dict(SEAT_FILES)


def parse_ledger(text):
    """解析账本：子主张表、每桶成员、每席计数、每席分数。"""
    # ---- 子主张表：第一列是形如 A01 / B02 的 id
    table_rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if len(cells) < 3:
            continue
        if cells[0].lower() in ('id', '---', '') or set(cells[0]) <= set('-: '):
            continue
        if not re.fullmatch(r'[A-Z]\d{2}', cells[0]):
            continue
        table_rows.append(cells)
    assert table_rows, 'ledger table has no sub-claim rows'

    row_ids = [r[0] for r in table_rows]
    assert len(row_ids) == len(set(row_ids)), \
        f'duplicate ids in the ledger table: {[i for i in row_ids if row_ids.count(i) > 1]}'

    def bucket_of(cells):
        for c in cells:
            if c in BUCKETS:
                return c
        return None

    row_buckets = {}
    for r in table_rows:
        b = bucket_of(r)
        assert b is not None, f'ledger row {r[0]} has no bucket column: {r}'
        row_buckets[r[0]] = b

    # ---- 每桶：标题含桶名 + 声明条数 + 成员列表
    sections = {}
    for b in BUCKETS:
        m = re.search(r'^#+\s*.*' + re.escape(b) + r'.*$', text, re.M | re.I)
        assert m, f'bucket section not found: {b}'
        start = m.end()
        nxt = re.search(r'^#+\s', text[start:], re.M)
        body = text[start:start + (nxt.start() if nxt else len(text) - start)]
        cm = re.search(r'(\d+)\s*条', m.group(0) + body)
        assert cm is not None, f'bucket section has no declared count ("N 条"): {b}'
        ids = re.findall(r'^\s*[-*]\s*\*{0,2}([A-Z]\d{2})\*{0,2}\b', body, re.M)
        if not ids:
            ids = re.findall(r'\b([A-Z]\d{2})\b', body)
        sections[b] = {'declared': int(cm.group(1)), 'ids': ids}

    # ---- 每席子主张计数：形如 "| seatA | 16 |"
    seat_counts = {}
    for m in re.finditer(r'\|\s*(seat[ABC])\s*\|\s*(\d+)\s*\|', text):
        seat_counts[m.group(1)] = int(m.group(2))
    assert seat_counts, 'no per-seat sub-claim counts found in the ledger'

    # ---- 每席分数表：| seat | K均值 | K最低 | M均值 | M最低 | K−M | 子主张数 |
    seat_rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if len(cells) < 6:
            continue
        if cells[0].lower() in ('seat', '---', '') or set(cells[0]) <= set('-: '):
            continue
        if not re.fullmatch(r'seat[ABC]', cells[0]):
            continue
        nums = []
        for c in cells[1:]:
            c = c.replace('+', '')
            try:
                nums.append(float(c))
            except ValueError:
                pass
        if len(nums) < 5:
            continue
        seat_rows.append({'seat': cells[0], 'k_mean': nums[0], 'k_min': nums[1],
                          'm_mean': nums[2], 'm_min': nums[3], 'gap': nums[4]})
    assert seat_rows, 'no per-seat score rows found in the ledger'
    return table_rows, row_ids, row_buckets, sections, seat_counts, seat_rows


def check(text):
    """跑全部断言；返回错误列表（空 = 全绿）。"""
    table_rows, row_ids, row_buckets, sections, seat_counts, seat_rows = parse_ledger(text)
    errors = []
    total = len(table_rows)

    members = {b: sections[b]['ids'] for b in BUCKETS}
    for b in BUCKETS:
        if sections[b]['declared'] != len(members[b]):
            errors.append(f'{b}: declared {sections[b]["declared"]} but lists {len(members[b])} members')
        for i in members[b]:
            if i not in row_buckets:
                errors.append(f'{b}: member {i} is not in the ledger table')
            elif row_buckets[i] != b:
                errors.append(f'{b}: member {i} is bucketed as {row_buckets[i]} in the ledger table')

    allm = [i for b in BUCKETS for i in members[b]]
    if len(allm) != len(set(allm)):
        errors.append(f'ids appearing in more than one bucket: {[i for i in set(allm) if allm.count(i) > 1]}')
    missing = [i for i in row_ids if i not in allm]
    if missing:
        errors.append(f'ledger table ids not assigned to any bucket: {missing}')
    if len(allm) != total:
        errors.append(f'bucket members total {len(allm)} != enumerated sub-claims {total}')

    if sum(seat_counts.values()) != total:
        errors.append(f'per-seat sub-claim counts sum to {sum(seat_counts.values())} != enumerated sub-claims {total}')
    if len(seat_counts) != 3:
        errors.append(f'expected 3 seat counts, found {len(seat_counts)}: {seat_counts}')

    # ---- 可采信性**前置闸门**：看不到图的席位判决不得进入账本
    try:
        import check_admissibility_a19 as CA
        page_tok = CA.page_tokens()
        brief_tok = CA.tokens(CA.BRIEF.read_text(encoding='utf-8'))
        for seat, f in CA_SEAT_FILES.items():
            if not f.exists():
                errors.append(f'{seat}: 席位判决文件缺失: {f.name}')
                continue
            r = CA.judge(f.read_text(encoding='utf-8'), page_tok, brief_tok)
            if not r['admissible']:
                errors.append(f'{seat}: 判决不可采信（页面特有证据 token 仅 {r["n_seen"]} 个，'
                              f'阈值 {CA.MIN_SEEN}）⇒ 该席位看不到图，不得进入账本')
    except Exception as e:
        errors.append(f'可采信性闸门无法运行: {e!r}')

    # ---- 每席分数：K_MEAN == 五个 D 分的均值；K_MIN <= K_MEAN；gap == K_MEAN − M_MEAN
    for r in seat_rows:
        s = r['seat']
        f = SEAT_FILES.get(s)
        if not f or not f.exists():
            errors.append(f'{s}: seat verdict file missing: {f}')
            continue
        v = f.read_text(encoding='utf-8')
        km = re.search(r'^K_MEAN:\s*([\d.]+)', v, re.M)
        kmin = re.search(r'^K_MIN:\s*([\d.]+)', v, re.M)
        mm = re.search(r'^M_MEAN:\s*([\d.]+)', v, re.M)
        mmin = re.search(r'^M_MIN:\s*([\d.]+)', v, re.M)
        for name, mm2 in (('K_MEAN', km), ('K_MIN', kmin), ('M_MEAN', mm), ('M_MIN', mmin)):
            if mm2 is None:
                errors.append(f'{s}: seat verdict file has no {name}')
        if not all((km, kmin, mm, mmin)):
            continue
        for label, got, want in (('K_MEAN', r['k_mean'], float(km.group(1))),
                                 ('K_MIN', r['k_min'], float(kmin.group(1))),
                                 ('M_MEAN', r['m_mean'], float(mm.group(1))),
                                 ('M_MIN', r['m_min'], float(mmin.group(1)))):
            if abs(got - want) > 0.005:      # 容差 = 最后一位有效数字的一半
                errors.append(f'{s}: ledger {label} {got} != seat file {want}')
        if r['k_min'] > r['k_mean']:
            errors.append(f'{s}: K_MIN {r["k_min"]} > K_MEAN {r["k_mean"]}')
        want_gap = round(r['k_mean'] - r['m_mean'], 2)
        if abs(r['gap'] - want_gap) > 0.005:
            errors.append(f'{s}: ledger gap {r["gap"]} != K_MEAN−M_MEAN {want_gap}')
    if len(seat_rows) != 3:
        errors.append(f'expected 3 seat score rows, found {len(seat_rows)}')
    return errors


# ------------------------------------------------------------------ 变异测试
MUTATIONS = [
    ('wrong bucket', lambda t: t.replace('| shared-K-and-M |', '| reference-side |', 1)),
    ('deleted row', lambda t: re.sub(r'^\| A01 .*\n', '', t, count=1, flags=re.M)),
    ('duplicate id', lambda t: re.sub(r'^\| A02 ', '| A01 ', t, count=1, flags=re.M)),
    ('wrong declared count', lambda t: re.sub(r'(candidate-specific[^0-9]*)(\d+)\s*条',
                                               lambda m: m.group(1) + str(int(m.group(2)) + 1) + ' 条',
                                               t, count=1)),
    ('phantom member', lambda t: re.sub(r'(### 桶 A[^\n]*\n)', r'\1- A99\n', t, count=1)),
    ('id in two buckets', lambda t: re.sub(r'(### 桶 B[^\n]*\n)', r'\1- A01\n', t, count=1)),
    ('wrong per-seat sum', lambda t: re.sub(r'(\|\s*seatA\s*\|\s*)\d+(\s*\|)', r'\g<1>99\g<2>', t, count=1)),
    ('wrong gap', lambda t: re.sub(r'(\|\s*seatA\s*\|\s*[\d.]+\s*\|\s*[\d.]+\s*\|\s*[\d.]+\s*\|\s*[\d.]+\s*\|\s*)[+-]?[\d.]+',
                                   r'\g<1>9.99', t, count=1)),
    ('K_MIN above K_MEAN', lambda t: re.sub(r'(\|\s*seatA\s*\|\s*)[\d.]+(\s*\|\s*)[\d.]+(\s*\|)',
                                            r'\g<1>9.9\g<2>1.0\g<3>', t, count=1)),
    ('missing seat', lambda t: re.sub(r'^\| seatC .*\n', '', t, count=1, flags=re.M)),
]


def self_test():
    if not LEDGER.exists():
        print('SELF-TEST: 账本不存在，无法自测')
        return 1
    text = LEDGER.read_text(encoding='utf-8')
    base = check(text)
    if base:
        print('SELF-TEST: the unmutated ledger is NOT clean — fix it first:')
        for e in base:
            print('   ', e)
        return 1
    print('SELF-TEST: unmutated ledger clean')
    bad = 0
    for name, mut in MUTATIONS:
        m = mut(text)
        if m == text:
            print(f'  {name:<24} *** mutation was a no-op ***')
            bad += 1
            continue
        try:
            errs = check(m)
        except AssertionError as e:
            errs = [f'assertion: {e}']
        if errs:
            print(f'  {name:<24} caught: {errs[0][:110]}')
        else:
            print(f'  {name:<24} *** NOT CAUGHT ***')
            bad += 1
    print(f'\n  mutations: {len(MUTATIONS)}  uncaught: {bad}')
    assert bad == 0, 'mutation testing found an uncaught mutation'
    return 0


def main():
    if '--self-test' in sys.argv:
        return self_test()
    if not LEDGER.exists():
        print(f'LEDGER PROBLEMS:\n  - 账本文件不存在: {LEDGER.name}')
        return 1
    try:
        errs = check(LEDGER.read_text(encoding='utf-8'))
    except AssertionError as e:
        print(f'LEDGER PROBLEMS:\n  - 账本结构断言失败: {e}')
        return 1
    if errs:
        print('LEDGER PROBLEMS:')
        for e in errs:
            print('  -', e)
        return 1
    print('LEDGER CHECK: OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())

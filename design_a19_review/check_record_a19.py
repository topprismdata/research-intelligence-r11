"""A19 记录交叉核对器（§9.8：记录自述必须与产物对账）。

防的是「记录自己宣称的那些数」与「产物实际是那些数」不一致。
**按上下文抽取**每个自述数（绝不问「这个数是否在已知集合里」——那种问法看不见
属于任何已知集合的数），再与产物复算值比对。

核对项
------
1. 候选/父件/参考件的摘要
2. 三相位的通过数、总数、失败判据 id
3. 逐记录的规范摘要（与套件写入的 canonical_digest 比对 ⇒ 能发现**状态互换**）
4. 像素恒等三腿的数值与逐视图差分
5. 盲评包：16 张 PNG 在包内、摘要与清单一致
6. 三相位的原始 results.json 在包内，source_sha256 / 记录数 / 失败 id / 通过数与摘要一致
7. 账本：总数与分桶（委托 check_ledger_a19.py）
8. 席位分数对**席位原话文件**（委托 check_ledger_a19.py）
9. 记录里写了两遍的数（散文字段 vs 表格列）必须一致

变异测试（工件级，§10.1 要求非空洞）
------------------------------------
    M1  删除一张盲评包 PNG / M2 破坏清单里的一个摘要 /
    M3  翻转一条记录的状态 / M3b 同一 test_id 的纯状态互换（计数与集合全不变，
        只有逐记录表摘要能抓到）/ M4 改动父件 HTML 的一个字节
        —— 每个都必须被对应的检查抓到，且错误信息必须指名被破坏的东西。
"""
import hashlib
import json
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent

A19 = HERE / 'A19.html'
A18P = HERE / 'A18_parent.html'
A7B = HERE / 'A7_baseline.html'
REVIEW = HERE / 'Review.md'
PACKET = HERE / 'packet'
IDENTITY = HERE / 'a19_identity.json'
RESULTS = {p: HERE / f'results_{p}.json'
           for p in ('A7_CONTROL', 'RED_A18', 'GREEN_A19')}

PHASES = ['A7_CONTROL', 'RED_A18', 'GREEN_A19']
DISCRIMINATING = {'A19_route_no_crash', 'A19_contrast_aa', 'A19_no_heading_jump'}
INVARIANT = {'A19_invariant_pipeline_cards', 'A19_invariant_footer_present'}

# 规范化实现只有一份（a19_records.py）；生成器逐字注入判据套件，本核对器也用它复算。
# 载入失败 ⇒ 直接失败（不许悄悄跳过摘要核对）。
sys.path.insert(0, str(HERE))
try:
    from a19_records import canonical_digest
except Exception as _e:  # pragma: no cover
    raise SystemExit(f'无法载入规范化实现 a19_records.py: {_e!r}')


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def parse_machine_table(text):
    """抽取 Review.md 的「机器核对表」：| key | value | 的键值对。"""
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith('|'):
            continue
        cells = [c.strip().strip('`').strip() for c in line.strip('|').split('|')]
        if len(cells) != 2:
            continue
        if cells[0].lower() in ('key', '---', '') or set(cells[0]) <= set('-: '):
            continue
        out[cells[0]] = cells[1]
    return out


def phase_facts(ph, res=None):
    """从**给定**的结果文件复算该相位的全部事实。

    两个要点（都曾是漏网原因）：
      * 必须用传入的 res，不能回落到全局 RESULTS —— 否则注入的变异文件
        不会被比较；
      * canonical_digest 必须由**逐记录表复算**，不能直接抄文件里的字段 ——
        抄字段等于「记录自己证明自己」，状态互换（FAIL→PASS 同时 PASS→FAIL）
        会同时骗过失败集合与通过计数。
    """
    src = (res or RESULTS)[ph]
    d = json.loads(src.read_text())
    recs = d['results']
    fails = sorted({r['test_id'] for r in recs if r['status'] != 'PASS_REPORTED'})
    npass = sum(1 for r in recs if r['status'] == 'PASS_REPORTED')
    stored = d.get('canonical_digest')
    recomputed = canonical_digest(recs)
    return {'total': len(recs), 'pass': npass, 'failing_ids': fails,
            'canonical_digest': recomputed,
            'stored_canonical_digest': stored,
            'digest_matches': stored == recomputed,
            'source_sha256': d['source_sha256']}


def check(review_text=None, packet_dir=None, results=None, ident=None, parent=None):
    """跑全部核对；返回 (错误列表, 错误信息列表)。"""
    text = review_text if review_text is not None else REVIEW.read_text(encoding='utf-8')
    m = parse_machine_table(text)
    pdir = packet_dir or PACKET
    res = results or RESULTS
    idn = ident if ident is not None else json.loads(IDENTITY.read_text())
    parent_path = parent or A18P

    errors = []
    msgs = []

    def need(key):
        if key not in m:
            errors.append(f'Review.md 机器核对表缺键: {key}')
            return None
        return m[key]

    # ---- 1. 摘要
    for key, path in (('A19_sha256', A19), ('A18_parent_sha256', A18P), ('A7_baseline_sha256', A7B)):
        got = need(key)
        if got is not None and got != sha(path):
            errors.append(f'{key}: Review 记 {got[:16]}… 实物 {sha(path)[:16]}… 不符')

    # ---- 2/3. 三相位
    facts = {}
    for ph in PHASES:
        f = facts[ph] = phase_facts(ph, res)
        # 逐记录表摘要：文件里记的值 vs 由逐记录表复算的值
        if not f['digest_matches']:
            errors.append(
                f'phase_{ph}: results 内记录的 canonical_digest '
                f'{str(f["stored_canonical_digest"])[:16]}… 与逐记录表复算值 '
                f'{f["canonical_digest"][:16]}… 不符 ⇒ 逐记录表被改动')
        for key, want in ((f'phase_{ph}_total', f['total']),
                          (f'phase_{ph}_pass', f['pass']),
                          (f'phase_{ph}_canonical_digest', f['canonical_digest'])):
            got = need(key)
            if got is not None and got != str(want):
                errors.append(f'{key}: Review 记 {str(got)[:20]}… 实测 {str(want)[:20]}… 不符')
        # 失败 id 集合用**摘要**登记（列表可能很长，逐字抄录易错；摘要同样能对账）
        got = need(f'phase_{ph}_failing_ids')
        if got is not None:
            want_d = hashlib.sha256(','.join(f['failing_ids']).encode()).hexdigest()[:16]
            if got != want_d:
                errors.append(f'phase_{ph}_failing_ids: Review 记 {got} 实测 {want_d} 不符（失败 id 集合摘要）')

    # RED 必须恰好失败 DISCRIMINATING，GREEN 必须全绿
    if set(facts['RED_A18']['failing_ids']) != DISCRIMINATING:
        errors.append(f'RED_A18 失败集 {facts["RED_A18"]["failing_ids"]} 不是 DISCRIMINATING 集 {sorted(DISCRIMINATING)}')
    if facts['GREEN_A19']['failing_ids']:
        errors.append(f'GREEN_A19 仍有失败判据: {facts["GREEN_A19"]["failing_ids"]}')

    # ---- 4. 像素恒等三腿
    legs = idn.get('legs', {})
    for key, want in (('identity_leg1_unscoped_px', legs.get('leg1_detail', {}).get('total_px')),
                      ('identity_leg2_scoped_px', legs.get('leg2_detail', {}).get('total_px'))):
        got = need(key)
        if got is not None and want is not None and int(got) != int(want):
            errors.append(f'{key}: Review 记 {got} 实测 {want} 不符')
    for r in idn.get('views', []):
        key = 'identity_view_' + r['view'].replace('.png', '')
        got = need(key)
        if got is not None and int(got) != int(r.get('diff_px', -1)):
            errors.append(f'{key}: Review 记 {got} 实测 {r.get("diff_px")} 不符')

    # ---- 5. 盲评包
    pngs = sorted(pdir.glob('*.png'))
    got = need('packet_files')
    if got is not None and int(got) != len(pngs):
        errors.append(f'packet_files: Review 记 {got} 盘上 {len(pngs)} 不符')
    mani = pdir / 'packet_manifest.sha256'
    if not mani.exists():
        errors.append('盲评包缺 packet_manifest.sha256')
    else:
        listed = {}
        for line in mani.read_text(encoding='utf-8').splitlines():
            if not line.strip():
                continue
            dg, _, nm = line.partition('  ')
            listed[nm.strip()] = dg.strip()
        for nm, dg in listed.items():
            f = pdir / nm
            if not f.exists():
                errors.append(f'盲评包清单登记的 {nm} 在盘上缺失')
            elif sha(f) != dg:
                errors.append(f'盲评包 {nm} 的摘要与清单不符')
        extra = [p.name for p in pngs if p.name not in listed]
        if extra:
            errors.append(f'盲评包里有清单未登记的文件: {extra}')

    # ---- 6. 三相位原始结果在包内且与摘要一致
    for ph in PHASES:
        if not res[ph].exists():
            errors.append(f'包内缺 {res[ph].name}')
            continue
        d = json.loads(res[ph].read_text())
        if d['source_sha256'] != sha({'A7_CONTROL': A7B, 'RED_A18': parent_path, 'GREEN_A19': A19}[ph]):
            errors.append(f'{res[ph].name} 的 source_sha256 与实物不符')

    # ---- 7/8. 账本与席位分数（委托账本校验器）
    sys.path.insert(0, str(HERE))
    try:
        import check_ledger_a19 as CL
        lerrs = CL.check((HERE / 'a19_ledger.md').read_text(encoding='utf-8'))
        for e in lerrs:
            errors.append('账本: ' + e)
    except Exception as e:
        errors.append(f'账本校验器无法运行: {e!r}')

    # ---- 9. 写了两遍的数必须一致（散文「通过 N / M」 vs 机器核对表的两个列）
    # 散文句式：在提到某个相位名的行里出现 "N / M"
    for ph in PHASES:
        line = next((ln for ln in text.splitlines() if ph in ln and re.search(r'\d+\s*/\s*\d+', ln)), None)
        if line is None:
            errors.append(f'散文里找不到 {ph} 的「通过 N / M」句（写了两遍的数必须能对上）')
            continue
        npass, ntot = (int(x) for x in re.search(r'(\d+)\s*/\s*(\d+)', line).groups())
        tp, tt = m.get(f'phase_{ph}_pass'), m.get(f'phase_{ph}_total')
        if tp is None or tt is None:
            errors.append(f'{ph}: 机器核对表缺 phase_{ph}_pass / phase_{ph}_total')
            continue
        if (npass, ntot) != (int(tp), int(tt)):
            errors.append(f'{ph}: 散文写 {npass}/{ntot}，机器核对表写 {tp}/{tt} —— 两处不一致')
    return errors, msgs


# ------------------------------------------------------------- 变异测试（工件级）
def mutation_self_test():
    base = REVIEW.read_text(encoding='utf-8')
    errs, _ = check()
    assert not errs, f'未变异的记录本就不干净: {errs[:3]}'
    print('MUTATION SELFTEST: unmutated record clean')
    tmp = HERE / '_mut_tmp'
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    bad = 0
    try:
        # M1 删一张盲评包 PNG
        shutil.rmtree(tmp / 'p1', ignore_errors=True)
        shutil.copytree(PACKET, tmp / 'p1')
        (tmp / 'p1' / 'K_1_home_1440.png').unlink()
        e, _ = check(packet_dir=tmp / 'p1')
        hit = any('K_1_home_1440' in x or 'packet_files' in x for x in e)
        print(f'  M1 删除盲评包 PNG            : {"caught" if hit else "*** NOT CAUGHT ***"}  {e[:1]}')
        bad += 0 if hit else 1

        # M2 破坏清单里的一个摘要
        shutil.rmtree(tmp / 'p2', ignore_errors=True)
        shutil.copytree(PACKET, tmp / 'p2')
        t = (tmp / 'p2' / 'packet_manifest.sha256').read_text(encoding='utf-8')
        (tmp / 'p2' / 'packet_manifest.sha256').write_text(
            t.replace(t.split('\n')[0], ('0' * 64) + '  K_1_home_1440.png'), encoding='utf-8')
        e, _ = check(packet_dir=tmp / 'p2')
        hit = any('K_1_home_1440' in x for x in e)
        print(f'  M2 破坏清单摘要              : {"caught" if hit else "*** NOT CAUGHT ***"}  {e[:1]}')
        bad += 0 if hit else 1

        # M3 翻转一条记录的状态
        shutil.rmtree(tmp / 'r3', ignore_errors=True)
        tmp.mkdir(exist_ok=True)
        res3 = {}
        for ph in PHASES:
            d = json.loads(RESULTS[ph].read_text())
            for r in d['results']:
                if r['status'] == 'PASS_REPORTED':
                    r['status'] = 'FAIL_REPORTED'
                    break
            res3[ph] = tmp / f'results_{ph}.json'
            res3[ph].write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
        e, _ = check(results=res3)
        hit = any('phase_GREEN_A19' in x or 'phase_RED_A18' in x or 'canonical_digest' in x for x in e)
        print(f'  M3 翻转一条记录的状态        : {"caught" if hit else "*** NOT CAUGHT ***"}  {e[:1]}')
        bad += 0 if hit else 1

        # M3b 纯状态互换：同一 test_id 的两个视口互换状态
        #      ⇒ 总数 / 通过数 / 失败 id 集合三者**全部不变**
        #      ⇒ 只有「逐记录表摘要」能抓到（这正是 canonical_digest 存在的理由）
        res3b = {}
        swapped_ph = None
        for ph in PHASES:
            d = json.loads(RESULTS[ph].read_text())
            recs = d['results']
            if swapped_ph is None:
                by = defaultdict(list)
                for i, r in enumerate(recs):
                    by[r['test_id']].append(i)
                for tid, idxs in by.items():
                    if len({recs[i]['status'] for i in idxs}) < 2:
                        continue
                    ip = next(i for i in idxs if recs[i]['status'] == 'PASS_REPORTED')
                    iff = next(i for i in idxs if recs[i]['status'] != 'PASS_REPORTED')
                    recs[ip]['status'], recs[iff]['status'] = \
                        recs[iff]['status'], recs[ip]['status']
                    swapped_ph = ph
                    break
            res3b[ph] = tmp / f'results_swap_{ph}.json'
            res3b[ph].write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
        assert swapped_ph, '没有可用于互换的同 test_id 混合状态记录'
        e, _ = check(results=res3b)
        hit = any('canonical_digest' in x for x in e)
        # 证明摘要才是唯一的探测器：计数/集合类错误一个都不许出
        non_digest = [x for x in e if 'canonical_digest' not in x]
        assert not non_digest, f'M3b 本应只由摘要抓到，却另有错误: {non_digest}'
        print(f'  M3b 同 test_id 状态互换       : {"caught" if hit else "*** NOT CAUGHT ***"}  {e[:1]}')
        bad += 0 if hit else 1

        # M4 改父件 HTML 的一个字节
        shutil.rmtree(tmp / 'p4', ignore_errors=True)
        shutil.copytree(PACKET, tmp / 'p4')
        b = bytearray(A18P.read_bytes())
        b[len(b) // 2] = (b[len(b) // 2] + 1) % 256
        (tmp / 'A18_parent.html').write_bytes(bytes(b))
        e, _ = check(parent=tmp / 'A18_parent.html')
        # 父件被改后，results_RED_A18 的 source_sha256 与实物不再一致
        hit = any('source_sha256' in x for x in e) or any('A18_parent_sha256' in x for x in e)
        print(f'  M4 改父件 HTML 一个字节      : {"caught" if hit else "*** NOT CAUGHT ***"}  {e[:1]}')
        bad += 0 if hit else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'\n  artifact-level mutations uncaught: {bad}')
    assert bad == 0, 'mutation self-test found an uncaught mutation'
    return 0


def main():
    if '--mutation-self-test' in sys.argv:
        return mutation_self_test()
    errs, _ = check()
    if errs:
        print('RECORD PROBLEMS:')
        for e in errs:
            print('  -', e)
        return 1
    print('RECORD CROSS-CHECK: OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())

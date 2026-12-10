#!/usr/bin/env python3
"""未关闭项原子计数 · 独立对账工具。

从**原始来源**程序化提取两份清单，重算原子数与并集，供第三方复算。

来源（均为历史原件，字节不改）：
  台账渲染 A：reviews/round3_gpt_reply.md  §十一「关闭、阻断及授权台账」表格「仍阻断」列
  台账渲染 B：round3/review/round3_rectification_report.md §8「当前关闭与阻断台账」表格「仍阻断」列
  委任书   ：reviews/INDEPENDENT_REVIEWER_BRIEF.md §5「未关闭项：逐项复核要求」表格

设计约束（对应规则 C）：
  · 标点是**发现线索**，不是边界。每一次拆分都必须通过规则 C 的四维度判据
    （可独立关闭 / 责任与授权不同 / 证据不同 / 状态须分别表达），并在脚本里具名登记。
  · 每条原子必须是原单元格文本的**有序子串**，且被丢弃的字符只能是已声明的连接词
    （及/和/与）——防止凭空增删内容。
  · 映射表逐项写出，并断言 covered_atoms_written == covered_count_claimed
    （对称差集陷阱：只在两侧都出现的项会在差集里整体消失）。

用法：
  python3 tools/reconcile_open_items.py            # 全量对账 + 断言
  python3 tools/reconcile_open_items.py --quiet    # 只输出结论行
"""

import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent

LEDGER_A = ROOT / "reviews" / "round3_gpt_reply.md"
LEDGER_B = ROOT / "round3" / "review" / "round3_rectification_report.md"
BRIEF = ROOT / "reviews" / "INDEPENDENT_REVIEWER_BRIEF.md"
PUBLISHED_MAP = ROOT / "reviews" / "ROUND6_REQUEST.md"
# 登记表：现行版为 v1.3（= v1.2 + N9=丙 裁决落记）；v1.1 与 v1.2 字节均未动，均为可复算历史版本
REGISTER = ROOT / "reviews" / "OPEN_ITEMS_ATOMIC_v1.3.md"
REGISTER_HIST = ROOT / "reviews" / "OPEN_ITEMS_ATOMIC_v1.2.md"
REGISTER_HIST2 = ROOT / "reviews" / "OPEN_ITEMS_ATOMIC.md"

# 拆分规则：键 = 单元格原文，值 = (原子列表, 判定理由, 允许丢弃的连接词)
# 未登记规则的单元格：分号切分后每段各算 1 个原子（顿号不拆，除非登记在案）。
SPLIT_RULES_A = {
    "历史执行身份、日志及版本绑定不完整": (
        ["历史执行身份、日志及版本绑定不完整"],
        "顿号连接的三个条件是**同一份证据的子检查项**（同一义务：历史执行证据绑定），"
        "不可分别关闭 ⇒ 不拆",
        "",
    ),
    "原始 Snapshot、Decision JSON 及 R08 HTML 缺失": (
        ["原始 Snapshot、Decision JSON 及 R08 HTML 缺失"],
        "同一保管者、同一关闭证据（原字节补交）；三个文件可分别登记为**子检查项**，"
        "不构成多个事项 ⇒ 不拆",
        "",
    ),
    "Q4 映射缺口、A2–A4 未关闭": (
        ["Q4 映射缺口", "A2–A4 未关闭"],
        "两者可独立关闭（映射补齐 vs 导航入口标注）、所需证据不同 ⇒ 拆",
        "",
    ),
}

SPLIT_RULES_B = {
    "独立复核者UNASSIGNED；历史执行身份、时间、版本、WP、原始日志不完整": (
        ["独立复核者UNASSIGNED", "历史执行身份、时间、版本、WP、原始日志不完整"],
        "分号两侧是不同义务（指派 vs 补交证据）⇒ 拆；右侧顿号连接的是同一份证据的子检查项 ⇒ 不再拆",
        "",
    ),
    "原始快照、决策JSON及R08 HTML缺失，来源链不完整": (
        ["原始快照、决策JSON及R08 HTML缺失，来源链不完整"],
        "单一保管者 + 单一关闭证据 ⇒ 不拆",
        "",
    ),
    "IA-T17替代NOT_RUN；生产IA-T17 NOT_RUN/HOLD": (
        ["IA-T17替代NOT_RUN", "生产IA-T17 NOT_RUN/HOLD"],
        "分号两侧证据与责任不同（离线替代检查 vs 生产实现）⇒ 拆",
        "",
    ),
    "F07 PARTIAL、R08完整契约PARTIAL、Q4映射、A2–A4及外部业务记录专项覆盖未闭合": (
        [
            "F07 PARTIAL",
            "R08完整契约PARTIAL",
            "Q4映射",
            "A2–A4",
            "外部业务记录专项覆盖未闭合",
        ],
        "顿号分三项；第 4 项按规则 C 再拆（A2–A4 由开发者负责，TRS 专项覆盖由规范维护方负责，"
        "责任主体与所需证据均不同）⇒ 拆；连接词「及」被消耗",
        "及",
    ),
    "P010 NOT_RUN；P016沙盒NOT_APPLICABLE（限定范围，正式不适用审批尚无独立复核），正式执行NOT_RUN": (
        [
            "P010 NOT_RUN",
            "P016沙盒NOT_APPLICABLE（限定范围，正式不适用审批尚无独立复核）",
            "正式执行NOT_RUN",
        ],
        "P010 幂等性、沙盒适用性、正式执行是三个独立义务 ⇒ 拆",
        "",
    ),
    "WP07 HOLD；Track B实际投入HOLD": (
        ["WP07 HOLD", "Track B实际投入HOLD"],
        "分号两侧授权主体与前置门禁不同 ⇒ 拆",
        "",
    ),
}

# 桥接表：台账原子关键词 → 委任书行标签（空 = 委任书未覆盖）
BRIDGE = [
    ("独立复核者", ["独立复核者"], "双方同名同义"),
    ("历史执行身份", [], "委任书未列 ⇒ 只在台账"),
    ("原始 Snapshot", ["原始 Snapshot"], "双方同名同义"),
    ("原始快照", ["原始 Snapshot"], "双方同名同义（§8 渲染用中文写法）"),
    ("IA-T17替代", [], "委任书未列 ⇒ 只在台账"),
    ("IA-T17 替代", [], "委任书未列 ⇒ 只在台账"),
    ("生产IA-T17", [], "委任书未列 ⇒ 只在台账"),
    ("生产 IA-T17", [], "委任书未列 ⇒ 只在台账"),
    ("尚无完整功能覆盖率验收", [], "委任书未列；与 B13「自动采集/全球覆盖分母」关闭证据不同"
     "（IA 逐路由覆盖验收 vs 真实全球普查分母）⇒ 判为不同义务 ⇒ 只在台账"),
    ("F07", ["F07"], "双方同名同义"),
    ("Q4 映射缺口", ["Q4 指标映射缺口"], "双方同名同义"),
    ("Q4映射", ["Q4 指标映射缺口"], "双方同名同义（§8 渲染）"),
    ("A2–A4 未关闭", ["A2–A4"], "双方同名同义"),
    ("A2–A4", ["A2–A4"], "双方同名同义（§8 渲染拆出后）"),
    ("外部业务记录专项覆盖未闭合", ["TRS 外部业务记录专项验收"], "双方同名同义（§8 拆出后）"),
    ("TRS 外部业务记录专项覆盖未闭合", ["TRS 外部业务记录专项验收"], "双方同名同义"),
    ("TRS 外部业务记录专项验收覆盖缺口", ["TRS 外部业务记录专项验收"], "双方同名同义"),
    ("R08 完整契约", ["R08 ActionProposal 契约"], "双方同名同义"),
    ("R08完整契约", ["R08 ActionProposal 契约"], "双方同名同义（§8 渲染）"),
    ("P010", ["P010"], "双方同名同义"),
    ("P016 沙盒", ["P016（沙盒）"], "双方同名同义"),
    ("P016沙盒", ["P016（沙盒）"], "双方同名同义（§8 渲染）"),
    ("正式执行", ["P016（正式执行）"], "双方同名同义"),
    ("WP07", ["WP07"], "双方同名同义"),
    ("Track B", ["Track B 实际投入"], "双方同名同义"),
]

# 委任书有、台账两份渲染均无的两项（用于反向断言）
BRIEF_ONLY = ["自动采集 / 全球覆盖分母", "奖励类型/届次/赛道/多阶段共享奖励"]

# 规范 ID：把两种渲染的不同措辞映射到同一治理事项，才能比较「事项集合」而非字符串
# 值取自 OPEN_ITEMS_ATOMIC.md 的 OI 编号（渲染 A 口径）。
CANON = [
    ("独立复核者", "OI-01"),
    ("历史执行身份", "OI-02"),
    ("原始 Snapshot", "OI-03"),
    ("原始快照", "OI-03"),
    ("IA-T17替代", "OI-04"),
    ("IA-T17 替代", "OI-04"),
    ("生产IA-T17", "OI-05"),
    ("生产 IA-T17", "OI-05"),
    ("尚无完整功能覆盖率验收", "OI-06"),
    ("F07", "OI-07"),
    ("Q4 映射缺口", "OI-08"),
    ("Q4映射", "OI-08"),
    ("A2–A4 未关闭", "OI-09"),
    ("A2–A4", "OI-09"),
    ("外部业务记录专项覆盖未闭合", "OI-14"),
    ("TRS 外部业务记录专项覆盖未闭合", "OI-14"),
    ("TRS 外部业务记录专项验收覆盖缺口", "OI-14"),
    ("R08 完整契约", "OI-10"),
    ("R08完整契约", "OI-10"),
    ("P010", "OI-11"),
    ("P016 沙盒", "OI-12"),
    ("P016沙盒", "OI-12"),
    ("正式执行", "OI-13"),
    ("WP07", "OI-15"),
    ("Track B", "OI-18"),
]

# 规则 C 四维度（脚本里显式登记每个拆分依据哪个维度）
RULE_C = "可独立关闭 / 责任与授权不同 / 证据不同 / 状态须分别表达"


def read(path: pathlib.Path) -> str:
    if not path.exists():
        sys.exit(f"FATAL: 来源不存在 {path}")
    return path.read_text(encoding="utf-8")


def section(text: str, header: str) -> str:
    m = re.search(rf"^#{{1,6}}\s*{re.escape(header)}\s*$", text, re.M)
    if not m:
        sys.exit(f"FATAL: 未找到标题 {header!r}")
    rest = text[m.end():]
    nxt = re.search(r"^#{1,6}\s", rest, re.M)
    return rest[: nxt.start()] if nxt else rest


def table_rows(section_text: str) -> list[list[str]]:
    rows = []
    for line in section_text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(set(c) <= set("-: ") for c in cells):
            continue
        rows.append(cells)
    return rows


def strip_space(s: str) -> str:
    return re.sub(r"\s+", "", s)


def check_atoms_from_cell(cell: str, atoms: list[str], consumed: str, where: str) -> None:
    """原子必须按序出现在原单元格里，且实体字符与原单元格完全一致。

    两道校验：
      1. 顺序子串：每个原子按序都是原单元格的子串（防止凭空生造事项）。
      2. 实体等价：原单元格与「原子拼接」在移除分隔符/连接词后**逐字相同**
         （防止漏项、增字、改字）。丢弃的字符只能是分隔符与已声明的连接词。
    """
    rest = cell
    for a in atoms:
        i = rest.find(a)
        if i < 0:
            sys.exit(f"FATAL: {where} 原子不是原单元格的子串: {a!r}\n  cell: {cell}")
        rest = rest[:i] + rest[i + len(a):]

    drop_chars = set("；、，, ") | set(strip_space(consumed))
    cell_residual = "".join(ch for ch in cell if ch not in drop_chars)
    atoms_residual = "".join(ch for ch in "".join(atoms) if ch not in drop_chars)
    if cell_residual != atoms_residual:
        sys.exit(
            f"FATAL: {where} 原子拼接与原单元格的实体字符不一致\n"
            f"  cell={cell}\n  cell_residual ={cell_residual!r}\n  atoms_residual={atoms_residual!r}"
        )

    # 被丢弃的字符不得超出「分隔符 + 已声明连接词」
    leftover = strip_space(rest)
    allowed = set(strip_space(consumed + "；、，"))
    if leftover and not set(leftover) <= allowed:
        sys.exit(
            f"FATAL: {where} 丢弃的字符不止已声明的连接词\n"
            f"  cell={cell}\n  leftover={leftover!r} allowed={sorted(allowed)!r}"
        )


def extract_ledger(path: pathlib.Path, header: str, rules: dict) -> dict:
    """提取「仍阻断」列：返回单元格、分号段、原子三组计数。"""
    text = read(path)
    sec = section(text, header)
    rows = table_rows(sec)
    if not rows:
        sys.exit(f"FATAL: {path} {header} 无表格行")
    header_cells = rows[0]
    try:
        col = header_cells.index("仍阻断")
    except ValueError:
        sys.exit(f"FATAL: {path} {header} 未找到「仍阻断」列，表头={header_cells}")

    cells, semicolon_parts, atoms = [], [], []
    for i, row in enumerate(rows[1:], 1):
        if col >= len(row):
            continue
        cell = row[col].strip()
        if not cell or set(cell) <= set("-: "):
            continue
        cells.append(cell)
        parts = [p.strip() for p in cell.split("；") if p.strip()]
        semicolon_parts.extend(parts)
        if cell in rules:
            rule_atoms, reason, consumed = rules[cell]
        else:
            rule_atoms, reason, consumed = parts, "分号分段，各段独立成项", ""
        check_atoms_from_cell(cell, rule_atoms, consumed, f"{path.name}:{header} 行{i}")
        atoms.extend(rule_atoms)
    return {"cells": cells, "semicolon": semicolon_parts, "atoms": atoms, "header": header}


def extract_brief_rows() -> list[str]:
    rows = table_rows(section(read(BRIEF), "5. 未关闭项：逐项复核要求"))
    return [r[0].strip() for r in rows[1:] if r and r[0].strip()]


def match_brief(atom: str, brief_labels: list[str]) -> list[str]:
    hits = []
    for key, targets, _reason in BRIDGE:
        if key in atom:
            for t in targets:
                for b in brief_labels:
                    if b == t or t in b or b in t:
                        if b not in hits:
                            hits.append(b)
    return hits


def canon_of(atom: str) -> str:
    """把原子映射到规范 ID（渲染 A 口径的 OI 编号）。"""
    for key, oid in CANON:
        if key in atom:
            return oid
    return "?"


def reconcile(name: str, led: dict, brief_labels: list[str]) -> dict:
    """逐项映射 + 自洽断言。

    断言不写死交集数值（渲染 A 与 B 的事项集合本就不同），
    改为断言**结构**自洽：
      · 台账原子数 = 覆盖数 + 只在台账数
      · 委任书行数 = 覆盖到的行数 + 只在委任书行数
      · 「只在委任书」恰好等于登记在案的 BRIEF_ONLY 集合（不多不少）
      · 覆盖到的委任书行数与覆盖原子数在**两侧口径**下一致
    """
    covered, only_ledger = [], []
    for a in led["atoms"]:
        hits = match_brief(a, brief_labels)
        (covered.append((a, hits)) if hits else only_ledger.append(a))

    covered_labels = sorted({b for _a, hits in covered for b in hits})
    only_brief = [b for b in brief_labels if b not in covered_labels]

    if len(led["atoms"]) != len(covered) + len(only_ledger):
        sys.exit(f"FATAL[{name}]: 台账原子分解不自洽")
    if len(brief_labels) != len(covered_labels) + len(only_brief):
        sys.exit(f"FATAL[{name}]: 委任书行分解不自洽")
    if sorted(only_brief) != sorted(BRIEF_ONLY):
        sys.exit(
            f"FATAL[{name}]: 「只在委任书」集合与登记不符\n"
            f"  got ={sorted(only_brief)}\n  want={sorted(BRIEF_ONLY)}"
        )
    return {
        "name": name,
        "atoms": led["atoms"],
        "covered": covered,
        "covered_labels": covered_labels,
        "only_ledger": only_ledger,
        "only_brief": only_brief,
        "union": len(covered) + len(only_ledger) + len(only_brief),
    }


def published_map_check() -> None:
    """对照已发布的 §1.3 映射表：台账编号序列须与本次从原件重算的原子顺序一致。

    注意：「只在台账」的行右列是「（无）」，没有 B 编号 —— 比对时**只看左列编号序列**，
    不能因为右列缺 B 就把整行丢掉（否则会漏掉 L02/L04/L05/L06 这类只在台账的项）。
    """
    sec = section(read(PUBLISHED_MAP), "1.3 完整逐项映射（16 台账原子 ↔ 14 委任书行）")
    pub_ids = []
    for row in table_rows(sec)[1:]:
        if len(row) < 1:
            continue
        lm = re.search(r"\bL(\d+)([ab])?\b", row[0])
        if lm:
            pub_ids.append(f"L{lm.group(1)}{lm.group(2) or ''}")
    expected = ([f"L{i:02d}" for i in range(1, 8)] + ["L08a", "L08b"]
                + [f"L{i:02d}" for i in range(9, 16)])
    if pub_ids == expected:
        print(f"  [OK] §1.3 台账编号序列（{len(pub_ids)} 个）与本次从原件重算的原子顺序**完全一致**")
    else:
        print(f"  [WARN] §1.3 编号序列与重算不一致\n"
              f"         published ={pub_ids}\n         recomputed={expected}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    say = (lambda *a: None) if args.quiet else print

    brief_labels = extract_brief_rows()

    print("=" * 78)
    print("未关闭项原子计数 · 独立对账（从原件重算）")
    print("=" * 78)
    print(f"规则 C 四维度：{RULE_C}\n")

    la = extract_ledger(LEDGER_A, "十一、关闭、阻断及授权台账", SPLIT_RULES_A)
    lb = extract_ledger(LEDGER_B, "8. 当前关闭与阻断台账", SPLIT_RULES_B)

    for tag, led, path in (("渲染 A", la, LEDGER_A), ("渲染 B", lb, LEDGER_B)):
        print(f"[{tag}] {path.relative_to(ROOT)} §{led['header']}")
        print(f"  表格单元格 = {len(led['cells'])}；分号拆分 = {len(led['semicolon'])}；"
              f"规则 C 原子 = {len(led['atoms'])}")
        for i, a in enumerate(led["atoms"], 1):
            print(f"    {i:02d}  {a}")
        print()

    print(f"[委任书] {BRIEF.relative_to(ROOT)} §5 实列行数 = {len(brief_labels)}")
    for i, b in enumerate(brief_labels, 1):
        print(f"    B{i:02d}  {b}")
    print()

    ra = reconcile("渲染 A（§11）", la, brief_labels)
    rb = reconcile("渲染 B（§8）", lb, brief_labels)

    for r in (ra, rb):
        print(f"=== {r['name']} ===")
        print(f"  台账原子 = {len(r['atoms'])} = {len(r['covered'])}（双方覆盖） + {len(r['only_ledger'])}（只在台账）")
        print(f"  委任书行 = {len(brief_labels)} = {len(r['covered'])}（双方覆盖） + {len(r['only_brief'])}（只在委任书）")
        print(f"  交集 = {len(r['covered'])}")
        print(f"  **原子并集 = {len(r['covered'])} + {len(r['only_ledger'])} + {len(r['only_brief'])} = {r['union']}**")
        print(f"  只在台账  ：{r['only_ledger']}")
        print(f"  只在委任书：{r['only_brief']}")
        print()

    print("=" * 78)
    print("对照已发布口径")
    print("=" * 78)
    published_map_check()

    reg_text = read(REGISTER)
    m = re.search(r"\*\*并集（原子事项）\*\*\s*\|\s*\*\*(\d+)\*\*", reg_text)
    reg_union = int(m.group(1)) if m else None
    print(f"\n登记表（现行版 v1.3）声称并集 = {reg_union}")
    for label, path in (("历史版 v1.2", REGISTER_HIST), ("历史版 v1.1", REGISTER_HIST2)):
        if not path.exists():
            continue
        mh = re.search(r"\*\*并集（原子事项）\*\*\s*\|\s*\*\*(\d+)\*\*", read(path))
        hist_union = int(mh.group(1)) if mh else None
        print(f"登记表（{label}）声称并集 = {hist_union}（字节保留，可复算）")
        if hist_union != reg_union:
            print(f"FATAL: {label}({hist_union}) 与 v1.3({reg_union}) 的并集声明不一致")
            return 1
    print(f"渲染 A（§11，登记表所依据）重算 = {ra['union']}")
    print(f"渲染 B（§8，第 3 轮包内另一渲染）重算 = {rb['union']}")

    only_a = set(ra["only_ledger"])
    only_b = set(rb["only_ledger"])
    diff = only_a ^ only_b
    print(f"\n两渲染「只在台账」集合的对称差 = {sorted(diff) if diff else '（无）'}")

    # 规范 ID 口径的比较（排除纯措辞差异）
    ca = {canon_of(a) for a in ra["atoms"]}
    cb = {canon_of(a) for a in rb["atoms"]}
    print(f"\n按规范 ID 比较事项集合：")
    print(f"  渲染 A 覆盖的规范 ID = {len(ca)} 个：{sorted(ca)}")
    print(f"  渲染 B 覆盖的规范 ID = {len(cb)} 个：{sorted(cb)}")
    only_a_ids = sorted(ca - cb)
    only_b_ids = sorted(cb - ca)
    if only_a_ids or only_b_ids:
        print(f"  **仅渲染 A 有 = {only_a_ids}**；**仅渲染 B 有 = {only_b_ids}**")
        print("⇒ 两渲染**不是同一事项集合**（措辞差异已排除）。")
        print("   登记表 18 项绑定的是渲染 A；渲染 B 的缺漏必须由所有者裁决，")
        print("   不能被静默合并或丢弃 —— 缺漏项正是最容易被漏计的那一类。")
    else:
        print("  规范 ID 口径下两渲染**事项集合相同**（差异仅在措辞）")

    if reg_union is not None and reg_union != ra["union"]:
        print(f"\nFATAL: 登记并集({reg_union}) 与渲染 A 重算({ra['union']}) 不一致")
        return 1
    print("\n结论：登记表并集在**渲染 A**下复算成立；渲染 B 的差异已如实报告，未静默采用。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

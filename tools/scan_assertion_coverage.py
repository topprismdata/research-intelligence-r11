#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""过期字面覆盖扫描器（ROI R12 治理链）

为什么是「登记表驱动」而不是「扫全部断言」：
  本链里有三类断言，**只有第一类**是缺陷——
    ① 过期字面：事实已变，原文仍写旧值 ⇒ 必须被带日期的追记**点名**；
    ② 当前仍为真的断言（如「OI-01 仍不关闭」）⇒ 不需要追记，追记它反而是噪声；
    ③ 冻结/已签署件与外部原文里的历史陈述 ⇒ **不得就地改写**（字节不可动），
       其覆盖由**旁侧活文档**的追记承担。
  「扫全部断言」会把 ② ③ 一并报出来 ⇒ 清单永远非空 ⇒ 验收无意义。
  故本脚本以**已知过期字面登记表**为驱动，逐条验证「每一处出现都被点名」。

覆盖判定（三选一即算覆盖）：
  A. 同一文件内，存在带日期的追记行或含行内取代标记（⇒ 现已 / 已被取代 / 已过期 /
     已签署 / 已完成 / 已执行 / 已取代）的行，且该行**引用了本条的 key**；
  B. 本条 key 出现在**同文件**某个「覆盖块」内（块 = 连续的引用行，如
     「v1.1 L67「…」⇒ 已过期」这种逐条点名式）；
  C. 若本文件属 FROZEN_FILES，则允许**跨文件**覆盖：由 CROSS_COVER 指定的活文档
     提供一条带日期的追记，且该追记引用了本条 key。

用法：
    python3 tools/scan_assertion_coverage.py
退出码：0 = 未被覆盖清单为空（扫干净）；1 = 存在未被覆盖项；2 = 脚本自身错误。

已知局限（勿据此认为「扫干净」= 全仓无过期字面）：
  1. **登记表驱动**：只检查 REGISTRY 里列出的 6 条过期字面。登记表外的过期字面
     **不会被发现** ⇒ 每次新增「已过期但保留原文」的事实，必须同时登记进 REGISTRY。
     新登记的条目必须配一个**旁侧活文档追记**（跨文件覆盖须指名目标文件或行号），
     否则该条会一直报 UNCOVERED——这是设计意图：宁可误报也不漏报。
  2. **同块就地覆盖窗口 +40 行**：covered_in_place 只在**同一 block 内、出现行之后
     40 行内**寻找取代动词。取代陈述若写在同块但**更靠后**（>40 行）或**另一个块**，
     则不算就地覆盖 ⇒ 可能误报（假阳性的未覆盖）。
  3. **块单元按 markdown 块前缀切分**：同一前缀（`> ` / `| `）的连续行算一块。
     前缀变化（如引用块中间插入普通段落）会把一个逻辑块切成两块。
  4. **跨文件覆盖仅对 FROZEN_FILES 生效，且要求覆盖块指名目标文件或行号**
     （如「v1.1 L67」）。若覆盖块只写了内容而没指名，会被判为未覆盖。
  5. **匹配前归一化**（去 `**` / `` ` `` / `__`）⇒ 字面里的 markdown 标记不影响命中；
     但这也意味着「**A**」与「A」被视为同一字面。
  6. **EXTERNAL_ORIGINALS 整份排除**：第三方裁决 / 外部评审回复是历史陈述，
     按纪律不改写、也不要求被本链的追记覆盖。
  7. **扫描器本身必须经变异测试**：见本文件末「变异测试」说明——
     不测就无法区分「扫干净」与「扫描器坏了」。
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCAN_DIRS = ["reviews"]

# ── 已知过期字面登记表 ─────────────────────────────────────────────
# pat  : 命中「过期字面出现处」的正则（在去标记后的行文本上匹配）
# key  : 覆盖行必须引用的证据词（全部出现才算覆盖）
# cross: 允许跨文件覆盖的活文档（仅当所在文件为 FROZEN_FILES 时才用）
REGISTRY = [
    {
        "id": "E1-wp00-not-started",
        "desc": "「WP00 审计尚未启动」——WP00 报告已于 2026-12-06 完成",
        "pat": [r"WP00 审计尚未启动", r"WP00 尚未启动"],
        "key": ["WP00"],
        "cross": [
            "reviews/ROUND5_REVIEWER_ADDENDUM.md",
            "reviews/OWNER_PENDING_DECISIONS.md",
            "reviews/ROUND5_VERDICT_LEDGER.md",
        ],
    },
    {
        "id": "E2-survey-not-executed",
        "desc": "「调查尚未执行」——WP07 只读调查已执行（2026-12-06 出结果）",
        "pat": [r"调查尚未执行"],
        "key": ["调查尚未执行"],
        "cross": [
            "reviews/ROUND5_REVIEWER_ADDENDUM.md",
            "reviews/ROUND5_VERDICT_LEDGER.md",
        ],
    },
    {
        "id": "E3-census-21",
        "desc": "「21 判据」——实为 19 判据（J 9 + R5-A 7 + R5-C 3）",
        "pat": [r"21 个新判据", r"21 判据"],
        "key": ["21"],
        "cross": ["reviews/OWNER_PENDING_DECISIONS.md"],
    },
    {
        "id": "E4-wp07-v1-counts",
        "desc": "「7 条可判定 / 8 HOLD / 9 UNKNOWN」——已由 5 ELIGIBLE / 17 HOLD / 2 UNKNOWN 取代",
        "pat": [r"7 条可判定", r"7 可判定"],
        "key": ["可判定"],
        "cross": [],
    },
    {
        "id": "E5-b5-93-pending-signature",
        "desc": "「§9.3 待签」——B5 §9.3 开发者确认已于 2026-12-07 签署",
        "pat": [r"§9\.3 待签", r"§9\.3 开发者确认待签"],
        "key": ["§9.3"],
        "cross": [],
    },
    {
        "id": "E6-oi12-owner-signature",
        "desc": "「OI-12 改判（须/待所有者签署）」——N6 已于 2026-12-06 签署，勘误层 E-01 生效",
        # 只命中「OI-12」与「所有者签署」同行的写法，避免误伤勘误层/委任书里
        # 其他「待所有者签署」（那些指的是**本文件自身**的签署，不是 OI-12 的）。
        "pat": [r"OI-12.*(?:须|待)所有者签署"],
        "key": ["OI-12"],
        # 两处旁侧追记：台账 §6 表后（逐处指名完整表）＋ 待决清单 §C5
        # （OWNER_PENDING 已在 B5 包材料清单内 ⇒ 复核者的实际取阅路径上）。
        "cross": [
            "reviews/ROUND5_VERDICT_LEDGER.md",
            "reviews/OWNER_PENDING_DECISIONS.md",
        ],
    },
]

# 冻结/已签署件：不得就地改写，只能由旁侧活文档跨文件覆盖。
# 判据是**该文件自身的签署状态或版本纪律**（已签署 / 明文「修订另存、不覆盖本版」），
# **不是**「摘要有没有被别的文档引用」——已签件同样可能不被引用，
# 而未签的活文档也可能被引用。登记表的 v1.1/v1.2/v1.3 三版皆在本集合内。
FROZEN_FILES = {
    "reviews/OWNER_DECISIONS_2026-12-06.md",
    "reviews/OWNER_DECISIONS_2026-12-06_v1.1.md",
    "reviews/ERRATA_LAYER_2026-12-06.md",
    "reviews/ERRATA_LAYER_2026-12-06_draft.md",
    "reviews/ERRATA_LAYER_2026-12-06_v1.1.md",
    "reviews/ERRATA_LAYER_2026-12-06_v1.1_draft.md",
    "reviews/ERRATA_LAYER_2026-12-06_v1.1_prestate.md",
    "reviews/ROUND5_REQUEST.md",
    "reviews/ROUND6_REQUEST.md",
    "reviews/OPEN_ITEMS_ATOMIC.md",
    "reviews/OPEN_ITEMS_ATOMIC_v1.2.md",
    "reviews/OPEN_ITEMS_ATOMIC_v1.3.md",
    "reviews/WP07_Eligibility_Survey_2026-12-06.md",
    "reviews/WP07_Eligibility_Survey_2026-12-06.json",
    "reviews/ROI_R12_STATUS_AND_PLAN_2026-12-07.md",
}

# 外部原文（第三方裁决 / 外部评审回复）：历史陈述，不参与过期字面覆盖判定
EXTERNAL_ORIGINALS = {
    "reviews/round1_gpt_verdict.md",
    "reviews/round1_review.md",
    "reviews/round1_delivered_newchat.md",
    "reviews/round2_gpt_reply.md",
    "reviews/round2_rectification_report.md",
    "reviews/round2_writeback_request.md",
    "reviews/round3_gpt_reply.md",
    "reviews/round3_feedback.md",
    "reviews/round3_rectification_report.md",
    "reviews/round4_gpt_selfaudit.md",
    "reviews/round4_gpt_selfaudit_request.md",
    "reviews/round4_evidence_registration.md",
    "reviews/round5_gpt_reply.md",
    "reviews/round6_gpt_reply.md",
    "reviews/r12_ai_nie_design_proposal_gpt.md",
    "reviews/INDEPENDENT_REVIEWER_BRIEF.md",
    "reviews/GB_RECOMPUTE_2026-12-06.md",
}

DATE_RE = re.compile(r"20\d{2}-\d{2}-\d{2}")
NOTE_MARK_RE = re.compile(
    r"追记|更正|取代|已过期|已签署|已于|作废|撤回|勘误|消歧|同日|⇒\s*现已"
    r"|已被取代|已完成|已执行|已取代"
)
# 行内取代标记：出现它 ⇒ 本行自带「旧值→新值」说明，不算未覆盖断言
INLINE_OVERRIDE_RE = re.compile(
    r"⇒\s*现已|已被取代|已过期|已取代|⇒\s*.*现已|⇒\s*.*已"
)

# 显式取代动词：覆盖行必须真的说「这半句被取代了」，而不是「顺带提到该字面」。
# 没有它 ⇒ 「日期 + 提到字面」就算覆盖 ⇒ 假阳性（skill：窗口命中 ≠ 覆盖）。
STRICT_COVER_RE = re.compile(
    r"已过期|已被取代|已取代|已更正|已改为|⇒\s*现已|原写|原为|原.*?的字面"
    r"|取代了|更正为|不再成立"
)

# 自证型更正行：本行既写旧值又写明旧值错在哪（"原写「X」——该数是…"）
# ⇒ 旧值在此处已被文档自身取代，无需旁侧追记。
SELF_DOCUMENTED_RE = re.compile(
    r"原写|原为|原.*?的(?:数|字面|表述|措辞)|已被取代|已过期"
)


def normalize(line):
    """去 markdown 强调标记与反引号，避免 `**尚未启动**` 匹配不到「尚未启动」。"""
    s = line.replace("**", "").replace("`", "").replace("__", "")
    return s


def collect_files():
    out = []
    for d in SCAN_DIRS:
        base = os.path.join(ROOT, d)
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(
                x for x in dirnames if x not in {".git", "round4_selfaudit", "__pycache__"}
            )
            for fn in sorted(filenames):
                if fn.endswith(".md"):
                    out.append(os.path.relpath(os.path.join(dirpath, fn), ROOT))
    return sorted(set(out))


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as fh:
        return fh.read().split("\n")


def is_note(line):
    return bool(DATE_RE.search(line)) and bool(NOTE_MARK_RE.search(line))


def is_inline_override(line):
    return bool(INLINE_OVERRIDE_RE.search(line))


def block_prefix(line):
    """行首的 markdown 块前缀（缩进 + 连续的 '> ' / '| ' 标记）。

    同一前缀的连续行构成一个**块**（引用块 / 表格行 / 列表项），
    覆盖陈述常跨多行（「原写…」在一行、指名文件在下一行）⇒ 必须按块判定。
    """
    m = re.match(r"^(\s*(?:(?:>\s*)|(?:\|\s*))*)", line)
    return m.group(1) if m else ""


def build_units(lines):
    """把行切成块，返回 [(起始行号, 起始下标, 归一化块文本)]。"""
    units = []
    i = 0
    n = len(lines)
    while i < n:
        if not lines[i].strip():
            i += 1
            continue
        p = block_prefix(lines[i])
        j = i
        chunk = []
        while j < n and lines[j].strip() and block_prefix(lines[j]) == p:
            chunk.append(lines[j])
            j += 1
        units.append((i + 1, i, normalize(" ".join(chunk))))
        i = j
    return units


def coverage_blocks(rel, entry, files, skip_line=None):
    """返回可能覆盖本条的候选块（来源文件、块起始行号、块文本）。

    覆盖块须同时满足：
      1. 引用了本条 key；
      2. 含**显式取代动词**（已过期/已被取代/原写/⇒ 现已 …）——只顺带提到字面不算；
      3. 跨文件时（仅冻结件）还须**指名目标文件或目标行号**（如「v1.1 L67」）。
    """
    cands = []
    basename = os.path.basename(rel)
    stem = basename[:-3] if basename.endswith(".md") else basename
    locator_re = re.compile(r"L%d\b" % skip_line) if skip_line else None

    def consider(other_rel, other_lines, cross=False):
        for start, idx, n in build_units(other_lines):
            if not all(k in n for k in entry["key"]):
                continue
            if not STRICT_COVER_RE.search(n):
                continue
            if cross:
                names_target = (
                    basename in n
                    or stem in n
                    or (locator_re is not None and locator_re.search(n))
                )
                if not names_target:
                    continue
            if DATE_RE.search(n) or is_inline_override(n):
                cands.append((other_rel, start, n[:180]))

    consider(rel, files.get(rel, []), cross=False)
    if rel in FROZEN_FILES:
        for other in entry.get("cross", []):
            consider(other, files.get(other, []), cross=True)
    return cands


def covered_in_place(rel, lines, entry, occ_line):
    """出现处**本行或本块**是否自带取代说明（文档自身已取代该字面）。

    判据：取代动词出现在**与出现行不同的行**上（同一块内），
          或出现行自身就是更正行（"原写「X」——…"）。
    ⇒ 出现行自我声明"这半句已过期"不构成覆盖（那是循环论证）。
    """
    for start, idx, n in build_units(lines):
        if not (start <= occ_line <= start + 40):
            continue
        chunk = lines[idx:idx + 40]
        for off, raw in enumerate(chunk):
            ln = idx + off + 1
            if ln == occ_line:
                # 本行自身是更正行（既有旧值又说明其错在哪）⇒ 算自证
                if SELF_DOCUMENTED_RE.search(raw) and DATE_RE.search(raw):
                    return True
                continue
            if STRICT_COVER_RE.search(raw) and all(
                k in normalize(raw) for k in entry["key"]
            ):
                return True
    return False


def main():
    files = {}
    for rel in collect_files():
        files[rel] = load(rel)

    uncovered = []
    covered_count = 0
    for entry in REGISTRY:
        for rel, lines in sorted(files.items()):
            if rel in EXTERNAL_ORIGINALS:
                continue
            for i, raw in enumerate(lines):
                n = normalize(raw)
                hit = False
                for p in entry["pat"]:
                    if re.search(p, n):
                        hit = True
                        break
                if not hit:
                    continue
                # 本行自带行内取代标记 ⇒ 自证已覆盖
                if is_inline_override(raw):
                    covered_count += 1
                    continue
                # 同块内、**另一行**上写了取代陈述 ⇒ 文档自身已取代该字面
                if covered_in_place(rel, lines, entry, i + 1):
                    covered_count += 1
                    continue
                # 同文件其他块 / 跨文件活文档的追记覆盖
                cands = coverage_blocks(rel, entry, files, skip_line=i + 1)
                if cands:
                    covered_count += 1
                else:
                    uncovered.append((entry["id"], rel, i + 1, n.strip()[:200]))

    for eid, rel, lineno, text in uncovered:
        print("UNCOVERED  %-28s %s:%d" % (eid, rel, lineno))
        print("           %s" % text)
    print("")
    print("过期字面登记表条目：%d；已覆盖出现处：%d；未被覆盖：%d"
          % (len(REGISTRY), covered_count, len(uncovered)))
    if uncovered:
        print("⇒ 未被覆盖清单非空 ⇒ 未扫干净")
        return 1
    print("⇒ 未被覆盖清单为空：扫干净")
    return 0


# ── 变异测试（必做：不测就无法区分「扫干净」与「扫描器坏了」）────────────
#
#   M1 注入一条确实无人覆盖的过期字面      ⇒ 报 UNCOVERED，退出码 1
#   M2 删掉某条登记项的**全部**覆盖行      ⇒ 该项报 UNCOVERED，退出码 1
#   M3 复原                              ⇒ 退出码 0
#
# 两个必踩的坑：
#   a. 变异必须按**归一化文本**匹配（去 `**` / `` ` ``），否则 `WP00 审计**尚未启动**`
#      匹配不到 ⇒ 变异成空操作 ⇒ 会误以为「扫描器抓不到」。**每次变异打印已删行数**，
#      行数为 0 即空操作。
#   b. 目录复原用 `rm -rf dst && cp -R src dst`。若 dst 已存在，`cp -R src dst` 会
#      嵌套成 `dst/dst/` ⇒ 扫描器看到未登记路径 ⇒ 报出莫名其妙的 UNCOVERED。


if __name__ == "__main__":
    sys.exit(main())

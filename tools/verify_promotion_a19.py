#!/usr/bin/env python3
"""A19 晋级 Design A 冻结态的**只读**复验器。

本脚本**不写任何文件**。它把这次晋级的全部可复算断言跑一遍：

A. 根 registry 的**成员集**（23 条）逐条与盘上重算值比对
   （`sha256sum -c` 对**被截断**的 registry 仍然是绿的，成员集断言才是真闸门）。
B. 五份 package manifest 的**每一条**登记项逐条复算。
C. 两个冻结包（A18 / A19）的 **zip 自洽**：zip 内文件集 == 对应 manifest 的名字集，
   且在 zip 内复算 manifest 的每一条。
D. **还原证明**（6 项）：把追记段落删掉 / 把 manifest 里的 Review.md 摘要换回旧值，
   证明「只有追记动了字节」。

用法
----
    python3 tools/verify_promotion_a19.py

退出码：0 全部通过 / 1 有失败
"""

import hashlib
import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "ROI_R12_Design_A_Freeze_Registry.sha256"

REGISTRY_ENTRIES = 23
PACKAGES = [
    "design_a15_review",
    "design_a16_review",
    "design_a17_review",
    "design_a18_review",
    "design_a19_review",
]
ZIPS = {
    "ROI_R12_Design_A18_Frozen.zip": "design_a18_review",
    "ROI_R12_Design_A19_Frozen.zip": "design_a19_review",
}

# 五条链各自的登记项（**逐条写明**，不靠拼名字生成 —— A16/A17 链没有 builder，
# A15 链的 builder 也不叫 rebuild_freeze_a15.py）
CHAIN_MEMBERS = {
    "A15": {
        "design_a15_review/MANIFEST.sha256",
        "ROI_R12_Design_A15_Frozen.zip",
        "design_a15_review/A15.html",
        "design_a15_review/A14.html",
        "design_a15_review/A7_baseline.html",
        "tools/rebuild_freeze.py",
    },
    "A16": {
        "design_a16_review/MANIFEST.sha256",
        "design_a16_review/A16.html",
    },
    "A17": {
        "design_a17_review/MANIFEST.sha256",
        "design_a17_review/A17.html",
        "design_a17_review/REJECTED_A17.md",
    },
    "A18": {
        "design_a18_review/MANIFEST.sha256",
        "ROI_R12_Design_A18_Frozen.zip",
        "design_a18_review/A18.html",
        "design_a18_review/A16_parent.html",
        "design_a18_review/A7_baseline.html",
        "tools/rebuild_freeze_a18.py",
    },
    "A19": {
        "design_a19_review/MANIFEST.sha256",
        "ROI_R12_Design_A19_Frozen.zip",
        "design_a19_review/A19.html",
        "design_a19_review/A18_parent.html",
        "design_a19_review/A7_baseline.html",
        "tools/rebuild_freeze_a19.py",
    },
}

# ---- 还原证明的锚点（全部是「本次改动前」的实测值） ----
# A19：追记前 Review.md 的摘要 / 追记前 A19 清单的摘要
A19_REVIEW_PRE = "a6169cd28e694b4fc18c2dd6773c2093bab368dc3904e967506836dede9bcb16"
A19_MANIFEST_PRE = "16e3266deb284e67f5b05683f8f6003e4cbd685e130145b88fd0ff7e2a7c5e21"
# A18：追记前 Review.md 的摘要 / §12 之前的摘要 / 追记前 A18 清单的摘要
A18_REVIEW_PRE = "9c32f72cfb60ffe9dabcbc6b1bd6ef0db261d96ad60918b08c0ccdceab4325f9"
A18_REVIEW_PRE_S12 = "7865049d581c8d845b7d647e070c69254cdb7f91cf23a4b584fbe3823590dd9d"
A18_MANIFEST_PRE = "ba2363e192fafd9e348fb9be3860bd239e67c09781f3a07db1989e340592220e"
# reviews 层两个所有者面向文件的追记前摘要
OWNER_PENDING_PRE = "95f8ee3fcc5c573f50c2fd2618c8cc3dc28d3a6e5fc9c266d4e8a1a206a6b3f7"
B5_PRE = "371862c2b29847258b900ab7fc47d6f0a50ce763f10a22dd0554c736fd267fde"

# 各追记段落的起始标记（用来把该段整段删掉）。
# 标记只锚到「章节号 + 日期」这一层：标题里全角括号的位置在各文件里并不一致
# （如 A18 §12 是「（2026-12-10）：…」，A18 §13 是「（2026-12-10：…」），
# 锚得太长会因一个字符之差而匹配不上。
A19_S14_MARK = "\n## 14. 追记（2026-12-10"
A18_S13_MARK = "\n## 13. 追记（2026-12-10"
A18_S12_MARK = "\n## 12. 冻结后追记（2026-12-10"
OWNER_PENDING_BLOCK_MARK = "\n> **2026-12-10 追记（§A 首行「已冻结于 A15」与上一块追记均已被取代）**"
OWNER_PENDING_BLOCK_END = "\n## B. 需你签署的授权缺口"
B5_S13_MARK = "\n## 13. 追记（2026-12-10"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    return sha256_bytes(path.read_bytes())


def read_manifest(path: pathlib.Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, _, name = line.partition("  ")
        if name:
            out[name] = digest
    return out


def check_a_registry() -> list[str]:
    problems: list[str] = []
    if not REGISTRY.exists():
        return ["根 registry 不存在"]
    reg = read_manifest(REGISTRY)
    if len(reg) != REGISTRY_ENTRIES:
        problems.append(f"根 registry 条数不符：实际 {len(reg)}，期望 {REGISTRY_ENTRIES}")
    for name, digest in sorted(reg.items()):
        target = ROOT / name
        if not target.is_file():
            problems.append(f"registry 登记项在盘上缺失 {name}")
        elif sha256_file(target) != digest:
            problems.append(f"registry 登记项摘要不符 {name}")
    for chain, members in CHAIN_MEMBERS.items():
        have = set(reg)
        missing = members - have
        if missing:
            problems.append(f"{chain} 链缺登记项 {sorted(missing)}")
        if len(members & have) != len(members):
            problems.append(f"{chain} 链条数不符：实际 {len(members & have)}，"
                            f"期望 {len(members)}")
    if set(reg) != set().union(*CHAIN_MEMBERS.values()):
        problems.append("registry 成员集与五条链的并集不符")
    return problems


def check_b_manifests() -> list[str]:
    problems: list[str] = []
    for pkg in PACKAGES:
        man = ROOT / pkg / "MANIFEST.sha256"
        if not man.is_file():
            problems.append(f"{pkg}: MANIFEST.sha256 不存在")
            continue
        for name, digest in read_manifest(man).items():
            target = ROOT / pkg / name
            if not target.is_file():
                problems.append(f"{pkg}/{name}: 盘上缺失")
            elif sha256_file(target) != digest:
                problems.append(f"{pkg}/{name}: 摘要不符")
    return problems


def check_c_zips() -> list[str]:
    problems: list[str] = []
    for zip_name, pkg in ZIPS.items():
        zpath = ROOT / zip_name
        if not zpath.is_file():
            problems.append(f"{zip_name}: 不存在")
            continue
        with zipfile.ZipFile(zpath) as zf:
            names = [n for n in zf.namelist() if not n.endswith("/")]
            pkg_prefix = pkg + "/"
            inside = {n[len(pkg_prefix):] for n in names if n.startswith(pkg_prefix)}
            stray = [n for n in names if not n.startswith(pkg_prefix)]
            if stray:
                problems.append(f"{zip_name}: 含有不属于 {pkg}/ 的条目 {stray[:3]}")
            man = ROOT / pkg / "MANIFEST.sha256"
            listed = set(read_manifest(man))
            # zip 里应有 manifest 的每一条 + MANIFEST.sha256 自身
            if inside != listed | {"MANIFEST.sha256"}:
                only_zip = sorted(inside - listed - {"MANIFEST.sha256"})
                only_man = sorted(listed - inside)
                problems.append(f"{zip_name}: 文件集与清单不一致 "
                                f"(zip 多 {only_zip[:3]} / 清单多 {only_man[:3]})")
            # 在 zip 内复算 manifest 的每一条
            for name, digest in read_manifest(man).items():
                member = pkg_prefix + name
                if member not in names:
                    problems.append(f"{zip_name}: 缺条目 {member}")
                elif sha256_bytes(zf.read(member)) != digest:
                    problems.append(f"{zip_name}: 条目摘要不符 {member}")
    return problems


def _cut(text: str, start_marker: str, end_marker: str | None = None) -> str | None:
    """把 start_marker 起（到 end_marker 前）的一段整段删掉；找不到标记返回 None。"""
    i = text.find(start_marker)
    if i < 0:
        return None
    if end_marker is None:
        return text[:i]
    j = text.find(end_marker, i)
    if j < 0:
        return None
    return text[:i] + text[j:]


def check_d_restore_proofs() -> list[str]:
    problems: list[str] = []
    cases: list[tuple[str, pathlib.Path, str, str | None, str]] = [
        ("A19 §14 删掉 ⇒ Review.md 还原",
         ROOT / "design_a19_review/Review.md", A19_S14_MARK, None, A19_REVIEW_PRE),
        ("A18 §13 删掉 ⇒ Review.md 还原",
         ROOT / "design_a18_review/Review.md", A18_S13_MARK, None, A18_REVIEW_PRE),
        ("A18 §12+§13 删掉 ⇒ Review.md 还原到 §12 之前",
         ROOT / "design_a18_review/Review.md", A18_S12_MARK, None, A18_REVIEW_PRE_S12),
        ("OWNER_PENDING_DECISIONS 的 2026-12-10 追记块删掉 ⇒ 还原",
         ROOT / "reviews/OWNER_PENDING_DECISIONS.md",
         OWNER_PENDING_BLOCK_MARK, OWNER_PENDING_BLOCK_END, OWNER_PENDING_PRE),
        ("B5 §13 删掉 ⇒ 还原",
         ROOT / "reviews/B5_ASSIGNMENT_PACKAGE.md", B5_S13_MARK, None, B5_PRE),
    ]
    for label, path, start, end, want in cases:
        text = path.read_text(encoding="utf-8")
        cut = _cut(text, start, end)
        if cut is None:
            problems.append(f"还原证明失败（找不到标记）：{label}")
            continue
        got = sha256_bytes(cut.encode("utf-8"))
        if got != want:
            problems.append(f"还原证明失败：{label} —— 得到 {got[:16]}…，期望 {want[:16]}…")

    # manifest 级：把 Review.md 那一行换回旧摘要 ⇒ 清单摘要回到追记前
    man_cases = [
        ("A19 清单：Review.md 摘要换回旧值 ⇒ 清单还原",
         ROOT / "design_a19_review/MANIFEST.sha256", "Review.md", A19_REVIEW_PRE,
         A19_MANIFEST_PRE),
        ("A18 清单：Review.md 摘要换回旧值 ⇒ 清单还原",
         ROOT / "design_a18_review/MANIFEST.sha256", "Review.md", A18_REVIEW_PRE,
         A18_MANIFEST_PRE),
    ]
    for label, man, member, old_digest, want in man_cases:
        lines = man.read_text(encoding="utf-8").splitlines(keepends=True)
        out = []
        hit = False
        for line in lines:
            digest, sep, name = line.partition("  ")
            if sep and name.strip() == member:
                hit = True
                out.append(f"{old_digest}  {name}")
            else:
                out.append(line)
        if not hit:
            problems.append(f"还原证明失败（清单里没有 {member}）：{label}")
            continue
        got = sha256_bytes("".join(out).encode("utf-8"))
        if got != want:
            problems.append(f"还原证明失败：{label} —— 得到 {got[:16]}…，期望 {want[:16]}…")
    return problems


def main() -> int:
    groups = [
        ("A. 根 registry 成员集（23 条）逐条复算", check_a_registry),
        ("B. 五份 package manifest 逐条复算", check_b_manifests),
        ("C. 两个冻结包的 zip 自洽", check_c_zips),
        ("D. 还原证明（5 段删改 + 2 条清单换摘要）", check_d_restore_proofs),
    ]
    failed = 0
    for title, fn in groups:
        problems = fn()
        if problems:
            failed += len(problems)
            print(f"FAIL  {title}")
            for p in problems:
                print(f"        {p}")
        else:
            print(f"OK    {title}")
    print()
    if failed:
        print(f"FAILED: {failed} 项")
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())

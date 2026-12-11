#!/usr/bin/env python3
"""A19 晋级 Design A 冻结态的**只读**复验器。

本脚本**不写任何文件**。它把这次晋级的全部可复算断言跑一遍：

A. 根 registry 的**成员集**（23 条）逐条与盘上重算值比对
   （`sha256sum -c` 对**被截断**的 registry 仍然是绿的，成员集断言才是真闸门）。
B. 五份 package manifest 的**每一条**登记项逐条复算。
C. 两个冻结包（A18 / A19）的 **zip 自洽**：zip 内文件集 == 对应 manifest 的名字集，
   且在 zip 内复算 manifest 的每一条。
D. **还原证明**（17 项）：把追记段落删掉 / 把 manifest 里的 Review.md 与门禁文件摘要换回旧值 /
   按历史文件集在内存里重打冻结包，证明「只有追记动了字节」。
   锚点全部是**独立已知的历史值**（已推送 commit 的清单/zip 摘要），不是拿当前状态自算。
   **前置条件**：§15 态与 §16 态的 zip 证明要用 `git show <rev>:<path>` 取**已推送的旧字节**
   ⇒ 需要**完整 git 历史**（`--depth` 浅克隆下取不到该 rev，这两条会报「取不到…态字节」并给出 rev 前缀）。

用法
----
    python3 tools/verify_promotion_a19.py

退出码：0 全部通过 / 1 有失败
"""

import hashlib
import io
import pathlib
import subprocess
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
# ---- A19 §15（2026-12-11 扩展浏览器门禁）：条目集**变了**（新增 7 个证据文件）⇒ 锚点随之更新 ----
# §15 追加前的 Review.md 摘要（= §14 态）
A19_REVIEW_PRE_S15 = "df4b31b9262945db534c0d3ac8343e5f3d40a41725c57b92b60c347fd6cf0ac7"
# §14 态的 A19 清单摘要与冻结包摘要（**历史登记值**，用于「整轮可还原」的证明）
A19_MANIFEST_S14 = "438c3673704ae736658eebb81541bfc094a0a12ea5f6d7d8123da3a2f6122bdf"
A19_ZIP_S14 = "b50cfe0ccc905fb313b335ef28de38e812cdcba29935e00f87489fbc4d63eb67"
# 冻结锚点：当前 133 条清单里把 Review.md 那一行换回旧摘要后的清单摘要
A19_MANIFEST_X = "6bf5d37ef5d3ae896110fba8ef5b237f4538f8df9cf64ab2887c6e7b764d5966"  # Review.md = §14 前
A19_MANIFEST_Y = "1eafe4ec75b970a0992c713746ff21660e154d782a6e5a54528aa1ee0c651ac3"  # Review.md = §15 前
# §15 新增的 7 个证据文件（相对包目录；与清单里的名字一致）
A19_S15_NEW_FILES = [
    "gate_a19_extended.py",
    "gate_A19_extended.json",
    "vendor/axe.min.js",
    "shots/A19/print_chromium.png",
    "shots/A19/print_webkit.png",
    "shots/A19/reflow320_chromium.png",
    "shots/A19/reflow320_webkit.png",
]
# ---- A19 §16（2026-12-11 补测 Edge 腿）：**改 3 个既有文件 + 新增 2 个证据文件** ----
# §16 追加前的 Review.md 摘要（= §15 态）
A19_REVIEW_PRE_S16 = "8abab498b3c8ca9221d95f6fdcb6f4229c741ecd2d0f7c952f0e4ffc9ef05971"
# §16 期间**被改动**的 3 个既有文件的 §15 态摘要（用于「换回旧值 ⇒ 清单还原」）
A19_S16_CHANGED = {
    "Review.md": A19_REVIEW_PRE_S16,
    "gate_a19_extended.py": "a46878878f007aa44f5cc448d47c4f8996bb2a985948295cb1c10ad26f9cb38e",
    "gate_A19_extended.json": "61136c162438f1b48ad766769f45787812caf7c1720ff001a88fea6ffe33f5e9",
}
# §16 新增的 2 个证据文件（Edge 腿截图）
A19_S16_NEW_FILES = [
    "shots/A19/print_edge.png",
    "shots/A19/reflow320_edge.png",
]
# §15 态的清单摘要与冻结包摘要（**已推送的独立历史值**：commit 1f4f547）
A19_MANIFEST_S15 = "2dca9f1f17b326d1900d83ad1b3d59c66fea9702e975847b4b55c3d4ea5d42fc"
A19_ZIP_S15 = "1ad848992bac053fbde285e795e1ccb53b70f07c5ebf9a8af56d0ed61f85c62d"
A19_S15_GIT_REV = "1f4f54710247a63cfcec8335d98de6752d1bda8f"
# ---- A19 §17（2026-12-11 Firefox 二分 + 引擎家族口径 + 跨机复算前提）：**改 2 个既有文件，不新增** ----
# §17 追加前的 Review.md 摘要（= §16 态）
A19_REVIEW_PRE_S17 = "b981c2825f0edd4ef75c37065946ad2d1898f618bee027b8ff4c4232da262692"
# §17 期间**被改动**的 2 个既有文件的 §16 态摘要
A19_S17_CHANGED = {
    "Review.md": A19_REVIEW_PRE_S17,
    "gate_a19_extended.py": "3dd29a94ab8f093c4169c57a4c3095de35a1c1812a6be97db008cc8d0f3def04",
}
# §16 态的清单摘要与冻结包摘要（**已推送的独立历史值**：commit 468784a）
A19_MANIFEST_S16 = "69d697b57767a5e991639ea34ae97c6ade1ec305ec39f5df496cd9919890c8df"
A19_ZIP_S16 = "d4887a1257e5b43d641cefbcf29181f6d69169f178389cd35af6099b8ead1a96"
A19_S16_GIT_REV = "468784ae9f826d7c242d3cd14f270454cc853def"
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
A19_S15_MARK = "\n## 15. 追记（2026-12-11"
A19_S16_MARK = "\n## 16. 追记（2026-12-11"
A19_S17_MARK = "\n## 17. 追记（2026-12-11"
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


def _swap_line(lines: list[str], member: str, old_digest: str) -> list[str]:
    """把清单里 member 那一行的摘要换成 old_digest（其余行逐字不动）。"""
    out = []
    for line in lines:
        digest, sep, name = line.partition("  ")
        out.append(f"{old_digest}  {name}" if (sep and name.strip() == member) else line)
    return out


def _zip_digest(entries: list[tuple[str, bytes]]) -> str:
    """按 `tools/rebuild_freeze_a19.py` 的**确定性**打包算法在内存里重打 zip，返回摘要（不落盘）。"""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name, data in sorted(entries, key=lambda kv: kv[0]):
            zi = zipfile.ZipInfo(filename=name, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zi.create_system = 3
            zf.writestr(zi, data)
    return sha256_bytes(buf.getvalue())


def check_d_restore_proofs() -> list[str]:
    problems: list[str] = []
    cases: list[tuple[str, pathlib.Path, str, str | None, str]] = [
        ("A19 §17 删掉 ⇒ Review.md 还原到 §16 态",
         ROOT / "design_a19_review/Review.md", A19_S17_MARK, None, A19_REVIEW_PRE_S17),
        ("A19 §16+§17 删掉 ⇒ Review.md 还原到 §15 态",
         ROOT / "design_a19_review/Review.md", A19_S16_MARK, None, A19_REVIEW_PRE_S16),
        ("A19 §15+§16+§17 删掉 ⇒ Review.md 还原到 §14 态",
         ROOT / "design_a19_review/Review.md", A19_S15_MARK, None, A19_REVIEW_PRE_S15),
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

    # ---- A19 清单级：条目集已因 §15 新增 7 个、§16 新增 2 个证据文件而变 ⇒ 锚点随之更新 ----
    man = ROOT / "design_a19_review/MANIFEST.sha256"
    cur = man.read_text(encoding="utf-8").splitlines(keepends=True)
    dropped = [l for l in cur
               if l.partition("  ")[2].strip() not in A19_S15_NEW_FILES]
    if len(cur) - len(dropped) != len(A19_S15_NEW_FILES):
        problems.append("A19 清单：§15 新增文件在清单里的条数与登记的 7 个不符")
    # §16：去掉新增的 2 行，并把这轮**改动过**的 3 个既有文件的摘要换回 §15 态
    dropped_s16 = [l for l in cur
                   if l.partition("  ")[2].strip() not in A19_S16_NEW_FILES]
    if len(cur) - len(dropped_s16) != len(A19_S16_NEW_FILES):
        problems.append("A19 清单：§16 新增文件在清单里的条数与登记的 2 个不符")
    # §14 态文件集 = 去掉 §15 的 7 个 **和** §16 的 2 个，共 9 行
    dropped_14 = [l for l in cur
                  if l.partition("  ")[2].strip()
                  not in (set(A19_S15_NEW_FILES) | set(A19_S16_NEW_FILES))]
    if len(cur) - len(dropped_14) != len(A19_S15_NEW_FILES) + len(A19_S16_NEW_FILES):
        problems.append("A19 清单：§15+§16 新增文件的总条数与登记的 9 个不符")

    def _man_digest(lines: list[str], old_digest: str) -> str:
        return sha256_bytes("".join(_swap_line(lines, "Review.md", old_digest)).encode("utf-8"))

    def _man_lines_multi(lines: list[str], swaps: dict[str, str]) -> list[str]:
        out = []
        for line in lines:
            digest, sep, name = line.partition("  ")
            member = name.strip()
            out.append(f"{swaps[member]}  {name}"
                       if (sep and member in swaps) else line)
        return out

    def _man_digest_multi(lines: list[str], swaps: dict[str, str]) -> str:
        return sha256_bytes("".join(_man_lines_multi(lines, swaps)).encode("utf-8"))

    a19_man_cases = [
        ("A19 清单：把 §17 改动的 2 个文件摘要换回 §16 值 ⇒ 清单还原到 §16 态"
         "（**已推送的独立历史值**，commit 468784a）",
         _man_digest_multi(cur, A19_S17_CHANGED), A19_MANIFEST_S16),
        ("A19 清单：去掉 §15+§16 新增的 9 行 + Review.md 摘要换回 §14 前的值 ⇒ 清单还原到 §14 晋级前"
         "（**独立已知的历史值**，不是自算锚点）",
         _man_digest(dropped_14, A19_REVIEW_PRE), A19_MANIFEST_PRE),
        ("A19 清单：去掉 §15+§16 新增的 9 行 + Review.md 摘要换回 §15 前的值 ⇒ 清单还原到 §14 态",
         _man_digest(dropped_14, A19_REVIEW_PRE_S15), A19_MANIFEST_S14),
        ("A19 清单：去掉 §16 新增的 2 行 + §16 改动过的 3 个文件摘要换回 §15 值 ⇒ 清单还原到 §15 态"
         "（**已推送的独立历史值**，commit 1f4f547）",
         _man_digest_multi(dropped_s16, A19_S16_CHANGED), A19_MANIFEST_S15),
        ("A19 清单：Review.md 摘要换回 §15 前的值 ⇒ 其余 132 项未动（冻结锚点）",
         _man_digest(cur, A19_REVIEW_PRE_S15), A19_MANIFEST_Y),
        ("A19 清单：Review.md 摘要换回 §14 前的值 ⇒ 其余 132 项未动（冻结锚点）",
         _man_digest(cur, A19_REVIEW_PRE), A19_MANIFEST_X),
    ]
    for label, got, want in a19_man_cases:
        if got != want:
            problems.append(f"还原证明失败：{label} —— 得到 {got[:16]}…，期望 {want[:16]}…")

    # ---- A19 冻结包级：按 §14 态的文件集在内存里重打 zip ⇒ 摘要回到 §14 态登记值 ----
    # （§16 又新增了 2 个证据文件 ⇒ §14 态文件集 = 去掉 §15+§16 共 9 行）
    pkg = "design_a19_review"
    rev_text = (ROOT / pkg / "Review.md").read_text(encoding="utf-8")
    rev_cut = _cut(rev_text, A19_S15_MARK, None)
    if rev_cut is None:
        problems.append("还原证明失败：A19 §15 段标记找不到（zip 级证明无法进行）")
    else:
        man_s14 = "".join(_swap_line(dropped_14, "Review.md", A19_REVIEW_PRE_S15)).encode("utf-8")
        entries: list[tuple[str, bytes]] = []
        for line in dropped_14:
            digest, sep, name = line.partition("  ")
            if not sep:
                continue
            member = name.strip()
            if member == "Review.md":
                data = rev_cut.encode("utf-8")
            else:
                data = (ROOT / pkg / member).read_bytes()
            entries.append((f"{pkg}/{member}", data))
        entries.append((f"{pkg}/MANIFEST.sha256", man_s14))
        got = _zip_digest(entries)
        if got != A19_ZIP_S14:
            problems.append(f"还原证明失败：A19 冻结包按 §14 态文件集重打 ⇒ 得到 {got[:16]}…，"
                            f"期望 {A19_ZIP_S14[:16]}…")

    # ---- A19 冻结包级（§17）：按 §16 态的文件集与**已推送的字节**重打 zip
    #      ⇒ 摘要回到 §16 态登记值（commit 468784a，独立历史值，不是自算锚点） ----
    rev_cut_s16 = _cut(rev_text, A19_S17_MARK, None)
    if rev_cut_s16 is None:
        problems.append("还原证明失败：A19 §17 段标记找不到（§16 态 zip 证明无法进行）")
    else:
        man_s16 = "".join(_man_lines_multi(cur, A19_S17_CHANGED)).encode("utf-8")
        entries16: list[tuple[str, bytes]] = []
        missing_git16 = False
        for line in cur:
            digest, sep, name = line.partition("  ")
            if not sep:
                continue
            member = name.strip()
            if member == "Review.md":
                data = rev_cut_s16.encode("utf-8")
            elif member in A19_S17_CHANGED:
                blob = subprocess.run(
                    ["git", "-C", str(ROOT), "show",
                     f"{A19_S16_GIT_REV}:{pkg}/{member}"],
                    capture_output=True, check=False).stdout
                if not blob:
                    missing_git16 = True
                    break
                data = blob
            else:
                data = (ROOT / pkg / member).read_bytes()
            entries16.append((f"{pkg}/{member}", data))
        if missing_git16:
            problems.append(f"还原证明失败：A19 §16 态 zip 重打 ⇒ 取不到 §16 态字节"
                            f"（git rev {A19_S16_GIT_REV[:12]}…）")
        else:
            entries16.append((f"{pkg}/MANIFEST.sha256", man_s16))
            got16 = _zip_digest(entries16)
            if got16 != A19_ZIP_S16:
                problems.append(f"还原证明失败：A19 冻结包按 §16 态文件集重打 ⇒ 得到 {got16[:16]}…，"
                                f"期望 {A19_ZIP_S16[:16]}…")

    # ---- A19 冻结包级（§16）：按 §15 态的文件集与**已推送的字节**重打 zip
    #      ⇒ 摘要回到 §15 态登记值（commit 1f4f547，独立历史值，不是自算锚点） ----
    rev_cut_s15 = _cut(rev_text, A19_S16_MARK, None)
    if rev_cut_s15 is None:
        problems.append("还原证明失败：A19 §16 段标记找不到（§15 态 zip 证明无法进行）")
    else:
        man_s15 = "".join(_man_lines_multi(dropped_s16, A19_S16_CHANGED)).encode("utf-8")
        entries15: list[tuple[str, bytes]] = []
        missing_git = False
        for line in dropped_s16:
            digest, sep, name = line.partition("  ")
            if not sep:
                continue
            member = name.strip()
            if member == "Review.md":
                data = rev_cut_s15.encode("utf-8")
            elif member in A19_S16_CHANGED:
                # §16 改动过的文件：取**已推送的 §15 态字节**（git 读取，不落盘）
                blob = subprocess.run(
                    ["git", "-C", str(ROOT), "show",
                     f"{A19_S15_GIT_REV}:{pkg}/{member}"],
                    capture_output=True, check=False).stdout
                if not blob:
                    missing_git = True
                    break
                data = blob
            else:
                data = (ROOT / pkg / member).read_bytes()
            entries15.append((f"{pkg}/{member}", data))
        if missing_git:
            problems.append(f"还原证明失败：A19 §15 态 zip 重打 ⇒ 取不到 §15 态字节"
                            f"（git rev {A19_S15_GIT_REV[:12]}…）")
        else:
            entries15.append((f"{pkg}/MANIFEST.sha256", man_s15))
            got15 = _zip_digest(entries15)
            if got15 != A19_ZIP_S15:
                problems.append(f"还原证明失败：A19 冻结包按 §15 态文件集重打 ⇒ 得到 {got15[:16]}…，"
                                f"期望 {A19_ZIP_S15[:16]}…")

    # manifest 级：把 Review.md 那一行换回旧摘要 ⇒ 清单摘要回到追记前
    man_cases = [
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
        ("D. 还原证明（8 段删改 + 6 条清单换摘要 + 3 条冻结包内存重打）", check_d_restore_proofs),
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

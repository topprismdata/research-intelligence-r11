#!/usr/bin/env python3
"""确定性重建 ROI R12 Design A 冻结链（**A18 链**的重建入口）。

背景
----
2026-12-09 所有者裁决：**A18 替换 A15** 成为 Design A 线的冻结态，并要求把
A16 / A17 / A18 三个目录**一并登记**进根 registry。

本脚本做三件事
--------------
1. **A18 链重建**：A18 manifest → `ROI_R12_Design_A18_Frozen.zip`（确定性打包）。
2. **根 registry 写入（只更新本链 6 条）**：本链登记项从磁盘重算；
   **其它链的登记项原样保留**（此前本脚本写的是四链并集 17 条）。
3. **跨链完整性闸**：写入前逐一复算各份 package manifest 的每一条登记项，
   任一不一致即**拒绝写入并退出 1**（fail-closed）。

根 registry 的写入权（2026-12-10 起：已降级）
-------------------------------------------
A19 晋级后，根 registry 由 `tools/rebuild_freeze_a19.py`（A19 链）**独占写入权**，
它断言**完整**成员集（A15 6 / A16 2 / A17 3 / A18 6 / A19 6 = 23 条）。
本脚本随之**降级为 A18 链的重建入口**：它仍重建 A18 manifest 与
`ROI_R12_Design_A18_Frozen.zip`，但写 registry 时**只更新 A18 自己那 6 条**。

**同时修掉一个真实隐患**：A15 的 `tools/rebuild_freeze.py` 与本脚本此前都是
**覆盖式**写入根 registry（各写各的链）⇒ 跑一次 A15 的 builder，registry 会从
23 条**静默砍回 6 条**（A16 / A17 / A18 / A19 链的登记项全部消失），而退出码仍是 0。
两者的 `write_registry()` 现已改为**合并式**（只更新自己那几条，绝不抹掉别链）。

重建顺序（固定）
----------------
    A18 manifest → A18 zip → 根 registry（只合并写入本链条目）

用法
----
    python3 tools/rebuild_freeze_a18.py            # 重建（幂等）
    python3 tools/rebuild_freeze_a18.py --force    # 强制重建 zip，忽略守卫
    python3 tools/rebuild_freeze_a18.py --check    # 只校验，不写入

退出码：0 全部通过 / 1 有校验失败
"""

import hashlib
import pathlib
import signal
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "ROI_R12_Design_A_Freeze_Registry.sha256"
BUILDER = "tools/rebuild_freeze_a18.py"

# ---- 本脚本负责的链：A18 = 当前冻结态 ----
PKG_DIR = ROOT / "design_a18_review"
PKG_NAME = "design_a18_review"
ZIP = ROOT / "ROI_R12_Design_A18_Frozen.zip"
MANIFEST = PKG_DIR / "MANIFEST.sha256"
# registry 中除 manifest/zip 外的固定成员（按值登记，不随目录变化）
FIXED_MEMBERS = ["A18.html", "A16_parent.html", "A7_baseline.html"]

# ---- 只登记、不重建的链：A15 链由 tools/rebuild_freeze.py 负责 ----
# （其登记项名字见下方 FOREIGN_MEMBERS）

# 期望的 **本链** 成员集（A18 链 6 条）
#
# 与上面那些「决定写什么」的清单（FIXED_MEMBERS）**相互独立**：
# 写入前断言「算出来的集合 == 这份期望集」——任一份被改动或漏填而与另一份脱节时
# ⇒ **写不出半份 registry**（拒写并退出 1）。
#
# **降级后的语义**（2026-12-10）：本脚本不再是根 registry 的唯一写入方，
# 因此这里的期望集**只覆盖本链**；根 registry 的**完整成员集**（23 条）由
# `tools/rebuild_freeze_a19.py`（根 registry 唯一写入方）断言。
#
# `sha256sum -c` **只校验「已列出的行」** ⇒ 对**被截断的 registry 仍然是绿的**
# （只剩 A15 的 6 条时 `-c` 全过）。**截断的检测在 `--check` 路径**：它比对 registry
# **文件**里本链条目是否齐全且摘要一致，不符即报 PROBLEM 并退出 1。
# 重建路径对被截断的 registry 是**自愈**的——但只补回本链，
# 其它链的条目由它们的 builder 负责补回。
EXPECTED_REGISTRY = {
    # A18 链（上一冻结态）：6
    "design_a18_review/MANIFEST.sha256",
    "ROI_R12_Design_A18_Frozen.zip",
    "design_a18_review/A18.html",
    "design_a18_review/A16_parent.html",
    "design_a18_review/A7_baseline.html",
    "tools/rebuild_freeze_a18.py",
}
# 本链应登记的条数（A18 链 = 6）
EXPECTED_PER_CHAIN = {"A18": 6}

# 其它链的登记项（**只校验、不写入**）：根 registry 由 A19 的 builder 独占写入。
# 列出它们是为了让本脚本的 `--check` 能顺带指出「别链的条目在盘上是否仍与摘要相符」。
FOREIGN_MEMBERS = [
    # A15（历史冻结态）：6
    "design_a15_review/MANIFEST.sha256",
    "ROI_R12_Design_A15_Frozen.zip",
    "design_a15_review/A15.html",
    "design_a15_review/A14.html",
    "design_a15_review/A7_baseline.html",
    "tools/rebuild_freeze.py",
    # A16（晋级轮）：2
    "design_a16_review/MANIFEST.sha256",
    "design_a16_review/A16.html",
    # A17（被否轮，溯源）：3
    "design_a17_review/MANIFEST.sha256",
    "design_a17_review/A17.html",
    "design_a17_review/REJECTED_A17.md",
]

# 四份 package manifest —— 跨链完整性闸要逐条复算的目标
PACKAGES = [
    "design_a15_review",
    "design_a16_review",
    "design_a17_review",
    "design_a18_review",
]

# zip 内固定时间戳（DOS 格式最小值），保证同内容同摘要
FIXED_DATE_TIME = (1980, 1, 1, 0, 0, 0)
# 不进 manifest / zip 的易变副产物：.pyc 头部含源文件 mtime，重编译即换摘要
EXCLUDE_DIRS = {"__pycache__"}


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_entries() -> list[pathlib.Path]:
    """manifest 覆盖的文件 = 目录内除 MANIFEST 自身与易变副产物外的全部文件。"""
    return sorted(
        p for p in PKG_DIR.rglob("*")
        if p.is_file()
        and p.name != "MANIFEST.sha256"
        and not (EXCLUDE_DIRS & set(p.relative_to(PKG_DIR).parts[:-1]))
    )


def write_manifest() -> tuple[int, int]:
    """重写 A18 manifest（不自引用），返回 (条目数, 校验通过数)。"""
    files = manifest_entries()
    lines = []
    for p in files:
        lines.append(f"{sha256(p)}  {p.relative_to(PKG_DIR).as_posix()}\n")
    MANIFEST.write_text("".join(lines), encoding="utf-8")
    ok = 0
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        digest, _, name = line.partition("  ")
        if name and sha256(PKG_DIR / name) == digest:
            ok += 1
    return len(files), ok


def build_zip() -> None:
    """确定性打包：排序条目 + 固定 mtime + 无目录条目 + 无扩展属性。"""
    files = manifest_entries() + [MANIFEST]
    tmp = ZIP.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in sorted(files, key=lambda x: x.relative_to(ROOT).as_posix()):
            zi = zipfile.ZipInfo(
                filename=p.relative_to(ROOT).as_posix(),
                date_time=FIXED_DATE_TIME,
            )
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zi.create_system = 3
            zf.writestr(zi, p.read_bytes())
    tmp.replace(ZIP)


def verify_manifest(pkg_dir: pathlib.Path) -> tuple[int, int, list[str]]:
    """复算某 package manifest 的每一条登记项，返回 (OK 数, 失败数, 失败明细)。"""
    man = pkg_dir / "MANIFEST.sha256"
    if not man.exists():
        return 0, 1, [f"{pkg_dir.name}: MANIFEST.sha256 不存在"]
    ok = bad = 0
    fails: list[str] = []
    for line in man.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, _, name = line.partition("  ")
        target = pkg_dir / name
        if not name:
            bad += 1
            fails.append(f"{pkg_dir.name}: 空登记项")
        elif not target.is_file():
            bad += 1
            fails.append(f"{pkg_dir.name}/{name}: 盘上缺失")
        elif sha256(target) == digest:
            ok += 1
        else:
            bad += 1
            fails.append(f"{pkg_dir.name}/{name}: 摘要不符")
    return ok, bad, fails


def registry_entries() -> dict[str, str]:
    """**本链**（A18）的登记项；每一项都从磁盘重算。"""
    reg: dict[str, str] = {}
    reg[f"{PKG_NAME}/MANIFEST.sha256"] = sha256(MANIFEST)
    reg[ZIP.name] = sha256(ZIP)
    for m in FIXED_MEMBERS:
        reg[f"{PKG_NAME}/{m}"] = sha256(PKG_DIR / m)
    reg[BUILDER] = sha256(ROOT / BUILDER)
    return reg


def registry_set_problems(reg: dict[str, str]) -> list[str]:
    """断言**本链**算出来的成员集与期望集完全一致（6 条）。

    `sha256sum -c` 只校验「已列出的行」⇒ 对**被截断的 registry 仍然是绿的**
    （例如只剩 A15 的 6 条时 `-c` 全过）。这里显式比对**本链**成员集，
    使「A18 条目整体丢失」无法静默通过。
    """
    problems: list[str] = []
    have, want = set(reg), EXPECTED_REGISTRY
    for name in sorted(want - have):
        problems.append(f"缺失登记项 {name}")
    for name in sorted(have - want):
        problems.append(f"多余登记项 {name}")
    if len(reg) != len(want):
        problems.append(f"条数不符：实际 {len(reg)}，期望 {len(want)}")
    return problems


def foreign_registry_problems(reg: dict[str, str]) -> list[str]:
    """只读核对 registry 文件里**别的链**的条目是否仍与盘上摘要相符。

    这些条目不在本脚本的写入与断言职责内（根 registry 由 A19 的 builder 独占
    写入），但缺项/摘要漂移会让「registry 看起来是绿的」这件事失效 ⇒ 报出来。
    """
    problems: list[str] = []
    for name in FOREIGN_MEMBERS:
        if name not in reg:
            problems.append(f"registry 文件里缺其它链的登记项 {name}")
            continue
        target = ROOT / name
        if not target.is_file():
            problems.append(f"其它链登记项在盘上缺失 {name}")
        elif sha256(target) != reg[name]:
            problems.append(f"其它链登记项摘要不符 {name}")
    return problems


def read_registry() -> dict[str, str]:
    out: dict[str, str] = {}
    if REGISTRY.exists():
        for line in REGISTRY.read_text(encoding="utf-8").splitlines():
            digest, _, name = line.partition("  ")
            if name:
                out[name] = digest
    return out


def write_registry() -> dict[str, str]:
    """写根 registry：**只更新本链 6 条，绝不抹掉其它链的登记项**。

    2026-12-10 之前这里是**覆盖式**写入（四链并集 17 条）。A19 晋级后根 registry
    由 `tools/rebuild_freeze_a19.py` 独占写入权，本脚本降级为链级入口。
    合并式写入同时修掉了「跑一次覆盖式 builder 会把 registry 砍回少数几条」的隐患。
    """
    own = registry_entries()
    problems = registry_set_problems(own)
    if problems:
        raise SystemExit(
            "registry 成员集与期望集不符，未写入：\n  " + "\n  ".join(problems))
    existing = read_registry()
    merged: dict[str, str] = {}
    for name, digest in existing.items():      # 保持 registry 文件原有的行序
        merged[name] = own.get(name, digest)
    for name, digest in own.items():           # 本链新增的条目追加到末尾
        merged.setdefault(name, digest)
    preserved = [n for n in merged if n not in own]
    if preserved:
        print(f"preserved {len(preserved)} entries owned by other chains: "
              + "、".join(preserved))
    REGISTRY.write_text(
        "".join(f"{d}  {n}\n" for n, d in merged.items()), encoding="utf-8"
    )
    return merged


def check_only(reg: dict[str, str]) -> int:
    """只读校验：不写任何文件。

    **本链口径**（降级后）：本脚本断言 **A18 链那 6 条**在 registry 文件里齐全且
    摘要一致；**别的链的条目不在本脚本的断言范围内**（根 registry 的完整成员集由
    `tools/rebuild_freeze_a19.py --check` 断言），但本脚本仍会**只读地**核对它们
    是否仍与盘上相符——缺项照样报出来并退出 1。
    """
    print("verify package manifests:")
    bad_total = 0
    for d in PACKAGES:
        ok, bad, fails = verify_manifest(ROOT / d)
        print(f"  {d}: {ok} OK, {bad} FAILED")
        for f in fails[:20]:
            print(f"    FAILED {f}")
        bad_total += bad

    print("registry entries (recomputed from disk, 本链):")
    bad = 0
    computed = registry_entries()
    problems = registry_set_problems(computed)
    if problems:
        for p in problems:
            print(f"  PROBLEM  {p}")
        bad += len(problems)
    else:
        print("  本链重算集合与期望集完全一致："
              + "、".join(f"{k} {v}" for k, v in EXPECTED_PER_CHAIN.items())
              + f"（共 {len(computed)} 条）")
    # registry **文件**里本链条目是否齐全 —— 这才是「绿但被截断」的真正闸门
    print("registry FILE member set (本链):")
    file_problems = registry_set_problems(
        {n: d for n, d in reg.items() if n in EXPECTED_REGISTRY})
    if file_problems:
        for p in file_problems:
            print(f"  PROBLEM  {p}")
        bad += len(file_problems)
    else:
        print(f"  registry 文件里本链 {len(EXPECTED_REGISTRY)} 条齐全")
    for name, digest in computed.items():
        actual = sha256(ROOT / name)
        ok = actual == digest
        if not ok:
            bad += 1
        print(f"  {'OK' if ok else 'FAILED'}  {name}")

    print("registry file vs recomputed (本链):")
    for name, digest in computed.items():
        if reg.get(name) != digest:
            bad += 1
            print(f"  DIFFERS  {name}: file={reg.get(name)} recomputed={digest}")
    if not bad:
        print("  本链在 registry 文件里的登记值与重算值逐条一致")

    print("其它链条目（只读核对；不在本脚本断言范围内）:")
    foreign = foreign_registry_problems(reg)
    for p in foreign:
        print(f"  PROBLEM  {p}")
    bad += len(foreign)
    others = [n for n in reg if n not in EXPECTED_REGISTRY]
    print(f"  registry 文件共 {len(reg)} 条，其中 {len(others)} 条属于其它链")
    print("  根 registry 的完整成员集由 tools/rebuild_freeze_a19.py --check 断言")

    return 1 if (bad_total or bad) else 0


def main() -> int:
    # 下游管道（如 `| head`）提前关闭时，按默认 SIGPIPE 行为退出，不抛 BrokenPipeError
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    args = set(sys.argv[1:])
    force = "--force" in args
    check_only_mode = "--check" in args

    if not PKG_DIR.is_dir():
        print(f"FAIL: 缺少 {PKG_DIR}", file=sys.stderr)
        return 1

    reg = read_registry()

    if check_only_mode:
        return check_only(reg)

    # 1) 重建 A18 manifest（本次追记改变了 Review.md 的字节）
    n_entries, n_ok = write_manifest()
    print(f"A18 manifest: {n_entries} entries, verified {n_ok}")
    if n_ok != n_entries:
        print("FAIL: A18 manifest 自校验不全通过", file=sys.stderr)
        return 1

    # 2) 跨链完整性闸：A15 / A16 / A17 三链的 manifest 必须与盘上一致
    print("verify package manifests:")
    bad_total = 0
    for d in PACKAGES:
        if d == PKG_NAME:
            continue
        ok, bad, fails = verify_manifest(ROOT / d)
        print(f"  {d}: {ok} OK, {bad} FAILED")
        for f in fails[:20]:
            print(f"    FAILED {f}")
        bad_total += bad
    if bad_total:
        print("FAIL: package manifest 与盘上不符；根 registry 未写入", file=sys.stderr)
        print("      A15 链的改动必须先经 tools/rebuild_freeze.py 重建", file=sys.stderr)
        return 1

    # 3) zip 的幂等守卫
    manifest_digest = sha256(MANIFEST)
    manifest_changed = manifest_digest != reg.get(f"{PKG_NAME}/MANIFEST.sha256")
    if not force and not manifest_changed and ZIP.exists() \
            and reg.get(ZIP.name) == sha256(ZIP):
        print("unchanged: manifest 摘要未变且 zip 与登记一致 → 跳过重建（无摘要抖动）")
    else:
        build_zip()
        why = "强制重建" if force else (
            "manifest 摘要已变" if manifest_changed else "zip 与登记不一致")
        print(f"rebuilt zip ({why}): {sha256(ZIP)}")

    # 4) 写入根 registry（**只合并更新本链 6 条**，别链条目原样保留）
    reg = write_registry()
    print("registry:")
    for name, digest in reg.items():
        print(f"  {digest}  {name}")

    # 5) 独立复算：从仓根逐条校验
    print("verify (from repo root):")
    bad = 0
    for name, digest in reg.items():
        actual = sha256(ROOT / name)
        status = "OK" if actual == digest else "FAILED"
        if actual != digest:
            bad += 1
        print(f"  {status}  {name}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

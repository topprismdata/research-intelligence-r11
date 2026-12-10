#!/usr/bin/env python3
"""确定性重建 ROI R12 Design A 冻结链（A19 晋级后的根 registry 唯一写入方）。

背景
----
2026-12-10 所有者裁决：**A19 替换 A18** 成为 Design A 线的冻结态，并要求把
A19 目录一并登记进根 registry。

本脚本做三件事
--------------
1. **A19 链重建**：A19 manifest → `ROI_R12_Design_A19_Frozen.zip`（确定性打包）。
2. **根 registry 写入（五链并集）**：A15 / A16 / A17 / A18 / A19 的登记项**全部从磁盘重算**，
   registry 因此是自愈的——任何一项漂移都被重算覆盖，而不是被沿用。
3. **跨链完整性闸**：写入前逐一复算五份 package manifest 的每一条登记项，
   任一不一致即**拒绝写入并退出 1**（fail-closed）。

为什么根 registry 由本脚本独占写入权
------------------------------------
2026-12-10 之前，根 registry 有**两个**写入方，且**两个都是覆盖式**的：

- `tools/rebuild_freeze.py`（A15 链）只写自己的 6 条；
- `tools/rebuild_freeze_a18.py`（A18 链）写 A15 / A16 / A17 / A18 的并集 17 条。

⇒ 跑一次 A15 的 builder，根 registry 会**从 23 条静默砍回 6 条**（A16 / A17 / A18 / A19
链的登记项全部消失），而该脚本**退出码仍是 0**。
⇒ A19 晋级时，两个旧 builder 一并**降级为「只更新自己那几条、绝不抹掉别链」的链级重建入口**，
根 registry 的**唯一写入权**归本脚本。

重建顺序（固定）
----------------
    A19 manifest → A19 zip → 根 registry
（若同时改动了 A15 / A16 / A17 / A18 任一目录里的文件：先跑对应链的 builder，
再跑本脚本——本脚本的跨链完整性闸会挡住顺序错误。）

用法
----
    python3 tools/rebuild_freeze_a19.py            # 重建（幂等）
    python3 tools/rebuild_freeze_a19.py --force    # 强制重建 zip，忽略守卫
    python3 tools/rebuild_freeze_a19.py --check    # 只校验，不写入

退出码：0 全部通过 / 1 有校验失败
"""

import hashlib
import pathlib
import signal
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "ROI_R12_Design_A_Freeze_Registry.sha256"
BUILDER = "tools/rebuild_freeze_a19.py"

# ---- 本脚本负责的链：A19 = 当前冻结态 ----
PKG_DIR = ROOT / "design_a19_review"
PKG_NAME = "design_a19_review"
ZIP = ROOT / "ROI_R12_Design_A19_Frozen.zip"
MANIFEST = PKG_DIR / "MANIFEST.sha256"
# registry 中除 manifest/zip 外的固定成员（按值登记，不随目录变化）
FIXED_MEMBERS = ["A19.html", "A18_parent.html", "A7_baseline.html"]

# ---- 只登记、不重建的链 ----
# A15 链的重建入口仍是 tools/rebuild_freeze.py；A18 链的仍是 tools/rebuild_freeze_a18.py。
# 本脚本只按名重算它们的登记项摘要，不碰它们的包内容。
A15_MEMBERS = [
    "design_a15_review/MANIFEST.sha256",
    "ROI_R12_Design_A15_Frozen.zip",
    "design_a15_review/A15.html",
    "design_a15_review/A14.html",
    "design_a15_review/A7_baseline.html",
    "tools/rebuild_freeze.py",
]

# A16（晋级轮）/ A17（被否轮，溯源）：只登记「目录锚点 + 候选 + 裁决记录」。
# 其余文件由各目录自己的 manifest 覆盖（父件/参考件副本与仓内原件逐字节相同，
# 不重复登记）。
PROVENANCE = [
    "design_a16_review/MANIFEST.sha256",
    "design_a16_review/A16.html",
    "design_a17_review/MANIFEST.sha256",
    "design_a17_review/A17.html",
    "design_a17_review/REJECTED_A17.md",
]

# A18（上一冻结态）：只登记，不重建（其 manifest / zip 为已冻结字节）
A18_MEMBERS = [
    "design_a18_review/MANIFEST.sha256",
    "ROI_R12_Design_A18_Frozen.zip",
    "design_a18_review/A18.html",
    "design_a18_review/A16_parent.html",
    "design_a18_review/A7_baseline.html",
    "tools/rebuild_freeze_a18.py",
]

# 期望的 registry 成员集（五链并集，共 23 条）
#
# 与上面那些「决定写什么」的清单（A15_MEMBERS / PROVENANCE / A18_MEMBERS /
# FIXED_MEMBERS）**相互独立**：
# 写入前断言「算出来的集合 == 这份期望集」——任一份被改动或漏填而与另一份脱节时
# ⇒ **写不出半份 registry**（拒写并退出 1）。
#
# `sha256sum -c` **只校验「已列出的行」** ⇒ 对**被截断的 registry 仍然是绿的**
# （只剩 A15 的 6 条时 `-c` 全过）。**截断的检测在 `--check` 路径**：它比对 registry
# **文件**的成员集与期望集，不符即报 PROBLEM 并退出 1。
# 重建路径对被截断的 registry 是**自愈**的（重新写回 23 条）——这是既定属性，
# 故**校验必须走 `--check`**，不能只看 `-c`、也不能只看重建的退出码。
EXPECTED_REGISTRY = {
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
    # A18（上一冻结态）：6
    "design_a18_review/MANIFEST.sha256",
    "ROI_R12_Design_A18_Frozen.zip",
    "design_a18_review/A18.html",
    "design_a18_review/A16_parent.html",
    "design_a18_review/A7_baseline.html",
    "tools/rebuild_freeze_a18.py",
    # A19（当前冻结态）：6
    "design_a19_review/MANIFEST.sha256",
    "ROI_R12_Design_A19_Frozen.zip",
    "design_a19_review/A19.html",
    "design_a19_review/A18_parent.html",
    "design_a19_review/A7_baseline.html",
    "tools/rebuild_freeze_a19.py",
}
# 每链应登记的条数（A15 6 / A16 2 / A17 3 / A18 6 / A19 6 = 23）
EXPECTED_PER_CHAIN = {"A15": 6, "A16": 2, "A17": 3, "A18": 6, "A19": 6}

# 五份 package manifest —— 跨链完整性闸要逐条复算的目标
PACKAGES = [
    "design_a15_review",
    "design_a16_review",
    "design_a17_review",
    "design_a18_review",
    "design_a19_review",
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
    """重写 A19 manifest（不自引用），返回 (条目数, 校验通过数)。"""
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


def registry_entries() -> tuple[dict[str, str], list[str]]:
    """五链并集；每一项都从磁盘重算。返回 (登记项, 盘上缺失的登记项)。"""
    reg: dict[str, str] = {}
    missing: list[str] = []

    def add(name: str) -> None:
        target = ROOT / name
        if not target.is_file():
            missing.append(name)
            return
        reg[name] = sha256(target)

    for name in A15_MEMBERS:
        add(name)
    for name in PROVENANCE:
        add(name)
    for name in A18_MEMBERS:
        add(name)
    reg[f"{PKG_NAME}/MANIFEST.sha256"] = sha256(MANIFEST)
    reg[ZIP.name] = sha256(ZIP)
    for m in FIXED_MEMBERS:
        reg[f"{PKG_NAME}/{m}"] = sha256(PKG_DIR / m)
    reg[BUILDER] = sha256(ROOT / BUILDER)
    return reg, missing


def registry_set_problems(reg: dict[str, str]) -> list[str]:
    """断言 registry 的成员集与期望集完全一致。

    `sha256sum -c` 只校验「已列出的行」⇒ 对**被截断的 registry 仍然是绿的**
    （例如只剩 A15 的 6 条时 `-c` 全过）。这里显式比对成员集与每链条数，
    使「A16 / A17 / A18 / A19 条目整体丢失」无法静默通过。
    """
    problems: list[str] = []
    have, want = set(reg), EXPECTED_REGISTRY
    for name in sorted(want - have):
        problems.append(f"缺失登记项 {name}")
    for name in sorted(have - want):
        problems.append(f"多余登记项 {name}")
    if len(reg) != len(want):
        problems.append(f"条数不符：实际 {len(reg)}，期望 {len(want)}")
    per_chain = {
        "A15": sum(1 for n in have if n.startswith("design_a15_review/")
                   or n in {"ROI_R12_Design_A15_Frozen.zip",
                            "tools/rebuild_freeze.py"}),
        "A16": sum(1 for n in have if n.startswith("design_a16_review/")),
        "A17": sum(1 for n in have if n.startswith("design_a17_review/")),
        "A18": sum(1 for n in have if n.startswith("design_a18_review/")
                   or n in {"ROI_R12_Design_A18_Frozen.zip",
                            "tools/rebuild_freeze_a18.py"}),
        "A19": sum(1 for n in have if n.startswith("design_a19_review/")
                   or n in {"ROI_R12_Design_A19_Frozen.zip",
                            "tools/rebuild_freeze_a19.py"}),
    }
    for chain, want_n in EXPECTED_PER_CHAIN.items():
        if per_chain[chain] != want_n:
            problems.append(
                f"{chain} 链条数不符：实际 {per_chain[chain]}，期望 {want_n}")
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
    reg, missing = registry_entries()
    if missing:
        raise SystemExit(
            "登记项在盘上缺失，未写入根 registry：\n  " + "\n  ".join(missing))
    problems = registry_set_problems(reg)
    if problems:
        raise SystemExit(
            "registry 成员集与期望集不符，未写入：\n  " + "\n  ".join(problems))
    REGISTRY.write_text(
        "".join(f"{d}  {n}\n" for n, d in reg.items()), encoding="utf-8"
    )
    return reg


def check_only(reg: dict[str, str]) -> int:
    """只读校验：不写任何文件。"""
    print("verify package manifests:")
    bad_total = 0
    for d in PACKAGES:
        ok, bad, fails = verify_manifest(ROOT / d)
        print(f"  {d}: {ok} OK, {bad} FAILED")
        for f in fails[:20]:
            print(f"    FAILED {f}")
        bad_total += bad

    print("registry entries (recomputed from disk):")
    bad = 0
    computed, missing = registry_entries()
    if missing:
        for m in missing:
            print(f"  PROBLEM  盘上缺失 {m}")
        bad += len(missing)
    problems = registry_set_problems(computed)
    if problems:
        for p in problems:
            print(f"  PROBLEM  {p}")
        bad += len(problems)
    else:
        print("  重算集合与期望集完全一致：" + "、".join(
            f"{k} {v}" for k, v in EXPECTED_PER_CHAIN.items())
            + f"（共 {len(computed)} 条）")
    # registry **文件**的成员集 —— 这才是「绿但被截断」的真正闸门
    print("registry FILE member set:")
    file_problems = registry_set_problems(reg)
    if file_problems:
        for p in file_problems:
            print(f"  PROBLEM  {p}")
        bad += len(file_problems)
    else:
        print(f"  registry 文件成员集与期望集完全一致（{len(reg)} 条）")
    for name, digest in computed.items():
        actual = sha256(ROOT / name)
        ok = actual == digest
        if not ok:
            bad += 1
        print(f"  {'OK' if ok else 'FAILED'}  {name}")

    print("registry file vs recomputed:")
    for name, digest in computed.items():
        if reg.get(name) != digest:
            bad += 1
            print(f"  DIFFERS  {name}: file={reg.get(name)} recomputed={digest}")
    for name in reg:
        if name not in computed:
            bad += 1
            print(f"  EXTRA    {name}: 只在 registry 文件里，未被本脚本管理")
    if not bad:
        print("  registry 文件与重算值逐条一致")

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

    # 1) 重建 A19 manifest（本次追记改变了 Review.md 的字节）
    n_entries, n_ok = write_manifest()
    print(f"A19 manifest: {n_entries} entries, verified {n_ok}")
    if n_ok != n_entries:
        print("FAIL: A19 manifest 自校验不全通过", file=sys.stderr)
        return 1

    # 2) 跨链完整性闸：五份 package manifest 必须与盘上一致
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
        print("      各链的改动必须先经该链自己的 builder 重建", file=sys.stderr)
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

    # 4) 写入五链并集 registry（本脚本是该文件的唯一写入方）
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

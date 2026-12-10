#!/usr/bin/env python3
"""确定性重建 ROI R12 Design A 冻结链。

解决的问题
----------
`ROI_R12_Design_A15_Frozen.zip` 若用 `zip -r` 重建，会把**文件 mtime** 写进条目，
于是即使 `design_a15_review/` 一个字节没变，重建后 zip 的 sha256 也会变——
"冻结包"每被复算一次就换一个摘要，与冻结语义相悖。

本脚本做两件事
--------------
1. **确定性打包**：条目按路径排序，mtime 固定为 1980-01-01，deflate 级别固定，
   不写目录条目、不写扩展属性。⇒ **相同内容 ⇒ 相同摘要**。
2. **幂等守卫**：若 A15 manifest 的摘要与根 registry 登记值一致、且 zip 已存在且
   其摘要与登记值一致，则**跳过重建**（报 `unchanged`），避免无谓的摘要抖动。

重建顺序（固定，见 skill: frozen-artifact-digest-registry）
-----------------------------------------------------------
    A15 manifest  →  zip  →  根 registry  →  (reviews/REVIEW_MANIFEST 由调用者最后重建)

用法
----
    python3 tools/rebuild_freeze.py            # 重建（幂等）
    python3 tools/rebuild_freeze.py --force    # 强制重建，忽略守卫
    python3 tools/rebuild_freeze.py --check    # 只校验，不写入

退出码：0 全部通过 / 1 有校验失败
"""

import hashlib
import pathlib
import signal
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PKG_DIR = ROOT / "design_a15_review"
PKG_NAME = "design_a15_review"
ZIP = ROOT / "ROI_R12_Design_A15_Frozen.zip"
REGISTRY = ROOT / "ROI_R12_Design_A_Freeze_Registry.sha256"
MANIFEST = PKG_DIR / "MANIFEST.sha256"

# registry 中除 manifest/zip 外的固定成员（按值登记，不随目录变化）
FIXED_MEMBERS = ["A15.html", "A14.html", "A7_baseline.html"]
# 构建脚本自身也登记：复核者据此可确认"是哪份代码产出了这个 zip"
BUILDER = "tools/rebuild_freeze.py"
# zip 内固定时间戳（DOS 格式最小值），保证同内容同摘要
FIXED_DATE_TIME = (1980, 1, 1, 0, 0, 0)


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_entries() -> list[pathlib.Path]:
    """manifest 覆盖的文件 = 目录内除 MANIFEST 自身外的全部文件。"""
    return sorted(
        p for p in PKG_DIR.rglob("*")
        if p.is_file() and p.name != "MANIFEST.sha256"
    )


def write_manifest() -> tuple[int, int]:
    """重写 A15 manifest（不自引用），返回 (条目数, 校验通过数)。"""
    files = manifest_entries()
    lines = []
    for p in files:
        lines.append(f"{sha256(p)}  {p.relative_to(PKG_DIR).as_posix()}\n")
    MANIFEST.write_text("".join(lines), encoding="utf-8")
    ok = 0
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        digest, _, name = line.partition("  ")
        if sha256(PKG_DIR / name) == digest:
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


def read_registry() -> dict[str, str]:
    out = {}
    if REGISTRY.exists():
        for line in REGISTRY.read_text(encoding="utf-8").splitlines():
            digest, _, name = line.partition("  ")
            if name:
                out[name] = digest
    return out


def write_registry() -> dict[str, str]:
    """写根 registry：**只更新 A15 链自己那几条，绝不抹掉其它链的登记项**。

    2026-12-10 之前这里是**覆盖式**写入（只写 A15 的 6 条）
    ⇒ 跑一次本脚本就把根 registry 从 23 条**静默砍回 6 条**
    （A16 / A17 / A18 / A19 链的登记项全部消失），而退出码仍是 0。
    该覆盖行为此前被记为「已知顺序约束」（见 `design_a18_review/Review.md` §11.5）；
    A19 晋级时改为**不再抹除**。

    现在：算出的 A15 条目覆盖写入，**盘上已有的其它链条目原样保留**，
    并保持 registry 文件原有的行序（只有本链摘要真的变了才会动字节）。
    根 registry 的**唯一写入方**是 `tools/rebuild_freeze_a19.py`；
    本脚本是 **A15 链**的重建入口。
    """
    own = {
        f"{PKG_NAME}/MANIFEST.sha256": sha256(MANIFEST),
        ZIP.name: sha256(ZIP),
    }
    for m in FIXED_MEMBERS:
        own[f"{PKG_NAME}/{m}"] = sha256(PKG_DIR / m)
    if (ROOT / BUILDER).exists():
        own[BUILDER] = sha256(ROOT / BUILDER)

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


def main() -> int:
    # 下游管道（如 `| head`）提前关闭时，按默认 SIGPIPE 行为退出，不抛 BrokenPipeError
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    args = set(sys.argv[1:])
    force = "--force" in args
    check_only = "--check" in args

    if not PKG_DIR.is_dir():
        print(f"FAIL: 缺少 {PKG_DIR}", file=sys.stderr)
        return 1

    reg = read_registry()

    if check_only:
        # 只读：**不重写 manifest、不写 registry**。
        # （2026-12-10 之前 `--check` 会先重写 A15 manifest 再打印，且不校验任何摘要。）
        print(f"registry entries: {len(reg)}")
        bad = 0
        for name, digest in reg.items():
            target = ROOT / name
            if not target.is_file():
                bad += 1
                print(f"  FAILED  {name}: 盘上缺失")
            elif sha256(target) != digest:
                bad += 1
                print(f"  FAILED  {name}: 摘要不符")
        if ZIP.exists():
            print(f"zip sha256: {sha256(ZIP)}")
        print(f"registry:\n{REGISTRY.read_text(encoding='utf-8')}")
        print("verify (from repo root): "
              + ("全部一致" if not bad else f"{bad} 条不符"))
        return 1 if bad else 0

    n_entries, n_ok = write_manifest()
    print(f"A15 manifest: {n_entries} entries, verified {n_ok}")
    if n_ok != n_entries:
        print("FAIL: manifest 自校验不全通过", file=sys.stderr)
        return 1

    manifest_digest = sha256(MANIFEST)
    old_manifest_digest = reg.get(f"{PKG_NAME}/MANIFEST.sha256")
    manifest_changed = manifest_digest != old_manifest_digest

    if not force and not manifest_changed and ZIP.exists() \
            and reg.get(ZIP.name) == sha256(ZIP):
        print("unchanged: manifest 摘要未变且 zip 与登记一致 → 跳过重建（无摘要抖动）")
    else:
        build_zip()
        why = "强制重建" if force else ("manifest 摘要已变" if manifest_changed else "zip 与登记不一致")
        print(f"rebuilt zip ({why}): {sha256(ZIP)}")

    reg = write_registry()
    print("registry:")
    for name, digest in reg.items():
        print(f"  {digest}  {name}")

    # 独立复算：从 registry 所在目录逐条校验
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

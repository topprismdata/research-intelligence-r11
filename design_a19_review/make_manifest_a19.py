"""A19 包清单：生成与自校验（自足包的一部分）。

* 清单覆盖包内全部文件，**不自列**（MANIFEST.sha256 自身不进清单）。
* `__pycache__/` **不进清单**：`.pyc` 头部含源文件 mtime，重编译即换摘要。
* 校验必须**从包目录内**执行（清单里的路径是相对包根的）。

用法
----
    python3 make_manifest_a19.py            # 重写清单
    python3 make_manifest_a19.py --check    # 只校验，不写入
"""
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / 'MANIFEST.sha256'
EXCLUDE_DIRS = {'__pycache__'}


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def entries():
    return sorted(
        p for p in HERE.rglob('*')
        if p.is_file()
        and p.name != 'MANIFEST.sha256'
        and not (EXCLUDE_DIRS & set(p.relative_to(HERE).parts[:-1]))
    )


def write():
    files = entries()
    MANIFEST.write_text(
        ''.join(f'{sha256(p)}  {p.relative_to(HERE).as_posix()}\n' for p in files),
        encoding='utf-8')
    return files


def check():
    if not MANIFEST.exists():
        print('PROBLEM: MANIFEST.sha256 不存在')
        return 1
    ok = bad = 0
    fails = []
    for line in MANIFEST.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        digest, _, name = line.partition('  ')
        t = HERE / name
        if not t.is_file():
            bad += 1
            fails.append(f'{name}: 盘上缺失')
        elif sha256(t) == digest:
            ok += 1
        else:
            bad += 1
            fails.append(f'{name}: 摘要不符')
    # 盘上有、清单未登记的文件
    listed = set()
    for line in MANIFEST.read_text(encoding='utf-8').splitlines():
        if line.strip():
            listed.add(line.partition('  ')[2].strip())
    extra = [p.relative_to(HERE).as_posix() for p in entries()
             if p.relative_to(HERE).as_posix() not in listed]
    if extra:
        bad += len(extra)
        fails.append(f'盘上未登记: {extra}')
    print(f'  条目 {ok + bad}  OK {ok}  FAILED {bad}')
    for f in fails[:20]:
        print('    ', f)
    return 1 if bad else 0


def main():
    if '--check' in sys.argv:
        return check()
    files = write()
    print(f'  写入 {MANIFEST}  ({len(files)} 条)')
    return 0


if __name__ == '__main__':
    sys.exit(main())

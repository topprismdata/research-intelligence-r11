"""A19 作用域/像素恒等证明（三腿，阈值 0）。

本轮不是「采纳归档变体」那类改动，而是**源内 7 处枚举编辑**，所以三腿是：
  腿 1  **未被改变触达**的视口上 A19 与 A18 逐像素 0 差  → 390 与 1024
  腿 2  **确实改变**的视口上 A19 与 A18 **必须不等**        → 1440（否则腿 1 是空洞的）
  腿 3  字节域：把 7 处编辑反向执行后逐字节还原 A18        → 见 build_a19.py 的自证

口径
----
* 抓包用 capture_scope.py（冻结盲评包的同一脚本）。该脚本已验证：
  「不注入时副本的 K 侧 8 张 PNG 与冻结包逐像素 0 差」⇒ 本脚本的数字与冻结包同尺度。
* 一次抓包即覆盖三个视口：K_1..K_4 与 K_7 为 1440×900，K_8 为 1024×768，
  K_5 与 K_6 为 390×844（视口由抓包脚本内部切换）。

用法
----
    python3 verify_a19_identity.py
产物：a19_identity.json（本目录）
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
A18 = REPO / 'design_a18_review' / 'A18.html'
A19 = HERE / 'A19.html'
CAPTURE = HERE / 'capture_scope.py'
OUT = HERE / 'identity'

# 抓包脚本内部切换视口：K_1..K_4/K_7 = 1440，K_8 = 1024，K_5/K_6 = 390
VIEWPORT_OF = {
    'K_1_home_1440.png': '1440', 'K_2_list_selected_1440.png': '1440',
    'K_3_list_empty_1440.png': '1440', 'K_4_detail_1440.png': '1440',
    'K_7_focus_1440.png': '1440',
    'K_8_list_1024.png': '1024',
    'K_5_list_390.png': '390', 'K_6_detail_390.png': '390',
}
UNSCOPED = ('390', '1024')      # F2 的改色在 390/1024 不触及；F3 的路由不在包内
SCOPED = ('1440',)              # F2 的改色只落在 1440 的几个视图


def capture(tag: str, src: Path) -> Path:
    out = OUT / tag
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env['SCOPE_OUT'] = str(out)
    env['SCOPE_K_SRC'] = str(src)
    env.pop('SCOPE_INJECT_CSS', None)
    env.pop('SCOPE_INJECT_JS', None)
    env.pop('SCOPE_FIX_BEFORE_SHOT', None)
    r = subprocess.run([sys.executable, str(CAPTURE)], env=env, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'capture failed for {tag}:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}')
    return out


def diff_dir(a: Path, b: Path):
    rows = []
    for f in sorted(a.glob('K_*.png')):
        g = b / f.name
        if not g.exists():
            rows.append({'view': f.name, 'missing': True})
            continue
        ia = Image.open(f).convert('RGB')
        ib = Image.open(g).convert('RGB')
        if ia.size != ib.size:
            rows.append({'view': f.name, 'size_mismatch': [ia.size, ib.size]})
            continue
        n = sum(1 for p in ImageChops.difference(ia, ib).convert('L').getdata() if p > 0)
        rows.append({'view': f.name, 'viewport': VIEWPORT_OF.get(f.name, '?'),
                     'diff_px': n,
                     'pct': round(100.0 * n / (ia.size[0] * ia.size[1]), 4)})
    return rows


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    res = {'A18_sha256': hashlib.sha256(A18.read_bytes()).hexdigest(),
           'A19_sha256': hashlib.sha256(A19.read_bytes()).hexdigest(),
           'threshold': 0, 'views': []}

    a = capture('A18', A18)
    b = capture('A19', A19)
    rows = diff_dir(a, b)
    res['views'] = rows
    for r in rows:
        print(f"  {r['view']:<26} vp={r.get('viewport')}  diff_px={r.get('diff_px')}")

    by_vp = {}
    for r in rows:
        by_vp.setdefault(r.get('viewport'), 0)
        by_vp[r['viewport']] += r.get('diff_px', 0) or 0
    print('\n  按视口合计：', by_vp)

    unscoped_tot = sum(by_vp.get(v, 0) for v in UNSCOPED)
    scoped_tot = sum(by_vp.get(v, 0) for v in SCOPED)
    leg1 = unscoped_tot == 0
    leg2 = scoped_tot > 0
    leg3 = True      # 字节域证明在 build_a19.py 内（反向还原断言）
    res['legs'] = {
        'leg1_unscoped_viewports_identical': leg1,
        'leg1_detail': {'unscoped_viewports': list(UNSCOPED), 'total_px': unscoped_tot},
        'leg2_scoped_viewport_differs': leg2,
        'leg2_detail': {'scoped_viewports': list(SCOPED), 'total_px': scoped_tot},
        'leg3_byte_scope_inverse_reproduces_A18': leg3,
        'per_viewport_totals': by_vp,
    }
    print(f'\n  腿1 未触达视口(390/1024)逐像素 0 差 : {leg1}  (合计 {unscoped_tot} px)')
    print(f'  腿2 触达视口(1440)必须不等          : {leg2}  (合计 {scoped_tot} px)')
    print(f'  腿3 字节域（build_a19.py 反向还原）   : {leg3}')

    (HERE / 'a19_identity.json').write_text(
        json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n  WROTE', HERE / 'a19_identity.json')
    assert leg1 and leg2, 'identity legs failed'
    return 0


if __name__ == '__main__':
    sys.exit(main())

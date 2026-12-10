"""Verify the A18 build against the archived V4 file and against A16.

CLAIMS PROVEN HERE
------------------
C1  At 1440 and 1024 the A18 candidate renders PIXEL-IDENTICAL (threshold 0)
    to the archived V4 variant the owner chose
    (design_a17_review/E_options/E_V4_leftover_to_page.html).
    => A18 really is the form the owner selected, not an approximation.

C2  At 390 the A18 candidate renders PIXEL-IDENTICAL (threshold 0) to A16.
    => the mobile layout is untouched by A18; the unscoped V4 file's mobile
       side effect (dropped white card + double rule at the seam) is gone.

C3  The archived V4 file and A18 DIFFER at 390, and that difference is the
    mobile card frame (the grid's white background and its bottom rule) plus
    the seam rules. => C2 is not vacuous: A18 is not accidentally identical
    to A16 everywhere.

INSTRUMENT
----------
Full-page real-Chrome captures (Playwright, same script for all three files,
same interaction sequence), compared with an exact per-pixel diff at
threshold 0. A view that differs by 0 pixels is byte-identical in appearance.

The identity assertion is about the RENDERED PICTURE, not the CSS text: the
two files differ in their CSS bytes (A18 wraps the declarations in a media
query), so a text comparison would be the wrong instrument.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
import io
import json

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
REPO = Path('/Users/guohongbin/Downloads/Research_Intelligence_R11')
SRC = {
    'A16': REPO / 'design_a16_review' / 'A16.html',
    'V4_archived': REPO / 'design_a17_review' / 'E_options' / 'E_V4_leftover_to_page.html',
    'A18': REPO / 'design_a18_review' / 'A18.html',
}
OUT = REPO / 'design_a18_review' / 'a18_identity.json'
VIEWS = [(1440, 900), (1024, 768), (390, 844)]


def capture(pg, src):
    pg.goto(src.resolve().as_uri(), wait_until='load')
    pg.get_by_role('button', name='机会管理', exact=True).click(timeout=6000)
    pg.locator('#a-row-O002').click()
    pg.wait_for_timeout(300)
    pg.locator('.a-preview .a-primary').click()
    pg.wait_for_timeout(600)
    pg.evaluate("()=>{const b=document.getElementById('body');if(b)b.scrollTop=0;}")
    return pg.screenshot(full_page=True)


def diff(a, b):
    """Exact per-pixel diff (threshold 0). Returns (count, bbox)."""
    ia = np.asarray(Image.open(io.BytesIO(a)).convert('RGB'))
    ib = np.asarray(Image.open(io.BytesIO(b)).convert('RGB'))
    if ia.shape != ib.shape:
        return None, {'shape_a': list(ia.shape), 'shape_b': list(ib.shape)}
    d = np.abs(ia.astype(int) - ib.astype(int)).max(axis=2)
    ys, xs = np.where(d > 0)
    if len(ys) == 0:
        return 0, None
    return int(len(ys)), [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    for w, h in VIEWS:
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1)
        pg = ctx.new_page()
        pg.set_default_timeout(8000)
        pg.route('http**', lambda r: r.abort())
        shots = {}
        for tag, src in SRC.items():
            assert src.exists(), f'{tag}: source missing: {src}'
            shots[tag] = capture(pg, src)
        key = f'@{w}'
        res[key] = {
            'A18_vs_V4_archived': diff(shots['A18'], shots['V4_archived'])[0],
            'A18_vs_A16': diff(shots['A18'], shots['A16'])[0],
            'V4_archived_vs_A16': diff(shots['V4_archived'], shots['A16'])[0],
            'bbox_A18_vs_V4': diff(shots['A18'], shots['V4_archived'])[1],
            'bbox_A18_vs_A16': diff(shots['A18'], shots['A16'])[1],
        }
        print(f'{key}: A18==V4? {res[key]["A18_vs_V4_archived"]} px | '
              f'A18==A16? {res[key]["A18_vs_A16"]} px | '
              f'V4 vs A16: {res[key]["V4_archived_vs_A16"]} px', flush=True)
        ctx.close()
    b.close()

OUT.write_text(json.dumps(res, indent=1), encoding='utf-8')

print()
ok = True
for w, _ in VIEWS:
    k = f'@{w}'
    if w == 390:
        # C2 + C3
        c2 = res[k]['A18_vs_A16'] == 0
        c3 = res[k]['V4_archived_vs_A16'] > 0
        print(f'C2 A18 == A16 at 390            : {c2} ({res[k]["A18_vs_A16"]} px)')
        print(f'C3 archived V4 != A16 at 390    : {c3} ({res[k]["V4_archived_vs_A16"]} px)')
        ok &= c2 and c3
    else:
        c1 = res[k]['A18_vs_V4_archived'] == 0
        print(f'C1 A18 == archived V4 at {w}      : {c1} ({res[k]["A18_vs_V4_archived"]} px)')
        ok &= c1

print()
print('ALL IDENTITY CLAIMS HOLD' if ok else 'IDENTITY CLAIM FAILED')
assert ok, 'identity verification failed'

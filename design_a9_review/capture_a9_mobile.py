"""Capture the 390px views for A7 / A8 / A9 (same discipline as capture_a9.py).

The A9 CSS change also governs the <=900px layout (A8 injected a container
box-shadow inside a @media(max-width:900px) block).  Mobile therefore needs
its own pixel coverage: stacked children, so a container-level edge rule
would either dangle or double up against the per-surface rules.

Views:
  9_list_390    390x844 list view (stacked single column)
  10_detail_390 390x844 detail view
"""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

OUT = Path('/tmp/roi-a9-x/shots')
OUT.mkdir(parents=True, exist_ok=True)
SRCS = {
    'A7': Path('/tmp/roi-a8-x/A7_baseline.html'),
    'A8': Path('/tmp/roi-a8-x/A8.html'),
    'A9': Path('/tmp/roi-a9-x/A9.html'),
}


def enter_list(pg):
    btn = pg.get_by_role('button', name='机会管理', exact=True)
    try:
        btn.click(timeout=3000)
    except Exception:
        btn.press('Enter')
    expect(pg.locator('#a-title')).to_have_text('候选列表', timeout=4000)


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    for alias, src in SRCS.items():
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        ctx.route('http**', lambda r: r.abort())
        pg = ctx.new_page()
        pg.set_default_timeout(5000)
        uri = src.resolve().as_uri()

        pg.goto(uri, wait_until='load')
        expect(pg.locator('#a-title')).to_have_text('今日经营')
        enter_list(pg)
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / f'{alias}_9_list_390.png'))

        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(300)
        pg.locator('.a-preview .a-primary').click()
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / f'{alias}_10_detail_390.png'))
        print(f'{alias} mobile captured', flush=True)
        ctx.close()
    browser.close()
print('capture done')

"""Capture the evidence views for A7 / A8 / A9 with one identical procedure.

Same discipline as the advisor packet: real Chrome, file:// URLs, external
HTTP aborted, real mouse/keyboard input only, no scripted style mutation.

Views (per candidate):
  1_home_1440       1440x900 today view (home frame baseline)
  2_list_1440       1440x900 list, row O002 selected (two-column frame)
  3_empty_1440      1440x900 list, no matches (A8 empty-state single column)
  7_focus_1440      1440x900 list, O002 selected, real Tab until a row holds
                    keyboard focus (focus-ring evidence)
  8_list_1024       1024x768 list, O002 selected (narrow two-column frame)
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


def active_info(pg):
    return pg.evaluate('''() => {
      const e = document.activeElement;
      if (!e || e === document.body) return {id:'', row:null, outline:''};
      const r = e.closest ? e.closest('.a-row') : null;
      const cs = getComputedStyle(e);
      return {id: e.id, tag: e.tagName, row: r ? r.id : null,
              outline: cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor + ' off:' + cs.outlineOffset};
    }''')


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
        ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
        ctx.route('http**', lambda r: r.abort())
        pg = ctx.new_page()
        pg.set_default_timeout(5000)
        uri = src.resolve().as_uri()

        # view 1: home
        pg.goto(uri, wait_until='load')
        expect(pg.locator('#a-title')).to_have_text('今日经营')
        pg.wait_for_timeout(250)
        pg.screenshot(path=str(OUT / f'{alias}_1_home_1440.png'))

        # view 2: list with O002 selected
        enter_list(pg)
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / f'{alias}_2_list_1440.png'))

        # view 3: empty state (no matches)
        pg.locator('#a-search').fill('zzzz-no-match')
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / f'{alias}_3_empty_1440.png'))
        pg.locator('.a-empty button').click()
        pg.wait_for_timeout(250)

        # view 7: keyboard focus ring
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(300)
        target = None
        for _ in range(16):
            pg.keyboard.press('Tab')
            pg.wait_for_timeout(80)
            info = active_info(pg)
            if info['row'] or info['id'].startswith('a-row-'):
                target = info
                break
        print(f'{alias} focus target: {target}', flush=True)
        pg.wait_for_timeout(250)
        pg.screenshot(path=str(OUT / f'{alias}_7_focus_1440.png'))

        # view 8: 1024x768 list
        pg.set_viewport_size({'width': 1024, 'height': 768})
        pg.goto(uri, wait_until='load')
        expect(pg.locator('#a-title')).to_have_text('今日经营')
        enter_list(pg)
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(400)
        grid = pg.evaluate("getComputedStyle(document.querySelector('.a-main')).gridTemplateColumns")
        print(f'{alias} 1024 grid={grid}', flush=True)
        pg.screenshot(path=str(OUT / f'{alias}_8_list_1024.png'))
        ctx.close()
    browser.close()
print('capture done')

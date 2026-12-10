"""Capture the A16 blind-advisor packet: K = A16 (candidate), M = A7 (reference).

Identical structure and discipline to the A8 packet, so the two rounds'
scores are comparable:
  * real Chrome, file:// URLs, external HTTP aborted
  * real mouse/keyboard input only, no scripted style mutation
  * the SAME script captures BOTH candidates, view by view, in one session

Views (8 per candidate, same names as the A8 packet):
  1_home_1440       1440x900 today/home view
  2_list_selected_1440  1440x900 candidate list, row O002 selected
  3_list_empty_1440     1440x900 list, no-results / empty state
  4_detail_1440         1440x900 record detail / evidence view
  5_list_390            390x844 mobile candidate list
  6_detail_390          390x844 mobile record detail
  7_focus_1440          1440x900 list with keyboard focus on a candidate row
  8_list_1024           1024x768 list + preview panel (narrow desktop)

The K/M -> file mapping is NOT written here and NOT exposed to advisors.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

OUT = Path('/tmp/roi-advisor-a17-packet')
OUT.mkdir(parents=True, exist_ok=True)
SRCS = {
    'K': Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a17_review/A17.html'),
    'M': Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a16_review/A7_baseline.html'),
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


def at_top(pg):
    """Reset the scroll position that Playwright's auto-scroll may have caused.

    Clicking a control that sits below the fold makes the harness scroll the
    page before the click lands.  The screenshot must show the state a user
    sees on arrival, so the page scroll is reset to the top afterwards.

    The table wrap's own scroll is NOT reset: it is app state (A13 scrolls
    the selected row into the wrap on arrival), and both candidates are
    captured by this same script.
    """
    pg.evaluate("() => { const b = document.getElementById('body'); if (b) b.scrollTop = 0; }")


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

        # view 1 — home
        pg.goto(uri, wait_until='load')
        expect(pg.locator('#a-title')).to_have_text('今日经营')
        pg.wait_for_timeout(250)
        pg.screenshot(path=str(OUT / f'{alias}_1_home_1440.png'))

        # view 2 — list with O002 selected
        enter_list(pg)
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(300)
        at_top(pg)
        pg.screenshot(path=str(OUT / f'{alias}_2_list_selected_1440.png'))

        # view 3 — empty / no-results state
        pg.locator('#a-search').fill('zzzz-no-match')
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / f'{alias}_3_list_empty_1440.png'))
        pg.locator('.a-empty button').click()
        pg.wait_for_timeout(250)

        # view 4 — record detail
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(250)
        pg.locator('.a-preview .a-primary').click()
        pg.wait_for_timeout(400)
        at_top(pg)
        pg.screenshot(path=str(OUT / f'{alias}_4_detail_1440.png'))

        # view 7 — keyboard focus ring (list, O002 selected, real Tab presses)
        pg.goto(uri, wait_until='load')
        expect(pg.locator('#a-title')).to_have_text('今日经营')
        enter_list(pg)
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

        # view 8 — 1024x768 list + preview
        pg.set_viewport_size({'width': 1024, 'height': 768})
        pg.goto(uri, wait_until='load')
        expect(pg.locator('#a-title')).to_have_text('今日经营')
        enter_list(pg)
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(400)
        at_top(pg)
        grid = pg.evaluate("getComputedStyle(document.querySelector('.a-main')).gridTemplateColumns")
        print(f'{alias} 1024 grid={grid}', flush=True)
        pg.screenshot(path=str(OUT / f'{alias}_8_list_1024.png'))

        # views 5 & 6 — mobile list and mobile detail
        pg.set_viewport_size({'width': 390, 'height': 844})
        pg.goto(uri, wait_until='load')
        expect(pg.locator('#a-title')).to_have_text('今日经营')
        enter_list(pg)
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / f'{alias}_5_list_390.png'))
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(300)
        pg.locator('.a-preview .a-primary').click()
        pg.wait_for_timeout(400)
        at_top(pg)
        pg.screenshot(path=str(OUT / f'{alias}_6_detail_390.png'))

        ctx.close()
    browser.close()
print('packet capture done')

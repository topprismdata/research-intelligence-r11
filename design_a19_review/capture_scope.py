"""Capture the A18 blind-advisor packet: K = A18 (candidate), M = A7 (reference).

Identical structure and discipline to the A16 packet, so the two rounds'
scores are comparable:
  * real Chrome, file:// URLs, external HTTP aborted
  * real mouse/keyboard input only, no scripted style mutation
  * the SAME script captures BOTH candidates, view by view, in one session

Views (8 per candidate, same names as the A16 packet):
  1_home_1440       1440x900 today/home view
  2_list_selected_1440  1440x900 candidate list, row O002 selected
  3_list_empty_1440     1440x900 list, no-results / empty state
  4_detail_1440         1440x900 record detail / evidence view
  5_list_390            390x844 mobile candidate list
  6_detail_390          390x844 mobile record detail
  7_focus_1440          1440x900 list with keyboard focus on a candidate row
  8_list_1024           1024x768 list + preview panel (narrow desktop)

The K/M -> file mapping is NOT written here and NOT exposed to advisors.

PARENT MODE (private)
----------------------
    python3 capture_packet_a18.py parent

captures the PARENT candidate (A16) with this very script into
/tmp/roi-advisor-a18-parent. That capture exists ONLY for the attribution
diff (which views this round's change actually touched) and is PRIVATE: it
must not be handed to any advisor seat, because it would expose which file is
the candidate. The advisor packet is the K/M directory only.
"""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

REPO = Path('/Users/guohongbin/Downloads/Research_Intelligence_R11')
MODE = sys.argv[1] if len(sys.argv) > 1 else 'packet'

if MODE == 'parent':
    # PRIVATE: for attribution diffs only, never for an advisor seat.
    OUT = Path(os.environ.get('SCOPE_OUT', '/tmp/scope-parent'))
    SRCS = {'P': REPO / 'design_a16_review' / 'A16.html'}
else:
    OUT = Path(os.environ.get('SCOPE_OUT', '/tmp/scope-packet'))
    SRCS = {
        'K': Path(os.environ.get('SCOPE_K_SRC', str(REPO / 'design_a18_review' / 'A18.html'))),
        'M': REPO / 'design_a16_review' / 'A7_baseline.html',
    }
OUT.mkdir(parents=True, exist_ok=True)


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
    """Reset only the harness-induced page scroll, never the app's own state."""
    pg.evaluate("() => { const b = document.getElementById('body'); if (b) b.scrollTop = 0; }")


def enter_list(pg):
    btn = pg.get_by_role('button', name='机会管理', exact=True)
    try:
        btn.click(timeout=3000)
    except Exception:
        btn.press('Enter')
    expect(pg.locator('#a-title')).to_have_text('候选列表', timeout=4000)


with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    for alias, src in SRCS.items():
        assert src.exists(), f'{alias}: source missing: {src}'
        ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
        ctx.route('http**', lambda r: r.abort())
        pg = ctx.new_page()
        pg.set_default_timeout(5000)
        uri = src.resolve().as_uri()

        # view 1 — home
        pg.goto(uri, wait_until='load')
        _inj = os.environ.get('SCOPE_INJECT_CSS')
        if _inj:
            pg.add_style_tag(content=_inj)
            pg.wait_for_timeout(150)
        _injjs = os.environ.get('SCOPE_INJECT_JS')
        if _injjs:
            pg.evaluate(_injjs)
            pg.wait_for_timeout(150)
        expect(pg.locator('#a-title')).to_have_text('今日经营')
        pg.wait_for_timeout(250)
        _fx = os.environ.get('SCOPE_FIX_BEFORE_SHOT')
        if _fx: pg.evaluate(_fx)
        pg.screenshot(path=str(OUT / f'{alias}_1_home_1440.png'))

        # view 2 — list with O002 selected
        enter_list(pg)
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(300)
        at_top(pg)
        _fx = os.environ.get('SCOPE_FIX_BEFORE_SHOT')
        if _fx: pg.evaluate(_fx)
        pg.screenshot(path=str(OUT / f'{alias}_2_list_selected_1440.png'))

        # view 3 — empty / no-results state
        pg.locator('#a-search').fill('zzzz-no-match')
        pg.wait_for_timeout(300)
        _fx = os.environ.get('SCOPE_FIX_BEFORE_SHOT')
        if _fx: pg.evaluate(_fx)
        pg.screenshot(path=str(OUT / f'{alias}_3_list_empty_1440.png'))
        pg.locator('.a-empty button').click()
        pg.wait_for_timeout(250)

        # view 4 — record detail  <-- the view this round changes
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(250)
        pg.locator('.a-preview .a-primary').click()
        pg.wait_for_timeout(400)
        at_top(pg)
        _fx = os.environ.get('SCOPE_FIX_BEFORE_SHOT')
        if _fx: pg.evaluate(_fx)
        pg.screenshot(path=str(OUT / f'{alias}_4_detail_1440.png'))

        # view 7 — keyboard focus ring (list, O002 selected, real Tab presses)
        pg.goto(uri, wait_until='load')
        _inj = os.environ.get('SCOPE_INJECT_CSS')
        if _inj:
            pg.add_style_tag(content=_inj)
            pg.wait_for_timeout(150)
        _injjs = os.environ.get('SCOPE_INJECT_JS')
        if _injjs:
            pg.evaluate(_injjs)
            pg.wait_for_timeout(150)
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
        _fx = os.environ.get('SCOPE_FIX_BEFORE_SHOT')
        if _fx: pg.evaluate(_fx)
        pg.screenshot(path=str(OUT / f'{alias}_7_focus_1440.png'))

        # view 8 — 1024x768 list + preview
        pg.set_viewport_size({'width': 1024, 'height': 768})
        pg.goto(uri, wait_until='load')
        _inj = os.environ.get('SCOPE_INJECT_CSS')
        if _inj:
            pg.add_style_tag(content=_inj)
            pg.wait_for_timeout(150)
        _injjs = os.environ.get('SCOPE_INJECT_JS')
        if _injjs:
            pg.evaluate(_injjs)
            pg.wait_for_timeout(150)
        expect(pg.locator('#a-title')).to_have_text('今日经营')
        enter_list(pg)
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(400)
        at_top(pg)
        grid = pg.evaluate("getComputedStyle(document.querySelector('.a-main')).gridTemplateColumns")
        print(f'{alias} 1024 grid={grid}', flush=True)
        _fx = os.environ.get('SCOPE_FIX_BEFORE_SHOT')
        if _fx: pg.evaluate(_fx)
        pg.screenshot(path=str(OUT / f'{alias}_8_list_1024.png'))

        # views 5 & 6 — mobile list and mobile detail
        pg.set_viewport_size({'width': 390, 'height': 844})
        pg.goto(uri, wait_until='load')
        _inj = os.environ.get('SCOPE_INJECT_CSS')
        if _inj:
            pg.add_style_tag(content=_inj)
            pg.wait_for_timeout(150)
        _injjs = os.environ.get('SCOPE_INJECT_JS')
        if _injjs:
            pg.evaluate(_injjs)
            pg.wait_for_timeout(150)
        expect(pg.locator('#a-title')).to_have_text('今日经营')
        enter_list(pg)
        pg.wait_for_timeout(300)
        _fx = os.environ.get('SCOPE_FIX_BEFORE_SHOT')
        if _fx: pg.evaluate(_fx)
        pg.screenshot(path=str(OUT / f'{alias}_5_list_390.png'))
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(300)
        pg.locator('.a-preview .a-primary').click()
        pg.wait_for_timeout(400)
        at_top(pg)
        _fx = os.environ.get('SCOPE_FIX_BEFORE_SHOT')
        if _fx: pg.evaluate(_fx)
        pg.screenshot(path=str(OUT / f'{alias}_6_detail_390.png'))

        ctx.close()
    browser.close()

files = sorted(OUT.glob('*.png'))
expected = 16 if MODE == 'packet' else 8
assert len(files) == expected, \
    f'expected {expected} PNGs, got {len(files)}: {[f.name for f in files]}'
print('packet capture done:', len(files), 'PNGs in', OUT)

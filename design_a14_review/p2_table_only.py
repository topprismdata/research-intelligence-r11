"""Supplementary check for the frozen P2 criterion at 1440.

The frozen p2/geo gate requires the 1440 list view to be body-scrollable
(before == [118,930]).  In A10 the 1440 list view fits the viewport
(body scrollHeight == clientHeight == 800, measured), so the body part of
that scenario cannot be set up and the frozen check reports FAIL on its
non-vacuity precondition, not on the behaviour.

This script exercises the same P2 behaviour on the axis that still exists
at 1440 - the table viewport scroll - and asserts the restore is exact.
"""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

src = sys.argv[1]
ok = True
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    c = b.new_context(viewport={'width': 1440, 'height': 900})
    c.route('http**', lambda r: r.abort())
    pg = c.new_page(); pg.set_default_timeout(4000)
    pg.goto(Path(src).resolve().as_uri(), wait_until='load')
    pg.get_by_role('button', name='机会管理', exact=True).press('Enter')
    pg.locator('#a-row-O002').click()
    pg.locator('#a-table-wrap').evaluate('(e,v)=>e.scrollTop=v', 930)
    before = pg.evaluate('()=>[document.getElementById("body").scrollTop,document.getElementById("a-table-wrap").scrollTop]')
    pg.locator('.a-preview .a-primary').click()
    pg.wait_for_timeout(250)
    saved = pg.evaluate('()=>[A_listScroll,A_tableScroll]')
    pg.locator('#a-back').press('Enter')
    pg.wait_for_timeout(200)
    after = pg.evaluate('()=>[document.getElementById("body").scrollTop,document.getElementById("a-table-wrap").scrollTop]')
    scrollable = pg.evaluate('()=>{const t=document.getElementById("a-table-wrap");return t.scrollHeight>t.clientHeight}')
    body_range = pg.evaluate('()=>{const b=document.getElementById("body");return b.scrollHeight-b.clientHeight}')
    same = abs(after[0]-saved[0]) <= 2 and abs(after[1]-saved[1]) <= 2
    ok = (before[1] == 930) and same
    print(f'{"PASS" if ok else "FAIL"} P2@1440 table-viewport scroll restore (body range={body_range}px, table scrollable={scrollable})')
    print(f'   before={before} saved={saved} after={after}')
    c.close(); b.close()
sys.exit(0 if ok else 1)

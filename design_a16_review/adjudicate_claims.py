"""Adjudicate the blind-advisor claims against the DOM (not the screenshots).

Every claim below is a K-specific or M-specific visual statement from the
blind seats. Each is re-measured on the live pages of A16 (K), A15 (RED) and
A7 (M). A claim that is true of BOTH candidates is a shared trait and must
not be charged to the candidate; a claim that is true of neither is not
supported.

Claims under test (seat A wording):
  C1  M leaks raw tokens into Chinese copy: "资格 UNKNOWN 不表示符合资格"
      and "台账 checked_on 2026-12-04" on detail/mobile.
  C2  M's search field is visibly taller than the adjacent selects
      (control alignment).
  C3  M's "重置" button is orphaned onto its own line at 1024 and mobile.
  C4  M's footer line is clipped at the 900px fold (home view).
  C5  M's 1024 layout shows only three rows before the fold.
  C6  K and M both: the detail page's right rail carries the blocking
      statement; the empty state offers a recoverable action.
  C7  the focus ring on a row is clearly visible in both.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

ROOT = Path('/tmp/roi-a9-x')
FILES = {'K_A16': ROOT / 'A16.html', 'RED_A15': ROOT / 'A15.html', 'M_A7': ROOT / 'A7_baseline.html'}

TOKENS = ['UNKNOWN', 'checked_on', '未在R12', '未在 R12', '未在R12重新查证']


def claim_tokens(p):
    """Raw-token scan over the whole business surface (all routes)."""
    out = {}
    for route in ['overview', 'opportunities', 'record']:
        p.evaluate("()=>{window.__routeProbe=1}")
        # navigate via the app's own router
        if route == 'opportunities':
            p.locator('.a-topline button').first.focus()
            p.keyboard.press('Enter')
            p.wait_for_selector('.a-table')
        elif route == 'record':
            p.locator('#a-row-O002').click()
            p.wait_for_timeout(150)
            p.locator('.a-preview .a-primary').click()
            p.wait_for_timeout(250)
        else:
            p.goto('about:blank')
            p.set_content(p.context.pages[0]._a16_src, wait_until='load')
            p.wait_for_timeout(200)
        txt = p.evaluate("()=>document.body.innerText")
        hits = [t for t in TOKENS if t in txt]
        if hits:
            out[route] = hits
    return out


def claim_filter_alignment(p):
    p.locator('.a-topline button').first.focus()
    p.keyboard.press('Enter')
    p.wait_for_selector('.a-table')
    return p.evaluate('''()=>{
      const search=document.querySelector('.a-search-wrap input');
      const sels=[...document.querySelectorAll('.a-filter select')];
      const reset=document.querySelector('.a-filter .a-reset');
      const rows=[...document.querySelectorAll('.a-filter label, .a-filter .a-reset')];
      const sameRow=rows.map(el=>Math.round(el.getBoundingClientRect().top));
      const box=el=>el?{w:+el.getBoundingClientRect().width.toFixed(1),h:+el.getBoundingClientRect().height.toFixed(1),top:Math.round(el.getBoundingClientRect().top)}:null;
      return {search:box(search),selects:sels.map(box),reset:box(reset),
              tops:sameRow,distinct_top_rows:new Set(sameRow).size};
    }''')


def claim_reset_orphan(p):
    p.locator('.a-topline button').first.focus()
    p.keyboard.press('Enter')
    p.wait_for_selector('.a-table')
    return p.evaluate('''()=>{
      const reset=document.querySelector('.a-filter .a-reset');
      const others=[...document.querySelectorAll('.a-filter label')].map(l=>l.getBoundingClientRect());
      if(!reset)return {present:false};
      const r=reset.getBoundingClientRect();
      const own=others.filter(o=>Math.abs(o.top-r.top)<2).length;
      return {present:true,own_labels_on_same_top:own,reset_top:Math.round(r.top),label_tops:others.map(o=>Math.round(o.top))};
    }''')


def claim_footer_fold(p):
    p.goto('about:blank')
    p.set_content(p.context.pages[0]._a16_src, wait_until='load')
    p.wait_for_timeout(200)
    return p.evaluate('''()=>{
      const f=document.querySelector('.a-foot'); const b=f&&f.getBoundingClientRect();
      return {foot_bottom:b?Math.round(b.bottom):null,viewport:innerHeight,
              below_fold:b?b.top>=innerHeight:false};
    }''')


def claim_rows_before_fold(p):
    p.goto('about:blank')
    p.set_content(p.context.pages[0]._a16_src, wait_until='load')
    p.wait_for_timeout(200)
    p.locator('.a-topline button').first.focus()
    p.keyboard.press('Enter')
    p.wait_for_selector('.a-table')
    return p.evaluate('''()=>{
      const rows=[...document.querySelectorAll('#a-rows tbody tr')];
      const vis=rows.filter(r=>r.getBoundingClientRect().top<innerHeight).length;
      return {rows_total:rows.length,rows_visible_before_fold:vis};
    }''')


def claim_focus_ring(p):
    p.goto('about:blank')
    p.set_content(p.context.pages[0]._a16_src, wait_until='load')
    p.wait_for_timeout(200)
    p.locator('.a-topline button').first.focus()
    p.keyboard.press('Enter')
    p.wait_for_selector('.a-table')
    p.locator('#a-row-O001').focus()
    return p.evaluate('''()=>{
      const e=document.activeElement, cs=getComputedStyle(e), r=e.getBoundingClientRect();
      return {id:e.id,outline:cs.outlineWidth+' '+cs.outlineStyle+' '+cs.outlineColor+' offset '+cs.outlineOffset,
              visible:r.width>0&&r.height>0};
    }''')


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    out = {}
    for name, src in FILES.items():
        c = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        p = c.new_page()
        p.set_default_timeout(8000)
        p.route('http**', lambda r: r.abort())
        p._a16_src = src.read_text()
        rec = {}

        p.goto('about:blank'); p.set_content(p._a16_src, wait_until='load'); p.wait_for_timeout(200)
        rec['C1_raw_tokens_all_routes'] = claim_tokens(p)

        p.goto('about:blank'); p.set_content(p._a16_src, wait_until='load'); p.wait_for_timeout(150)
        rec['C2_filter_alignment_1440'] = claim_filter_alignment(p)

        p.goto('about:blank'); p.set_content(p._a16_src, wait_until='load'); p.wait_for_timeout(150)
        rec['C3_reset_orphan_1440'] = claim_reset_orphan(p)

        p.goto('about:blank'); p.set_content(p._a16_src, wait_until='load'); p.wait_for_timeout(150)
        rec['C4_footer_below_fold_home'] = claim_footer_fold(p)

        p.goto('about:blank'); p.set_content(p._a16_src, wait_until='load'); p.wait_for_timeout(150)
        rec['C5_rows_before_fold_1440'] = claim_rows_before_fold(p)

        p.goto('about:blank'); p.set_content(p._a16_src, wait_until='load'); p.wait_for_timeout(150)
        rec['C7_focus_ring'] = claim_focus_ring(p)

        # 1024 reset orphan (seat A mentions 1024 + mobile explicitly)
        p.set_viewport_size({'width': 1024, 'height': 768})
        p.goto('about:blank'); p.set_content(p._a16_src, wait_until='load'); p.wait_for_timeout(150)
        rec['C3_reset_orphan_1024'] = claim_reset_orphan(p)
        p.set_viewport_size({'width': 390, 'height': 844})
        p.goto('about:blank'); p.set_content(p._a16_src, wait_until='load'); p.wait_for_timeout(150)
        rec['C3_reset_orphan_390'] = claim_reset_orphan(p)

        out[name] = rec
        c.close()
    b.close()

print(json.dumps(out, ensure_ascii=False, indent=2))
Path('/tmp/roi-a16-x/claims_measured.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))

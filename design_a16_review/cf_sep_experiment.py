"""Counterfactual experiment for #19 (trailing '·' at line end) + fix-scope survey.

Two questions, answered by measurement on the live page (not by reasoning):

Q1  FIX: does binding the separator with NBSP on BOTH sides remove the trailing
    '·' (and keep the leading one away), without causing horizontal clipping?

    The counterfactual is applied to the RENDERED text nodes of the live A15
    page (' ' + U+2060 + '·' + ' ' -> NBSP + '·' + NBSP), so the browser's own
    line breaker decides the outcome at the real column widths.

Q2  SCOPE: on which visible surfaces can a name wrap at all? A title fix must
    cover every surface that can produce the defect, and only those.
    Names with a '·' separator: O016, O017, O020, O022, O024.
    For each of them we open the list row, the preview panel and the record
    detail page and measure the visible lines of every name-bearing element.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

ROOT = Path('/tmp/roi-a9-x')
A15 = ROOT / 'A15.html'
A7 = ROOT / 'A7_baseline.html'

VISIBLE_LINES = r'''
(sel) => {
  const out = [];
  document.querySelectorAll(sel).forEach((el, i) => {
    const node = el.firstChild;
    if (!node || node.nodeType !== 3) return;
    const box = el.getBoundingClientRect();
    const limit = box.top + el.clientHeight;
    const byTop = {};
    for (let k = 0; k < node.length; k++) {
      const r = document.createRange(); r.setStart(node, k); r.setEnd(node, k + 1);
      const rect = r.getBoundingClientRect();
      if (!rect.height) continue;
      const key = Math.round(rect.top);
      (byTop[key] = byTop[key] || []).push(node.data[k]);
    }
    const lines = Object.keys(byTop).map(Number).sort((a, b) => a - b)
      .filter(k => k < limit - 1)
      .map(k => byTop[k].join('').trim());
    out.push({i, id: el.id || '', cls: (el.className || '').toString().slice(0, 22),
              lines, clientW: el.clientWidth, scrollW: el.scrollWidth});
  });
  return out;
}
'''

APPLY_CF = r'''
() => {
  // ' ' + U+2060 + '·' + ' '  ->  NBSP + '·' + NBSP
  let n = 0;
  document.querySelectorAll('#a-rows .a-name, #a-rows .a-name *').forEach(el => {
    const node = el.firstChild;
    if (!node || node.nodeType !== 3) return;
    if (node.data.indexOf('⁠') < 0) return;
    const before = node.data;
    const after = before.replace(/ ⁠· /g, ' · ')
                       .replace(/ ⁠·/g, ' · ')
                       .replace(/· ⁠/g, ' · ');
    if (after !== before) { node.data = after; n++; }
  });
  return n;
}
'''

# apply the same binding on the raw data, for the reference file (A7 has no U+2060)
APPLY_CF_RAW = r'''
() => {
  let n = 0;
  document.querySelectorAll('#a-rows .a-name, #a-rows .a-name *').forEach(el => {
    const node = el.firstChild;
    if (!node || node.nodeType !== 3) return;
    const before = node.data;
    const after = before.replace(/ · /g, ' · ');
    if (after !== before) { node.data = after; n++; }
  });
  return n;
}
'''

SEPARATED = ['O016', 'O017', 'O020', 'O022', 'O024']


def lines_of(page, sel):
    rows = page.evaluate(VISIBLE_LINES, sel)
    trail = [r for r in rows for ln in r['lines'] if ln.endswith('·')]
    lead = [r for r in rows for ln in r['lines'] if ln.startswith('·')]
    clip = [r for r in rows if r['scrollW'] > r['clientW'] + 1]
    return rows, trail, lead, clip


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    for fname, src, cf_js in [('A15', A15, APPLY_CF), ('A7_REF', A7, APPLY_CF_RAW)]:
        for width, height in [(1440, 900), (1024, 768), (390, 844)]:
            c = b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=1)
            p = c.new_page(); p.set_default_timeout(6000)
            p.route('http**', lambda r: r.abort())
            p.goto('about:blank'); p.set_content(src.read_text(), wait_until='load')
            p.locator('.a-topline button').first.focus(); p.keyboard.press('Enter')
            p.wait_for_selector('.a-table')

            rows, trail, lead, clip = lines_of(p, '#a-rows .a-name')
            base = {'trailing': len(trail), 'leading': len(lead), 'clipped': len(clip),
                    'trail_ids': sorted({t['id'] for t in trail}),
                    'clip_ids': sorted({r['id'] for r in clip})}

            n_cf = p.evaluate(cf_js)
            p.wait_for_timeout(120)
            rows2, trail2, lead2, clip2 = lines_of(p, '#a-rows .a-name')
            cf = {'applied': n_cf, 'trailing': len(trail2), 'leading': len(lead2),
                  'clipped': len(clip2),
                  'trail_ids': sorted({t['id'] for t in trail2}),
                  'clip_ids': sorted({r['id'] for r in clip2})}

            # scope survey: can a name wrap on preview / detail?
            scope = {}
            for oid in SEPARATED:
                p.locator('#a-row-' + oid).click(); p.wait_for_timeout(120)
                pr, ptr, ple, pcl = lines_of(p, '.a-preview h2')
                scope.setdefault('preview', {})[oid] = {
                    'lines': [r['lines'] for r in pr], 'trailing': len(ptr), 'leading': len(ple)}
                p.locator('.a-preview .a-primary').click(); p.wait_for_timeout(220)
                dr, dtr, dle, dcl = lines_of(p, '.a-page:has(.a-detail-content) #a-title')
                scope.setdefault('detail_h1', {})[oid] = {
                    'lines': [r['lines'] for r in dr], 'trailing': len(dtr), 'leading': len(dle)}
                p.locator('#a-back').click(); p.wait_for_timeout(120)
                p.locator('#a-row-' + oid).click(); p.wait_for_timeout(100)

            print(f"=== {fname} {width}x{height} ===")
            print('  list BASE:', json.dumps(base, ensure_ascii=False))
            print('  list CF  :', json.dumps(cf, ensure_ascii=False))
            for surf in ('preview', 'detail_h1'):
                for oid, v in scope[surf].items():
                    if len(v['lines']) and (len(v['lines'][0]) > 1 or v['trailing'] or v['leading']):
                        print(f"  {surf} {oid}: {json.dumps(v, ensure_ascii=False)}")
            c.close()
    b.close()

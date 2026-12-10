"""Measure the '·' separator defect on every visible NAME render surface.

The A15 closeout (#19) recorded a trailing '·' at line end in the LIST titles
at 1024. Before fixing anything we measure the same property on every place a
candidate name is rendered as visible text (list button, preview heading,
detail H1) and on the frozen reference file A7, so the fix surface is chosen
from data, not from the ledger's wording.

Visible-line extraction: for a text node we walk per-character Range rects and
group them by rounded top; a line is "visible" when its top is above the
element's content bottom (clamped lines are not a visual defect).
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

ROOT = Path('/tmp/roi-a9-x')
FILES = {'A15': ROOT / 'A15.html', 'A7_REF': ROOT / 'A7_baseline.html'}

LINES_JS = r'''
(sel) => {
  const out = [];
  document.querySelectorAll(sel).forEach((el, i) => {
    const node = el.firstChild;
    if (!node || node.nodeType !== 3) { out.push({i, lines: [], note: 'no-text'}); return; }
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
    out.push({i, id: el.id || '', lines});
  });
  return out;
}
'''

SURFACES = [
    ('list_name', '.a-name'),
    ('preview_h2', '.a-preview h2'),
    ('detail_h1', '.a-page:has(.a-detail-content) #a-title'),
]


def report(page, label):
    data = {}
    for name, sel in SURFACES:
        rows = page.evaluate(LINES_JS, sel)
        trailing, leading = [], []
        for r in rows:
            for ln in r['lines']:
                if ln.endswith('·'):
                    trailing.append({'surface': name, 'id': r['id'], 'line': ln[:40]})
                if ln.startswith('·'):
                    leading.append({'surface': name, 'id': r['id'], 'line': ln[:40]})
        data[name] = {'n': len(rows), 'trailing': trailing, 'leading': leading}
    return data


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    for fname, src in FILES.items():
        for width, height in [(1440, 900), (1024, 768), (390, 844)]:
            c = b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=1)
            p = c.new_page(); p.set_default_timeout(6000)
            p.route('http**', lambda r: r.abort())
            p.goto('about:blank'); p.set_content(src.read_text(), wait_until='load')
            out = {'file': fname, 'viewport': [width, height], 'surfaces': {}}
            # list view
            p.locator('.a-topline button').first.focus(); p.keyboard.press('Enter')
            p.wait_for_selector('.a-table')
            out['surfaces']['list'] = report(p, 'list')
            # detail view (select O002 then open the record)
            p.locator('#a-row-O002').click(); p.wait_for_timeout(150)
            p.locator('.a-preview .a-primary').click(); p.wait_for_timeout(250)
            out['surfaces']['detail'] = report(p, 'detail')
            print(f"=== {fname} {width}x{height} ===")
            for view, surfaces in out['surfaces'].items():
                for sname, s in surfaces.items():
                    if s['n'] == 0 and not s['trailing'] and not s['leading']:
                        continue
                    print(f"  {view}/{sname}: n={s['n']} trailing={len(s['trailing'])} leading={len(s['leading'])}")
                    for t in s['trailing'][:4]:
                        print('     TRAIL', json.dumps(t, ensure_ascii=False))
                    for t in s['leading'][:4]:
                        print('     LEAD ', json.dumps(t, ensure_ascii=False))
            c.close()
    b.close()

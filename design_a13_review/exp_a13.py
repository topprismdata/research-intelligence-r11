"""Pre-build experiment on A12: settle the A13 CSS questions empirically.

Q1  does `text-wrap:balance` apply inside the `-webkit-box` line-clamp on col-3 .a-sub?
Q2  does `word-break:normal` remove the punctuation-at-line-start defect on col-4?
Q3  how far must the wrap scroll for the selected row to be fully visible?
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

ROOT = Path('/tmp/roi-a9-x')
src = (ROOT / 'A12.html').read_text()

LINES = r'''
(sel) => {
  const out = [];
  document.querySelectorAll(sel).forEach((cell, i) => {
    const node = cell.firstChild;
    if (!node || node.nodeType !== 3) { out.push({i, lines: [], vis: []}); return; }
    const lines = []; let curTop = null, cur = '';
    for (let k = 0; k < node.length; k++) {
      const r = document.createRange(); r.setStart(node, k); r.setEnd(node, k + 1);
      const rect = r.getBoundingClientRect();
      if (curTop === null || Math.abs(rect.top - curTop) > 2) { if (cur) lines.push(cur); cur = ''; curTop = rect.top; }
      cur += node.data[k];
    }
    if (cur) lines.push(cur);
    const box = cell.getBoundingClientRect();
    const limit = box.top + cell.clientHeight;
    const vis = lines.filter(l => {
      const r = document.createRange(); r.setStart(node, 0);
      return true;
    });
    out.push({i, text: node.data.slice(0, 40), lines,
              nlines: lines.length, clientH: cell.clientHeight, clientW: cell.clientWidth,
              boxTop: Math.round(box.top)});
  });
  return out;
}
'''

VIS = r'''
(sel) => {
  // visible-line aware: group chars by line, keep lines whose top is inside the box
  const out = [];
  document.querySelectorAll(sel).forEach((cell, i) => {
    const node = cell.firstChild;
    if (!node || node.nodeType !== 3) { out.push({i, visLines: [], lastVis: null}); return; }
    const box = cell.getBoundingClientRect();
    const limit = box.top + cell.clientHeight;
    const byTop = {};
    for (let k = 0; k < node.length; k++) {
      const r = document.createRange(); r.setStart(node, k); r.setEnd(node, k + 1);
      const rect = r.getBoundingClientRect();
      if (!rect.height) continue;
      const key = Math.round(rect.top);
      (byTop[key] = byTop[key] || []).push(node.data[k]);
    }
    const keys = Object.keys(byTop).map(Number).sort((a, b) => a - b);
    const visLines = [];
    for (const k of keys) {
      const t = byTop[k].join('');
      const visible = k < limit - 1;
      visLines.push({top: k, text: t, visible});
    }
    const shown = visLines.filter(v => v.visible);
    out.push({i, visLines, nVis: shown.length,
              lastVis: shown.length ? shown[shown.length - 1].text : null,
              lastVisLen: shown.length ? shown[shown.length - 1].text.trim().length : 0,
              firstChars: shown.map(v => v.text.trim()[0])});
  });
  return out;
}
'''

PUNCT = '；，。、：）」』〕⟩、·—…％%!?,.;:)]}'

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    for width, height in [(1440, 900), (1024, 768), (390, 844)]:
        c = b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=1)
        p = c.new_page(); p.set_default_timeout(6000)
        p.route('http**', lambda r: r.abort())
        p.goto('about:blank'); p.set_content(src, wait_until='load')
        p.locator('.a-topline button').first.focus(); p.keyboard.press('Enter')
        p.wait_for_selector('.a-table')

        # ---------- Q3: scroll delta needed for the selected row ----------
        clip = p.evaluate('''()=>{
          const w=document.querySelector('#a-table-wrap'); if(!w) return null;
          const wr=w.getBoundingClientRect(); const head=w.querySelector('thead');
          const hr=head?head.getBoundingClientRect():null;
          const row=w.querySelector('.a-name[aria-pressed="true"]');
          const rr=row?row.getBoundingClientRect():null;
          return {sel:row?row.id:null, wrap:[Math.round(wr.top),Math.round(wr.bottom)],
                  headBottom:hr?Math.round(hr.bottom):null,
                  row:rr?[Math.round(rr.top),Math.round(rr.bottom)]:null,
                  scrollTop:w.scrollTop, scrollH:w.scrollHeight, clientH:w.clientHeight,
                  needDown: rr&&hr? Math.round(rr.bottom-(wr.bottom-8)) : null,
                  needUp: rr&&hr? Math.round((hr.bottom+8)-rr.top) : null};
        }''')

        # ---------- baseline measurements ----------
        base4 = p.evaluate(VIS, '.a-page:has(.a-filter) .a-table td:nth-child(4) .a-row-next')
        base3 = p.evaluate(VIS, '.a-page:has(.a-filter) .a-table td:nth-child(3) .a-sub')
        base3_lines = p.evaluate(LINES, '.a-page:has(.a-filter) .a-table td:nth-child(3) .a-sub')

        def punct_starts(rows):
            out = []
            for r in rows:
                for v in r['visLines']:
                    if not v['visible']:
                        continue
                    t = v['text'].strip()
                    if t and t[0] in PUNCT:
                        out.append((r['i'], t[:18]))
            return out

        def col3_orphans(rows):
            return [(r['i'], r['lastVisLen'], (r['lastVis'] or '')[:14]) for r in rows if r['lastVisLen'] and r['lastVisLen'] <= 2]

        # ---------- Q2: inject word-break:normal on col-4 ----------
        p.add_style_tag(content='.design-a .a-page .a-table td:nth-child(4) .a-row-next{word-break:normal !important}')
        p.wait_for_timeout(120)
        fix4 = p.evaluate(VIS, '.a-page:has(.a-filter) .a-table td:nth-child(4) .a-row-next')

        # ---------- Q1: inject text-wrap:balance on col-3 .a-sub ----------
        p.add_style_tag(content='.design-a .a-page .a-table td:nth-child(3) .a-sub{text-wrap:balance !important}')
        p.wait_for_timeout(120)
        bal3 = p.evaluate(VIS, '.a-page:has(.a-filter) .a-table td:nth-child(3) .a-sub')

        # ---------- Q1 alt: clamp col-3 to 1 line, then 3 lines ----------
        p.add_style_tag(content='.design-a .a-page .a-table td:nth-child(3) .a-sub{-webkit-line-clamp:1 !important;max-height:16px !important}')
        p.wait_for_timeout(120)
        c1 = p.evaluate(VIS, '.a-page:has(.a-filter) .a-table td:nth-child(3) .a-sub')

        p.add_style_tag(content='.design-a .a-page .a-table td:nth-child(3) .a-sub{-webkit-line-clamp:3 !important;max-height:48px !important}')
        p.wait_for_timeout(120)
        c3 = p.evaluate(VIS, '.a-page:has(.a-filter) .a-table td:nth-child(3) .a-sub')

        print(f"### {width}x{height}")
        print("clip:", json.dumps(clip, ensure_ascii=False))
        print("base punct-starts (col4):", punct_starts(base4))
        print("after word-break:normal :", punct_starts(fix4))
        print("col3 baseline orphans   :", col3_orphans(base3))
        print("col3 balance orphans    :", col3_orphans(bal3))
        print("col3 clamp1 orphans     :", col3_orphans(c1))
        print("col3 clamp3 orphans     :", col3_orphans(c3))
        print("col3 sample rows        :", json.dumps(base3_lines[:4], ensure_ascii=False)[:600])
        c.close()
    b.close()

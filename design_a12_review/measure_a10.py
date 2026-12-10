"""Measure the shared-chrome metrics on a design-A candidate.

usage: python3 measure_a10.py <path-to-html> [out.json]
"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

html = sys.argv[1]
out_path = sys.argv[2] if len(sys.argv) > 2 else None

JS_MEASURE = r"""
() => {
  const R = e => { const b = e.getBoundingClientRect();
    return {t:+b.top.toFixed(1), l:+b.left.toFixed(1), w:+b.width.toFixed(1), h:+b.height.toFixed(1), b:+b.bottom.toFixed(1)}; };
  const o = {url: location.href};
  const body = document.getElementById('body');
  o.body = {scrollH: body.scrollHeight, clientH: body.clientHeight, scrollTop: body.scrollTop};
  o.viewport = {w: innerWidth, h: innerHeight};
  // --- list view ---
  const rows = [...document.querySelectorAll('#a-rows tbody tr')];
  o.rows = rows.length;
  const first = rows[0];
  o.firstRowTop = first ? +R(first).t.toFixed(1) : null;
  o.firstRowPct = first ? +(100 * R(first).t / innerHeight).toFixed(1) : null;
  const filter = document.querySelector('.a-filter');
  o.filter = filter ? R(filter) : null;
  o.filterCols = [...document.querySelectorAll('.a-filter label')].map(l => ({
     cap: (l.querySelector('.a-cap')?.textContent || l.textContent || '').trim().slice(0,8),
     label: R(l), ctrl: l.querySelector('input,select') ? R(l.querySelector('input,select')) : null }));
  o.reset = document.querySelector('.a-reset') ? R(document.querySelector('.a-reset')) : null;
  const th = document.querySelector('.a-table thead th:nth-child(4)');
  o.col4 = th ? R(th).w : null;
  const news = [...document.querySelectorAll('.a-row-next')];
  o.nextClamped = news.filter(e => e.scrollHeight - e.clientHeight > 2).length;
  o.nextMax = news.length ? Math.max(...news.map(e => e.scrollHeight - e.clientHeight)) : 0;
  const lastLineChars = (el) => {
    const tn = [...el.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
    if (!tn) return null;
    const text = tn.textContent; const rg = document.createRange();
    const lines = {};
    for (let i = 0; i < text.length; i++) {
      rg.setStart(tn, i); rg.setEnd(tn, i + 1);
      const rect = rg.getBoundingClientRect();
      if (!rect.height) continue;
      const key = Math.round(rect.top);
      lines[key] = (lines[key] || 0) + 1;
    }
    const ks = Object.keys(lines).map(Number).sort((a,b)=>a-b);
    return ks.length ? lines[ks[ks.length-1]] : null;
  };
  o.orphans = news.map(e => lastLineChars(e)).filter(v => v !== null && v <= 2).length;
  o.orphanSamples = news.map((e,i) => ({i, last:lastLineChars(e), t:e.textContent.slice(0,18)})).filter(x => x.last !== null && x.last <= 2).slice(0,4);
  const subs = [...document.querySelectorAll('.a-table td:nth-child(3) .a-sub')];
  o.domainLines = subs.map(e => { const h = parseFloat(getComputedStyle(e).lineHeight)||12;
      return Math.round(e.scrollHeight / h); });
  o.domainMaxLines = o.domainLines.length ? Math.max(...o.domainLines) : 0;
  const foot = document.querySelector('.a-foot');
  o.foot = foot ? R(foot) : null;
  o.footVisible = foot ? (R(foot).b <= innerHeight) : null;
  const tabs = [...document.querySelectorAll('#tabs .worktab')].map(t => {
     const cs = getComputedStyle(t);
     return {txt:(t.textContent||'').trim().slice(0,10), active:t.classList.contains('active'),
             bg:cs.backgroundColor, color:cs.color, fw:cs.fontWeight, shadow:cs.boxShadow};
  });
  o.tabs = tabs;
  const demo = document.getElementById('demo');
  if (demo) { const cs = getComputedStyle(demo);
     o.demo = {txt:demo.textContent.trim().slice(0,8), bg:cs.backgroundColor, border:cs.borderTopWidth+' '+cs.borderTopColor, color:cs.color, fw:cs.fontWeight}; }
  const txt = document.querySelector('.design-a') ? document.querySelector('.design-a').innerText : '';
  o.rawTokens = ['UNKNOWN','checked_on','未在R12','未在 R12'].filter(t => txt.includes(t));
  o.horizontalOverflow = body.scrollWidth > body.clientWidth + 1;
  return o;
}
"""

JS_DETAIL = r"""
() => {
  const R = e => { const b = e.getBoundingClientRect();
    return {t:+b.top.toFixed(1), l:+b.left.toFixed(1), w:+b.width.toFixed(1), h:+b.height.toFixed(1), b:+b.bottom.toFixed(1)}; };
  const o = {};
  const content = document.querySelector('.a-detail-content');
  o.content = content ? R(content) : null;
  o.children = content ? [...content.children].map(c => ({cls:c.className, ...R(c)})) : [];
  const facts = document.querySelector('.a-facts');
  o.facts = facts ? R(facts) : null;
  o.factsChildren = facts ? [...facts.children].map(c => R(c)) : [];
  return o;
}
"""

def run(pw, html, width, height):
    b = pw.chromium.launch(
        executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        headless=True, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=1)
    ctx.route('http**', lambda r: r.abort())
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html)
    pg.wait_for_timeout(300)
    res = {'errors': errs}
    res['home'] = pg.evaluate(JS_MEASURE)
    try:
        pg.locator('.a-topline button').first.click()
        pg.wait_for_timeout(300)
    except Exception as e:
        res['nav_error'] = str(e)
    res['list'] = pg.evaluate(JS_MEASURE)
    try:
        pg.locator('#a-row-O002').click()
        pg.wait_for_timeout(250)
        pg.locator('.a-preview .a-primary').click()
        pg.wait_for_timeout(300)
        pg.evaluate("document.getElementById('body').scrollTop=0")
        res['detail'] = pg.evaluate(JS_DETAIL)
    except Exception as e:
        res['detail_error'] = str(e)
    ctx.close(); b.close()
    return res

out = {}
with sync_playwright() as pw:
    for (w, h) in [(1440, 900), (1024, 768), (390, 844)]:
        out[f'{w}x{h}'] = run(pw, html, w, h)
print(json.dumps(out, ensure_ascii=False, indent=1))
if out_path:
    Path(out_path).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')

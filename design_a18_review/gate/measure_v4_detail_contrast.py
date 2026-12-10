"""变更屏（记录详情）的**定向**对比度探针。

为什么需要它
------------
A18 相对 A16 的唯一像素差异就在详情屏（`a18_packet_diffs.json`：`A18_vs_A16` 仅
`4_detail_1440` 有 327 056 px；`a18_identity.json`：1440 差 327 056 px / 1024 差
256 798 px / 390 差 0）。而 V4 形态把详情栅格的底色从**白卡**改成**页面底色**
（`a18_geometry.json`：A16 `gridBg=rgb(255,255,255)` → A18 `gridBg=rgba(0,0,0,0)`）
⇒ **栅格内每个文字的有效背景都变了**，其对比度可能随之跨过 WCAG AA 阈值。

⇒ 本脚本对三件（A18 / A16 父件 / A7 参考件）在**同一把尺、同一锚点、同一进入路径**
下，量详情栅格内每一个文字的：前景色、有效背景、对比度、字号字重、是否达 AA。

进入路径（与 capture_packet_a18.py 的 view 4 完全一致，全是真实点击）：
    click 机会管理 → click #a-row-O002 → click .a-preview .a-primary

用法：
    python3 measure_v4_detail_contrast.py            # 三件一起跑
"""
import hashlib
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

TARGETS = [
    ('A18_candidate', REPO / 'design_a18_review' / 'A18.html'),
    ('A16_parent', REPO / 'design_a18_review' / 'A16_parent.html'),
    ('A7_reference', REPO / 'design_a18_review' / 'A7_baseline.html'),
]
VIEWPORTS = [('1440x900', 1440, 900), ('1024x768', 1024, 768), ('390x844', 390, 844)]

PROBE = r"""
() => {
  const WCAG = (fg, bg) => {
    const lum = (c) => { const v = c.map(x => { x = x/255; return x <= 0.03928 ? x/12.92 : Math.pow((x+0.055)/1.055, 2.4); });
      return 0.2126*v[0] + 0.7152*v[1] + 0.0722*v[2]; };
    const a = lum(fg), b = lum(bg), hi = Math.max(a,b), lo = Math.min(a,b);
    return (hi + 0.05) / (lo + 0.05);
  };
  const parseRGB = (s) => { const m = (s||'').match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(x => parseFloat(x)); return {rgb:p.slice(0,3), a:p.length>3?p[3]:1}; };
  const effBg = (el) => { let n=el,d=0;
    while (n && d<40) { const c=parseRGB(getComputedStyle(n).backgroundColor);
      if (c && c.a>0.95) return {rgb:c.rgb, src:n.tagName.toLowerCase()+(typeof n.className==='string'&&n.className.trim()?'.'+n.className.trim().split(/\s+/).slice(0,2).join('.'):'')};
      n=n.parentElement; d++; }
    const b=parseRGB(getComputedStyle(document.body).backgroundColor);
    return {rgb:b?b.rgb:[255,255,255], src:'default'}; };
  const visible = (el) => { const cs=getComputedStyle(el);
    if (cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)<0.1) return false;
    const r=el.getBoundingClientRect(); return r.width>0&&r.height>0; };
  const ownText = (el) => { let t=''; for (const n of el.childNodes) if (n.nodeType===3) t+=n.nodeValue;
    return t.replace(/\s+/g,' ').trim(); };
  const R = (el) => { if (!el) return null; const r=el.getBoundingClientRect();
    return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]; };

  const grid = document.querySelector('.a-detail-grid');
  const main = document.querySelector('.a-main');
  const rail = document.querySelector('.a-rail');
  const content = document.querySelector('.a-detail-content');
  const bgOf = (el) => el ? getComputedStyle(el).backgroundColor : null;

  const out = {
    gridBg: bgOf(grid), gridRect: R(grid),
    mainBg: bgOf(main), mainRect: R(main),
    railBg: bgOf(rail), railRect: R(rail),
    contentBg: bgOf(content), contentRect: R(content),
    gridBorderBottom: grid ? getComputedStyle(grid).borderBottomWidth : null,
    mainBorderBottom: main ? getComputedStyle(main).borderBottomWidth : null,
    bodyBg: getComputedStyle(document.body).backgroundColor
  };

  // 栅格内每一个「自身含文本」的可见元素
  const items = [];
  const scope = grid || main || document.body;
  for (const el of scope.querySelectorAll('*')) {
    if (!visible(el)) continue;
    const t = ownText(el);
    if (!t) continue;
    const cs = getComputedStyle(el);
    const fg = parseRGB(cs.color);
    if (!fg || fg.a < 0.5) continue;
    const bg = effBg(el);
    const fs = parseFloat(cs.fontSize)||16, fw = parseInt(cs.fontWeight,10)||400;
    const large = fs>=24 || (fs>=18.66 && fw>=700);
    const need = large ? 3.0 : 4.5;
    const ratio = WCAG(fg.rgb, bg.rgb);
    items.push({sel: el.tagName.toLowerCase()+(typeof el.className==='string'&&el.className.trim()?'.'+el.className.trim().split(/\s+/).slice(0,3).join('.'):''),
      text: t.slice(0,34), fg: fg.rgb, bg: bg.rgb, bgSrc: bg.src, fontSize: fs, fontWeight: fw,
      ratio: Math.round(ratio*100)/100, need, passes: ratio>=need});
  }
  out.textCount = items.length;
  out.belowAA = items.filter(i=>!i.passes).length;
  out.minRatio = items.length ? Math.min(...items.map(i=>i.ratio)) : null;
  out.minRatioPasses = items.length ? items.find(i=>i.ratio===out.minRatio).passes : null;
  out.worst = items.slice().sort((a,b)=>a.ratio-b.ratio).slice(0,10);
  const hist = {};
  for (const i of items) { const k = i.bg.join(',') + ' @ ' + i.bgSrc; hist[k] = (hist[k]||0)+1; }
  out.bgHistogram = hist;
  const histFG = {};
  for (const i of items) { const k = i.fg.join(','); histFG[k] = (histFG[k]||0)+1; }
  out.fgHistogram = histFG;
  return out;
}
"""


def run():
    out = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME)
        for tag, src in TARGETS:
            out[tag] = {'file': str(src), 'sha256': hashlib.sha256(src.read_bytes()).hexdigest(), 'viewports': {}}
            for vname, vw, vh in VIEWPORTS:
                ctx = browser.new_context(viewport={'width': vw, 'height': vh})
                ctx.route('http**', lambda r: r.abort())
                pg = ctx.new_page()
                pg.set_default_timeout(5000)
                err = None
                try:
                    pg.goto(src.resolve().as_uri(), wait_until='load')
                    pg.wait_for_timeout(900)
                    btn = pg.get_by_role('button', name='机会管理', exact=True)
                    try: btn.click(timeout=3000)
                    except Exception: btn.press('Enter')
                    pg.wait_for_timeout(400)
                    pg.locator('#a-row-O002').click(timeout=3000)
                    pg.wait_for_timeout(300)
                    pg.locator('.a-preview .a-primary').click(timeout=3000)
                    pg.wait_for_timeout(500)
                except Exception as e:
                    err = str(e)
                rec = {'entry_error': err}
                try:
                    rec.update(pg.evaluate(PROBE))
                except Exception as e:
                    rec['probe_error'] = str(e)
                out[tag]['viewports'][vname] = rec
                ctx.close()
        browser.close()
    (HERE / 'v4_detail_contrast.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('WROTE', HERE / 'v4_detail_contrast.json')
    return 0


if __name__ == '__main__':
    sys.exit(run())

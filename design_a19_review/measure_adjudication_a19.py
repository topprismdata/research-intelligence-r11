"""A19 裁定用测量仪：同一套仪器量 K(A19) 与 M(A7 参考件)。

为什么要有这个
--------------
§9.6：席位的每一条主张都要用**可证伪的仪器**裁定，不能凭印象。本脚本把上一轮
（A18）账本里出现过的**同款仪器**再跑一遍，两侧同尺 —— 于是「共有特征」与
「候选特有」的区别是**测出来的**，不是判断出来的。

测什么（两侧同尺）
------------------
  1. 1440 列表溢出与页脚是否在视口内（真实性的脚注是否被挤出屏外）
  2. 「重置」按钮在各视口的边框/底色/字重（是否「无边框」「换形态」）
  3. 移动端卡片的字段标签（td 数 vs 带标签数）
  4. 原始字段名是否漏进界面（checked_on 之类）
  5. 名单按钮的焦点环（样式/宽度/颜色/偏移）
  6. 1024 选中行的外框（outline / border）与仅选中底色的区别
  7. 可见文字里的行首/行尾分隔符
  8. 页脚：文本、色值、是否在视口内
  9. 表头 `th` 的前景色与其有效背景的比值
  10. pipeline 卡的标题标签层级与数量（本轮 F3 的作用面）
  11. 1440 列表的行数与首末行可见性

用法
----
    python3 measure_adjudication_a19.py
产物：adjudication_A19.json（本目录）
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
TARGETS = {'K': HERE / 'A19.html',          # 本轮候选
           'M': HERE / 'A7_baseline.html',  # 参考件（每轮同一份）
           'P': HERE / 'A18_parent.html'}  # 父候选（用于 inherited-from-parent 桶）

PROBE = r"""
() => {
  const out = {};
  const vis = (el) => { const cs = getComputedStyle(el);
    if (cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)<0.1) return false;
    const r = el.getBoundingClientRect(); return r.width>0 && r.height>0; };
  const own = (el) => { let t=''; for (const c of el.childNodes) if (c.nodeType===3) t+=c.nodeValue;
    return t.replace(/\s+/g,' ').trim(); };
  const parse = (s) => { const m=(s||'').match(/rgba?\(([^)]+)\)/); if(!m) return null;
    const p=m[1].split(',').map(x=>parseFloat(x)); return {rgb:p.slice(0,3),a:p.length>3?p[3]:1}; };
  const lum = (c) => { const v=c.map(x=>{x=x/255; return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4);});
    return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]; };
  const ratio = (f,b) => { const a=lum(f),c=lum(b),hi=Math.max(a,c),lo=Math.min(a,c);return (hi+0.05)/(lo+0.05); };
  const effBg = (el) => { let n=el,d=0; while(n&&d<40){const c=parse(getComputedStyle(n).backgroundColor);
    if(c&&c.a>0.95) return c.rgb; n=n.parentElement;d++;}
    const b=parse(getComputedStyle(document.body).backgroundColor); return b?b.rgb:[255,255,255]; };

  // --- 1. 溢出与页脚
  out.docOverflow = document.documentElement.scrollHeight - innerHeight;
  out.bodyOverflow = document.body.scrollHeight - innerHeight;
  const f = document.querySelector('.footer');
  if (f) { const r = f.getBoundingClientRect(); const cs = getComputedStyle(f);
    out.footer = {present:true, text:(f.textContent||'').replace(/\s+/g,'').length,
      color: cs.color, fontSize: cs.fontSize, top: Math.round(r.top),
      inViewport: r.bottom <= innerHeight + 1 && r.top >= -1}; }
  else out.footer = {present:false};

  // --- 2. 重置按钮
  const resets = [...document.querySelectorAll('button')].filter(b => (b.innerText||'').trim()==='重置');
  out.reset = resets.map(b => { const cs=getComputedStyle(b); const r=b.getBoundingClientRect();
    return {borderTopWidth: cs.borderTopWidth, borderTopStyle: cs.borderTopStyle,
            borderTopColor: cs.borderTopColor, background: cs.backgroundColor,
            fontWeight: cs.fontWeight, color: cs.color,
            top: Math.round(r.top), width: Math.round(r.width)}; });

  // --- 3. 移动端卡片字段标签
  const tds = [...document.querySelectorAll('td')].filter(vis);
  const labels = [...document.querySelectorAll('td .a-label, .a-card label, .a-label')].filter(vis);
  out.mobile = {tds: tds.length, withLabel: labels.length};

  // --- 4. 原始字段名
  const raw = [];
  const walk = (el) => { const t = (el.innerText||'');
    if (t && /checked_on|[a-z]+_[a-z]+/.test(t) && !/机会|候选|记录|证据|台账|项目|资产/.test(t)) raw.push(t.replace(/\s+/g,' ').slice(0,60));
    for (const c of el.children) walk(c); };
  walk(document.body);
  out.rawTokens = [...new Set(raw)].slice(0, 8);

  // --- 5. 焦点环（在有焦点的按钮上）
  const active = document.activeElement;
  if (active && active !== document.body) { const cs = getComputedStyle(active);
    out.focus = {tag:active.tagName.toLowerCase(), cls:(active.className||'').toString().slice(0,30),
      outlineStyle: cs.outlineStyle, outlineWidth: cs.outlineWidth, outlineColor: cs.outlineColor,
      outlineOffset: cs.outlineOffset}; }

  // --- 6. 1024 选中行
  const sel = document.querySelector('.a-name[aria-pressed="true"]') || document.querySelector('[aria-pressed="true"]');
  if (sel) { const cs=getComputedStyle(sel); const r=sel.getBoundingClientRect();
    out.selected = {outlineStyle: cs.outlineStyle, outlineWidth: cs.outlineWidth,
      borderTopWidth: cs.borderTopWidth, background: cs.backgroundColor,
      color: cs.color, w: Math.round(r.width)}; }

  // --- 7. 分隔符
  const seps = [];
  for (const el of [...document.querySelectorAll('.a-name, .a-preview h2, #a-title')].filter(vis)) {
    const t = (el.innerText||'');
    if (/[·・]\s*$/.test(t)) seps.push({where: (el.className||'').toString().slice(0,24), trailing:true, text:t.slice(-30)});
    if (/^\s*[·・]/.test(t)) seps.push({where: (el.className||'').toString().slice(0,24), trailing:false, text:t.slice(0,30)});
  }
  out.separators = seps;

  // --- 9. 表头色与比值
  const ths = [...document.querySelectorAll('th')].filter(vis);
  out.th = ths.slice(0,3).map(th => { const cs=getComputedStyle(th); const fg=parse(cs.color); const bg=effBg(th);
    return {text: own(th).slice(0,20), fg: fg?fg.rgb:null, bg: bg,
            ratio: fg?Math.round(ratio(fg.rgb,bg)*100)/100:null,
            fontSize: cs.fontSize, fontWeight: cs.fontWeight}; });

  // --- 10. pipeline 卡标题层级
  const cards = [...document.querySelectorAll('.cards .card')];
  out.cards = {n: cards.length,
    titleTags: cards.map(c => { const t=c.querySelector('h1,h2,h3,h4'); return t?t.tagName.toLowerCase():null; }),
    titles: cards.map(c => { const t=c.querySelector('h1,h2,h3,h4'); return t?(t.innerText||'').trim().slice(0,12):''; })};

  // --- 11. 列表行
  const rows = [...document.querySelectorAll('#a-rows tr')];
  const wrap = document.getElementById('a-table-wrap');
  out.list = {rows: rows.length, wrapScrollTop: wrap?wrap.scrollTop:null,
    wrapMaxH: wrap?getComputedStyle(wrap).maxHeight:null,
    firstRow: rows.length?own(rows[0]).slice(0,30):null,
    lastRow: rows.length?own(rows[rows.length-1]).slice(0,30):null};
  return out;
}
"""


def measure(pg, target):
    pg.goto(target.as_uri())
    pg.wait_for_timeout(500)
    out = {}
    for name, route in (('home', 'overview'), ('list', 'opportunities'), ('detail', 'record')):
        try:
            pg.evaluate("(r)=>{go(r);render()}", route)
        except Exception as e:
            out[name] = {'error': str(e).split('\n')[0][:160]}
            continue
        pg.wait_for_timeout(250)
        out[name] = pg.evaluate(PROBE)
    return out


def main():
    res = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        for label, tgt in TARGETS.items():
            for vw, vh in ((1440, 900), (1024, 768), (390, 844)):
                ctx = b.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=1)
                ctx.route('http**', lambda r: r.abort())
                pg = ctx.new_page()
                res[f'{label}@{vw}'] = measure(pg, tgt)
                ctx.close()
        b.close()
    out = HERE / 'adjudication_A19.json'
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print('WROTE', out)
    # 简表：两侧关键项对照
    for view in ('home', 'list', 'detail'):
        print(f'\n  [{view}] @1440')
        for lab in ('K', 'M', 'P'):
            r = res.get(f'{lab}@1440', {}).get(view, {})
            f = r.get('footer') or {}
            th = (r.get('th') or [{}])[0]
            print(f"    {lab}: overflow={r.get('bodyOverflow')} footerInVP={f.get('inViewport')} "
                  f"footerColor={f.get('color')} thFg={th.get('fg')} thRatio={th.get('ratio')} "
                  f"cards={ (r.get('cards') or {}).get('titleTags') }")
    return 0


if __name__ == '__main__':
    sys.exit(main())

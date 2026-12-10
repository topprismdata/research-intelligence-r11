"""F2 规划器：算出「改源色值」的最小编辑集，并在改后的副本上自验违规归零。

为什么不是注入覆盖
------------------
实测：按选择器一刀切覆写（`th{color:…!important}`）只覆盖 359/368，残留 9 个 ——
其中 8 个 `th` 原本是**合规**的（由另一条规则管辖、表背景也不同），被一刀切打到 4.38。
⇒ 正确做法是**改源规则里的色值**，只影响该规则实际管辖的元素。

流程
----
1. 在真机 Chrome 里，对每条目标规则找出「计算色 == 该规则色值」的元素（即该规则实际管辖者），
   收集它们的有效背景。
2. 由 (前景, 背景) 集合算出达标色值：
   - 全部背景偏亮 ⇒ 压暗到最差背景也达标；
   - 存在深色背景 ⇒ 单色不可能同时达标 ⇒ 保留浅底上的深色值 + **追加一条按容器限定的提亮覆盖**。
3. 把编辑写成**源 CSS 改动**，落到 A18.html 的副本上；
4. 加载副本，用**门禁同一把尺**（运行时抽取 MEASURE_FN）复测：违规必须归零。
5. 打印逐条编辑，供 build_a19.py 逐字采用。

只读：本脚本只写 /tmp 下的副本，绝不触碰冻结件。
"""
import hashlib
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO = Path('/Users/guohongbin/Downloads/Research_Intelligence_R11')
SRC = REPO / 'design_a18_review' / 'A18.html'
WORK = Path('/tmp/a19_f2_plan')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

# 门禁的尺子（运行时抽取，保证同尺）
_GATE = (REPO / 'design_a18_review' / 'gate' / 'gate_a18_file_nav.py').read_text(encoding='utf-8')
MEASURE_FN = _GATE.split('MEASURE_FN = r"""')[1].split('"""')[0]

# 目标规则：(选择器, 源文件里的完整规则原文, 旧色值)
RULES = [
    ('.footer', '.footer{font-size:10px;color:#7e92a0;margin-top:14px;display:flex;justify-content:space-between;gap:10px}', '#7e92a0'),
    ('th', 'th{background:#f3f6f8;text-align:left;color:#637a8b;font-size:11px;font-weight:600;white-space:nowrap}', '#637a8b'),
    ('.kpi span', '.kpi span{font-size:11px;color:#657c8b}', '#657c8b'),
    ('.badge.warn', '.badge.warn{background:#fbefda;color:#976319}', '#976319'),
    ('.lcstage small', '.lcstage small{color:#718797}', '#718797'),
]

COLLECT = r"""
({sel, oldRgb}) => {
  const parse=(s)=>{const m=(s||'').match(/rgba?\(([^)]+)\)/); if(!m) return null;
    const p=m[1].split(',').map(x=>parseFloat(x)); return {rgb:p.slice(0,3),a:p.length>3?p[3]:1};};
  const effBg=(el)=>{let n=el,d=0; while(n&&d<40){const c=parse(getComputedStyle(n).backgroundColor);
    if(c&&c.a>0.95) return c.rgb; n=n.parentElement;d++;}
    const b=parse(getComputedStyle(document.body).backgroundColor); return b?b.rgb:[255,255,255];};
  const visible=(el)=>{const cs=getComputedStyle(el);
    if(cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)<0.1) return false;
    const r=el.getBoundingClientRect(); return r.width>0&&r.height>0;};
  const own=(el)=>{let t=''; for(const c of el.childNodes) if(c.nodeType===3) t+=c.nodeValue;
    return t.replace(/\s+/g,' ').trim();};
  const target = oldRgb;
  const bgs = {}; let n=0;
  for (const el of document.querySelectorAll(sel)) {
    if (!visible(el)) continue;
    const cs = getComputedStyle(el);
    const fg = parse(cs.color); if (!fg || fg.a < 0.5) continue;
    if (fg.rgb.join(',') !== target.join(',')) continue;   // 只取「本规则实际管辖」的元素
    const bg = effBg(el); const fs=parseFloat(cs.fontSize)||16, fw=parseInt(cs.fontWeight,10)||400;
    const need=(fs>=24||(fs>=18.66&&fw>=700))?3.0:4.5;
    if (need !== 4.5) continue;                              // 只处理普通文本阈值
    const key = bg.join(',');
    bgs[key] = (bgs[key]||0) + 1; n++;
  }
  return {n, bgs};
}
"""

SOLVE = r"""
({old, bgs}) => {
  const lum=(c)=>{const v=c.map(x=>{x=x/255; return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4);});
    return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2];};
  const ratio=(f,b)=>{const a=lum(f),c=lum(b),hi=Math.max(a,c),lo=Math.min(a,c);return (hi+0.05)/(lo+0.05);};
  const fg = old.map(Number);
  const list = Object.keys(bgs).map(k => k.split(',').map(Number));
  const dark = list.filter(b => lum(b) < 0.35);
  const light = list.filter(b => lum(b) >= 0.35);
  const out = {light_bgs: light, dark_bgs: dark};
  if (light.length) {
    let best = null;
    for (let t=100; t>=0; t--) {
      const c = fg.map(v=>Math.round(v*t/100));
      if (light.every(b => ratio(c,b) >= 4.5)) { best = c; break; }
    }
    out.light_color = best || [0,0,0];
  } else { out.light_color = null; }
  if (dark.length) {
    let best = null;
    for (let t=0; t<=100; t++) {
      const c = fg.map(v=>Math.round(v+(255-v)*t/100));
      if (dark.every(b => ratio(c,b) >= 4.5)) { best = c; break; }
    }
    out.dark_color = best || [255,255,255];
  } else { out.dark_color = null; }
  return out;
}
"""


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    src = SRC.read_text(encoding='utf-8')

    plan = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        ctx = b.new_context(viewport={'width': 1440, 'height': 900})
        ctx.route('http**', lambda r: r.abort())
        pg = ctx.new_page()
        pg.goto(SRC.as_uri())
        pg.wait_for_timeout(400)

        for sel, rule, old in RULES:
            assert src.count(rule) == 1, f'{sel}: 源规则命中 {src.count(rule)} 次（期望 1）'
            bgs = {}
            old_rgb = [int(old[1:][i:i + 2], 16) for i in (0, 2, 4)]
            for mode in ('real', 'demo'):
                pg.evaluate("(m)=>{try{mode=m}catch(e){}}", mode)
                for route in pg.evaluate("() => Object.keys(titleMap)"):
                    try:
                        pg.evaluate("(r)=>{go(r);render()}", route)
                    except Exception:
                        pass
                    pg.wait_for_timeout(30)
                    got = pg.evaluate(COLLECT, {'sel': sel, 'oldRgb': old_rgb})
                    for k, c in got['bgs'].items():
                        bgs[k] = bgs.get(k, 0) + c
            sol = pg.evaluate(SOLVE, {'old': old_rgb, 'bgs': bgs})
            plan.append({'sel': sel, 'rule': rule, 'old': old, 'bgs': bgs, 'sol': sol})
            print(f"  {sel:<16} 管辖元素={sum(bgs.values()):>4}  背景集合={len(bgs)}  "
                  f"浅底新值={sol['light_color']}  深底新值={sol['dark_color']}")
        b.close()

    # ---- 把编辑写成源 CSS 改动，落到副本上 ----
    out = src
    edits = []
    for item in plan:
        sol = item['sol']
        if not sol.get('light_color'):
            continue
        new_hex = '#%02x%02x%02x' % tuple(sol['light_color'])
        if new_hex.lower() == item['old'].lower():
            continue
        new_rule = item['rule'].replace(item['old'], new_hex)
        assert out.count(item['rule']) == 1, item['sel']
        out = out.replace(item['rule'], new_rule, 1)
        edits.append({'sel': item['sel'], 'kind': 'source-color', 'from': item['old'],
                      'to': new_hex, 'rule_from': item['rule'], 'rule_to': new_rule,
                      'bgs': item['bgs'], 'n': sum(item['bgs'].values())})
        # 深色底：追加按容器限定的提亮覆盖
        if sol.get('dark_color'):
            dhex = '#%02x%02x%02x' % tuple(sol['dark_color'])
            sel = item['sel']
            # 把选择器限定到深色容器（.lcstage.current）
            scoped = sel.replace('.lcstage small', '.lcstage.current small')
            if scoped != sel:
                rule = f'{scoped}{{color:{dhex}}}'
                block = ('\n<!-- A19 F2: 深色底容器内的次级文字需提亮 -->\n'
                         f'<style>{rule}</style>\n')
                assert out.count('</head>') == 1
                out = out.replace('</head>', block + '</head>', 1)
                edits.append({'sel': scoped, 'kind': 'scoped-dark-override', 'to': dhex,
                              'rule_to': rule, 'bgs': {'dark': 1}})
                print(f"  → 追加深底覆盖 {rule}")

    test = WORK / 'A19_f2_test.html'
    test.write_text(out, encoding='utf-8')
    print(f'\n  副本写入 {test}  sha256={hashlib.sha256(out.encode()).hexdigest()[:16]}…')

    # ---- 自验：加载副本，用门禁同一把尺复测 ----
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        ctx = b.new_context(viewport={'width': 1440, 'height': 900})
        ctx.route('http**', lambda r: r.abort())
        pg = ctx.new_page()
        pg.goto(test.as_uri())
        pg.wait_for_timeout(400)
        total = 0
        still = []
        for mode in ('real', 'demo'):
            pg.evaluate("(m)=>{try{mode=m}catch(e){}}", mode)
            for route in pg.evaluate("() => Object.keys(titleMap)"):
                try:
                    pg.evaluate("(r)=>{go(r);render()}", route)
                except Exception:
                    pass
                pg.wait_for_timeout(30)
                m = pg.evaluate(MEASURE_FN, False)
                v = m.get('contrastViolationsAll') or 0
                total += v
                if v:
                    still.append({'route': route, 'mode': mode, 'viol': v,
                                  'worst': (m.get('contrastWorst') or [])[:3]})
        b.close()

    print(f'\n  改后剩余违规总数 = {total}   （改前 368）')
    for x in still:
        print(f"    仍违规 {x['route']}/{x['mode']}: {x['viol']}")
        for w in x['worst']:
            print(f"        {w['sel']} {w['text'][:28]!r} fg={w['fg']} bg={w['bg']} "
                  f"ratio={w['ratio']} need={w['need']}")
    Path('/tmp/a19_f2_plan/edits.json').write_text(
        json.dumps({'edits': edits, 'after_total': total, 'still': still},
                   ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n  编辑集已存 /tmp/a19_f2_plan/edits.json')
    return 0 if total == 0 else 2


if __name__ == '__main__':
    sys.exit(main())

"""A19 范围裁剪探针（F1 / F2 / F3）—— 只读，不改任何冻结件。

用途
----
为「A19 要不要修 F1 / F2 / F3、怎么修」提供**实测证据**，供所有者裁剪范围。
本脚本**不产出候选**，只产证据。

纪律（承自 `roi-design-a-candidate-round`）
-----------------------------------------
* §1 缺陷必须在 DOM 里量（rect / computed style / 原始码点），**绝不看截图**。
* §2 参考件伪证：**同一把尺**量候选与参考。本探针的对比度尺
  **运行时从 `design_a18_review/gate/gate_a18_file_nav.py` 的源码里抽取**
  （该文件里 MEASURE_FN 这个 raw string 的原文），不重写、不近似 ——
  ⇒ 门禁的 368/120 与本探针的数字**同尺可比**。
* §3 反事实先行：修法先在活页面注入，量完再决定是否落盘。
* §9.3 像素恒等是「候选就是批准的那个东西」的证明：注入前后**逐像素**比。

只读保证
--------
本脚本**只读**目标 HTML：所有改动都是**页面内的 DOM/样式注入**，随浏览器会话结束消失。
不写目标文件、不改任何冻结件。

用法
----
    python3 scope_probe.py [目标文件] [标签]
默认目标 = design_a18_review/A18.html
产物（本目录）：
    scope_<标签>.json      机器可读证据
    shots/<标签>/*.png     反事实前后截图
"""
import hashlib
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
_argv = sys.argv[1:]
TARGET = Path(_argv[0]).expanduser().resolve() if _argv else REPO / 'design_a18_review' / 'A18.html'
TAG = _argv[1] if len(_argv) > 1 else TARGET.stem
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SHOTS = HERE / 'shots' / TAG

# --------------------------------------------------------------------------
# 尺子只写一次：运行时抽取门禁的 MEASURE_FN 原文
# --------------------------------------------------------------------------
_GATE = (REPO / 'design_a18_review' / 'gate' / 'gate_a18_file_nav.py').read_text(encoding='utf-8')
try:
    MEASURE_FN = _GATE.split('MEASURE_FN = r"""')[1].split('"""')[0]
except IndexError:
    raise SystemExit('FAIL: 无法从门禁源码抽取 MEASURE_FN —— 尺子必须与门禁同源')

VIEWPORTS = [('1440x900', 1440, 900), ('390x844', 390, 844)]

# --------------------------------------------------------------------------
# F1：崩溃复现 + UI 可达性穷举 + 合法入口对照
# --------------------------------------------------------------------------
F1_PROBE = r"""
() => {
  const out = {crash: null, legal: null, goCalls: [], knowledgeIdSeen: []};
  const KEYS = Object.keys(window);
  const g = window.go, ok = window.openKnowledge;
  window.go = function(r){
    try { out.goCalls.push({route: r, knowledgeId: (typeof knowledgeId!=='undefined')?knowledgeId:null}); }
    catch(e) {}
    return g.apply(this, arguments);
  };
  try {
    if (typeof knowledgeId !== 'undefined') { knowledgeId = null; }
    window.go('knowledge-record');
    out.crash = {threw: false};
  } catch (e) {
    out.crash = {threw: true, message: String(e && e.message || e),
                 stack: String(e && e.stack || '').split('\n').slice(0,4).map(s=>s.trim())};
  }
  // 合法入口：openKnowledge 先赋值再跳转
  try {
    if (typeof ok === 'function') {
      // 从 DOM 的 onclick 里取一个真实 id —— R11K 是顶层 const，不挂 window
      let first = null;
      for (const el of document.querySelectorAll('[onclick]')) {
        const m = (el.getAttribute('onclick')||'').match(/openKnowledge\('([^']+)'\)/);
        if (m) { first = m[1]; break; }
      }
      ok(first);
      out.legal = {id: first, threw: false, knowledgeIdAfter: (typeof knowledgeId!=='undefined')?knowledgeId:null};
    } else { out.legal = {threw: false, note: 'openKnowledge 不在全局'}; }
  } catch (e) {
    out.legal = {threw: true, message: String(e && e.message || e)};
  }
  return out;
}
"""

# UI 可达性：遍历所有路由 × 模式 × 全部可点击元素，记录每一次 go() 调用
F1_REACH = r"""
() => {
  const calls = [];
  const g = window.go;
  window.go = function(r){
    try { calls.push({route: r, knowledgeId: (typeof knowledgeId!=='undefined')?knowledgeId:null}); }
    catch(e) {}
    return g.apply(this, arguments);
  };
  const routes = (typeof titleMap !== 'undefined') ? Object.keys(titleMap) : [];
  const modes = (typeof mode !== 'undefined' && typeof setMode === 'function') ? null : null;
  let clicked = 0, threw = 0;
  const targets = [];
  for (const r of routes) {
    try { window.go(r); } catch(e) { threw++; continue; }
    for (const el of document.querySelectorAll('[onclick],button,a[href],[role="button"]')) {
      const h = el.getAttribute('onclick') || '';
      const txt = (el.innerText||'').trim().slice(0,20);
      targets.push({route: r, tag: el.tagName.toLowerCase(), onclick: h.slice(0,120), text: txt});
    }
  }
  const krHandlers = targets.filter(t => /knowledge-record|openKnowledge/.test(t.onclick));
  const krTargets = targets.filter(t => /knowledge-record/.test(t.onclick));
  const okHandlers = targets.filter(t => /openKnowledge/.test(t.onclick));
  return {routes: routes.length, clickables: targets.length, calls, threw,
          krHandlers: krHandlers.slice(0, 40),
          kr_handler_count: krHandlers.length,
          kr_direct_go_count: krTargets.length,
          openKnowledge_handler_count: okHandlers.length,
          go_calls_with_kr_and_null_knowledgeId:
            calls.filter(c => c.route === 'knowledge-record' && c.knowledgeId == null).length};
}
"""

# --------------------------------------------------------------------------
# F3：标题序列 + 两种修法的反事实（ARIA 覆盖 vs 换标签）
# --------------------------------------------------------------------------
F3_PROBE = r"""
() => {
  const vis = (el) => { const cs = getComputedStyle(el);
    if (cs.display==='none'||cs.visibility==='hidden') return false;
    const r = el.getBoundingClientRect(); return r.width>0 && r.height>0; };
  const styleOf = (el) => { const cs = getComputedStyle(el);
    return {tag: el.tagName.toLowerCase(), fontSize: cs.fontSize, fontWeight: cs.fontWeight,
            color: cs.color, lineHeight: cs.lineHeight, margin: cs.margin,
            role: el.getAttribute('role'), ariaLevel: el.getAttribute('aria-level')}; };
  const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(vis);
  const seq = hs.map(h => ({lvl:+h.tagName[1], t:(h.innerText||'').trim().replace(/\s+/g,' ').slice(0,30)}));
  const jumps = [];
  for (let i=1;i<seq.length;i++) if (seq[i].lvl - seq[i-1].lvl > 1)
    jumps.push(`${seq[i-1].lvl}->${seq[i].lvl} "${seq[i].t}"`);
  const h3s = hs.filter(h => h.tagName === 'H3');
  // 同级 h2 的参照计算样式（若页面内存在）
  const h2s = hs.filter(h => h.tagName === 'H2');
  return {
    seq, jumps,
    h3s: h3s.map(styleOf),
    h2_ref: h2s.length ? styleOf(h2s[0]) : null,
    h3_count: h3s.length,
    h3_texts: h3s.map(h => (h.innerText||'').trim().slice(0,20)),
  };
}
"""

F3_ARIA = r"""
() => {
  let n = 0;
  for (const h of document.querySelectorAll('h3')) {
    if (h.getAttribute('role') === 'heading' && h.getAttribute('aria-level') === '2') continue;
    h.setAttribute('role','heading'); h.setAttribute('aria-level','2'); n++;
  }
  return n;
}
"""

F3_TAGSWAP = r"""
() => {
  let n = 0;
  for (const h of document.querySelectorAll('h3')) {
    const nh = document.createElement('h2');
    nh.innerHTML = h.innerHTML;
    for (const a of h.attributes) nh.setAttribute(a.name, a.value);
    h.replaceWith(nh); n++;
  }
  return n;
}
"""

# --------------------------------------------------------------------------
# F2：违规类 → 定位产出该前景色的 CSS 规则 → 反事实改色
# --------------------------------------------------------------------------
F2_RULES = r"""
() => {
  const parse = (s) => { const m=(s||'').match(/rgba?\(([^)]+)\)/); if(!m) return null;
    const p=m[1].split(',').map(x=>parseFloat(x)); return {rgb:p.slice(0,3), a:p.length>3?p[3]:1}; };
  const want = new Set((typeof WANTED !== 'undefined') ? Object.keys(WANTED) : []);
  const out = {};
  const walk = (rules) => {
    for (const r of rules) {
      if (r.cssRules && r.cssRules.length) { try { walk(r.cssRules); } catch(e) {} continue; }
      const c = r.style && r.style.color ? parse(r.style.color) : null;
      if (!c) continue;
      const key = c.rgb.join(',');
      if (!want.has(key)) continue;
      (out[key] = out[key] || []).push({selector: r.selectorText, color: r.style.color});
    }
  };
  for (const sh of document.styleSheets) { try { walk(sh.cssRules); } catch(e) {} }
  return out;
}
"""

F2_FIXPLAN = r"""
() => {
  const parse = (s) => { const m=(s||'').match(/rgba?\(([^)]+)\)/); if(!m) return null;
    const p=m[1].split(',').map(x=>parseFloat(x)); return {rgb:p.slice(0,3), a:p.length>3?p[3]:1}; };
  const lum = (c) => { const v = c.map(x => { x=x/255; return x<=0.03928 ? x/12.92 : Math.pow((x+0.055)/1.055,2.4); });
    return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]; };
  const ratio = (f,b) => { const a=lum(f), c=lum(b), hi=Math.max(a,c), lo=Math.min(a,c); return (hi+0.05)/(lo+0.05); };
  // 把 fg 沿灰度方向压暗到刚好达标（保持色相：按比例缩放）
  const darkenTo = (fg, bg, need) => {
    for (let k = 100; k >= 0; k--) {
      const t = k/100;
      const c = fg.map(x => Math.round(x*t));
      if (ratio(c, bg) >= need) return c;
    }
    return [0,0,0];
  };
  const bgs = (typeof WANTED_BGS !== 'undefined') ? WANTED_BGS : {};
  const out = [];
  for (const key of Object.keys(WANTED)) {
    const fg = key.split(',').map(Number);
    const bgList = bgs[key] || [[255,255,255]];
    let best = null;
    for (const bg of bgList) {
      const c = darkenTo(fg, bg, 4.5);
      // 取在所有背景中最深的那个（保证都达标）
      if (!best) best = c;
      else best = best.map((v,i) => Math.min(v, c[i]));
    }
    out.push({from: key, to: best.map(v=>v.toString(16).padStart(2,'0')).join(''),
              css: 'rgb(' + best.join(',') + ')'});
  }
  return out;
}
"""

F2_APPLY = r"""
() => {
  const plan = (typeof FIXPLAN !== 'undefined') ? FIXPLAN : [];
  const rules = (typeof RULEMAP !== 'undefined') ? RULEMAP : {};
  let css = '';
  for (const p of plan) {
    const sels = (rules[p.from] || []).map(r => r.selector).filter(Boolean);
    for (const s of sels) css += s + '{color:' + p.css + ' !important;}';
  }
  let el = document.getElementById('__f2_fix__');
  if (!el) { el = document.createElement('style'); el.id='__f2_fix__'; document.head.appendChild(el); }
  el.textContent = css;
  return css.length;
}
"""


def px_diff(p1: Path, p2: Path):
    from PIL import Image, ImageChops
    a = Image.open(p1).convert('RGB')
    b = Image.open(p2).convert('RGB')
    if a.size != b.size:
        return {'size_mismatch': [a.size, b.size], 'diff_px': None, 'total_px': None}
    diff = ImageChops.difference(a, b).convert('L')
    n = sum(1 for p in diff.getdata() if p > 0)
    return {'size': a.size, 'diff_px': n, 'total_px': a.size[0] * a.size[1],
            'pct': round(100.0 * n / (a.size[0] * a.size[1]), 4)}


def main() -> int:
    SHOTS.mkdir(parents=True, exist_ok=True)
    res = {'target': str(TARGET), 'target_sha256': hashlib.sha256(TARGET.read_bytes()).hexdigest(),
           'ruler_source': 'design_a18_review/gate/gate_a18_file_nav.py :: MEASURE_FN',
           'viewports': {}}

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=['--allow-file-access-from-files'])
        for vpname, vw, vh in VIEWPORTS:
            ctx = browser.new_context(viewport={'width': vw, 'height': vh})
            ctx.route('http**', lambda route: route.abort())
            pg = ctx.new_page()
            pg.goto(TARGET.as_uri())
            pg.wait_for_timeout(400)
            vp = {}

            # ---------- F1 ----------
            pg.evaluate("() => { if (typeof mode!=='undefined') { try { mode='real'; } catch(e){} } }")
            f1 = pg.evaluate(F1_PROBE)
            f1['ui_reach'] = pg.evaluate(F1_REACH)
            vp['F1'] = f1

            # ---------- 逐路由测量（同一把尺） ----------
            per_route = []
            for mode in ('real', 'demo'):
                pg.evaluate("(m) => { try { mode = m; } catch(e){} }", mode)
                for route in pg.evaluate("() => Object.keys(titleMap)"):
                    err = None
                    try:
                        pg.evaluate("(r) => { go(r); render(); }", route)
                    except Exception as e:
                        err = str(e).split('\n')[0]
                    pg.wait_for_timeout(60)
                    m = pg.evaluate(MEASURE_FN, True)
                    per_route.append({
                        'route': route, 'mode': mode, 'error': err,
                        'headings': m.get('headings'), 'headingJumps': m.get('headingJumps'),
                        'contrastChecked': m.get('contrastChecked'),
                        'contrastViolationsAll': m.get('contrastViolationsAll'),
                        'contrastViolations': m.get('contrastViolations'),
                        'contrastWorst': (m.get('contrastWorst') or [])[:6],
                        'viol_classes': sorted({
                            '|'.join(str(x) for x in it['fg']) + '>' + '|'.join(str(x) for x in it['bg'])
                            for it in (m.get('contrastAll') or []) if it.get('passes') is False}),
                    })
            vp['per_route'] = per_route

            # ---------- F3：两条受影响路由 ----------
            f3 = {}
            for route in ('pipeline', 'perfpipe'):
                pg.evaluate("(m) => { try { mode = m; } catch(e){} }", 'real')
                try:
                    pg.evaluate("(r) => { go(r); render(); }", route)
                except Exception as e:
                    f3[route] = {'error': str(e).split('\n')[0]}
                    continue
                pg.wait_for_timeout(120)
                info = pg.evaluate(F3_PROBE)
                base = SHOTS / f'{vpname}_{route}_F3_base.png'
                pg.screenshot(path=str(base))
                # 反事实 A：只加 ARIA 覆盖（不改标签）
                n_aria = pg.evaluate(F3_ARIA)
                pg.wait_for_timeout(60)
                aria_shot = SHOTS / f'{vpname}_{route}_F3_aria.png'
                pg.screenshot(path=str(aria_shot))
                after_aria = pg.evaluate(MEASURE_FN, False)
                # 反事实 B：换标签 h3 -> h2
                pg.reload(); pg.wait_for_timeout(300)
                pg.evaluate("(r) => { go(r); render(); }", route)
                pg.wait_for_timeout(120)
                n_tag = pg.evaluate(F3_TAGSWAP)
                pg.wait_for_timeout(60)
                tag_shot = SHOTS / f'{vpname}_{route}_F3_tagswap.png'
                pg.screenshot(path=str(tag_shot))
                after_tag = pg.evaluate(MEASURE_FN, False)
                info['counterfactual'] = {
                    'aria_only': {'patched': n_aria,
                                  'px': px_diff(base, aria_shot),
                                  'headingJumps_after': after_aria.get('headingJumps')},
                    'tag_swap': {'patched': n_tag,
                                 'px': px_diff(base, tag_shot),
                                 'headingJumps_after': after_tag.get('headingJumps')},
                }
                f3[route] = info
            vp['F3'] = f3

            # ---------- F2：违规类 + 规则定位 + 反事实改色 ----------
            # 汇总全路由的违规类（前景色 -> 背景色集合）
            want = {}
            for row in per_route:
                for cls in (row.get('viol_classes') or []):
                    fgs, bgs = cls.split('>')
                    k = fgs.replace('|', ',')
                    want.setdefault(k, set()).add(tuple(int(x) for x in bgs.split('|')))
            want = {k: sorted(v) for k, v in want.items()}
            pg.evaluate("(w) => { window.WANTED = w; }", want)
            rulemap = pg.evaluate(F2_RULES)
            pg.evaluate("(b) => { window.WANTED_BGS = b; }", want)
            plan = pg.evaluate(F2_FIXPLAN)
            vp['F2'] = {'wanted_fg_classes': want, 'rule_map': rulemap, 'fix_plan': plan}

            # ---------- F2 反事实自证：注入改色后违规必须归零 ----------
            pg.evaluate("(p) => { window.FIXPLAN = p; }", plan)
            pg.evaluate("(r) => { window.RULEMAP = r; }", rulemap)
            n_css = pg.evaluate(F2_APPLY)
            pg.wait_for_timeout(120)
            after = []
            for mode in ('real', 'demo'):
                pg.evaluate("(m) => { try { mode = m; } catch(e){} }", mode)
                for route in pg.evaluate("() => Object.keys(titleMap)"):
                    try:
                        pg.evaluate("(r) => { go(r); render(); }", route)
                    except Exception:
                        pass
                    pg.wait_for_timeout(40)
                    m = pg.evaluate(MEASURE_FN, False)
                    after.append({'route': route, 'mode': mode,
                                  'viol': m.get('contrastViolationsAll'),
                                  'jumps': m.get('headingJumps')})
            vp['F2']['applied_css_len'] = n_css
            vp['F2']['after_total_violations'] = sum(x['viol'] or 0 for x in after)
            vp['F2']['after_still_violating'] = [x for x in after if (x['viol'] or 0) > 0]
            vp['F2']['after_total_jumps'] = sum(len(x['jumps'] or []) for x in after)

            # ---------- F1 决定性点击测试：逐个点 openKnowledge 按钮 ----------
            pg.reload(); pg.wait_for_timeout(300)
            pg.evaluate("() => { window.__goCalls = []; const g = window.go;"
                        "window.go = function(r){ try{ window.__goCalls.push({route:r,"
                        "knowledgeId:(typeof knowledgeId!=='undefined')?knowledgeId:null}); }catch(e){}"
                        "return g.apply(this,arguments); }; }")
            click_res = {'clicked': 0, 'errors': [], 'kr_calls': []}
            for route in ('assets', 'history'):
                pg.evaluate("(r) => { go(r); render(); }", route)
                pg.wait_for_timeout(150)
                btns = pg.query_selector_all("[onclick*='openKnowledge']")
                for b in btns:
                    try:
                        b.click(timeout=2500)
                        pg.wait_for_timeout(90)
                        click_res['clicked'] += 1
                    except Exception as e:
                        click_res['errors'].append(str(e).split('\n')[0][:120])
            click_res['kr_calls'] = pg.evaluate("() => window.__goCalls.filter(c=>c.route==='knowledge-record')")
            click_res['kr_calls_with_null_id'] = [c for c in click_res['kr_calls'] if c['knowledgeId'] is None]
            vp['F1']['click_test'] = click_res

            ctx.close()
            res['viewports'][vpname] = vp
        browser.close()

    res['viewports'] = res.get('viewports', {})
    out = HERE / f'scope_{TAG}.json'
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print('WROTE', out)
    return 0


if __name__ == '__main__':
    sys.exit(main())

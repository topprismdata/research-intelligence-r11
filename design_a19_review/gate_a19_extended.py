#!/usr/bin/env python3
"""A19 冻结候选的**扩展浏览器门禁** —— 补 `design_a19_review/Review.md` §14.3 携带的六项未测维度。

为什么有这份脚本
----------------
A19 冻结包内已有 `gate_a19_file_nav.py`（真机 `file://` 导航门禁 + 全路由对比度/可访问性审计），
但**归档产物 `gate_A19_*.json` 从未生成** —— 该脚本在本包内只作为**可复现工具**存在，
A19 侧的 `file://` 证据实际来自 A18 冻结包的门禁（§9 已如实标注该限制）。
⇒ 本脚本一次性把 §8 / §14.3 列出的**六项未测维度**补齐，并对 A19 候选本身跑一遍 `file://` 导航门禁。

八个维度
--------
| 编号 | 维度 | 性质 |
|---|---|---|
| D1 | 跨浏览器：**Chromium / Edge / Firefox / WebKit 四引擎** × 1440×900 + 390×844 × 全路由 × demo/real | **闸门**（WCAG AA + 路由可达） |
| D2 | axe-core 4.14.1（WCAG 2.1 A/AA 规则集）逐路由逐模式 | **闸门**（第三方规则集） |
| D3 | Tab 序逐元素录制：实际 Tab 序列 vs DOM 可聚焦序 | **闸门**（无跳序、无陷阱、焦点可见） |
| D4 | 打印样式（`@media print`） | **闸门**（无横向溢出、内容不被裁切） |
| D5 | `prefers-reduced-motion: reduce` | **闸门**（动效时长归零） |
| D6 | `prefers-color-scheme: dark` | **记录项**（暗色非 WCAG 要求 ⇒ 记录事实，不判通过与否） |
| D7 | 高缩放 / 回流（320 CSS px 宽 ＝ 1280 宽下的 400%） | **闸门**（WCAG 1.4.10 Reflow） |
| D8 | 触控（`has_touch` 上下文，tap 导航 + 触点尺寸） | **闸门**（功能）＋尺寸**记录** |

同一把尺
--------
对比度、标题层级、可访问性等**全部复用** `gate_a19_file_nav.py` 的 `MEASURE_FN`
（`import` 进来，不复制、不改写）⇒ D1 的结论与 A18 冻结包的门禁**同尺**。

引擎口径（**别把 Edge 当成第三个引擎家族**）
-------------------------------------------
| 引擎 | 引擎家族 | 说明 |
|---|---|---|
| Chromium | **Blink** | 系统 Google Chrome |
| Edge | **Blink**（与 Chromium **同家族**） | 真实 **Edge 分发版** ⇒ 测的是**浏览器分发版的差异**（默认设置/集成/UA），**不是**新的引擎家族 |
| Firefox | **Gecko** | 本机 macOS 27 上不可用（见 §16.3）⇒ 记 `NOT_COVERED` |
| WebKit | **WebKit** | Playwright 的 WebKit 构建（**≠ Safari 应用本身**） |

⇒ **跨引擎家族覆盖仍是 2 个（Blink + WebKit）**；Gecko 缺口**没有**被 Edge 腿填上
（Edge 只是 Blink 的另一个分发版）—— 这是 §16.1 的口径，勿读成「跨浏览器已全覆盖」。

非空洞性（每个闸门维度都有对应负控制）
------------------------------------
注入缺陷 ⇒ 对应探针**必须报错**；否则该维度判 FAIL（而不是默默记 PASS）。
控制项见 `controls` 字段。

只读纪律
--------
不修改目标文件任何字节；不注入任何样式到**测量对象**；负控制的注入只在**探针内部即时撤销**
（与 `gate_a19_file_nav.py` 同纪律）。

用法
----
    python3 gate_a19_extended.py [目标.html] [产物目录] [标签]

产物
----
    <产物目录>/gate_<标签>_extended.json     机器可读结果
    <产物目录>/shots/<标签>/*.png            证据截图
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_argv = list(sys.argv[1:])
VERIFY = '--verify' in _argv
_pos = [a for a in _argv if not a.startswith('--')]

TARGET = Path(_pos[0]).expanduser().resolve() if _pos else HERE / 'A19.html'
OUTDIR = Path(_pos[1]).expanduser().resolve() if len(_pos) > 1 else HERE
TAG = _pos[2] if len(_pos) > 2 else 'A19'

# ---- harness（同尺）：导入 `gate_a19_file_nav.py`，不改写其任何常量 ------------------
HARNESS_DIR = Path(os.environ.get('A19_GATE_DIR', str(HERE)))
sys.path.insert(0, str(HARNESS_DIR))
_sys_argv, sys.argv = sys.argv, [sys.argv[0]]          # 隔离：不让 harness 吃我的参数
try:
    import gate_a19_file_nav as G                         # noqa: E402
finally:
    sys.argv = _sys_argv
MEASURE_FN = G.MEASURE_FN
MUTATION_CONTROL_PROBE = G.MUTATION_CONTROL_PROBE

from playwright.sync_api import sync_playwright            # noqa: E402

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
AXE_PATH = Path(os.environ.get('AXE_PATH', str(HERE / 'vendor' / 'axe.min.js')))
EDGE_ENV = 'A19_EDGE_PATH'
# Edge 候选路径（**不写进产物**：产物只留引擎名与判定，避免机器相关路径入档）
EDGE_CANDIDATES = [
    os.environ.get(EDGE_ENV, ''),
    str(Path.home() / 'Applications' / 'Microsoft Edge.app' / 'Contents' / 'MacOS' / 'Microsoft Edge'),
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
]
VIEWPORTS = [('1440x900', 1440, 900), ('390x844', 390, 844)]
WCAG_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']

# ---------------------------------------------------------------------------
# 探针
# ---------------------------------------------------------------------------

# 可聚焦元素描述（DOM 序）
TAB_ORDER_PROBE = r"""
() => {
  const visible = (el) => { const cs = getComputedStyle(el);
    if (cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)<0.1) return false;
    const r = el.getBoundingClientRect(); return r.width>0 && r.height>0; };
  const desc = (el) => { const r = el.getBoundingClientRect();
    return {tag: el.tagName.toLowerCase(), id: el.id||'',
            cls: (typeof el.className==='string'?el.className:'').trim().split(/\s+/).slice(0,3).join('.'),
            text: (el.innerText||el.textContent||'').replace(/\s+/g,' ').trim().slice(0,30),
            tabindex: el.getAttribute('tabindex'),
            w: Math.round(r.width), h: Math.round(r.height)}; };
  const sel = 'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
  const all = [...document.querySelectorAll(sel)].filter(visible);
  return {domOrder: all.map(desc), count: all.length,
          positiveTabindex: all.filter(e => { const t = e.getAttribute('tabindex'); return t && parseInt(t,10) > 0; }).map(desc)};
}
"""

# 当前焦点元素 + 焦点可见性
FOCUS_STATE_PROBE = r"""
() => {
  const el = document.activeElement;
  if (!el || el === document.body) return {body: true};
  const cs = getComputedStyle(el);
  const r = el.getBoundingClientRect();
  const outlineVisible = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0;
  const shadow = cs.boxShadow && cs.boxShadow !== 'none';
  return {body: false, tag: el.tagName.toLowerCase(), id: el.id||'',
          cls: (typeof el.className==='string'?el.className:'').trim().split(/\s+/).slice(0,3).join('.'),
          text: (el.innerText||el.textContent||'').replace(/\s+/g,' ').trim().slice(0,30),
          tabindex: el.getAttribute('tabindex'),
          outlineStyle: cs.outlineStyle, outlineWidth: cs.outlineWidth, outlineColor: cs.outlineColor,
          boxShadow: (cs.boxShadow||'').slice(0,90),
          focusIndicatorVisible: !!(outlineVisible || shadow),
          w: Math.round(r.width), h: Math.round(r.height),
          inViewport: r.top >= -1 && r.left >= -1 && r.bottom <= window.innerHeight + 1 && r.right <= window.innerWidth + 1};
}
"""

# 打印 / 回流：横向溢出与内容裁切
OVERFLOW_PROBE = r"""
() => {
  const de = document.documentElement;
  const vw = de.clientWidth, sw = de.scrollWidth;
  const offenders = [];
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (cs.display==='none'||cs.visibility==='hidden') continue;
    if (cs.position==='fixed') continue;
    const r = el.getBoundingClientRect();
    if (r.width===0 && r.height===0) continue;
    if (r.right > vw + 1 || r.left < -1) {
      offenders.push({tag: el.tagName.toLowerCase(), id: el.id||'',
        cls: (typeof el.className==='string'?el.className:'').trim().split(/\s+/).slice(0,3).join('.'),
        left: Math.round(r.left), right: Math.round(r.right), w: Math.round(r.width)});
    }
  }
  const root = document.getElementById('app') || document.body;
  return {clientWidth: vw, scrollWidth: sw,
          horizontalScroll: sw > vw + 1,
          overflowOffenders: offenders.slice(0, 12),
          overflowOffenderCount: offenders.length,
          textLen: (root.innerText||'').replace(/\s+/g,'').length};
}
"""

# 动效探针（reduced-motion）
MOTION_PROBE = r"""
() => {
  const anim = [];
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    const td = cs.transitionDuration || '', ad = cs.animationDuration || '';
    const nonZero = s => s.split(',').some(x => parseFloat(x) > 0);
    if (nonZero(td) || nonZero(ad)) {
      anim.push({tag: el.tagName.toLowerCase(), id: el.id||'',
        cls: (typeof el.className==='string'?el.className:'').trim().split(/\s+/).slice(0,3).join('.'),
        transitionDuration: td, animationDuration: ad,
        animationIterationCount: cs.animationIterationCount});
    }
  }
  const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
  return {reduceMatches: mq.matches, animatedElements: anim.slice(0, 20), animatedCount: anim.length};
}
"""

# 暗色探针
DARK_PROBE = r"""
() => {
  const de = document.documentElement, body = document.body;
  const parse = (s) => { const m = (s||'').match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(x=>parseFloat(x)); return {rgb: p.slice(0,3), a: p.length>3?p[3]:1}; };
  const lum = (c) => { const v = c.map(x => { x=x/255; return x<=0.03928 ? x/12.92 : Math.pow((x+0.055)/1.055,2.4); });
    return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]; };
  const bg = parse(getComputedStyle(body).backgroundColor);
  const mq = window.matchMedia('(prefers-color-scheme: dark)');
  return {darkMatches: mq.matches,
          bodyBg: bg ? bg.rgb : null,
          bodyBgLuminance: bg ? Math.round(lum(bg.rgb)*1000)/1000 : null,
          htmlColorScheme: getComputedStyle(de).colorScheme || '',
          supportsDark: !!(css => css) && Array.from(document.styleSheets).some(ss => { try {
            return Array.from(ss.cssRules||[]).some(r => r.media && String(r.media.mediaText).includes('prefers-color-scheme')); } catch(e) { return false; } }),
          textLen: (document.getElementById('app')||document.body).innerText.replace(/\s+/g,'').length};
}
"""

# axe 注入自证：确认 axe 真的加载了且能跑
AXE_READY_PROBE = r"""() => (typeof axe !== 'undefined' && typeof axe.run === 'function')"""


# ---------------------------------------------------------------------------
# 工具
# ---------------------------------------------------------------------------
def _rel(p):
    """归档产物里**不写绝对路径**（机器相关 ⇒ 不可跨机复算）⇒ 一律相对本脚本所在目录。"""
    try:
        return str(Path(p).resolve().relative_to(HERE))
    except Exception:                                              # noqa: BLE001
        return Path(p).name


class _EngineMissing(RuntimeError):
    """引擎**不存在**（而非启动失败）—— 归类必须**逐字节稳定**且**不含机器路径**。

    与「启动失败」分开：前者是**环境缺口**（可换机器/装浏览器补上），
    后者是构建或平台级不兼容（如本机 macOS 拒绝 Playwright Firefox 包内的
    `plugin-container.app`）⇒ 两者的含义不同，归类也不同。
    """


def _launch_edge(p):
    """Edge（真实 Edge 构建，Chromium 家族）—— 走 `executable_path`。

    为什么不用 `channel='msedge'`：Playwright 的 channel 只在**系统标准路径**
    （`/Applications/Microsoft Edge.app`）下查找；本机 Edge 装在 `~/Applications`
    ⇒ channel 必然失败。故直接给可执行文件路径。
    """
    for c in EDGE_CANDIDATES:
        if c and Path(c).is_file():
            return p.chromium.launch(executable_path=c)
    raise _EngineMissing('browser failed to start: Microsoft Edge executable not found '
                         '(searched: $A19_EDGE_PATH, ~/Applications, /Applications)')


def _launch(launch):
    """启动浏览器；启动不了 ⇒ 返回 (None, **稳定归类**的原因) ⇒ 该引擎记 NOT_COVERED。

    原因必须**逐字节稳定**：原始 Playwright 报错里带临时 profile 路径与 pid，
    每次运行都不同 ⇒ 直接归档会让产物无法逐字节复算。故只留稳定的归类与首行。
    """
    try:
        return launch(), None
    except _EngineMissing as e:
        return None, str(e)
    except Exception as e:                                        # noqa: BLE001
        raw = str(e)
        first = raw.split('\n')[0][:300]
        if 'Could not find profile folder' in raw:
            cls = 'browser failed to start: headless profile creation failed ("Could not find profile folder")'
        elif "Executable doesn't exist" in raw:
            cls = "browser failed to start: executable doesn't exist"
        elif 'Failed to launch the browser process' in raw:
            cls = 'browser failed to start: process launch failed'
        else:
            cls = first
        return None, '%s | %s' % (cls, first)


def _verdict(out, allow_recorded=False):
    """维度判定：**只看已覆盖的引擎**；未覆盖的引擎单列，不混进「页面缺陷」。"""
    covered = {k: v for k, v in out.items()
               if isinstance(v, dict) and v.get('verdict') in ('PASS', 'FAIL', 'RECORDED')}
    out['not_covered'] = sorted(k for k, v in out.items()
                                if isinstance(v, dict) and v.get('verdict') == 'NOT_COVERED')
    if not covered:
        return 'NOT_COVERED'
    vs = [v['verdict'] for v in covered.values()]
    if allow_recorded:
        return 'PASS' if all(v in ('PASS', 'RECORDED') for v in vs) else 'FAIL'
    return 'PASS' if all(v == 'PASS' for v in vs) else 'FAIL'


def _tab_capability(ctx):
    """**键盘 Tab 在该引擎是否可用** —— 最小页面控制（不含任何候选内容）。

    实测：Playwright 的 WebKit 构建在本环境下键盘 Tab **完全不可用**
    （3 个可聚焦元素的最小页面，连续 4 次 Tab 全部落在 body）
    ⇒ 该引擎的 Tab 序录制**不可得**，属**环境缺口**，不构成对候选的缺陷判定
    （Playwright-WebKit ≠ Safari 应用本身）。
    """
    pg = ctx.new_page()
    try:
        pg.set_content('<button id="__t_a">AAA</button><button id="__t_b">BBB</button>'
                        '<button id="__t_c">CCC</button>')
        pg.wait_for_timeout(150)
        pg.evaluate("() => document.getElementById('__t_a').focus()")
        seq = []
        for _ in range(4):
            pg.keyboard.press('Tab')
            pg.wait_for_timeout(60)
            seq.append(pg.evaluate("() => { const e=document.activeElement; "
                                   "return (e && e.id) ? e.id : 'BODY'; }"))
    finally:
        pg.close()
    ok = (len(seq) == 4 and seq[0] == '__t_b')
    return ok, {'tab_capability_probe_page': 'minimal (3 focusable buttons, no candidate content)',
                'tab_capability_probe_presses': 4,
                'tab_capability_probe_sequence': seq,
                'tab_capability_probe_expected_first': '__t_b',
                'tab_capability_probe_first': seq[0] if seq else None}


def _safe(fn, default=None):
    try:
        return fn()
    except Exception as e:                                        # noqa: BLE001
        return default if default is not None else {'__error__': str(e)}


def measure(page):
    """复用 harness 的同一把尺（不改写、不复制）。"""
    rec = {}
    try:
        rec.update(page.evaluate(MEASURE_FN, False))
    except Exception as e:                                        # noqa: BLE001
        rec['error'] = str(e)
    return rec


def contrast_violations(rec):
    """harness 的 MEASURE_FN 已把违规去重成 contrastViolations（不同 spot），全量计数是 contrastViolationsAll。"""
    return rec.get('contrastViolationsAll', 0)


def run_axe(page):
    out = page.evaluate(
        """async (tags) => {
            const r = await axe.run(document, { runOnly: {type:'tag', values: tags},
                                                resultTypes: ['violations'] });
            return r.violations.map(v => ({id: v.id, impact: v.impact, help: v.help,
                                           nodes: v.nodes.length,
                                           targets: v.nodes.slice(0,3).map(n => String(n.target).slice(0,80))}));
        }""", WCAG_TAGS)
    return out


def inject(page, css, js=''):
    """负控制用：注入样式/脚本，**探针内即时撤销**。"""
    page.evaluate(
        """([css, js]) => {
            const st = document.createElement('style'); st.id = '__ctl_style'; st.textContent = css;
            document.head.appendChild(st);
            if (js) { const s = document.createElement('script'); s.id='__ctl_script'; s.textContent = js;
                       document.head.appendChild(s); }
        }""", [css, js])


def uninject(page):
    page.evaluate("""() => { const st=document.getElementById('__ctl_style'); if (st) st.remove();
        const s=document.getElementById('__ctl_script'); if (s) s.remove(); }""")


# ---------------------------------------------------------------------------
# 维度实现
# ---------------------------------------------------------------------------
def dim_cross_browser(p, engines):
    """D1：跨浏览器 × 全路由 × 两模式。"""
    out = {}
    for ename, launch in engines.items():
        browser, lerr = _launch(launch)
        if browser is None:
            out[ename] = {'available': False, 'launch_error': lerr, 'verdict': 'NOT_COVERED'}
            continue
        try:
            res = {'routes': {}, 'viewports': {}}
            for vname, vw, vh in VIEWPORTS:
                ctx = browser.new_context(viewport={'width': vw, 'height': vh})
                ctx.route('http**', lambda r: r.abort())
                page = ctx.new_page()
                page.set_default_timeout(6000)
                console_errors, page_errors, failed = [], [], []
                page.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
                page.on('pageerror', lambda e: page_errors.append(str(e)))
                page.on('requestfailed', lambda r: failed.append(r.url))
                uri = TARGET.as_uri()
                page.goto(uri, wait_until='load')
                page.wait_for_timeout(1200)
                routes = page.evaluate("Object.keys(typeof titleMap !== 'undefined' ? titleMap : {})")
                states = []
                for mode in ('demo', 'real'):
                    page.evaluate("() => { if (typeof setMode === 'function') setMode('%s'); }" % mode)
                    page.wait_for_timeout(120)
                    for r in routes:
                        err = None
                        try:
                            page.evaluate("(r) => { go(r); render(); }", r)
                            page.wait_for_timeout(50)
                        except Exception as e:                        # noqa: BLE001
                            err = str(e)
                        rec = measure(page)
                        rec['route'] = r
                        rec['mode'] = mode
                        rec['call_error'] = err
                        states.append(rec)
                res['viewports'][vname] = {
                    'routes_listed': routes,
                    'state_count': len(states),
                    'call_errors': [s for s in states if s.get('call_error')],
                    'measure_errors': [s for s in states if s.get('error')],
                    'console_errors': console_errors,
                    'page_errors': page_errors,
                    'request_failures': failed,
                    'contrast_violation_total': sum(contrast_violations(s) for s in states),
                    'contrast_violation_states': [
                        {'route': s.get('route'), 'mode': s.get('mode'), 'n': contrast_violations(s),
                         'worst': (s.get('contrastWorst') or [])[:3]}
                        for s in states if contrast_violations(s)],
                    'heading_jump_states': [
                        {'route': s.get('route'), 'mode': s.get('mode'), 'jumps': s.get('headingJumps')}
                        for s in states if s.get('headingJumps')],
                    'a11y_issue_states': [
                        {'route': s.get('route'), 'mode': s.get('mode'), 'issues': s.get('a11yIssues')}
                        for s in states if s.get('a11yIssues')],
                    'empty_states': [
                        {'route': s.get('route'), 'mode': s.get('mode'), 'textLen': s.get('textLen'),
                         'isolatedPlaceholder': s.get('isolatedPlaceholder')}
                        for s in states if (s.get('textLen') or 0) < 40],
                }
                ctx.close()
            res['verdict'] = 'PASS' if all(
                v['call_errors'] == [] and v['measure_errors'] == [] and v['console_errors'] == []
                and v['page_errors'] == [] and v['contrast_violation_total'] == 0
                and v['heading_jump_states'] == [] and v['a11y_issue_states'] == [] and v['empty_states'] == []
                for v in res['viewports'].values()) else 'FAIL'
            out[ename] = res
        finally:
            try:
                browser.close()
            except Exception:                                       # noqa: BLE001
                pass
    out['verdict'] = _verdict(out)
    return out


def dim_axe(p, engines):
    """D2：axe-core（WCAG 2.1 A/AA）逐路由逐模式。"""
    out = {}
    for ename, launch in engines.items():
        browser, lerr = _launch(launch)
        if browser is None:
            out[ename] = {'available': False, 'launch_error': lerr, 'verdict': 'NOT_COVERED'}
            continue
        try:
            res = {}
            ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
            ctx.route('http**', lambda r: r.abort())
            ctx.add_init_script(path=str(AXE_PATH))                  # 每次导航前装载 axe
            page = ctx.new_page()
            page.set_default_timeout(8000)
            page.goto(TARGET.as_uri(), wait_until='load')
            page.wait_for_timeout(1000)
            res['axe_loaded'] = page.evaluate(AXE_READY_PROBE)
            routes = page.evaluate("Object.keys(typeof titleMap !== 'undefined' ? titleMap : {})")
            viol = []
            axe_errors = []
            n_states = 0
            n_runs = 0
            for mode in ('demo', 'real'):
                page.evaluate("() => { if (typeof setMode === 'function') setMode('%s'); }" % mode)
                page.wait_for_timeout(120)
                for r in routes:
                    page.evaluate("(r) => { go(r); render(); }", r)
                    page.wait_for_timeout(60)
                    n_states += 1
                    try:
                        vs = run_axe(page)
                    except Exception as e:                        # noqa: BLE001
                        # **不得**把「axe 抛错」记成 0 违规 —— 否则这一态会被当成 clean 计入 PASS
                        # （正是本仓最忌的空洞通过）
                        axe_errors.append({'route': r, 'mode': mode, 'error': str(e)[:300]})
                        continue
                    n_runs += 1
                    for v in vs:
                        viol.append({**v, 'route': r, 'mode': mode})
            res['state_count'] = n_states
            res['axe_run_count'] = n_runs
            res['axe_error_states'] = axe_errors
            res['violation_count'] = len(viol)
            res['violations_by_id'] = {}
            for v in viol:
                k = v['id']
                res['violations_by_id'].setdefault(k, {'count': 0, 'impact': v.get('impact'), 'help': v.get('help')})
                res['violations_by_id'][k]['count'] += 1
                res['violations_by_id'][k].setdefault('sample', v.get('targets'))
            res['violations'] = viol[:60]
            res['verdict'] = 'PASS' if (res['axe_loaded'] and not viol and not axe_errors
                                        and n_runs == n_states) else 'FAIL'
            ctx.close()
            out[ename] = res
        finally:
            try:
                browser.close()
            except Exception:                                       # noqa: BLE001
                pass
    out['verdict'] = _verdict(out)
    return out


def dim_tab_order(p, engines):
    """D3：Tab 序逐元素录制（实际序列 vs DOM 可聚焦序）。"""
    out = {}
    for ename, launch in engines.items():
        browser, lerr = _launch(launch)
        if browser is None:
            out[ename] = {'available': False, 'launch_error': lerr, 'verdict': 'NOT_COVERED'}
            continue
        try:
            ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
            ctx.route('http**', lambda r: r.abort())
            page = ctx.new_page()
            page.set_default_timeout(6000)
            # 键盘能力控制：Tab 在该引擎不可用 ⇒ 该腿**不可得**（环境缺口，非候选缺陷）
            cap_ok, cap_detail = _tab_capability(ctx)
            if not cap_ok:
                out[ename] = {'available': False, 'verdict': 'NOT_COVERED',
                               'reason': 'keyboard Tab unusable in this engine build '
                                         '(minimal-page control failed) — environment gap, '
                                         'not a candidate defect',
                               **cap_detail}
                ctx.close()
                continue
            page.goto(TARGET.as_uri(), wait_until='load')
            page.wait_for_timeout(1000)
            dom = page.evaluate(TAB_ORDER_PROBE)
            dom_keys = [(d['tag'], d['id'], d['cls'], d['text']) for d in dom['domOrder']]
            # **起点必须显式定义**：把焦点放到 DOM 序第一个可聚焦元素上。
            # 否则各引擎的初始焦点不同（实测 WebKit 在 load 时焦点已落在页内某个 input，
            # 第一次 Tab 直接走出文档）⇒ 录到的序列不可比。
            page.goto(TARGET.as_uri(), wait_until='load')
            page.wait_for_timeout(600)
            page.evaluate("""() => {
                const sel = 'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
                const el = [...document.querySelectorAll(sel)].filter(e => {
                    const cs = getComputedStyle(e);
                    if (cs.display==='none'||cs.visibility==='hidden') return false;
                    const r = e.getBoundingClientRect(); return r.width>0 && r.height>0; })[0];
                if (el) el.focus();
            }""")
            page.wait_for_timeout(120)
            seq, seen = [], []
            start_key = dom_keys[0] if dom_keys else None
            left_document = False
            for _ in range(len(dom_keys) + 4):
                page.keyboard.press('Tab')
                page.wait_for_timeout(35)
                st = page.evaluate(FOCUS_STATE_PROBE)
                if st.get('body'):
                    left_document = True
                    break
                key = (st.get('tag'), st.get('id'), st.get('cls'), st.get('text'))
                seq.append(st)
                if key == start_key:                                # 环闭合（回到起点）
                    break
                if key in seen:                                     # 环内重复 ⇒ 异常
                    break
                seen.append(key)
            seq_keys = [(s.get('tag'), s.get('id'), s.get('cls'), s.get('text')) for s in seq]
            # 环的两种合法收尾：①回到起点（Chromium）②走完其余元素后焦点离开文档（WebKit）
            wrapped = seq_keys == dom_keys[1:] + dom_keys[:1]
            exited = seq_keys == dom_keys[1:]
            res = {
                'dom_tabbable_count': dom['count'],
                'positive_tabindex_elements': dom['positiveTabindex'],
                'tab_sequence_length': len(seq_keys),
                'sequence_equals_dom_order': wrapped or exited,
                'cycle_closed_by_wrapping': wrapped,
                'cycle_exited_document_at_end': exited and left_document,
                'left_document_before_cycle_complete': left_document and not (wrapped or exited),
                'all_dom_tabbables_reached': (set(seq_keys) | ({start_key} if start_key else set())) >= set(dom_keys),
                'unreached': [k for k in dom_keys if k not in set(seq_keys)][:10],
                'focus_indicator_invisible_stops': [
                    s for s in seq if not s.get('body') and not s.get('focusIndicatorVisible')][:10],
                'focus_out_of_viewport_stops': [
                    s for s in seq if not s.get('body') and s.get('inViewport') is False][:10],
                'sequence': seq[:200],
                'dom_order': dom_keys[:200],
            }
            res['verdict'] = 'PASS' if (res['sequence_equals_dom_order']
                                        and res['all_dom_tabbables_reached']
                                        and not res['left_document_before_cycle_complete']
                                        and not res['focus_indicator_invisible_stops']
                                        and not res['focus_out_of_viewport_stops']
                                        and not res['positive_tabindex_elements']) else 'FAIL'
            ctx.close()
            out[ename] = res
        finally:
            try:
                browser.close()
            except Exception:                                       # noqa: BLE001
                pass
    out['verdict'] = _verdict(out)
    return out


def dim_print(p, engines):
    """D4：打印样式（`@media print` 生效后的横向溢出/内容裁切）。"""
    out = {}
    for ename, launch in engines.items():
        browser, lerr = _launch(launch)
        if browser is None:
            out[ename] = {'available': False, 'launch_error': lerr, 'verdict': 'NOT_COVERED'}
            continue
        try:
            ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
            ctx.route('http**', lambda r: r.abort())
            page = ctx.new_page()
            page.goto(TARGET.as_uri(), wait_until='load')
            page.wait_for_timeout(800)
            page.emulate_media(media='print')
            page.wait_for_timeout(300)
            pr = page.evaluate(OVERFLOW_PROBE)
            shot = OUTDIR / 'shots' / TAG / ('print_%s.png' % ename)
            shot.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(shot), full_page=False)
            pr['screenshot'] = str(shot.relative_to(OUTDIR))
            pr['verdict'] = 'PASS' if (not pr['horizontalScroll'] and pr['textLen'] > 40) else 'FAIL'
            ctx.close()
            out[ename] = pr
        finally:
            try:
                browser.close()
            except Exception:                                       # noqa: BLE001
                pass
    out['verdict'] = _verdict(out)
    return out


def dim_reduced_motion(p, engines):
    """D5：`prefers-reduced-motion: reduce` 下动效时长是否归零。"""
    out = {}
    for ename, launch in engines.items():
        browser, lerr = _launch(launch)
        if browser is None:
            out[ename] = {'available': False, 'launch_error': lerr, 'verdict': 'NOT_COVERED'}
            continue
        try:
            # **基线**：no-preference 下页面本身有没有 CSS 动效？
            # 若基线也是 0，则「reduce 下 0」是**空洞满足**（没有可归零者），
            # 不能据此说「页面尊重 prefers-reduced-motion」——只按事实记录。
            bctx = browser.new_context(viewport={'width': 1440, 'height': 900})
            bctx.route('http**', lambda r: r.abort())
            bpage = bctx.new_page()
            bpage.goto(TARGET.as_uri(), wait_until='load')
            bpage.wait_for_timeout(800)
            baseline = bpage.evaluate(MOTION_PROBE)
            bctx.close()

            ctx = browser.new_context(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
            ctx.route('http**', lambda r: r.abort())
            page = ctx.new_page()
            page.goto(TARGET.as_uri(), wait_until='load')
            page.wait_for_timeout(800)
            rm = page.evaluate(MOTION_PROBE)
            # 负控制：注入一个动画 ⇒ 探针必须报出来
            inject(page, '*{animation: __ctl_spin 1s linear infinite;}',
                   '@keyframes __ctl_spin{from{opacity:.9}to{opacity:.1}}')
            page.wait_for_timeout(200)
            rm_control = page.evaluate(MOTION_PROBE)
            uninject(page)
            page.wait_for_timeout(200)
            rm_after = page.evaluate(MOTION_PROBE)
            rm['control_injected_animatedCount'] = rm_control.get('animatedCount')
            rm['control_detected'] = rm_control.get('animatedCount', 0) > rm.get('animatedCount', 0)
            rm['after_uninject_animatedCount'] = rm_after.get('animatedCount')
            rm['control_reverted'] = rm_after.get('animatedCount') == rm.get('animatedCount')
            rm['animated_count_no_preference'] = baseline.get('animatedCount')
            rm['animated_count_reduce'] = rm.get('animatedCount')
            rm['fact'] = ('页面在 no-preference 下也没有 CSS 动效 ⇒ reduce 项**无可归零者**'
                           '（不是「已适配 / 尊重 prefers-reduced-motion」）'
                           if baseline.get('animatedCount', 0) == 0 else
                           '页面在 no-preference 下有 %d 个动效元素，reduce 下为 %d ⇒ 确实响应 reduce'
                           % (baseline.get('animatedCount', 0), rm.get('animatedCount', 0)))
            rm['verdict'] = 'PASS' if (rm.get('animatedCount', 0) == 0 and rm['control_detected']
                                       and rm['control_reverted']) else 'FAIL'
            ctx.close()
            out[ename] = rm
        finally:
            try:
                browser.close()
            except Exception:                                       # noqa: BLE001
                pass
    out['verdict'] = _verdict(out)
    return out


def dim_dark(p, engines):
    """D6：暗色。**记录项** —— 暗色不是 WCAG 要求 ⇒ 记录事实，不据此判通过与否。"""
    out = {}
    for ename, launch in engines.items():
        browser, lerr = _launch(launch)
        if browser is None:
            out[ename] = {'available': False, 'launch_error': lerr, 'verdict': 'NOT_COVERED'}
            continue
        try:
            ctx = browser.new_context(viewport={'width': 1440, 'height': 900}, color_scheme='dark')
            ctx.route('http**', lambda r: r.abort())
            page = ctx.new_page()
            page.goto(TARGET.as_uri(), wait_until='load')
            page.wait_for_timeout(800)
            dk = page.evaluate(DARK_PROBE)
            dk['contrast_violations_dark'] = contrast_violations(measure(page))
            # 负控制：把 body 背景改成深色 ⇒ 探针必须能检出（证明探针非空洞）
            inject(page, 'body{background:#101010 !important;}')
            page.wait_for_timeout(200)
            dk_control = page.evaluate(DARK_PROBE)
            uninject(page)
            dk['control_bodyBgLuminance'] = dk_control.get('bodyBgLuminance')
            dk['control_detected'] = (dk_control.get('bodyBgLuminance') or 1) < (dk.get('bodyBgLuminance') or 0)
            dk['verdict'] = 'RECORDED'
            ctx.close()
            out[ename] = dk
        finally:
            try:
                browser.close()
            except Exception:                                       # noqa: BLE001
                pass
    out['not_covered'] = sorted(k for k, v in out.items()
                                if isinstance(v, dict) and v.get('verdict') == 'NOT_COVERED')
    out['verdict'] = 'RECORDED'
    return out


def dim_reflow(p, engines):
    """D7：高缩放 / 回流（320 CSS px 宽）。"""
    out = {}
    for ename, launch in engines.items():
        browser, lerr = _launch(launch)
        if browser is None:
            out[ename] = {'available': False, 'launch_error': lerr, 'verdict': 'NOT_COVERED'}
            continue
        try:
            ctx = browser.new_context(viewport={'width': 320, 'height': 568})
            ctx.route('http**', lambda r: r.abort())
            page = ctx.new_page()
            page.goto(TARGET.as_uri(), wait_until='load')
            page.wait_for_timeout(800)
            rf = page.evaluate(OVERFLOW_PROBE)
            shot = OUTDIR / 'shots' / TAG / ('reflow320_%s.png' % ename)
            shot.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(shot), full_page=False)
            rf['screenshot'] = str(shot.relative_to(OUTDIR))
            # 负控制：注入固定宽元素 ⇒ 探针必须报溢出
            inject(page, 'body > div.__ctl_wide{width:900px !important; height:10px; background:#333}')
            page.evaluate("""() => { const d=document.createElement('div'); d.className='__ctl_wide';
                                       document.body.appendChild(d); }""")
            page.wait_for_timeout(200)
            rf_control = page.evaluate(OVERFLOW_PROBE)
            uninject(page)
            page.evaluate("""() => { const d=document.querySelector('.__ctl_wide'); if (d) d.remove(); }""")
            rf['control_horizontalScroll'] = rf_control.get('horizontalScroll')
            rf['control_offenderCount'] = rf_control.get('overflowOffenderCount')
            rf['control_detected'] = bool(rf_control.get('horizontalScroll'))
            rf['verdict'] = 'PASS' if (not rf['horizontalScroll'] and rf['textLen'] > 40 and rf['control_detected']) else 'FAIL'
            ctx.close()
            out[ename] = rf
        finally:
            try:
                browser.close()
            except Exception:                                       # noqa: BLE001
                pass
    out['verdict'] = _verdict(out)
    return out


def dim_touch(p, engines):
    """D8：触控（has_touch 上下文）：tap 导航 + 触点尺寸记录。"""
    out = {}
    for ename, launch in engines.items():
        browser, lerr = _launch(launch)
        if browser is None:
            out[ename] = {'available': False, 'launch_error': lerr, 'verdict': 'NOT_COVERED'}
            continue
        try:
            ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                                      has_touch=True, is_mobile=True)
            ctx.route('http**', lambda r: r.abort())
            page = ctx.new_page()
            page.set_default_timeout(6000)
            page.goto(TARGET.as_uri(), wait_until='load')
            page.wait_for_timeout(900)
            before = page.evaluate("() => (typeof route !== 'undefined' ? route : null)")
            # 选一个**目标路由与当前不同**的导航按钮：否则点当前页自己的按钮，
            # 「路由未变」是预期的，判 FAIL 会把探针变成假失败。
            navs = page.evaluate("""() => [...document.querySelectorAll('button.navbtn')].map((b,i) => {
                const oc = b.getAttribute('onclick') || '';
                const m = oc.match(/go\\(\\s*['"]([^'"]+)['"]\\s*\\)/);
                return {i, route: m ? m[1] : null, t:(b.innerText||'').trim()}; })""")
            target = next((n for n in navs if n['route'] and n['route'] != before), None)
            if target is None:
                res = {'route_before': before, 'tap_ok': False, 'tap_error': 'no nav button with a different target route',
                       'nav_buttons': navs}
                res['verdict'] = 'FAIL'
                ctx.close()
                out[ename] = res
                continue
            btn = page.locator('button.navbtn').nth(target['i'])
            box = btn.bounding_box()
            tap_ok, err = False, None
            try:
                page.touchscreen.tap(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
                page.wait_for_timeout(500)
                tap_ok = True
            except Exception as e:                                   # noqa: BLE001
                err = str(e)
            after = page.evaluate("() => (typeof route !== 'undefined' ? route : null)")
            sizes = page.evaluate("""() => [...document.querySelectorAll('button.navbtn, button, a[href]')]
                .filter(e => { const r=e.getBoundingClientRect(); return r.width>0 && r.height>0; })
                .map(e => { const r=e.getBoundingClientRect();
                    return {tag:e.tagName.toLowerCase(), cls:(typeof e.className==='string'?e.className:'').trim().split(/\\s+/).slice(0,2).join('.'),
                            w:Math.round(r.width), h:Math.round(r.height)}; })""")
            small = [s for s in sizes if s['w'] < 24 or s['h'] < 24]
            res = {'route_before': before, 'tapped_button': target,
                   'route_after': after, 'tap_ok': tap_ok, 'tap_error': err,
                   'route_changed': before != after,
                   'route_reached_expected': after == target['route'],
                   'tap_target_count': len(sizes),
                   'tap_targets_under_24px': small[:12],
                   'tap_targets_under_24px_count': len(small),
                   'target_size_standard_note': (
                       'WCAG 2.1 AA 无最小点尺寸要求（2.5.5 Target Size (Enhanced) 属 AAA）；'
                       'WCAG 2.2 AA 的 2.5.8（24x24 CSS px）不属本项目判据口径 ⇒ 尺寸只作**记录**，不作闸门')}
            res['verdict'] = 'PASS' if (tap_ok and res['route_changed'] and res['route_reached_expected']) else 'FAIL'
            ctx.close()
            out[ename] = res
        finally:
            try:
                browser.close()
            except Exception:                                       # noqa: BLE001
                pass
    out['verdict'] = _verdict(out)
    return out


# ---------------------------------------------------------------------------
def build_results():
    """跑全部维度与负控制，返回 results 字典（**不写文件**）。"""
    results = {
        'target': _rel(TARGET),
        'target_sha256': hashlib.sha256(TARGET.read_bytes()).hexdigest(),
        'axe_path': _rel(AXE_PATH),
        'axe_sha256': hashlib.sha256(AXE_PATH.read_bytes()).hexdigest(),
        'harness_dir': _rel(HARNESS_DIR),
        'measure_fn_source': 'gate_a19_file_nav.py:MEASURE_FN (imported, not copied)',
        'wcag_tags': WCAG_TAGS,
        'viewports': [v[0] for v in VIEWPORTS],
        'dimensions': {},
        'controls': {},
    }

    with sync_playwright() as p:
        engines = {
            'chromium': lambda: p.chromium.launch(executable_path=CHROME),
            'edge': lambda: _launch_edge(p),
            'firefox': lambda: p.firefox.launch(),
            'webkit': lambda: p.webkit.launch(),
        }
        only = os.environ.get('A19_ENGINES')
        if only:
            keep = {s.strip() for s in only.split(',') if s.strip()}
            engines = {k: v for k, v in engines.items() if k in keep}
            print('ENGINES (restricted):', ','.join(engines))
        results['engines_attempted'] = sorted(engines.keys())
        print('D1 cross-browser ...'); results['dimensions']['D1_cross_browser'] = dim_cross_browser(p, engines)
        print('D2 axe-core ...');      results['dimensions']['D2_axe_core'] = dim_axe(p, engines)
        print('D3 tab order ...');     results['dimensions']['D3_tab_order'] = dim_tab_order(p, engines)
        print('D4 print ...');         results['dimensions']['D4_print'] = dim_print(p, engines)
        print('D5 reduced-motion ...');results['dimensions']['D5_reduced_motion'] = dim_reduced_motion(p, engines)
        print('D6 dark ...');          results['dimensions']['D6_dark'] = dim_dark(p, engines)
        print('D7 reflow ...');        results['dimensions']['D7_reflow'] = dim_reflow(p, engines)
        print('D8 touch ...');         results['dimensions']['D8_touch'] = dim_touch(p, engines)

        # ---- 跨引擎负控制：注入低对比 + 空按钮 ⇒ 各引擎的对比度/axe 探针必须抓到 ----
        print('controls ...')
        ctl = {}
        for ename, launch in engines.items():
            browser, lerr = _launch(launch)
            if browser is None:
                ctl[ename] = {'available': False, 'launch_error': lerr, 'verdict': 'NOT_COVERED'}
                continue
            try:
                ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
                ctx.route('http**', lambda r: r.abort())
                ctx.add_init_script(path=str(AXE_PATH))
                page = ctx.new_page()
                page.goto(TARGET.as_uri(), wait_until='load')
                page.wait_for_timeout(900)
                before_c = contrast_violations(measure(page))
                inject(page, '.navbtn{color:#f5f5f5 !important; background:#f7f7f7 !important;}')
                page.wait_for_timeout(250)
                after_c = contrast_violations(measure(page))
                inject(page, 'body::after{content:"";}', '')
                page.evaluate("""() => { const b=document.createElement('button');
                    b.id='__ctl_empty'; document.body.appendChild(b); }""")
                page.wait_for_timeout(250)
                axe_v = _safe(lambda: run_axe(page), [])
                axe_ids = sorted({v['id'] for v in axe_v})
                uninject(page)
                page.evaluate("""() => { const b=document.getElementById('__ctl_empty'); if (b) b.remove(); }""")
                ctl[ename] = {
                    'contrast_before': before_c, 'contrast_after_injected': after_c,
                    'contrast_control_detected': after_c > before_c,
                    'axe_violations_under_injection': axe_v[:8],
                    'axe_control_detected': len(axe_v) > 0,
                    'axe_ids': axe_ids,
                }
                ctx.close()
            finally:
                try:
                    browser.close()
                except Exception:                                   # noqa: BLE001
                    pass
        results['controls'] = ctl
        # 控制判定**只看真正跑起来的引擎**；未覆盖的引擎单列（环境缺口 ≠ 探针失灵）
        ctl_ran = {k: c for k, c in ctl.items() if c.get('available') is not False}
        results['controls_not_covered'] = sorted(k for k, c in ctl.items() if c.get('available') is False)
        results['controls_verdict'] = 'PASS' if (
            ctl_ran and all(c.get('contrast_control_detected') and c.get('axe_control_detected')
                            for c in ctl_ran.values())) else 'FAIL'

    verdicts = {k: v.get('verdict') for k, v in results['dimensions'].items()}
    results['dimension_verdicts'] = verdicts
    # ---- 覆盖口径分两层：**启动不了**的引擎 vs **某维度里不可得**的腿 ----
    launch_failed = set()
    for d in results['dimensions'].values():
        if not isinstance(d, dict):
            continue
        for en, r in d.items():
            if isinstance(r, dict) and r.get('available') is False and r.get('launch_error'):
                launch_failed.add(en)
    gaps = []
    for dim, d in results['dimensions'].items():
        if not isinstance(d, dict):
            continue
        for en in d.get('not_covered', []):
            r = d.get(en) or {}
            gaps.append({'dimension': dim, 'engine': en,
                         'reason': r.get('reason') or r.get('launch_error') or 'not covered'})
    d1 = results['dimensions'].get('D1_cross_browser', {})
    results['engines_not_launchable'] = sorted(launch_failed)
    results['not_covered_engines'] = sorted(launch_failed)
    results['not_covered_reasons'] = {e: ((d1.get(e) or {}).get('launch_error')
                                          or (ctl.get(e) or {}).get('launch_error'))
                                      for e in sorted(launch_failed)}
    results['dimension_gaps'] = gaps
    # **覆盖口径**：只对**本次真的尝试过**的引擎表态。
    # （早先版本用固定四引擎列表反推 ⇒ 受限运行里**没跑过**的引擎会被写成 `covered` —— 空洞的"已覆盖"。
    #  ⇒ 改为按 `engines_attempted` 统计，并单列受限掉的引擎。）
    attempted = sorted(results.get('engines_attempted') or [])
    results['engines_attempted'] = attempted
    results['engines_skipped_by_filter'] = sorted(
        set(('chromium', 'edge', 'firefox', 'webkit')) - set(attempted))
    results['engine_coverage'] = {e: ('NOT_COVERED' if e in launch_failed else 'covered')
                                   for e in attempted}
    results['overall'] = 'PASS' if (all(v in ('PASS', 'RECORDED') for v in verdicts.values())
                                    and results['controls_verdict'] == 'PASS') else 'FAIL'

    return results


def verify_mode():
    """**复现证明**：把全部维度重跑进临时目录，与归档产物**逐字节**比对；**不覆盖归档件**。"""
    import filecmp
    import shutil
    import tempfile
    global OUTDIR, TAG
    arch = HERE / ('gate_%s_extended.json' % TAG)
    if not arch.exists():
        print('MISSING ARCHIVED ARTIFACT', arch)
        return 2
    tmp = Path(tempfile.mkdtemp(prefix='a19_gate_verify_'))
    saved = (OUTDIR, TAG)
    try:
        OUTDIR, TAG = tmp, 'A19'
        (tmp / 'shots' / TAG).mkdir(parents=True, exist_ok=True)
        res = build_results()
        new = tmp / ('gate_%s_extended.json' % TAG)
        new.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
        same = filecmp.cmp(arch, new, shallow=False)
        shots = []
        for s in sorted((HERE / 'shots' / TAG).glob('*.png')):
            t = tmp / 'shots' / TAG / s.name
            shots.append((s.name, t.exists() and filecmp.cmp(s, t, shallow=False)))
        print('VERIFY archived json :', 'byte-identical' if same else 'DIFFERS')
        for n, v in shots:
            print('   shot %-30s %s' % (n, 'byte-identical' if v else 'DIFFERS'))
        ok = same and all(v for _, v in shots)
        print('VERIFY', 'PASS' if ok else 'FAIL')
        return 0 if ok else 1
    finally:
        OUTDIR, TAG = saved
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    if VERIFY:
        return verify_mode()
    if not TARGET.exists():
        print('MISSING TARGET', TARGET)
        return 2
    if not AXE_PATH.exists():
        print('MISSING AXE', AXE_PATH, '（需 axe-core 的 axe.min.js，见 vendor/）')
        return 2
    OUTDIR.mkdir(parents=True, exist_ok=True)
    (OUTDIR / 'shots' / TAG).mkdir(parents=True, exist_ok=True)

    results = build_results()
    verdicts = results['dimension_verdicts']
    out = OUTDIR / ('gate_%s_extended.json' % TAG)
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding='utf-8')
    print('WROTE', out)
    for k, v in verdicts.items():
        print('  %-22s %s' % (k, v))
    print('  %-22s %s' % ('controls', results['controls_verdict']))
    print('OVERALL', results['overall'])
    return 0 if results['overall'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())

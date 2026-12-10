"""A18 真机 `file://` 导航门禁 + 全路由可访问性/对比度审计。

用途
----
补上 A18 冻结追记 §11.6 里诚实披露的两项「未做」：
  1. 真机 `file://` 导航门禁
  2. 全路由可访问性与对比度审计

v2（本版，2026-12-10 改）
------------------------
v1 只遍历 `titleMap` 的 31 个键，**漏掉了 `record` 屏** —— 而 `record` 屏正是 A18
唯一改动的视图（`a18_packet_diffs.json`：`A18_vs_A16` 仅 `4_detail_1440` 有 327 056 px
差异；`a18_identity.json`：1440 差异 327 056 px / 1024 差异 256 798 px / 390 差异 0）。
V4 形态 = 「残留并入页面底色」⇒ 详情栅格内的**有效背景**整体改变 ⇒ 该屏文字的对比度
**可能**随候选变化。v1 的「A18≡A7≡A16 对比度相同」因此是**漏测造成的假恒等**。
⇒ v2 补齐：
  * `A_detail(...)`（= 抓包脚本 view 4 的那条变更屏，走**真实点击**）
  * `openRecord(...)`（旧记录路由）
  * 31 条路由 × **real / demo 两模式**
  * **真实点击导航通道**：逐个点 `.navbtn`（不是调函数）
  * 列表选中 / 空态 / 知识项点击 三个状态
  * 门禁自证（注入缺陷必须被抓到）

纪律
----
  * 有效背景 = 沿祖先链找第一个 alpha>0.95 的 backgroundColor（不做两点采样）
  * WCAG 2.1 AA：普通文本 ≥ 4.5，大字（≥24px，或 ≥18.66px 且 bold）≥ 3.0
  * 每个状态单独 try/catch，抛异常本身就是门禁失败项
  * 只读：不修改目标文件任何字节，不注入任何样式（自证探针的注入在探针内即时撤销）

用法
----
    python3 gate_a18_file_nav.py [目标文件] [标签]
产物（落在本目录）：
    gate_<标签>_file_nav.json   机器可读结果
    shots/<标签>/*.png          file:// 实拍截图（证据）
"""
import hashlib
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
_argv = sys.argv[1:]
TARGET = Path(_argv[0]).expanduser().resolve() if _argv else REPO / 'design_a18_review' / 'A18.html'
TAG = _argv[1] if len(_argv) > 1 else (TARGET.stem + '_candidate')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SHOTS = HERE / 'shots' / TAG

VIEWPORTS = [('1440x900', 1440, 900), ('390x844', 390, 844)]

# --------------------------------------------------------------------------
# 测量当前 DOM 的探针（可反复调用）。不改变任何状态。
# --------------------------------------------------------------------------
MEASURE_FN = r"""
(full) => {
  const WCAG = (fg, bg) => {
    const lum = (c) => { const v = c.map(x => { x = x/255; return x <= 0.03928 ? x/12.92 : Math.pow((x+0.055)/1.055, 2.4); });
      return 0.2126*v[0] + 0.7152*v[1] + 0.0722*v[2]; };
    const a = lum(fg), b = lum(bg), hi = Math.max(a,b), lo = Math.min(a,b);
    return (hi + 0.05) / (lo + 0.05);
  };
  const parseRGB = (s) => { const m = (s||'').match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(x => parseFloat(x)); return {rgb: p.slice(0,3), a: p.length>3?p[3]:1}; };
  const effBg = (el) => { let n = el, d = 0;
    while (n && d < 40) { const c = parseRGB(getComputedStyle(n).backgroundColor);
      if (c && c.a > 0.95) return {rgb: c.rgb, src: n.tagName.toLowerCase() + (typeof n.className==='string'&&n.className.trim()?'.'+n.className.trim().split(/\s+/).slice(0,2).join('.'):'')};
      n = n.parentElement; d++; }
    const b = parseRGB(getComputedStyle(document.body).backgroundColor);
    return {rgb: b ? b.rgb : [255,255,255], src: 'default'};
  };
  const visible = (el) => { const cs = getComputedStyle(el);
    if (cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)<0.1) return false;
    const r = el.getBoundingClientRect(); return r.width>0 && r.height>0; };
  const ownText = (el) => { let t=''; for (const n of el.childNodes) if (n.nodeType===3) t += n.nodeValue;
    return t.replace(/\s+/g,' ').trim(); };
  const accName = (el) => { const al = el.getAttribute('aria-label'); if (al && al.trim()) return al.trim();
    const lb = el.getAttribute('aria-labelledby');
    if (lb) { const t = lb.split(/\s+/).map(id=>(document.getElementById(id)||{}).innerText||'').join(' ').trim(); if (t) return t; }
    const txt = (el.innerText||el.textContent||'').replace(/\s+/g,' ').trim(); if (txt) return txt;
    const ti = el.getAttribute('title'); return ti ? ti.trim() : ''; };

  const rec = {};
  const root = document.getElementById('app') || document.body;
  rec.textLen = (root.innerText||'').replace(/\s+/g,'').length;
  rec.route = (typeof route!=='undefined') ? route : null;
  rec.mode = (typeof mode!=='undefined') ? mode : null;
  rec.selected = (typeof selected!=='undefined') ? selected : null;
  rec.knowledgeId = (typeof knowledgeId!=='undefined') ? knowledgeId : null;
  rec.aTitle = (document.getElementById('a-title')||{}).textContent || '';
  rec.visibleEls = [...document.querySelectorAll('body *')].filter(visible).length;
  // demo 模式下的隔离占位态（A18.html:362）——「渲染非空」不等于「渲染了实内容」
  const bodyTxt = root.innerText || '';
  rec.isolatedPlaceholder = /DEMO\s*\/\s*ISOLATED/.test(bodyTxt)
                         || /当前演示命名空间不读取候选台账/.test(bodyTxt)
                         || /此视图没有演示数据/.test(bodyTxt);

  const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(visible);
  rec.headings = hs.map(h => ({lvl:+h.tagName[1], t:(h.innerText||'').trim().replace(/\s+/g,' ').slice(0,40)}));
  const jumps = [];
  for (let i=1;i<rec.headings.length;i++) if (rec.headings[i].lvl-rec.headings[i-1].lvl>1)
    jumps.push(`${rec.headings[i-1].lvl}->${rec.headings[i].lvl} "${rec.headings[i].t}"`);
  rec.headingJumps = jumps;

  const cands = [...document.querySelectorAll('body *')].filter(el => visible(el) && ownText(el).length>=2);
  const viol = [], seen = new Set(); const spots = new Set(); const allItems = []; let violAll = 0;
  for (const el of cands) {
    const cs = getComputedStyle(el);
    const fg = parseRGB(cs.color);
    if (!fg || fg.a < 0.5) continue;
    const bg = effBg(el);
    const fs = parseFloat(cs.fontSize)||16, fw = parseInt(cs.fontWeight,10)||400;
    const large = fs>=24 || (fs>=18.66 && fw>=700);
    const need = large ? 3.0 : 4.5;
    const ratio = WCAG(fg.rgb, bg.rgb);
    const sel = el.tagName.toLowerCase() + (typeof el.className==='string'&&el.className.trim()?'.'+el.className.trim().split(/\s+/).slice(0,3).join('.'):'');
    const item = {sel, text: ownText(el).slice(0,42), fg: fg.rgb, bg: bg.rgb, bgSrc: bg.src,
      fontSize: fs, fontWeight: fw, ratio: Math.round(ratio*100)/100, need, passes: ratio>=need};
    if (full) allItems.push(item);
    if (ratio < need) {
      violAll++;
      spots.add(sel+'|'+ownText(el));
      const key = cs.color+'|'+bg.rgb.join(',')+'|'+Math.round(fs)+'|'+fw;
      if (!seen.has(key)) { seen.add(key); viol.push(item); }
    }
  }
  viol.sort((a,b)=>a.ratio-b.ratio);
  rec.contrastChecked = cands.length;
  rec.contrastViolationsAll = violAll;
  rec.contrastViolations = viol.length;
  rec.contrastDistinctSpots = spots.size;
  rec.contrastWorst = viol.slice(0, 14);
  rec.contrastSpots = [...spots].slice(0, 40);
  if (full) rec.contrastAll = allItems;

  const issues = [];
  const ids = {};
  for (const el of document.querySelectorAll('[id]')) ids[el.id] = (ids[el.id]||0)+1;
  const dup = Object.keys(ids).filter(k=>ids[k]>1);
  if (dup.length) issues.push({kind:'duplicate-id', n:dup.length, sample:dup.slice(0,5)});
  const noName = [...document.querySelectorAll('button,a[href],[role="button"]')].filter(e=>visible(e)&&!accName(e));
  if (noName.length) issues.push({kind:'control-without-accessible-name', n:noName.length});
  const imgNoAlt = [...document.querySelectorAll('img')].filter(i=>!i.hasAttribute('alt'));
  if (imgNoAlt.length) issues.push({kind:'img-without-alt', n:imgNoAlt.length});
  const unlab = [...document.querySelectorAll('input,select,textarea')].filter(e=>{
    const id=e.id; const lab = id?document.querySelector('label[for="'+CSS.escape(id)+'"]'):null;
    return !(lab||e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')||e.closest('label')||e.title); });
  if (unlab.length) issues.push({kind:'form-control-without-label', n:unlab.length, sample:unlab.slice(0,3).map(e=>e.tagName+'#'+e.id)});
  rec.a11yIssues = issues;
  rec.tabbables = [...document.querySelectorAll('a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])')].filter(visible).length;
  return rec;
}
"""

# 门禁自证（non-vacuity）：故意注入缺陷，门禁必须抓到
MUTATION_CONTROL_PROBE = r"""
() => {
  const WCAG = (fg, bg) => {
    const lum = (c) => { const v = c.map(x => { x = x/255; return x <= 0.03928 ? x/12.92 : Math.pow((x+0.055)/1.055, 2.4); });
      return 0.2126*v[0] + 0.7152*v[1] + 0.0722*v[2]; };
    const a = lum(fg), b = lum(bg), hi = Math.max(a,b), lo = Math.min(a,b);
    return (hi + 0.05) / (lo + 0.05); };
  const parseRGB = (s) => { const m = (s||'').match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(x => parseFloat(x)); return {rgb:p.slice(0,3), a:p.length>3?p[3]:1}; };
  const effBg = (el) => { let n=el,d=0;
    while (n && d<40) { const c=parseRGB(getComputedStyle(n).backgroundColor);
      if (c && c.a>0.95) return c.rgb; n=n.parentElement; d++; }
    const b=parseRGB(getComputedStyle(document.body).backgroundColor); return b?b.rgb:[255,255,255]; };
  const ratioOf = (el) => { const fg=parseRGB(getComputedStyle(el).color); if(!fg) return null; return WCAG(fg.rgb, effBg(el)); };
  const out = {contrast_control:{}, a11y_control:{}};
  const probe = [...document.querySelectorAll('body *')].find(el => {
    const cs=getComputedStyle(el); if (cs.display==='none'||cs.visibility==='hidden') return false;
    let own=''; for (const n of el.childNodes) if (n.nodeType===3) own+=n.nodeValue;
    return own.replace(/\s+/g,' ').trim().length>=2 && el.getBoundingClientRect().width>0; });
  if (probe) {
    const old = probe.style.color, bg = effBg(probe), orig = ratioOf(probe);
    probe.style.color = 'rgb('+bg.join(',')+')'; const bad = ratioOf(probe);
    probe.style.color = (bg[0]+bg[1]+bg[2]>380) ? 'rgb(0,0,0)' : 'rgb(255,255,255)'; const good = ratioOf(probe);
    probe.style.color = old;
    out.contrast_control = {element: probe.tagName.toLowerCase(), origRatio: Math.round(orig*100)/100,
      injectedSameColorRatio: Math.round(bad*100)/100, injectedSameColorWouldFail: bad<4.5,
      injectedHighContrastRatio: Math.round(good*100)/100, injectedHighContrastWouldPass: good>=4.5,
      detector_nonvacuous: (bad<4.5)&&(good>=4.5)};
  }
  const count = () => ({
    dupIds: (()=>{ const ids={}; for (const el of document.querySelectorAll('[id]')) ids[el.id]=(ids[el.id]||0)+1;
      return Object.keys(ids).filter(k=>ids[k]>1).length; })(),
    unlabelled: [...document.querySelectorAll('input,select,textarea')].filter(e=>{
      const id=e.id; const lab=id?document.querySelector('label[for="'+CSS.escape(id)+'"]'):null;
      return !(lab||e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')||e.closest('label')||e.title); }).length,
    nameless: [...document.querySelectorAll('button,a[href],[role="button"]')].filter(e=>{
      if (e.getBoundingClientRect().width===0) return false;
      const al=e.getAttribute('aria-label'); if (al&&al.trim()) return false;
      return !((e.innerText||e.textContent||'').replace(/\s+/g,' ').trim()); }).length });
  const before = count();
  const inj = document.createElement('div');
  inj.innerHTML = '<input id="__ctl_input"><input id="__ctl_input"><button></button>';
  document.body.appendChild(inj);
  const after = count();
  inj.remove();
  out.a11y_control = {before, after,
    dupId_detected: after.dupIds>before.dupIds,
    unlabelled_detected: after.unlabelled>before.unlabelled,
    nameless_detected: after.nameless>before.nameless};
  out.a11y_control.detector_nonvacuous = out.a11y_control.dupId_detected
    && out.a11y_control.unlabelled_detected && out.a11y_control.nameless_detected;
  return out;
}
"""

FOCUS_PROBE = r"""
() => {
  const el = document.querySelector('.navbtn, .a-name, button');
  if (!el) return {skipped: 'no focusable'};
  el.focus();
  const cs = getComputedStyle(el);
  return {focused: document.activeElement===el, tag: el.tagName.toLowerCase(),
    cls: (typeof el.className==='string'?el.className:'').trim().split(/\s+/).slice(0,3).join('.'),
    outlineStyle: cs.outlineStyle, outlineWidth: cs.outlineWidth, outlineColor: cs.outlineColor,
    outlineOffset: cs.outlineOffset, boxShadow: cs.boxShadow.slice(0,90)};
}
"""


def measure(page, label, group, full=False):
    """测量当前 DOM；异常即门禁失败项。full=True 时额外导出逐元素对比度清单。"""
    rec = {'label': label, 'group': group}
    try:
        rec.update(page.evaluate(MEASURE_FN, full))
    except Exception as e:
        rec['error'] = str(e)
    return rec


def run():
    if not TARGET.exists():
        print('MISSING TARGET', TARGET)
        return 2
    SHOTS.mkdir(parents=True, exist_ok=True)
    results = {'target': str(TARGET),
               'target_sha256': hashlib.sha256(TARGET.read_bytes()).hexdigest(),
               'chrome': CHROME, 'viewports': {}}

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME)
        for vname, vw, vh in VIEWPORTS:
            ctx = browser.new_context(viewport={'width': vw, 'height': vh})
            ctx.route('http**', lambda r: r.abort())
            page = ctx.new_page()
            page.set_default_timeout(5000)
            console_errors, console_all, page_errors, blocked, failed = [], [], [], [], []
            # ConsoleMessage.type 与 Request.failure 在本版 Playwright 里是 **property**，
            # 不是方法。当成方法调用会在监听器里抛 TypeError，计数器永远为空 ⇒
            # 「0 console error」会变成**空洞为真**。此处用属性访问，并由
            # gate_negative_control.py 的负控制证明这些监听器确实会触发。
            page.on('console', lambda m: (console_all.append((m.type, m.text)),
                                          console_errors.append(m.text) if m.type == 'error' else None))
            page.on('pageerror', lambda e: page_errors.append(str(e)))
            page.on('request', lambda r: blocked.append(r.url) if r.url.startswith(('http://', 'https://')) else None)
            page.on('requestfailed', lambda r: failed.append(r.url + ' :: ' + (r.failure or '')))

            uri = TARGET.as_uri()
            page.goto(uri, wait_until='load')
            page.wait_for_timeout(1200)

            routes = page.evaluate("Object.keys(typeof titleMap !== 'undefined' ? titleMap : {})")
            vres = {'routes_listed': routes, 'console_errors': console_errors, 'page_errors': page_errors,
                    'external_requests_blocked': blocked, 'request_failures': failed,
                    'console_all': console_all, 'measurements': []}
            M = vres['measurements']

            # ---------- A. 全路由 × 两模式（函数调用，覆盖不可点击的路由） ----------
            for mode in ('demo', 'real'):
                page.evaluate("() => { if (typeof setMode === 'function') setMode('%s'); }" % mode)
                page.wait_for_timeout(150)
                for r in routes:
                    err = None
                    try:
                        page.evaluate("(r) => { go(r); render(); }", r)
                        page.wait_for_timeout(60)
                    except Exception as e:
                        err = str(e)
                    rec = measure(page, 'route:%s@%s' % (r, mode), 'routes')
                    if err:
                        rec['call_error'] = err
                    M.append(rec)

            # ---------- B. 真实点击导航通道（8 个 .navbtn） ----------
            page.goto(uri, wait_until='load'); page.wait_for_timeout(900)
            navs = page.evaluate("""() => [...document.querySelectorAll('button.navbtn')].map((b,i)=>({i, oc:b.getAttribute('onclick')||'', t:(b.innerText||'').trim()}))""")
            vres['nav_buttons'] = navs
            for n in navs:
                err = None
                try:
                    page.locator('button.navbtn').nth(n['i']).click(timeout=3000)
                    page.wait_for_timeout(250)
                except Exception as e:
                    err = str(e)
                rec = measure(page, 'click-nav:%s' % (n['oc'] or n['t']), 'click_nav')
                if err:
                    rec['click_error'] = err
                M.append(rec)

            # ---------- C. 设计线真实点击流（含本轮唯一变更屏） ----------
            page.goto(uri, wait_until='load'); page.wait_for_timeout(900)
            a_flow = []
            def step(label, fn):
                err = None
                try:
                    fn(); page.wait_for_timeout(320)
                except Exception as e:
                    err = str(e)
                rec = measure(page, label, 'design_a_click', full=True)
                if err:
                    rec['click_error'] = err
                M.append(rec); a_flow.append({'step': label, 'error': err, 'textLen': rec.get('textLen'),
                                              'route': rec.get('route'), 'aTitle': rec.get('aTitle'),
                                              'contrastViolationsAll': rec.get('contrastViolationsAll')})
                return rec

            def enter_list():
                btn = page.get_by_role('button', name='机会管理', exact=True)
                try: btn.click(timeout=3000)
                except Exception: btn.press('Enter')
            step('A-click:机会管理(候选列表)', enter_list)
            step('A-click:#a-row-O002(列表选中)', lambda: page.locator('#a-row-O002').click())
            step('A-click:搜索无结果(空态)', lambda: page.locator('#a-search').fill('zzzz-no-match'))
            step('A-click:清空筛选', lambda: page.locator('.a-empty button').click())
            step('A-click:#a-row-O002(再选中)', lambda: page.locator('#a-row-O002').click())
            step('A-click:.a-preview .a-primary【本轮唯一变更屏】', lambda: page.locator('.a-preview .a-primary').click())
            step('A-click:.a-back(返回)', lambda: page.locator('.a-back').click())
            vres['a_flow'] = a_flow

            # ---------- D. 旧记录路由 openRecord（不在 titleMap 里） ----------
            err = None
            try:
                page.evaluate("() => { if (typeof setMode==='function') setMode('real'); }")
                page.wait_for_timeout(150)
                page.evaluate("() => { openRecord('O002'); }")
                page.wait_for_timeout(400)
            except Exception as e:
                err = str(e)
            rec = measure(page, 'openRecord(O002)@real', 'record_route', full=True)
            if err:
                rec['call_error'] = err
            M.append(rec)

            # ---------- E. 知识项真实点击（knowledge-record 合法入口） ----------
            err = None
            try:
                page.evaluate("() => { if (typeof setMode==='function') setMode('real'); }")
                page.wait_for_timeout(150)
                page.evaluate("() => { go('assets'); render(); }")
                page.wait_for_timeout(300)
                has = page.evaluate("() => !!document.querySelector('[onclick*=\"openKnowledge\"]')")
                if has:
                    page.locator('[onclick*="openKnowledge"]').first.click(timeout=3000)
                else:
                    page.evaluate("() => { openKnowledge('K001'); }")
                page.wait_for_timeout(400)
            except Exception as e:
                err = str(e)
            rec = measure(page, 'click:知识项 openKnowledge', 'knowledge', full=True)
            if err:
                rec['call_error'] = err
            M.append(rec)

            # ---------- F. 焦点与门禁自证 ----------
            vres['focus'] = page.evaluate(FOCUS_PROBE)
            vres['gate_selfproof'] = page.evaluate(MUTATION_CONTROL_PROBE)
            vres['lang'] = page.evaluate("document.documentElement.lang || ''")
            vres['title'] = page.title()

            # ---------- G. 证据截图 ----------
            shots = []
            def goto_home():
                # 必须重新载入：否则 home 这一张拍到的是上一段遗留的状态（曾把
                # 「知识项」页拍成 home，与 alist 重名）
                page.goto(uri, wait_until='load'); page.wait_for_timeout(700)
            for name, fn in [('home', goto_home), ('alist', enter_list),
                             ('adetail', lambda: (page.locator('#a-row-O002').click(), page.wait_for_timeout(300),
                                                  page.locator('.a-preview .a-primary').click()))]:
                try:
                    if fn:
                        fn(); page.wait_for_timeout(420)
                    sp = SHOTS / ('%s_%s.png' % (name, vname))
                    page.screenshot(path=str(sp))
                    shots.append(str(sp.relative_to(HERE)))
                except Exception as e:
                    shots.append('FAIL %s: %s' % (name, e))
            vres['screenshots'] = shots
            vres['console_errors_final'] = list(console_errors)

            results['viewports'][vname] = vres
            ctx.close()
        browser.close()

    out = HERE / ('gate_%s_file_nav.json' % TAG)
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding='utf-8')
    print('WROTE', out)
    return 0


if __name__ == '__main__':
    sys.exit(run())

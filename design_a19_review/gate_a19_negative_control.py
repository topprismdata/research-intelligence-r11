"""门禁的**文件级负控制**：一个从没失败过的门禁不是门禁。

对 A18.html 的**副本**注入四类缺陷，要求门禁逐条抓到；并证明**原件字节未动**。

注入的四类缺陷（每类对应门禁的一条断言）：
  M1 低对比文字   —— 往副本里追加一条 CSS，让详情页的一个次级标签变成近底色
  M2 路由渲染抛错 —— 改副本里**生效的那一个** `go()`，让 `map` 路由抛异常
  M3 console 错误 —— 往副本里追加 `console.error('__MUT_CONSOLE__')`
  M4 请求失败     —— 往副本里追加 `fetch('__mut_missing__.json')`

M1 需要在**详情屏**上量（.a-label 只在那屏出现），所以对照组与变异组都走同一条
真实点击路径进入详情屏。

同时验证：监听器（console / pageerror / requestfailed）**确实会触发**——这一点很关键：
本版 Playwright 的 `ConsoleMessage.type` 与 `Request.failure` 是 **property**，
写成方法调用会在监听器里抛 TypeError，计数器永远为空，于是「0 console error」
变成**空洞为真**（实测：未修前 A18 页面 0 条 console 消息，坏掉的处理器从未被触发）。

用法：python3 gate_negative_control.py
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gate_a18_file_nav as G          # noqa: E402  复用同一把尺

HERE = Path(__file__).resolve().parent
SRC = HERE.parent.parent / 'design_a18_review' / 'A18.html'
WORK = Path('/tmp/a18_gate_negative_control')
CHROME = G.CHROME

GO_LIVE = "function go(r){saveRecord();route=r;selected=null;render()}"
GO_LIVE_MUT = "function go(r){if(r==='map'){throw new Error('__MUT_ROUTE__');}saveRecord();route=r;selected=null;render()}"


def mutate(src_text):
    """返回 (变异文本, 各处是否注入成功)。只改副本。"""
    t = src_text
    out = {}
    # M1 低对比
    css = "<style>.a-label{color:#f7f8f9 !important}</style>"
    out['M1_low_contrast'] = True
    t = t.replace('</body>', css + '</body>', 1)
    # M2 路由抛错（只改生效的那一个 go）
    out['M2_route_throws'] = t.count(GO_LIVE) == 1
    t = t.replace(GO_LIVE, GO_LIVE_MUT, 1)
    # M3 console 错误 + M4 请求失败
    js = "<script>console.error('__MUT_CONSOLE__');fetch('__mut_missing__.json').catch(function(){});</script>"
    t = t.replace('</body>', js + '</body>', 1)
    out['M3_console_error'] = True
    out['M4_request_failure'] = True
    return t, out


def probe(page, uri):
    """走真实点击路径进入详情屏，量对比度；同时记录事件。"""
    console_errors, console_all, page_errors, failed = [], [], [], []
    page.on('console', lambda m: (console_all.append((m.type, m.text)),
                                   console_errors.append(m.text) if m.type == 'error' else None))
    page.on('pageerror', lambda e: page_errors.append(str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url + ' :: ' + (r.failure or '')))

    page.goto(uri, wait_until='load')
    page.wait_for_timeout(900)

    # 详情屏（真实点击）
    rec_err = None
    try:
        btn = page.get_by_role('button', name='机会管理', exact=True)
        try:
            btn.click(timeout=3000)
        except Exception:
            btn.press('Enter')
        page.wait_for_timeout(350)
        page.locator('#a-row-O002').click(timeout=3000)
        page.wait_for_timeout(300)
        page.locator('.a-preview .a-primary').click(timeout=3000)
        page.wait_for_timeout(450)
    except Exception as e:
        rec_err = str(e)
    detail = G.measure(page, 'detail', 'negative_control', full=True)

    # map 路由是否抛错
    map_err = None
    try:
        page.evaluate("(r) => { go(r); render(); }", 'map')
        page.wait_for_timeout(200)
    except Exception as e:
        map_err = str(e)
    return {
        'console_errors': console_errors, 'console_all': console_all,
        'page_errors': page_errors, 'request_failures': failed,
        'detail_violations': detail.get('contrastViolationsAll'),
        'detail_viol_signatures': detail.get('contrastWorst'),
        'detail_min_ratio': min([i['ratio'] for i in detail.get('contrastAll', [])] or [None]),
        'detail_error': rec_err,
        'map_route_error': map_err,
    }


def run():
    if not SRC.exists():
        print('MISSING', SRC)
        return 2
    orig_digest = hashlib.sha256(SRC.read_bytes()).hexdigest()
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    base_html = WORK / 'base.html'
    mut_html = WORK / 'mutant.html'
    base_html.write_bytes(SRC.read_bytes())
    mut_text, flags = mutate(SRC.read_text(encoding='utf-8'))
    mut_html.write_text(mut_text, encoding='utf-8')

    res = {'source': str(SRC), 'source_sha256_before': orig_digest, 'mutations': flags}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME)
        for tag, f in (('baseline', base_html), ('mutant', mut_html)):
            ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
            ctx.route('http**', lambda r: r.abort())
            pg = ctx.new_page()
            pg.set_default_timeout(5000)
            res[tag] = probe(pg, f.resolve().as_uri())
            ctx.close()
        browser.close()

    b, m = res['baseline'], res['mutant']
    checks = {
        'M1_contrast_detector_catches_file_mutation': (m['detail_violations'] or 0) > (b['detail_violations'] or 0),
        'M2_route_error_detector_catches_broken_route': (b['map_route_error'] is None and m['map_route_error'] is not None),
        'M3_console_detector_actually_fires': (not any('__MUT_CONSOLE__' in e for e in b['console_errors'])
                                               and any('__MUT_CONSOLE__' in e for e in m['console_errors'])),
        'M4_request_failure_detector_actually_fires': (len(m['request_failures']) > len(b['request_failures'])),
        'baseline_is_clean': (b['map_route_error'] is None and not b['console_errors'] and not b['request_failures']),
        'original_file_untouched': hashlib.sha256(SRC.read_bytes()).hexdigest() == orig_digest,
    }
    res['checks'] = checks
    res['all_passed'] = all(checks.values())
    res['source_sha256_after'] = hashlib.sha256(SRC.read_bytes()).hexdigest()

    (HERE / 'gate_negative_control.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print('WROTE', HERE / 'gate_negative_control.json')
    for k, v in checks.items():
        print('  %-48s %s' % (k, 'PASS' if v else 'FAIL'))
    print('  详情屏违规数  baseline=%s  mutant=%s' % (b['detail_violations'], m['detail_violations']))
    print('  详情屏最低比值 baseline=%s  mutant=%s' % (b['detail_min_ratio'], m['detail_min_ratio']))
    print('  mutant map_route_error=%s' % str(m['map_route_error'])[:120])
    print('  mutant console_errors=%s' % m['console_errors'][:2])
    print('  mutant request_failures=%s' % [x[:70] for x in m['request_failures'][:2]])
    print('  原件摘要前后一致: %s' % (res['source_sha256_before'] == res['source_sha256_after']))
    return 0 if res['all_passed'] else 1


if __name__ == '__main__':
    sys.exit(run())

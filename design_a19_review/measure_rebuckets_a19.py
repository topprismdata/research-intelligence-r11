"""A19 复桶复测仪：K / M / P **同尺**实测，产出复桶裁决的事实底座。

为什么要有这个
--------------
`a19_ledger.md` 原来的 C01 行把一条 **K 侧**主张判为 `candidate-specific`，依据是
「K 列表@1440 与 P 异 1397px ⇒ 候选侧形态」。这个推断是**错的**：那 1397px 全部来自
F2 的**颜色**改动（F3 改标签、F1 加空值守卫，都不动列表），而颜色**不可能**挪动链接的
落点。视图级「K≠P」被误当成了**特征级**「K≠P」。

本仪器的职责：把 6 组事实一次测全，让每一条分桶都有**可复算的数值**支撑，而不是靠
「看截图觉得是」。

测什么（K=A19 本轮候选 / M=A7 参考件 / P=A18 父候选，1440 为主，标签项在 390）
------------------------------------------------------------------------------
  1. C01：列表每行「查看证据 →」相对**行顶**的偏移（行内子行落点）⇒ 逐行图案
  2. A07：详情「关键证据与资格」六个证据区块落在几列 + `.a-facts` 的 display/列宽
  3. A05：逐条记录「原始值：」的渲染文本（含分隔符码位）⇒ K/M/P 是否逐条相同
  4. A04 / B04 / C09：正文是否出现原始字段名 `checked_on`
  5. A03 / A06 / B03 / B06 / C08：空态脚注的「…不表示符合资格」原文
  6. A08 / B08 / C05：390 端 `td[data-label]` 的带标签数

用法
----
    python3 measure_rebuckets_a19.py
产物：adjudication_rebucket_A19.json（本目录）
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
TARGETS = {'K': HERE / 'A19.html',          # 本轮候选
           'M': HERE / 'A7_baseline.html',  # 参考件（每轮同一份）
           'P': HERE / 'A18_parent.html'}  # 父候选

IDS_JS = r"""
() => [...document.querySelectorAll('#a-rows button.a-name')].map(b => b.id.replace(/^a-row-/, ''))
"""

# --- 1. 列表：逐行 link 相对行顶的偏移
LINK_PROBE = r"""
() => {
  const clean = (s) => (s||'').replace(/\s+/g,' ').trim();
  const trs = [...document.querySelectorAll('#a-rows tr')];
  const rows = trs.map(tr => {
    const a = tr.querySelector('.a-row-action'); if (!a) return null;
    const r = tr.getBoundingClientRect(), ar = a.getBoundingClientRect();
    return {off: Math.round(ar.top - r.top), linkX: Math.round(ar.x),
            rowTop: Math.round(r.top), rowH: Math.round(r.height)};
  }).filter(Boolean);
  const offs = rows.map(x => x.off);
  const counts = {}; offs.forEach(o => counts[o] = (counts[o]||0)+1);
  return {n: rows.length, offs, counts,
          distinctOffs: [...new Set(offs)].sort((p,q)=>p-q),
          offSpread: (()=>{const d=[...new Set(offs)].sort((p,q)=>p-q); return d.length?d[d.length-1]-d[0]:0;})(),
          linkXs: [...new Set(rows.map(x=>x.linkX))]};
}
"""

# --- 2. 详情：六区块列数 + .a-facts + grid children
DETAIL_PROBE = r"""
() => {
  const clean = (s) => (s||'').replace(/\s+/g,' ').trim();
  const cs = (el) => getComputedStyle(el);
  const out = {};
  const dg = document.querySelector('.a-detail-grid');
  out.hasGrid = !!dg;
  if (dg) {
    out.grid = {display: cs(dg).display, cols: cs(dg).gridTemplateColumns,
      children: [...dg.children].map(c => { const r = c.getBoundingClientRect();
        return {cls: c.className, x: Math.round(r.x), y: Math.round(r.y),
                w: Math.round(r.width), h: Math.round(r.height),
                alignSelf: cs(c).alignSelf}; })};
  }
  out.facts = [...document.querySelectorAll('.a-facts')].map(el => {
    const e = cs(el); const r = el.getBoundingClientRect();
    return {display: e.display, cols: e.gridTemplateColumns, kids: el.children.length,
            x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width),
            kidXs: [...el.children].map(k => Math.round(k.getBoundingClientRect().x))};
  });
  const LABELS = ['参赛主体资格','外部截止候选','日期口径','官方 / 登记来源','本轮复核概述','外部事件节点'];
  const blocks = [];
  for (const L of LABELS) {
    const el = [...document.querySelectorAll('.a-detail-grid *')].find(e => {
      const t = clean(e.textContent);
      return t.startsWith(L) && e.children.length === 0 && e.getBoundingClientRect().height > 0; });
    if (el) { const r = el.getBoundingClientRect();
      blocks.push({label: L, x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width)}); }
  }
  out.blocks = blocks;
  out.distinctX = [...new Set(blocks.map(b => b.x))];
  out.columnCount = out.distinctX.length;
  return out;
}
"""

# --- 3./4./5. 逐条记录：原始值渲染 + checked_on + 空态脚注
REC_PROBE = r"""
() => {
  const clean = (s) => (s||'').replace(/\s+/g,' ').trim();
  const body = clean(document.body.innerText);
  let rawValue = null, sepCode = null;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = walker.nextNode())) {
    const t = clean(n.nodeValue);
    if (t.includes('原始值') && !t.includes('原始时区')) {
      const i = t.indexOf('原始值');
      rawValue = t.slice(i, i + 44); sepCode = t.charCodeAt(i + 3);
    }
  }
  const i = body.indexOf('checked_on');
  return {rawValue, sepCode,
          hasCheckedOn: i >= 0,
          checkedOnCtx: i < 0 ? null : body.slice(Math.max(0, i-24), i+26)};
}
"""

EMPTY_PROBE = r"""
() => {
  const clean = (s) => (s||'').replace(/\s+/g,' ').trim();
  const body = clean(document.body.innerText);
  const i = body.indexOf('不表示符合资格');
  return {hasEmpty: !!document.querySelector('.a-empty'),
          caveat: i < 0 ? null : body.slice(Math.max(0, i-24), i+30)};
}
"""

# --- 6. 390 端字段标签
LABEL_PROBE = r"""
() => {
  const tds = [...document.querySelectorAll('td')];
  const labelled = tds.filter(t => t.hasAttribute('data-label'));
  return {tds: tds.length, labelled: labelled.length,
          sample: labelled.slice(0,2).map(t => t.getAttribute('data-label'))};
}
"""


def sweep_side(p, b, tgt):
    """一页里跑完该侧的全部测量。"""
    out = {}
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.goto(tgt.as_uri())
    pg.wait_for_timeout(600)
    pg.evaluate("(r)=>{go(r);render()}", 'opportunities')
    pg.wait_for_timeout(300)
    out['links'] = pg.evaluate(LINK_PROBE)
    ids = pg.evaluate(IDS_JS)
    per = {}
    for oid in ids:
        pg.evaluate("(i)=>{A_detail(i)}", oid)
        pg.wait_for_timeout(80)
        per[oid] = pg.evaluate(REC_PROBE)
    out['records'] = per
    # 详情布局：打开第一条记录的详情
    pg.evaluate("()=>{const b=document.querySelector('.a-row-action'); if(b) b.click();}")
    pg.wait_for_timeout(400)
    out['detail'] = pg.evaluate(DETAIL_PROBE)
    # 空态脚注
    pg.evaluate("(r)=>{go(r);render()}", 'opportunities')
    pg.wait_for_timeout(200)
    pg.evaluate("()=>{try{filters.q='zzz-no-such-record';A_filter();}catch(e){}}")
    pg.wait_for_timeout(400)
    out['empty'] = pg.evaluate(EMPTY_PROBE)
    ctx.close()
    # 390 端标签
    ctx2 = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
    pg2 = ctx2.new_page()
    pg2.goto(tgt.as_uri())
    pg2.wait_for_timeout(600)
    pg2.evaluate("(r)=>{go(r);render()}", 'opportunities')
    pg2.wait_for_timeout(300)
    out['labels390'] = pg2.evaluate(LABEL_PROBE)
    ctx2.close()
    return out


def verdicts(res):
    """由实测值推出裁决事实（不改测量，只做断言）。"""
    v = {}
    kp = res['K']['links']['offs']
    pm = res['M']['links']['offs']
    v['C01'] = {
        'K_pattern': kp, 'M_pattern': pm,
        'K_equals_P': kp == res['P']['links']['offs'],
        'K_equals_M': kp == pm,
        'K_distinctOffs': res['K']['links']['distinctOffs'],
        'M_distinctOffs': res['M']['links']['distinctOffs'],
        'K_counts': res['K']['links']['counts'],
        'M_counts': res['M']['links']['counts'],
        'K_offSpread': res['K']['links']['offSpread'],
        'M_offSpread': res['M']['links']['offSpread'],
        'M_minus_K_per_row': [m - k for m, k in zip(pm, kp)],
    }
    v['A07'] = {s: {'columnCount': res[s]['detail']['columnCount'],
                    'factsDisplay': [f['display'] for f in res[s]['detail']['facts']],
                    'factsCols': [f['cols'] for f in res[s]['detail']['facts']],
                    'leftCardH': (res[s]['detail']['grid']['children'][0]['h']
                                  if res[s]['detail'].get('grid') else None),
                    'leftAlign': (res[s]['detail']['grid']['children'][0]['alignSelf']
                                  if res[s]['detail'].get('grid') else None)}
            for s in ('K', 'M', 'P')}
    rawmap = {s: {oid: d['rawValue'] for oid, d in res[s]['records'].items()} for s in ('K', 'M', 'P')}
    v['A05'] = {'K_equals_M': rawmap['K'] == rawmap['M'],
                'K_equals_P': rawmap['K'] == rawmap['P'],
                'halfwidth_colon_records': {s: sorted(
                    o for o, d in rawmap[s].items() if d and ':' in d) for s in ('K', 'M', 'P')},
                'sample_O002': {s: rawmap[s].get('O002') for s in ('K', 'M', 'P')}}
    v['checked_on'] = {s: sum(1 for d in res[s]['records'].values() if d['hasCheckedOn'])
                       for s in ('K', 'M', 'P')}
    v['empty_caveat'] = {s: res[s]['empty']['caveat'] for s in ('K', 'M', 'P')}
    v['labels390'] = {s: res[s]['labels390'] for s in ('K', 'M', 'P')}
    return v


def main():
    res = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        for label, tgt in TARGETS.items():
            res[label] = sweep_side(p, b, tgt)
            print(f'  measured {label}')
        b.close()
    v = verdicts(res)
    out = HERE / 'adjudication_rebucket_A19.json'
    out.write_text(json.dumps({'measures': res, 'verdicts': v},
                              ensure_ascii=False, indent=1), encoding='utf-8')
    print('WROTE', out)

    print('\n=== 裁决事实 ===')
    c = v['C01']
    print(f'  C01: K_equals_P={c["K_equals_P"]}  K_equals_M={c["K_equals_M"]}')
    print(f'       K distinctOffs={c["K_distinctOffs"]} counts={c["K_counts"]} spread={c["K_offSpread"]}')
    print(f'       M distinctOffs={c["M_distinctOffs"]} counts={c["M_counts"]} spread={c["M_offSpread"]}')
    print(f'  A07: ' + ' '.join(f'{s}:cols={v["A07"][s]["columnCount"]}'
                              f',facts={v["A07"][s]["factsDisplay"]}'
                              f',leftH={v["A07"][s]["leftCardH"]}' for s in ('K', 'M', 'P')))
    print(f'  A05: K==M {v["A05"]["K_equals_M"]}  K==P {v["A05"]["K_equals_P"]}  '
          f'O002={v["A05"]["sample_O002"]["K"]!r}')
    print(f'  checked_on 条数: {v["checked_on"]}')
    print(f'  空态脚注:')
    for s in ('K', 'M', 'P'):
        print(f'      {s}: {v["empty_caveat"][s]!r}')
    print(f'  390 端标签: ' + ' '.join(
        f'{s}:{v["labels390"][s]["labelled"]}/{v["labels390"][s]["tds"]}' for s in ('K', 'M', 'P')))
    return 0


if __name__ == '__main__':
    sys.exit(main())

"""Adjudicate the three A13 advisors' K-specific deductions against the DOM.

Each item = one advisor claim; measure it, then classify it
(real / misattributed / by-design). No screenshot reading.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

ROOT = Path('/tmp/roi-a9-x')
SRC = (ROOT / 'A13.html').read_text()

LIST_JS = r'''
()=>{
  const lines=(el)=>{const n=el.firstChild;if(!n||n.nodeType!==3)return 0;
    const byTop={};for(let k=0;k<n.length;k++){const r=document.createRange();r.setStart(n,k);r.setEnd(n,k+1);
      const rc=r.getBoundingClientRect();if(!rc.height)continue;const key=Math.round(rc.top);(byTop[key]=byTop[key]||[]).push(n.data[k]);}
    return Object.keys(byTop).length;};
  const names=[...document.querySelectorAll('#a-rows .a-name')];
  const nexts=[...document.querySelectorAll('#a-rows .a-row-next')];
  const acts=[...document.querySelectorAll('#a-rows .a-row-action')];
  const ownLine=acts.map(a=>{const sub=a.closest('td').querySelector('.a-sub');
    if(!sub)return null;const ra=a.getBoundingClientRect(),rs=sub.getBoundingClientRect();return ra.top>=rs.bottom-1;});
  const foot=document.querySelector('.a-foot');
  const body=document.getElementById('body');
  const bfoot=body?body.getBoundingClientRect():null;
  // the boundary footnote: which element carries 资格待确认不表示符合资格
  let footText=null,footRect=null;
  for(const el of document.querySelectorAll('.a-page *')){
    if(el.children.length===0 && (el.textContent||'').includes('资格待确认不表示符合资格')){
      const r=el.getBoundingClientRect();footText=el.textContent.trim().slice(0,40);footRect=[Math.round(r.top),Math.round(r.bottom)];break;}
  }
  return {
    titleLines:{max:Math.max(...names.map(lines)),over2:names.filter(e=>lines(e)>2).length,over1:names.filter(e=>lines(e)>1).length},
    nextClamped:nexts.filter(e=>e.scrollHeight-e.clientHeight>2).length,
    nextTotal:nexts.length,
    nextMaxOverflow:Math.max(...nexts.map(e=>e.scrollHeight-e.clientHeight)),
    actionOwnLine:{own:ownLine.filter(x=>x===true).length,inline:ownLine.filter(x=>x===false).length,total:ownLine.length},
    footBottom:foot?Math.round(foot.getBoundingClientRect().bottom):null,
    vh:innerHeight,
    footBelowFold:foot?foot.getBoundingClientRect().bottom>innerHeight:null,
    boundaryFootnote:footText?{text:footText,rect:footRect,belowFold:footRect[1]>innerHeight}:null,
    bodyScrollable:body?body.scrollHeight-body.clientHeight:null,
    rowHeights:[...new Set([...document.querySelectorAll('#a-rows tbody tr')].map(tr=>Math.round(tr.getBoundingClientRect().height)))].sort((a,b)=>a-b),
  };
}
'''

DETAIL_JS = r'''
()=>{
  const dc=document.querySelector('.a-detail-content');
  if(!dc) return null;
  const cs=getComputedStyle(dc);
  const kids=[...dc.children].map(k=>{const r=k.getBoundingClientRect();
    return {cls:(k.className||'').toString().slice(0,26),text:(k.textContent||'').trim().slice(0,18),
            x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width)};});
  // the 打开本地记录查询 button and the 市场状态 field
  const btn=[...document.querySelectorAll('.a-detail-content button, .a-detail-content a')].find(b=>(b.textContent||'').includes('打开本地记录查询'));
  const blocks=[...document.querySelectorAll('.a-detail-content .a-block')].map(b=>({dt:(b.querySelector('dt')||{}).textContent||'',y:Math.round(b.getBoundingClientRect().top),bottom:Math.round(b.getBoundingClientRect().bottom)}));
  let binfo=null;
  if(btn){const r=btn.getBoundingClientRect();
    const bt=btn.closest('.a-block')||btn.parentElement;
    const prev=bt&&bt.previousElementSibling;
    binfo={x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),
           parentCls:(bt.className||'').toString().slice(0,26),
           prevDt:prev?((prev.querySelector&&prev.querySelector('dt')||{}).textContent||''):null,
           prevBottom:prev?Math.round(prev.getBoundingClientRect().bottom):null,
           gapToPrev:prev?Math.round(r.top-prev.getBoundingClientRect().bottom):null};}
  const body=document.getElementById('body');
  return {gridCols:cs.gridTemplateColumns,gridRows:cs.gridTemplateRows,kids,blocks,
          button:binfo,bodyScroll:body?body.scrollHeight-body.clientHeight:null,vh:innerHeight};
}
'''

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    for width, height in [(1440, 900), (1024, 768), (390, 844)]:
        c = b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=1)
        p = c.new_page(); p.set_default_timeout(6000)
        p.route('http**', lambda r: r.abort())
        p.goto('about:blank'); p.set_content(SRC, wait_until='load')
        p.locator('.a-topline button').first.focus(); p.keyboard.press('Enter')
        p.wait_for_selector('.a-table')
        lst = p.evaluate(LIST_JS)
        p.locator('#a-row-O002').click(); p.wait_for_timeout(200)
        p.locator('.a-preview .a-primary').click(); p.wait_for_timeout(400)
        det = p.evaluate(DETAIL_JS)
        print(f"===== {width}x{height} =====")
        print("LIST:", json.dumps(lst, ensure_ascii=False))
        print("DETAIL:", json.dumps(det, ensure_ascii=False)[:1400])
        c.close()
    b.close()

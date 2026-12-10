"""Measure the advisor-reported '·' at line start (and any other line-start
punctuation) across every text cell of the candidate list."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, sys

ROOT = Path('/tmp/roi-a9-x')

JS = r'''
()=>{
  const out=[];
  document.querySelectorAll('#a-rows td, #a-rows td *').forEach(el=>{
    const node=el.firstChild;
    if(!node||node.nodeType!==3) return;
    const txt=node.data;
    if(!txt.trim()) return;
    const box=el.getBoundingClientRect();
    const limit=box.top+el.clientHeight;
    const byTop={};
    for(let k=0;k<txt.length;k++){
      const r=document.createRange();r.setStart(node,k);r.setEnd(node,k+1);
      const rect=r.getBoundingClientRect();
      if(!rect.height) continue;
      const key=Math.round(rect.top);
      (byTop[key]=byTop[key]||[]).push(txt[k]);
    }
    const keys=Object.keys(byTop).map(Number).sort((a,b)=>a-b);
    for(const k of keys){
      if(k>=limit-1) continue;               // clipped line: not visible
      const line=byTop[k].join('');
      const first=(line.trim()[0]||'');
      if(first && '·・•—…‧'.includes(first))
        out.push({cls:(el.className||'').toString().slice(0,18),cell:el.closest('td')?el.closest('td').cellIndex+1:null,first,line:line.trim().slice(0,34)});
    }
  });
  return out;
}
'''

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    for name in ['A12', 'A13']:
        src = (ROOT / f'{name}.html').read_text()
        for width, height in [(1440, 900), (1024, 768), (390, 844)]:
            c = b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=1)
            p = c.new_page(); p.set_default_timeout(6000)
            p.route('http**', lambda r: r.abort())
            p.goto('about:blank'); p.set_content(src, wait_until='load')
            p.locator('.a-topline button').first.focus(); p.keyboard.press('Enter')
            p.wait_for_selector('.a-table')
            hits = p.evaluate(JS)
            print(f"{name} {width}x{height}: {len(hits)} dot-line-starts")
            for h in hits[:6]:
                print("   ", json.dumps(h, ensure_ascii=False))
            c.close()
    b.close()

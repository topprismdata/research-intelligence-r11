"""Build A16 = A15 + two changes (A15 bytes never touched).

Owner reopened the frozen Design A line on 2026-12-07 for ONE round. The
closeout (design_a15_review/Review.md §8) prescribes the order: "#19 first".
So this round does:

CHANGE 1 (the mandated one) - #19, the dangling separator at line end.
  Measured (not assumed):
    * A15 @1024: 3 titles END with '·' (O016, O017, O024).
    * frozen reference A7 @1024: the SAME defect on O016, O017 (2 of them).
      => O024 is candidate-specific (introduced by the A14 word-joiner that
      forbids a break BEFORE '·' and thereby pushes the break AFTER '·');
      O016/O017 are a shared trait of the reference file itself.
    * the defect is not only in the list: the preview panel heading shows it
      too (O016 @1024).
    * counterfactual, measured in the browser: binding the separator with
      NBSP on BOTH sides removes every trailing/leading '·' at 1440/1024/390
      and clips nothing horizontally.
  Implementation: one binding function used at EVERY visible name render site
  (list button text, preview heading text, record H1). The tooltip attribute
  keeps the raw name.
  The old rule (U+2060 word-joiner before '·') is REMOVED, not kept next to
  the new one - it is what produced the trailing separator.

CHANGE 2 - the vertical slice, integrated into the console.
  The console's business Agent rail stays local-rule / non-LLM (frozen copy,
  frozen criterion CHROME_no_raw_tokens would break on raw field tokens).
  The REAL read-only OMP session lives in a separate MACHINE surface mounted
  OUTSIDE #app, so raw receipts (which contain raw field tokens such as
  checked_on) can never enter the business surface. It is shown only when the
  page is served by the local bridge (token present); opened from file:// the
  launcher does not exist, because a control that cannot work in this runtime
  is noise, and the nav footer keeps saying "OMP 未连接".
  The footer line is made conditional so it can never claim "not connected"
  while the execution end IS connected.

Build discipline (enumerated replacements, expected hit counts asserted,
payload literals round-tripped through repr, byte-scope proof).
"""
from pathlib import Path
import re
import hashlib

SRC = Path('/tmp/roi-a9-x/A15.html')
OUT = Path('/tmp/roi-a9-x/A16.html')

a15 = SRC.read_text(encoding='utf-8')

# ------------------------------------------------------- the two edits
# CHANGE 1a: the binding function itself.
OLD_TITLE = "const A_title=s=>E(s).replace(/(\\s)·/g,'$1\\u2060·');"
NEW_TITLE = "const A_title=s=>E(s).replace(/ · /g,'\\u00A0·\\u00A0');"

# CHANGE 1b: the preview panel heading (raw name -> bound name).
OLD_PREVIEW = '<h2 title="${E(o.name)}">${E(o.name)}</h2>'
NEW_PREVIEW = '<h2 title="${E(o.name)}">${A_title(o.name)}</h2>'

# CHANGE 1c: the record detail H1 (raw name -> bound name).
OLD_DETAIL = ("A_heading('RESEARCH INTELLIGENCE / 03 · '+E(o.opportunity_id),"
               "E(o.name),")
NEW_DETAIL = ("A_heading('RESEARCH INTELLIGENCE / 03 · '+E(o.opportunity_id),"
               "A_title(o.name),")

# CHANGE 2a: the execution-end truthfulness line in the footer.
OLD_FOOT = ("document.querySelector('.navfoot').innerHTML='DESIGN A · R12<br>"
            "独立预览 / 只读<br>OMP 未连接';")
NEW_FOOT = ("document.querySelector('.navfoot').innerHTML=O_BRIDGE"
            "?('DESIGN A · R12<br>独立预览 / 只读<br>执行端已连接（本地桥接）')"
            ":('DESIGN A · R12<br>独立预览 / 只读<br>OMP 未连接');")

# CHANGE 2b: the bridge token + bridge flag, defined next to the binding
# function so the footer replacement above can use it.
OLD_TITLE_LINE_END = NEW_TITLE
NEW_TITLE_LINE_END = NEW_TITLE + (
    "\nconst O_BRIDGE_TOKEN='__BRIDGE_TOKEN__';"
    # The bridge substitutes the literal __BRIDGE_TOKEN__. The self-check below
    # must NOT contain that literal, or the substitution would also rewrite the
    # comparison and the flag would invert. Split it so it cannot match.
    "const O_BRIDGE=!!O_BRIDGE_TOKEN&&O_BRIDGE_TOKEN!==['__BRIDGE','_TOKEN__'].join('');")

# CHANGE 2c: the machine console (JS), appended after the style payload.
OLD_STYLE_TAIL = ';document.head.appendChild(A8_style);'
NEW_STYLE_TAIL = OLD_STYLE_TAIL + "\n" + (r'''
/* --- A16: machine console for a real read-only OMP session ------------ */
/* Mounted OUTSIDE #app on purpose: raw receipts contain raw field tokens */
/* (checked_on and friends); the business surface must stay token-free    */
/* (frozen criterion CHROME_no_raw_tokens). The business Agent rail keeps */
/* its local-rule / non-LLM behaviour and its own copy.                    */
(function(){
  if(!O_BRIDGE) return;                    /* served from file:// -> no launcher */
  const AUTH={'X-Bridge-Token':O_BRIDGE_TOKEN};
  const mk=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e;};
  const host=document.createElement('div');
  host.className='omp-session-host';
  const launch=mk('button','omp-session-launch','真实只读会话');
  launch.type='button';
  launch.setAttribute('aria-label','发起一次真实 OMP 只读会话');
  launch.title='对当前选中候选发起一次真实 OMP 只读会话（消耗正式模型额度，单会话上限 $0.50）';
  const panel=mk('section','omp-session-panel');
  panel.setAttribute('aria-label','真实 OMP 只读会话 · 机器回执面');
  panel.hidden=true;
  panel.innerHTML=
    '<div class="omp-session-head"><b>真实 OMP 只读会话</b>'+
    '<button type="button" class="omp-session-close" aria-label="关闭会话面板">×</button></div>'+
    '<p class="omp-session-note">只读 · 不生成提案 · 不授权 · 不执行 · 不写业务数据。每次会话消耗正式模型额度（单会话上限 $0.50）；子会话运行在独立 OMP profile（roi-slice）。</p>'+
    '<div class="omp-session-target" id="omp-session-target">目标：未选择候选</div>'+
    '<div class="omp-session-actions">'+
    '<button type="button" id="omp-session-start" class="omp-session-primary">发起只读会话</button>'+
    '<button type="button" id="omp-session-abort" disabled>取消会话</button>'+
    '<a id="omp-session-log" href="#" hidden>下载原始回执 JSONL</a></div>'+
    '<div class="omp-session-status" id="omp-session-status">未开始</div>'+
    '<div class="omp-session-meta" id="omp-session-meta"></div>'+
    '<div class="omp-session-answer" id="omp-session-answer" hidden></div>'+
    '<div class="omp-session-reads" id="omp-session-reads" hidden></div>'+
    '<pre class="omp-session-frames" id="omp-session-frames"></pre>';
  host.appendChild(launch); host.appendChild(panel);
  document.body.appendChild(host);
  const el=id=>document.getElementById(id);
  const frames=el('omp-session-frames');
  let ES=null, SID=null;
  function target(){
    try{ if(typeof A_rec==='function'){const o=A_rec();if(o)return o;} }catch(e){}
    try{ if(typeof selected!=='undefined'&&selected&&typeof byid==='function'){const o=byid(selected);if(o)return o;} }catch(e){}
    return null;
  }
  function paint(){
    const o=target();
    el('omp-session-target').textContent='目标：'+(o?o.opportunity_id+' · '+o.name:'未选择候选');
    el('omp-session-start').disabled=!o||!!ES;
  }
  launch.addEventListener('click',()=>{panel.hidden=false;paint();el('omp-session-start').focus();});
  el('omp-session-start').addEventListener('click',async()=>{
    const o=target(); if(!o) return;
    el('omp-session-start').disabled=true; el('omp-session-abort').disabled=false;
    frames.textContent=''; el('omp-session-answer').hidden=true; el('omp-session-answer').textContent='';
    el('omp-session-reads').hidden=true; el('omp-session-reads').textContent='';
    el('omp-session-log').hidden=true; el('omp-session-meta').textContent='';
    el('omp-session-status').textContent='启动中…'; el('omp-session-status').className='omp-session-status';
    let r,data;
    try{
      r=await fetch('/api/session',{method:'POST',headers:Object.assign({'Content-Type':'application/json'},AUTH),
        body:JSON.stringify({opportunity_id:o.opportunity_id})});
      data=await r.json();
    }catch(e){ el('omp-session-status').textContent='启动失败：'+e.message; el('omp-session-status').className='omp-session-status err'; el('omp-session-start').disabled=false; el('omp-session-abort').disabled=true; return; }
    if(!r.ok){ el('omp-session-status').textContent='启动失败：'+(data.error||r.status); el('omp-session-status').className='omp-session-status err'; el('omp-session-start').disabled=false; el('omp-session-abort').disabled=true; return; }
    SID=data.session_id;
    el('omp-session-meta').textContent='session '+SID+' · 模型 '+data.state.model+' · cwd '+data.state.cwd;
    const link=el('omp-session-log'); link.href='/api/session/'+SID+'/log?token='+encodeURIComponent(O_BRIDGE_TOKEN); link.hidden=false;
    ES=new EventSource('/api/session/'+SID+'/events?token='+encodeURIComponent(O_BRIDGE_TOKEN));
    ES.onmessage=ev=>{
      const msg=JSON.parse(ev.data); const f=msg.frame||{}; const st=msg.state||{};
      frames.textContent+='['+(f.type||'?')+'] '+JSON.stringify(f).slice(0,600)+'\n';
      frames.scrollTop=frames.scrollHeight;
      if(st.read_paths&&st.read_paths.length) el('omp-session-reads').textContent='已读路径：'+st.read_paths.join(' · ');
      if(st.answer){ el('omp-session-answer').hidden=false; el('omp-session-answer').textContent=st.answer; }
      if(f.type==='prompt_result'){ el('omp-session-status').textContent='终态：'+(f.status||'unknown')+' · settled='+f.sessionSettled; el('omp-session-status').className='omp-session-status '+(f.status==='completed'?'ok':'err'); if(ES){ES.close();ES=null;} el('omp-session-start').disabled=false; el('omp-session-abort').disabled=true; }
      if(f.type==='message_end'&&f.message&&f.message.role==='assistant'&&f.message.stopReason==='error'){ el('omp-session-status').textContent='provider 错误：'+(f.message.errorMessage||'未知'); el('omp-session-status').className='omp-session-status err'; }
    };
    ES.onerror=()=>{ if(ES){ES.close();ES=null;} el('omp-session-start').disabled=false; el('omp-session-abort').disabled=true; };
  });
  el('omp-session-abort').addEventListener('click',async()=>{
    if(!SID) return;
    el('omp-session-status').textContent='取消中…';
    try{ await fetch('/api/session/'+SID+'/abort',{method:'POST',headers:Object.assign({'Content-Type':'application/json'},AUTH),body:'{}'}); }
    catch(e){ el('omp-session-status').textContent='取消失败：'+e.message; }
  });
  panel.querySelector('.omp-session-close').addEventListener('click',()=>{panel.hidden=true;launch.focus();});
  paint();
})();
''').strip()

# ------------------------------------------------------------- CSS payload
CSS_ADDITION = (
    '/* --- A16: machine console for the real read-only OMP session ------ */\n'
    '/* Scoped to .omp-session-* names: no effect on the business surface.  */\n'
    '.omp-session-host{position:fixed;left:224px;bottom:14px;z-index:40;'
    'font:12px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC",sans-serif}\n'
    '@media(max-width:900px){.omp-session-host{left:78px}}\n'
    '.omp-session-launch{font:inherit;font-weight:650;color:#fff;background:#176590;'
    'border:1px solid #176590;border-radius:6px;padding:7px 13px;cursor:pointer;'
    'box-shadow:0 2px 8px #0d2b3a2e}\n'
    '.omp-session-launch:hover{background:#135476}\n'
    '.omp-session-panel{position:fixed;left:224px;right:24px;bottom:14px;max-height:78vh;'
    'overflow:auto;background:#101c26;color:#cfe0ea;border:1px solid #22394a;'
    'border-radius:8px;padding:13px 15px;box-shadow:0 12px 34px #06131f3d;display:none}\n'
    '.omp-session-panel:not([hidden]){display:block}\n'
    '@media(max-width:900px){.omp-session-panel{left:78px;right:12px}}\n'
    '.omp-session-head{display:flex;align-items:center;gap:10px;margin-bottom:6px}\n'
    '.omp-session-head b{font-size:13px;color:#eaf3f8}\n'
    '.omp-session-close{margin-left:auto;font:inherit;font-size:16px;line-height:1;'
    'background:none;border:0;color:#8ea9b9;cursor:pointer;padding:2px 6px}\n'
    '.omp-session-note{margin:0 0 8px;color:#93aec0;font-size:12px}\n'
    '.omp-session-target{font-size:12px;color:#cfe0ea;margin-bottom:8px}\n'
    '.omp-session-actions{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:8px}\n'
    '.omp-session-actions button{font:inherit;padding:6px 12px;border-radius:6px;'
    'border:1px solid #2c4b60;background:#16293a;color:#dbe9f2;cursor:pointer}\n'
    '.omp-session-actions button:disabled{opacity:.5;cursor:not-allowed}\n'
    '.omp-session-actions .omp-session-primary{background:#1d6f96;border-color:#1d6f96;color:#fff;font-weight:650}\n'
    '.omp-session-actions a{color:#7fc7e8;font-size:12px}\n'
    '.omp-session-status{font-size:12px;color:#9db6c6;margin-bottom:6px}\n'
    '.omp-session-status.ok{color:#63c8a8}\n'
    '.omp-session-status.err{color:#e08a86}\n'
    '.omp-session-meta{font:11px ui-monospace,SFMono-Regular,Menlo,monospace;color:#7f9bad;margin-bottom:6px;word-break:break-all}\n'
    '.omp-session-answer{background:#122a22;border:1px solid #24463c;border-radius:6px;'
    'padding:9px 11px;margin-bottom:8px;color:#d8ece2;white-space:pre-wrap;word-break:break-word}\n'
    '.omp-session-reads{font:11px ui-monospace,SFMono-Regular,Menlo,monospace;color:#8fb6c9;margin-bottom:6px;word-break:break-all}\n'
    '.omp-session-frames{background:#0b141c;color:#bdd2df;font:11px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;'
    'padding:10px;margin:0;max-height:34vh;overflow:auto;border-radius:6px;white-space:pre-wrap;word-break:break-word}\n'
)

# --------------------------------------------------------------- assemble
out = a15

for old, new, tag in [
    (OLD_TITLE, NEW_TITLE_LINE_END, 'title-binding'),
    (OLD_PREVIEW, NEW_PREVIEW, 'preview-heading'),
    (OLD_DETAIL, NEW_DETAIL, 'detail-heading'),
    (OLD_FOOT, NEW_FOOT, 'footer-truthfulness'),
]:
    n = out.count(old)
    assert n == 1, f'{tag}: expected 1 occurrence, found {n}'
    out = out.replace(old, new, 1)

n = out.count(OLD_STYLE_TAIL)
assert n == 1, f'style tail: expected 1 occurrence, found {n}'
out = out.replace(OLD_STYLE_TAIL, NEW_STYLE_TAIL, 1)

# the CSS payload literal (Python repr round-trip, per build discipline)
ms = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', out, re.S))
assert len(ms) == 2, 'expected exactly two script blocks'
script2 = ms[1].group(1)

m = re.search(r'(A8_style\.textContent=)(.*?)(;document\.head\.appendChild)', script2, re.S)
assert m, 'A8_style CSS literal not found'
old_literal = m.group(2)
assert old_literal.startswith("'") and old_literal.endswith("'"), 'unexpected literal form'
css = old_literal[1:-1].replace('\\n', '\n')
assert repr(css) == old_literal, 'payload decode is not lossless (repr round-trip mismatch)'

# the payload header must describe the A16 payload
old_header = ('/* A15 payload - ROI R12 A-iteration.\n'
              '   Base: A14 (detail reading order column-major, single-column right rail,\n'
              '   title word-joiner) + one candidate-specific defect fixed:\n'
              '   - below 600px the detail H1 is 22px (A7 parity) so the record title\n'
              '     stays on one line at 390px; the list H1 is untouched.\n'
              '   Retained from A14/A13/A10: empty-state placeholder, 3-line next-step\n'
              '   clamp, word-break:normal, col-3 text-wrap:balance, 2px/-2px inset focus\n'
              '   ring, scroll-margin, return-focus, chrome density, filter bar, tokens. */')
new_header = ('/* A16 payload - ROI R12 A-iteration (2026-12-07, one reopened round).\n'
              '   Base: A15 (frozen) + two changes:\n'
              '   1. the candidate separator is bound with NBSP on BOTH sides\n'
              '      (U+2060 word-joiner removed): measured on the live page, the\n'
              '      dangling trailing \'·\' goes 3 -> 0 at 1440/1024/390 with no\n'
              '      horizontal clipping, on every visible name render site.\n'
              '   2. the machine console for a real read-only OMP session, mounted\n'
              '      OUTSIDE #app so raw receipts never enter the business surface.\n'
              '   Retained from A15/A14/A13/A10: empty-state placeholder, 3-line next-step\n'
              '   clamp, word-break:normal, col-3 text-wrap:balance, 2px/-2px inset focus\n'
              '   ring, scroll-margin, return-focus, chrome density, filter bar, tokens. */')
assert css.count(old_header) == 1, 'A15 payload header not found exactly once'
css = css.replace(old_header, new_header)
css = css.rstrip('\n') + '\n' + CSS_ADDITION
new_literal = repr(css)
script2 = script2.replace(old_literal, new_literal, 1)
out = out[:ms[1].start(1)] + script2 + out[ms[1].end(1):]

# ------------------------------------------------------- data-side assertion
# every name that carries a separator must be in the ' · ' form the binding
# handles; otherwise the fix would silently skip a title.
import json
dblob = out[out.index('const D=') + len('const D='):]
data, _ = json.JSONDecoder().raw_decode(dblob)
names = [o['name'] for o in data['seed']['opportunities']]
sep_names = [n for n in names if '·' in n]
assert sep_names, 'expected names with a separator'
for n in sep_names:
    assert ' · ' in n, f'separator is not in the bound form: {n!r}'
    assert n.count(' · ') == n.count('·'), f'separator count mismatch: {n!r}'
print('separator names  :', len(sep_names), [n.split(' · ')[0] for n in sep_names])

# ------------------------------------------------------------ assertions
assert '⁠' not in out, 'the U+2060 word-joiner must be gone'
assert out.count("A_title(o.name)") == 3, 'all three visible name sites must use the binding'
assert 'const O_BRIDGE=' in out
assert 'omp-session-host' in out

# ------------------------------------------------------ byte-scope proof
# The script-block boundaries must be located independently in BOTH files:
# script #2 grew (CSS payload + JS), so its end offset differs by design.
ms_a15 = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', a15, re.S))
ms_out = list(re.finditer(r'<script\b[^>]*>(.*?)</script>', out, re.S))
assert len(ms_a15) == 2 and len(ms_out) == 2
assert out[:ms_out[1].start(1)] == a15[:ms_a15[1].start(1)], 'bytes before script #2 changed'
assert out[ms_out[1].end(1):] == a15[ms_a15[1].end(1):], 'bytes after script #2 changed'
assert ms_out[0].group(1) == ms_a15[0].group(1), 'script #1 must stay byte-identical'
assert out != a15

OUT.write_text(out, encoding='utf-8')
print('A15 sha256', hashlib.sha256(a15.encode()).hexdigest())
print('A16 sha256', hashlib.sha256(out.encode()).hexdigest())
print('script #1 byte-identical   : YES')
print('bytes outside script #2     : IDENTICAL')
print('CSS additions              : 1 block (.omp-session-*)')
print('JS additions               : 1 IIFE (machine console)')
print('name render sites bound    : 3 (list button, preview h2, detail H1)')

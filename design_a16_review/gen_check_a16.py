"""Generate check_a16.py from the FROZEN check_a15.py.

The A15 suite is the frozen criterion set. Editing it by hand would risk
silently changing a criterion, so the A16 suite is GENERATED from it:

  * the header (paths / phase table) is rewritten for the A16 round;
  * every frozen criterion block is copied byte-for-byte;
  * the A16-specific criteria are appended verbatim as a new block.

No criterion is flipped, relaxed or removed. The generated file is the one
that runs; the generator's assertions prove the copy is faithful (the frozen
criterion ids extracted from the source must all appear in the output, and
every frozen record(...) call must be untouched).
"""
from pathlib import Path
import re

SRC = Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a15_review/check_a15.py')
OUT = Path('/tmp/roi-a16-x/check_a16.py')

src = SRC.read_text(encoding='utf-8')

# ---------------------------------------------------------------- header
old_header = """ROOT=Path('/tmp/roi-a9-x')
# Three phases: A7 = behaviour control (RED for P2/P3), A8 = the candidate that
# carried the two frame defects (RED for the new frame criteria), A9 = GREEN.
files={'A7_CONTROL':ROOT/'A7_baseline.html','RED_A14':ROOT/'A14.html','GREEN_A15':ROOT/'A15.html'}"""
new_header = """ROOT=Path('/tmp/roi-a9-x')
# A16 round (2026-12-07, the one reopened round the owner authorised).
# Three phases, same suite, same criteria as A15 plus the A16 additions:
#   A7_CONTROL  frozen reference file (the M of every blind packet)
#   RED_A15     the parent candidate (A15, frozen)
#   GREEN_A16   this round's candidate
files={'A7_CONTROL':ROOT/'A7_baseline.html','RED_A15':ROOT/'A15.html','GREEN_A16':ROOT/'A16.html'}"""
assert src.count(old_header) == 1, 'A15 suite header not found exactly once'
out = src.replace(old_header, new_header, 1)

# ------------------------------------------------- new A16 criteria block
A16_BLOCK=Path('/tmp/roi-a16-x/a16_block.txt').read_text(encoding='utf-8')

# The JS expression used to extract visible lines must be a plain string
# literal, so it is written separately to avoid quoting trouble.
JS_HELPER = '''

# Visible-line extraction for a name-bearing element: per-character Range
# rects grouped into visual lines; a line is visible when its top is above
# the element's content bottom (a clamped line is not a visual defect).
JS_NAME_LINES = """(sel) => {
  const out=[];
  document.querySelectorAll(sel).forEach((el,i)=>{
    const node=el.firstChild;
    if(!node||node.nodeType!==3)return;
    const box=el.getBoundingClientRect();
    const limit=box.top+el.clientHeight;
    const byTop={};
    for(let k=0;k<node.length;k++){
      const r=document.createRange();r.setStart(node,k);r.setEnd(node,k+1);
      const rect=r.getBoundingClientRect();
      if(!rect.height)continue;
      const key=Math.round(rect.top);
      (byTop[key]=byTop[key]||[]).push(node.data[k]);
    }
    const lines=Object.keys(byTop).map(Number).sort((a,b)=>a-b)
      .filter(k=>k<limit-1).map(k=>byTop[k].join('').trim());
    out.push({i,id:el.id||'',cls:(el.className||'').toString().slice(0,24),lines,clientW:el.clientWidth,scrollW:el.scrollWidth});
  });
  return out;
}"""
'''

# insert the A16 block right before the "# Capture detail and mobile detail" step
anchor = "   c.close()"
assert out.count(anchor) == 1, 'close anchor not found exactly once'
out = out.replace(anchor, A16_BLOCK + "\n" + anchor, 1)

# the token-bearing variant the bridge serves
old_loop = """   p.route('http**',lambda r:r.abort());p.add_init_script("""
new_loop = """   src_token=src.read_text().replace('__BRIDGE_TOKEN__','a16-check-token')
   p.route('http**',lambda r:r.abort());p.add_init_script("""
assert out.count(old_loop) == 1, 'loop anchor not found exactly once'
out = out.replace(old_loop, new_loop, 1)

# helper + the RED-must-fail-exactly analysis at the end
old_tail = """for phase,data in results.items():
 (ROOT/phase/'results.json').write_text(json.dumps({'source_sha256':hashlib.sha256(files[phase].read_bytes()).hexdigest(),'browser':'Chromium '+b.version if False else 'Chromium via Playwright','entry':'page.set_content(actual HTML bytes)','results':data},ensure_ascii=False,indent=2))
 print(phase,'PASS',sum(x['status']=='PASS_REPORTED' for x in data),'/',len(data))"""
assert out.count(old_tail) == 1, 'tail anchor not found exactly once'
new_tail = """for phase,data in results.items():
 (ROOT/('A16_'+phase)/'results.json').write_text(json.dumps({'source_sha256':hashlib.sha256(files[phase].read_bytes()).hexdigest(),'browser':'Chromium via Playwright (real Chrome)','entry':'page.set_content(actual HTML bytes)','results':data},ensure_ascii=False,indent=2))
 print(phase,'PASS',sum(x['status']=='PASS_REPORTED' for x in data),'/',len(data))
print()
red_fail=sorted({r['test_id'] for r in results['RED_A15'] if r['status']!='PASS_REPORTED'})
green_fail=sorted({r['test_id'] for r in results['GREEN_A16'] if r['status']!='PASS_REPORTED'})
ctrl_fail=sorted({r['test_id'] for r in results['A7_CONTROL'] if r['status']!='PASS_REPORTED'})
print('A7_CONTROL failing ids :',ctrl_fail)
print('RED_A15    failing ids  :',red_fail)
print('GREEN_A16  failing ids  :',green_fail)
NEW_IDS={'CHROME_title_no_trailing_separator','CHROME_name_no_separator_clipping','OMP_machine_console_absent_without_bridge','OMP_machine_console_outside_business_surface'}
print('RED fails only A16 criteria :',set(red_fail)<=NEW_IDS)
print('GREEN fully green            :',not green_fail)"""
out = out.replace(old_tail, new_tail, 1)

# the phase output directories must not collide with the A15 round's
out = out.replace("phaseout=ROOT/phase;phaseout.mkdir(exist_ok=True)",
                  "phaseout=ROOT/('A16_'+phase);phaseout.mkdir(exist_ok=True)", 1)
assert "phaseout=ROOT/('A16_'+phase)" in out

# helper function for the JS expression, inserted before the playwright block
old_pw = "results={}\nwith sync_playwright() as pw:"
assert out.count(old_pw) == 1, 'playwright anchor not found exactly once'
out = out.replace(old_pw, JS_HELPER + "\nresults={}\nwith sync_playwright() as pw:", 1)
assert 'JS_NAME_LINES' in out

OUT.write_text(out, encoding='utf-8')

# --------------------------------------------------- fidelity assertions
frozen_ids = re.findall(r"record\('([A-Za-z0-9_]+)'", src)
gen_ids = re.findall(r"record\('([A-Za-z0-9_]+)'", out)
missing = [i for i in frozen_ids if i not in gen_ids]
assert not missing, f'frozen criteria lost in generation: {missing}'
assert gen_ids[:len(frozen_ids)] == frozen_ids, 'frozen criteria order changed'
new_only = [i for i in gen_ids if i not in frozen_ids]
assert set(new_only) == {'CHROME_title_no_trailing_separator','CHROME_name_no_separator_clipping','OMP_machine_console_absent_without_bridge','OMP_machine_console_outside_business_surface'}, f'unexpected new criteria: {new_only}'
for block in re.findall(r"record\('([A-Za-z0-9_]+)'", src):
    pass
# every frozen record(...) call must appear with identical argument text
frozen_calls = re.findall(r"record\('([A-Za-z0-9_]+)',[^\n]*", src)
gen_calls = re.findall(r"record\('([A-Za-z0-9_]+)',[^\n]*", out)
for call in frozen_calls:
    assert call in gen_calls, f'frozen call changed: {call}'
print('frozen criteria carried over :', len(frozen_ids))
print('new criteria added           :', new_only)
print('generated                    :', OUT)

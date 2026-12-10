from pathlib import Path
import re, hashlib
src=Path('/mnt/data/roi_a8_work/A7_baseline.html').read_text()
ms=list(re.finditer(r'<script\b[^>]*>(.*?)</script>',src,re.S))
assert len(ms)==2
old=ms[1].group(1)
new=old
old_back="function A_back(){A_baseGo('opportunities');document.getElementById('body').scrollTop=A_listScroll;let w=document.getElementById('a-table-wrap');if(w)w.scrollTop=A_tableScroll;let e=document.getElementById(A_returnFocus||'a-row-'+A_selected);if(!A_focus(e))A_focusHeading()}"
new_back="""function A_back(){
  A_baseGo('opportunities');
  const body=document.getElementById('body');
  const wrap=document.getElementById('a-table-wrap');
  if(body)body.scrollTop=A_listScroll;
  if(wrap)wrap.scrollTop=A_tableScroll;
  // After restoring scroll, focus only: never invoke scrollIntoView here.
  const row=document.getElementById(A_returnFocus||'a-row-'+A_selected);
  if(A_focusRestoredRow(row,wrap))return;
  const search=document.getElementById('a-search');
  const previewAction=document.querySelector('.a-preview .a-primary');
  const fallback=(search&&A_focusBoxVisible(search,null)?search:null)||A_firstVisibleRow(wrap)||(previewAction&&A_focusBoxVisible(previewAction,null)?previewAction:null)||document.getElementById('a-title');
  if(fallback){fallback.focus({preventScroll:true});if(document.activeElement===fallback&&A_focusBoxVisible(fallback,wrap&&fallback.classList.contains('a-name')?wrap:null)){A_markReturnFocus(fallback);return;}}
  A_focusHeadingNoScroll();
}"""
assert old_back in new
new=new.replace(old_back,new_back)
# Insert helpers immediately before A_back.
needle=new_back
helpers="""function A_focusBoxVisible(e,wrap){
  if(!e||!e.isConnected)return false;
  const r=e.getBoundingClientRect();
  const inset=2; // focus ring is inset in A8; the whole ring must remain visible.
  if(r.width<=0||r.height<=0||r.left+inset<0||r.right-inset>innerWidth||r.top+inset<0||r.bottom-inset>innerHeight)return false;
  if(wrap){
    const w=wrap.getBoundingClientRect();
    if(r.left+inset<w.left||r.right-inset>w.right||r.bottom-inset>w.bottom)return false;
    const head=wrap.querySelector('thead');
    const stickyBottom=head?head.getBoundingClientRect().bottom:w.top;
    if(r.top+inset<stickyBottom)return false;
  }
  const x=Math.min(innerWidth-1,Math.max(0,r.left+r.width/2));
  const y=Math.min(innerHeight-1,Math.max(0,r.top+r.height/2));
  const hit=document.elementFromPoint(x,y);
  return hit===e||e.contains(hit);
}
function A_markReturnFocus(e){document.querySelectorAll('.a8-return-focus').forEach(x=>x.classList.remove('a8-return-focus'));if(e)e.classList.add('a8-return-focus')}
function A_firstVisibleRow(wrap){
  if(!wrap)return null;
  const rows=[...wrap.querySelectorAll('tbody tr .a-name')];
  return rows.find(e=>A_focusBoxVisible(e,wrap))||null;
}
function A_focusRestoredRow(row,wrap){
  if(!row||!A_focusBoxVisible(row,wrap))return false;
  row.focus({preventScroll:true});
  const ok=document.activeElement===row&&A_focusBoxVisible(row,wrap);if(ok)A_markReturnFocus(row);return ok;
}
function A_focusHeadingNoScroll(){
  const e=document.querySelector('#a-title,#body h1,#body h2')||document.querySelector('#nav .active');
  if(!e)return false;
  if(e.matches('h1,h2'))e.setAttribute('tabindex','-1');
  e.focus({preventScroll:true});
  const ok=document.activeElement===e&&A_focusBoxVisible(e,null);if(ok)A_markReturnFocus(e);return ok;
}
"""
new=new.replace(needle,helpers+needle)
# Inject A8 presentation-only CSS, keeping all existing style/script blocks otherwise byte-identical.
css="""
/* A8: return-focus safety and natural dual-column geometry. */
.design-a .a-main{align-items:start;border-bottom:0;box-shadow:inset 1px 0 var(--a-rule),inset -1px 0 var(--a-rule)}
.design-a .a-main>.a-surface{align-self:start;min-width:0;border-bottom:1px solid var(--a-rule)}
.design-a .a-main>.a-surface:nth-child(2){border-left:1px solid var(--a-rule)}
.design-a .a-page:has(.a-empty) .a-main{grid-template-columns:minmax(0,1fr);box-shadow:inset 1px 0 var(--a-rule),inset -1px 0 var(--a-rule)}
.design-a .a-page:has(.a-empty) .a-main>#a-preview{display:none}
.design-a .a-page .a-table .a-name:focus-visible{outline:2px solid #176590;outline-offset:-2px;border-radius:2px;box-shadow:inset 0 0 0 1px rgba(23,101,144,.16)}
.design-a .a-page .a-table .a-name{scroll-margin:0}
.design-a .a8-return-focus{outline:2px solid #176590!important;outline-offset:-2px!important;box-shadow:inset 0 0 0 1px rgba(23,101,144,.16)!important}
@media(max-width:900px){.design-a .a-main{box-shadow:inset 1px 0 var(--a-rule),inset -1px 0 var(--a-rule)}.design-a .a-main>.a-surface:nth-child(2){border-left:0;border-top:1px solid var(--a-rule)}}
"""
# CSS appended dynamically as part of adapter only.
new += "\nconst A8_style=document.createElement('style');A8_style.id='roi-a8-adapter';A8_style.textContent="+repr(css)+";document.head.appendChild(A8_style);\n"
# replace script 2 only
start,end=ms[1].span(1)
out=src[:start]+new+src[end:]
Path('/mnt/data/roi_a8_work/A8.html').write_text(out)
print('A7',hashlib.sha256(src.encode()).hexdigest())
print('A8',hashlib.sha256(out.encode()).hexdigest())
# verify only script2 content changed
ms2=list(re.finditer(r'<script\b[^>]*>(.*?)</script>',out,re.S))
assert len(ms2)==2 and ms2[0].group(1)==ms[0].group(1)
assert out[:ms[1].start(1)]==src[:ms[1].start(1)]
assert out[start+len(new):]==src[end:]
print('non-adapter bytes unchanged: YES')

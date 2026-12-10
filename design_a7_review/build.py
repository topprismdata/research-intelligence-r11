from pathlib import Path
import hashlib
p=Path('/mnt/data/roi_a4_review/A6.html'); s=p.read_text(); assert hashlib.sha256(p.read_bytes()).hexdigest()=='62f412abb1d7c1b3d2b1a1e5f9addb7f40d33503a60e43c11170c602d5edf563'
# restrict modifications to presentation adapter and CSS
start=s.index('// Design A presentation adapter:'); base=s[:start]; a=s[start:]
def replace(old,new):
 global a
 assert a.count(old)==1,(old[:80],a.count(old));a=a.replace(old,new)
replace('function A_fromHome(id){clearDrill();filters=defaultFilters();A_selected=id;A_listScroll=0;A_tableScroll=0;A_baseGo(\'opportunities\');document.getElementById(\'a-row-\'+id)?.focus({preventScroll:true})}', '''function A_fromHome(id){clearDrill();filters=defaultFilters();A_selected=id;A_listScroll=0;A_tableScroll=0;A_returnFocus=null;A_baseGo('opportunities');A_focusHeading()}''')
replace("function A_back(){A_baseGo('opportunities');document.getElementById('body').scrollTop=A_listScroll;let w=document.getElementById('a-table-wrap');if(w)w.scrollTop=A_tableScroll;document.getElementById(A_returnFocus||'a-row-'+A_selected)?.focus({preventScroll:true})}",'''function A_visible(e){if(!e||!e.isConnected)return false;let r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,t=document.elementFromPoint(x,y);return r.width>0&&r.height>0&&x>=0&&x<innerWidth&&y>=0&&y<innerHeight&&(t===e||e.contains(t))}
function A_focus(e){if(!e)return false;e.focus({preventScroll:true});if(!A_visible(e))e.scrollIntoView({block:'nearest',inline:'nearest'});return document.activeElement===e&&A_visible(e)}
function A_focusHeading(){let e=document.querySelector('#a-title,#body h1,#body h2');if(e){e.setAttribute('tabindex','-1');A_focus(e)}else A_focus(document.querySelector('#nav .active'))}
function A_back(){A_baseGo('opportunities');document.getElementById('body').scrollTop=A_listScroll;let w=document.getElementById('a-table-wrap');if(w)w.scrollTop=A_tableScroll;let e=document.getElementById(A_returnFocus||'a-row-'+A_selected);if(!A_focus(e))A_focusHeading()}''')
replace("function A_openAgent(){agentClosed=false;document.getElementById('app').classList.remove('closed');renderAgent();document.querySelector('.agenttop button')?.focus()}",'''let A_agentReturn=null;
function A_agentLock(on){let panel=document.querySelector('.agent');for(let e of document.querySelectorAll('#app>nav,#app>main'))e.inert=on;panel.setAttribute('role',on?'dialog':'complementary');panel.setAttribute('aria-label','本地记录查询');if(on)panel.setAttribute('aria-modal','true');else panel.removeAttribute('aria-modal');document.querySelector('[aria-label="展开或收起 Agent"]').setAttribute('aria-expanded',String(on))}
function A_openAgent(){A_agentReturn=document.activeElement;agentClosed=false;document.getElementById('app').classList.remove('closed');renderAgent();A_agentLock(true);A_focus(document.querySelector('.agenttop button'))}
function A_closeAgent(){agentClosed=true;document.getElementById('app').classList.add('closed');A_agentLock(false);let e=A_agentReturn;A_agentReturn=null;if(!A_focus(e))A_focusHeading()}
const A_baseToggle=toggleAgent,A_baseCloseRecord=closeRecord;
toggleAgent=function(){if(!A_active())return A_baseToggle();if(agentClosed)A_openAgent();else A_closeAgent()};
closeRecord=function(id){if(real()&&route==='record'&&selected===id){openTabs=openTabs.filter(x=>x!==id);delete tabMemory[id];delete scrollMemory[id];selected=null;A_back();return}A_baseCloseRecord(id);let b=document.querySelector('#tabs .worktab.active button.link,#tabs button.worktab.active');if(!A_focus(b))A_focusHeading()};''')
replace("go=function(r){if(real()&&route==='record'&&r==='opportunities'){A_back();return}A_baseGo(r)};", "go=function(r){if(real()&&route==='record'&&r==='opportunities'){A_back();return}A_baseGo(r);A_focusHeading()};")
replace("document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!agentClosed&&A_active()){agentClosed=true;document.getElementById('app').classList.add('closed');document.querySelector('[aria-label=\"展开或收起 Agent\"]')?.focus()}});",'''document.addEventListener('keydown',e=>{if(agentClosed||!A_active())return;if(e.key==='Escape'){e.preventDefault();A_closeAgent();return}if(e.key==='Tab'){let a=[...document.querySelectorAll('.agent button,.agent textarea,.agent a[href],.agent input,.agent select')].filter(x=>!x.disabled&&x.getClientRects().length);if(!a.length)return;let i=a.indexOf(document.activeElement);if(i<0||(!e.shiftKey&&i===a.length-1)||(e.shiftKey&&i===0)){e.preventDefault();A_focus(e.shiftKey?a.at(-1):a[0])}}});''')
replace("function A_detail(id){A_selected=id;if(route==='opportunities')A_save();A_baseOpen(id);document.getElementById('a-title')?.focus({preventScroll:true})}","function A_detail(id){A_selected=id;if(route==='opportunities')A_save();A_baseOpen(id);A_focusHeading()}")
replace("render=function(){A_baseRender();document.getElementById('app').classList.toggle('design-a',A_active());document.querySelector('.navfoot').innerHTML='DESIGN A · R12<br>独立预览 / 只读<br>OMP 未连接';};", """render=function(){A_baseRender();document.getElementById('app').classList.toggle('design-a',A_active());document.querySelector('.navfoot').innerHTML='DESIGN A · R12<br>独立预览 / 只读<br>OMP 未连接';if(real()){let tabs=document.querySelectorAll('#tabs .worktab .link');tabs.forEach((b,i)=>{let o=byid(openTabs[i]);if(o){b.textContent=o.name;b.title=o.name;b.setAttribute('aria-label',o.name)}})}if(A_active()){A_agentLock(!agentClosed);if(!agentClosed)A_focus(document.querySelector('.agenttop button'))}else if(document.querySelector('#app>main').inert)A_agentLock(false)};""")
# detail headings and exact duplicate caption integrated into paragraph heading rather than orphan
replace("<b>不能认定可参赛或可执行</b><p>${E(o.limitations)}</p>${o.limitations===A_next(o)?'<div class=\"a-callout-caption\">下一步核验建议 · 不是分派</div>':''}","<b>不能认定可参赛或可执行</b>${o.limitations===A_next(o)?'<div class=\"a-callout-caption\">下一步核验建议（不是分派）</div>':''}<p>${E(o.limitations)}</p>")
# add title and accessible full name to preview and record heading; name is already full DOM
replace('<h2>${E(o.name)}</h2>','<h2 title="${E(o.name)}">${E(o.name)}</h2>')
# word breaks, low result compact only
css='''/* A7 visual-only rules, scoped to candidate presentation */
.design-a .a-row-next{word-break:normal;overflow-wrap:break-word;line-break:strict;text-wrap:pretty}
.design-a .a-preview .a-block dd,.design-a .a-callout p{word-break:normal;overflow-wrap:break-word;line-break:strict;text-wrap:pretty}
.design-a .a-callout-caption{border:0;padding:0;margin:4px 0 1px;font-size:12px;line-height:1.4}
.design-a .a-callout p{margin:4px 0 0}
.design-a .a-page:has(.a-filter) .a-main{align-items:start;background:transparent;border-bottom:0}
.design-a .a-page:has(.a-filter) .a-main>.a-surface{background:#fff;border-bottom:1px solid var(--a-rule)}
.design-a .a-page:has(.a-filter) .a-main>#a-preview{background:#f8fafb}
.design-a .a-page:has(.a-empty) #a-preview .a-preview{padding:18px;min-height:0}
.design-a .a-page:has(.a-empty) #a-preview .a-preview h2{font-size:17px;margin:0 0 5px}
.design-a .a-page:has(.a-empty) #a-preview .a-preview p{margin:0}
.design-a #a-title:focus-visible{outline:2px solid #175f86;outline-offset:3px}
#body h1[tabindex]:focus-visible,#body h2[tabindex]:focus-visible{outline:2px solid #175f86;outline-offset:3px}
.design-a #tabs .worktab .link{display:block;max-width:240px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.design-a #tabs .worktab{min-width:0;flex-shrink:0}.design-a .a-page .a-preview h2{overflow-wrap:break-word;word-break:normal;text-wrap:pretty}
.design-a .a-page .a-table .a-name{overflow-wrap:break-word;word-break:normal}
.design-a .a-table .a-row-next{display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden;-webkit-line-clamp:3}
@media(min-width:1101px){.design-a .a-page .a-table th:nth-child(1){width:32%}.design-a .a-page .a-table th:nth-child(4){width:28%}}
@media(max-width:600px){.design-a #tabs .worktab .link{max-width:205px}.design-a .a-page:has(.a-filter) .a-main>#a-preview{border-top:1px solid var(--a-rule)}.design-a .a-callout p{line-height:1.38}}
'''
# preserve original base script/data and only append scoped CSS after existing styles
base=base.replace('</head><body>', '<style id="a7-style">\n'+css+'</style>\n</head><body>',1)
Path('/mnt/data/roi_a7/A7.html').write_text(base+a)

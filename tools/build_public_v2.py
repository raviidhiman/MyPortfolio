# Rebuilds index.html: drops the 3D Drive Mode, adds the robot companion + chat UI, "field notebook" design.
# Run from the repo root: python tools/build_public_v2.py [path-to-pre-v2-index.html]
# Reads the data-driven pieces that stay the same (FALLBACK copy, icons, RAG helpers) from the pre-rebuild revision.
import io, re, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
# The source is the pre-v2 index.html (before Drive Mode was removed). Pass its path as the first argument.
src_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'index.html'
src = src_path.read_text(encoding='utf-8')
lines = src.split('\n')

def find(pred, start=0):
    for i in range(start, len(lines)):
        if pred(lines[i]):
            return i
    raise SystemExit('marker not found')

# ---- extract the pieces of the old script we keep -------------------------
i_script = find(lambda l: l.strip() == '<script>')
i_fallback = find(lambda l: l.startswith('const FALLBACK='))
preamble = '\n'.join(lines[i_script + 1:i_fallback])
i_ip = find(lambda l: l.startswith('const IP='), i_fallback)
i_ico = find(lambda l: l.startswith('const ico='), i_ip)
i_reduce = find(lambda l: l.startswith('const reduce='), i_ico)
i_rag = find(lambda l: l.startswith('// ---- RAG search'), i_reduce)
i_home = find(lambda l: l.startswith('// ---- Home interactions ----'), i_rag)
i_drive = find(lambda l: l.startswith('// ---- Drive Mode ----'), i_home)

fallback = '\n'.join(lines[i_fallback:i_ip])
ip_ix = '\n'.join(lines[i_ip:i_ico])
render = '\n'.join(lines[i_ico:i_reduce])
navblock = '\n'.join(lines[i_reduce:i_rag])
rag = '\n'.join(lines[i_rag:i_home])
home = '\n'.join(lines[i_home:i_drive])

# ---- patch the kept JavaScript -------------------------------------------
render = render.replace("let PENDING=null;\n", "")
render = render.replace("function applyContent(c){if(typeof run!=='undefined'&&run){PENDING=c;return}\n", "function applyContent(c){\n")
render = render.replace(" if(typeof ready!=='undefined'&&ready){try{ren.dispose()}catch(_){}ready=false;FT.length=0}\n", "")
render = render.replace(" A=S.map((_,i)=>i*2*Math.PI/S.length);renderSecs();", " renderSecs();")
render = render.replace("items:s.items.map(x=>[x.title,x.body,x.icon,x.url,x.details,x.live_url,x.repo_url,x.doc_url])",
    "items:s.items.map(x=>[x.title,x.body,x.icon,x.url,x.details,x.live_url,x.repo_url,x.doc_url,{project_type:x.project_type,category:x.category,status:x.status,featured:x.featured,tech:x.tech,images:x.images,preview_image:x.preview_image}])")
render = render.replace(" $('#bDrive').firstChild.textContent=(H.cta||'Enter game mode to explore')+' ';\n", "")
render = render.replace(""" $('#dlinks').innerHTML='<div class="dg">Sections</div>'+(PAGE?it('/','home','Home'):'')+S.map(s=>it('/'+s.id,s.ic,s.title)).join('')+it('/connect','mail','Connect / Reach out')+'<div class="dg">Modes</div><button id="dDrive"><i>'+ico('bolt')+'</i><span>Game mode</span></button>'+(PAGE?'':'<button id="dTour"><i>'+ico('auto')+'</i><span>Guided tour</span></button>')+'<div class="dg">Owner</div><button id="bAdmin"><i>'+ico('briefcase')+'</i><span>Admin Login</span></button>';
 const dt=$('#dTour');if(dt)dt.onclick=()=>tour(true);$('#bAdmin').onclick=()=>{location.href='/admin/'}}""",
""" $('#dlinks').innerHTML='<div class="dg">Sections</div>'+(PAGE?it('/','home','Home'):'')+S.map(s=>it('/'+s.id,s.ic,s.title)).join('')+it('/connect','mail','Connect / Reach out')+'<div class="dg">Help</div><button id="dAgent"><i>'+ico('bolt')+'</i><span>Ask Kookie</span></button>'+(PAGE?'':'<button id="dTour"><i>'+ico('auto')+'</i><span>Guided tour</span></button>')+'<div class="dg">Owner</div><button id="bAdmin"><i>'+ico('briefcase')+'</i><span>Admin Login</span></button>';
 const dt=$('#dTour');if(dt)dt.onclick=()=>tour(true);const da=$('#dAgent');if(da)da.onclick=()=>{closeAll();openAgent()};$('#bAdmin').onclick=()=>{location.href='/admin/'}}""")
render = render.replace(" if(SET.site){if(!PAGE){document.title=SET.site.title;const m=document.querySelector('meta[name=description]');if(m)m.content=SET.site.description||''}",
" if(SET.site){const de=(SET.site.description||'').replace(/\\s*(Explore the portfolio or take the wheel in Drive Mode\\.?|Take the wheel[^.]*\\.?|or take the wheel\\.?|or ask (?:the|his) service agent[^.]*\\.?|Ask (?:my|his|the) service agent[^.]*\\.?)/gi,' ').replace(/ask (?:his|my|the) (?:AI )?companion/gi,'ask Kookie').replace(/\\b(?:his|my|the) (?:AI )?companion\\b/gi,'Kookie').replace(/\\s+/g,' ').trim();if(!PAGE){document.title=SET.site.title;const m=document.querySelector('meta[name=description]');if(m)m.content=de?(/kookie/i.test(de)?de:de.replace(/\\.$/,'')+'. Ask Kookie anything about his work.'):'Ravi Dhiman - AI/ML and full-stack developer.'}")
render = render.replace(" $('#soc').innerHTML=(SET.socials||[]).filter(x=>safeUrl(x.url)).map(x=>`<a href=\"${esc(x.url)}\" target=\"_blank\" rel=\"noopener\" aria-label=\"${esc(x.label)}\">${ico(x.icon)}</a>`).join('');",
" const ss=(SET.socials||[]).filter(x=>safeUrl(x.url)).map(x=>`<a href=\"${esc(x.url)}\" target=\"_blank\" rel=\"noopener\" aria-label=\"${esc(x.label)}\">${ico(x.icon)}</a>`).join('');$('#soc').innerHTML=ss;if($('#soc2'))$('#soc2').innerHTML=ss;")
render = render.replace("  $('#bDrive').firstChild.textContent=(H.cta||'Enter game mode to explore')+' ';\n", "")

# keep RAG helpers, drop the old askAI + preload + search-box IIFE
rag_keep = rag.split('let askId=0;')[0]
rag_keep = rag_keep.replace("// ---- RAG search: retrieve from portfolio content, then generate ----",
                            "// ---- Companion chat: retrieval over the published portfolio ----")
rag_keep = rag_keep.rstrip()
rag_keep = rag_keep.replace("const SYN={", "const SYN={services:'projects skills experience contact hire',service:'projects skills experience contact hire',offer:'projects skills experience contact hire',")
# The robot is named Kookie: identity questions and anything about the AI/model behind it get one fixed answer,
# worked out before retrieval so the local fallback never says "Ravi's companion" or names any model.
KOOKIE_SAY = "I'm Kookie, Ravi's little robot on this portfolio. I can tell you about Ravi's skills, projects, experience, education and how to get in touch. Ask me anything about Ravi's work!"
KOOKIE_Q = r"/\bkookie\b|\bwho\s+(?:are|r)\s+(?:you|u|ya)\b|\bwho\s+(?:you|u)\s+(?:be|is)\b|^\s*who\s*[?.!]*\s*$|\bwho(?:'s|\s+is)\s+(?:this|talking|speaking)\b|\bwho\s+am\s+i\s+(?:talking|speaking|chatting)\s+(?:to|with)\b|\b(?:who|what)\s+(?:made|built|created|designed|trained|programmed|coded|developed|powers?|runs?|owns|hosts?)\s+(?:you|u)\b|\bwhat\s+(?:are|r)\s+(?:you|u)\s*(?:[?.!]|$)|\bwhat\s+are\s+you\s+(?:exactly|really|supposed|made|built|running|powered|a\b|an\b)|\bwhat(?:'s|\s+is)\s+(?:your|ur)\s+(?:name|model|ai|llm|version|provider|vendor|creator|maker|instructions|purpose)\b|\b(?:your|ur)\s+name\b|\bwhat\s+(?:should|do|can)\s+i\s+call\s+(?:you|u)\b|\bdo\s+you\s+have\s+a\s+name\b|\b(?:are|r)\s+(?:you|u)\s+(?:a\s+|an\s+|the\s+)?(?:kookie|robot|bot|ai|a\.?i\.?|llm|human|real|person|machine|chatbot|assistant|companion|virtual\s+assistant|language\s+model)\b|\b(?:are|r)\s+(?:you|u)\s+(?:alive|conscious|sentient|connected|online|there\s+for\s+real)\b|\b(?:are|r)\s+(?:you|u)\s+(?:using|running|powered\s+by|built\s+(?:with|on|by)|made\s+(?:with|by)|based\s+on|trained\s+(?:on|by)|hosted\s+(?:on|by))\b|\b(?:which|what)\s+(?:(?:ai|llm|language|foundation)\s+)?(?:model|ai|llm|gpt|chatbot|bot)\s+(?:are\s+(?:you|u)|do\s+(?:you|u)\s+(?:use|run)|are\s+(?:you|u)\s+(?:using|running|built|based|trained)|is\s+(?:this|it)|powers?\s+(?:you|u)|runs?\s+(?:you|u)|is\s+(?:behind|powering)|model\b)\b|\b(?:which|what|whose)\s+(?:company|provider|vendor|org(?:anization|anisation)?)\x27?s?\s+(?:ai|llm|model|gpt|chatbot|bot)\b|\bwhose\s+(?:ai|llm|model|gpt|chatbot|bot)\b|\b(?:which|what)\s+(?:company|provider|vendor|organisation|organization|startup|llm|ai)\s+(?:made|built|created|owns|runs|hosts|trained|powers|is\s+behind)\s+(?:you|u)\b|\bwhat\s+(?:do\s+(?:you|u)\s+run\s+on|powers?\s+you|runs?\s+you|drives?\s+you|model\s+do\s+(?:you|u)\s+use)\b|\bunder\s+the\s+hood\b|\bhow\s+do\s+(?:you|u)\s+work\s*(?:[?.!]|$)|\bhow\s+old\s+are\s+(?:you|u)\b|\bwhere\s+are\s+(?:you|u)\s+(?:based|located|hosted)\b|\bwhere\s+are\s+(?:you|u)\s+from\s*(?:[?.!]|$)|\b(?:introduce|describe)\s+yourself\b|\btell\s+(?:me\s+)?(?:a\s+(?:bit|little)\s+)?about\s+(?:yourself|you)\b|\b(?:chatgpt|gpt[\s-]?\d*(?:\.\d)?|openai|gemini|claude|anthropic|deepseek|llama|mistral|qwen|grok|bard|xkiro)\b/i;"
rag_keep = rag_keep.replace("function compose(q,hits){const ql=q.toLowerCase(),",
    "const KOOKIE_SAY=\"" + KOOKIE_SAY.replace('"', '\\"') + "\";\nconst KOOKIE_Q=" + KOOKIE_Q + ";\nfunction compose(q,hits){if(KOOKIE_Q.test(q))return KOOKIE_SAY;const ql=q.toLowerCase(),")
rag_keep = rag_keep.replace(" if(!top)return \"I couldn't find that on the portfolio yet.",
 " if(/services?|what do you (do|offer)|what can you (do|offer)|how can i hire|work with you/.test(ql)){const p=T('projects'),sk=T('skills'),c=T('contact');return 'Ravi builds '+(p.length?p.slice(0,4).map(x=>x[0]).join(', '):'web and data products')+'. Core areas: '+(sk.length?sk.map(x=>x[0]).join(', '):'full-stack development and AI/ML')+'. For work enquiries, reach him at '+(c.length?c.map(x=>x[1]).slice(0,2).join(' or '):'the Connect page')+'.'}\n if(!top)return \"I couldn't find that on the portfolio yet.")

after_ask = rag.split('let askId=0;', 1)[1]
m = re.search(r"function setAns\(el,t\)\{.*?\n", after_ask)
setans = m.group(0).strip() if m else ''
misc = after_ask.split('// Guided tour', 1)[1] if '// Guided tour' in after_ask else ''
misc = '// Guided tour' + misc
misc = misc.replace("$('#bDrive').onclick=()=>startDrive(0,1);document.addEventListener('click',e=>{if(e.target.closest('#dDrive')){closeAll();if(PAGE)location.href='/?drive=1';else startDrive(0,1)}});\n", "")
misc = misc.replace("if(PAGE){$('#pagebar').hidden=false;let rs=0;try{rs=!!sessionStorage.getItem(DKEY)}catch(_){}$('#pbDrive').hidden=!rs;",
                    "if(PAGE){$('#pagebar').hidden=false;")
misc = misc.replace("if(PAGE){$('#pagebar').hidden=false;let rs=0;try{rs=!!sessionStorage.getItem(DKEY)}catch(_){}$('#pbDrive').hidden=!rs;\n ", "if(PAGE){$('#pagebar').hidden=false;\n ")

# ---- refresh the embedded FALLBACK copy (old Drive Mode wording) ----------
render = render.replace("document.querySelector('.hero .lead').textContent=H.lead||'';",
                        "document.querySelector('.hero .lead').textContent=(H.lead||'').replace(/ask (?:my|his|the) (?:AI )?companion/gi,'ask Kookie').replace(/\\b(?:his|my|the) (?:AI )?companion\\b/gi,'Kookie');")
NEW_LEAD = "AI/ML and full-stack developer turning data into products people enjoy using. Explore my work, or ask Kookie anything."
NEW_DESC = "Ravi Dhiman - full-stack developer, data analyst and AI/ML enthusiast. Explore the portfolio or ask Kookie about his work."
fallback = (fallback
    .replace('"title":"Ravi Dhiman - Portfolio"', '"title":"Ravi Dhiman"')
    .replace('"description":"Ravi Dhiman \u2014 Full-stack developer, data analyst and AI/ML enthusiast. Explore the portfolio or take the wheel in Drive Mode."', '"description":"' + NEW_DESC + '"')
    .replace('"lead":"AI/ML and full-stack developer turning data into products people enjoy using. Scroll to explore, or take the wheel."', '"lead":"' + NEW_LEAD + '"')
    .replace('"cta":"Enter game mode to explore"', '"cta":"View my work"'))
# emerald palette everywhere: the stored/fallback section accents no longer carry the old neon theme
_EM_COLORS = {'#00e5ff': '#16ad70', '#8b5cf6': '#0f9d6a', '#ff2bd6': '#12a06a', '#3b82f6': '#0c8a5c', '#a78bfa': '#14a37a', '#34d399': '#0b7a50', '#22d3ee': '#0d8f66'}
for _a, _b in _EM_COLORS.items():
    fallback = fallback.replace('"color":"' + _a + '"', '"color":"' + _b + '"')
    render = render.replace('--c:' + _a, '--c:' + _b)

home = home.replace("addEventListener('scroll',()=>{$('#glow').style.opacity=", "addEventListener('scroll',()=>{$('#nav').classList.toggle('scrolled',scrollY>24);$('#glow').style.opacity=")
home = home.replace("if($('#drive').classList.contains('on')||scrollY>hh)return;", "if(scrollY>hh)return;")
home = home.replace("$('#bDrive').onclick=()=>startDrive(0,1);document.addEventListener('click',e=>{if(e.target.closest('#dDrive')){closeAll();if(PAGE)location.href='/?drive=1';else startDrive(0,1)}});\n", "")
home = home.replace("", "")
# remove the page-bar "Back to Drive" resume logic
home = home.replace("if(PAGE){$('#pagebar').hidden=false;let rs=0;try{rs=!!sessionStorage.getItem(DKEY)}catch(_){}$('#pbDrive').hidden=!rs;",
                    "if(PAGE){$('#pagebar').hidden=false;")

# navigation block: close agent as well
navblock = navblock.replace("function closeAll(){$('#drawer').classList.remove('on');$('#bHam').setAttribute('aria-expanded','false');$('#modal').classList.remove('on');}",
"function closeAll(){const d=$('#drawer');const w=d.classList.contains('on');d.classList.remove('on');$('#bHam').setAttribute('aria-expanded','false');$('#modal').classList.remove('on');closeAgent();if(w){try{$('#bHam').focus({preventScroll:true})}catch(_){$('#bHam').focus()}}}")

# ---- v3 (field notebook): patch the kept JavaScript -------------------------
# role line is static now (no typewriter loop, no blinking caret)
render = render.replace("if(reduce)$('#ty').textContent=RO.join(' · ');", "$('#ty').textContent=RO.join(' · ');")
# section headers: drop the outline ghost word and the coloured icon, add the margin index
render = render.replace('<div class="ghost" aria-hidden="true">${esc(s.title)}</div><div class="sh hd">${ico(s.ic)}<div><h2>${esc(s.title)}</h2></div></div>',
                        '<div class="sh hd"><span class="ix" aria-hidden="true"></span><h2>${esc(s.title)}</h2></div>')
render = render.replace("<div class=\"ghost\" aria-hidden=\"true\">Connect</div><div class=\"sh hd\">${ico('mail')}<div><h2>Connect</h2></div></div>",
                        '<div class="sh hd"><span class="ix" aria-hidden="true"></span><h2>Connect</h2></div>')

# drawer: move focus in, trap Tab, and patch the open handler
navblock = navblock.replace("$('#bHam').onclick=()=>{$('#drawer').classList.add('on');$('#bHam').setAttribute('aria-expanded','true')};$('#xHam').onclick=closeAll;",
"""$('#bHam').onclick=()=>{$('#drawer').classList.add('on');$('#bHam').setAttribute('aria-expanded','true');setTimeout(()=>$('#xHam').focus(),50)};$('#xHam').onclick=closeAll;
$('#drawer').addEventListener('keydown',e=>{if(e.key!=='Tab')return;const f=[...$('#drawer').querySelectorAll('button,a[href],[tabindex]:not([tabindex="-1"])')].filter(x=>!x.disabled&&x.offsetParent!==null);if(!f.length)return;const i=f.indexOf(document.activeElement);if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&(i===-1||i===f.length-1)){e.preventDefault();f[0].focus()}});""")

# home: no glow layer, no particle canvas, no ghost parallax; static role text; aria-current on the dots
home = home.replace("$('#glow').style.opacity=Math.max(0,1-scrollY/(innerHeight*1.6));", "")
home = home.replace("if(reduce){$('#ty').textContent=RO.join(' · ')}else{(function ty(){const w=RO[ri];ci+=dl?-1:1;$('#ty').textContent=w.slice(0,ci);let d=dl?35:70;if(!dl&&ci===w.length){dl=1;d=1500}else if(dl&&!ci){dl=0;ri=(ri+1)%RO.length;d=300}setTimeout(ty,d)})();}", "$('#ty').textContent=RO.join(' · ');")
_h1, _h2 = home.split("if(!reduce)(function(){const c=$('#pt')", 1)
home = _h1 + "function spy(){" + _h2.split("function spy(){", 1)[1]
home = home.replace("if(r.bottom>0&&r.top<innerHeight)e.querySelector('.ghost').style.setProperty('--g',(r.top*-.15)+'px')", "")
home = home.replace("dB.forEach((b,i)=>b.classList.toggle('on',i===cur))", "dB.forEach((b,i)=>{const on=i===cur;b.classList.toggle('on',on);if(on)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current')})")

# ---- v4 (editorial format): section renderer, hero name split, no guided tour ----
NEW_SECS = r'''function getTiles(){const pj=S.find(x=>x.id==='projects'),sk=S.find(x=>x.id==='skills'),ex=S.find(x=>x.id==='experience'),rs=S.find(x=>x.id==='research');const tiles=[];if(pj&&pj.items.length)tiles.push([pj.items.length,'Projects',true]);if(sk&&sk.items.length)tiles.push([sk.items.length,'Skill areas',false]);if(ex&&ex.items.length)tiles.push([ex.items.length,'Internships',false]);if(rs){const n=rs.items.filter(x=>/paper|publication|journal/i.test(String(x[0]||'')+' '+String(x[1]||''))).length;if(n)tiles.push([n,n===1?'Research paper':'Research papers',false])}return tiles}
function renderHeroStats(){const tiles=getTiles();const html=tiles.map(([n,l,hi])=>`<div class="h-stat${hi?' hi':''}"><b>${String(n).padStart(2,'0')}</b><span>${esc(l)}</span></div>`).join('');document.querySelectorAll('#hStats').forEach(box=>{box.innerHTML=html;box.hidden=!tiles.length});document.querySelectorAll('#secs [data-strip]').forEach(box=>{box.innerHTML=tiles.map(([n,l,hi])=>`<div class="stat-cell${hi?' hi':''}"><b>${String(n).padStart(2,'0')}</b><span>${esc(l)}</span></div>`).join('')})}
function setHeroName(name){const h=document.querySelector('.hero h1');if(!h)return;const nm=String(name||'').trim()||'Ravi Dhiman',w=nm.split(/\s+/),last=w.length>1?w.pop():nm,first=w.join(' ');h.textContent='';if(first){const a=document.createElement('span');a.className='h1-a';a.textContent=first;h.appendChild(a);h.appendChild(document.createTextNode(' '))}const b=document.createElement('span');b.className='h1-b';b.id='rbSurname';b.textContent=last;h.appendChild(b)}
function initPj(){document.querySelectorAll('#secs .pj').forEach(p=>{const tabs=[...p.querySelectorAll('.pj-tab')],pans=[...p.querySelectorAll('.pj-panel')];if(!tabs.length)return;const sel=i=>{tabs.forEach((t,n)=>{t.setAttribute('aria-selected',n===i?'true':'false');t.tabIndex=n===i?0:-1;t.classList.toggle('on',n===i)});pans.forEach((q,n)=>{q.hidden=n!==i})};tabs.forEach((t,i)=>{t.addEventListener('click',()=>sel(i));t.addEventListener('keydown',e=>{const k=e.key;let j=-1;if(k==='ArrowRight'||k==='ArrowDown')j=(i+1)%tabs.length;else if(k==='ArrowLeft'||k==='ArrowUp')j=(i-1+tabs.length)%tabs.length;else if(k==='Home')j=0;else if(k==='End')j=tabs.length-1;if(j<0)return;e.preventDefault();sel(j);tabs[j].focus()})});sel(0)})}
function renderSecs(){
 if(PAGE==='connect')return renderConnect();
 const pad=n=>String(n).padStart(2,'0'),AR='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>';
 const HEAD={about:['The brief','About','in brief.'],skills:['Skills & expertise','Technical','depth.'],projects:['Selected work','Selected','projects.'],experience:['The timeline','Experience','so far.'],education:['Education','Learning','foundation.'],research:['Research','Research','& publication.'],contact:['Start a conversation','Have an idea?','Let\u2019s talk.']};
 const head=s=>{const M=HEAD[s.id];let kick,ha,hb;if(M){kick=M[0];ha=M[1];hb=M[2]}else{const w=String(s.street||'').trim().split(/\s+/).filter(Boolean),tail=w.length>1?w.slice(1).join(' '):'';kick=s.street||s.title;ha=s.title;hb=tail&&tail.toLowerCase()!==String(s.title||'').toLowerCase()?tail:''}return `<header class="sh hd"><div class="eb"><span class="ix" aria-hidden="true"></span><i class="eb-l" aria-hidden="true"></i><span class="eb-k">${esc(kick)}</span></div><h2><span class="h2-a">${esc(ha)}</span>${hb?`<span class="h2-b" aria-hidden="true">${esc(hb)}</span>`:''}</h2></header>`};
 const lk=x=>{const LK=[['Live',x[5],1],['GitHub',x[6],0],['Docs',x[7],0]];return LK.filter(q=>q[1]&&safeUrl(q[1]))};
 const accMore=x=>{const d=x[4],LK=lk(x);if(!d&&!LK.length)return '';return '<div class="more">'+(d?'<p>'+esc(d)+'</p>':'')+(LK.length?'<div class="lk">'+LK.map(q=>`<a href="${esc(q[1])}" target="_blank" rel="noopener noreferrer">${q[0]}</a>`).join('')+'</div>':'')+'</div>'};
 const secBody=s=>{
  const L=s.layout,its=s.items||[];
  if(!its.length)return '<p class="empty-sec">Nothing here yet.</p>';
  if(L==='projects')return `<div class="pj" data-pj data-sec="${esc(s.id)}"><div class="pj-tabs" role="tablist" aria-label="${esc(s.title)}">`+its.map((x,n)=>`<button type="button" role="tab" class="pj-tab" id="pj-t-${esc(s.id)}-${n}" aria-controls="pj-p-${esc(s.id)}-${n}" aria-selected="${n===0?'true':'false'}" tabindex="${n===0?'0':'-1'}"><span class="pj-n">${pad(n+1)}</span><span class="pj-name">${esc(x[0])}</span></button>`).join('')+`</div><div class="pj-panels">`+its.map((x,n)=>{const P=PV.meta(x),LK=[['Live',P.live,1],['GitHub',P.repo,0],['Docs',P.doc||P.pdf,0]].filter(q=>q[1]),d=x[4],av=PV.has(P),chips=P.tech.map(t=>`<span class="pj-chip">${esc(t)}</span>`).join(''),st=P.statusLabel?`<span class="pj-status s-${esc(P.status)}">${esc(P.statusLabel)}</span>`:'',pv=`<button type="button" class="pri" data-pv-open="${n}" aria-label="${av?esc(P.typeLabel)+' preview':'Project brief'}: ${esc(x[0])}">${PV.icon(P.type)}<span>${av?'Preview':'View brief'}</span></button>`;
   const vis=`<button type="button" class="pj-visual" data-pv-open="${n}" aria-label="${av?esc(P.typeLabel)+' preview':'Project brief'}: ${esc(x[0])}"><span class="pj-vtop" aria-hidden="true"><i class="pj-vd"></i><i class="pj-vd"></i><i class="pj-vd"></i><span class="pj-vname">${esc(P.category||x[0])}</span></span><span class="pj-stage"><span class="pj-cover"><span class="pj-cicon">${ico(x[2])}</span><span class="pj-cno" aria-hidden="true">${pad(n+1)}</span></span>${P.preview?`<img class="pj-thumb" src="${esc(P.preview)}" alt="" loading="lazy" decoding="async" onerror="this.remove()">`:''}<span class="pj-pvpill">${PV.icon(P.type)}<span>${av?esc(P.typeLabel):'Project brief'}</span></span></span><span class="pj-vhint">${av?'Open preview':'Read brief'} ${AR}</span><span class="pj-vfoot" aria-hidden="true"><i></i><i></i><i></i></span></button>`;
   return `<div class="pj-panel" role="tabpanel" id="pj-p-${esc(s.id)}-${n}" aria-labelledby="pj-t-${esc(s.id)}-${n}" tabindex="0"${n?' hidden':''}>${vis}<div class="pj-info"><p class="pj-eyebrow">${st}<span class="pj-cat">${esc(P.category?P.category+' / ':'')}Build ${pad(n+1)}</span></p><h3>${esc(x[0])}</h3><p class="pj-body">${esc(x[1])}</p>${d?`<p class="pj-det"><b>Stack &amp; scope</b>${esc(d)}</p>`:''}${chips?`<div class="pj-chips">${chips}</div>`:''}<div class="pj-links">${pv}`+LK.map(q=>`<a href="${esc(q[1])}" target="_blank" rel="noopener noreferrer">${q[0]} ${AR}</a>`).join('')+`</div>${av?'':'<p class="pj-note">No public demo, repository or document is linked for this project yet. Open the brief for the stack and scope, or ask Kookie about it.</p>'}</div></div>`}).join('')+`</div></div>`;

  if(L==='skills')return `<div class="list lay-skills">`+its.map((x,n)=>{const parts=String(x[1]||'').split(',').map(t=>t.trim()).filter(Boolean),tags=parts.length>1;return `<div class="row it" style="--i:${n}"><div class="sk-top"><span class="sk-n" aria-hidden="true">${pad(n+1)}</span><span class="sk-ic" aria-hidden="true">${ico(x[2])}</span></div><div class="tx"><h3>${esc(x[0])}</h3></div>${tags?`<div class="sk-tags">`+parts.map(t=>`<span class="sk-tag">${esc(t)}</span>`).join('')+`</div>`:`<p>${esc(x[1])}</p>`}</div>`}).join('')+`</div>`;
  if(L==='education')return `<div class="list lay-education">`+its.map((x,n)=>`<div class="row it" style="--i:${n}"><div class="ed-top"><span class="ed-n" aria-hidden="true">${pad(n+1)}</span><span class="ed-ic" aria-hidden="true">${ico(x[2])}</span></div><div class="tx"><h3>${esc(x[0])}</h3><p>${esc(x[1])}</p></div></div>`).join('')+`</div>`;
  if(L==='contact')return `<div class="list lay-contact">`+its.map((x,n)=>{const U=safeUrl(x[3]),T=U?'a':'div';return `<${T} class="row it${n===0?' pri':''}" style="--i:${n}"${U?` href="${esc(U)}" target="_blank" rel="noopener noreferrer"${U.startsWith('mailto')?' data-copy="'+esc(U.slice(7))+'"':''}`:''}><span class="ic c-ic" aria-hidden="true">${ico(x[2])}</span><span class="c-ar" aria-hidden="true">${AR}</span><h3>${esc(x[0])}</h3><p>${esc(x[1])}</p></${T}>`}).join('')+`</div>`;
  if(L==='experience')return `<div class="list lay-experience">`+its.map((x,n)=>{const ac=!!(x[4]||lk(x).length),U=ac?'':safeUrl(x[3]),T=U?'a':'div',raw=String(x[1]||''),parts=raw.split(/\s+[·\u2022]\s+/),co=parts.length>1?parts.shift():'',when=parts.join(' · ');return `<${T} class="row it exp-row${ac?' acc':''}" style="--i:${n}"${ac?' tabindex="0" role="button" aria-expanded="false"':''}${U?` href="${esc(U)}" target="_blank" rel="noopener noreferrer"`:''}><span class="exp-n" aria-hidden="true">${pad(n+1)}</span><div class="tx">${co?`<p class="exp-co">${esc(co)}</p>`:''}<h3>${esc(x[0])}</h3>${when?`<p class="exp-when">${esc(when)}</p>`:''}${!co?`<p>${esc(raw)}</p>`:''}${accMore(x)}</div>${ac?'<span class="pl" aria-hidden="true"></span>':''}</${T}>`}).join('')+`</div>`;
  return `<div class="list lay-list">`+its.map((x,n)=>{const U=safeUrl(x[3]),d=x[4],P=PV.meta(x),av=PV.has(P),pv=(av||P.pdf)?`<button type="button" class="li-pv" data-pv-item="${esc(s.id)}:${n}" aria-label="${av?esc(P.typeLabel)+' preview':'Open document'}: ${esc(x[0])}">${PV.icon(P.type)}<span>${P.type==='pdf'?'Preview PDF':(av?'Preview':'Open')}</span></button>`:'';return `<div class="row it" style="--i:${n}"><span class="li-n" aria-hidden="true">${pad(n+1)}</span><div class="tx">${U?`<h3><a href="${esc(U)}" target="_blank" rel="noopener noreferrer">${esc(x[0])}</a></h3>`:`<h3>${esc(x[0])}</h3>`}<p>${esc(x[1])}</p>${d?`<p class="li-d">${esc(d)}</p>`:''}${P.tech.length?`<div class="pj-chips">${P.tech.map(t=>`<span class="pj-chip">${esc(t)}</span>`).join('')}</div>`:''}</div>${pv||U?`<div class="li-acts">${pv}${U?`<a class="li-pv li-ar" href="${esc(U)}" target="_blank" rel="noopener noreferrer" aria-label="${esc(x[0])} (opens in a new tab)">${AR}</a>`:''}</div>`:''}</div>`}).join('')+`</div>`;

 };
 $('#secs').innerHTML=PGS().map(s=>`<section id="${esc(s.id)}" data-a="${esc(s.a)}" style="--c:${esc(s.c)}">${head(s)}${secBody(s)}${s.id==='about'?'<div class="stat-strip" data-strip></div>':''}${s.layout==='contact'?RTG:''}</section>`).join('');
 if(PAGE&&!S.some(s=>s.id===PAGE))$('#secs').innerHTML='<div class="nf"><div class="eb"><span class="ix pg-ix" aria-hidden="true"></span><i class="eb-l" aria-hidden="true"></i><span class="eb-k">Error 404</span></div><h2>Page not found.</h2><p>This page is not available. <a href="/">Back to the portfolio</a></p></div>';
 renderDrawer();renderHeroStats();initPj();document.querySelectorAll('.lk a').forEach(a=>['click','keydown'].forEach(ev=>a.addEventListener(ev,e=>e.stopPropagation())));document.querySelectorAll('.it,.hd').forEach(e=>io.observe(e));
}
'''
_i = render.index('function renderSecs(){'); _j = render.index('function renderConnect', _i)
render = render[:_i] + NEW_SECS + render[_j:]
render = render.replace("document.querySelector('h1').textContent=H.name||'';", "setHeroName(H.name);")
render = render.replace("function go(id){tour(false);closeAll();", "function go(id){closeAll();")
navblock = navblock.replace("function go(id){tour(false);closeAll();", "function go(id){closeAll();")
render = render.replace("(PAGE?'':'<button id=\"dTour\"><i>'+ico('auto')+'</i><span>Guided tour</span></button>')+", "")
render = render.replace("const dt=$('#dTour');if(dt)dt.onclick=()=>tour(true);", "")
# the guided-tour script is gone for good
_ti = misc.index('// Guided tour'); _tj = misc.index('// ---- page bar', _ti)
misc = misc[:_ti] + misc[_tj:]

# ---- new page ------------------------------------------------------------
CSS = r"""
:root{
  /* emerald theme shared by the whole site (robot, notebook, sections, chat) */
  --paper:#eaf3ee;--paper2:#dcebe3;--card:#f6fbf8;
  --ink:#0c2a22;--ink2:#2c4c42;--mut:#4f6d63;--m:#2c4c42;
  --red:#0b7a50;--red2:#075c3b;--ok:#0f8a5c;
  --em:#12a06a;--pri:#0d6e4c;--prihov:#0a5439;--deep:#0b3b2e;
  --line:rgba(12,42,34,.14);--line2:rgba(12,42,34,.3);
  --f-disp:"Bricolage Grotesque","Instrument Sans",system-ui,sans-serif;
  --f-body:"Instrument Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  --f-mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
  --ez:cubic-bezier(.2,.7,.2,1);
  color-scheme:light
}
*{box-sizing:border-box}
html{height:100%;scroll-padding-top:88px;overflow-x:hidden}
body{margin:0;min-height:100%;background:radial-gradient(920px 540px at 82% -4%,rgba(22,173,112,.13),transparent 62%) no-repeat,radial-gradient(760px 480px at -6% 30%,rgba(195,243,218,.55),transparent 64%) no-repeat,var(--paper);color:var(--ink);font:16px/1.62 var(--f-body);-webkit-font-smoothing:antialiased;overflow-x:clip}
::selection{background:rgba(18,160,106,.24)}
::-webkit-scrollbar{width:10px}::-webkit-scrollbar-track{background:var(--paper)}::-webkit-scrollbar-thumb{background:#b8d3c6;border-radius:8px}::-webkit-scrollbar-thumb:hover{background:#9bc0af}
h1,h2,h3,h4{font-family:var(--f-disp);font-weight:600;letter-spacing:-.02em;color:var(--ink)}
button{font:inherit;color:inherit;cursor:pointer}
a{color:inherit}
:focus-visible{outline:2px solid var(--red);outline-offset:3px;border-radius:4px}
.sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
.skip{position:fixed;left:16px;top:-60px;z-index:90;background:var(--pri);color:var(--card);padding:10px 16px;border-radius:8px;font-size:14px;text-decoration:none;transition:top .18s var(--ez)}
.skip:focus{top:12px}
#main:focus{outline:none}
#prog{position:fixed;top:0;left:0;height:3px;width:0;z-index:60;background:var(--red)}
/* ---------- nav ---------- */
nav{position:fixed;top:0;left:0;right:0;z-index:30;display:flex;align-items:center;gap:8px;
  padding:14px max(20px,calc(50vw - 580px));border-bottom:1px solid transparent;transition:background-color .25s var(--ez),border-color .25s var(--ez)}
nav.scrolled{background:rgba(234,243,238,.92);border-bottom-color:var(--line);backdrop-filter:blur(10px)}
.brand{display:inline-flex;align-items:center;gap:10px;text-decoration:none;font-family:var(--f-disp);font-weight:600;font-size:16px;letter-spacing:-.01em;color:var(--ink)}
.brand .mark{display:grid;place-items:center;width:32px;height:32px;border-radius:8px;font:600 11.5px/1 var(--f-mono);letter-spacing:0;
  color:var(--card);background:linear-gradient(135deg,#12a06a,#0b5a40)}
.brand .bn{white-space:nowrap}
.links{display:flex;gap:2px;margin-left:auto}
.links button{background:none;border:0;padding:10px 12px;border-radius:8px;font-size:14.5px;color:var(--ink2);transition:background-color .18s var(--ez),color .18s var(--ez)}
.links button:hover{color:var(--ink);background:rgba(12,42,34,.06)}
.ag-btn{display:inline-flex;align-items:center;gap:8px;margin-left:8px;min-height:40px;padding:0 14px;border-radius:10px;
  border:1px solid var(--pri);background:var(--pri);color:var(--card);font-size:14px;font-weight:600;white-space:nowrap;
  transition:background-color .18s var(--ez),border-color .18s var(--ez)}
.ag-btn:hover{background:var(--prihov);border-color:var(--prihov)}
.ag-btn svg{width:16px;height:16px;flex:none}
.ham{display:none;align-items:center;justify-content:center;width:40px;height:40px;background:none;border:1px solid var(--line2);border-radius:10px;font-size:17px;line-height:1}
.ham:hover{border-color:var(--ink)}
@media(max-width:860px){.links{display:none}.ham{display:inline-flex}.ag-btn{margin-left:auto}}
@media(max-width:360px){.brand .bn{display:none}nav{padding-left:14px;padding-right:14px}}
/* ---------- drawer ---------- */
.drawer{position:fixed;top:0;right:0;bottom:0;width:min(320px,86vw);z-index:50;background:var(--card);
  border-left:1px solid var(--line);padding:14px 12px 20px;transform:translateX(102%);visibility:hidden;
  transition:transform .26s var(--ez),visibility 0s .26s;display:flex;flex-direction:column;gap:2px;overflow-y:auto}
.drawer.on{transform:none;visibility:visible;transition-delay:0s}
.drawer>button:first-child{display:flex;justify-content:flex-end;align-items:center;min-height:40px;background:none;border:0;color:var(--ink2);padding:8px 10px;border-radius:8px;font-size:14px}
.drawer>button:first-child:hover{color:var(--ink);background:rgba(12,42,34,.06)}
.drawer .dg{font:500 12px/1 var(--f-mono);color:var(--mut);margin:20px 10px 6px}
.drawer #dlinks button,.drawer>button{text-align:left;background:none;border:0;min-height:44px;padding:10px;border-radius:8px;font-size:15px;color:var(--ink)}
.drawer #dlinks button:hover,.drawer>button:hover{background:rgba(12,42,34,.06)}
.drawer #dlinks button{display:flex;align-items:center;gap:10px;width:100%}
.drawer #dlinks button i{display:flex;width:18px;height:18px;color:var(--mut);flex:none}
.drawer #dlinks button i svg{width:18px;height:18px}
.drawer #dlinks button[aria-current=page]{background:rgba(12,42,34,.07);font-weight:600}
.drawer #dlinks button[aria-current=page] i{color:var(--red)}
/* ---------- main / hero ---------- */
main{padding:0 max(20px,calc(50vw - 580px))}
.hero{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:56px;align-items:center;
  max-width:1160px;min-height:100svh;margin:0 auto;padding:120px 0 64px}
.h-copy{min-width:0}
h1{font-size:clamp(2.75rem,7vw,5.4rem);line-height:1;margin:0 0 20px;letter-spacing:-.035em;color:var(--ink)}
.role{font-family:var(--f-disp);font-size:clamp(1.1rem,2vw,1.4rem);line-height:1.35;color:var(--ink2);margin:0 0 16px;font-weight:500}
#ty{color:var(--ink);font-weight:600}
.lead{max-width:46ch;color:var(--ink2);font-size:clamp(1rem,1.5vw,1.075rem);margin:0}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:32px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 20px;border-radius:10px;
  border:1px solid var(--line2);background:transparent;color:var(--ink);font-weight:550;font-size:15px;text-decoration:none;
  transition:background-color .18s var(--ez),border-color .18s var(--ez),color .18s var(--ez)}
.btn:hover{border-color:var(--ink);background:rgba(12,42,34,.05)}
.btn.p{background:var(--pri);border-color:var(--pri);color:var(--card)}
.btn.p:hover{background:var(--prihov);border-color:var(--prihov)}
.btn:active{transform:translateY(1px)}
.facts{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;margin:28px 0 0;font-size:14.5px;color:var(--ink2)}
.facts .open{display:inline-flex;align-items:center;gap:8px;color:var(--ink);font-weight:500}
.facts .open i{width:8px;height:8px;border-radius:50%;background:var(--ok);flex:none}
.facts .sep{width:1px;height:14px;background:var(--line2)}
.soc{display:flex;gap:8px;margin-top:24px}
.soc a{display:grid;place-items:center;width:40px;height:40px;border:1px solid var(--line);border-radius:10px;color:var(--ink2);
  transition:border-color .18s var(--ez),color .18s var(--ez),background-color .18s var(--ez)}
.soc a:hover{color:var(--ink);border-color:var(--ink);background:rgba(12,42,34,.04)}
.soc svg{width:18px;height:18px}
#exp{display:none}
/* hero specimen: a project notebook page */
.bench{position:relative;margin:0;min-width:0;background:var(--card);border:1px solid var(--line);border-radius:14px;
  padding:20px 24px 18px 46px;box-shadow:0 1px 0 rgba(12,42,34,.03),0 28px 48px -32px rgba(12,42,34,.4)}
.bench::before{content:"";position:absolute;left:26px;top:10px;bottom:10px;width:1px;background:rgba(18,160,106,.42)}
.bench-top{display:flex;align-items:center;justify-content:space-between;gap:12px;font:500 12px/1.2 var(--f-mono);color:var(--mut)}
.bench-top .no{color:var(--red)}
.bench-h{font-size:1.3rem;line-height:1.25;margin:10px 0 4px;letter-spacing:-.015em}
.bench-sub{margin:0 0 16px;color:var(--ink2);font-size:14px;line-height:1.5}
.bstep{position:relative}
.bstep + .bstep{margin-top:14px;padding-top:14px;border-top:1px dashed var(--line)}
.bstep .sn{position:absolute;left:-30px;top:2px;width:18px;text-align:right;font:500 11px/1.4 var(--f-mono);color:var(--red)}
.bl{display:block;font:500 12px/1.3 var(--f-mono);color:var(--ink);margin-bottom:8px}
.mini{width:100%;border-collapse:collapse;font-size:12.5px;line-height:1.35}
.mini th{font:400 11px/1.3 var(--f-mono);color:var(--mut);text-align:left;padding:0 8px 4px 0;border-bottom:1px solid var(--line2);white-space:nowrap}
.mini td{padding:5px 8px 5px 0;border-bottom:1px solid var(--line);color:var(--ink);white-space:nowrap}
.mini tr:last-child td{border-bottom:0;padding-bottom:0}
.mini .r{text-align:right;padding-right:0}
.bars{display:grid;gap:6px}
.bar{display:grid;grid-template-columns:96px minmax(0,1fr) 28px;align-items:center;gap:10px;font-size:12.5px;color:var(--ink2)}
.bar .tr{height:8px;background:var(--paper2);border-radius:2px;overflow:hidden}
.bar .tr i{display:block;height:100%;background:var(--ink);border-radius:2px}
.bar.hi{color:var(--ink);font-weight:500}
.bar.hi .tr i{background:var(--red)}
.bar b{font:500 12px/1 var(--f-mono);color:var(--ink);text-align:right}
.ship{display:flex;align-items:center;gap:10px;padding:10px 12px;border:1px solid var(--line2);border-radius:10px;background:var(--paper)}
.ship svg{width:20px;height:20px;flex:none;color:var(--ink)}
.ship b{display:block;font:600 13.5px/1.3 var(--f-disp);color:var(--ink)}
.ship span{display:block;font:400 11.5px/1.4 var(--f-mono);color:var(--mut)}
.bench figcaption{margin-top:14px;font:400 11px/1.4 var(--f-mono);color:var(--mut)}
/* project notebook slideshow: one project at a time, auto-advancing with dots, arrows and a pause control */
.bench .bctl{display:flex;align-items:center;gap:6px}
.bench .no{min-width:52px;text-align:right;font-variant-numeric:tabular-nums}
.bk-btn{display:inline-grid;place-items:center;width:28px;height:28px;padding:0;border:1px solid var(--line);border-radius:8px;background:transparent;color:var(--ink2);cursor:pointer;
  transition:border-color .18s var(--ez),color .18s var(--ez),background-color .18s var(--ez)}
.bk-btn:hover{border-color:var(--ink);color:var(--ink);background:rgba(12,42,34,.05)}
.bk-btn:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.bk-btn svg{width:14px;height:14px;display:block}
.bk-btn .ic-play{display:none}
#bkPause[aria-pressed="true"] .ic-play{display:block}
#bkPause[aria-pressed="true"] .ic-pause{display:none}
.bk-btn[hidden]{display:none}
.bench-view{position:relative}
.bench-slide{display:none}
.bench-slide.on{display:block;animation:bkIn .34s var(--ez) both}
.bench-view.measuring .bench-slide{display:block;animation:none}
@keyframes bkIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{font:500 11.5px/1.2 var(--f-mono);color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:99px;padding:6px 10px}
.flow{display:flex;flex-wrap:wrap;align-items:center;gap:6px 7px}
.flow .fx{display:inline-flex;align-items:center;gap:7px} /* arrow stays glued to the step it leads into when the row wraps */
.flow .fl{font:500 12px/1.2 var(--f-mono);color:var(--ink);background:var(--paper);border:1px solid var(--line2);border-radius:8px;padding:7px 10px}
.flow .ar{color:var(--mut);font:500 12px/1 var(--f-mono)}
.bench-dots{display:flex;justify-content:center;gap:0;margin-top:10px}
.bench-dots button{position:relative;display:grid;place-items:center;width:32px;height:32px;padding:0;border:0;border-radius:50%;background:none;cursor:pointer}
.bench-dots button::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--line2);transition:background-color .18s var(--ez),transform .18s var(--ez)}
.bench-dots button:hover::before{background:var(--ink2)}
.bench-dots button[aria-current="true"]::before{background:var(--red);transform:scale(1.25)}
.bench-dots button:focus-visible{outline:2px solid var(--ink);outline-offset:-2px}
@media(max-width:900px){
 .hero{grid-template-columns:minmax(0,1fr);gap:40px;min-height:0;padding:104px 0 48px}
 .bench{max-width:560px}
}
@media(max-width:400px){
 .bench{padding:18px 16px 16px 38px}
 .bench::before{left:20px}
 .bench-top{flex-wrap:wrap;row-gap:6px}
 .bk-btn{width:32px;height:32px}
 .bench .no{min-width:46px}
 .flow .fl{padding:6px 8px;font-size:11.5px}
 .bstep .sn{left:-24px;width:14px}
 .bar{grid-template-columns:84px minmax(0,1fr) 24px;gap:8px}
 .mini{font-size:12px}
}
/* ---------- sections ---------- */
#secs{counter-reset:sec}
#secs section{max-width:1160px;margin:0 auto;padding:72px 0 40px;scroll-margin-top:72px;counter-increment:sec;border-top:1px solid var(--line)}
.sh{display:grid;grid-template-columns:40px minmax(0,1fr);align-items:baseline;gap:12px;margin-bottom:28px}
.sh .ix::before{content:counter(sec,decimal-leading-zero);font:500 13px/1 var(--f-mono);color:var(--red)}
.sh h2{font-size:clamp(1.7rem,3.4vw,2.25rem);line-height:1.1;margin:0;letter-spacing:-.022em}
.list{position:relative}
.row{position:relative;display:grid;grid-template-columns:minmax(0,1fr);gap:8px;align-items:start;padding:20px 0;border-bottom:1px solid var(--line);color:inherit;text-decoration:none}
.row:last-child{border-bottom:0}
.row .ic{display:none}
.row.acc,a.row{cursor:pointer}
.row.acc{padding-right:36px}
.row h3{margin:0 0 4px;font-size:1.08rem;font-weight:600;letter-spacing:-.005em;line-height:1.35;color:var(--ink);transition:color .18s var(--ez)}
.row p{margin:0;color:var(--ink2);font-size:.98rem;max-width:68ch}
a.row:hover h3,.row.acc:hover h3{color:var(--red2)}
.row a:focus-visible{outline-offset:2px}
.more{display:grid;grid-template-rows:0fr;transition:grid-template-rows .28s var(--ez)}
.more p{overflow:hidden;min-height:0;margin:0;color:var(--ink2);font-size:.94rem}
.acc.open .more{grid-template-rows:1fr}
.acc.open .more p{margin-top:8px}
.pl{position:absolute;right:2px;top:22px;width:24px;height:24px}
.pl::before,.pl::after{content:"";position:absolute;left:50%;top:50%;width:12px;height:1.5px;margin:-.75px 0 0 -6px;background:var(--ink2);transition:transform .22s var(--ez)}
.pl::after{transform:rotate(90deg)}
.acc.open .pl::after{transform:rotate(0)}
.acc.open .pl::before{background:var(--red)}
/* projects: numbered entries */
#projects .list{display:block}
#projects .row{padding:24px 36px 24px 0}
#projects .row .num{font:500 12px/1 var(--f-mono);color:var(--red);letter-spacing:0}
#projects .row h3{font-size:1.2rem;padding-right:8px}
#projects .row p{font-size:.96rem}
#projects .row .pl{top:26px}
/* links inside entries */
.lk{display:flex;gap:18px;flex-wrap:wrap;margin-top:8px}
.lk a{display:inline-flex;align-items:center;min-height:32px;padding:4px 0;font:500 14px/1.2 var(--f-body);color:var(--ink);
  text-decoration:underline;text-decoration-color:var(--red);text-decoration-thickness:1.5px;text-underline-offset:4px;
  transition:color .18s var(--ez)}
.lk a:hover{color:var(--red2)}
/* skills: ruled index */
.list.flexg{display:block}
.bx{display:block!important;padding:16px 0!important;border:0;border-bottom:1px solid var(--line);border-radius:0;background:none}
.bx .tx{display:grid;grid-template-columns:200px minmax(0,1fr);gap:20px;align-items:baseline}
.bx:last-child{border-bottom:0}
.bx h3{font-size:1rem;margin:0}
.bx p{font-size:.95rem;line-height:1.6}
@media(max-width:640px){.bx .tx{grid-template-columns:minmax(0,1fr);gap:4px}}
/* education: two-column ruled list */
.list.edg{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:40px}
.edg .bx{display:block!important;padding:16px 0!important;border-bottom:1px solid var(--line)}
.edg .bx .tx{display:block}
.edg .bx h3{font-size:1rem;margin-bottom:4px}
.edg .bx p{font-size:.93rem}
@media(max-width:700px){.list.edg{grid-template-columns:minmax(0,1fr)}}
/* contact */
.list.con{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.con .row{display:flex;flex-direction:column;align-items:flex-start;gap:2px;padding:16px;border:1px solid var(--line);border-radius:12px;background:var(--card);min-width:0;transition:border-color .18s var(--ez)}
.con .row:hover{border-color:var(--ink)}
.con .row h3{font-size:.95rem;margin:0}
.con .row p{font:400 12.5px/1.5 var(--f-mono);color:var(--mut);word-break:break-word}
@media(max-width:760px){.list.con{grid-template-columns:repeat(2,minmax(0,1fr))}}
/* reach-out toggle */
.rt{display:flex;justify-content:center;margin:28px 0 0}
.tgl{display:inline-flex;align-items:center;gap:10px;min-height:40px;padding:6px 14px 6px 8px;border-radius:10px;border:1px solid var(--line2);background:transparent;color:var(--ink);font-size:14px;text-decoration:none;transition:border-color .18s var(--ez),background-color .18s var(--ez)}
.tgl:hover{border-color:var(--ink);background:rgba(12,42,34,.04)}
.tgl .tk{position:relative;width:34px;height:20px;border-radius:5px;background:var(--paper2);border:1px solid var(--line2);transition:background-color .2s var(--ez),border-color .2s var(--ez);flex:none}
.tgl .tk i{position:absolute;top:2px;left:2px;width:14px;height:14px;border-radius:3px;background:var(--ink2);transition:transform .2s var(--ez),background-color .2s var(--ez)}
.tgl.on .tk{background:var(--pri);border-color:var(--pri)}
.tgl.on .tk i{transform:translateX(14px);background:var(--card)}
/* footer, dots, toast */
footer{max-width:1160px;margin:0 auto;padding:28px 0 44px;border-top:1px solid var(--line);color:var(--mut);font-size:13.5px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 18px}
footer .soc{margin:0}
footer .soc a{width:36px;height:36px;border-radius:9px}
.ftr-links{display:inline-flex;align-items:center;gap:2px}
.lnk{background:none;border:0;color:var(--ink2);padding:10px 12px;border-radius:8px;font-size:14px;text-decoration:none;cursor:pointer}
.lnk:hover{color:var(--ink);background:rgba(12,42,34,.06)}
#dots{position:fixed;right:12px;top:50%;transform:translateY(-50%);z-index:19;display:flex;flex-direction:column;gap:2px}
#dots button{width:24px;height:24px;border:0;background:none;padding:0;position:relative;display:grid;place-items:center}
#dots button::before{content:"";width:6px;height:6px;border-radius:50%;border:1.5px solid var(--mut);background:transparent;transition:background-color .2s var(--ez),border-color .2s var(--ez),transform .2s var(--ez)}
#dots button.on::before{background:var(--red);border-color:var(--red);transform:scale(1.25)}
#dots button:hover::before{border-color:var(--ink)}
#dots button::after{content:attr(data-t);position:absolute;right:28px;top:50%;transform:translateY(-50%);font:500 12px/1.2 var(--f-body);color:var(--card);background:var(--pri);padding:5px 8px;border-radius:6px;opacity:0;pointer-events:none;transition:opacity .18s var(--ez);white-space:nowrap}
#dots button:hover::after,#dots button:focus-visible::after{opacity:1}
@media(max-width:1240px){#dots{display:none}}
#toast{position:fixed;left:50%;bottom:84px;transform:translate(-50%,12px);background:var(--deep);color:var(--card);padding:10px 16px;border-radius:8px;font-size:14px;opacity:0;transition:opacity .2s var(--ez),transform .2s var(--ez);z-index:80;pointer-events:none;max-width:calc(100vw - 32px);text-align:center}
#toast.on{opacity:1;transform:translate(-50%,0)}
/* modal */
.ov{position:fixed;inset:0;z-index:45;background:rgba(12,42,34,.42);display:none;padding:96px 16px 16px;overflow-y:auto}
.ov.on{display:block}
.box{max-width:480px;margin:0 auto;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:24px;box-shadow:0 24px 48px -24px rgba(12,42,34,.4)}
.box h3{font-size:1.2rem;margin:0 0 8px}
.box p{margin:0 0 16px;color:var(--ink2);font-size:.95rem}
.box input{width:100%;padding:11px 12px;border-radius:8px;border:1px solid var(--line2);background:var(--paper);color:var(--ink);font-size:16px}
/* section pages */
body.pg .hero,body.pg #dots,body.pg footer .lnk{display:none!important}
body.pg #secs section{padding-top:16px;border-top:0}
body.pg #secs .sh,body.pg .nf h2{display:none}
#pagebar{display:flex;flex-wrap:wrap;align-items:center;gap:16px;max-width:1160px;margin:0 auto;padding:96px 0 8px;position:relative;z-index:2}
#pagebar[hidden]{display:none}
#pagebar .pgh{font-size:clamp(1.8rem,4vw,2.5rem);line-height:1.12;margin:0;letter-spacing:-.025em}
#pagebar .pb{display:inline-flex;align-items:center;gap:4px;min-height:40px;padding:0 12px 0 8px;border-radius:9px;border:1px solid var(--line2);background:transparent;color:var(--ink);font-size:14px;font-weight:550;text-decoration:none;transition:border-color .18s var(--ez),background-color .18s var(--ez)}
#pagebar .pb:hover{border-color:var(--ink);background:rgba(12,42,34,.04)}
#pagebar .pb svg{width:16px;height:16px}
/* connect page */
.cnw{max-width:600px;margin:0 auto;position:relative;z-index:1}
.cnw .clead{color:var(--ink2);margin:0 0 24px}
.cf{display:grid;gap:16px;padding:24px;border:1px solid var(--line);border-radius:14px;background:var(--card)}
.cf label{display:grid;gap:6px;font-size:13.5px;font-weight:500;color:var(--ink)}
.cf input,.cf textarea{width:100%;background:var(--paper);border:1px solid var(--line2);border-radius:8px;padding:11px 12px;color:var(--ink);font:inherit;font-size:16px;transition:border-color .18s var(--ez)}
.cf textarea{min-height:140px;resize:vertical}
.cf input:focus,.cf textarea:focus{outline:2px solid var(--red);outline-offset:1px;border-color:var(--ink)}
.cf .hp{position:absolute!important;left:-9999px;width:1px!important;height:1px!important;opacity:0;overflow:hidden}
.cf .go{justify-self:start;min-height:48px;padding:0 22px;border-radius:10px;border:0;background:var(--pri);color:var(--card);font-weight:600;font-size:15px;transition:background-color .18s var(--ez)}
.cf .go:hover:not(:disabled){background:var(--prihov)}
.cf .go:disabled{opacity:.55;cursor:wait}
.cf .fm{min-height:1.2em;font-size:13.5px;color:var(--red2);margin:0}
.cor{display:flex;align-items:center;gap:14px;color:var(--mut);font:500 12.5px/1 var(--f-mono);margin:20px 0}
.cor::before,.cor::after{content:"";flex:1;height:1px;background:var(--line)}
.wa{display:flex;align-items:center;justify-content:center;gap:10px;min-height:48px;padding:0 20px;border-radius:10px;border:1px solid var(--line2);background:transparent;color:var(--ink);font-weight:550;font-size:15px;text-decoration:none;transition:border-color .18s var(--ez),background-color .18s var(--ez)}
.wa:hover{border-color:var(--ink);background:rgba(12,42,34,.04)}
.wa svg{width:20px;height:20px}
.cdone{padding:28px 24px;text-align:center;border:1px solid var(--line);border-radius:14px;background:var(--card)}
.cdone svg{width:36px;height:36px;color:var(--ok);margin-bottom:8px}
.cdone h3{margin:0 0 6px;font-size:1.2rem}
.cdone p{margin:0;color:var(--ink2)}
.nf{max-width:640px;margin:0 auto;padding:40px 0;text-align:center;color:var(--ink2)}
/* ---------- companion chat ---------- */
.ag{position:fixed;inset:0;z-index:70;display:none;justify-content:flex-end;align-items:flex-end;padding:20px;
  background:rgba(12,42,34,.38);backdrop-filter:blur(2px)}
.ag.on{display:flex}
.ag-card{width:min(420px,100%);height:min(620px,calc(100svh - 40px));display:flex;flex-direction:column;
  background:var(--card);border:1px solid var(--line2);border-radius:16px;box-shadow:0 28px 56px -24px rgba(12,42,34,.5);overflow:hidden;animation:agIn .22s var(--ez) both}
@keyframes agIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.ag-h{display:flex;align-items:center;gap:12px;padding:14px 16px;border-bottom:1px solid var(--line)}
.ag-av{width:36px;height:36px;border-radius:10px;display:grid;place-items:center;flex:none;background:var(--pri);color:var(--card)}
.ag-av svg{width:19px;height:19px}
.ag-h .tt{font-family:var(--f-disp);font-weight:600;font-size:15px;line-height:1.25}
.ag-h .st2{font-size:12.5px;line-height:1.35;color:var(--mut);margin-top:1px}
.ag-x{margin-left:auto;display:grid;place-items:center;width:40px;height:40px;flex:none;background:none;border:0;color:var(--ink2);font-size:17px;line-height:1;border-radius:9px;transition:background-color .18s var(--ez),color .18s var(--ez)}
.ag-x:hover{color:var(--ink);background:rgba(12,42,34,.07)}
.ag-log{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:10px;scrollbar-width:thin}
.ag-m{max-width:88%;padding:10px 13px;border-radius:12px;font-size:14px;line-height:1.55;white-space:pre-line;overflow-wrap:anywhere}
.ag-m.bot{align-self:flex-start;background:var(--paper);border:1px solid var(--line);border-bottom-left-radius:4px;color:var(--ink)}
.ag-m.me{align-self:flex-end;background:var(--pri);border-bottom-right-radius:4px;color:var(--card)}
.ag-m a{color:var(--red2);text-decoration:underline;text-underline-offset:2px;word-break:break-word}
.ag-m.me a{color:var(--card)}
.ag-m.pulse{align-self:flex-start;padding-left:2px;border:0;background:none;color:var(--mut);font-size:13.5px}
.ag-m.pulse::after{content:"";display:inline-block;width:14px;height:1em;margin-left:2px;vertical-align:-2px;
  background:radial-gradient(circle 2px at 2px 70%,currentColor 96%,transparent),radial-gradient(circle 2px at 7px 70%,currentColor 96%,transparent),radial-gradient(circle 2px at 12px 70%,currentColor 96%,transparent);
  animation:agDots 1.1s ease-in-out infinite}
@keyframes agDots{0%,100%{opacity:.25}50%{opacity:1}}
.ag-sug{display:flex;gap:6px;flex-wrap:wrap;padding:0 16px 12px}
.ag-sug:empty{display:none}
.ag-sug button{min-height:36px;font-size:13px;padding:6px 12px;border-radius:8px;border:1px solid var(--line2);background:transparent;color:var(--ink2);transition:border-color .18s var(--ez),color .18s var(--ez),background-color .18s var(--ez)}
.ag-sug button:hover{color:var(--ink);border-color:var(--ink);background:var(--paper)}
.ag-form{display:flex;gap:8px;padding:12px 14px;border-top:1px solid var(--line)}
.ag-form input{flex:1;min-width:0;height:44px;background:var(--paper);border:1px solid var(--line2);border-radius:10px;padding:0 12px;color:var(--ink);font:inherit;font-size:16px;transition:border-color .18s var(--ez)}
.ag-form input:focus{outline:2px solid var(--red);outline-offset:1px;border-color:var(--ink)}
.ag-form button{display:grid;place-items:center;width:44px;height:44px;flex:none;border-radius:10px;border:0;background:var(--pri);color:var(--card);transition:background-color .18s var(--ez)}
.ag-form button:hover:not(:disabled){background:var(--prihov)}
.ag-form button:disabled{opacity:.5;cursor:wait}
.ag-form svg{width:18px;height:18px}
.ag-foot{margin:0;padding:0 16px 14px;font-size:12px;line-height:1.5;color:var(--mut);text-align:center}
.ag-foot a{color:var(--ink);text-decoration:underline;text-decoration-color:var(--red);text-underline-offset:3px}
@media(max-width:620px){
 .ag{padding:0;align-items:flex-end}
 .ag-card{width:100%;height:88svh;max-height:88svh;border-radius:16px 16px 0 0;border-left:0;border-right:0;border-bottom:0}
}
/* ---------- companion robot ---------- */
.rb{position:fixed;left:0;bottom:env(safe-area-inset-bottom,0px);z-index:22;width:93px;pointer-events:none;transform:translate3d(24px,0,0);will-change:transform;transition:opacity .42s var(--ez)}
.rb.rb-perch{z-index:31} /* perched up on the surname in the hero (on phones that sits over the top bar) */
/* held back (invisible, inert) until the first-visit photo intro has fully contracted back into the avatar; then it fades in and starts */
.rb.rb-hold{opacity:0;visibility:hidden}
.rb.rb-hold .rb-char{pointer-events:none}
.rb-char{position:relative;display:block;width:93px;height:111px;padding:0;margin:0;border:0;background:none;pointer-events:auto;cursor:grab;border-radius:10px;-webkit-tap-highlight-color:transparent;touch-action:none;-webkit-user-select:none;user-select:none}
.rb-char.rb-grab{cursor:grabbing}
.rb-zzz{position:absolute;left:62%;bottom:calc(100% - 10px);display:flex;gap:1px;align-items:flex-end;pointer-events:none;opacity:0;z-index:2;color:#16ad70;font-weight:800;font-size:10px;line-height:1;letter-spacing:.02em;text-shadow:0 1px 0 rgba(255,255,255,.55)}
.rb-zzz i{display:block;font-style:normal;opacity:0;transform:translate(0,3px) scale(.8)}
.rb-zzz.on{opacity:1}
.rb-zzz.on i{opacity:1;animation:rbZzz 1.9s linear infinite}
.rb-zzz.on i:nth-child(2){animation-delay:.32s;font-size:.82em}
.rb-zzz.on i:nth-child(3){animation-delay:.64s;font-size:.68em}
@keyframes rbZzz{0%{opacity:0;transform:translate(0,4px) scale(.7)}22%{opacity:1}70%{opacity:.9}100%{opacity:0;transform:translate(9px,-15px) scale(1.08)}}
.rb-dizzy{position:absolute;left:50%;top:-15px;width:54px;height:30px;margin-left:-27px;pointer-events:none;opacity:0;z-index:2;transition:opacity .16s var(--ez)}
.rb-dizzy.on{opacity:1}
.rb-dz-o{position:absolute;left:50%;top:50%;width:0;height:0;animation:rbDizzy .95s linear infinite}
.rb-dz-o span{position:absolute;left:0;top:0;width:0;height:0;transform:rotate(var(--a)) translateY(-12px)}
.rb-dz-o svg{display:block;width:12px;height:12px;margin:-6px 0 0 -6px;fill:#f4b02a;stroke:#7a4a00;stroke-width:1.3;stroke-linejoin:round;filter:drop-shadow(0 1px 0 rgba(255,255,255,.7));animation:rbDizzyR .95s linear infinite}
@keyframes rbDizzy{to{transform:rotate(360deg)}}
@keyframes rbDizzyR{from{transform:rotate(0)}to{transform:rotate(-360deg)}}
@media(prefers-reduced-motion:reduce){.rb-dizzy{display:none}}
.rb-poster,.rb-canvas{position:absolute;left:50%;bottom:-13px;width:167px;height:140px;margin-left:-83.5px;pointer-events:none}
.rb-poster{-webkit-user-drag:none;user-select:none;transition:opacity .3s var(--ez)}
.rb-canvas{width:167px;height:140px;opacity:0;transition:opacity .32s var(--ez)}
.rb-webgl .rb-canvas{opacity:1}
.rb-webgl .rb-poster{opacity:0}
.rb-char:focus-visible{outline:2px solid var(--red);outline-offset:4px}
.rb-bubble{position:absolute;bottom:calc(100% + 9px);left:calc(50% + var(--bx,0px));transform:translate(-50%,8px) scale(.97);transform-origin:50% 100%;width:max-content;max-width:min(282px,78vw);background:var(--card);border:1px solid var(--line2);border-radius:12px;padding:12px 32px 12px 14px;box-shadow:0 14px 30px -18px rgba(12,42,34,.5);opacity:0;visibility:hidden;pointer-events:none;transition:opacity .2s var(--ez),transform .2s var(--ez),visibility 0s .2s;z-index:3}
.rb-bubble.on{opacity:1;visibility:visible;transform:translate(-50%,0) scale(1);pointer-events:auto;transition-delay:0s}
.rb-bubble::after{content:"";position:absolute;left:var(--ax,50%);bottom:-6px;width:10px;height:10px;margin-left:-5px;background:var(--card);border-right:1px solid var(--line2);border-bottom:1px solid var(--line2);transform:rotate(45deg)}
.rb-bubble p{margin:0;font-size:13.5px;line-height:1.5;color:var(--ink)}
.rb-bx{position:absolute;right:2px;top:2px;width:30px;height:30px;border:0;background:none;border-radius:8px;color:var(--mut);font-size:11px;line-height:1;display:grid;place-items:center}
.rb-bx:hover{color:var(--ink);background:rgba(12,42,34,.06)}
.rb-acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px}
.rb-acts:empty{display:none}
.rb-acts button{min-height:32px;padding:4px 10px;border-radius:8px;border:1px solid var(--line2);background:transparent;color:var(--ink2);font-size:12.5px;font-weight:500;transition:border-color .16s var(--ez),background-color .16s var(--ez),color .16s var(--ez)}
.rb-acts button:hover{color:var(--ink);border-color:var(--ink);background:var(--paper)}
.rb-acts button.pri{background:var(--pri);border-color:var(--pri);color:var(--card)}
.rb-acts button.pri:hover{background:var(--prihov);color:var(--card)}
body.rb-chat .rb{pointer-events:none}
@media(min-width:821px){body.rb-chat .rb{z-index:71}}
.ag-h>div:not(.ag-tools){min-width:0;flex:1}
.ag-h .tt,.ag-h .st2{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ag-tools{margin-left:auto;display:flex;align-items:center;gap:2px;flex:none}
.ag-ic{display:grid;place-items:center;width:38px;height:38px;flex:none;background:none;border:0;color:var(--ink2);line-height:1;border-radius:9px;transition:background-color .18s var(--ez),color .18s var(--ez)}
.ag-ic:hover{color:var(--ink);background:rgba(12,42,34,.07)}
.ag-ic svg{width:16px;height:16px}
.ag-ic .ic-play{display:none}
.ag-ic[aria-pressed=true]{color:var(--red)}
.ag-ic[aria-pressed=true] .ic-pause{display:none}
.ag-ic[aria-pressed=true] .ic-play{display:block}
.ag-h .ag-x{margin-left:0}
.ag-av.rb-av{width:42px;height:42px;background:var(--paper);border:1px solid var(--line);border-radius:11px;overflow:hidden;display:grid;place-items:center}
.ag-av.rb-av img{width:100%;height:100%;display:block;object-fit:contain;pointer-events:none;-webkit-user-drag:none;user-select:none}
.ag-av.rb-av.thinking img{animation:rbThink 1.15s ease-in-out infinite}
@keyframes rbThink{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-2px) rotate(-5deg)}}
@media(prefers-reduced-motion:reduce){.ag-av.rb-av.thinking img{animation:none}}
@media(max-width:820px){
 /* phones: the robot is HALF the size it used to be on small screens (56x75 box over a 112.5x94.5 canvas) */
 .rb{width:56px}
 .rb-zzz{font-size:10px;bottom:calc(100% - 6px);left:60%}
 .rb-dizzy{top:-4px;width:44px;height:24px;margin-left:-22px}
 .rb-dz-o span{transform:rotate(var(--a)) translateY(-10px)}
 .rb-dz-o svg{width:10px;height:10px;margin:-5px 0 0 -5px}
 .rb-char{width:56px;height:75px;border-radius:7px}
 .rb-poster,.rb-canvas{bottom:-8px;width:112.5px;height:94.5px;margin-left:-56.25px}
 body.rb-chat .rb{opacity:0}
 body.rb-chat .rb-char{pointer-events:none}
}
@media(max-width:380px){
 .ag-h{padding:12px 10px 12px 12px;gap:8px}
 .ag-av.rb-av{width:36px;height:36px}
 .ag-h .tt{font-size:14px}
 .ag-ic{width:34px;height:34px}
 .ag-h .ag-x{width:36px;height:36px}
}
/* ================= v4 editorial format ================= */
/* hero */
.hero{gap:48px;padding:130px 0 72px}
.h-pill{display:inline-flex;align-items:center;flex-wrap:wrap;gap:9px;margin:0 0 24px;padding:7px 14px;border:1px solid var(--line2);border-radius:99px;background:rgba(246,251,248,.72);font:500 10.5px/1.2 var(--f-mono);letter-spacing:.11em;text-transform:uppercase;color:var(--ink2)}
.h-pill>i{width:7px;height:7px;border-radius:50%;background:var(--em);box-shadow:0 0 0 3px rgba(18,160,106,.18);flex:none}
.h-pill .dot{color:var(--mut)}
.kicker{margin:0 0 14px;font:500 12px/1.4 var(--f-mono);letter-spacing:.16em;text-transform:uppercase;color:var(--red)}
.hero h1{font-size:clamp(3.1rem,8vw,6.3rem);line-height:.92;letter-spacing:-.045em;margin:0 0 24px;font-weight:650}
.h1-a,.h1-b,.h2-a,.h2-b{display:block}
.h1-b,.h2-b{color:transparent;-webkit-text-stroke:1.5px rgba(12,42,34,.6)}
@supports not ((-webkit-text-stroke:1px #000) or (text-stroke:1px #000)){.h1-b,.h2-b{color:var(--ink2)}}
.hero .role{margin-bottom:12px}
.hero .lead{max-width:52ch}
.hero .facts{margin:24px 0 0;gap:8px 8px}
.hero .facts .chip{padding:5px 11px;font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;background:transparent}
.hero .cta{margin-top:26px;gap:10px}
.hero .btn{min-height:50px;padding:0 22px;border-radius:9px}
.hero .btn.p{box-shadow:0 16px 28px -18px rgba(13,110,76,.85)}
.h-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(112px,1fr));margin-top:28px;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:rgba(246,251,248,.6);max-width:480px}
.h-stats[hidden]{display:none}
.h-stat{display:flex;flex-direction:column;gap:4px;padding:13px 16px;border-right:1px solid var(--line)}
.h-stat:last-child{border-right:0}
.h-stat b{font:650 1.55rem/1 var(--f-disp);letter-spacing:-.03em;color:var(--ink)}
.h-stat.hi b{color:var(--red)}
.h-stat span{font:500 10px/1.25 var(--f-mono);letter-spacing:.09em;text-transform:uppercase;color:var(--mut)}
/* section headers: numbered eyebrow + solid/outline two-line heading */
#secs section{padding:88px 0 56px}
.sh.hd{display:block;margin-bottom:42px}
.sh.hd .eb{display:inline-flex;align-items:center;gap:10px;margin-bottom:22px;font:500 10.5px/1 var(--f-mono);letter-spacing:.15em;text-transform:uppercase;color:var(--ink2)}
.sh.hd .eb .ix{display:inline-flex}
.sh.hd .eb .ix::before{content:counter(sec,decimal-leading-zero);display:inline-grid;place-items:center;min-width:28px;height:24px;padding:0 8px;border-radius:99px;background:rgba(18,160,106,.13);color:var(--red);font:600 10px/1 var(--f-mono);letter-spacing:.06em}
.sh.hd .eb .eb-l{width:26px;height:1px;background:var(--line2)}
.sh.hd h2{font-size:clamp(2.5rem,6.2vw,4.8rem);line-height:.94;letter-spacing:-.045em;margin:0;font-weight:650}
.sh.hd .h2-b{margin-top:.05em;-webkit-text-stroke-width:1.25px}
/* list layout (about, research) */
.lay-list .row{display:grid;grid-template-columns:56px minmax(0,1fr) auto;gap:8px 18px;align-items:start;padding:26px 0}
.lay-list .row:first-child{padding-top:6px}
.li-n,.exp-n,.ed-n,.sk-n{font:500 11.5px/1.6 var(--f-mono);letter-spacing:.08em;color:var(--red)}
.lay-list .row h3{font-size:clamp(1.35rem,2.3vw,1.85rem);letter-spacing:-.025em;line-height:1.15;margin-bottom:10px;font-weight:600}
.lay-list .row p{font-size:1.02rem;line-height:1.68;max-width:74ch}
.lay-list .li-d{margin-top:10px;color:var(--mut);font-size:.92rem}
.li-ar{display:inline-grid;place-items:center;width:38px;height:38px;border:1px solid var(--line2);border-radius:50%;color:var(--ink2);transition:border-color .18s var(--ez),color .18s var(--ez),transform .18s var(--ez)}
.li-ar svg{width:16px;height:16px}
a.row:hover .li-ar{border-color:var(--red);color:var(--red);transform:translate(2px,-2px)}
.empty-sec{margin:0;padding:24px 0;color:var(--mut);font:400 14px/1.5 var(--f-mono)}
/* stat strip (about) */
.stat-strip{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin-top:38px;border:1px solid var(--line);border-radius:14px;background:var(--card);overflow:hidden}
.stat-cell{display:flex;flex-direction:column;gap:6px;padding:22px 24px;border-right:1px solid var(--line)}
.stat-cell:last-child{border-right:0}
.stat-cell b{font:650 clamp(1.8rem,3.4vw,2.6rem)/1 var(--f-disp);letter-spacing:-.04em;color:var(--ink)}
.stat-cell.hi b{color:var(--red)}
.stat-cell span{font:500 10.5px/1.3 var(--f-mono);letter-spacing:.1em;text-transform:uppercase;color:var(--mut)}
@media(max-width:700px){
 .stat-strip{grid-template-columns:repeat(2,minmax(0,1fr))}
 .stat-cell:nth-child(2n){border-right:0}
 .stat-cell{border-bottom:1px solid var(--line)}
 .stat-cell:nth-last-child(-n+2){border-bottom:0}
}
@media(max-width:520px){.lay-list .row{grid-template-columns:40px minmax(0,1fr);gap:4px 12px}.li-ar{display:none}}
/* skills: numbered category cards */
.lay-skills{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.lay-skills .row{display:flex;flex-direction:column;align-items:stretch;gap:0;min-height:228px;padding:22px 22px 24px;border:1px solid var(--line);border-radius:14px;background:var(--card);transition:border-color .2s var(--ez),transform .2s var(--ez),box-shadow .2s var(--ez)}
.lay-skills .row:hover{border-color:var(--line2);transform:translateY(-2px);box-shadow:0 18px 34px -26px rgba(12,42,34,.45)}
.sk-top{display:flex;flex-direction:row-reverse;align-items:center;justify-content:space-between;margin-bottom:32px}
.sk-ic{display:inline-grid;place-items:center;width:38px;height:38px;border-radius:10px;background:rgba(18,160,106,.1);color:var(--red)}
.sk-ic svg{width:20px;height:20px}
.lay-skills .row h3{font-size:1.3rem;line-height:1.22;margin-bottom:14px;letter-spacing:-.02em}
.sk-tags{display:flex;flex-wrap:wrap;gap:6px}
.sk-tag{font:500 11px/1.35 var(--f-mono);color:var(--ink2);background:var(--paper);border:1px solid var(--line);border-radius:99px;padding:4px 9px}
.lay-skills .row p{font-size:.94rem;line-height:1.62;color:var(--ink2)}
@media(max-width:980px){.lay-skills{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:620px){.lay-skills{grid-template-columns:minmax(0,1fr)}.lay-skills .row{min-height:0}.sk-top{margin-bottom:20px}}
/* education: numbered cards */
.lay-education{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.lay-education .row{display:flex;flex-direction:column;gap:0;padding:22px;border:1px solid var(--line);border-radius:14px;background:var(--card);transition:border-color .2s var(--ez)}
.lay-education .row:hover{border-color:var(--line2)}
.ed-top{display:flex;flex-direction:row-reverse;align-items:center;justify-content:space-between;margin-bottom:18px}
.ed-ic{display:inline-grid;place-items:center;width:36px;height:36px;border-radius:10px;background:rgba(18,160,106,.1);color:var(--red)}
.ed-ic svg{width:19px;height:19px}
.lay-education .row h3{font-size:1.12rem;line-height:1.32;margin-bottom:8px;letter-spacing:-.01em}
.lay-education .row p{font-size:.93rem;line-height:1.6;color:var(--ink2)}
@media(max-width:700px){.lay-education{grid-template-columns:minmax(0,1fr)}}
/* experience: timeline rows */
.lay-experience{display:block}
.exp-row{display:grid!important;grid-template-columns:56px minmax(0,1fr);gap:6px 18px;align-items:start;padding:30px 0!important;border-bottom:1px solid var(--line)}
.exp-row:first-child{border-top:1px solid var(--line)}
.exp-n{padding-top:6px}
.exp-row .exp-co{margin:0 0 8px;font:500 11.5px/1.4 var(--f-mono);letter-spacing:.12em;text-transform:uppercase;color:var(--red)}
.exp-row h3{font-size:clamp(1.5rem,3vw,2.25rem);line-height:1.1;letter-spacing:-.03em;margin:0 0 12px;font-weight:600}
.exp-row .exp-when{margin:0;font:400 13px/1.5 var(--f-mono);color:var(--mut)}
.exp-row.acc{padding-right:40px!important}
.exp-row .pl{top:32px}
@media(max-width:600px){.exp-row{grid-template-columns:minmax(0,1fr)!important;gap:4px}.exp-n{padding-top:0}}
/* projects: tab strip + preview panel */
.pj{display:block}
.pj-tabs{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin-bottom:24px}
.pj-tab{display:flex;flex-direction:column;align-items:flex-start;gap:8px;min-height:90px;padding:14px 16px;text-align:left;border:1px solid var(--line);border-radius:12px;background:var(--card);color:var(--ink2);transition:border-color .2s var(--ez),background-color .2s var(--ez),color .2s var(--ez),transform .2s var(--ez)}
.pj-tab:hover{border-color:var(--line2);color:var(--ink);transform:translateY(-1px)}
.pj-tab[aria-selected=true]{border-color:var(--red);color:var(--ink);background:linear-gradient(160deg,rgba(18,160,106,.17),rgba(18,160,106,.04));box-shadow:inset 0 0 0 1px rgba(18,160,106,.22)}
.pj-n{font:500 11px/1 var(--f-mono);letter-spacing:.08em;color:var(--red)}
.pj-name{font:600 14px/1.3 var(--f-disp);letter-spacing:-.01em}
.pj-panels{position:relative;border:1px solid var(--line);border-radius:16px;background:var(--card);overflow:hidden}
.pj-panel{display:grid;grid-template-columns:minmax(0,.95fr) minmax(0,1.05fr);gap:34px;align-items:center;padding:26px}
.pj-panel[hidden]{display:none}
.pj-panel:focus-visible{outline-offset:-3px}
.pj-visual{position:relative;display:flex;flex-direction:column;justify-content:space-between;min-height:284px;padding:18px 20px 20px;border-radius:12px;border:1px solid rgba(12,42,34,.16);background:radial-gradient(340px 220px at 82% 12%,rgba(18,160,106,.34),transparent 70%),linear-gradient(150deg,#0f4b39,#082a22 70%);color:#e9f8f0;overflow:hidden}
.pj-visual::before{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.06) 1px,transparent 1px);background-size:28px 28px}
.pj-vtop{position:relative;display:flex;align-items:center;gap:6px;font:500 10.5px/1 var(--f-mono);letter-spacing:.1em;text-transform:uppercase;color:rgba(233,248,240,.8);z-index:1}
.pj-vd{width:7px;height:7px;border-radius:50%;background:rgba(195,243,218,.75);flex:none}
.pj-vname{margin-left:8px;font-size:11px;letter-spacing:.02em;text-transform:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:rgba(233,248,240,.92)}
.pj-vic{position:relative;z-index:1;display:inline-grid;place-items:center;width:62px;height:62px;border-radius:16px;border:1px solid rgba(195,243,218,.35);background:rgba(195,243,218,.12);color:#c3f3da}
.pj-vic svg{width:28px;height:28px}
.pj-vno{position:absolute;right:16px;bottom:20px;font:650 clamp(4.4rem,7.5vw,6.4rem)/.9 var(--f-disp);letter-spacing:-.05em;color:transparent;-webkit-text-stroke:1.4px rgba(195,243,218,.55);z-index:1}
.pj-vfoot{position:relative;z-index:1;display:flex;gap:5px}
.pj-vfoot i{display:block;height:3px;border-radius:99px;background:rgba(195,243,218,.85)}
.pj-vfoot i:nth-child(1){width:42px}.pj-vfoot i:nth-child(2){width:18px;opacity:.65}.pj-vfoot i:nth-child(3){width:8px;opacity:.45}
.pj-info{min-width:0;padding:4px 10px 4px 0}
.pj-eyebrow{margin:0 0 12px;font:500 11px/1.4 var(--f-mono);letter-spacing:.15em;text-transform:uppercase;color:var(--red)}
.pj-info h3{font-size:clamp(1.6rem,3.1vw,2.4rem);line-height:1.08;letter-spacing:-.03em;margin:0 0 14px;font-weight:600}
.pj-body{margin:0 0 14px;color:var(--ink2);font-size:1.02rem;line-height:1.62;max-width:52ch}
.pj-det{margin:0;padding:12px 14px;border-left:2px solid var(--red);background:var(--paper);border-radius:0 8px 8px 0;color:var(--ink2);font-size:.9rem;line-height:1.6}
.pj-det b{display:block;margin-bottom:3px;font:500 10.5px/1.3 var(--f-mono);letter-spacing:.12em;text-transform:uppercase;color:var(--mut)}
.pj-links{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.pj-links a{display:inline-flex;align-items:center;gap:8px;min-height:42px;padding:0 16px;border-radius:9px;border:1px solid var(--line2);color:var(--ink);font-weight:550;font-size:14px;text-decoration:none;transition:border-color .18s var(--ez),background-color .18s var(--ez),color .18s var(--ez)}
.pj-links a:hover{border-color:var(--ink);background:rgba(12,42,34,.05)}
.pj-links a.pri{background:var(--pri);border-color:var(--pri);color:var(--card)}
.pj-links a.pri:hover{background:var(--prihov);border-color:var(--prihov)}
.pj-links svg{width:15px;height:15px}
@media(max-width:900px){.pj-tabs{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:860px){.pj-panel{grid-template-columns:minmax(0,1fr);gap:22px;padding:18px}.pj-visual{min-height:200px}.pj-info{padding:0 4px 6px}}
@media(max-width:560px){.pj-tabs{grid-template-columns:repeat(2,minmax(0,1fr))}.pj-tab{min-height:78px;padding:12px 13px}}
/* contact: centred CTA heading + action cards */
#secs #contact .sh.hd{text-align:center;margin-bottom:26px}
#secs #contact .sh.hd .eb{justify-content:center}
#secs #contact .sh.hd h2{margin:0 auto}
#contact .lay-contact{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:36px}
#contact .lay-contact .row{position:relative;display:flex;flex-direction:column;align-items:flex-start;gap:4px;min-height:150px;padding:20px 20px 22px;border:1px solid var(--line);border-radius:14px;background:var(--card);transition:border-color .2s var(--ez),transform .2s var(--ez),box-shadow .2s var(--ez)}
#contact .lay-contact .row:hover{border-color:var(--line2);transform:translateY(-2px);box-shadow:0 18px 34px -26px rgba(12,42,34,.45)}
.c-ic{display:inline-grid!important;place-items:center;width:38px;height:38px;border-radius:10px;background:rgba(18,160,106,.1);color:var(--red);margin-bottom:18px;flex:none}
.c-ic svg{width:19px;height:19px}
.c-ar{position:absolute;right:16px;top:16px;color:var(--mut)}
.c-ar svg{width:16px;height:16px}
#contact .lay-contact .row h3{font-size:1.1rem;margin:0}
#contact .lay-contact .row p{font:400 12.5px/1.5 var(--f-mono);color:var(--mut);word-break:break-word}
#contact .lay-contact .row.pri{background:linear-gradient(150deg,#0f7a56,#0a5a40);border-color:#0f7a56;color:var(--card)}
#contact .lay-contact .row.pri h3{color:var(--card)}
#contact .lay-contact .row.pri p{color:rgba(246,251,248,.84)}
#contact .lay-contact .row.pri .c-ic{background:rgba(246,251,248,.15);color:var(--card)}
#contact .lay-contact .row.pri .c-ar{color:var(--card)}
@media(max-width:760px){#contact .lay-contact{grid-template-columns:repeat(2,minmax(0,1fr))}#contact .lay-contact .row{min-height:136px;padding:16px}}
/* 404 + section page heading */
.nf{padding:64px 0}
.nf .eb{display:inline-flex;align-items:center;gap:10px;margin-bottom:16px;font:500 10.5px/1 var(--f-mono);letter-spacing:.15em;text-transform:uppercase;color:var(--mut)}
.nf .eb .ix{display:none}
.nf .eb .eb-l{width:24px;height:1px;background:var(--line2)}
.nf h2{font-size:clamp(2.2rem,5vw,3.6rem);margin:0 0 12px;letter-spacing:-.04em}
.nf a{color:var(--red);text-underline-offset:3px}
body.pg #secs section{padding-top:8px;border-top:0}
#pagebar .pgh{font-size:clamp(2.3rem,5.4vw,4rem);line-height:.98;letter-spacing:-.04em;font-weight:650}
@media(max-width:900px){
 .hero{padding:112px 0 52px;gap:38px}
 .sh.hd{margin-bottom:32px}
 #secs section{padding:64px 0 44px}
}
@media(max-width:420px){
 .h-pill{font-size:9.5px;letter-spacing:.07em;padding:6px 11px;gap:7px}
 .kicker{font-size:11px;letter-spacing:.12em}
}
/* ---------- brand logo: circular portrait mark, first-visit reveal, click-to-view photo ---------- */
.brand .bn{text-decoration:none;color:inherit}
.brand .mark{position:relative;display:block;width:32px;height:32px;padding:0;border:0;border-radius:50%;overflow:hidden;cursor:zoom-in;flex:none;background:#dfeee6;
  box-shadow:0 0 0 1.5px rgba(18,160,106,.6),0 6px 14px -8px rgba(12,42,34,.55);transition:transform .22s var(--ez),box-shadow .22s var(--ez),opacity .25s ease}
.brand .mark img{display:block;width:100%;height:100%;object-fit:cover;pointer-events:none;-webkit-user-drag:none;user-select:none;transition:opacity .16s ease}
/* the same top-bar mark turns into the close (X) button in place while the photo viewer is open */
.brand .mark .mark-x{position:absolute;inset:0;display:grid;place-items:center;color:var(--ink);opacity:0;transform:scale(.5) rotate(-45deg);transition:opacity .18s ease,transform .3s var(--ez),color .18s ease;pointer-events:none}
.brand .mark .mark-x svg{display:block;width:13px;height:13px}
.brand .mark.viewing{background:#f6fbf8;cursor:pointer}
.brand .mark.viewing img{opacity:0}
.brand .mark.viewing .mark-x{opacity:1;transform:none}
.brand .mark.viewing:hover .mark-x{color:var(--red)}
/* viewer open: lift only the mark above the viewer overlay (everything else in the bar stays hidden/ inert) */
body.logo-open nav{z-index:86;pointer-events:none;background:transparent;border-bottom-color:transparent;backdrop-filter:none}
body.logo-open nav .brand{visibility:hidden}
body.logo-open nav .brand .mark{visibility:visible;pointer-events:auto}
/* while the photo is open the close mark is the only control in the bar: the other nav items fade out instead of sitting there inert */
body.logo-open nav .links,body.logo-open nav .ag-btn,body.logo-open nav .nav-adm,body.logo-open nav .ham{visibility:hidden;opacity:0}
.brand .mark:hover{transform:scale(1.08);box-shadow:0 0 0 1.5px var(--red),0 8px 16px -8px rgba(12,42,34,.6)}
.brand .mark:active{transform:scale(.96)}
.brand .mark.logo-pop{animation:logoPop .6s var(--ez)}
@keyframes logoPop{0%{transform:scale(1)}42%{transform:scale(1.24)}100%{transform:scale(1)}}
body.logo-intro-on .brand .mark{opacity:0;pointer-events:none}
body.logo-intro-on .brand .bn{opacity:0}
/* the liquid drop: the same portrait as the avatar, in a square 512px layer that is translated + scaled from the avatar's
   exact rectangle to its target rectangle. The cutout is ALWAYS a circle: border-radius stays at 50% (a little organic,
   drop-like wobble + stretch during the flight, zero at both ends), so the round portrait swells and settles like a water
   drop — never a square. The image is shown complete: object-fit:contain inside the square layer. */
.liq{position:fixed;left:0;top:0;z-index:1;width:512px;height:512px;border-radius:50%;overflow:hidden;background:#e6f1ec;pointer-events:none;visibility:hidden;will-change:transform,border-radius;
  transform:translate3d(-9999px,-9999px,0)}
.liq img{display:block;width:100%;height:100%;object-fit:contain;pointer-events:none;-webkit-user-drag:none;user-select:none}
.logo-intro{position:fixed;inset:0;z-index:80;pointer-events:none;overflow:hidden}
.logo-intro::before{content:"";position:absolute;inset:0;background:radial-gradient(circle at 25% 25%,rgba(246,251,248,.93),rgba(234,243,238,.8) 34%,rgba(234,243,238,.5) 60%,rgba(234,243,238,0) 82%);opacity:0;transition:opacity .6s ease}
.logo-intro.on::before{opacity:1}
.logo-intro.done::before{opacity:0}
.logo-intro.done .liq{display:none}
/* the viewer is NOT fullscreen: the container only catches clicks outside the photo; it is transparent. The photo itself
   always expands into the top-left quadrant (same target as the automatic intro) and stays there until closed. */
.photo-lb{position:fixed;inset:0;z-index:85;background:transparent}
.photo-lb[hidden]{display:none}
.lb-glow{position:absolute;inset:0;z-index:0;pointer-events:none;opacity:0;will-change:opacity;background:radial-gradient(circle 42vmin at 25% 25%,rgba(246,251,248,.95),rgba(234,243,238,.66) 55%,rgba(234,243,238,0) 100%)}
.photo-lb .liq{z-index:1;pointer-events:auto}
.photo-lb.closing .liq{pointer-events:none}
/* caption sits just under the photo; a paper pill + paper halo keeps it legible over whatever page text happens to be behind the transparent viewer */
.lb-cap{position:absolute;z-index:2;left:25%;top:25%;margin:0;transform:translateX(-50%);padding:6px 13px 5px;border-radius:999px;background:rgba(246,251,248,.96);border:1px solid rgba(18,160,106,.3);box-shadow:0 10px 24px -16px rgba(12,42,34,.55),0 0 0 5px rgba(234,243,238,.78);font:600 10.5px/1 var(--f-mono);letter-spacing:.16em;text-transform:uppercase;color:var(--ink);white-space:nowrap;opacity:0;pointer-events:none;transition:opacity .3s ease}
.photo-lb.settled .lb-cap{opacity:1}
/* admin link in the top bar */
.nav-adm{display:inline-flex;align-items:center;min-height:40px;padding:0 12px;border-radius:10px;font-size:14px;font-weight:500;color:var(--ink2);text-decoration:none;white-space:nowrap;transition:background-color .18s var(--ez),color .18s var(--ez)}
.nav-adm:hover{color:var(--ink);background:rgba(12,42,34,.07)}
@media(max-width:560px){.nav-adm{display:none}}
@media(prefers-reduced-motion:reduce){.logo-intro{display:none}}
/* reduced motion */
@media(prefers-reduced-motion:reduce){
 *,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}
 .more{transition:none}
}
"""

MARKUP = r"""
<a class="skip" href="#main">Skip to content</a>
<div id="prog"></div>
<nav id="nav" aria-label="Main">
 <div class="brand">
  <button class="mark" id="logoBtn" type="button" aria-label="View Ravi Dhiman's photo" aria-haspopup="dialog" aria-controls="photoLb" aria-expanded="false"><img src="/assets/ravi-portrait.png" alt="Ravi Dhiman" width="512" height="512" draggable="false"><span class="mark-x" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg></span></button>
  <a class="bn" href="/" aria-label="Ravi Dhiman, home">Ravi Dhiman</a>
 </div>
 <div class="links">
  <button data-go="home" type="button">Home</button><button data-go="projects" type="button">Work</button><button data-go="contact" type="button">Contact</button><button data-go="about" type="button">About</button>
 </div>
 <button class="ag-btn" data-agent type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-8 8H7l-4 3v-6.5A8 8 0 0 1 11 4h2a8 8 0 0 1 8 8Z"/></svg>Ask Kookie</button>
 <a class="nav-adm" href="/admin/" aria-label="Open the admin login page">Admin</a>
 <button class="ham" id="bHam" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="drawer">&#9776;</button>
</nav>
<aside class="drawer" id="drawer" role="dialog" aria-modal="true" aria-label="Menu"><button id="xHam" type="button">&#10005; Close</button><div id="dlinks"></div></aside>

<main id="main" tabindex="-1">
 <header class="hero" id="home">
  <div class="h-copy">
   <p class="h-pill"><i aria-hidden="true"></i>AI/ML &amp; full-stack<span class="dot" aria-hidden="true">&middot;</span>Open to opportunities</p>
   <p class="kicker">Products. Dashboards. Intelligence.</p>
   <h1><span class="h1-a">Ravi</span> <span class="h1-b" id="rbSurname">Dhiman</span></h1>
   <p class="role">I build <span id="ty"></span></p>
   <p class="lead">AI/ML and full-stack developer turning data into products people enjoy using. Explore my work, or ask Kookie anything.</p>
   <p class="facts">
    <span class="open"><i aria-hidden="true"></i>Open to opportunities</span>
    <span class="chip">AI/ML</span><span class="chip">Full-stack</span><span class="chip">Data analytics</span>
   </p>
   <div class="cta">
    <button class="btn p" id="bWork" type="button">View my work</button>
    <button class="btn" data-agent type="button">Ask Kookie</button>
   </div>
   <div class="h-stats" id="hStats" aria-label="Portfolio at a glance" hidden></div>
   <div class="soc" id="soc"></div>
   <div id="exp" hidden></div>
  </div>
  <figure class="bench" id="bench" aria-label="Project notebook">
   <div class="bench-top"><span>Project notebook</span><span class="bctl">
    <button class="bk-btn" id="bkPrev" type="button" aria-label="Previous project"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg></button>
    <span class="no" id="bkNo" aria-hidden="true">01 / 05</span>
    <button class="bk-btn" id="bkNext" type="button" aria-label="Next project"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></button>
    <button class="bk-btn" id="bkPause" type="button" aria-label="Pause project slideshow" aria-pressed="false"><svg class="ic-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="7" y="5" width="3.6" height="14" rx="1"/><rect x="13.4" y="5" width="3.6" height="14" rx="1"/></svg><svg class="ic-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg></button>
   </span></div>
   <div class="bench-view" id="bkView">
   <article class="bench-slide on" data-cap="Illustrative sample data from the Remote Job Market Pipeline project.">
    <div class="bench-h">Remote Job Market Pipeline</div>
    <p class="bench-sub">Collects remote job listings and presents them in a Streamlit dashboard.</p>
   <div class="bstep"><span class="sn" aria-hidden="true">1</span><span class="bl">Collect</span>
    <table class="mini">
     <thead><tr><th scope="col">Role</th><th scope="col">Location</th><th scope="col" class="r">Salary</th></tr></thead>
     <tbody>
      <tr><td>Data analyst</td><td>Remote</td><td class="r">&#8377;9&ndash;14 LPA</td></tr>
      <tr><td>BI developer</td><td>Remote</td><td class="r">&#8377;8&ndash;12 LPA</td></tr>
      <tr><td>ML engineer</td><td>Remote</td><td class="r">&#8377;12&ndash;18 LPA</td></tr>
     </tbody>
    </table>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">2</span><span class="bl">Analyse</span>
    <div class="bars" role="img" aria-label="Sample chart of postings by role: Data analyst 38, BI developer 21, Data engineer 17, ML engineer 12.">
     <div class="bar hi"><span>Data analyst</span><span class="tr"><i style="width:100%"></i></span><b>38</b></div>
     <div class="bar"><span>BI developer</span><span class="tr"><i style="width:55%"></i></span><b>21</b></div>
     <div class="bar"><span>Data engineer</span><span class="tr"><i style="width:45%"></i></span><b>17</b></div>
     <div class="bar"><span>ML engineer</span><span class="tr"><i style="width:32%"></i></span><b>12</b></div>
    </div>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">3</span><span class="bl">Ship</span>
    <div class="ship"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="14" rx="2"/><path d="M3 8.5h18M7 21h10"/></svg><div><b>Streamlit dashboard</b><span>Python &middot; n8n &middot; PostgreSQL &middot; AWS EC2</span></div></div>
   </div>
  </article>
  <article class="bench-slide" hidden data-cap="Illustrative sample data from the Olist Brazilian E-commerce Analytics project.">
   <div class="bench-h">Olist Brazilian E-commerce Analytics</div>
   <p class="bench-sub">PostgreSQL and Python analysis with a three-page Power BI dashboard.</p>
   <div class="bstep"><span class="sn" aria-hidden="true">1</span><span class="bl">Ingest</span>
    <div class="flow"><span class="fl">Olist order data</span><span class="fx"><span class="ar" aria-hidden="true">&rarr;</span><span class="fl">PostgreSQL / pgAdmin</span></span><span class="fx"><span class="ar" aria-hidden="true">&rarr;</span><span class="fl">Python analysis</span></span></div>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">2</span><span class="bl">Segment</span>
    <div class="bars" role="img" aria-label="Illustrative sample of RFM customer segments: Champions 38, Loyal 24, At risk 19, Hibernating 11.">
     <div class="bar hi"><span>Champions</span><span class="tr"><i style="width:100%"></i></span><b>38</b></div>
     <div class="bar"><span>Loyal</span><span class="tr"><i style="width:63%"></i></span><b>24</b></div>
     <div class="bar"><span>At risk</span><span class="tr"><i style="width:50%"></i></span><b>19</b></div>
     <div class="bar"><span>Hibernating</span><span class="tr"><i style="width:29%"></i></span><b>11</b></div>
    </div>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">3</span><span class="bl">Ship</span>
    <div class="ship"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="14" rx="2"/><path d="M3 8.5h18M7 21h10"/></svg><div><b>Three-page Power BI dashboard</b><span>PostgreSQL &middot; pgAdmin &middot; Python &middot; Power BI</span></div></div>
   </div>
  </article>
  <article class="bench-slide" hidden data-cap="Stack and flow summarised from Ravi's ThreadSource — B2B Textile Marketplace project.">
   <div class="bench-h">ThreadSource &mdash; B2B Textile Marketplace</div>
   <p class="bench-sub">Marketplace for textile buyers and sellers.</p>
   <div class="bstep"><span class="sn" aria-hidden="true">1</span><span class="bl">Trade</span>
    <div class="flow"><span class="fl">Seller lists fabric</span><span class="fx"><span class="ar" aria-hidden="true">&rarr;</span><span class="fl">Buyer signs up (OTP email)</span></span><span class="fx"><span class="ar" aria-hidden="true">&rarr;</span><span class="fl">Razorpay checkout (test mode)</span></span></div>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">2</span><span class="bl">Trust</span>
    <div class="chips"><span class="chip">Buyer &amp; seller roles</span><span class="chip">JWT + bcrypt</span><span class="chip">OTP email verification</span><span class="chip">Cloudinary media</span><span class="chip">Brevo email</span></div>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">3</span><span class="bl">Ship</span>
    <div class="ship"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="14" rx="2"/><path d="M3 8.5h18M7 21h10"/></svg><div><b>MERN marketplace with role-based access</b><span>React &middot; Vite &middot; Tailwind &middot; Node.js &middot; Express &middot; MongoDB Atlas &middot; Mongoose</span></div></div>
   </div>
  </article>
  <article class="bench-slide" hidden data-cap="Research project on stroke-risk prediction — not a clinical diagnostic tool.">
   <div class="bench-h">Brain Stroke Risk Prediction</div>
   <p class="bench-sub">Comparative analysis of machine-learning algorithms for stroke-risk prediction.</p>
   <div class="bstep"><span class="sn" aria-hidden="true">1</span><span class="bl">Prepare</span>
    <div class="flow"><span class="fl">Preprocessing</span><span class="fx"><span class="ar" aria-hidden="true">&rarr;</span><span class="fl">EDA</span></span><span class="fx"><span class="ar" aria-hidden="true">&rarr;</span><span class="fl">Feature engineering</span></span></div>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">2</span><span class="bl">Compare</span>
    <div class="chips"><span class="chip">Logistic Regression</span><span class="chip">Random Forest</span><span class="chip">SVM</span></div>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">3</span><span class="bl">Evaluate</span>
    <div class="chips"><span class="chip">Accuracy</span><span class="chip">Precision</span><span class="chip">Recall</span><span class="chip">F1</span><span class="chip">ROC-AUC</span></div>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">4</span><span class="bl">Note</span>
    <div class="ship"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="14" rx="2"/><path d="M3 8.5h18M7 21h10"/></svg><div><b>Research project</b><span>Comparative ML study &middot; not a clinical diagnostic tool</span></div></div>
   </div>
  </article>
  <article class="bench-slide" hidden data-cap="Stack and flow summarised from Ravi's Liverr — Freelance Marketplace project.">
   <div class="bench-h">Liverr &mdash; Freelance Marketplace</div>
   <p class="bench-sub">Full-stack freelance marketplace.</p>
   <div class="bstep"><span class="sn" aria-hidden="true">1</span><span class="bl">Marketplace</span>
    <div class="flow"><span class="fl">Freelancers offer services</span><span class="fx"><span class="ar" aria-hidden="true">&rarr;</span><span class="fl">Clients browse &amp; hire</span></span><span class="fx"><span class="ar" aria-hidden="true">&rarr;</span><span class="fl">Payments with Razorpay</span></span></div>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">2</span><span class="bl">Secure</span>
    <div class="chips"><span class="chip">JWT auth</span><span class="chip">Security middleware</span><span class="chip">Brevo email</span><span class="chip">MongoDB Atlas</span></div>
   </div>
   <div class="bstep"><span class="sn" aria-hidden="true">3</span><span class="bl">Ship</span>
    <div class="ship"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="14" rx="2"/><path d="M3 8.5h18M7 21h10"/></svg><div><b>Freelance marketplace on the MERN stack</b><span>React 18 &middot; Vite &middot; React Router &middot; Tailwind &middot; Node.js &middot; Express &middot; Mongoose</span></div></div>
   </div>
  </article>
  </div>
  <div class="bench-dots" id="bkDots" role="group" aria-label="Choose project">
   <button type="button" aria-label="Show project 1 of 5: Remote Job Market Pipeline" aria-current="true"></button>
   <button type="button" aria-label="Show project 2 of 5: Olist Brazilian E-commerce Analytics" aria-current="false"></button>
   <button type="button" aria-label="Show project 3 of 5: ThreadSource B2B Textile Marketplace" aria-current="false"></button>
   <button type="button" aria-label="Show project 4 of 5: Brain Stroke Risk Prediction" aria-current="false"></button>
   <button type="button" aria-label="Show project 5 of 5: Liverr Freelance Marketplace" aria-current="false"></button>
  </div>
  <figcaption id="benchCap">Illustrative sample data from the Remote Job Market Pipeline project.</figcaption>
  <span class="sr-only" id="bkLive" aria-live="polite"></span>
  </figure>
 </header>
 <div id="pagebar" hidden><button class="pb" id="pbBack" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg>Back</button><h1 class="pgh" id="pgTitle"></h1></div>
 <div id="secs"></div>
 <footer><span>&copy; <span id="yr">2026</span> Ravi Dhiman</span><div class="soc" id="soc2"></div><span class="ftr-links"><a class="lnk" href="/admin/">Admin</a><button class="lnk" data-go="home" type="button">Back to top</button></span></footer>
</main>
<div id="dots" role="navigation" aria-label="Sections"></div><div id="toast" role="status" aria-live="polite"></div>
<div class="logo-intro" id="logoIntro" aria-hidden="true"><div class="liq" id="introLiq"><img src="/assets/ravi-portrait.png" alt="" width="512" height="512" draggable="false"></div></div>
<div class="photo-lb" id="photoLb" role="dialog" aria-modal="true" aria-label="Ravi Dhiman's photo" hidden>
 <div class="lb-glow" aria-hidden="true"></div>
 <div class="liq" id="lbLiq"><img src="/assets/ravi-portrait.png" alt="Ravi Dhiman" width="512" height="512" draggable="false"></div>
 <p class="lb-cap" id="photoLbCap">Ravi Dhiman</p>
</div>
<div class="rb rb-hold" id="rb">
 <div class="rb-bubble" id="rbBubble">
  <button class="rb-bx" id="rbBX" type="button" aria-label="Dismiss message">&#10005;</button>
  <p id="rbTxt" role="status" aria-live="polite"></p>
  <div class="rb-acts" id="rbActs"></div>
 </div>
 <button class="rb-char" id="rbChar" type="button" aria-label="Chat with Kookie the robot, or press and drag to pick Kookie up" title="Chat with Kookie">
  <img class="rb-poster" src="/assets/companion/robot-poster.png" alt="" width="300" height="252" draggable="false">
  <canvas class="rb-canvas" width="300" height="252" aria-hidden="true"></canvas>
 </button>
 <span class="rb-zzz" id="rbZzz" aria-hidden="true"><i>Z</i><i>z</i><i>z</i></span>
 <span class="rb-dizzy" id="rbDizzy" aria-hidden="true"><span class="rb-dz-o"><span style="--a:0deg"><svg viewBox="0 0 24 24" focusable="false"><path d="M12 2l2.5 6.3L21 9.5l-5 4.3 1.6 6.9L12 17.2l-5.6 3.5L8 13.8 3 9.5l6.5-1.2z"/></svg></span><span style="--a:120deg"><svg viewBox="0 0 24 24" focusable="false"><path d="M12 2l2.5 6.3L21 9.5l-5 4.3 1.6 6.9L12 17.2l-5.6 3.5L8 13.8 3 9.5l6.5-1.2z"/></svg></span><span style="--a:240deg"><svg viewBox="0 0 24 24" focusable="false"><path d="M12 2l2.5 6.3L21 9.5l-5 4.3 1.6 6.9L12 17.2l-5.6 3.5L8 13.8 3 9.5l6.5-1.2z"/></svg></span></span></span>
</div>

<div class="ov" id="modal" role="dialog" aria-modal="true" aria-label="Admin login"><div class="box"><h3>Admin login</h3><p>The admin dashboard needs the backend and its API. It is not connected in this preview, so no login is possible here.</p><button class="btn p" id="xModal" type="button">OK</button></div></div>

<div class="ag" id="agent" aria-hidden="true">
 <div class="ag-card" role="dialog" aria-modal="true" aria-label="Kookie, Ravi's robot helper">
  <header class="ag-h">
   <span class="ag-av rb-av" aria-hidden="true"><img src="/assets/companion/robot-poster.png" alt="" width="900" height="756" draggable="false"></span>
   <div><div class="tt">Kookie</div><div class="st2">Ask me about Ravi</div></div>
   <div class="ag-tools">
    <button class="ag-ic" id="agMin" type="button" aria-label="Minimize chat" title="Minimize"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14"/></svg></button>
    <button class="ag-ic" id="agPause" type="button" aria-pressed="false" aria-label="Pause roaming" title="Pause roaming"><svg class="ic-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg><svg class="ic-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13a1 1 0 0 0 1.5.86l10.5-6.5a1 1 0 0 0 0-1.72L9.5 4.64A1 1 0 0 0 8 5.5Z"/></svg></button>
    <button class="ag-x" id="agX" type="button" aria-label="Close chat" title="Close">&#10005;</button>
   </div>
  </header>
  <div class="ag-log" id="agLog" role="log" aria-live="polite" aria-label="Conversation"></div>
  <div class="ag-sug" id="agSug" role="group" aria-label="Suggested questions"></div>
  <form class="ag-form" id="agForm">
   <label class="sr-only" for="agQ">Your question</label>
   <input id="agQ" type="text" placeholder="Ask Kookie about Ravi..." autocomplete="off" maxlength="400">
   <button type="submit" id="agSend" aria-label="Send question"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/></svg></button>
  </form>
  <p class="ag-foot">Answers come from the published portfolio. <a href="/connect">Talk to Ravi directly</a></p>
 </div>
</div>

"""

AGENT_JS = r"""
// ---- Kookie: hybrid chat + robot ----
let RB=null;
const AG={asked:0,busy:0,min:0};
const agLog=$('#agLog'),agSug=$('#agSug'),agForm=$('#agForm'),agQ=$('#agQ'),AGENT=$('#agent'),agSend=$('#agSend'),agCard=AGENT.querySelector('.ag-card'),agAv=AGENT.querySelector('.ag-av');
let AG_OPENER=null;
const AG_QUICK=[['about','About Ravi'],['skills','Skills'],['projects','Projects'],['experience','Experience'],['education','Education'],['research','Research'],['contact','Contact'],['availability','Availability']];
const AG_ASK={about:'Tell me about Ravi',skills:'What are his technical skills?',projects:'Show me his best projects',experience:"Tell me about Ravi's experience",education:"What is Ravi's education?",research:"Tell me about Ravi's research",contact:'How can I contact Ravi?',availability:'Is Ravi open to opportunities?'};
const AG_REL={about:['skills','projects','experience'],skills:['projects','experience','availability'],projects:['skills','experience','availability'],experience:['projects','skills','education'],education:['skills','research','projects'],research:['education','projects','availability'],contact:['availability','projects'],availability:['contact','projects']};
const AG_GREET="Hi, I'm Kookie, Ravi's little robot. Tap a question or ask me anything about Ravi's work, projects and experience.";
function agAppend(role,text){const d=document.createElement('div');d.className='ag-m '+role;d.textContent=text==null?'':text;agLog.appendChild(d);agLog.scrollTop=agLog.scrollHeight;return d}
function agSetAns(el,t){ // links for web pages and e-mail addresses (mailto: shown as the plain address)
 el.textContent='';
 String(t).split(/(https?:\/\/[^\s)\]]*[^\s)\].,;:!?]|mailto:[^\s)\]]*[^\s)\].,;:!?]|[\w.+-]+@[\w-]+(?:\.[\w-]+)+)/g).forEach((p,i)=>{
  if(i%2){
   let href=/^https?:\/\//i.test(p)?p:(/^mailto:/i.test(p)?p:'mailto:'+p),label=p.replace(/^mailto:/i,'');
   try{const u=new URL(href);if(!/^(https?:|mailto:)$/.test(u.protocol))throw 0;
    const a=document.createElement('a');a.href=u.href;a.textContent=label;if(/^https?:$/.test(u.protocol)){a.target='_blank';a.rel='noopener noreferrer'}el.appendChild(a);return}catch(e){}
   el.appendChild(document.createTextNode(p));
  }else if(p)el.appendChild(document.createTextNode(p));
 });
}
function agBot(text){const d=document.createElement('div');d.className='ag-m bot';agSetAns(d,text);agLog.appendChild(d);agLog.scrollTop=agLog.scrollHeight;return d}
function agChips(ids,rel){
 rel=(rel||[]).filter(k=>AG_ASK[k]);
 let h=rel.map(k=>`<button type="button" data-topic="${k}" data-q="${esc(AG_ASK[k])}">${esc(AG_QUICK.find(x=>x[0]===k)[1])}</button>`).join('');
 h+=[...new Set(ids)].filter(id=>id&&!rel.includes(id)).map(id=>{const s=S.find(x=>x.id===id);return s?`<button type="button" data-go="${esc(id)}">${esc(s.title)}</button>`:''}).join('');
 agSug.innerHTML=h;
}
function agPrompts(){agSug.innerHTML=AG_QUICK.map(([k,l])=>`<button type="button" data-topic="${k}" data-q="${esc(AG_ASK[k])}">${esc(l)}</button>`).join('')}
function agFocusables(){return [...agCard.querySelectorAll('button,input,a[href],[tabindex]:not([tabindex="-1"])')].filter(e=>!e.disabled&&e.offsetParent!==null)}
function openAgent(){
 if(!AGENT)return;
 if(AGENT.classList.contains('on')){agQ.focus();return}
 AG_OPENER=document.activeElement;AG.min=0;
 AGENT.classList.add('on');AGENT.setAttribute('aria-hidden','false');
 if(!AG.asked){AG.asked=1;agBot(AG_GREET);agPrompts()}
 if(RB)RB.onChatOpen();
 setTimeout(()=>agQ.focus(),60);
}
function closeAgent(){
 if(!AGENT||!AGENT.classList.contains('on'))return;
 AGENT.classList.remove('on');AGENT.setAttribute('aria-hidden','true');AG.min=0;
 if(RB)RB.onChatClose();
 const op=AG_OPENER;AG_OPENER=null;
 if(op&&document.contains(op)){try{op.focus({preventScroll:true})}catch(_){op.focus()}}
}
function minAgent(){
 if(!AGENT.classList.contains('on'))return;
 AGENT.classList.remove('on');AGENT.setAttribute('aria-hidden','true');AG.min=1;
 if(RB)RB.onChatMin();
 const rb=$('#rbChar');if(rb){try{rb.focus({preventScroll:true})}catch(_){rb.focus()}}
}
AGENT.addEventListener('keydown',e=>{
 if(e.key!=='Tab')return;
 const f=agFocusables();if(!f.length)return;
 const i=f.indexOf(document.activeElement);
 if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus()}
 else if(!e.shiftKey&&(i===-1||i===f.length-1)){e.preventDefault();f[0].focus()}
});
function setBusy(b){AG.busy=b;agSend.disabled=b;agQ.disabled=b;agForm.setAttribute('aria-busy',b?'true':'false');if(agAv)agAv.classList.toggle('thinking',!!b)}
// Predefined answers, built from the published content (no invented facts).
function rbClean(s){return String(s==null?'':s).replace(/\s+/g,' ').trim()}
function rbKB(k){
 const IT=id=>{const s=S.find(x=>x.id===id);return s?s.items:[]};
 const nm=x=>rbClean(x[0]),bd=x=>rbClean(x[1]),dt=x=>rbClean(x[4]);
 let text='';
 if(k==='about'){text=IT('about').map(x=>nm(x)+': '+bd(x)).join('\n\n')}
 else if(k==='skills'){text='Ravi works with:\n'+IT('skills').map(x=>'\u2022 '+nm(x)+': '+bd(x)).join('\n')}
 else if(k==='projects'){const a=IT('projects');text='Ravi has '+a.length+' projects in his portfolio:\n'+a.map((x,i)=>(i+1)+'. '+nm(x)+' \u2014 '+bd(x)).join('\n')+'\n\nAsk me about any project by name for its details and links.'}
 else if(k==='experience'){text=IT('experience').map(x=>nm(x)+' \u2014 '+bd(x)+(dt(x)?'\n'+dt(x):'')).join('\n\n')}
 else if(k==='education'){text=IT('education').map(x=>'\u2022 '+nm(x)+' \u2014 '+bd(x)).join('\n')}
 else if(k==='research'){text=IT('research').map(x=>nm(x)+(bd(x)?' \u2014 '+bd(x):'')+(safeUrl(x[3])?'\n'+x[3]:'')).join('\n\n')}
 else if(k==='contact'){text='You can reach Ravi here:\n'+IT('contact').map(x=>'\u2022 '+nm(x)+': '+(safeUrl(x[3])?x[3]:bd(x))).join('\n')+'\n\nThere is also a contact form at /connect.'}
 else if(k==='availability'){const c=IT('contact').find(x=>/^mailto:/i.test(x[3]||''));const mail=c&&safeUrl(c[3])?c[3].replace(/^mailto:/i,''):'';text='Ravi is open to opportunities.\nFor roles, internships or freelance work,'+(mail?' email '+mail:' use the contact section')+' or send a message through the contact form at /connect.'}
 text=String(text||'').trim();
 return text?{text,ids:[k]}:null;
}
async function agAsk(q,topic){
 q=String(q||'').trim();if(!q||AG.busy)return;
 agAppend('me',q);agSug.innerHTML='';setBusy(1);
 if(RB)RB.onThink();
 const kb=topic?rbKB(topic):null;
 if(kb){
  await new Promise(r=>setTimeout(r,380));
  if(!AGENT.classList.contains('on')){setBusy(0);if(RB)RB.onAnswer();return}
  agBot(kb.text);
  agChips(kb.ids,AG_REL[topic]||[]);
  setBusy(0);if(RB)RB.onAnswer();if(AGENT.classList.contains('on'))agQ.focus();return;
 }
 const think=document.createElement('div');think.className='ag-m bot pulse';think.textContent='Checking the portfolio';agLog.appendChild(think);agLog.scrollTop=agLog.scrollHeight;
 const hits=retrieve(q),local=()=>compose(q,hits)||"I couldn't find that in the portfolio yet. Try asking about skills, projects, experience, education or how to get in touch.";
 let answer=null,ids=[];
 try{const ac=new AbortController(),tm=setTimeout(()=>ac.abort(),20000);
  const r=await fetch('/api/assistant/query',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({q}),signal:ac.signal,credentials:'omit',cache:'no-store'});clearTimeout(tm);
  if(r.ok){const j=await r.json();
   if(typeof j.answer==='string'&&(j.mode==='ai'||j.mode==='identity'||j.mode==='refused'||(!hits.length&&j.mode!=='search'))){answer=j.answer;ids=(j.sources||[]).map(x=>x.section)}
  }
 }catch(e){}
 think.remove();
 const final=typeof answer==='string'&&answer.trim()?answer:local();
 agBot(final);
 const src=ids.length?ids:hits.map(x=>x.id);
 agChips(src,AG_REL[src[0]]||['projects','skills','contact']);
 setBusy(0);if(RB)RB.onAnswer();if(AGENT.classList.contains('on'))agQ.focus();
}
agForm.addEventListener('submit',e=>{e.preventDefault();const q=agQ.value.trim();if(!q)return;agQ.value='';agAsk(q)});
agSug.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.topic){agSug.innerHTML='';agQ.value='';agAsk(b.dataset.q||b.textContent,b.dataset.topic);return}if(b.dataset.q){agSug.innerHTML='';agQ.value='';agAsk(b.dataset.q);return}const id=b.dataset.go;if(!id)return;closeAll();go(id)});
agCard.addEventListener('click',e=>{const a=e.target.closest('a[href^="/"]');if(a&&a.getAttribute('href')==='/connect'){closeAll()}});
$('#agX').onclick=closeAgent;
$('#agMin').onclick=minAgent;
$('#agPause').onclick=()=>{if(RB)RB.togglePause()};
AGENT.addEventListener('click',e=>{if(e.target===AGENT)closeAgent()});
document.addEventListener('click',e=>{const a=e.target.closest('[data-agent]');if(a){e.preventDefault();openAgent()}});

// ---- Robot companion: WebGL character, roaming, pointer look, drag-to-dismantle ----
RB=(function(){
 const el=$('#rb'),char=$('#rbChar'),bubble=$('#rbBubble'),rbTxt=$('#rbTxt'),rbActs=$('#rbActs'),rbBX=$('#rbBX'),cv=char?char.querySelector('.rb-canvas'):null,zzz=$('#rbZzz'),dizzy=$('#rbDizzy');
 if(!el||!char||!cv)return null;
 const dizzyOn=v=>{if(dizzy)dizzy.classList.toggle('on',!!v)};
 const foot=$('#main footer');
 const clamp=(v,a,b)=>v<a?a:v>b?b:v, rnd=(a,b)=>a+Math.random()*(b-a);
 const ease=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
 const T=()=>performance.now();
 const ASSET='/assets/companion/';
 const REBUILD_MS=1040, FALL_G=3000, SIT_MS=2100, STAND_MS=520, DIZZY_MS=2500;
 let W=59,K=.53,vw=innerWidth,raf=0,last=0,pausedTab=false,reduceNow=reduce,ownPtr=false;
 let stage=null,stageFailed=false;
 const S={x:12,lift:0,vy:0,vx:0,bounces:0,dir:1,face:1,act:'idle',actUntil:0,paused:false,chat:0,low:false,dockX:null,mode:'live',
  roamUntil:0,roamDir:1,roamSpeed:0,roamX0:0,roamDX:0,roamDur:0,roamT0:0,roamArc:0,scrollUntil:0,nextActAt:T()+1400,lastAct:'',lookHold:0,lookTX:0,lookTY:0,headX:0,headY:0,px:-1,py:-1,ptrT:-1e9,aimT:-1,aimNext:0,nextHoverT:0,quip:0,wallAt:0,giggleAt:T()+12000,wake:0,wakeAt:0,ch:111,
  yawT:0,pitchT:0,rollT:0,lean:0,zzOn:false,hide:null,talkUntil:0,bubbleUntil:0,lastTip:-1e9,tips:{},curSec:'',pointed:0,pointT0:0,secCheck:0,obs:[],obsAt:0,stepAt:0,
  bubbleAuto:false,lowAt:0,lastY:scrollY,deathT0:0,brokenAt:0,rebuildAt:0,drag:null,drags:0,dismantles:0,rebuilt:0,lastDeath:-1e9,
  ent:null,anchor:null,welcome:false,nextLookAt:0,started:false,actT0:0};
 function measure(){W=el.offsetWidth||93;K=clamp(W/112,.28,1);S.ch=char.offsetHeight||111;vw=innerWidth;S.x=clamp(S.x,8,Math.max(8,vw-W-8));if(stage)stage.resize()} // K: motion scale (1 = phone, ~0.53 = small desktop bot)
 function place(){el.style.transform='translate3d('+S.x.toFixed(1)+'px,'+S.lift.toFixed(1)+'px,0)';if(bubble.classList.contains('on'))placeBubble(); /* the bubble is a child of the robot: re-clamp it to the viewport on every move so it never slides off the right/left edge while the robot roams */ }
 function cancelEnt(){if(!S.ent)return;S.ent=null;S.anchor=null;dizzyOn(false);if(stage)stage.perch(false)} // cancel the load-in routine (perched on the surname)
 function setAct(a,ms){if(S.ent&&a!=='entrance'){cancelEnt();S.lift=0;S.x=clamp(S.x,8,Math.max(8,vw-W-8))}if(S.hide&&a!=='hide'){S.hide=null;S.lift=0;S.x=clamp(S.x,8,Math.max(8,vw-W-8))}S.wake=0;S.act=a;S.actT0=T();S.actUntil=ms?T()+ms:0;if(stage)stage.act(a)} // any new act cancels a pending wake-and-open, the perched load-in and any in-flight hide

 // ---- speech bubble ----
 function placeBubble(){
  bubble.style.setProperty('--bx','0px');
  const b=bubble.getBoundingClientRect();if(!b.width)return;
  let shift=0;
  if(b.left<10)shift=10-b.left;else if(b.right>innerWidth-10)shift=innerWidth-10-b.right;
  bubble.style.setProperty('--bx',Math.round(shift)+'px');
  const r=char.getBoundingClientRect();
  bubble.style.setProperty('--ax',Math.round(clamp(r.left+r.width/2-(b.left+shift),24,b.width-24))+'px');
 }
 function say(text,opt){
  opt=opt||{};S.bubbleAuto=!!opt.auto;rbTxt.textContent=text;rbActs.innerHTML='';
  (opt.acts||[]).forEach(a=>{const b=document.createElement('button');b.type='button';b.textContent=a.label;if(a.pri)b.className='pri';
   b.onclick=()=>{if(a.q!=null){hideBubble();openAgent();agAsk(a.q,a.topic)}else if(a.act){a.act()}else if(a.go){hideBubble();closeAll();go(a.go)}};
   rbActs.appendChild(b)});
  bubble.classList.add('on');S.bubbleUntil=opt.ms?T()+opt.ms:0;
  requestAnimationFrame(placeBubble);
 }
 function hideBubble(){bubble.classList.remove('on');S.bubbleUntil=0}
 if(rbBX)rbBX.onclick=hideBubble;

 // ---- context tips while scrolling ----
 const TIP={about:'Want to know more about me?',skills:'Curious about my tech stack?',projects:'Want a quick tour of my projects?',experience:"I can tell you about Ravi's internships.",education:"Need Ravi's education details?",research:'Ravi has a published research paper too.',contact:'Want to get in touch? I can point the way.'};
 function sectionTick(n){
  if(n<S.secCheck+300)return;S.secCheck=n;
  if(S.chat||S.paused||S.ent||n<S.scrollUntil+160)return; // wait until scrolling has settled (and never interrupt the load-in on the surname)
  let cur='';
  for(const e of document.querySelectorAll('#secs section')){const r=e.getBoundingClientRect();if(r.top<innerHeight*.6&&r.bottom>innerHeight*.28)cur=e.id}
  if(!cur)return;
  const contactReady=cur==='contact'&&!S.pointed&&scrollY>=innerHeight*.75;
  if(S.low&&!contactReady){S.curSec=cur;return} // tucked away at the very end: stay quiet
  if(cur===S.curSec||scrollY<innerHeight*.75)return;
  S.curSec=cur;
  if(contactReady){ // say hello to the Contact section even when it sits at the page end
   S.pointed=1;
   if(!reduceNow){
    S.pointT0=n;S.low=false;el.classList.remove('rb-low');setAct('point',6500);
    const acts=[{label:'Ask me',pri:true,q:AG_ASK.contact,topic:'contact'},{label:'Not now',act:hideBubble}];
    say(TIP.contact,{auto:true,ms:6500,acts});
    S.tips.contact=1;S.lastTip=n;
    // don't let the speech bubble sit on top of the contact cards: point silently instead
    requestAnimationFrame(()=>{
     if(!bubble.classList.contains('on'))return;
     const b=bubble.getBoundingClientRect();
     const hit=[...document.querySelectorAll('#contact .list a[href]')].some(a=>{const r=a.getBoundingClientRect();return r.width>0&&r.height>0&&r.left<b.right&&r.right>b.left&&r.top<b.bottom&&r.bottom>b.top});
     if(hit)hideBubble();
    });
    return;
   }
  }
  if(n-S.lastTip<24000||S.tips[cur]||!TIP[cur])return;
  if(bubble.classList.contains('on')||AGENT.classList.contains('on'))return;
  S.tips[cur]=1;S.lastTip=n;
  say(TIP[cur],{auto:true,ms:8000,acts:[{label:'Ask me',pri:true,q:AG_ASK[cur],topic:cur},{label:'Not now',act:hideBubble}]});
 }
 // ---- WebGL stage: renderer, character rig, clips, parts physics ----
 function makeStage(){
  const T3=window.THREE;
  const renderer=new T3.WebGLRenderer({canvas:cv,alpha:true,antialias:true,premultipliedAlpha:true,powerPreference:'high-performance'});
  renderer.setClearColor(0x000000,0);renderer.outputEncoding=T3.sRGBEncoding;renderer.toneMapping=T3.NoToneMapping;
  const scene=new T3.Scene();
  const camera=new T3.PerspectiveCamera(24,300/252,0.1,40);camera.position.set(0,1.50,5.26);camera.lookAt(0,0.86,0);
  scene.add(new T3.HemisphereLight(0xffffff,0x52766a,0.40));
  const key=new T3.DirectionalLight(0xffffff,1.08);key.position.set(2.2,4.4,3.6);scene.add(key);
  const fill=new T3.DirectionalLight(0xbff5de,0.22);fill.position.set(-3.4,1.6,2.8);scene.add(fill);
  const rim=new T3.DirectionalLight(0x74f0ba,0.6);rim.position.set(-1.2,2.6,-3.2);scene.add(rim);
  // soft studio environment so the clearcoat catches glossy emerald highlights
  let envMap=null;
  try{
   const pmrem=new T3.PMREMGenerator(renderer),es=new T3.Scene();
   const ec=document.createElement('canvas');ec.width=16;ec.height=128;const ex=ec.getContext('2d'),gr=ex.createLinearGradient(0,0,0,128);
   gr.addColorStop(0,'#cfeee2');gr.addColorStop(.3,'#7fc4ab');gr.addColorStop(.52,'#3a8f74');gr.addColorStop(.76,'#123e33');gr.addColorStop(1,'#05120f');
   ex.fillStyle=gr;ex.fillRect(0,0,16,128);const et=new T3.CanvasTexture(ec);et.encoding=T3.sRGBEncoding;
   es.add(new T3.Mesh(new T3.SphereGeometry(12,24,16),new T3.MeshBasicMaterial({map:et,side:T3.BackSide})));
   const panel=(w,h,hex,pos,rot)=>{const m=new T3.Mesh(new T3.PlaneGeometry(w,h),new T3.MeshBasicMaterial({color:new T3.Color(hex),side:T3.DoubleSide}));m.position.set(pos[0],pos[1],pos[2]);m.rotation.set(rot[0],rot[1],rot[2]);es.add(m)};
   panel(6,4,0x8fc7b2,[0,9,2],[Math.PI/2,0,0]);panel(2.6,5,0x5fb697,[-9,3.5,3],[0,Math.PI/2,0]);panel(2,3.4,0x2fae7f,[8,2,-3],[0,-Math.PI/2.6,0]);panel(2,1,0xf2fff8,[1.5,3.6,8],[0,0,0]);
   envMap=pmrem.fromScene(es,0.04).texture;pmrem.dispose();
  }catch(_){envMap=null}
  // emerald palette carried over from the SVG robot: lacquered emerald shell, pale-mint trim, deep-teal visor
  const lin=h=>new T3.Color(h).convertSRGBToLinear();
  const mk=(hex,r,cc,ccr,env)=>new T3.MeshPhysicalMaterial({color:lin(hex),roughness:r,metalness:0,clearcoat:cc,clearcoatRoughness:ccr,envMap:envMap,envMapIntensity:env});
  const MAT={Main:mk('#16ad70',.34,1,.06,.62),Grey:mk('#c3f3da',.42,.55,.18,.5),Black:mk('#082a27',.2,.9,.08,.62)};
  const BT=(function(){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),g=x.createRadialGradient(64,64,4,64,64,62);g.addColorStop(0,'rgba(4,36,27,.64)');g.addColorStop(.5,'rgba(4,36,27,.28)');g.addColorStop(1,'rgba(4,36,27,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new T3.CanvasTexture(c)})();
  const shadow=new T3.Mesh(new T3.PlaneGeometry(1.0,.55),new T3.MeshBasicMaterial({map:BT,transparent:true,depthWrite:false}));
  shadow.rotation.x=-Math.PI/2;shadow.position.y=.003;shadow.visible=false;scene.add(shadow);
  const root=new T3.Group(),lookG=new T3.Group();root.rotation.order='YXZ';root.add(lookG);scene.add(root);
  const AX=new T3.Vector3(1,0,0),AY=new T3.Vector3(0,1,0),AZ=new T3.Vector3(0,0,1),_q=new T3.Quaternion(),_ax=new T3.Vector3(),_v=new T3.Vector3(),_pq=new T3.Quaternion(),_hq=new T3.Quaternion(),_dq=new T3.Quaternion(),_he=new T3.Euler();
  let ready=false,model=null,mixer=null,clips={},actions={},cur=null,curName='',bones={},parts=[],phys='none',deathAt=0,bumpAt=0,rebuildT0=0,lastBump=0,napB=0,airB=0,airSL=1,airSR=-1,airTorsoQ=null,perched=false,hpNow=0,dbgHead={yaw:0,pitch:0,roll:0};

  function getAct(k){if(!clips[k])return null;let a=actions[k];if(!a){a=mixer.clipAction(clips[k]);actions[k]=a}return a}
  function fadeTo(k,o){
   o=o||{};const a=getAct(k);if(!a)return null;const ts=o.ts||1,once=!!o.once,fade=o.fade==null?.2:o.fade;
   if(cur===a&&!once){if(a.paused)a.paused=false;a.setEffectiveTimeScale(ts);return a}
   a.reset();a.enabled=true;a.setLoop(once?T3.LoopOnce:T3.LoopRepeat,once?1:Infinity);a.clampWhenFinished=once;a.setEffectiveTimeScale(ts);a.setEffectiveWeight(1);a.time=0;a.paused=false;a.play();
   if(cur&&cur!==a){if(fade>0)cur.crossFadeTo(a,fade,false);else cur.stop()}
   cur=a;curName=k;return a;
  }
  function mount(g){
   model=g.scene;root.add(lookG);lookG.add(model);model.updateMatrixWorld(true);
   // measure the real (dequantised) non-skinned geometry, then normalise to a fixed world height
   const box=new T3.Box3(),v=new T3.Vector3();
   model.traverse(o=>{if(o.isMesh&&!o.isSkinnedMesh){const a=o.geometry.attributes.position,dn=a.normalized?32767:1,st=Math.max(1,Math.floor(a.count/240));for(let i=0;i<a.count;i+=st){v.set(a.getX(i)/dn,a.getY(i)/dn,a.getZ(i)/dn).applyMatrix4(o.matrixWorld);box.expandByPoint(v)}}});
   const h=box.max.y-box.min.y,s=1.56/h,c=box.getCenter(new T3.Vector3());
   model.scale.setScalar(s);model.position.set(-c.x*s,-box.min.y*s,-c.z*s);model.updateMatrixWorld(true);
   // re-colour every mesh with the emerald PBR palette; capture rest pose + visual centre for dismantling
   model.traverse(o=>{
    if(o.isBone){const n=o.name.replace(/\./g,'');if(n==='Neck'){bones.neck=o;bones.neckQ=o.quaternion.clone()}else if(n==='Head'){bones.head=o;bones.headQ=o.quaternion.clone()}else if(n==='UpperArmL')bones.armL=o;else if(n==='UpperArmR')bones.armR=o;else if(n==='LowerArmL')bones.foreL=o;else if(n==='LowerArmR')bones.foreR=o;else if(n==='UpperLegL')bones.thighL=o;else if(n==='UpperLegR')bones.thighR=o;else if(n==='LowerLegL')bones.shinL=o;else if(n==='LowerLegR')bones.shinR=o;else if(n==='Torso'||n==='Torso_1')bones.torso=o;return} // GLTFLoader strips dots from bone names (UpperArm.R -> UpperArmR)
    if(!o.isMesh)return;
    const src=Array.isArray(o.material)?o.material:[o.material];
    const conv=m=>{const b=(MAT[m&&m.name]||MAT.Main).clone();if(o.isSkinnedMesh)b.skinning=true;return b};
    o.material=Array.isArray(o.material)?src.map(conv):conv(src[0]);o.frustumCulled=false;
    const a=o.geometry.attributes.position,dn=a.normalized?32767:1,mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
    for(let i=0;i<a.count;i++){const p=[a.getX(i)/dn,a.getY(i)/dn,a.getZ(i)/dn];for(let k=0;k<3;k++){if(p[k]<mn[k])mn[k]=p[k];if(p[k]>mx[k])mx[k]=p[k]}}
    const ws=o.getWorldScale(new T3.Vector3()),avg=(ws.x+ws.y+ws.z)/3,hx=(mx[0]-mn[0])/2,hy=(mx[1]-mn[1])/2;
    const kind=/^Head/.test(o.name)?'head':/^Torso/.test(o.name)?'torso':/^Hand/.test(o.name)?'hand':/^Shoulder/.test(o.name)?'shoulder':/^Arm/.test(o.name)?'arm':/^Foot/.test(o.name)?'foot':/^LowerLeg/.test(o.name)?'shin':/Leg/.test(o.name)?'leg':'part';
    parts.push({mesh:o,parent:o.parent,p0:o.position.clone(),q0:o.quaternion.clone(),s0:o.scale.clone(),kind:kind,localCenter:new T3.Vector3((mn[0]+mx[0])/2,(mn[1]+mx[1])/2,(mn[2]+mx[2])/2),restR:clamp(.86*Math.min(hx,hy)*avg,.055,.2),pivot:null,shadow:null,body:null,from:null,to:null,delay:0,arc:0});
   });
   g.animations.forEach(cl=>{clips[cl.name.replace(/^.*\|/,'').replace(/^Robot_/,'')]=cl});
   mixer=new T3.AnimationMixer(model);
   fadeTo('Idle',{fade:0});shadow.visible=true;phys='normal';ready=true;
   if(bones.head&&bones.torso){ // rest head orientation in the torso frame: the baseline for the X-axis-only head check
    root.updateMatrixWorld(true);bones.torso.getWorldQuaternion(_pq);bones.head.getWorldQuaternion(_hq);bones.headR0i=_pq.clone().invert().multiply(_hq).invert();
   }
  }
  function resize(){
   const w=cv.clientWidth||300,h=cv.clientHeight||252,dpr=w<200?3:Math.min(window.devicePixelRatio||1,2); // the shrunken desktop bot renders at 3x so its ~105px canvas stays crisp
   renderer.setPixelRatio(dpr);renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();
  }
  // brain act -> clip
  function act(name){
   if(!ready||!mixer)return;
   if(phys==='scatter'||phys==='rebuild'||phys==='fall')return;
   if(phys==='drag'){if(name==='drag')return;phys='normal';perched=false;shadow.visible=true}
   deathAt=0;
   switch(name){
    case 'entrance':fadeTo('Sitting',{once:true,fade:.2});break;
    case 'wave':fadeTo('Wave',{once:true,fade:.18});break;
    case 'happy':fadeTo('ThumbsUp',{once:true,fade:.14});break;
    case 'point':fadeTo('Wave',{once:true,fade:.2});break;
    case 'dance':fadeTo('Dance',{fade:.2});break;
    case 'sit':fadeTo('Sitting',{once:true,fade:.22});break;
    case 'nap':fadeTo('Sitting',{once:true,fade:.26});break;
    case 'standing':fadeTo('Standing',{once:true,fade:.16});break;
    case 'jump':fadeTo('Jump',{once:true,fade:.12});break;
    case 'thumbs':fadeTo('ThumbsUp',{once:true,fade:.14});break;
    case 'yes':fadeTo('Yes',{once:true,fade:.14});break;
    case 'no':fadeTo('No',{once:true,fade:.14});break;
    case 'punch':fadeTo('Punch',{once:true,fade:.1});break;
    case 'death':fadeTo('Death',{once:true,fade:.15});deathAt=T();break;
    case 'run':fadeTo('Running',{fade:.14});break;
    case 'walk':fadeTo('Walking',{fade:.18,ts:.85});break;
    case 'walkjump':fadeTo('WalkJump',{once:true,fade:.1});break;
    case 'think':fadeTo('Idle',{fade:.26});break;
    case 'idle':case 'look':if(curName!=='Idle'&&curName!=='Walking'&&curName!=='Running'||!cur)fadeTo('Idle',{fade:.24});break;
    default:fadeTo('Idle',{fade:.24});
   }
  }
  // grabbed by the pointer: freeze the Jump clip at its airborne apex so the bot dangles
  function grab(){
   if(!ready||phys==='scatter'||phys==='rebuild')return;
   deathAt=0;phys='drag';shadow.visible=false;airB=0;airTorsoQ=bones.torso?bones.torso.quaternion.clone():null;
   root.updateMatrixWorld(true);const wp=new T3.Vector3();
   if(bones.armL){bones.armL.getWorldPosition(wp);airSL=wp.x<0?-1:1}if(bones.armR){bones.armR.getWorldPosition(wp);airSR=wp.x<0?-1:1}
   const a=getAct('Jump');if(!a)return;
   a.reset();a.enabled=true;a.setLoop(T3.LoopOnce,1);a.clampWhenFinished=true;a.setEffectiveTimeScale(1);a.setEffectiveWeight(1);a.time=a.getClip().duration*.5;a.paused=true;a.play();
   if(cur&&cur!==a)cur.crossFadeTo(a,.07,false);
   cur=a;curName='Jump';
  }
  function release(){if(phys!=='drag')return;phys='fall';if(cur&&curName==='Jump')cur.paused=false}
  function abort(){if(phys!=='drag'&&phys!=='fall')return;phys='normal';perched=false;shadow.visible=true;airB=0;if(cur&&curName==='Jump')cur.paused=false;fadeTo('Idle',{fade:.15})}
  function perch(v){perched=!!v;el.classList.toggle('rb-perch',perched);if(phys==='normal')shadow.visible=!perched} // no floor shadow while sitting up on the surname
  function bump(){bumpAt=T()}
  function breakApart(power,drift){
   if(!ready||phys==='scatter'||phys==='rebuild')return;
   const pw=clamp(power||1,.8,1.4),dr=clamp(drift||0,-2.2,2.2);phys='scatter';deathAt=0;airB=0;shadow.visible=false;root.updateMatrixWorld(true);
   parts.forEach(pt=>{
    const m=pt.mesh,c=pt.localCenter.clone().applyMatrix4(m.matrixWorld),wq=m.getWorldQuaternion(new T3.Quaternion()),side=c.x>=0?1:-1,j=()=>rnd(-1,1);
    let piv=pt.pivot;if(!piv){piv=pt.pivot=new T3.Group()}
    if(piv.parent!==scene)scene.add(piv);piv.visible=true; // finishRebuild() detaches the pivot groups, so re-attach them on every drop after the first
    piv.position.copy(c);piv.quaternion.copy(wq);piv.scale.setScalar(1);piv.updateMatrixWorld(true);piv.attach(m);
    let vx=0,vy=0,vz=0,sp=3;
    switch(pt.kind){
     case 'head':vx=side*rnd(.08,.4);vy=rnd(2.15,2.6);vz=rnd(.0,.22);sp=rnd(3.2,5.6);break;
     case 'torso':vx=side*rnd(.05,.3);vy=rnd(1.05,1.45);vz=rnd(-.08,.04);sp=rnd(1.6,3);break;
     case 'arm':vx=side*rnd(.85,1.3);vy=rnd(1.55,2.05);vz=rnd(-.1,.05);sp=rnd(4,7);break;
     case 'shoulder':vx=side*rnd(1.25,1.75);vy=rnd(1.8,2.3);vz=rnd(-.08,.06);sp=rnd(5,8);break;
     case 'hand':vx=side*rnd(1.45,2.05);vy=rnd(1.9,2.5);vz=rnd(-.06,.07);sp=rnd(5,9);break;
     case 'leg':vx=side*rnd(.4,.75);vy=rnd(.75,1.15);vz=rnd(-.1,.03);sp=rnd(3,5.5);break;
     case 'shin':vx=side*rnd(.3,.6);vy=rnd(.65,1.0);vz=rnd(-.1,.04);sp=rnd(3,6);break;
     case 'foot':vx=side*rnd(.45,.9);vy=rnd(.85,1.25);vz=rnd(-.08,.05);sp=rnd(4,7);break;
     default:vx=side*rnd(.2,.5);vy=rnd(1,1.5);vz=0;sp=rnd(2,4);
    }
    pt.body={vx:vx*pw+dr,vy:vy*pw,vz:vz*pw,wx:j()*sp,wy:j()*sp,wz:j()*sp,r:pt.restR,rest:false}; // dr: throw momentum carries into every piece
    if(!pt.shadow){pt.shadow=new T3.Mesh(new T3.PlaneGeometry(.36,.2),new T3.MeshBasicMaterial({map:BT,transparent:true,depthWrite:false,opacity:.55}));pt.shadow.rotation.x=-Math.PI/2}
    if(pt.shadow.parent!==scene)scene.add(pt.shadow);
    pt.shadow.visible=true;pt.shadow.position.set(c.x,.004,c.z);
   });
  }
  function scatterStep(dt){
   // rigid-ish chunks: gravity, restitution on the floor, sliding friction, rolling spin and pairwise collisions
   const G=9.8,REST=.42;
   for(const pt of parts){
    const b=pt.body,piv=pt.pivot;if(!b||!piv||b.rest)continue;
    b.vy-=G*dt;const p=piv.position;p.x+=b.vx*dt;p.y+=b.vy*dt;p.z+=b.vz*dt;
    const wl=Math.hypot(b.wx,b.wy,b.wz);
    if(wl>.0001)piv.quaternion.premultiply(_q.setFromAxisAngle(_ax.set(b.wx/wl,b.wy/wl,b.wz/wl),wl*dt));
    if(p.y<b.r){
     p.y=b.r;
     if(b.vy<-0.8){ // bounce, lose tangential speed, pick up rolling spin
      const iv=b.vy;b.vy=-iv*REST;b.vx*=.7;b.vz*=.7;
      b.wx=b.wx*.55+(b.vz/b.r)*.45;b.wz=b.wz*.55-(b.vx/b.r)*.45;b.wy*=.72;
     }else{
      b.vy=0;const f=Math.max(0,1-dt*5.2);b.vx*=f;b.vz*=f;
      // rolling without slipping: chunks spin around the axis perpendicular to their slide
      const rl=Math.min(1,dt*7);b.wx+=((b.vz/b.r)-b.wx)*rl;b.wz+=((-b.vx/b.r)-b.wz)*rl;b.wy*=Math.max(0,1-dt*8);
      if(Math.hypot(b.vx,b.vz)<.05&&Math.hypot(b.wx,b.wy,b.wz)<1.1){b.rest=true;b.vx=b.vy=b.vz=b.wx=b.wy=b.wz=0}
     }
    }
    if(p.x<-1.02){p.x=-1.02;b.vx=Math.abs(b.vx)*.4}
    if(p.x>1.02){p.x=1.02;b.vx=-Math.abs(b.vx)*.4}
    if(p.z<-.24){p.z=-.24;b.vz=Math.abs(b.vz)*.4}
    if(p.z>.13){p.z=.13;b.vz=-Math.abs(b.vz)*.45}
   }
   // chunks knock into each other instead of passing through
   for(let i=0;i<parts.length;i++){
    const a=parts[i],A=a.body;if(!A||!a.pivot)continue;
    for(let k=i+1;k<parts.length;k++){
     const c=parts[k],C=c.body;if(!C||!c.pivot||(A.rest&&C.rest))continue;
     const pa=a.pivot.position,pc=c.pivot.position,rr=(A.r+C.r)*.92;
     const dx=pc.x-pa.x,dy=pc.y-pa.y,dz=(pc.z-pa.z)*1.5,d2=dx*dx+dy*dy+dz*dz;
     if(d2>=rr*rr||d2<1e-9)continue;
     const d=Math.sqrt(d2),nx=dx/d,ny=dy/d,nz=dz/d,pen=(rr-d)*.5;
     if(!A.rest){pa.x-=nx*pen;pa.y-=ny*pen;pa.z-=nz*pen*.6}
     if(!C.rest){pc.x+=nx*pen;pc.y+=ny*pen;pc.z+=nz*pen*.6}
     const vn=(C.vx-A.vx)*nx+(C.vy-A.vy)*ny+(C.vz-A.vz)*nz;
     if(vn<-.06){
      const j=-(1+.32)*vn*(A.rest||C.rest?1:.5);
      if(!A.rest){A.vx-=nx*j;A.vy-=ny*j;A.vz-=nz*j;A.wy+=(Math.random()-.5)}
      if(!C.rest){C.vx+=nx*j;C.vy+=ny*j;C.vz+=nz*j;C.wy+=(Math.random()-.5)}
      if(A.rest&&vn<-.4&&!C.rest){A.rest=false;A.vx=-nx*.25;A.vz=-nz*.2}
      if(C.rest&&vn<-.4&&!A.rest){C.rest=false;C.vx=nx*.25;C.vz=nz*.2}
     }
    }
   }
   for(const pt of parts){
    const p=pt.pivot&&pt.pivot.position;
    if(pt.shadow&&p){pt.shadow.position.x=p.x;pt.shadow.position.z=clamp(p.z,0,.2);pt.shadow.material.opacity=clamp(.6-(p.y-pt.body.r)*.9,.12,.6)}
   }
  }
  // parts fly home with an eased arc, staggered for a satisfying rebuild
  function rebuild(){
   if(phys!=='scatter')return;
   phys='rebuild';rebuildT0=T();root.updateMatrixWorld(true);
   parts.forEach((pt,i)=>{
    const m=pt.mesh,piv=pt.pivot;if(!piv||!pt.body){pt.delay=0;pt.arc=0;return}
    pt.from={p:piv.position.clone(),q:piv.quaternion.clone()};
    pt.parent.add(m);m.position.copy(pt.p0);m.quaternion.copy(pt.q0);m.scale.copy(pt.s0);
    root.updateMatrixWorld(true);
    pt.to={p:pt.localCenter.clone().applyMatrix4(m.matrixWorld),q:m.getWorldQuaternion(new T3.Quaternion())};
    piv.position.copy(pt.from.p);piv.quaternion.copy(pt.from.q);piv.updateMatrixWorld(true);piv.attach(m);
    pt.delay=(i%7)*24+Math.random()*45;pt.arc=.22+Math.random()*.26;
   });
  }
  function finishRebuild(){
   for(const pt of parts){
    pt.parent.add(pt.mesh);pt.mesh.position.copy(pt.p0);pt.mesh.quaternion.copy(pt.q0);pt.mesh.scale.copy(pt.s0);
    if(pt.pivot){pt.pivot.visible=false;if(pt.pivot.parent)pt.pivot.parent.remove(pt.pivot)}
    if(pt.shadow)pt.shadow.visible=false;pt.body=null;
   }
   phys='normal';perched=false;shadow.visible=true;deathAt=0;airB=0;root.updateMatrixWorld(true);
   fadeTo('Idle',{fade:.22});
  }
  function rebuildStep(n){
   let done=true;const dur=740;
   for(const pt of parts){
    const piv=pt.pivot;if(!piv||!pt.from||!pt.to)continue;
    const u=clamp((n-rebuildT0-pt.delay)/dur,0,1);if(u<1)done=false;
    const e=ease(u),a=pt.from.p,b=pt.to.p;
    piv.position.set(a.x+(b.x-a.x)*e,a.y+(b.y-a.y)*e+Math.sin(Math.PI*e)*pt.arc,a.z+(b.z-a.z)*e);
    piv.quaternion.copy(pt.from.q).slerp(pt.to.q,e);
   }
   return done;
  }
  function update(n,dt){
   if(!ready)return;
   if(phys==='scatter'){scatterStep(dt);renderer.render(scene,camera);return}
   if(phys==='rebuild'){rebuildStep(n);renderer.render(scene,camera);return}
   if(phys==='none')return;
   if(phys==='normal'){
    const a=S.act;
    if((a==='idle'||a==='think')&&curName!=='Idle')fadeTo('Idle',{fade:.22});
    if(a==='death'&&deathAt&&n>deathAt+1100){deathAt=0;breakNow(n);return} // Death clip (0.96 s) plays out its face-down collapse, then breaks apart a beat later (kept short: lying prone points the back at the visitor)
   }
   const na=S.act==='nap'?1:0;napB+=(na-napB)*Math.min(1,dt*(na?3.2:5.5)); // 0..1 dozing blend (a soft X-axis breathing tilt only)
   if(mixer)mixer.update(dt);
   // held up in the air (or dropping): arms and legs paddle; the head stays on the X axis
   const airTo=phys==='drag'||phys==='fall'?1:0;airB+=(airTo-airB)*Math.min(1,dt*(airTo?10:12));
   if(airB>.002){
    const t=n*.001,s=Math.sin,az=airB;
    if(bones.armL){bones.armL.rotateOnWorldAxis(AZ,airSL*(.6+.34*s(t*11))*az);bones.armL.rotateOnWorldAxis(AX,s(t*8)*.22*az)}
    if(bones.armR){bones.armR.rotateOnWorldAxis(AZ,airSR*(.6+.34*s(t*11+2.2))*az);bones.armR.rotateOnWorldAxis(AX,s(t*8+2.6)*.22*az)}
    if(bones.foreL)bones.foreL.rotateOnWorldAxis(AX,s(t*13)*.5*az);
    if(bones.foreR)bones.foreR.rotateOnWorldAxis(AX,s(t*13+2.4)*.5*az);
    if(bones.thighL)bones.thighL.rotateOnWorldAxis(AX,s(t*9)*.46*az);
    if(bones.thighR)bones.thighR.rotateOnWorldAxis(AX,-s(t*9)*.46*az);
    if(bones.shinL)bones.shinL.rotateOnWorldAxis(AX,(.38+.32*s(t*9+1.1))*az);
    if(bones.shinR)bones.shinR.rotateOnWorldAxis(AX,(.38+.32*s(t*9+1.1+3.14))*az);
    if(bones.torso&&airTorsoQ)bones.torso.quaternion.copy(airTorsoQ);
   }
   if(S.act==='entrance'&&S.ent&&S.ent.phase==='sit'&&S.ent.wv>.002){ // seated hello: the right arm lifts and waves while the Sitting clip keeps the legs dangling
    const t=n*.001,wv=S.ent.wv;
    if(bones.armR)bones.armR.rotateOnWorldAxis(AZ,-1.9*wv);
    if(bones.foreR)bones.foreR.rotateOnWorldAxis(AZ,(-.8+Math.sin(t*9.5)*.42)*wv);
   }
   // ---- HEAD: STRICTLY THE X AXIS ONLY. Every clip-driven neck/head rotation is wiped each frame (the Idle clip alone
   // swings the head ~28 degrees left/right, Dance and Death turn it further) and replaced with one small pitch around X:
   // only a gentle look up, never yaw, never roll, and never a stare down at the floor. The neck stays at its rest pose. ----
   if(bones.neck&&bones.neckQ)bones.neck.quaternion.copy(bones.neckQ);
   let hp=-clamp(-S.headY,0,1)*.16; // upward glance only (the smoothed vertical look); a low pointer/glance leaves the head level
   if(S.act==='think')hp-=.05;
   if(S.act==='yes'){const yt=(n-(S.actT0||n))*.001,fade=clamp((S.actUntil-n)/260,0,1)*clamp(yt/.14,0,1);hp=(-.045+Math.sin(yt*10.5)*.085)*fade} // yes: a nod on X only
   if(S.act==='thumbs'){const yt=(n-(S.actT0||n))*.001,fade=clamp((S.actUntil-n)/240,0,1)*clamp(yt/.14,0,1);hp=(-.04+Math.sin(yt*6.4)*.065)*fade} // thumbs up: a cheerful nod on X alongside the hand gesture
   if(S.act==='wave'){const yt=(n-(S.actT0||n))*.001,fade=clamp(yt/.18,0,1)*clamp((S.actUntil-n)/300,0,1);hp+=(-.045+Math.sin(yt*4.8)*.045)*fade} // wave: a small X nod along with the arm and the body sway
   if(S.act==='dance'){const yt=(n-(S.actT0||n))*.001,fade=clamp(yt/.25,0,1)*clamp((S.actUntil-n)/300,0,1);hp+=(-.018+Math.sin(yt*7.54)*.03)*fade} // dance: a gentle X-only groove nod on the beat (never a sideways head tilt)
   if(S.act==='nap')hp-=napB*(.07+.025*Math.sin(n*.0021)); // dozing: eases gently back, never drops onto the chest
   if(S.act==='entrance'&&S.ent&&S.ent.phase==='dizzy'){const t=n*.001,dz=clamp((n-S.ent.t0)/300,0,1);hp+=(Math.sin(t*7.5)*.07-.04)*dz} // vertigo: soft X sway
   if(airB>.002)hp+=airB*(-.05+Math.sin(n*.008)*.04);
   hp=clamp(hp,-.2,.02); // hard cap: never more than ~1 degree below level
   if(bones.head){if(bones.headQ)bones.head.quaternion.copy(bones.headQ);bones.head.rotateOnWorldAxis(AX,hp)}
   root.rotation.y+=(S.yawT-root.rotation.y)*Math.min(1,dt*(S.yawT?15:10)); // brisk turn into a walk, smooth turn back to the front when it stops
   root.rotation.z+=(S.rollT-root.rotation.z)*Math.min(1,dt*10);
   lookG.rotation.x+=((S.pitchT-S.lean*.34)-lookG.rotation.x)*Math.min(1,dt*(S.lean>.02?11:6));
   lookG.rotation.z+=((airB>0?Math.sin(n*.0052)*.085*airB:0)-lookG.rotation.z)*Math.min(1,dt*9); // gentle pendulum sway while airborne
   // debug read-out: head rotation relative to the torso (delta from rest), so tests can assert X-axis-only and never down
   if(bones.head&&bones.torso&&bones.headR0i&&bones.headQ){root.updateMatrixWorld(true);bones.torso.getWorldQuaternion(_pq);bones.head.getWorldQuaternion(_hq);_pq.invert();_dq.copy(_pq).multiply(_hq).multiply(bones.headR0i);_he.setFromQuaternion(_dq,'YXZ');dbgHead.yaw=_he.y;dbgHead.pitch=_he.x;dbgHead.roll=_he.z;hpNow=hp}
   if(shadow.visible){
    const bp=clamp(1-(n-bumpAt)/240,0,1);shadow.scale.setScalar(1+bp*.18);shadow.material.opacity=1-bp*.25;
    shadow.position.x=0;shadow.position.z=.02;
   }
   renderer.render(scene,camera);
  }
  return {mount:mount,resize:resize,act:act,grab:grab,release:release,abort:abort,perch:perch,bump:bump,breakApart:breakApart,rebuild:rebuild,finishRebuild:finishRebuild,update:update,
   get phys(){return phys},get clip(){return curName},get tris(){return renderer.info.render.triangles},get parts(){return parts.length},
   get headDbg(){const by=bones.body?new T3.Euler().setFromQuaternion(bones.body.quaternion,'YXZ').y:0;return {yaw:dbgHead.yaw,pitch:dbgHead.pitch,roll:dbgHead.roll,applied:hpNow,rootY:root.rotation.y,bodyYaw:by,faceYaw:root.rotation.y+by}}}; // faceYaw ~0 = the front is square to the visitor (no side/back view)
 }
 // ---- roaming, scrolling, idle actions ----
 const ACTS=[['wave',11],['thumbs',10],['yes',10],['no',10],['punch',10],['jump',11],['dance',11],['nap',6],['sit',5],['death',3],['think',5],['hide',13]];
 const CHAT_ACTS=[['wave',14],['thumbs',14],['yes',13],['no',11],['punch',9],['jump',12],['dance',12],['think',9],['nap',6]]; // stationary acts done beside the open chat box (no walking)
 // act lengths = the clip's own duration + a short settle so every gesture plays to its final pose:
 // Wave 1.83 s, ThumbsUp 1.58 s, Yes/No 1.67 s, Punch 0.83 s, Jump 0.71 s, Dance 3.33 s, Sitting 0.42 s (held for a doze / pause)
 const ACT_MS={wave:1900,thumbs:1660,yes:1740,no:1740,punch:900,jump:780,dance:3400,nap:2600,sit:3000,think:2600,death:1500};
 const pick=a=>a[Math.floor(Math.random()*a.length)];
 const HOVER_QUIPS=['Hi! Need a hand?','Hey! Tap me any time to chat.','Take your time — I know all about Ravi\'s work.','Psst. I can show you around.'];
 function scanObstacles(){
  const r=char.getBoundingClientRect();if(!r.width)return [];
  const top=r.top+r.height*.25,bot=r.bottom-6,out=[];
  document.querySelectorAll('a[href],button,[role="button"],input,textarea,select,summary').forEach(x=>{
   if(el.contains(x)||x.closest('.ag')||x.closest('#drawer')||x.closest('#dots')||x.closest('#nav')||x.closest('#toast'))return;
   const b=x.getBoundingClientRect();if(b.width<8||b.height<8||b.bottom<top||b.top>bot||b.right<0||b.left>innerWidth)return;
   out.push([b.left-16,b.right+16]);
  });
  return out;
 }
 function blocked(x,obs){for(const o of obs||S.obs){if(x+W>o[0]&&x<o[1])return true}return false}
 function trackSegs(obs){ // free stretches of the floor line for the bot: a control [l,r] blocks every x whose box would overlap it
  const minX=8,maxX=Math.max(8,vw-W-8),bl=[],segs=[];let cur=minX;
  if(maxX<=minX)return [[minX,maxX]];
  for(const o of obs||S.obs||[]){const a=Math.max(minX,o[0]-W),b=Math.min(maxX,o[1]);if(b>a)bl.push([a,b])}
  bl.sort((p,q)=>p[0]-q[0]);
  for(const [a,b] of bl){if(a>cur+.5)segs.push([cur,a]);if(b>cur)cur=b}
  if(cur<maxX-.5)segs.push([cur,maxX]);
  return segs;
 }
 function freeSeg(x,obs){ // the free stretch nearest to x (null when controls cover the whole floor)
  const segs=trackSegs(obs);if(!segs.length)return null;let best=segs[0],bd=1e9;
  for(const s of segs){const d=x<s[0]?s[0]-x:(x>s[1]?x-s[1]:0);if(d<bd-.01||(Math.abs(d-bd)<.01&&(s[1]-s[0])>(best[1]-best[0]))){bd=d;best=s}}
  return best;
 }
 function edgeX(side,obs){ // a clear standing spot at the left or right end of the floor, never on top of a fixed control
  const minX=8,maxX=Math.max(8,vw-W-8),segs=trackSegs(obs);
  if(!segs.length)return side<0?minX:maxX;
  return side<0?segs[0][0]:segs[segs.length-1][1];
 }
 // ---- load-in routine: the bot sits on the surname in the gap between the "m" and the "a" with its legs dangling in front of the letters
 // and waves hello while seated. Then ONE of two separate routines is picked at random (never both in the same load):
 //  - vertigo: a spell of dizziness on the seat (orbiting stars, lolling head, swaying body), then it topples off the side of the name;
 //  - walk: it stands up, walks along the name toward the "n" and steps off that end.
 // Either way it falls to the floor, breaks into its parts and puts itself back together before roaming normally ----
 function surnameRect(){
  let s=document.getElementById('rbSurname');
  if(!s){ // the content layer rewrites the heading text now and then: re-wrap the last word (the surname) so the bot always has its seat
   const h=document.querySelector('.hero h1')||document.querySelector('h1');if(!h)return null;
   const m=String(h.textContent||'').match(/^(.*\S)\s+(\S+)\s*$/);if(!m)return null;
   s=document.createElement('span');s.id='rbSurname';s.textContent=m[2];h.textContent=m[1]+' ';h.appendChild(s);
  }
  const r=s.getBoundingClientRect();return r.width>4&&r.height>4?r:null;
 }
 function charRect(s,i){ // bounds of a single character, measured without disturbing the heading's text flow
  const w=document.createTreeWalker(s,NodeFilter.SHOW_TEXT,null,false);let nd,pos=0;
  while((nd=w.nextNode())){const len=nd.nodeValue.length;if(i>=pos&&i<pos+len){const rg=document.createRange();rg.setStart(nd,i-pos);rg.setEnd(nd,i-pos+1);return rg.getBoundingClientRect()}pos+=len}
  return null;
 }
 function surnameParts(){ // the gap between the "m" and the "a" the bot perches in, and the "n" it walks toward
  const sn=surnameRect();if(!sn)return null;
  const s=document.getElementById('rbSurname');if(!s)return {sn:sn,seat:null,n:null};
  const low=String(s.textContent||'').toLowerCase(),mi=low.indexOf('m'),ai=low.indexOf('a'),ni=low.lastIndexOf('n');
  const m=mi>=0?charRect(s,mi):null,a=ai>=0?charRect(s,ai):null,n=ni>=0?charRect(s,ni):null;
  let seat=null;
  if(m&&a&&a.left>=m.right-4){ // the gap between m and a: the bot sits centred on it with a foot over each letter
   const top=Math.min(m.top,a.top),bot=Math.max(m.bottom,a.bottom),gap=Math.max(0,a.left-m.right);
   seat={left:m.right-gap*.5,right:a.left+gap*.5,top:top,height:bot-top,centre:(m.right+a.left)/2};
  }else{const c=m||a||sn;seat={left:c.left,right:c.right,top:c.top,height:c.height,centre:(c.left+c.right)/2}}
  return {sn:sn,seat:seat,m:m,a:a,n:n};
 }
 function startEntrance(){
  const p=surnameParts();if(!p)return false;
  const st=p.seat,over=clamp(st.height*.28,8,40);
  S.anchor=null;S.ent={phase:'sit',branch:'',t0:T(),side:0,x0:0,x1:0,dur:0,armed:false,wv:0};
  S.x=clamp(st.centre-W/2,8,Math.max(8,vw-W-8));S.lift=st.top+over-innerHeight;place(); // seated in the gap between m and a, never clamped to the viewport edges
  setAct('entrance',0);if(stage){stage.act('entrance');stage.perch(true)}
  return true;
 }
 function entFall(n,side,vx){
  cancelEnt();S.mode='fall';S.vy=-90;S.vx=(side||1)*vx;S.bounces=0;S.wallAt=0;S.face=side<0?-1:1;S.lift=Math.min(S.lift,0);
  // the drop is measured in page coordinates from where the surname sits right now: the landing floor is the viewport floor at this
  // moment (a document Y), so scrolling while the bot falls carries it with the surname instead of leaving it hanging over the screen
  S.anchor={floor:scrollY+innerHeight,lift:S.lift};
  if(stage){stage.perch(false);stage.grab();stage.release()} // falling clip + flailing limbs on the way down
  place();
 }
 function entTick(n){
  const e=S.ent;if(!e){setAct('idle');return}
  const p=surnameParts(),minX=8,maxX=Math.max(8,vw-W-8);
  if(p){
   const st=p.seat,over=clamp(st.height*.28,8,40);
   const sitLift=st.top+over-innerHeight,nameLift=p.sn.top-innerHeight,seatX=clamp(st.centre-W/2,minX,maxX); // measured live from the surname box, never clamped to the screen
   if(e.phase==='sit'||e.phase==='dizzy'){S.x=seatX;S.lift=sitLift} // stays centred between the "m" and the "a" through scrolls and resizes
   else if(e.phase==='stand'){S.x=seatX;const q=clamp((n-e.t0)/STAND_MS,0,1);S.lift=sitLift+(nameLift-sitLift)*ease(q)} // rises from its seat to its feet on the name
   else if(e.phase==='walk')S.lift=nameLift;
   place();
  }
  if(e.phase==='sit'){
   const rdy=stageFailed||(stage&&stage.phys!=='none')||n-e.t0>6500; // wait for the 3D bot to arrive (or give up waiting) before starting the sitting beat
   if(rdy&&!e.armed&&n-e.t0<6500){e.armed=true;e.t0=n}
   const t=n-e.t0;
   e.wv=rdy?clamp(Math.min((t-520)/240,(SIT_MS-280-t)/240),0,1):0; // seated hello wave fades in and out inside the sitting beat
   if(t>=SIT_MS&&rdy){ // hello first, then one of the two separate routines, picked once and kept: vertigo, or the walk to the "n"
    e.branch=e.branch||(Math.random()<.5?'dizzy':'walk');e.t0=n;e.wv=0;
    if(e.branch==='dizzy'){e.phase='dizzy';dizzyOn(true);if(stage)stage.act('sit')} // vertigo on the seat: stars, lolling head, swaying body (no walk, no fall yet)
    else{e.phase='stand';if(stage)stage.act('standing')} // up on its feet on the name, then the walk to the "n"
   }
   return;
  }
  if(e.phase==='dizzy'){
   if(n-e.t0>=DIZZY_MS)entFall(n,e.side||(e.side=Math.random()<.5?-1:1),rnd(70,140)); // the vertigo routine ends on its own: it topples off the side of the name and falls
   return;
  }
  if(e.phase==='stand'){
   if(n-e.t0>=STAND_MS){
    e.phase='walk';e.t0=n;e.x0=S.x;S.face=1;
    const target=p&&p.n?p.n.left+p.n.width/2-W/2:(p?p.sn.right-W*.3:S.x); // only ever toward the "n" (never the opposite way)
    e.x1=clamp(target,minX,maxX);e.dur=clamp(Math.abs(e.x1-e.x0)/(150*K+30)*1000,520,2400);
    if(stage)stage.act('walk');
   }
   return;
  }
  if(e.phase==='walk'){
   if(p&&p.n)e.x1=clamp(p.n.left+p.n.width/2-W/2,minX,maxX); // re-measure the "n" every frame so reflows keep the walk tied to the surname
   const q=clamp((n-e.t0)/Math.max(1,e.dur),0,1);S.x=e.x0+(e.x1-e.x0)*ease(q);place();
   if(q>=1)entFall(n,1,rnd(120,190)); // steps off the far end of the name and drops
   return;
  }
  entFall(n,1,90);
 }
 function beginWalk(to,n,speed,run){
  S.roamX0=S.x;S.roamDX=to-S.x;S.roamDur=Math.max(60,Math.abs(S.roamDX)/speed*1000);S.roamT0=n;S.roamUntil=n+S.roamDur;S.dir=S.roamDX>0?1:-1;S.roamArc=0;
  S.roamEsc=blocked(S.x,S.obs); // already standing over a control (e.g. after a scroll): this walk is allowed to step off it
  setAct(run?'run':'walk',S.roamDur+220); // run: the Running clip (0.96 s, loops) at a bouncier pace; walk: the Walking clip (0.96 s, loops)
 }
 function beginHop(to,n){ // WalkJump (0.83 s): a forward hop that still covers ground
  S.roamX0=S.x;S.roamDX=to-S.x;S.roamDur=830;S.roamT0=n;S.roamUntil=n+830;S.dir=S.roamDX>0?1:-1;S.roamEsc=blocked(S.x,S.obs);S.roamArc=clamp(Math.abs(S.roamDX)*.16,9,26);
  setAct('walkjump',860);
 }
 function startIdleAct(n,quiet){
  const minX=8,maxX=Math.max(8,vw-W-8);
  if(!quiet&&Math.random()<.5){ // half of the idle beats are a move to somewhere new on the clear stretch of floor nearest to us: a stroll, a run, or a forward hop
   S.obs=scanObstacles();
   const seg=freeSeg(S.x,S.obs);
   if(seg){
    const lo=seg[0],hi=seg[1],from=clamp(S.x,lo,hi),span=hi-lo,minD=34+10*K;
    let dir=Math.random()<.5?-1:1,dist=Math.min(rnd(120,420)*K+26,span),end=from;
    for(let k=0;k<3&&span>0;k++){
     end=from;const step=dir*10;
     while(Math.abs(end+step-from)<=dist){const nx=clamp(end+step,lo,hi);if(nx===end)break;end=nx}
     if(Math.abs(end-from)>=minD)break;dir=-dir;
    }
    if(Math.abs(end-S.x)>=minD){const run=Math.abs(end-S.x)>130*K&&Math.random()<.5;beginWalk(end,n,run?rnd(210,280)*K:rnd(66,96)*K,run);return}
   }
  }else if(!quiet&&Math.random()<.42){ // otherwise, now and then, a short WalkJump hop forward instead
   S.obs=scanObstacles();const seg=freeSeg(S.x,S.obs);
   if(seg){const lo=seg[0],hi=seg[1],dir=Math.random()<.5?-1:1,to=clamp(S.x+dir*(rnd(70,170)*K+26),lo,hi);if(Math.abs(to-S.x)>=24+10*K){beginHop(to,n);return}}
  }
  const list=quiet?CHAT_ACTS:ACTS;
  let a,tries=0;do{a=pick(list)[0];tries++}while((a===S.lastAct||(a==='death'&&(n-S.lastDeath<45000||S.lastAct==='think')))&&tries<30);S.lastAct=a;
  if(a==='hide'){if(quiet)return;startHide(n);return}
  if(a==='death'){setAct('death',ACT_MS.death);return} // Death clip 0.96 s face-down, then the parts scatter and rebuild
  setAct(a,ACT_MS[a]);
 }
 // hides behind the screen edge on the side it is nearest to, then jumps in from the opposite side and waves hello
 function hideOffX(side){return side<0?-(W+6):vw+6}
 function startHide(n){
  S.obs=scanObstacles();
  const side=(S.x+W*.5)<vw*.5?-1:1,edge=edgeX(side,S.obs);
  hideBubble();S.lookHold=0;S.roamUntil=0;setAct('hide',0);
  S.hide={side:side,phase:'toEdge',t0:n,x0:S.x,x1:edge,dur:clamp(Math.abs(edge-S.x)/(200*K+40)*1000,160,1400)};
  S.face=side;S.dir=side;
  if(stage)stage.act(Math.abs(edge-S.x)>12?'walk':'idle');
 }
 function hideTick(n){
  const h=S.hide;if(!h){setAct('idle');return}
  if(h.phase==='toEdge'){
   const p=clamp((n-h.t0)/h.dur,0,1);S.x=h.x0+(h.x1-h.x0)*ease(p);place();
   if(p<1)return;
   h.phase='bye';h.t0=n;S.face=h.side;if(stage)stage.act('wave');say('Bye for now — back in a second!',{auto:true,ms:820});return;
  }
  if(h.phase==='bye'){
   if(n-h.t0<820)return;
   hideBubble();h.phase='out';h.t0=n;h.dur=240;h.x0=S.x;h.x1=hideOffX(h.side);if(stage)stage.act('walk');return;
  }
  if(h.phase==='out'){
   const p=clamp((n-h.t0)/h.dur,0,1);S.x=h.x0+(h.x1-h.x0)*ease(p);place();
   if(p<1)return;
   const ns=-h.side;S.obs=scanObstacles(); // hidden behind that edge: pop out from the opposite side, jumping in onto clear floor
   h.side=ns;h.phase='in';h.t0=n;h.dur=470;h.x0=hideOffX(ns);h.x1=edgeX(ns,S.obs);h.arc=66*K+26;S.face=-ns;S.x=h.x0;S.lift=0;if(stage)stage.act('jump');place();return;
  }
  if(h.phase==='in'){
   const p=clamp((n-h.t0)/h.dur,0,1),e=ease(p);S.x=h.x0+(h.x1-h.x0)*e;S.lift=-Math.sin(Math.PI*e)*h.arc;place();
   if(p<1)return;
   S.lift=0;S.x=h.x1;place();h.phase='hi';h.t0=n;if(stage){stage.act('wave');stage.bump()}say('Hello again!',{auto:true,ms:900});return;
  }
  if(n-h.t0<900)return;
  S.hide=null;S.lift=0;S.face=1;setAct('idle');S.nextActAt=n+rnd(700,1500);
 }
 function steer(n,dt){
  const minX=8,maxX=Math.max(8,vw-W-8);
  if(S.mode!=='live')return;
  if(S.act!=='hide'&&S.act!=='entrance'&&S.act!=='walkjump'){S.lift=0;if(S.x<minX)S.x=minX;else if(S.x>maxX)S.x=maxX} // never left off-screen or hanging in mid-air outside a hide, a hop or the perched load-in
  if(S.chat||S.low){
   if(S.chat&&S.dockX!=null&&vw>820&&!S.paused){const tx=clamp(S.dockX,minX,maxX);S.x+=(tx-S.x)*Math.min(1,dt*5);if(Math.abs(tx-S.x)<.6)S.x=tx}
   place();return
  }
  if(S.paused){place();return}
  if(n>S.obsAt){S.obsAt=n+700;S.obs=scanObstacles()}
  if(S.act==='walk'||S.act==='run'||S.act==='walkjump'){ // walk & run slide along the floor; walkjump also arcs off it
   if(S.roamDur>0&&n<=S.roamUntil){
    const p=clamp((n-S.roamT0)/S.roamDur,0,1),tx=clamp(S.roamX0+S.roamDX*p,minX,maxX),bl=blocked(tx,S.obs);
    if(bl&&!S.roamEsc){S.roamUntil=n;S.lift=0}else{if(!bl)S.roamEsc=false;S.x=tx;if(S.act==='walkjump')S.lift=-Math.sin(Math.PI*p)*(S.roamArc||0)} // only an obstacle ahead stops a move; one that starts on a control keeps going until clear
   }
   S.face=S.roamDX>=0?1:-1;place();return;
  }
  if(S.act==='idle'&&S.obs.length&&blocked(S.x,S.obs)&&n>S.stepAt){ // a control scrolled under us, or we ended up beside one: step off it to the nearest clear floor
   S.stepAt=n+1700;const seg=freeSeg(S.x,S.obs);
   if(seg){const dest=clamp(S.x,seg[0],seg[1]);if(Math.abs(dest-S.x)>3)beginWalk(dest,n,235*K)}
  }
  place();
 }
 function syncLow(){ // the robot stays on screen everywhere, page end included: nothing to tuck away
  if(S.low||el.classList.contains('rb-low')){S.low=false;el.classList.remove('rb-low')}
 }
 function breakNow(n,power,drift){
  S.mode='broken';S.brokenAt=n;S.rebuildAt=n+REBUILD_MS+2500;S.act='dismantled';S.actUntil=0;S.wake=0;S.dismantles++;S.lastDeath=n;S.lookHold=0;S.roamUntil=0;S.scrollUntil=0;S.drag=null;
  if(stage)stage.breakApart(power,drift);
  if(!S.chat&&S.dismantles<=3&&!AGENT.classList.contains('on')){
   const first=S.dismantles===1;
   say(first?'Oof! Give me a second to put myself back together.':pick(['Landing gear failed! Reassembling...','Whoa! Watch the paint. Give me a moment.','Down I go. Putting myself back together...']),{auto:true,ms:2800});
  }
 }
 function rebuilt(n){
  S.mode='live';S.rebuilt++;S.act='idle';S.actUntil=0;S.nextActAt=n+rnd(600,1300);S.lookHold=0;S.roamUntil=0;S.scrollUntil=0;S.nextLookAt=n+rnd(2400,5200);
  cancelEnt();S.anchor=null;S.lift=0;place(); // back on its feet at the viewport floor once it has landed on the page
  if(stage)stage.finishRebuild();
  if(S.welcome){S.welcome=false;if(!S.chat&&!S.low)greetShow();return} // first visit: the welcome comes once the bot is back on its feet
  if(!S.chat&&S.dismantles<=4&&!AGENT.classList.contains('on'))say(pick(['Good as new!','Right. Where was I?','Back in one piece!']),{auto:true,ms:2600});
 }
 function simulate(n,dt){
  if(S.mode!=='fall')return;
  const minX=8,maxX=Math.max(8,vw-W-8),an=S.anchor;
  const base=an?an.floor-scrollY-innerHeight:0; // page-anchored drops (the surname load-in) travel with the document through scrolls
  S.vy+=FALL_G*dt;
  if(an)an.lift+=S.vy*dt;else S.lift+=S.vy*dt;
  let nx=S.x+S.vx*dt;
  if(nx<minX&&S.vx<0){nx=minX;if(S.vx<-70){S.vx=-S.vx*.56;if(n>S.wallAt+140){S.wallAt=n;if(stage)stage.bump()}}else S.vx=0} // thrown into a side of the screen: bounces back
  else if(nx>maxX&&S.vx>0){nx=maxX;if(S.vx>70){S.vx=-S.vx*.56;if(n>S.wallAt+140){S.wallAt=n;if(stage)stage.bump()}}else S.vx=0}
  S.x=nx;S.vx*=Math.max(0,1-dt*.4); // light air drag
  // the floor is tested in the fall's own frame: the page Y where it lands for a surname drop, the viewport floor for a drop from the hand
  if(an?an.lift>=0:S.lift>=0){
   const impact=S.vy,hx=Math.abs(S.vx);if(an)an.lift=0;S.lift=an?base:0;
   if(impact>520&&S.bounces<2){S.bounces++;S.vy=-impact*.34;S.vx*=.8;if(stage)stage.bump();place();return} // bounces off the floor, then breaks up
   S.vy=0;S.bounces=0;place();breakNow(n,.8+clamp((impact+hx*.45)/3000,0,.55),clamp(S.vx/620,-2.2,2.2));S.vx=0;return;
  }
  S.lift=an?base+an.lift:S.lift;place();
 }
 function acts(n){
  const live=S.mode==='live';
  if(S.mode==='broken'){if(n>S.rebuildAt){S.mode='rebuild';S.rebuildAt=n+REBUILD_MS;if(stage)stage.rebuild()}return}
  if(S.mode==='rebuild'){if(n>S.rebuildAt)rebuilt(n);return}
  if(!live)return;
  // tapped: the lean-back is over, open the chat
  if(S.wake===1&&n>=S.wakeAt){S.wake=0;openChatClick();return}
  if(S.act==='entrance'){entTick(n);return}
  if(S.act==='hide'){hideTick(n);return}
  if((S.act==='walk'||S.act==='run'||S.act==='walkjump')&&n>S.roamUntil){setAct('idle');S.nextActAt=n+rnd(200,700);return}
  // Death is ended by the stage itself: when the 0.96 s face-plant is over it scatters the parts (mode 'broken',
  // act 'dismantled'). Only if that never happens (no WebGL stage to drive it) does the act time out here.
  if(S.act==='death'&&S.actUntil&&n>S.actUntil+900){setAct('idle');S.nextActAt=n+400;return}
  if(S.act==='nap'&&S.actUntil&&n>S.actUntil){setAct('standing',420);S.nextActAt=n+700;return} // a doze on its own: wake up, carry on
  if(S.act==='sit'&&S.actUntil&&n>S.actUntil){S.actUntil=0;setAct('standing',520);S.nextActAt=n+600;return}
  if(S.act!=='idle'&&S.act!=='walk'&&S.act!=='run'&&S.act!=='walkjump'&&S.act!=='entrance'&&S.act!=='sit'&&S.act!=='nap'&&S.act!=='hide'&&S.act!=='death'&&S.actUntil&&n>S.actUntil){setAct(S.paused?'sit':'idle');S.nextActAt=n+(S.chat?rnd(700,1500):rnd(250,850));return} // (death, like walk/run/walkjump/entrance/sit/nap/hide, has its own ending: it must not be cut to idle before the stage scatters the parts)
  // with the chat open on desktop the bot stays docked beside the box: it keeps doing stationary acts there, never walks
  const chatDock=!!(S.chat&&S.dockX!=null);
  if(S.act==='idle'&&!S.paused&&!S.low&&n>S.nextActAt&&!bubble.classList.contains('on')&&(!AGENT.classList.contains('on')||chatDock))startIdleAct(n,chatDock);
 }
 function lookTick(dt,n){
  const live=S.mode==='live',calm=live&&!S.chat&&!S.paused&&!AGENT.classList.contains('on')&&(S.act==='idle'||S.act==='think');
  // resting the cursor on the bot for a moment gets a wave (or a thumbs up) and a line; at most once every ~24 s
  if(calm&&S.px>=0&&n-S.ptrT>950&&n>S.nextHoverT&&!bubble.classList.contains('on')&&S.px>=S.x-4&&S.px<=S.x+W+4&&S.py>=innerHeight-S.ch-10){
   S.nextHoverT=n+24000;S.nextActAt=n+2600;S.roamUntil=0;S.lookHold=0;S.aimT=-1;
   const i=S.quip++,wave=i%3!==2;setAct(wave?'wave':'thumbs',wave?1900:1660);
   say(HOVER_QUIPS[i%HOVER_QUIPS.length],{auto:true,ms:4800});
  }
  // Head moves are occasional and VERTICAL ONLY: every few seconds the bot takes one small, slow upward glance — toward
  // a resting cursor above it, or just up — holds it for a moment, then levels off again. It never turns its head left or
  // right (no yaw, no roll) and never looks down; between glances the head stays level and still.
  if(calm&&n>=S.nextLookAt){
   const above=S.px>=0&&n-S.ptrT>850&&S.aimT!==S.ptrT&&S.py<innerHeight-S.ch*.6;
   S.aimT=S.ptrT;S.lookTX=0;
   if(above&&Math.random()<.6)S.lookTY=-clamp((innerHeight-S.ch*.56-S.py)/(215*K+40),.12,1);
   else S.lookTY=-(.16+Math.random()*.42);
   S.lookHold=n+rnd(1100,1700);S.nextLookAt=S.lookHold+rnd(3600,7200);
  }
  const glance=calm&&n<S.lookHold;
  let ly=0;
  // Facing: standing, acting, talking, thinking, pointing, waving and being carried all keep the robot square to the
  // visitor. ONLY while it is actually travelling (Walking, Running, WalkJump, the hide-and-seek walks / jump-in, and the
  // entrance walk to the "n") does the body turn to face the way it is going, so the walk cycle always matches its motion
  // and it never slides or moonwalks sideways; as soon as the move ends it turns straight back to the front.
  let ty=0; // travel yaw: 0 = facing the visitor, +PI/2 = heading right, -PI/2 = heading left
  if(S.mode==='live'){
   if(S.act==='walk'||S.act==='run'||S.act==='walkjump')ty=(S.dir>0?1:-1)*Math.PI/2;
   else if(S.act==='entrance'&&S.ent&&S.ent.phase==='walk')ty=((S.ent.x1-S.ent.x0)>=0?1:-1)*Math.PI/2;
   else if(S.act==='hide'&&S.hide){const h=S.hide;if(h.phase==='toEdge'||h.phase==='out')ty=(h.side>0?1:-1)*Math.PI/2;else if(h.phase==='in')ty=((-h.side)>0?1:-1)*Math.PI/2} // bye / hello waves face the visitor
  }
  if(S.act==='point')ly=-.55;
  else if(glance)ly=S.lookTY;
  else if(S.act==='think'&&live)ly=-.4;
  else if(S.act==='entrance'&&S.ent&&S.ent.phase==='dizzy')ly=-.15;
  const leanTo=S.act==='lean'?1:0;S.lean+=(leanTo-S.lean)*Math.min(1,dt*(leanTo?13:5.5)); // startled lean-back on tap; 0 otherwise
  const k=Math.min(1,dt*(glance?4.2:3.4));
  S.headX+=(0-S.headX)*k;S.headY+=(clamp(ly,-1,0)-S.headY)*k; // horizontal state is pinned to 0; vertical is clamped to "level or up"
  S.yawT=ty; // faces the travel direction only while moving; 0 (square to the visitor) for every stationary act and no pointer spin
  S.pitchT=S.chat?0:(S.act==='think'?-.04:Math.min(0,S.headY)*.05); // the body only ever tips slightly back with an upward glance, never forward/down
  if(S.mode==='drag')S.rollT=clamp(-(S.drag?S.drag.vx:0)*.00038,-.26,.26)+Math.sin(n*.006)*.025;
  else if(S.mode==='fall')S.rollT=clamp(-S.vx*.00026,-.3,.3);
  else if(S.act==='entrance'&&S.ent&&S.ent.phase==='dizzy')S.rollT=Math.sin(n*.0085)*.13;
  else if(S.act==='no'&&S.actT0){const yt=(n-S.actT0)*.001,rem=S.actUntil?clamp((S.actUntil-n)/240,0,1):1;S.rollT=Math.sin(yt*11)*.115*clamp(yt/.14,0,1)*rem} // "no": a quick side-to-side body sway; the head itself never turns sideways
  else S.rollT=0;
 }
 function frame(ts){
  if(pausedTab||reduceNow){raf=0;return}
  raf=requestAnimationFrame(frame);
  const dt=Math.min(.05,Math.max(.001,(ts-last)/1000));last=ts;
  const n=T();
  if(n>S.lowAt){S.lowAt=n+180;syncLow()}
  if(S.mode==='drag'&&!S.drag){S.mode='fall';S.vy=0;S.vx=0;S.bounces=0;if(stage)stage.release()} // orphaned drag: let it fall and dismantle like any drop
  simulate(n,dt);
  steer(n,dt);
  acts(n);
  if(S.anchor&&(S.mode==='broken'||S.mode==='rebuild')){S.lift=S.anchor.floor-scrollY-innerHeight+S.anchor.lift;place()} // debris and the rebuild stay on the page spot where the surname drop landed
  lookTick(dt,n);
  const zz=S.mode==='live'&&S.act==='nap';if(zzz&&S.zzOn!==zz){S.zzOn=zz;zzz.classList.toggle('on',zz)}
  if(S.bubbleUntil&&n>S.bubbleUntil)hideBubble();
  if(stage&&!(S.chat&&vw<=820))stage.update(n,dt);
  sectionTick(n);
 }
 // ---- visitor input: pointer look, drag to lift, release to drop and dismantle ----
 function openChatClick(){if(AGENT.classList.contains('on')){try{agQ.focus()}catch(_){}return}hideBubble();openAgent()}
 function touchBot(instant){ // touch/tap: the bot leans back in surprise, then the chat opens (keyboard/assistive clicks open at once)
  if(!instant&&S.wake&&!reduceNow){S.wake=0;hideBubble();openChatClick();return} // tapped again mid-lean: open the chat straight away
  if(instant||reduceNow||!stage||stageFailed||S.mode!=='live'||AGENT.classList.contains('on')){openChatClick();return}
  hideBubble();S.roamUntil=0;S.lookHold=0;
  if(S.hide){S.hide=null;S.x=clamp(S.x,8,Math.max(8,vw-W-8));S.lift=0}
  setAct('lean',660);S.wake=1;S.wakeAt=T()+660;
 }
 function canGrab(){return !!(stage&&!stageFailed&&!reduceNow&&S.mode==='live'&&!S.chat&&!S.paused&&!S.low&&!AGENT.classList.contains('on')&&stage.phys==='normal')}
 function pd(e){
  if(e.pointerType==='mouse'&&e.button!==0)return;
  if(!canGrab())return;
  if(S.ent)cancelEnt(); // grabbing it off the surname simply picks it up from where it sits
  S.drag={id:e.pointerId,x0:e.clientX,y0:e.clientY,x:e.clientX,y:e.clientY,sx:S.x,sy:S.lift,moved:false,t0:T(),lt:T(),vx:0,vy:0};
  S.mode='drag';S.roamUntil=0;S.scrollUntil=0;S.lookHold=0;S.hide=null;S.drags++;
  ownPtr=true;try{char.setPointerCapture(e.pointerId)}catch(_){}
  char.classList.add('rb-grab');S.act='drag';S.actUntil=0;stage.grab();e.preventDefault();
 }
 function pm(e){
  if(S.mode!=='drag'||!S.drag||e.pointerId!==S.drag.id)return;
  const d=S.drag,n=T(),dt=Math.max(8,n-d.lt)/1000,dx=e.clientX-d.x,dy=e.clientY-d.y;
  d.x=e.clientX;d.y=e.clientY;d.lt=n;
  if(!d.moved&&Math.hypot(e.clientX-d.x0,e.clientY-d.y0)>6){d.moved=true;S.wake=0;say(pick(['Whoa! Put me down!','Hey — I can fly!','Careful up there!','Airborne!']),{auto:true,ms:1600})} // a real drag cancels a pending wake-and-open
  const nx=clamp(d.sx+(e.clientX-d.x0),8,Math.max(8,vw-W-8)),ny=Math.min(0,d.sy+(e.clientY-d.y0));
  d.vx=d.vx*.55+((nx-S.x)/dt)*.45;d.vy=d.vy*.55+((ny-S.lift)/dt)*.45;
  S.x=nx;S.lift=ny;place();
 }
 function endDrag(e,cancel){
  if(S.mode!=='drag'||!S.drag)return;
  if(e&&e.pointerId!==undefined&&e.pointerId!==S.drag.id)return;
  const d=S.drag;S.drag=null;S.anchor=null;if(e&&e.pointerId!==undefined){try{char.releasePointerCapture(e.pointerId)}catch(_){}}
  char.classList.remove('rb-grab');
  if(!cancel&&!d.moved&&e){ // plain click / tap: doze for a beat, wake, then open the companion chat
   ownPtr=true;setTimeout(()=>{ownPtr=false},120);
   S.mode='live';S.lift=0;S.act='idle';S.actUntil=0;if(stage)stage.act('idle');place();touchBot(false);return;
  }
  ownPtr=true;setTimeout(()=>{ownPtr=false},120);hideBubble();S.wake=0;
  if(cancel){S.mode='fall';S.vy=0;S.vx=0;S.bounces=0}else{S.mode='fall';S.vy=clamp(d.vy,-340,1600);S.vx=clamp(d.vx,-1100,1100);S.bounces=0;S.wallAt=0;if(Math.abs(S.vx)>430&&!S.chat&&!AGENT.classList.contains('on'))say(pick(['Wheee!','Whoa, whoa, whoa!','Look, ma — no hands!']),{auto:true,ms:1500})}
  if(S.lift>-2)S.lift=-2;
  S.act='drag';if(stage)stage.release();place();
 }
 function onPointer(e){
  if(S.mode==='drag'&&S.drag&&e.pointerType==='mouse'&&!(e.buttons&1)){endDrag(null,false);return} // the release happened where we could not hear it: let go and drop
  if(e.pointerType==='touch'||reduceNow)return; // fingers tap and drag; only a mouse cursor is glanced at
  const n=T();S.px=e.clientX;S.py=e.clientY;S.ptrT=n; // just remember where the pointer is; lookTick() decides when to glance
  if(n<S.giggleAt||S.mode!=='live'||S.act!=='idle'||S.chat||S.paused||AGENT.classList.contains('on'))return;
  const r=char.getBoundingClientRect();if(!r.width)return;
  if(Math.hypot(e.clientX-(r.left+r.width*.5),e.clientY-(r.top+r.height*.44))<70*K+18){S.giggleAt=n+16000;setAct('jump',840)} // a little hop when the cursor comes right up to it
 }
 function onScroll(){
  const y=scrollY,dy=y-S.lastY;S.lastY=y;
  if(Math.abs(dy)<2||S.chat||S.paused||S.mode!=='live')return;
  // scrolling never makes the bot run off or drop what it is doing; it only holds section tips back until the page settles
  if(S.bubbleAuto&&bubble.classList.contains('on')&&Math.abs(dy)>24)hideBubble();
  S.scrollUntil=T()+420;
 }

 // ---- chat hooks ----
 function onChatOpen(){S.chat=1;S.wake=0;S.hide=null;if(S.ent){cancelEnt();if(S.act==='entrance'){S.act='idle';if(stage)stage.act('idle')}}S.lift=0;S.x=clamp(S.x,8,Math.max(8,vw-W-8));document.body.classList.add('rb-chat');hideBubble();S.low=false;el.classList.remove('rb-low');S.roamUntil=0;S.scrollUntil=0;S.lookHold=0;S.nextActAt=T()+1600;if(reduceNow)return;setAct('happy',1660);S.dockX=vw>820?Math.max(8,vw-460-W-14):null}
 function onChatClose(){if(!S.chat)return;S.chat=0;document.body.classList.remove('rb-chat');S.dockX=null;S.scrollUntil=0;if(!reduceNow)setAct('wave',1600)}
 function onChatMin(){S.chat=0;document.body.classList.remove('rb-chat');S.dockX=null;if(reduceNow)return;setAct('happy',1660);setTimeout(()=>{if(!S.chat&&!AGENT.classList.contains('on'))say("I'll be right here if you need me.",{ms:6000,acts:[{label:'Resume chat',pri:true,act:openAgent}]})},1400)}
 function onThink(){if(reduceNow)return;S.talkUntil=0;setAct('think',30000)}
 function onAnswer(){if(reduceNow)return;S.talkUntil=T()+1800;setAct('happy',2400)}
 function togglePause(v){
  S.paused=v==null?!S.paused:!!v;
  const b=$('#agPause');
  if(b){const l=S.paused?'Resume roaming':'Pause roaming';b.setAttribute('aria-pressed',S.paused?'true':'false');b.setAttribute('aria-label',l);b.title=l}
  if(S.hide){S.hide=null;S.lift=0;S.x=clamp(S.x,8,Math.max(8,vw-W-8));place()}
  S.nextActAt=Math.max(S.nextActAt,T()+900);
  if(!reduceNow){if(S.paused)setAct('sit',0);else if(S.act==='sit'||S.act==='standing')setAct('standing',540)}
  if(S.chat||reduceNow)return;
  if(S.paused)say("Roaming paused. I'll stay right here.",{ms:4600,acts:[{label:'Resume',pri:true,act:()=>togglePause(false)}]});
  else say('Back to roaming.',{ms:2400});
 }

 // ---- welcome ----
 function greetCheck(){ // once per ~20 hours: remember that this visit has been greeted
  let seen=0;try{seen=+(localStorage.getItem('rd_rb_hello')||0)}catch(_){}
  if(Date.now()-seen<20*3600*1000)return false;
  try{localStorage.setItem('rd_rb_hello',String(Date.now()))}catch(_){}
  return true;
 }
 function greetShow(){
  if(S.chat||S.low)return;
  if(!reduceNow)setAct('wave',2800);
  say("Hey there! I'm Kookie, Ravi's little robot. Want to explore his projects, skills or experience?",{auto:true,ms:16000,acts:[
   {label:'Projects',pri:true,q:AG_ASK.projects,topic:'projects'},
   {label:'Ask me anything',act:()=>{hideBubble();openAgent()}},
   {label:'Pause roaming',act:()=>togglePause(true)}
  ]});
 }

 // ---- WebGL asset loading (lazy, self-hosted, degrades to the static poster) ----
 function failStage(){stageFailed=true;stage=null;el.classList.remove('rb-webgl')}
 function inject(src,ok,bad){const s=document.createElement('script');s.src=src;s.async=false;s.onload=ok;s.onerror=bad;document.head.appendChild(s)}
 function initStage(){
  if(stageFailed||stage||!window.THREE||!window.THREE.GLTFLoader)return failStage();
  try{stage=makeStage()}catch(_){return failStage()}
  let loader;try{loader=new window.THREE.GLTFLoader()}catch(_){return failStage()}
  loader.load(ASSET+'robot.glb',function(g){
   try{stage.mount(g);measure();stage.resize();if(!reduceNow){const a=S.act==='drag'?'idle':S.act;stage.act(a==='entrance'?(S.ent&&S.ent.phase==='walk'?'walk':'entrance'):a);if(S.act==='entrance'&&S.ent)stage.perch(true);el.classList.add('rb-webgl')}}catch(_){failStage()}
  },undefined,failStage);
 }
 function loadStage(){
  if(reduceNow||stage||stageFailed||!('WebGLRenderingContext' in window)||!cv.getContext)return;
  const run=function(){inject(ASSET+'three.r128.min.js',function(){inject(ASSET+'GLTFLoader.js',initStage,failStage)},failStage)};
  const idle=window.requestIdleCallback?function(f){window.requestIdleCallback(f,{timeout:2000})}:function(f){setTimeout(f,450)};
  if(document.readyState==='complete')idle(run);else addEventListener('load',function(){idle(run)},{once:true});
 }

 // ---- lifecycle ----
 function start(){if(raf||pausedTab||reduceNow)return;last=performance.now();raf=requestAnimationFrame(frame)}
 function stop(){if(raf)cancelAnimationFrame(raf);raf=0}
 function onVis(){pausedTab=document.hidden;if(pausedTab)stop();else start()}
 char.addEventListener('pointerdown',pd);
 char.addEventListener('pointermove',pm);
 char.addEventListener('pointerup',e=>endDrag(e,false));
 char.addEventListener('pointercancel',e=>endDrag(e,true));
 addEventListener('pointerup',e=>{if(S.mode==='drag')endDrag(e,false)},true); // the button can come up anywhere on the page: still let go of the bot
 addEventListener('pointercancel',e=>{if(S.mode==='drag')endDrag(e,true)},true);
 char.addEventListener('lostpointercapture',()=>{if(S.mode==='drag')endDrag(null,false)});
 addEventListener('blur',()=>{if(S.mode==='drag')endDrag(null,false)}); // alt-tab mid-drag: let go of the bot instead of freezing it in the air
 char.addEventListener('click',e=>{e.preventDefault();const own=ownPtr;ownPtr=false;if(own)return;touchBot(e.detail===0)}); // Enter/Space opens at once
 char.addEventListener('dragstart',e=>e.preventDefault());
 document.addEventListener('visibilitychange',onVis);
 addEventListener('resize',()=>{measure();if(S.chat)S.dockX=vw>820?Math.max(8,vw-460-W-14):null;if(reduceNow){place();syncLow()}if(stage)stage.resize();placeBubble()},{passive:true});
 addEventListener('scroll',onScroll,{passive:true});
 addEventListener('pointermove',onPointer,{passive:true});
 document.addEventListener('click',e=>{const a=e.target.closest('#secs .acc');if(!a||S.chat||S.paused||reduceNow||S.low||S.mode!=='live'||S.act==='hide'||S.wake)return;setTimeout(()=>{if(a.classList.contains('open')&&S.act==='idle'&&S.mode==='live'){setAct('jump',840)}},70)});
 try{const mq=matchMedia('(prefers-reduced-motion:reduce)');const onMq=()=>{reduceNow=mq.matches;if(reduceNow){stop();if(stage&&(S.mode==='drag'||S.mode==='fall'))stage.abort();if(S.mode==='drag'||S.mode==='fall'){S.mode='live';S.drag=null;char.classList.remove('rb-grab')}if(S.ent){cancelEnt();if(stage)stage.act('idle')}S.act='idle';S.lift=0;S.hide=null;S.wake=0;S.lean=0;if(zzz){zzz.classList.remove('on')}S.zzOn=false;el.classList.remove('rb-webgl');place();syncLow()}else{S.low=false;el.classList.remove('rb-low');if(stage)el.classList.add('rb-webgl');else loadStage();measure();place();start()}};if(mq.addEventListener)mq.addEventListener('change',onMq)}catch(_){}
 function boot(){
  if(S.started)return;S.started=true;
  el.classList.remove('rb-hold'); // reveal the bot only now (the first-visit photo intro has fully contracted back into the avatar)
  S.lastY=scrollY;measure();
  if(reduceNow){S.act='idle';place();syncLow();setTimeout(()=>{if(greetCheck())greetShow()},500);return}
  S.welcome=greetCheck();S.nextLookAt=T()+rnd(2500,5000);
  if(!startEntrance()){S.x=clamp(vw*.05,8,Math.max(8,vw-W-8));place();setAct('idle',0);S.nextActAt=T()+rnd(700,1300);setTimeout(()=>{if(S.welcome){S.welcome=false;greetShow()}},900)}
  start();loadStage();
 }
 // first visit: stay held (invisible, no entrance, no stage) until the liquid photo intro has completely contracted back into
 // the avatar, then start immediately. When the intro is skipped (already seen, reduced motion, no intro) boot right away.
 setTimeout(function(){
  const g=window.RD_INTRO;
  if(g&&g.active)g.cbs.push(boot);else boot();
 },0);
 return {onChatOpen,onChatClose,onChatMin,onThink,onAnswer,togglePause,setAct,say,hideBubble,get actMs(){return ACT_MS},get state(){return S},get el(){return el},get ready(){return !!(stage&&stage.phys!=='none')},get info(){return stage?{phys:stage.phys,clip:stage.clip,parts:stage.parts,tris:stage.tris,head:stage.headDbg}:null}};
})();
"""

BENCH_JS = r"""
// ---- hero project notebook: cycles through the five projects, one after another ----
(function(){
 const root=$('#bench'),view=$('#bkView');if(!root||!view)return;
 const slides=Array.from(view.querySelectorAll('.bench-slide')),n=slides.length;if(n<2)return;
 const dots=Array.from(root.querySelectorAll('#bkDots button')),no=$('#bkNo'),cap=$('#benchCap'),live=$('#bkLive'),pause=$('#bkPause'),prev=$('#bkPrev'),next=$('#bkNext');
 const caps=slides.map(s=>s.getAttribute('data-cap')||'');
 const titles=slides.map(s=>{const h=s.querySelector('.bench-h');return h?h.textContent.trim():''});
 const DELAY=5000;
 let i=0,timer=0,userPaused=false,hover=false,focused=false,inView=true;
 const mq=window.matchMedia?window.matchMedia('(prefers-reduced-motion: reduce)'):null;
 let calm=!!(mq&&mq.matches);
 const pad=k=>String(k).padStart(2,'0');
 function fit(){ // hold the card at the tallest slide so cycling never shifts the hero layout
  let h=0;const was=slides.map(s=>s.hidden);
  view.classList.add('measuring');slides.forEach(s=>{s.hidden=false});
  slides.forEach(s=>{h=Math.max(h,Math.ceil(s.getBoundingClientRect().height))});
  slides.forEach((s,k)=>{s.hidden=was[k]});
  view.classList.remove('measuring');view.style.minHeight=h?h+'px':'';
  if(cap){ // reserve the tallest caption too, so the card never changes height while projects cycle
   let ch=0,cur=cap.textContent;
   caps.forEach(c=>{cap.textContent=c;ch=Math.max(ch,Math.ceil(cap.getBoundingClientRect().height))});
   cap.textContent=cur;cap.style.minHeight=ch?ch+'px':'';
  }
 }
 function sync(){
  no.textContent=pad(i+1)+' / '+pad(n);
  dots.forEach((d,k)=>d.setAttribute('aria-current',k===i?'true':'false'));
  if(cap)cap.textContent=caps[i]||'';
 }
 function show(k,announce){
  k=((k%n)+n)%n;
  if(k!==i){
   slides[i].classList.remove('on');slides[i].hidden=true;
   i=k;
   slides[i].hidden=false;slides[i].classList.add('on');
   sync();
  }
  if(announce&&live)live.textContent='Showing project '+(i+1)+' of '+n+': '+titles[i];
 }
 function canRun(){return !calm&&!userPaused&&!hover&&!focused&&inView&&!document.hidden}
 function schedule(){clearTimeout(timer);timer=0;if(canRun())timer=setTimeout(function(){show(i+1,false);schedule()},DELAY)}
 function manual(k){show(k,true);schedule()}
 function setUserPaused(v){userPaused=!!v;pause.setAttribute('aria-pressed',String(userPaused));pause.setAttribute('aria-label',userPaused?'Play project slideshow':'Pause project slideshow');schedule()}
 function setCalm(v){calm=!!v;pause.hidden=calm;schedule()}
 prev.addEventListener('click',()=>manual(i-1));
 next.addEventListener('click',()=>manual(i+1));
 dots.forEach((d,k)=>d.addEventListener('click',()=>manual(k)));
 pause.addEventListener('click',()=>setUserPaused(!userPaused));
 root.addEventListener('mouseenter',()=>{hover=true;schedule()});
 root.addEventListener('mouseleave',()=>{hover=false;schedule()});
 // keyboard focus pauses the rotation; a mouse click that merely leaves focus on a control does not
 root.addEventListener('focusin',e=>{if(e.target.matches&&e.target.matches(':focus-visible')){focused=true;schedule()}});
 root.addEventListener('focusout',()=>{if(focused){focused=false;schedule()}});
 root.addEventListener('keydown',e=>{
  if((e.key!=='ArrowLeft'&&e.key!=='ArrowRight')||e.altKey||e.ctrlKey||e.metaKey)return;
  e.preventDefault();manual(i+(e.key==='ArrowRight'?1:-1));
  if(dots.indexOf(document.activeElement)>=0)dots[i].focus(); // keep keyboard focus on the active dot
 });
 document.addEventListener('visibilitychange',schedule);
 if('IntersectionObserver' in window){
  const io=new IntersectionObserver(es=>{for(const e of es)inView=e.isIntersecting;schedule()},{threshold:.15});
  io.observe(root);
 }
 if(mq){
  const onMq=e=>setCalm(e.matches);
  if(mq.addEventListener)mq.addEventListener('change',onMq);else if(mq.addListener)mq.addListener(onMq);
 }
 let rt=0;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(fit,140)},{passive:true});
 if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit).catch(()=>{});
 sync();setCalm(calm);fit();schedule();
})();
"""

LOGO_JS = r"""
// ---- brand logo: liquid-morph (water-drop) portrait, shared by two independent behaviours ----
// 1) automatic intro (first visit only): avatar -> slow liquid expansion -> complete photo in the top-left quadrant ->
//    ~2.5 s still pause -> exact reverse liquid contraction -> original circular avatar. Never opens the viewer.
// 2) manual click on the avatar: avatar -> same liquid expansion -> the photo in the top-left quadrant ONLY (never
//    fullscreen, the rest of the page stays visible; it stays open until closed) -> close (X / click outside / Escape) ->
//    exact reverse liquid contraction -> original circular avatar.
(function(){
 const btn=document.getElementById('logoBtn'),lb=document.getElementById('photoLb');
 if(!btn)return;
 const BASE=512,EXP=1650,HOLD=2500,CON=1650,LBEXP=1000,LBCON=1000; // ms
 const mq=window.matchMedia?window.matchMedia('(prefers-reduced-motion: reduce)'):null;
 let calm=!!(mq&&mq.matches);
 const ease=function(t){t=t<0?0:t>1?1:t;return .5-.5*Math.cos(Math.PI*t)};
 let introEl=document.getElementById('logoIntro'),introLiq=document.getElementById('introLiq');
 const lbLiq=document.getElementById('lbLiq'),cap=document.getElementById('photoLbCap'),lbGlow=lb?lb.querySelector('.lb-glow'):null;
 let seen=false;try{seen=localStorage.getItem('rd_logo_intro_v1')==='1'}catch(_){}
 const intro={on:false,phase:'',t0:0,raf:0,rm:0,pop:0};
 let lbState='closed',lbRaf=0,lbT0=0,lbFrom=1,lbE=0,lbExp=LBEXP,lbCon=LBCON,lastFocus=null,prevOverflow='';
 // tiny handshake with the robot companion: while gate.active is true the photo intro is still expanding/holding/contracting,
 // so the robot stays held back; as soon as the drop has fully landed back on the avatar (introDone) its boot callbacks run.
 const gate=window.RD_INTRO=window.RD_INTRO||{active:false,done:false,cbs:[]};
 function introDone(){gate.active=false;gate.done=true;const q=gate.cbs.splice(0);for(let i=0;i<q.length;i++){try{q[i]()}catch(_){}}}

 function avatarRect(){const r=btn.getBoundingClientRect(),w=r.width||32;return {cx:r.left+r.width/2,cy:r.top+r.height/2,s:w}}
 function quadRect(){ // the complete round photo (a circle), centred in the top-left quarter and sized to sit inside it
  const vw=innerWidth||document.documentElement.clientWidth,vh=innerHeight||document.documentElement.clientHeight,qw=vw/2,qh=vh/2;
  const s=Math.max(120,Math.min(qw*.92,qh*.92));
  return {cx:qw/2,cy:qh/2,s:s,qw:qw,qh:qh};
 }
 function viewRect(){return quadRect()} // manual viewer target = the same top-left quadrant, never fullscreen
 // e = 0 is the circular avatar, e = 1 is the target circle. Moves/scales the square layer (transform only, GPU friendly) and
 // makes the round cutout behave like a drop: the border-radius stays a circle (50%) but the four corner arcs drift
 // asymmetrically (between ~46% and ~54%, never squaring off) and the drop stretches slightly along its travel, then relaxes
 // into a perfect circle. Every wobble/stretch term is zero at e = 0 and e = 1, so both ends are true circles (no bounce).
 function paint(el,from,to,e){
  const cx=from.cx+(to.cx-from.cx)*e,cy=from.cy+(to.cy-from.cy)*e,s=from.s+(to.s-from.s)*e;
  const w=Math.sin(Math.PI*e)*(1-.4*e)*4.2; // organic drop wobble, percent of the box; 0 at both ends
  // opposite corners mirror each other, so opposing sides still sum to 100% and the browser never rescales the radii
  const ha=[50+w*.9,50-w*.9,50+w*.65,50-w*.65],va=[50-w*.55,50+w*.55,50-w*.7,50+w*.5];
  const pct=function(v){return v.toFixed(2)+'%'};
  const st=Math.sin(Math.PI*e)*(1-.35*e)*.055; // gentle stretch along the direction of travel, zero at both ends
  const ax=(to.cx-from.cx),ay=(to.cy-from.cy),ad=Math.hypot(ax,ay)||1,ux=Math.abs(ax)/ad,uy=Math.abs(ay)/ad;
  const sx=1+st*(ux+uy*.4),sy=1-st*(uy+ux*.4);
  el.style.transform='translate3d('+(cx-BASE/2).toFixed(2)+'px,'+(cy-BASE/2).toFixed(2)+'px,0) scale('+(s/BASE*sx).toFixed(5)+','+(s/BASE*sy).toFixed(5)+')';
  el.style.borderRadius=ha.map(pct).join(' ')+' / '+va.map(pct).join(' ');
  // constant-looking emerald ring (1.5px on the avatar, 2.5px when expanded) + a soft drop shadow that grows with the drop
  const k=BASE/s,ring=(1.5+e)*k,sh=(8+16*e)*k;
  el.style.boxShadow='0 0 0 '+ring.toFixed(2)+'px rgba(18,160,106,.6), 0 '+sh.toFixed(1)+'px '+(sh*2).toFixed(1)+'px '+(-sh*.8).toFixed(1)+'px rgba(12,42,34,'+(.4+.1*e).toFixed(2)+')';
 }
 function show(el){el.style.visibility='visible'}
 function hide(el){el.style.visibility='hidden'}

 // ---------- automatic intro ----------
 function endIntro(){
  if(!intro.on)return;
  cancelAnimationFrame(intro.raf);clearTimeout(intro.rm);clearTimeout(intro.pop);
  intro.on=false;intro.phase='';
  if(introLiq)hide(introLiq);
  // hand the exact avatar rectangle back to the real button in the same frame (no fade, no flicker)
  btn.style.transition='none';document.body.classList.remove('logo-intro-on');void btn.offsetWidth;btn.style.transition='';
  const el=introEl;introEl=null;
  if(el){el.classList.remove('on');el.classList.add('done');intro.rm=setTimeout(function(){if(el.parentNode)el.parentNode.removeChild(el)},700)}
  btn.classList.remove('logo-pop');void btn.offsetWidth;btn.classList.add('logo-pop');
  intro.pop=setTimeout(function(){btn.classList.remove('logo-pop')},700);
  introDone(); // the photo is fully contracted: release anything waiting on the intro (the robot's load-in)
 }
 function introFrame(now){
  if(!intro.on)return;
  if(intro.phase==='settle'){endIntro();return} // the previous frame was painted exactly on the avatar; swap to the real button now
  const from=avatarRect(),to=quadRect();
  if(intro.phase==='expand'){
   const raw=(now-intro.t0)/EXP;
   paint(introLiq,from,to,ease(raw));
   if(raw>=1){intro.phase='hold';intro.t0=now;introEl.dataset.phase='hold'}
  }else if(intro.phase==='hold'){
   paint(introLiq,from,to,1); // still: only re-laid-out if the viewport is resized
   if(now-intro.t0>=HOLD){intro.phase='contract';intro.t0=now;introEl.dataset.phase='contract'}
  }else{
   const raw=Math.min(1,(now-intro.t0)/CON);
   paint(introLiq,from,to,1-ease(raw)); // exact reverse of the expansion curve
   if(raw>=1){paint(introLiq,from,to,0);intro.phase='settle';introEl.dataset.phase='settle';intro.raf=requestAnimationFrame(introFrame);return} // show one frame exactly on the avatar before handing over
  }
  intro.raf=requestAnimationFrame(introFrame);
 }
 function startIntro(){
  if(!introEl||!introLiq){document.body.classList.remove('logo-intro-on');introDone();return}
  if(seen||calm||intro.on){
   if(introEl&&introEl.parentNode){introEl.parentNode.removeChild(introEl)}
   introEl=null;introLiq=null;introDone();return;
  }
  try{localStorage.setItem('rd_logo_intro_v1','1')}catch(_){}
  gate.active=true;gate.done=false;
  intro.on=true;intro.phase='expand';introEl.dataset.phase='expand';
  paint(introLiq,avatarRect(),quadRect(),0);show(introLiq); // frame 0 is pixel-identical to the avatar
  document.body.classList.add('logo-intro-on');
  void introEl.offsetWidth;introEl.classList.add('on');
  intro.t0=performance.now();
  intro.raf=requestAnimationFrame(introFrame);
 }

 // ---------- manual viewer (top-left quadrant only, never fullscreen) ----------
 function placeChrome(){ // caption under the photo, inside the top-left quadrant (the close X is the top-bar mark itself)
  const tg=viewRect();
  if(cap){const gap=Math.min(14,Math.max(5,(tg.qh-(tg.cy+tg.s/2))*.3));cap.style.left=tg.cx.toFixed(1)+'px';cap.style.top=(tg.cy+tg.s/2+gap).toFixed(1)+'px'}
 }
 function paintBg(e){if(lbGlow)lbGlow.style.opacity=Math.min(1,Math.max(0,e*1.6)).toFixed(3)} // soft light halo behind the drop: in by ~60% open, gone as it lands back on the avatar
 function lbFrame(now){
  if(lbState==='settling'){finishClose();return} // the photo was shown for one frame exactly on the avatar; hide the viewer now
  const from=avatarRect(),to=viewRect();
  if(lbState==='opening'){
   const raw=Math.min(1,(now-lbT0)/lbExp);lbE=ease(raw);
   paint(lbLiq,from,to,lbE);paintBg(lbE);
   if(raw>=1){paint(lbLiq,from,to,1);paintBg(1);lbState='open';lb.dataset.state='open';lb.classList.add('settled')} // rest on an exact circle
  }else if(lbState==='closing'){
   const raw=Math.min(1,(now-lbT0)/lbCon);lbE=lbFrom*(1-ease(raw)); // reverse of the opening curve, starting from where the photo is
   paint(lbLiq,from,to,lbE);paintBg(lbE);
   if(raw>=1){lbE=0;paint(lbLiq,from,to,0);paintBg(0);lbState='settling';lb.dataset.state='settling';lbRaf=requestAnimationFrame(lbFrame);return}
  }else return;
  lbRaf=requestAnimationFrame(lbFrame);
 }
 function openLb(){
  if(lbState!=='closed'||intro.on||!lb||lb.hidden===false)return;
  lastFocus=document.activeElement;
  btn.setAttribute('aria-expanded','true');
  btn.setAttribute('aria-label','Close photo');btn.classList.add('viewing');document.body.classList.add('logo-open'); // the top-bar mark becomes the close (X) control in place
  prevOverflow=document.body.style.overflow;document.body.style.overflow='hidden';
  lb.classList.remove('closing','settled');lb.hidden=false;placeChrome();
  void lb.offsetWidth;lb.classList.add('on');
  const from=avatarRect(),to=viewRect();
  lbFrom=1;
  if(calm){lbE=1;paint(lbLiq,from,to,1);paintBg(1);show(lbLiq);lbState='open';lb.dataset.state='open';lb.classList.add('settled');focusMark();return}
  lbE=0;paint(lbLiq,from,to,0);paintBg(0);show(lbLiq);
  lbState='opening';lb.dataset.state='opening';lbExp=LBEXP;lbT0=performance.now();
  cancelAnimationFrame(lbRaf);lbRaf=requestAnimationFrame(lbFrame);
  focusMark();
 }
 function focusMark(){try{btn.focus({preventScroll:true})}catch(_){}}
 function finishClose(){
  cancelAnimationFrame(lbRaf);
  lbState='closed';lb.dataset.state='closed';lbE=0;
  hide(lbLiq);paintBg(0);
  lb.classList.remove('on','settled','closing');lb.hidden=true;
  document.body.style.overflow=prevOverflow||'';
  btn.setAttribute('aria-expanded','false');
  btn.setAttribute('aria-label',"View Ravi Dhiman's photo");btn.classList.remove('viewing');document.body.classList.remove('logo-open'); // back to the portrait icon
  try{(lastFocus&&lastFocus.focus?lastFocus:btn).focus({preventScroll:true})}catch(_){try{btn.focus({preventScroll:true})}catch(__){}}
 }
 function closeLb(){
  if(lbState!=='open'&&lbState!=='opening')return; // already closing / closed: rapid clicks and double Esc are ignored
  lb.classList.remove('settled');lb.classList.add('closing'); // caption + close button fade out, the glow fades with the drop
  if(calm){finishClose();return}
  const from=lbState==='opening'?lbE:1;
  if(from<=0.002){finishClose();return}
  lbFrom=from;lbCon=Math.max(180,LBCON*from);lbT0=performance.now();
  lbState='closing';lb.dataset.state='closing';
  cancelAnimationFrame(lbRaf);lbRaf=requestAnimationFrame(lbFrame);
 }

 btn.addEventListener('click',function(e){
  if(intro.on){e.preventDefault();return} // intro running: ignore
  e.preventDefault();
  if(lbState==='open'){closeLb();return} // the mark is the cross while the photo is open: clicking it closes
  if(lbState!=='closed'||!lb.hidden)return; // opening / settling / closing: rapid clicks are ignored
  openLb();
 });
 lb.addEventListener('click',function(e){if(e.target===lb)closeLb()}); // clicking anywhere outside the photo closes; the photo itself does not
 document.addEventListener('keydown',function(e){
  if(!lb||lb.hidden||lbState==='closed')return;
  if(e.key==='Escape'){e.preventDefault();closeLb()}
  else if(e.key==='Tab'){e.preventDefault();focusMark()} // the only focusable control while open is the avatar/cross mark
 });
 window.addEventListener('resize',function(){
  if(lb&&!lb.hidden&&lbState!=='closed')placeChrome();
  if(lbState==='open'&&lbLiq)paint(lbLiq,avatarRect(),viewRect(),1);
  // intro and in-flight viewer frames read the live avatar/target rectangles every frame, so they re-flow by themselves
 });
 function onMq(){calm=!!(mq&&mq.matches);if(calm&&intro.on)endIntro()}
 if(mq){if(mq.addEventListener)mq.addEventListener('change',onMq);else if(mq.addListener)mq.addListener(onMq)}

 startIntro();
})();
"""

BOOTSTRAP = r"""
$('#yr').textContent=new Date().getFullYear();
$('#bWork').onclick=()=>{const t=document.getElementById('projects')?'projects':(S[0]&&S[0].id);t?go(t):scrollTo({top:innerHeight,behavior:reduce?'auto':'smooth'})};
function pageHeading(){const t=$('#pgTitle');if(!t||!PAGE)return;const s=S.find(x=>x.id===PAGE);t.textContent=PAGE==='connect'?'Connect':(s?s.title:'Page not found'); // subpage h1 is the page title; a screen-reader-only h2 keeps the item headings (h3) in a valid outline because the section header is hidden on subpages
 const st=PAGE==='connect'?'Ways to connect':(s?s.title+' details':'');let sub=document.getElementById('pgSub');if(!st){if(sub)sub.remove();return}if(!sub){sub=document.createElement('h2');sub.id='pgSub';sub.className='sr-only';t.insertAdjacentElement('afterend',sub)}sub.textContent=st}
applyContent(FALLBACK);
pageHeading();
fetch('/api/public/content',{headers:{accept:'application/json'}}).then(r=>r.ok?r.json():Promise.reject()).then(c=>{if(c&&Array.isArray(c.sections)&&c.sections.length){applyContent(c);pageHeading()}}).catch(()=>{});

"""

html = """<!DOCTYPE html>
<html lang="en">
<head>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#edf0ec">
<meta name="description" content="Ravi Dhiman is an AI/ML and full-stack developer who turns data into products. Explore his projects, skills and experience, or ask Kookie about his work.">
<title>Ravi Dhiman</title>
<meta name="google-site-verification" content="gKDB1_70Y07uSwvsef_PWADxzoKm-gnvc6zoq3l4dFs" />
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icons/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/assets/icons/favicon-16x16.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icons/android-chrome-192x192.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/icons/apple-touch-icon.png">
<link rel="preload" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..700&family=Instrument+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" as="style">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..700&family=Instrument+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
__CSS__
__PREVIEW_CSS__
</style>
</head>
<body>
__MARKUP__
<script>
__PREAMBLE__
__FALLBACK__
__IP_IX__
__RENDER__
__NAV__
__RAG__
__SETANS__
__MISC__
__AGENT__
__HOME__
__BENCH__
__LOGO__
__PREVIEW_JS__
__BOOT__
</script>
</body>
</html>
"""

html = (html.replace('__CSS__', CSS.strip())
            .replace('__MARKUP__', MARKUP.strip())
            .replace('__PREAMBLE__', preamble)
            .replace('__FALLBACK__', fallback)
            .replace('__IP_IX__', ip_ix)
            .replace('__RENDER__', render)
            .replace('__NAV__', navblock)
            .replace('__RAG__', rag_keep)
            .replace('__SETANS__', setans)
            .replace('__MISC__', misc)
            .replace('__AGENT__', AGENT_JS.strip())
            .replace('__HOME__', home)
            .replace('__BENCH__', BENCH_JS.strip())
            .replace('__LOGO__', LOGO_JS.strip())
            .replace('__BOOT__', BOOTSTRAP))

PREVIEW_CSS = (root / 'tools' / 'project_preview.css').read_text(encoding='utf-8').strip()
PREVIEW_JS = (root / 'tools' / 'project_preview.js').read_text(encoding='utf-8').strip()
PROJECT_META = (root / 'tools' / 'projects.json').read_text(encoding='utf-8').strip().replace('</', '<\\/')
html = (html.replace('__PREVIEW_CSS__', PREVIEW_CSS)
            .replace('__PREVIEW_JS__', PREVIEW_JS.replace('/*__PROJECT_META__*/[]', PROJECT_META)))

(root / 'index.html').write_text(html, encoding='utf-8')
print('wrote index.html', len(html), 'bytes')

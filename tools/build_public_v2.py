# Rebuilds index.html: drops the 3D Drive Mode, adds the service-agent chat UI, "field notebook" design.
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
render = render.replace(" $('#bDrive').firstChild.textContent=(H.cta||'Enter game mode to explore')+' ';\n", "")
render = render.replace(""" $('#dlinks').innerHTML='<div class="dg">Sections</div>'+(PAGE?it('/','home','Home'):'')+S.map(s=>it('/'+s.id,s.ic,s.title)).join('')+it('/connect','mail','Connect / Reach out')+'<div class="dg">Modes</div><button id="dDrive"><i>'+ico('bolt')+'</i><span>Game mode</span></button>'+(PAGE?'':'<button id="dTour"><i>'+ico('auto')+'</i><span>Guided tour</span></button>')+'<div class="dg">Owner</div><button id="bAdmin"><i>'+ico('briefcase')+'</i><span>Admin Login</span></button>';
 const dt=$('#dTour');if(dt)dt.onclick=()=>tour(true);$('#bAdmin').onclick=()=>{location.href='/admin/'}}""",
""" $('#dlinks').innerHTML='<div class="dg">Sections</div>'+(PAGE?it('/','home','Home'):'')+S.map(s=>it('/'+s.id,s.ic,s.title)).join('')+it('/connect','mail','Connect / Reach out')+'<div class="dg">Assistant</div><button id="dAgent"><i>'+ico('bolt')+'</i><span>Ask my service agent</span></button>'+(PAGE?'':'<button id="dTour"><i>'+ico('auto')+'</i><span>Guided tour</span></button>')+'<div class="dg">Owner</div><button id="bAdmin"><i>'+ico('briefcase')+'</i><span>Admin Login</span></button>';
 const dt=$('#dTour');if(dt)dt.onclick=()=>tour(true);const da=$('#dAgent');if(da)da.onclick=()=>{closeAll();openAgent()};$('#bAdmin').onclick=()=>{location.href='/admin/'}}""")
render = render.replace(" if(SET.site){if(!PAGE){document.title=SET.site.title;const m=document.querySelector('meta[name=description]');if(m)m.content=SET.site.description||''}",
" if(SET.site){const de=(SET.site.description||'').replace(/\\s*(Explore the portfolio or take the wheel in Drive Mode\\.?|Take the wheel[^.]*\\.?|or take the wheel\\.?)/gi,' ').replace(/\\s+/g,' ').trim();if(!PAGE){document.title=SET.site.title;const m=document.querySelector('meta[name=description]');if(m)m.content=de?de+' Ask my service agent anything about my work.':'Ravi Dhiman - AI/ML and full-stack developer.'}")
render = render.replace(" $('#soc').innerHTML=(SET.socials||[]).filter(x=>safeUrl(x.url)).map(x=>`<a href=\"${esc(x.url)}\" target=\"_blank\" rel=\"noopener\" aria-label=\"${esc(x.label)}\">${ico(x.icon)}</a>`).join('');",
" const ss=(SET.socials||[]).filter(x=>safeUrl(x.url)).map(x=>`<a href=\"${esc(x.url)}\" target=\"_blank\" rel=\"noopener\" aria-label=\"${esc(x.label)}\">${ico(x.icon)}</a>`).join('');$('#soc').innerHTML=ss;if($('#soc2'))$('#soc2').innerHTML=ss;")
render = render.replace("  $('#bDrive').firstChild.textContent=(H.cta||'Enter game mode to explore')+' ';\n", "")

# keep RAG helpers, drop the old askAI + preload + search-box IIFE
rag_keep = rag.split('let askId=0;')[0]
rag_keep = rag_keep.replace("// ---- RAG search: retrieve from portfolio content, then generate ----",
                            "// ---- Service agent: retrieval over the published portfolio ----")
rag_keep = rag_keep.rstrip()
rag_keep = rag_keep.replace("const SYN={", "const SYN={services:'projects skills experience contact hire',service:'projects skills experience contact hire',offer:'projects skills experience contact hire',")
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
NEW_LEAD = "AI/ML and full-stack developer turning data into products people enjoy using. Explore my work, or ask my agent anything."
NEW_DESC = "Ravi Dhiman - full-stack developer, data analyst and AI/ML enthusiast. Explore the portfolio or ask the service agent about his work."
fallback = (fallback
    .replace('"title":"Ravi Dhiman - Portfolio"', '"title":"Ravi Dhiman"')
    .replace('"description":"Ravi Dhiman \u2014 Full-stack developer, data analyst and AI/ML enthusiast. Explore the portfolio or take the wheel in Drive Mode."', '"description":"' + NEW_DESC + '"')
    .replace('"lead":"AI/ML and full-stack developer turning data into products people enjoy using. Scroll to explore, or take the wheel."', '"lead":"' + NEW_LEAD + '"')
    .replace('"cta":"Enter game mode to explore"', '"cta":"View my work"'))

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

# ---- new page ------------------------------------------------------------
CSS = r"""
:root{
  --paper:#edf0ec;--paper2:#e3e8e2;--card:#f7f9f6;
  --ink:#14201d;--ink2:#3c4a45;--mut:#56635d;--m:#3c4a45;
  --red:#b8371f;--red2:#9c2c17;--ok:#2a7a57;
  --line:rgba(20,32,29,.14);--line2:rgba(20,32,29,.3);
  --f-disp:"Bricolage Grotesque","Instrument Sans",system-ui,sans-serif;
  --f-body:"Instrument Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  --f-mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
  --ez:cubic-bezier(.2,.7,.2,1);
  color-scheme:light
}
*{box-sizing:border-box}
html{height:100%;scroll-padding-top:88px;overflow-x:hidden}
body{margin:0;min-height:100%;background:var(--paper);color:var(--ink);font:16px/1.62 var(--f-body);-webkit-font-smoothing:antialiased;overflow-x:clip}
::selection{background:rgba(184,55,31,.2)}
::-webkit-scrollbar{width:10px}::-webkit-scrollbar-track{background:var(--paper)}::-webkit-scrollbar-thumb{background:#c2cac3;border-radius:8px}::-webkit-scrollbar-thumb:hover{background:#a9b3ab}
h1,h2,h3,h4{font-family:var(--f-disp);font-weight:600;letter-spacing:-.02em;color:var(--ink)}
button{font:inherit;color:inherit;cursor:pointer}
a{color:inherit}
:focus-visible{outline:2px solid var(--red);outline-offset:3px;border-radius:4px}
.sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
.skip{position:fixed;left:16px;top:-60px;z-index:90;background:var(--ink);color:var(--card);padding:10px 16px;border-radius:8px;font-size:14px;text-decoration:none;transition:top .18s var(--ez)}
.skip:focus{top:12px}
#main:focus{outline:none}
#prog{position:fixed;top:0;left:0;height:3px;width:0;z-index:60;background:var(--red)}
/* ---------- nav ---------- */
nav{position:fixed;top:0;left:0;right:0;z-index:30;display:flex;align-items:center;gap:8px;
  padding:14px max(20px,calc(50vw - 580px));border-bottom:1px solid transparent;transition:background-color .25s var(--ez),border-color .25s var(--ez)}
nav.scrolled{background:rgba(237,240,236,.92);border-bottom-color:var(--line);backdrop-filter:blur(10px)}
.brand{display:inline-flex;align-items:center;gap:10px;text-decoration:none;font-family:var(--f-disp);font-weight:600;font-size:16px;letter-spacing:-.01em;color:var(--ink)}
.brand .mark{display:grid;place-items:center;width:32px;height:32px;border-radius:8px;font:600 11.5px/1 var(--f-mono);letter-spacing:0;
  color:var(--card);background:var(--ink)}
.brand .bn{white-space:nowrap}
.links{display:flex;gap:2px;margin-left:auto}
.links button{background:none;border:0;padding:10px 12px;border-radius:8px;font-size:14.5px;color:var(--ink2);transition:background-color .18s var(--ez),color .18s var(--ez)}
.links button:hover{color:var(--ink);background:rgba(20,32,29,.06)}
.ag-btn{display:inline-flex;align-items:center;gap:8px;margin-left:8px;min-height:40px;padding:0 14px;border-radius:10px;
  border:1px solid var(--ink);background:var(--ink);color:var(--card);font-size:14px;font-weight:600;white-space:nowrap;
  transition:background-color .18s var(--ez),border-color .18s var(--ez)}
.ag-btn:hover{background:#24332f;border-color:#24332f}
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
.drawer>button:first-child:hover{color:var(--ink);background:rgba(20,32,29,.06)}
.drawer .dg{font:500 12px/1 var(--f-mono);color:var(--mut);margin:20px 10px 6px}
.drawer #dlinks button,.drawer>button{text-align:left;background:none;border:0;min-height:44px;padding:10px;border-radius:8px;font-size:15px;color:var(--ink)}
.drawer #dlinks button:hover,.drawer>button:hover{background:rgba(20,32,29,.06)}
.drawer #dlinks button{display:flex;align-items:center;gap:10px;width:100%}
.drawer #dlinks button i{display:flex;width:18px;height:18px;color:var(--mut);flex:none}
.drawer #dlinks button i svg{width:18px;height:18px}
.drawer #dlinks button[aria-current=page]{background:rgba(20,32,29,.07);font-weight:600}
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
.btn:hover{border-color:var(--ink);background:rgba(20,32,29,.05)}
.btn.p{background:var(--ink);border-color:var(--ink);color:var(--card)}
.btn.p:hover{background:#24332f;border-color:#24332f}
.btn:active{transform:translateY(1px)}
.facts{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;margin:28px 0 0;font-size:14.5px;color:var(--ink2)}
.facts .open{display:inline-flex;align-items:center;gap:8px;color:var(--ink);font-weight:500}
.facts .open i{width:8px;height:8px;border-radius:50%;background:var(--ok);flex:none}
.facts .sep{width:1px;height:14px;background:var(--line2)}
.soc{display:flex;gap:8px;margin-top:24px}
.soc a{display:grid;place-items:center;width:40px;height:40px;border:1px solid var(--line);border-radius:10px;color:var(--ink2);
  transition:border-color .18s var(--ez),color .18s var(--ez),background-color .18s var(--ez)}
.soc a:hover{color:var(--ink);border-color:var(--ink);background:rgba(20,32,29,.04)}
.soc svg{width:18px;height:18px}
#exp{display:none}
/* hero specimen: a project notebook page */
.bench{position:relative;margin:0;min-width:0;background:var(--card);border:1px solid var(--line);border-radius:14px;
  padding:20px 24px 18px 46px;box-shadow:0 1px 0 rgba(20,32,29,.03),0 28px 48px -32px rgba(20,32,29,.4)}
.bench::before{content:"";position:absolute;left:26px;top:10px;bottom:10px;width:1px;background:rgba(184,55,31,.35)}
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
@media(max-width:900px){
 .hero{grid-template-columns:minmax(0,1fr);gap:40px;min-height:0;padding:104px 0 48px}
 .bench{max-width:560px}
}
@media(max-width:400px){
 .bench{padding:18px 16px 16px 38px}
 .bench::before{left:20px}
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
.tgl:hover{border-color:var(--ink);background:rgba(20,32,29,.04)}
.tgl .tk{position:relative;width:34px;height:20px;border-radius:5px;background:var(--paper2);border:1px solid var(--line2);transition:background-color .2s var(--ez),border-color .2s var(--ez);flex:none}
.tgl .tk i{position:absolute;top:2px;left:2px;width:14px;height:14px;border-radius:3px;background:var(--ink2);transition:transform .2s var(--ez),background-color .2s var(--ez)}
.tgl.on .tk{background:var(--ink);border-color:var(--ink)}
.tgl.on .tk i{transform:translateX(14px);background:var(--card)}
/* footer, dots, tour, toast */
footer{max-width:1160px;margin:0 auto;padding:28px 0 44px;border-top:1px solid var(--line);color:var(--mut);font-size:13.5px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 18px}
footer .soc{margin:0}
footer .soc a{width:36px;height:36px;border-radius:9px}
.lnk{background:none;border:0;color:var(--ink2);padding:10px 12px;border-radius:8px;font-size:14px}
.lnk:hover{color:var(--ink);background:rgba(20,32,29,.06)}
#dots{position:fixed;right:12px;top:50%;transform:translateY(-50%);z-index:19;display:flex;flex-direction:column;gap:2px}
#dots button{width:24px;height:24px;border:0;background:none;padding:0;position:relative;display:grid;place-items:center}
#dots button::before{content:"";width:6px;height:6px;border-radius:50%;border:1.5px solid var(--mut);background:transparent;transition:background-color .2s var(--ez),border-color .2s var(--ez),transform .2s var(--ez)}
#dots button.on::before{background:var(--red);border-color:var(--red);transform:scale(1.25)}
#dots button:hover::before{border-color:var(--ink)}
#dots button::after{content:attr(data-t);position:absolute;right:28px;top:50%;transform:translateY(-50%);font:500 12px/1.2 var(--f-body);color:var(--card);background:var(--ink);padding:5px 8px;border-radius:6px;opacity:0;pointer-events:none;transition:opacity .18s var(--ez);white-space:nowrap}
#dots button:hover::after,#dots button:focus-visible::after{opacity:1}
@media(max-width:1240px){#dots{display:none}}
#tour{position:fixed;right:16px;bottom:16px;z-index:15;min-height:40px;border-radius:10px;border:1px solid var(--line2);background:var(--card);padding:0 14px;font-size:13.5px;color:var(--ink2);transition:border-color .18s var(--ez),color .18s var(--ez),background-color .18s var(--ez)}
#tour:hover{color:var(--ink);border-color:var(--ink)}
#tour[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:var(--card)}
@media(max-width:700px){#tour{display:none}}
#toast{position:fixed;left:50%;bottom:84px;transform:translate(-50%,12px);background:var(--ink);color:var(--card);padding:10px 16px;border-radius:8px;font-size:14px;opacity:0;transition:opacity .2s var(--ez),transform .2s var(--ez);z-index:80;pointer-events:none;max-width:calc(100vw - 32px);text-align:center}
#toast.on{opacity:1;transform:translate(-50%,0)}
/* modal */
.ov{position:fixed;inset:0;z-index:45;background:rgba(20,32,29,.42);display:none;padding:96px 16px 16px;overflow-y:auto}
.ov.on{display:block}
.box{max-width:480px;margin:0 auto;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:24px;box-shadow:0 24px 48px -24px rgba(20,32,29,.4)}
.box h3{font-size:1.2rem;margin:0 0 8px}
.box p{margin:0 0 16px;color:var(--ink2);font-size:.95rem}
.box input{width:100%;padding:11px 12px;border-radius:8px;border:1px solid var(--line2);background:var(--paper);color:var(--ink);font-size:16px}
/* section pages */
body.pg .hero,body.pg #dots,body.pg #tour,body.pg footer .lnk{display:none!important}
body.pg #secs section{padding-top:16px;border-top:0}
body.pg #secs .sh,body.pg .nf h2{display:none}
#pagebar{display:flex;flex-wrap:wrap;align-items:center;gap:16px;max-width:1160px;margin:0 auto;padding:96px 0 8px;position:relative;z-index:2}
#pagebar[hidden]{display:none}
#pagebar .pgh{font-size:clamp(1.8rem,4vw,2.5rem);line-height:1.12;margin:0;letter-spacing:-.025em}
#pagebar .pb{display:inline-flex;align-items:center;gap:4px;min-height:40px;padding:0 12px 0 8px;border-radius:9px;border:1px solid var(--line2);background:transparent;color:var(--ink);font-size:14px;font-weight:550;text-decoration:none;transition:border-color .18s var(--ez),background-color .18s var(--ez)}
#pagebar .pb:hover{border-color:var(--ink);background:rgba(20,32,29,.04)}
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
.cf .go{justify-self:start;min-height:48px;padding:0 22px;border-radius:10px;border:0;background:var(--ink);color:var(--card);font-weight:600;font-size:15px;transition:background-color .18s var(--ez)}
.cf .go:hover:not(:disabled){background:#24332f}
.cf .go:disabled{opacity:.55;cursor:wait}
.cf .fm{min-height:1.2em;font-size:13.5px;color:var(--red2);margin:0}
.cor{display:flex;align-items:center;gap:14px;color:var(--mut);font:500 12.5px/1 var(--f-mono);margin:20px 0}
.cor::before,.cor::after{content:"";flex:1;height:1px;background:var(--line)}
.wa{display:flex;align-items:center;justify-content:center;gap:10px;min-height:48px;padding:0 20px;border-radius:10px;border:1px solid var(--line2);background:transparent;color:var(--ink);font-weight:550;font-size:15px;text-decoration:none;transition:border-color .18s var(--ez),background-color .18s var(--ez)}
.wa:hover{border-color:var(--ink);background:rgba(20,32,29,.04)}
.wa svg{width:20px;height:20px}
.cdone{padding:28px 24px;text-align:center;border:1px solid var(--line);border-radius:14px;background:var(--card)}
.cdone svg{width:36px;height:36px;color:var(--ok);margin-bottom:8px}
.cdone h3{margin:0 0 6px;font-size:1.2rem}
.cdone p{margin:0;color:var(--ink2)}
.nf{max-width:640px;margin:0 auto;padding:40px 0;text-align:center;color:var(--ink2)}
/* ---------- service agent ---------- */
.ag-fab{position:fixed;right:16px;bottom:max(16px,env(safe-area-inset-bottom));z-index:24;display:none;align-items:center;gap:8px;min-height:48px;padding:0 18px;border-radius:12px;border:0;
  background:var(--ink);color:var(--card);font-weight:600;font-size:14.5px;box-shadow:0 12px 24px -12px rgba(20,32,29,.55);transition:background-color .18s var(--ez)}
.ag-fab:hover{background:#24332f}
.ag-fab svg{width:18px;height:18px}
@media(max-width:700px){.ag-fab{display:inline-flex}}
.ag{position:fixed;inset:0;z-index:70;display:none;justify-content:flex-end;align-items:flex-end;padding:20px;
  background:rgba(20,32,29,.38);backdrop-filter:blur(2px)}
.ag.on{display:flex}
.ag-card{width:min(420px,100%);height:min(620px,calc(100svh - 40px));display:flex;flex-direction:column;
  background:var(--card);border:1px solid var(--line2);border-radius:16px;box-shadow:0 28px 56px -24px rgba(20,32,29,.5);overflow:hidden;animation:agIn .22s var(--ez) both}
@keyframes agIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.ag-h{display:flex;align-items:center;gap:12px;padding:14px 16px;border-bottom:1px solid var(--line)}
.ag-av{width:36px;height:36px;border-radius:10px;display:grid;place-items:center;flex:none;background:var(--ink);color:var(--card)}
.ag-av svg{width:19px;height:19px}
.ag-h .tt{font-family:var(--f-disp);font-weight:600;font-size:15px;line-height:1.25}
.ag-h .st2{font-size:12.5px;line-height:1.35;color:var(--mut);margin-top:1px}
.ag-x{margin-left:auto;display:grid;place-items:center;width:40px;height:40px;flex:none;background:none;border:0;color:var(--ink2);font-size:17px;line-height:1;border-radius:9px;transition:background-color .18s var(--ez),color .18s var(--ez)}
.ag-x:hover{color:var(--ink);background:rgba(20,32,29,.07)}
.ag-log{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:10px;scrollbar-width:thin}
.ag-m{max-width:88%;padding:10px 13px;border-radius:12px;font-size:14px;line-height:1.55;white-space:pre-line;overflow-wrap:anywhere}
.ag-m.bot{align-self:flex-start;background:var(--paper);border:1px solid var(--line);border-bottom-left-radius:4px;color:var(--ink)}
.ag-m.me{align-self:flex-end;background:var(--ink);border-bottom-right-radius:4px;color:var(--card)}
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
.ag-form button{display:grid;place-items:center;width:44px;height:44px;flex:none;border-radius:10px;border:0;background:var(--ink);color:var(--card);transition:background-color .18s var(--ez)}
.ag-form button:hover:not(:disabled){background:#24332f}
.ag-form button:disabled{opacity:.5;cursor:wait}
.ag-form svg{width:18px;height:18px}
.ag-foot{margin:0;padding:0 16px 14px;font-size:12px;line-height:1.5;color:var(--mut);text-align:center}
.ag-foot a{color:var(--ink);text-decoration:underline;text-decoration-color:var(--red);text-underline-offset:3px}
@media(max-width:620px){
 .ag{padding:0;align-items:flex-end}
 .ag-card{width:100%;height:88svh;max-height:88svh;border-radius:16px 16px 0 0;border-left:0;border-right:0;border-bottom:0}
}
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
 <a class="brand" href="/" aria-label="Ravi Dhiman, home"><span class="mark" aria-hidden="true">RD</span><span class="bn">Ravi Dhiman</span></a>
 <div class="links">
  <button data-go="home" type="button">Home</button><button data-go="projects" type="button">Work</button><button data-go="contact" type="button">Contact</button><button data-go="about" type="button">About</button>
 </div>
 <button class="ag-btn" data-agent type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-8 8H7l-4 3v-6.5A8 8 0 0 1 11 4h2a8 8 0 0 1 8 8Z"/></svg>Ask my agent</button>
 <button class="ham" id="bHam" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="drawer">&#9776;</button>
</nav>
<aside class="drawer" id="drawer" role="dialog" aria-modal="true" aria-label="Menu"><button id="xHam" type="button">&#10005; Close</button><div id="dlinks"></div></aside>

<main id="main" tabindex="-1">
 <header class="hero" id="home">
  <div class="h-copy">
   <h1>Ravi Dhiman</h1>
   <p class="role">I build <span id="ty"></span></p>
   <p class="lead">AI/ML and full-stack developer turning data into products people enjoy using. Explore my work, or ask my agent anything.</p>
   <div class="cta">
    <button class="btn p" id="bWork" type="button">View my work</button>
    <button class="btn" data-agent type="button">Ask my service agent</button>
   </div>
   <p class="facts">
    <span class="open"><i aria-hidden="true"></i>Open to opportunities</span>
    <span class="sep" aria-hidden="true"></span>
    <span>AI/ML</span><span>Full-stack</span><span>Data analytics</span>
   </p>
   <div class="soc" id="soc"></div>
   <div id="exp" hidden></div>
  </div>
  <figure class="bench" aria-labelledby="benchCap">
   <div class="bench-top"><span>Project notebook</span><span class="no">01 / 05</span></div>
   <div class="bench-h" id="benchTitle">Remote Job Market Pipeline</div>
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
   <figcaption id="benchCap">Illustrative sample data from the Remote Job Market Pipeline project.</figcaption>
  </figure>
 </header>
 <div id="pagebar" hidden><button class="pb" id="pbBack" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg>Back</button><h1 class="pgh" id="pgTitle"></h1></div>
 <div id="secs"></div>
 <footer><span>&copy; <span id="yr">2026</span> Ravi Dhiman</span><div class="soc" id="soc2"></div><button class="lnk" data-go="home" type="button">Back to top</button></footer>
</main>
<div id="dots" role="navigation" aria-label="Sections"></div><div id="toast" role="status" aria-live="polite"></div>
<button id="tour" type="button" aria-pressed="false">Guided tour</button>
<button class="ag-fab" data-agent type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-8 8H7l-4 3v-6.5A8 8 0 0 1 11 4h2a8 8 0 0 1 8 8Z"/></svg>Ask agent</button>

<div class="ov" id="modal" role="dialog" aria-modal="true" aria-label="Admin login"><div class="box"><h3>Admin login</h3><p>The admin dashboard needs the backend and its API. It is not connected in this preview, so no login is possible here.</p><button class="btn p" id="xModal" type="button">OK</button></div></div>

<div class="ag" id="agent" aria-hidden="true">
 <div class="ag-card" role="dialog" aria-modal="true" aria-label="Ravi's service agent">
  <header class="ag-h">
   <span class="ag-av" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v3M8 9h8a3 3 0 0 1 3 3v5a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3v-5a3 3 0 0 1 3-3Z"/><path d="M9.5 13.5h.01M14.5 13.5h.01M10 18h4"/></svg></span>
   <div><div class="tt">Service agent</div><div class="st2">Answers from the published portfolio</div></div>
   <button class="ag-x" id="agX" type="button" aria-label="Close agent">&#10005;</button>
  </header>
  <div class="ag-log" id="agLog" role="log" aria-live="polite" aria-label="Conversation"></div>
  <div class="ag-sug" id="agSug" role="group" aria-label="Suggested questions"></div>
  <form class="ag-form" id="agForm">
   <label class="sr-only" for="agQ">Your question</label>
   <input id="agQ" type="text" placeholder="Ask about skills, projects, hiring" autocomplete="off" maxlength="400">
   <button type="submit" id="agSend" aria-label="Send question"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/></svg></button>
  </form>
  <p class="ag-foot">Answers come from the published portfolio. <a href="/connect">Talk to Ravi directly</a></p>
 </div>
</div>

"""

AGENT_JS = r"""
// ---- Service agent chat ----
const AG={asked:0,busy:0};
const agLog=$('#agLog'),agSug=$('#agSug'),agForm=$('#agForm'),agQ=$('#agQ'),AGENT=$('#agent'),agSend=$('#agSend'),agCard=AGENT.querySelector('.ag-card');
let AG_OPENER=null;
const AG_PROMPTS=['What services do you offer?','Show me your best projects','What is your tech stack?','How can I hire you?','Tell me about your experience'];
function agAppend(role,text){const d=document.createElement('div');d.className='ag-m '+role;d.textContent=text==null?'':text;agLog.appendChild(d);agLog.scrollTop=agLog.scrollHeight;return d}
function agBot(text){const d=document.createElement('div');d.className='ag-m bot';setAns(d,text);agLog.appendChild(d);agLog.scrollTop=agLog.scrollHeight;return d}
function agChips(ids){const uniq=[...new Set(ids)].filter(Boolean);agSug.innerHTML=uniq.length?uniq.map(id=>{const s=S.find(x=>x.id===id);return s?`<button type="button" data-go="${esc(id)}">${esc(s.title)}</button>`:''}).join(''):''}
function agPrompts(){agSug.innerHTML=AG_PROMPTS.map(p=>`<button type="button" data-q="${esc(p)}">${esc(p)}</button>`).join('')}
function agFocusables(){return [...agCard.querySelectorAll('button,input,a[href],[tabindex]:not([tabindex="-1"])')].filter(e=>!e.disabled&&e.offsetParent!==null)}
function openAgent(){
 if(!AGENT||AGENT.classList.contains('on'))return;
 AG_OPENER=document.activeElement;
 AGENT.classList.add('on');AGENT.setAttribute('aria-hidden','false');
 if(!AG.asked){AG.asked=1;
  agBot("Hi, I'm Ravi's service agent. I can answer questions about his services, projects, skills, experience and how to get in touch. What would you like to know?");
  agPrompts();
 }
 setTimeout(()=>agQ.focus(),60);
}
function closeAgent(){
 if(!AGENT||!AGENT.classList.contains('on'))return;
 AGENT.classList.remove('on');AGENT.setAttribute('aria-hidden','true');
 const op=AG_OPENER;AG_OPENER=null;
 if(op&&document.contains(op)){try{op.focus({preventScroll:true})}catch(_){op.focus()}}
}
AGENT.addEventListener('keydown',e=>{
 if(e.key!=='Tab')return;
 const f=agFocusables();if(!f.length)return;
 const i=f.indexOf(document.activeElement);
 if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus()}
 else if(!e.shiftKey&&(i===-1||i===f.length-1)){e.preventDefault();f[0].focus()}
});
function setBusy(b){AG.busy=b;agSend.disabled=b;agQ.disabled=b;agForm.setAttribute('aria-busy',b?'true':'false')}
async function agAsk(q){
 if(!q||AG.busy)return;
 agAppend('me',q);agSug.innerHTML='';setBusy(1);
 const think=document.createElement('div');think.className='ag-m bot pulse';think.textContent='Checking the portfolio';agLog.appendChild(think);agLog.scrollTop=agLog.scrollHeight;
 const hits=retrieve(q),local=()=>compose(q,hits)||"I couldn't find that in the portfolio yet. Try asking about skills, projects, experience, education or how to get in touch.";
 let answer=null,ids=[];
 try{const ac=new AbortController(),tm=setTimeout(()=>ac.abort(),20000);
  const r=await fetch('/api/assistant/query',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({q}),signal:ac.signal,credentials:'omit',cache:'no-store'});clearTimeout(tm);
  if(r.ok){const j=await r.json();
   if(typeof j.answer==='string'&&(j.mode==='ai'||j.mode==='refused'||(!hits.length&&j.mode!=='search'))){answer=j.answer;ids=(j.sources||[]).map(x=>x.section)}
  }
 }catch(e){}
 think.remove();
 agBot(answer||local());
 agChips(ids.length?ids:hits.map(x=>x.id).slice(0,3));
 setBusy(0);agQ.focus();
}
agForm.addEventListener('submit',e=>{e.preventDefault();const q=agQ.value.trim();if(!q)return;agQ.value='';agAsk(q)});
agSug.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.q){agSug.innerHTML='';agQ.value='';agAsk(b.dataset.q);return}const id=b.dataset.go;if(!id)return;closeAll();go(id)});
agCard.addEventListener('click',e=>{const a=e.target.closest('a[href^="/"]');if(a&&a.getAttribute('href')==='/connect'){closeAll()}});
$('#agX').onclick=closeAgent;
AGENT.addEventListener('click',e=>{if(e.target===AGENT)closeAgent()});
document.addEventListener('click',e=>{const a=e.target.closest('[data-agent]');if(a){e.preventDefault();openAgent()}});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&AGENT.classList.contains('on')&&!$('#drawer').classList.contains('on'))closeAgent()});

"""

BOOTSTRAP = r"""
$('#yr').textContent=new Date().getFullYear();
$('#bWork').onclick=()=>{const t=document.getElementById('projects')?'projects':(S[0]&&S[0].id);t?go(t):scrollTo({top:innerHeight,behavior:reduce?'auto':'smooth'})};
function pageHeading(){const t=$('#pgTitle');if(!t||!PAGE)return;const s=S.find(x=>x.id===PAGE);t.textContent=PAGE==='connect'?'Connect':(s?s.title:'Page not found')}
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
<meta name="description" content="Ravi Dhiman is an AI/ML and full-stack developer who turns data into products. Explore his projects, skills and experience, or ask the service agent about his work.">
<title>Ravi Dhiman</title>
<meta name="google-site-verification" content="gKDB1_70Y07uSwvsef_PWADxzoKm-gnvc6zoq3l4dFs" />
<link rel="icon" type="image/png" href="/assets/icons/android-chrome-192x192.png">
<link rel="preload" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..700&family=Instrument+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" as="style">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..700&family=Instrument+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
__CSS__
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
            .replace('__BOOT__', BOOTSTRAP))

(root / 'index.html').write_text(html, encoding='utf-8')
print('wrote index.html', len(html), 'bytes')

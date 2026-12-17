# Rebuilds index.html: drops the 3D Drive Mode, adds the service-agent chat UI, new design.
# Run from the repo root: python tools/build_public_v2.py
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
"function closeAll(){$('#drawer').classList.remove('on');$('#bHam').setAttribute('aria-expanded','false');$('#modal').classList.remove('on');closeAgent();}")

# ---- new page ------------------------------------------------------------
CSS = r"""
:root{
  --bg:#07080d;--bg2:#0a0c13;--panel:#10131b;--panel2:#151925;
  --t:#eef1f7;--m:#98a1b6;--m2:#6d758a;
  --cy:#22d3ee;--vi:#8b5cf6;--mg:#f472b6;--ok:#34d399;
  --line:rgba(255,255,255,.085);--line2:rgba(255,255,255,.16);
  --font:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  --disp:"Sora","Inter",system-ui,sans-serif;
  --mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
  --r:18px;--sh:0 24px 60px rgba(0,0,0,.45);
  color-scheme:dark
}
*{box-sizing:border-box}
html{height:100%;scroll-padding-top:88px;overflow-x:hidden}
body{margin:0;min-height:100%;background:var(--bg);color:var(--t);font:16px/1.65 var(--font);-webkit-font-smoothing:antialiased;overflow-x:clip}
::selection{background:rgba(34,211,238,.28)}
::-webkit-scrollbar{width:10px}::-webkit-scrollbar-track{background:var(--bg)}::-webkit-scrollbar-thumb{background:#232838;border-radius:8px}::-webkit-scrollbar-thumb:hover{background:#33405c}
h1,h2,h3,h4{font-family:var(--disp);font-weight:650;letter-spacing:-.02em}
button{font:inherit;color:inherit;cursor:pointer}
a{color:inherit}
:focus-visible{outline:2px solid var(--cy);outline-offset:3px;border-radius:6px}
#prog{position:fixed;top:0;left:0;height:2px;width:0;z-index:60;background:linear-gradient(90deg,var(--cy),var(--vi),var(--mg))}
#glow{position:fixed;inset:0;z-index:-1;pointer-events:none;transition:opacity .5s linear;
  background:
   radial-gradient(900px 500px at 78% -10%,rgba(139,92,246,.20),transparent 65%),
   radial-gradient(800px 480px at 8% 12%,rgba(34,211,238,.13),transparent 60%),
   radial-gradient(700px 600px at 50% 105%,rgba(244,114,182,.08),transparent 60%),
   linear-gradient(180deg,#07080d 0%,#07080d 40%,#080a11 100%)}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:.35;
  background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);
  background-size:72px 72px;mask-image:radial-gradient(ellipse 80% 60% at 50% 0%,#000 30%,transparent 75%)}
/* ---------- nav ---------- */
nav{position:fixed;top:0;left:0;right:0;z-index:30;display:flex;align-items:center;gap:10px;
  padding:12px max(18px,calc(50vw - 560px));border-bottom:1px solid transparent;transition:background .3s,border-color .3s,backdrop-filter .3s}
nav.scrolled{background:rgba(7,8,13,.72);border-bottom-color:var(--line);backdrop-filter:blur(16px) saturate(1.3)}
.brand{display:inline-flex;align-items:center;gap:10px;text-decoration:none;font-family:var(--disp);font-weight:650;letter-spacing:-.01em}
.brand .mark{display:grid;place-items:center;width:34px;height:34px;border-radius:10px;font:700 13px/1 var(--mono);
  color:#04121a;background:linear-gradient(135deg,var(--cy),#67e8f9);box-shadow:0 6px 18px rgba(34,211,238,.25)}
.brand .bn{font-size:15px}
.links{display:flex;gap:2px;margin-left:auto}
.links button{background:none;border:0;padding:9px 13px;border-radius:99px;font-size:14px;color:var(--m);transition:.2s}
.links button:hover{color:var(--t);background:rgba(255,255,255,.06)}
.ag-btn{display:inline-flex;align-items:center;gap:8px;margin-left:8px;padding:9px 15px;border-radius:99px;
  border:1px solid rgba(34,211,238,.35);background:rgba(34,211,238,.10);color:#a5f3fc;font-size:13.5px;font-weight:600;transition:.2s}
.ag-btn:hover{background:rgba(34,211,238,.18);border-color:rgba(34,211,238,.6)}
.ag-btn .dot{width:7px;height:7px;border-radius:50%;background:var(--ok);box-shadow:0 0 0 3px rgba(52,211,153,.18)}
.ham{display:none;background:none;border:1px solid var(--line2);border-radius:11px;padding:7px 12px;font-size:17px;line-height:1}
@media(max-width:820px){.links{display:none}.ham{display:inline-block}.ag-btn{margin-left:auto}}
@media(max-width:400px){.ag-btn{padding:8px 11px;font-size:12.5px}}
@media(max-width:480px){.brand .bn{display:none}nav{padding-left:14px;padding-right:14px}}
/* ---------- drawer ---------- */
.drawer{position:fixed;top:0;right:0;bottom:0;width:min(320px,88vw);z-index:50;background:#0b0e16;
  border-left:1px solid var(--line);padding:18px 14px;transform:translateX(102%);visibility:hidden;
  transition:transform .28s cubic-bezier(.2,.8,.2,1),visibility 0s .28s;display:flex;flex-direction:column;gap:2px;overflow-y:auto}
.drawer.on{transform:none;visibility:visible;transition-delay:0s}
.drawer>button:first-child{background:none;border:0;color:var(--m);text-align:right;padding:8px}
.drawer button{text-align:left;background:none;border:0;padding:11px 12px;border-radius:10px;font-size:14.5px}
.drawer button:hover{background:rgba(255,255,255,.06);color:var(--cy)}
.drawer .dg{font:500 10px/1 var(--mono);letter-spacing:.22em;text-transform:uppercase;color:var(--m2);margin:18px 8px 8px}
.drawer #dlinks button{display:flex;align-items:center;gap:12px;width:100%}
.drawer #dlinks button i{display:flex;width:18px;height:18px;color:var(--cy);flex:none}
.drawer #dlinks button i svg{width:18px;height:18px}
.drawer button[aria-current=page]{color:var(--cy);background:rgba(34,211,238,.08)}
/* ---------- main / hero ---------- */
main{padding:0 max(18px,calc(50vw - 560px))}
.hero{position:relative;min-height:100svh;display:flex;flex-direction:column;justify-content:center;
  padding:120px 0 70px;max-width:1080px;margin:0 auto}
.hero canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;opacity:.55}
.hero .spot{position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(520px circle at var(--mx,72%) var(--my,28%),rgba(139,92,246,.16),transparent 62%)}
.hero>*:not(canvas):not(.spot){position:relative;z-index:1}
.tag{display:inline-flex;align-items:center;gap:9px;font:500 11.5px/1 var(--mono);letter-spacing:.2em;text-transform:uppercase;color:#a5f3fc}
.tag::before{content:"";width:22px;height:1px;background:linear-gradient(90deg,var(--cy),transparent)}
h1{font-size:clamp(2.9rem,8.4vw,6.2rem);line-height:1.02;margin:.24em 0 .18em;letter-spacing:-.04em;
  background:linear-gradient(96deg,#fff 12%,#dbeafe 42%,var(--cy) 68%,var(--vi) 96%);
  -webkit-background-clip:text;background-clip:text;color:transparent}
.role{font-family:var(--disp);font-size:clamp(1.12rem,3.2vw,1.62rem);color:#c9d2e6;margin:0 0 14px;font-weight:500}
#ty{color:var(--cy)}
.cur{color:var(--cy);font-style:normal;animation:bl 1s steps(1) infinite}
@keyframes bl{50%{opacity:0}}
.lead{max-width:600px;color:var(--m);font-size:clamp(1rem,2vw,1.1rem);margin:0}
.cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:30px}
.btn{display:inline-flex;align-items:center;gap:9px;padding:12px 21px;border-radius:12px;border:1px solid var(--line2);
  background:rgba(255,255,255,.04);color:var(--t);font-weight:550;font-size:14.5px;text-decoration:none;transition:.22s}
.btn:hover{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.28);transform:translateY(-1px)}
.btn.p{background:linear-gradient(135deg,#22d3ee,#0ea5b7);border-color:transparent;color:#03151a;box-shadow:0 12px 30px rgba(34,211,238,.22)}
.btn.p:hover{box-shadow:0 16px 36px rgba(34,211,238,.3);background:linear-gradient(135deg,#38dcf2,#0ea5b7)}
.btn .ar{transition:transform .22s}.btn:hover .ar{transform:translateX(3px)}
.facts{display:flex;flex-wrap:wrap;gap:8px;margin-top:34px}
.fact{display:inline-flex;align-items:center;gap:7px;padding:6px 12px;border:1px solid var(--line);border-radius:99px;
  color:var(--m);font:500 11.5px/1 var(--mono);letter-spacing:.04em;background:rgba(255,255,255,.025)}
.fact b{color:var(--t);font-weight:600}
.fact .bd{width:6px;height:6px;border-radius:50%;background:var(--ok)}
.soc{display:flex;gap:14px;margin-top:26px}
.soc a{display:grid;place-items:center;width:40px;height:40px;border:1px solid var(--line);border-radius:12px;color:var(--m);transition:.22s}
.soc a:hover{color:var(--cy);border-color:rgba(34,211,238,.45);background:rgba(34,211,238,.07);transform:translateY(-2px)}
.soc svg{width:18px;height:18px}
.explore{display:flex;flex-wrap:wrap;gap:6px;margin-top:30px}
.explore button{display:inline-flex;align-items:center;gap:7px;background:none;border:0;color:var(--m2);font-size:13px;padding:6px 8px;border-radius:8px;transition:.2s}
.explore button:hover{color:var(--t);background:rgba(255,255,255,.05)}
.explore svg{width:15px;height:15px}
.scrollcue{margin-top:44px;color:var(--m2);font:500 10px/1 var(--mono);letter-spacing:.32em;text-transform:uppercase}
.scrollcue::after{content:"";display:block;width:1px;height:36px;margin:10px 0 0 12px;background:linear-gradient(var(--cy),transparent);animation:scl 1.9s infinite}
@keyframes scl{0%{transform:scaleY(0);transform-origin:top}50%{transform:scaleY(1);transform-origin:top}51%{transform-origin:bottom}100%{transform:scaleY(0);transform-origin:bottom}}
@keyframes up{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
.hero>*:not(canvas):not(.spot){animation:up .8s cubic-bezier(.2,.7,.2,1) both}
.hero .tag{animation-delay:.05s}.hero h1{animation-delay:.12s}.hero .role{animation-delay:.2s}
.hero .lead{animation-delay:.28s}.hero .cta{animation-delay:.36s}.hero .facts{animation-delay:.42s}
.hero .soc{animation-delay:.48s}.hero .explore{animation-delay:.54s}.hero .scrollcue{animation-delay:.6s}
/* ---------- sections ---------- */
#secs section{position:relative;max-width:1080px;margin:0 auto;padding:112px 0 28px;scroll-margin-top:80px}
.ghost{position:absolute;top:26px;right:0;font-family:var(--disp);font-size:clamp(4rem,13vw,9rem);font-weight:800;
  letter-spacing:-.05em;line-height:1;color:transparent;-webkit-text-stroke:1px rgba(255,255,255,.055);pointer-events:none;user-select:none;white-space:nowrap}
.sh{position:relative;z-index:1;display:flex;align-items:center;gap:16px;margin-bottom:52px}
.sh svg{width:38px;height:38px;flex:none;color:var(--c);filter:drop-shadow(0 0 14px color-mix(in srgb,var(--c) 40%,transparent))}
.sh h2{font-size:clamp(1.9rem,4.4vw,2.7rem);line-height:1.08;margin:0;letter-spacing:-.03em}
.sh .st{margin:6px 0 0;color:var(--m2);font:500 10.5px/1.2 var(--mono);letter-spacing:.2em;text-transform:uppercase}
.sh::after{content:"";position:absolute;left:54px;bottom:-20px;height:1px;width:0;background:linear-gradient(90deg,var(--c),transparent);transition:width 1.1s .2s}
.sh.in::after{width:min(300px,55%)}
.hd{opacity:0}.hd.in{animation:hdIn .8s cubic-bezier(.2,.8,.2,1) both}
@keyframes hdIn{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
.list{position:relative;z-index:1}
.row{position:relative;display:grid;grid-template-columns:auto 1fr;gap:22px;align-items:start;padding:0 0 34px;border-radius:14px;color:inherit;text-decoration:none}
.row::before{content:"";position:absolute;inset:-12px -14px;border-radius:14px;opacity:0;transition:opacity .3s;pointer-events:none;
  background:radial-gradient(300px circle at var(--mx,50%) var(--my,50%),color-mix(in srgb,var(--c) 12%,transparent),transparent 70%)}
.row:hover::before{opacity:1}
.row.acc,a.row{cursor:pointer}
.ic{width:44px;height:44px;display:block;color:var(--c);flex:none}
.ic svg{width:100%;height:100%;display:block;opacity:.95}
.row:hover .ic{filter:drop-shadow(0 0 10px color-mix(in srgb,var(--c) 45%,transparent))}
.num{font-family:var(--mono);font-size:.82rem;color:var(--c);opacity:.8;padding-top:6px;letter-spacing:.05em}
.row h3{margin:0 0 6px;font-size:1.12rem;font-weight:600;letter-spacing:-.01em;transition:color .25s}
.row:hover h3{color:var(--c)}
.row p{margin:0;color:var(--m);font-size:.98rem;max-width:620px}
.more{display:grid;grid-template-rows:0fr;transition:grid-template-rows .4s}
.more p{overflow:hidden;min-height:0;margin:0;color:#c6cee0;opacity:.9;font-size:.94rem}
.acc.open .more{grid-template-rows:1fr}.acc.open .more p{margin-top:10px}
.pl{position:absolute;right:0;top:14px;width:20px;height:20px}
.pl::before,.pl::after{content:"";position:absolute;left:50%;top:50%;width:12px;height:1.5px;margin:-.75px 0 0 -6px;background:var(--m);transition:.3s}
.pl::after{transform:rotate(90deg)}.acc.open .pl::after{transform:rotate(0)}
.it{opacity:0}.it.in{opacity:1;animation:fUp .7s cubic-bezier(.2,.8,.2,1) calc(var(--i,0)*.06s) backwards}
@keyframes fUp{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
/* projects: cards */
#projects .list{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:16px}
#projects .row{grid-template-columns:1fr;gap:10px;padding:22px 22px 20px;border:1px solid var(--line);background:linear-gradient(180deg,rgba(255,255,255,.035),rgba(255,255,255,.012));overflow:hidden}
#projects .row:hover{border-color:color-mix(in srgb,var(--c) 40%,var(--line));transform:translateY(-2px);transition:border-color .25s,transform .25s}
#projects .row .num{position:absolute;right:18px;top:18px;font-size:.75rem;padding:0;color:var(--m2)}
#projects .row .ic{width:34px;height:34px}
#projects .row .pl{top:auto;bottom:16px;right:16px}
#projects .row .more .lk{padding-right:30px}
#projects .row h3{font-size:1.02rem;padding-right:34px;line-height:1.35}
#projects .row p{font-size:.9rem}
#projects .row::before{display:none}
/* skills / education cards */
.list.flexg{display:flex;flex-wrap:wrap;gap:14px}
.bx{width:calc(33.333% - 10px);display:flex!important;flex-direction:column;align-items:flex-start;gap:12px;
  padding:20px!important;border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.028);transition:border-color .25s,background .25s}
.bx:hover{border-color:color-mix(in srgb,var(--c) 38%,var(--line));background:rgba(255,255,255,.05)}
.bx::before{display:none}
.bx .ic{width:30px;height:30px}
.bx h3{font-size:.98rem}
.bx p{font-size:.88rem;line-height:1.6}
@media(max-width:820px){.bx{width:calc(50% - 7px)}}
@media(max-width:520px){.bx{width:100%}}
/* experience timeline */
.list.tlw{padding-left:26px;border-left:1px solid var(--line)}
.list.tlw .row{padding-bottom:30px}
.list.tlw .row::after{content:"";position:absolute;left:-31px;top:16px;width:9px;height:9px;border-radius:50%;background:var(--c);box-shadow:0 0 0 3px rgba(7,8,13,1),0 0 14px var(--c)}
/* contact row */
.list.con{display:flex;flex-wrap:wrap;justify-content:center;gap:12px}
.con .row{display:flex;flex-direction:column;align-items:center;text-align:center;gap:8px;padding:20px 22px;border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.028);min-width:150px}
.con .row::before{display:none}
.con .row:hover{border-color:color-mix(in srgb,var(--c) 40%,var(--line))}
.con .row .ic{width:26px;height:26px}
.con .row h3{font-size:.9rem;margin:0}
.con .row p{font-size:.8rem;color:var(--m2);word-break:break-word}
@media(max-width:620px){.con .row p{display:none}}
/* links in cards */
.lk{display:flex;gap:7px;flex-wrap:wrap;margin-top:10px}
.lk a{font:500 11px/1 var(--mono);letter-spacing:.04em;padding:6px 11px;border:1px solid color-mix(in srgb,var(--c) 45%,transparent);border-radius:99px;color:var(--c);text-decoration:none;transition:background .2s}
.lk a:hover{background:color-mix(in srgb,var(--c) 15%,transparent)}
/* reach-out toggle */
.rt{display:flex;justify-content:center;margin:26px 0 0;position:relative;z-index:1}
.tgl{display:inline-flex;align-items:center;gap:11px;padding:7px 16px 7px 8px;border-radius:99px;border:1px solid var(--line);background:rgba(255,255,255,.03);color:var(--m);font-size:13px;text-decoration:none;transition:.2s}
.tgl:hover{border-color:rgba(34,211,238,.45);color:var(--t)}
.tgl .tk{position:relative;width:38px;height:21px;border-radius:99px;background:#07080d;border:1px solid var(--line2);transition:.25s;flex:none}
.tgl .tk i{position:absolute;top:2px;left:2px;width:15px;height:15px;border-radius:50%;background:var(--m);transition:transform .25s,background .25s}
.tgl.on .tk{background:rgba(34,211,238,.2);border-color:var(--cy)}.tgl.on .tk i{transform:translateX(17px);background:var(--cy)}
/* footer, dots, tour, toast */
footer{max-width:1080px;margin:70px auto 0;padding:36px 0 46px;border-top:1px solid var(--line);color:var(--m2);font-size:13px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:18px}
footer .soc{margin:0}footer .soc a{width:34px;height:34px;border-radius:10px}.lnk{background:none;border:0;color:var(--m);padding:8px}
.lnk:hover{color:var(--t)}
#dots{position:fixed;right:18px;top:50%;transform:translateY(-50%);z-index:19;display:flex;flex-direction:column;gap:12px}
#dots button{width:8px;height:8px;border-radius:50%;border:1px solid rgba(255,255,255,.28);background:none;padding:0;position:relative;transition:.25s}
#dots button.on{background:var(--cy);border-color:var(--cy);box-shadow:0 0 10px var(--cy);transform:scale(1.25)}
#dots button::after{content:attr(data-t);position:absolute;right:18px;top:50%;transform:translateY(-50%);font-size:11px;color:var(--t);background:#0b0e16;border:1px solid var(--line);padding:3px 8px;border-radius:6px;opacity:0;pointer-events:none;transition:.2s;white-space:nowrap}
#dots button:hover::after{opacity:1}
@media(max-width:900px){#dots{display:none}}
#tour{position:fixed;right:18px;bottom:18px;z-index:15;border-radius:99px;border:1px solid var(--line2);background:rgba(11,14,22,.85);backdrop-filter:blur(10px);padding:9px 15px;font-size:12.5px;color:var(--m)}
#tour:hover{color:var(--t);border-color:var(--m2)}
#tour[aria-pressed=true]{background:var(--vi);border-color:var(--vi);color:#fff}
@media(max-width:620px){#tour{display:none}}
#toast{position:fixed;left:50%;bottom:88px;transform:translate(-50%,16px);background:#11141d;border:1px solid var(--line2);padding:10px 18px;border-radius:99px;font-size:13.5px;opacity:0;transition:.3s;z-index:80;pointer-events:none}
#toast.on{opacity:1;transform:translate(-50%,0)}
/* modal */
.ov{position:fixed;inset:0;z-index:45;background:rgba(4,5,9,.8);display:none;padding:90px 16px 16px;backdrop-filter:blur(4px)}
.ov.on{display:block}.box{max-width:520px;margin:0 auto;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:20px}
.box input{width:100%;padding:12px;border-radius:10px;border:1px solid var(--line2);background:var(--bg);color:var(--t);font-size:16px}
/* section pages */
body.pg .hero,body.pg #dots,body.pg #tour,body.pg footer .lnk{display:none!important}
body.pg #secs section{padding-top:24px}
#pagebar{display:flex;flex-wrap:wrap;gap:10px;max-width:1080px;margin:0 auto;padding:92px 0 0;position:relative;z-index:2}
#pagebar[hidden]{display:none}
#pagebar .pb{display:inline-flex;align-items:center;gap:8px;padding:8px 15px 8px 11px;border-radius:99px;border:1px solid var(--line);background:rgba(255,255,255,.03);color:var(--t);font-size:13.5px;font-weight:550;text-decoration:none;transition:.2s}
#pagebar .pb:hover{border-color:var(--cy);color:var(--cy)}
#pagebar .pb svg{width:16px;height:16px}
/* connect page */
.cnw{max-width:560px;margin:0 auto;position:relative;z-index:1}
.cnw .clead{color:var(--m);text-align:center;margin:0 0 24px}
.cf{display:grid;gap:15px;padding:clamp(20px,4vw,28px);border:1px solid var(--line);border-radius:18px;background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,.012))}
.cf label{display:grid;gap:6px;font-size:12.5px;letter-spacing:.04em;color:var(--m)}
.cf input,.cf textarea{width:100%;background:var(--bg);border:1px solid var(--line2);border-radius:10px;padding:12px 14px;color:var(--t);font:inherit;font-size:16px;transition:.2s}
.cf textarea{min-height:140px;resize:vertical}
.cf input:focus,.cf textarea:focus{outline:0;border-color:var(--cy);box-shadow:0 0 0 3px rgba(34,211,238,.15)}
.cf .hp{position:absolute!important;left:-9999px;width:1px!important;height:1px!important;opacity:0;overflow:hidden}
.cf .go{padding:13px 22px;border-radius:12px;border:0;background:linear-gradient(135deg,#22d3ee,#0ea5b7);color:#03151a;font-weight:650;font-size:15px;transition:.2s}
.cf .go:hover:not(:disabled){box-shadow:0 10px 26px rgba(34,211,238,.25)}.cf .go:disabled{opacity:.6;cursor:wait}
.cf .fm{min-height:1.2em;font-size:13.5px;color:#ff9aad;text-align:center;margin:0}
.cor{display:flex;align-items:center;gap:14px;color:var(--m2);font:500 10.5px/1 var(--mono);letter-spacing:.2em;text-transform:uppercase;margin:22px 0}
.cor::before,.cor::after{content:"";flex:1;height:1px;background:var(--line)}
.wa{display:flex;align-items:center;justify-content:center;gap:10px;padding:13px 22px;border-radius:12px;border:1px solid rgba(37,211,102,.35);background:rgba(37,211,102,.09);color:#5ee79a;font-weight:600;font-size:15px;text-decoration:none;transition:.2s}
.wa:hover{background:rgba(37,211,102,.16)}.wa svg{width:20px;height:20px}
.cdone{padding:clamp(22px,5vw,34px);text-align:center;border:1px solid rgba(52,211,153,.35);border-radius:18px;background:rgba(52,211,153,.08)}
.cdone svg{width:38px;height:38px;color:var(--ok);margin-bottom:8px}.cdone h3{margin:0 0 6px;font-size:1.2rem}.cdone p{margin:0;color:var(--m)}
.nf{max-width:640px;margin:0 auto;padding:30px 0;text-align:center;color:var(--m)}
/* ---------- service agent ---------- */
.ag-fab{position:fixed;right:18px;bottom:18px;z-index:24;display:none;align-items:center;gap:9px;padding:12px 18px;border-radius:99px;border:0;
  background:linear-gradient(135deg,#22d3ee,#0ea5b7);color:#03151a;font-weight:650;font-size:14px;box-shadow:0 14px 34px rgba(34,211,238,.3);transition:.2s}
.ag-fab:hover{transform:translateY(-2px)}
.ag-fab svg{width:18px;height:18px}
@media(max-width:620px){.ag-fab{display:inline-flex;bottom:16px;right:16px}#tour{display:none}}
.ag{position:fixed;inset:0;z-index:70;display:none;justify-content:flex-end;align-items:flex-end;padding:18px;
  background:rgba(4,5,9,.45);backdrop-filter:blur(3px)}
.ag.on{display:flex}
.ag-card{width:min(400px,100%);max-height:min(640px,calc(100svh - 36px));display:flex;flex-direction:column;
  background:#0b0e16;border:1px solid var(--line2);border-radius:20px;box-shadow:var(--sh);overflow:hidden;animation:agIn .25s cubic-bezier(.2,.8,.2,1) both}
@keyframes agIn{from{opacity:0;transform:translateY(14px) scale(.98)}to{opacity:1;transform:none}}
.ag-h{display:flex;align-items:center;gap:11px;padding:14px 16px;border-bottom:1px solid var(--line);background:rgba(255,255,255,.025)}
.ag-av{width:36px;height:36px;border-radius:11px;display:grid;place-items:center;flex:none;
  background:linear-gradient(135deg,rgba(34,211,238,.22),rgba(139,92,246,.3));border:1px solid rgba(34,211,238,.3);color:#a5f3fc}
.ag-av svg{width:19px;height:19px}
.ag-h .tt{font-family:var(--disp);font-weight:650;font-size:14.5px;line-height:1.2}
.ag-h .st2{display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--m2);margin-top:2px}
.ag-h .st2 i{width:6px;height:6px;border-radius:50%;background:var(--ok);box-shadow:0 0 0 3px rgba(52,211,153,.15)}
.ag-x{margin-left:auto;background:none;border:0;color:var(--m2);font-size:18px;line-height:1;padding:6px 4px;border-radius:8px}
.ag-x:hover{color:var(--t)}
.ag-log{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:10px;scrollbar-width:thin}
.ag-m{max-width:86%;padding:10px 13px;border-radius:14px;font-size:13.5px;line-height:1.55;white-space:pre-line;overflow-wrap:anywhere}
.ag-m.bot{align-self:flex-start;background:#151a26;border:1px solid var(--line);border-bottom-left-radius:5px;color:#dde4f2}
.ag-m.me{align-self:flex-end;background:linear-gradient(135deg,rgba(34,211,238,.18),rgba(139,92,246,.18));border:1px solid rgba(34,211,238,.25);border-bottom-right-radius:5px;color:#e8f7fb}
.ag-m a{color:#67e8f9;text-decoration:underline;word-break:break-all}
.ag-m.pulse{color:var(--m2)}
.ag-m.pulse::after{content:"";display:inline-block;width:5px;height:5px;margin-left:6px;border-radius:50%;background:var(--cy);animation:pl 1.1s infinite}
@keyframes pl{50%{opacity:.25}}
.ag-sug{display:flex;gap:6px;flex-wrap:wrap;padding:0 16px 12px}
.ag-sug:empty{display:none}
.ag-sug button{font-size:11.5px;padding:6px 11px;border-radius:99px;border:1px solid var(--line2);background:rgba(255,255,255,.03);color:var(--m);transition:.2s}
.ag-sug button:hover{color:var(--t);border-color:rgba(34,211,238,.45);background:rgba(34,211,238,.08)}
.ag-form{display:flex;gap:8px;padding:12px 14px 14px;border-top:1px solid var(--line)}
.ag-form input{flex:1;min-width:0;background:var(--bg);border:1px solid var(--line2);border-radius:11px;padding:11px 13px;color:var(--t);font:inherit;font-size:14px}
.ag-form input:focus{outline:0;border-color:var(--cy);box-shadow:0 0 0 3px rgba(34,211,238,.12)}
.ag-form button{display:grid;place-items:center;width:42px;height:42px;flex:none;border-radius:11px;border:0;background:linear-gradient(135deg,#22d3ee,#0ea5b7);color:#03151a;transition:.2s}
.ag-form button:hover{box-shadow:0 8px 20px rgba(34,211,238,.25)}
.ag-form button:disabled{opacity:.45;cursor:wait}
.ag-form svg{width:18px;height:18px}
.ag-foot{padding:0 16px 12px;font-size:10.5px;color:var(--m2);text-align:center}
.ag-foot a{color:var(--m)}
@media(max-width:620px){
 .ag{padding:0;align-items:flex-end}
 .ag-card{width:100%;max-height:86svh;border-radius:20px 20px 0 0;border-bottom:0}
}
/* reduced motion */
@media(prefers-reduced-motion:reduce){
 .hero>*:not(canvas):not(.spot),.it,.hd{animation:none!important;opacity:1!important;transform:none!important}
 .cur{animation:none}.scrollcue::after{animation:none}.ag-card{animation:none}
}
"""

MARKUP = r"""
<div id="prog"></div>
<div id="glow"></div>
<nav id="nav" aria-label="Main">
 <a class="brand" href="/" aria-label="Ravi Dhiman - home"><span class="mark">RD</span><span class="bn">Ravi Dhiman</span></a>
 <div class="links">
  <button data-go="home">Home</button><button data-go="projects">Work</button><button data-go="contact">Contact</button><button data-go="about">About</button>
 </div>
 <button class="ag-btn" data-agent type="button"><span class="dot" aria-hidden="true"></span>Ask my agent</button>
 <button class="ham" id="bHam" aria-label="Open menu" aria-expanded="false">&#9776;</button>
</nav>
<aside class="drawer" id="drawer" role="dialog" aria-modal="true" aria-label="Menu"><button id="xHam" style="text-align:right">&#10005; Close</button><div id="dlinks"></div></aside>

<main id="top-main">
 <header class="hero" id="home"><div class="spot"></div><canvas id="pt" aria-hidden="true"></canvas>
  <div class="tag">Hello, I'm</div>
  <h1>Ravi Dhiman</h1>
  <p class="role">I build <span id="ty"></span><i class="cur">|</i></p>
  <p class="lead">AI/ML and full-stack developer turning data into products people enjoy using. Explore my work, or ask my agent anything.</p>
  <div class="cta">
   <button class="btn p" id="bWork" type="button">View my work <span class="ar" aria-hidden="true">&rarr;</span></button>
   <button class="btn" data-agent type="button">Ask my service agent</button>
  </div>
  <div class="facts">
   <span class="fact"><span class="bd" aria-hidden="true"></span><b>Open</b> to opportunities</span>
   <span class="fact">AI / ML</span><span class="fact">Full-stack</span><span class="fact">Data analytics</span>
  </div>
  <div class="soc" id="soc"></div>
  <div class="explore" id="exp"></div>
  <div class="scrollcue">scroll to explore</div>
 </header>
 <div id="pagebar" hidden><button class="pb" id="pbBack" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg>Back</button></div>
 <div id="secs"></div>
 <footer><span>&copy; <span id="yr">2026</span> Ravi Dhiman &middot; Built with care</span><div class="soc" id="soc2"></div><button class="lnk" data-go="home">Back to top &uarr;</button></footer>
</main>
<div id="dots" aria-label="Sections"></div><div id="toast" role="status"></div>
<button id="tour" aria-pressed="false">Guided tour</button>
<button class="ag-fab" data-agent type="button" aria-label="Open service agent"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-8 8H7l-4 3v-6.5A8 8 0 0 1 11 4h2a8 8 0 0 1 8 8Z"/><path d="M8.5 12h.01M12 12h.01M15.5 12h.01"/></svg>Ask agent</button>

<div class="ov" id="modal" role="dialog" aria-modal="true" aria-label="Admin login"><div class="box"><h3 style="margin-top:0">Admin Login</h3><p style="color:var(--m)">The admin dashboard needs the backend (Supabase login + API). It isn't connected in this preview, so no login is possible here.</p><button class="btn" id="xModal">OK</button></div></div>

<div class="ag" id="agent" aria-hidden="true">
 <div class="ag-card" role="dialog" aria-modal="true" aria-label="Ravi's service agent">
  <header class="ag-h">
   <span class="ag-av" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v3M8 9h8a3 3 0 0 1 3 3v5a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3v-5a3 3 0 0 1 3-3Z"/><path d="M9.5 13.5h.01M14.5 13.5h.01M10 18h4"/></svg></span>
   <div><div class="tt">Ravi's Service Agent</div><div class="st2"><i aria-hidden="true"></i>Online &middot; answers from the live portfolio</div></div>
   <button class="ag-x" id="agX" type="button" aria-label="Close agent">&#10005;</button>
  </header>
  <div class="ag-log" id="agLog" aria-live="polite"></div>
  <div class="ag-sug" id="agSug"></div>
  <form class="ag-form" id="agForm">
   <input id="agQ" type="text" placeholder="Ask about skills, projects, hiring..." autocomplete="off" maxlength="400" aria-label="Ask the service agent">
   <button type="submit" id="agSend" aria-label="Send question"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/></svg></button>
  </form>
  <p class="ag-foot">Answers come from the published portfolio &middot; <a href="/connect">Talk to Ravi directly</a></p>
 </div>
</div>
"""

AGENT_JS = r"""
// ---- Service agent chat ----
const AG={asked:0,busy:0,seed:0};
const agLog=$('#agLog'),agSug=$('#agSug'),agForm=$('#agForm'),agQ=$('#agQ'),AGENT=$('#agent'),agSend=$('#agSend');
const AG_PROMPTS=['What services do you offer?','Show me your best projects','What is your tech stack?','How can I hire you?','Tell me about your experience'];
function agAppend(role,text){const d=document.createElement('div');d.className='ag-m '+role;if(role==='bot'&&text!=null)setAns(d,text);d.textContent=text==null?'':text;agLog.appendChild(d);agLog.scrollTop=agLog.scrollHeight;return d}
function agBot(text){const d=document.createElement('div');d.className='ag-m bot';setAns(d,text);agLog.appendChild(d);agLog.scrollTop=agLog.scrollHeight;return d}
function agChips(ids){const uniq=[...new Set(ids)].filter(Boolean);agSug.innerHTML=uniq.length?uniq.map(id=>{const s=S.find(x=>x.id===id);return s?`<button type="button" data-go="${esc(id)}">${esc(s.title)}</button>`:''}).join(''):''}
function agPrompts(){agSug.innerHTML=AG_PROMPTS.map(p=>`<button type="button" data-q="${esc(p)}">${esc(p)}</button>`).join('')}
function openAgent(){
 AGENT.classList.add('on');AGENT.setAttribute('aria-hidden','false');
 if(!AG.asked){AG.asked=1;
  agBot("Hi, I'm Ravi's service agent. I can answer questions about his services, projects, skills, experience and how to get in touch. What would you like to know?");
  agPrompts();
 }
 setTimeout(()=>agQ.focus(),80);
}
function closeAgent(){if(!AGENT)return;AGENT.classList.remove('on');AGENT.setAttribute('aria-hidden','true')}
function setBusy(b){AG.busy=b;agSend.disabled=b;agQ.disabled=b}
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
$('#agX').onclick=closeAgent;
AGENT.addEventListener('click',e=>{if(e.target===AGENT)closeAgent()});
document.addEventListener('click',e=>{const a=e.target.closest('[data-agent]');if(a){e.preventDefault();openAgent()}});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&AGENT.classList.contains('on'))closeAgent()});
"""

BOOTSTRAP = r"""
$('#yr').textContent=new Date().getFullYear();
$('#bWork').onclick=()=>{const t=document.getElementById('projects')?'projects':(S[0]&&S[0].id);t?go(t):scrollTo({top:innerHeight,behavior:reduce?'auto':'smooth'})};
applyContent(FALLBACK);
fetch('/api/public/content',{headers:{accept:'application/json'}}).then(r=>r.ok?r.json():Promise.reject()).then(c=>{if(c&&Array.isArray(c.sections)&&c.sections.length)applyContent(c)}).catch(()=>{});
"""

html = """<!DOCTYPE html>
<html lang="en">
<head>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#07080d">
<meta name="description" content="Ravi Dhiman - AI/ML and full-stack developer. Projects, skills, experience and a service agent that answers questions about his work.">
<title>Ravi Dhiman</title>
<meta name="google-site-verification" content="gKDB1_70Y07uSwvsef_PWADxzoKm-gnvc6zoq3l4dFs" />
<link rel="icon" type="image/png" href="/assets/icons/android-chrome-192x192.png">
<link rel="preload" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Sora:wght@500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" as="style">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Sora:wght@500;600;700&family=JetBrains+Mono:wght@400;500&display=swap">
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

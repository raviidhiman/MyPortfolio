// ---- Dynamic project preview system (data-driven): ProjectPreview / WebsitePreview / GitHubPreview / ImageGalleryPreview / PDFPreview / PreviewModal / ProjectStatus ----
const PROJECT_META=/*__PROJECT_META__*/[];
const PV=(function(){
 const TYPES=['website','github','image','pdf','doc','brief'];
 const STATUS_LABEL={live:'Live',beta:'Beta',wip:'In development',research:'Research','open-source':'Open source',publication:'Publication',archived:'Archived','case-study':'Case study'};
 const TYPE_LABEL={website:'Live website',github:'GitHub repository',image:'Image gallery',pdf:'PDF document',doc:'Document',brief:'Project brief'};
 const LANG_COLOR={JavaScript:'#f1e05a',TypeScript:'#3178c6',Python:'#3572A5',HTML:'#e34c26',CSS:'#563d7c','Jupyter Notebook':'#DA5B0B',Java:'#b07219','C++':'#f34b7d',C:'#555555',Shell:'#89e051',PHP:'#4F5D95',Go:'#00ADD8',Rust:'#dea584',Ruby:'#701516',Dart:'#00B4AB',Kotlin:'#A97BFF',Swift:'#F05138','C#':'#178600',Vue:'#41b883',SCSS:'#c6538c'};
 const MICON={
  ext:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>',
  refresh:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/></svg>',
  lock:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>',
  fs:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>',
  shrink:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/></svg>',
  desk:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg>',
  tab:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M10 18h4"/></svg>',
  phone:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/></svg>',
  star:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 3 2.7 5.6 6.1.8-4.5 4.2 1.1 6L12 16.7 6.6 19.6l1.1-6L3.2 9.4l6.1-.8z"/></svg>',
  fork:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="5" r="2"/><circle cx="18" cy="5" r="2"/><circle cx="12" cy="19" r="2"/><path d="M6 7v3a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V7M12 12v5"/></svg>',
  clock:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
  file:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/></svg>',
  globe:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.8 3.8 6 3.8 9s-1.2 6.2-3.8 9c-2.6-2.8-3.8-6-3.8-9S9.4 5.8 12 3z"/></svg>',
  repo:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4a2 2 0 0 1 2-2h11v17H7a2 2 0 0 0-2 2z"/><path d="M5 21V4M9 7h6"/></svg>',
  img:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 4 4 3-3 4 4"/></svg>',
  play:'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg>',
  pause:'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1.2"/><rect x="14" y="5" width="4" height="14" rx="1.2"/></svg>',
  chevL:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg>',
  chevR:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>'
 };
 const TYPE_ICON={website:MICON.play,github:MICON.repo,image:MICON.img,pdf:MICON.file,doc:MICON.file,brief:MICON.file};
 const KEY_META={};(PROJECT_META||[]).forEach(m=>{if(!m)return;KEY_META[keyOf(m.title)]=m;if(m.key)KEY_META[m.key]=m});

 /* ---------- ProjectPreview: metadata + type detection ---------- */
 function keyOf(t){return String(t||'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'')}
 function SU(v){v=String(v==null?'':v).trim();return safeUrl(v)||''}
 function M(v){v=String(v==null?'':v).trim();return safeUrl(v)||(/^\/(?!\/)[^\s]*$/.test(v)?v:'')}
 function pick(){for(let i=0;i<arguments.length;i++){const v=String(arguments[i]==null?'':arguments[i]).trim();if(v)return v}return ''}
 function techList(a,b){const out=[];const add=v=>{String(v||'').split(/[,;\n]/).map(t=>t.trim()).filter(Boolean).forEach(t=>{if(t.length<=32&&!out.some(o=>o.toLowerCase()===t.toLowerCase()))out.push(t)})};if(Array.isArray(a))add(a.join(','));else add(a);add(b);return out.slice(0,14)}
 function ghParts(u){const m=String(u||'').match(/^https?:\/\/(?:www\.)?github\.com\/([A-Za-z0-9_.-]+)\/([A-Za-z0-9_.-]+)(?:[/?#]|$)/i);if(!m)return null;const name=m[2].replace(/\.git$/i,'');return {owner:m[1],name:name,full:m[1]+'/'+name}}
 function isPdf(u){return /\.pdf(?:$|[?#])/i.test(String(u||''))}
 /* a screenshot URL must look like an image, not a web page (e.g. the live site URL typed into a gallery / preview-image field) */
 function isImgUrl(v){v=String(v||'').trim();if(!v)return false;try{const u=new URL(v,'https://x.invalid'),p=u.pathname.replace(/\/+$/,'');if(/\.(?:avif|gif|jpe?g|png|webp|svg|bmp|ico)$/i.test(p))return true;if(/\.(?:x?html?|php|aspx?|jsp|cgi)$/i.test(p))return false;if(/^https?:$/.test(u.protocol))return p!=='';return /^\/(?!\/)/.test(v)&&p!==''}catch(_){return false}}
 function imgList(a){return (Array.isArray(a)?a:[]).map(M).filter(Boolean).filter(isImgUrl).filter((u,k,arr)=>arr.indexOf(u)===k)}
 /* GitHub's blob page for a PDF is HTML that refuses to be framed; its raw file link is the actual PDF (for download / new tab). */
 function ghRawPdf(u){const m=String(u||'').match(/^https?:\/\/(?:www\.)?github\.com\/([A-Za-z0-9_.-]+)\/([A-Za-z0-9_.-]+)\/blob\/(main|master|HEAD)\/(.+\.pdf)$/i);return m?'https://raw.githubusercontent.com/'+m[1]+'/'+m[2]+'/'+m[3]+'/'+m[4]:u}
 function degrade(type,has){const order=['website','github','image','pdf','doc'];for(const t of order){if(has[t])return t}return 'brief'}
 function meta(x,arr){
  if(Array.isArray(x))return fromItem(x);
  x=x||{};const key=keyOf(x.title),cm=KEY_META[key]||{};
  const live=pick(SU(x.live_url),SU(cm.live)),repo=pick(SU(x.repo_url),SU(cm.repo)),doc=ghRawPdf(pick(SU(x.doc_url),SU(cm.doc)));
  let imgs=imgList(x.images);if(!imgs.length)imgs=imgList(cm.images);
  imgs=imgs.slice(0,12);
  const rawPrev=M(x.preview_image),cfgPrev=M(cm.preview);
  let preview=pick(isImgUrl(rawPrev)?rawPrev:'',isImgUrl(cfgPrev)?cfgPrev:'');if(!preview&&imgs.length)preview=imgs[0];
  const gh=ghParts(repo),pdf=ghRawPdf(isPdf(doc)?doc:(cm.pdf?SU(cm.pdf):''));
  const has={website:!!live,github:!!gh,image:imgs.length>0,pdf:!!pdf,doc:!!doc&&!pdf};
  let type=TYPES.includes(x.project_type)?x.project_type:(TYPES.includes(cm.project_type)?cm.project_type:'');
  // a live website named in the item stays a live website even when gallery screenshots are also configured
  if(!type){type=pdf?'pdf':(has.website?'website':(has.image?'image':(has.github?'github':(has.doc?'doc':'brief'))))}
  if(type!=='brief'&&!has[type])type=degrade(type,has); // an explicit type with no matching source degrades gracefully to whatever is actually available
  let status=pick(x.status,cm.status);if(!STATUS_LABEL[status])status=live?'live':(pdf?'publication':(gh?'open-source':'case-study'));
  return {key:key,icon:x.icon||'',title:String(x.title||''),type:type,typeLabel:TYPE_LABEL[type]||'Project brief',status:status,statusLabel:STATUS_LABEL[status]||'Project',category:pick(x.category,cm.category),tech:techList(x.tech,cm.tech),live:live,repo:repo,gh:gh,doc:doc,pdf:pdf,images:imgs,preview:preview,embed:cm.embed!==false,featured:x.featured!==undefined?!!x.featured:!!cm.featured,summary:pick(x.body,cm.summary),details:pick(x.details,cm.details)};
 }
 /* items arrive as [title, body, icon, url, details, live_url, repo_url, doc_url, metaFromApi] */
 function fromItem(x){const m=(x&&x[8])||{};return meta({title:x&&x[0],body:x&&x[1],icon:x&&x[2],url:x&&x[3],details:x&&x[4],live_url:x&&x[5],repo_url:x&&x[6],doc_url:(x&&x[7])||(isPdf(x&&x[3])?x[3]:''),project_type:m.project_type,category:m.category,status:m.status,featured:m.featured,tech:m.tech,images:m.images,preview_image:m.preview_image})}
 function has(P){return !!(P&&(P.live||P.gh||P.images.length||P.pdf||P.doc))}
 function host(u){try{const l=new URL(u,location.origin);return l.hostname.replace(/^www\./,'')+(l.pathname&&l.pathname!=='/'?l.pathname:'')}catch(_){return ''}}
 function cover(P,withIcon,icon){
  if(P.preview)return '<img src="'+esc(P.preview)+'" alt="" loading="lazy" decoding="async" onerror="this.remove()">';
  return (withIcon&&icon?icon:TYPE_ICON[P.type]||MICON.file);
 }

 /* ---------- PreviewModal: shell ---------- */
 const root=document.createElement('div');root.className='pv';root.id='pv';root.hidden=true;
 root.innerHTML='<div class="pv-back" data-pv-close></div><div class="pv-dlg" role="dialog" aria-modal="true" aria-labelledby="pvTitle" tabindex="-1"><header class="pv-head"><div class="pv-ttl"><p class="pv-kicker" id="pvKicker">Project preview</p><h2 id="pvTitle"></h2></div><div class="pv-src" id="pvSrc" role="group" aria-label="Preview source" hidden></div><button type="button" class="pv-x" data-pv-close aria-label="Close preview" title="Close preview (Esc)"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></header><div class="pv-bar" id="pvBar" hidden></div><div class="pv-body" id="pvBody" tabindex="-1"></div><footer class="pv-foot" id="pvFoot" hidden></footer></div>';
 document.body.appendChild(root);
 const dlg=root.querySelector('.pv-dlg'),titleEl=root.querySelector('#pvTitle'),srcEl=root.querySelector('#pvSrc'),barEl=root.querySelector('#pvBar'),bodyEl=root.querySelector('#pvBody'),footEl=root.querySelector('#pvFoot');
 let state=null,lastFocus=null,openT=0,closeT=0,fsListeners=null;
 const INERT=['#nav','#main','#rb','#dots','#drawer','#agent'];
 let inertDone=[];
 const GH_MEM={},SC_MEM={};
 /* live + screenshots "Both" mode: how long each view stays on screen, and the visitor's saved choice (Live / Images / Both) */
 const ROT={live:14000,image:6000};
 const PREF_KEY='pv_mode_v1';
 const REDUCE=(function(){try{return !!(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)}catch(_){return false}})();
 function loadPref(){try{const v=localStorage.getItem(PREF_KEY);return v==='website'||v==='image'||v==='both'?v:''}catch(_){return ''}}
 function savePref(v){try{localStorage.setItem(PREF_KEY,v)}catch(_){}}

 function api(url,ms){const c=new AbortController(),t=setTimeout(()=>c.abort(),ms||12000);return fetch(url,{headers:{accept:'application/json'},signal:c.signal}).then(r=>r.json().catch(()=>null).then(j=>({ok:r.ok,status:r.status,j:j||{}}))).catch(()=>({ok:false,status:0,j:{error:'network'}})).finally(()=>clearTimeout(t))}

 /* ---------- WebsitePreview: availability check + iframe + timeout/blocked fallback ---------- */
 function siteCheck(url,force){const k='sc:'+url,hit=SC_MEM[k];if(!force&&hit&&hit.exp>Date.now())return Promise.resolve(hit.v);
  return api('/api/public/site-check?url='+encodeURIComponent(url),9000).then(r=>{let v=null;if(r.ok&&r.j&&typeof r.j.embeddable==='string')v=r.j;else if(r.status===400&&r.j&&r.j.error==='bad-url')v={reachable:false,embeddable:'no',reason:'bad-url'};if(v)SC_MEM[k]={exp:Date.now()+60000,v};return v})}
 function fallbackHtml(P,reason,chk){
  const blocked=reason==='embed-blocked',slow=reason==='timeout',bad=reason==='bad-url';
  const head=blocked?'This site does not allow embedded previews':(slow?'The live preview timed out':(bad?'This link cannot be previewed':(reason==='no-js'?'This preview needs JavaScript':'The live site could not be reached')));
  const msg=blocked?'The site sends a frame-blocking header, so browsers refuse to show it inside another page. Open it in a new tab to use it live.':(slow?'The live site took too long to respond (it may be waking up), so loading was stopped instead of spinning forever. Try again, or open it in a new tab.':(bad?'The configured link is not a public web address.':(reason==='no-js'?'Turn on JavaScript in your browser to see the embedded live preview, or open it in a new tab.':'It may be offline, waking up or refusing connections right now. Try again in a moment, or open it in a new tab.')));
  let extra='';if(reason==='embed-blocked'||reason==='x-frame-options'||reason==='csp-frame-ancestors')extra='';
  let acts='<button type="button" class="pv-btn pri" data-pv-retry>Try again</button>';
  if(P.gh)acts+='<button type="button" class="pv-btn" data-pv-switch="github">View GitHub repository</button>';
  if(P.images.length)acts+='<button type="button" class="pv-btn" data-pv-switch="image">View image gallery</button>';
  acts+='<a class="pv-btn" href="'+esc(P.live||'#')+'" target="_blank" rel="noopener noreferrer">Open in new tab '+MICON.ext+'</a>';
  return '<div class="pv-fb" hidden><span class="pv-thumb">'+cover(P,true,iconFor(P))+'</span><h3>'+esc(head)+'</h3><p>'+esc(msg)+'</p><div class="pv-fb-acts">'+acts+'</div></div>';
 }
 function iconFor(P){return (typeof ico==='function')?ico(P.icon||'globe'):MICON.globe}
 function frameSkeleton(msg,extra){return '<div class="pv-stage-wrap" data-dev="'+esc(state.dev)+'"><div class="pv-loading" role="status"><span class="pv-spin" aria-hidden="true"></span><div class="pv-skel" aria-hidden="true"><i></i><i></i><i></i><i></i></div><p>'+esc(msg)+'</p></div><div class="pv-device"><iframe class="pv-frame" title="'+esc(state.P.title)+' — live website preview" tabindex="-1"></iframe></div>'+(extra||'<div class="pv-fb" hidden></div>')+'</div>'}
 function renderWebsite(gen,opts,hostEl){
  opts=opts||{};const P=state.P,url=P.live,host=hostEl||bodyEl;
  host.innerHTML=frameSkeleton('Loading live preview…',fallbackHtml(P,'unreachable'));
  const wrap=host.querySelector('.pv-stage-wrap'),loadEl=wrap.querySelector('.pv-loading'),iframe=wrap.querySelector('.pv-frame'),fb=wrap.querySelector('.pv-fb');
  const live=function(){return !!state&&gen===state.gen};
  function showFb(reason,chk){if(!live())return;clearFrameTimer();try{iframe.removeAttribute('src');iframe.src='about:blank'}catch(_){}loadEl.hidden=true;const f=fallbackHtml(P,reason,chk);fb.outerHTML=f;const now=wrap.querySelector('.pv-fb');now.hidden=false;state.fbShown=true;setTimeout(()=>{try{const b=now.querySelector('[data-pv-retry]');if(b&&root.contains(b))b.focus()}catch(_){}},30);}
  state.frame={iframe:iframe,gen:gen,showFb:showFb,loadEl:loadEl,wrap:wrap};
  function clearFrameTimer(){if(state&&state.frameTimer){clearTimeout(state.frameTimer);state.frameTimer=0}}
  state.cleanup.push(clearFrameTimer);
  let bustNow=false;
  function start(){if(!live())return;clearFrameTimer();loadEl.hidden=false;state.frameLoaded=false;
   const oldFb=wrap.querySelector('.pv-fb');if(oldFb)oldFb.hidden=true;
   state.frameTimer=setTimeout(()=>{if(live()&&!state.frameLoaded)showFb('timeout')},12000);
   iframe.onload=()=>{if(!live())return;const s=iframe.getAttribute('src');if(!s||s==='about:blank')return;state.frameLoaded=true;clearFrameTimer();loadEl.hidden=true;
    // in rotating "Both" mode a freshly loaded live site gets its full turn on screen
    if(state.src==='both'&&state.view==='website'&&typeof state.rotRestart==='function')state.rotRestart();};
   iframe.onerror=()=>{if(live())showFb('unreachable')};
   // first let the page paint its skeleton, then attach the real address (a manual reload adds a cache-buster so the newest content shows)
   const bust=bustNow;bustNow=false;
   requestAnimationFrame(()=>requestAnimationFrame(()=>{if(live()&&state.frame)iframe.src=url+(bust?((url.indexOf('?')>=0?'&':'?')+'pv='+Date.now()):'')}));
   state.frameReload=function(bust){bustNow=!!bust;start()};
  }
  if(opts.skipCheck){start();return}
  if(P.embed===false){// the configured live site is known not to allow framing: show the block fallback right away
   showFb('embed-blocked',null);return}
  siteCheck(url).then(chk=>{if(!live())return;
   // show the fallback when the server check already knows the page cannot be embedded or reached
   const hard=chk&&(chk.embeddable==='no'||(chk.reachable===false&&chk.reason!=='content-type'));
   if(hard){showFb((chk.reason==='x-frame-options'||chk.reason==='csp-frame-ancestors')?'embed-blocked':(chk.reason==='bad-url'?'bad-url':(chk.reason==='timeout'?'timeout':'unreachable')),chk);return}
   start();
  });
 }

 /* ---------- GitHubPreview: repository card + sanitised README ---------- */
 function langColor(l){return LANG_COLOR[l]||'#12a06a'}
 function fmtDate(d){if(!d)return '';const t=new Date(d);if(isNaN(t))return '';try{return t.toLocaleDateString([],{year:'numeric',month:'short',day:'numeric'})}catch(_){return t.toISOString().slice(0,10)}}
 function fmtNum(n){n=Number(n)||0;return n>=1000?(n/1000).toFixed(n>=10000?0:1).replace(/\.0$/,'')+'k':String(n)}
 function mdInline(s,repo){
  s=String(s||'');
  // code spans first so their content is not touched by other rules
  const codes=[];s=s.replace(/`([^`\n]{1,200})`/g,(m,c)=>'\u0001'+codes.push('<code>'+c+'</code>')+'~\u0001');
  s=s.replace(/!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)/g,(m,alt)=>{const keep=alt&&false;return keep||''}); // inline images are lifted out before escaping in mdToHtml
  s=s.replace(/\[([^\]\n]{1,200})\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)/g,(m,txt,src)=>{const u=mdUrl(src,repo,false);return u?'<a href="'+esc(u)+'" target="_blank" rel="noopener noreferrer">'+txt.replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>').replace(/\*([^*]+)\*/g,'<em>$1</em>')+'</a>':txt});
  s=s.replace(/\*\*([^*\n]{1,200})\*\*/g,'<strong>$1</strong>').replace(/__([^_\n]{1,200})__/g,'<strong>$1</strong>');
  s=s.replace(/(^|[^*])\*([^*\n]{1,160})\*(?!\*)/g,'$1<em>$2</em>');
  s=s.replace(/~~([^~\n]{1,160})~~/g,'<del>$1</del>');
  s=s.replace(/\u0001(\d+)~\u0001/g,(m,i)=>codes[+i]||'');
  return s;
 }
 function mdUrl(src,repo,isImage){
  src=String(src||'').trim();if(!src||src.startsWith('#'))return '';
  if(/^https?:\/\//i.test(src))return src;
  if(/^(mailto:|javascript:|data:|vbscript:)/i.test(src))return '';
  if(/^\/\//.test(src))return 'https:'+src;
  if(!repo)return '';
  const base='https://raw.githubusercontent.com/'+repo.full_name+'/'+encodeURIComponent(repo.default_branch||'main')+'/';
  return base+src.replace(/^\.?\//,'').split('#')[0].split('?')[0].split('/').map(encodeURIComponent).join('/');
 }
 function mdToHtml(md,repo){
  let s=String(md||'').replace(/\r\n?/g,'\n').replace(/\u0000/g,'').replace(/\u0001/g,'').slice(0,80000);
  s=s.replace(/<!--[\s\S]*?-->/g,'');
  s=s.replace(/<img\b[^>]*\bsrc\s*=\s*["']([^"']+)["'][^>]*>/gi,(m,src)=>{const a=(m.match(/\balt\s*=\s*["']([^"']*)["']/i)||[])[1]||'';return '\n\n!['+a.replace(/[\[\]]/g,'')+']('+src+')\n\n'});
  s=s.replace(/<\/?[a-zA-Z][^>]*>/g,''); // every other raw HTML tag is dropped: README content is rendered from escaped text only
  const blocks=[];
  s=s.replace(/```[^\n`]*\n([\s\S]*?)```/g,(m,code)=>'\n\n\u0002'+(blocks.push('<pre class="md-pre"><code>'+esc(code.replace(/\n$/,''))+'</code></pre>')-1)+'\u0002\n\n');
  s=esc(s);
  // images -> sanitised block tokens (https only, relative paths resolved against the repository's raw branch, max 10)
  let imgN=0;
  s=s.replace(/!\[([^\]]*)\]\(\s*([^)\s]+)(?:\s+"[^"]*")?\s*\)/g,(m,alt,src)=>{const u=mdUrl(src,repo,true);if(!u||++imgN>10)return '';blocks.push('<a class="md-img" href="'+esc(u)+'" target="_blank" rel="noopener noreferrer"><img src="'+esc(u)+'" alt="'+esc(alt||'Project screenshot')+'" loading="lazy" decoding="async" referrerpolicy="no-referrer"></a>');return '\u0002'+(blocks.length-1)+'\u0002'});
  const lines=s.split('\n'),out=[];let i=0,para=[];
  const flush=()=>{if(para.length){out.push('<p>'+mdInline(para.join(' '),repo)+'</p>');para=[]}};
  const isSep=l=>/^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$/.test(l)||/^\s*\|?\s*:?-{2,}:?\s*\|?\s*$/.test(l);
  const cells=l=>l.trim().replace(/^\|/,'').replace(/\|$/,'').split(/(?<!\\)\|/).map(c=>c.trim().replace(/\\\|/g,'|'));
  const tokenOnly=l=>/^\s*(\u0002\d+\u0002\s*)+$/.test(l);
  while(i<lines.length){
   const line=lines[i],t=line.trim();
   if(!t){flush();i++;continue}
   if(/^\u0002\d+\u0002$/.test(t)){flush();out.push(blocks[+t.replace(/\u0002/g,'')]||'');i++;continue}
   if(tokenOnly(t)){flush();(t.match(/\u0002\d+\u0002/g)||[]).forEach(k=>out.push(blocks[+k.replace(/\u0002/g,'')]||''));i++;continue}
   let h=line.match(/^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$/);if(h){flush();const lv=h[1].length;out.push('<h'+lv+'>'+mdInline(h[2],repo)+'</h'+lv+'>');i++;continue}
   if(/^\s{0,3}([-*_])\s*\1\s*\1[\s\-*_]*$/.test(line)){flush();out.push('<hr>');i++;continue}
   if(/^\s{0,3}>/.test(line)){flush();const q=[];while(i<lines.length&&/^\s{0,3}>/.test(lines[i])){q.push(lines[i].replace(/^\s{0,3}>\s?/,''));i++}out.push('<blockquote><p>'+mdInline(q.join(' '),repo)+'</p></blockquote>');continue}
   if(line.includes('|')&&i+1<lines.length&&isSep(lines[i+1])&&lines[i+1].includes('-')){flush();const head=cells(line);i+=2;const rows=[];while(i<lines.length&&lines[i].includes('|')&&lines[i].trim()){rows.push(cells(lines[i]));i++}out.push('<div class="md-table"><table><thead><tr>'+head.map(c=>'<th scope="col">'+mdInline(c,repo)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+head.map((_,k)=>'<td>'+mdInline(r[k]||'',repo)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>');continue}
   const li=line.match(/^\s{0,3}([-*+]|\d{1,3}[.)])\s+(.*)$/);if(li){flush();const ord=/\d/.test(li[1]);const items=[];while(i<lines.length){const m=lines[i].match(/^\s{0,3}([-*+]|\d{1,3}[.)])\s+(.*)$/);if(!m)break;let body=m[2].replace(/^\[( |x|X)\]\s+/,(mm,c)=>(c===' '?'\u2610 ':'\u2611 '));items.push('<li>'+mdInline(body,repo)+'</li>');i++}out.push((ord?'<ol>':'<ul>')+items.join('')+(ord?'</ol>':'</ul>'));continue}
   if(/^\s{0,3}(\*\s*){3,}$/.test(line)){flush();out.push('<hr>');i++;continue}
   para.push(t);i++;
  }
  flush();
  return out.join('\n');
 }
 function ghUrl(full){return 'https://github.com/'+full}
 function renderGithub(gen,opts){
  opts=opts||{};const P=state.P,full=P.gh.full,k=full.toLowerCase();
  bodyEl.innerHTML='<div class="gh"><div class="pv-loading" style="position:static;min-height:360px;border:1px solid var(--line);border-radius:14px"><span class="pv-spin" aria-hidden="true"></span><div class="pv-skel" aria-hidden="true"><i></i><i></i><i></i><i></i></div><p>Loading repository from GitHub…</p></div></div>';
  const wrap=bodyEl.querySelector('.gh');
  function fromCache(){try{const raw=sessionStorage.getItem('rd_gh_v1:'+k);if(!raw)return null;const o=JSON.parse(raw);if(o&&o.v&&o.v.ok&&Date.now()-(o.t||0)<30*60e3)return o}catch(_){}return null}
  function toCache(v){try{sessionStorage.setItem('rd_gh_v1:'+k,JSON.stringify({t:Date.now(),v:v}))}catch(_){}}
  const live=function(){return !!state&&gen===state.gen};
  function use(data,fresh){if(!live())return;state.gh=data;wrap.innerHTML=ghHtml(data,P);wrap.style.padding='';const links=wrap.querySelectorAll('a[href]');links.forEach(a=>{if(!/^https?:\/\//.test(a.getAttribute('href')||''))a.removeAttribute('href')});}
  function fail(j,status){if(!live())return;wrap.innerHTML=ghErrorHtml(P,j||{},status);wrap.style.padding='';const b=wrap.querySelector('[data-pv-retry]');if(b)b.onclick=()=>renderGithub(++state.gen,{fresh:true})}
  const mem=GH_MEM[k],cas=fromCache();
  if(!opts.fresh&&mem&&Date.now()-mem.t<10*60e3){use(mem.v);return}
  if(!opts.fresh&&cas){use(cas.v)}
  api('/api/public/github/'+full.split('/').map(encodeURIComponent).join('/'),14000).then(r=>{
   if(!live())return;
   if(r.ok&&r.j&&r.j.ok){GH_MEM[k]={t:Date.now(),v:r.j};toCache(r.j);use(r.j)}
   else if(!(cas&&wrap.querySelector('.gh-top'))){ // keep valid cached data rather than replacing it with an error
    const j=r.j||{};if(r.status===404)j.error='not-found';else if(!j.error)j.error=r.status===429?'rate-limited':'unavailable';fail(j,r.status)}
  });
 }
 function ghHtml(d,P){
  const r=d.repo||{},lang=r.language?'<span class="gh-lang"><i style="background:'+esc(langColor(r.language))+'"></i>'+esc(r.language)+'</span>':'';
  const stats=[];
  stats.push('<span class="gh-stat">'+MICON.star+fmtNum(r.stars)+' stars</span>');
  stats.push('<span class="gh-stat">'+MICON.fork+fmtNum(r.forks)+' forks</span>');
  if(r.updated_at)stats.push('<span class="gh-stat">'+MICON.clock+'Updated '+esc(fmtDate(r.updated_at))+'</span>');
  if(r.license&&r.license!=='NOASSERTION')stats.push('<span class="gh-stat">'+esc(r.license)+' licence</span>');
  if(r.archived)stats.push('<span class="gh-stat">Archived</span>');
  const topics=(r.topics||[]).map(t=>'<span class="gh-topic">'+esc(t)+'</span>').join('');
  const md=d.readme&&d.readme.markdown?mdToHtml(d.readme.markdown,r):'';
  const readme=md?'<div class="md">'+md+'</div>':'<div class="gh-empty">No README was found in this repository. Open it on GitHub to browse the source.</div>';
  return '<div class="gh-top"><img class="gh-av" src="'+esc(r.avatar||'')+'" alt="" width="44" height="44" loading="lazy" referrerpolicy="no-referrer" onerror="this.style.visibility=\'hidden\'"><div class="gh-id"><p class="gh-owner">'+esc(r.owner||'')+' / repository</p><h3><a href="'+esc(r.html_url||ghUrl(r.full_name||''))+'" target="_blank" rel="noopener noreferrer">'+esc(r.full_name||'')+'</a></h3></div>'+lang+'</div>'+
   '<p class="gh-desc">'+esc(r.description||'No description provided for this repository.')+'</p>'+
   (topics?'<div class="gh-topics">'+topics+'</div>':'')+
   '<div class="gh-stats">'+stats.join('')+'</div>'+
   '<div class="gh-actions"><a class="pv-btn pri" href="'+esc(r.html_url||ghUrl(r.full_name||''))+'" target="_blank" rel="noopener noreferrer">View Source Code '+MICON.ext+'</a>'+(r.homepage?'<a class="pv-btn" href="'+esc(SU(r.homepage)||'#')+'" target="_blank" rel="noopener noreferrer">Live link '+MICON.ext+'</a>':'')+'<button type="button" class="pv-btn" data-pv-retry>Refresh</button></div>'+
   '<div class="gh-readme"><p class="gh-readme-h">README</p>'+readme+'</div>'+
   '<p class="gh-fetched">Fetched from the public GitHub API'+(d.fetchedAt?' on '+esc(fmtDate(d.fetchedAt)):'')+(r.updated_at?'; last repository update '+esc(fmtDate(r.updated_at)):'')+'. Cached for a few minutes.</p>';
 }
 function ghErrorHtml(P,j,status){
  let head='Repository details are not available right now',msg='GitHub could not be reached from the preview service. You can still open the repository directly on GitHub.';
  if(j.error==='not-found'){head='Repository not found';msg='This repository does not exist, or it is private. Private repositories cannot be shown through GitHub\'s public API.'}
  else if(j.error==='rate-limited'){head='GitHub rate limit reached';msg='GitHub is limiting anonymous requests for the moment'+(j.retryAt?' - try again after '+esc(new Date(j.retryAt).toLocaleTimeString([],{hour:'numeric',minute:'2-digit'})):' in a few minutes')+'. The repository link still works.'}
  else if(j.error==='bad-repository'){head='Invalid repository address';msg='The configured GitHub link is not a valid owner/repository pair.'}
  else if(j.error==='network'&&status===404){head='Preview service is offline';msg='The GitHub preview is served by the portfolio\'s own API, which is not reachable here. Open the repository directly on GitHub.'}
  const url=P.repo;
  return '<div class="pv-fb" style="position:static;min-height:380px;border:1px solid var(--line);border-radius:14px;background:var(--card)"><span class="pv-thumb">'+cover(P,true,iconFor(P))+'</span><h3>'+esc(head)+'</h3><p>'+esc(msg)+'</p><div class="pv-fb-acts"><button type="button" class="pv-btn pri" data-pv-retry>Try again</button>'+(url?'<a class="pv-btn" href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">View on GitHub '+MICON.ext+'</a>':'')+'</div></div>';
 }

 /* ---------- ImageGalleryPreview: gallery, zoom, fullscreen ---------- */
 function renderGallery(gen,hostEl){
  const P=state.P,imgs=P.images,host=hostEl||bodyEl;if(!imgs.length){if(host===bodyEl)renderBrief();return}
  state.idx=Math.min(Math.max(state.idx||0,0),imgs.length-1);state.zoom=1;
  host.innerHTML='<div class="gal'+(imgs.length<2?' single':'')+'"><div class="gal-stage" tabindex="0" role="group" aria-label="'+esc(P.title)+' image gallery. Use the left and right arrow keys to change image, plus and minus to zoom."><div class="gal-load" aria-hidden="true"><span class="pv-spin"></span></div><img class="gal-img" alt="" draggable="false" decoding="async">'+(imgs.length>1?'<button type="button" class="gal-nav gal-prev" data-gal-nav="-1" aria-label="Previous image" title="Previous image">'+MICON.chevL+'</button><button type="button" class="gal-nav gal-next" data-gal-nav="1" aria-label="Next image" title="Next image">'+MICON.chevR+'</button>':'')+'<span class="gal-count" aria-live="polite"></span><div class="gal-err" hidden><p>This image could not be loaded.</p><a class="pv-btn" data-gal-orig href="#" target="_blank" rel="noopener noreferrer">Open original '+MICON.ext+'</a></div></div>'+(imgs.length>1?'<div class="gal-thumbs" role="group" aria-label="Choose image">'+imgs.map((u,k)=>'<button type="button" class="gal-th" data-gal-i="'+k+'" aria-label="Show image '+(k+1)+' of '+imgs.length+'"><img src="'+esc(u)+'" alt="" loading="lazy" decoding="async"></button>').join('')+'</div>':'')+'</div>';
  const gal=host.querySelector('.gal'),stage=gal.querySelector('.gal-stage'),img=gal.querySelector('.gal-img'),loadEl=gal.querySelector('.gal-load'),errEl=gal.querySelector('.gal-err'),countEl=gal.querySelector('.gal-count'),orig=gal.querySelector('[data-gal-orig]');
  state.gal={gal:gal,stage:stage,img:img,loadEl:loadEl,errEl:errEl,countEl:countEl,orig:orig};
  img.onload=()=>{if(!state||gen!==state.gen)return;loadEl.hidden=true;errEl.hidden=true};
  img.onerror=()=>{if(!state||gen!==state.gen)return;loadEl.hidden=true;errEl.hidden=false;orig.href=imgs[state.idx]};
  galShow(gen,state.idx,true);
 }
 function galShow(gen,i,force){
  if(!state||!state.gal||gen!==state.gen)return;const imgs=state.P.images,n=imgs.length;i=((i%n)+n)%n;const G=state.gal;
  state.idx=i;G.errEl.hidden=true;const cached=G.img.getAttribute('src')===imgs[i]&&G.img.complete&&G.img.naturalWidth>0;
  if(!cached){G.loadEl.hidden=false}
  G.img.alt=state.P.title+' — image '+(i+1)+' of '+n;
  if(G.img.getAttribute('src')!==imgs[i]||force)G.img.src=imgs[i];
  G.countEl.textContent=String(i+1).padStart(2,'0')+' / '+String(n).padStart(2,'0');
  G.gal.querySelectorAll('.gal-th').forEach((th,k)=>th.setAttribute('aria-current',k===i?'true':'false'));
  // only touch the toolbar while the gallery itself is the visible view (in "Both" mode the bar may still show the live website controls)
  if((state.src==='both'?state.view:state.src)==='image'){
   if(state.bar)state.bar.querySelectorAll('[data-gal-orig]').forEach(a=>{if(a.tagName==='A')a.href=imgs[i]});
   const nz=barEl.querySelector('#pvGalNo');if(nz)nz.textContent=String(i+1);
   const origLink=barEl.querySelector('.pv-open-new');if(origLink)origLink.href=imgs[i];
  }
  if(n>1){const nx=new Image();nx.src=imgs[(i+1)%n]}
 }
 function galZoom(gen,d){
  if(!state||!state.gal||gen!==state.gen)return;const G=state.gal,steps=[1,1.25,1.5,2,2.5,3];
  let k=steps.indexOf(state.zoom);if(k<0)k=0;if(d==='fit'||d===0)k=0;else k=Math.min(steps.length-1,Math.max(0,k+(d>0?1:-1)));
  state.zoom=steps[k];const z=state.zoom;
  if(z<=1){G.stage.classList.remove('zoomed');G.img.style.width='';G.img.style.maxWidth='';G.img.style.maxHeight='';G.img.style.margin=''}
  else{G.stage.classList.add('zoomed');G.img.style.width=(Math.round(z*100))+'%';G.img.style.maxWidth='none';G.img.style.maxHeight='none';G.img.style.height='auto';G.img.style.margin='auto'}
  const lab=barEl.querySelector('#pvZoomV');if(lab)lab.textContent=Math.round(z*100)+'%';
 }

 /* ---------- PDFPreview: embedded PDF with page + zoom controls ---------- */
 const PDF_ZOOMS=['page-fit','50','75','100','125','150','200'];
 function pdfLabel(){const z=state.pdfZoom;return z==='page-fit'?'Fit':z+'%'}
 function pdfSrc(){const base=String(state.P.pdf||state.P.doc||'').split('#')[0];return base+'#page='+state.pdfPage+'&zoom='+state.pdfZoom+'&view=FitH&navpanes=0'}
 function renderPdf(gen,opts){
  opts=opts||{};const P=state.P,url=P.pdf||P.doc;state.pdfPage=1;state.pdfZoom='page-fit';
  bodyEl.innerHTML='<div class="pv-stage-wrap"><div class="pv-loading" role="status"><span class="pv-spin" aria-hidden="true"></span><div class="pv-skel" aria-hidden="true"><i></i><i></i><i></i><i></i></div><p>Loading PDF…</p></div><div class="pv-device"><iframe class="pv-frame" title="'+esc(P.title)+' — PDF preview" tabindex="-1"></iframe></div><div class="pv-fb" hidden><span class="pv-thumb">'+cover(P,true,iconFor(P))+'</span><h3>This PDF could not be displayed inline</h3><p>The document\'s host may not allow inline embedding, or the file may be unreachable. You can still open or download the file directly.</p><div class="pv-fb-acts"><button type="button" class="pv-btn pri" data-pv-retry>Try again</button><a class="pv-btn" href="'+esc(url)+'" download target="_blank" rel="noopener noreferrer">Download PDF</a><a class="pv-btn" href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">Open in new tab '+MICON.ext+'</a></div></div></div>';
  const wrap=bodyEl.querySelector('.pv-stage-wrap'),loadEl=wrap.querySelector('.pv-loading'),iframe=wrap.querySelector('.pv-frame'),fb=wrap.querySelector('.pv-fb');
  state.pdf={iframe:iframe,loadEl:loadEl,fb:fb,gen:gen};
  const live=function(){return !!state&&gen===state.gen};
  state.cleanup.push(()=>{if(state&&state.pdfTimer){clearTimeout(state.pdfTimer);state.pdfTimer=0}});
  function fail(){if(!live())return;if(state.pdfTimer){clearTimeout(state.pdfTimer);state.pdfTimer=0}loadEl.hidden=true;try{iframe.src='about:blank'}catch(_){}fb.hidden=false}
  state.pdf.fail=fail;
  function start(){if(!live())return;loadEl.hidden=false;fb.hidden=true;if(state.pdfTimer)clearTimeout(state.pdfTimer);
   state.pdfTimer=setTimeout(()=>{if(live()&&!state.pdfLoaded)fail()},12000);
   iframe.onload=()=>{if(!live())return;state.pdfLoaded=true;if(state.pdfTimer)clearTimeout(state.pdfTimer);loadEl.hidden=true};
   iframe.onerror=()=>{if(live())fail()};
   iframe.src=pdfSrc();
  }
  state.pdf.start=start;state.pdfLoaded=false;
  if(opts.skipCheck){start();return}
  siteCheck(url).then(chk=>{if(!live())return;
   // a PDF host that refuses framing (e.g. raw.githubusercontent.com sends X-Frame-Options: deny) goes straight to the fallback card
   if(chk&&(chk.embeddable==='no'||(chk.reachable===false&&chk.reason!=='content-type'))){fail();return}
   start()
  });
 }
 function pdfSet(gen,patch){
  if(!state||!state.pdf||gen!==state.gen)return;Object.assign(state,patch);
  // pages go 1..999, zoom cycles through PDF_ZOOMS
  if(state.pdfPage<1)state.pdfPage=1;if(state.pdfPage>999)state.pdfPage=999;
  const i=PDF_ZOOMS.indexOf(state.pdfZoom);if(i<0)state.pdfZoom='page-fit';
  renderBar();const p=state.pdf;if(p.fb.hidden){p.loadEl.hidden=false;if(p.iframe.getAttribute('src')!=='about:blank'){p.iframe.src=pdfSrc()}}
 }

 /* ---------- Document + Project brief ---------- */
 function renderDoc(gen){
  const P=state.P,url=P.doc;
  bodyEl.innerHTML='<div class="pv-doc"><div class="pv-card"><span class="pv-thumb">'+cover(P,true,iconFor(P))+'</span><p class="pj-cat">'+esc(host(url)||'Document')+'</p><h3>'+esc(P.title)+'</h3><p>This document opens in its own tab, where Google Docs, Notion and similar services can display it best.</p><div class="pv-fb-acts"><a class="pv-btn pri" href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">Open document '+MICON.ext+'</a></div></div></div>';
 }
 function renderBrief(gen){
  const P=state.P, chips=P.tech.map(t=>'<span class="pj-chip">'+esc(t)+'</span>').join('');
  const coverHtml='<div class="pv-brief-cv"><span class="pj-cicon">'+iconFor(P)+'</span></div>'+(P.preview?'<img src="'+esc(P.preview)+'" alt="" loading="lazy" decoding="async" onerror="this.remove()">':'');
  bodyEl.innerHTML='<div class="pv-briefwrap"><div class="pv-brief-cover"><span class="pj-vtop" style="position:relative"><i class="pj-vd"></i><i class="pj-vd"></i><i class="pj-vd"></i><span class="pj-vname">'+esc(P.statusLabel)+'</span></span>'+coverHtml+'<span class="pj-vfoot" style="position:relative"><i></i><i></i><i></i></span></div><div class="pv-brief-info"><span class="pj-cat">'+esc(P.category||'Project brief')+'</span><h3>'+esc(P.title)+'</h3>'+(P.statusLabel?'<p style="margin-bottom:12px"><span class="pj-status s-'+esc(P.status)+'">'+esc(P.statusLabel)+'</span></p>':'')+'<p>'+esc(P.summary||'')+'</p>'+(P.details?'<p class="pj-det"><b>Stack &amp; scope</b>'+esc(P.details)+'</p>':'')+(chips?'<div class="pj-chips" style="margin:0 0 16px">'+chips+'</div>':'')+'<p style="color:var(--mut);font-size:.9rem">'+(has(P)?'':'No public demo, repository or document is linked for this project yet. ')+'Want to know more about how it was built?</p><div class="pv-fb-acts" style="justify-content:flex-start"><button type="button" class="pv-btn pri" data-pv-ask>Ask Kookie about this project</button><a class="pv-btn" href="/connect">Get in touch '+MICON.ext+'</a></div></div></div>';
 }

 /* ---------- modal chrome: toolbar, footer, source tabs ---------- */
 function hlUrl(u){return host(u)||String(u||'')}
 /* auto-rotation between the live website frame and the screenshot gallery ("Both" tab) */
 function rotLabel(){
  if(!state)return '';
  if(state.rotPaused)return 'Paused';
  const n=state.P.images.length;
  if(state.view==='website')return 'Live \u2192 Images';
  return (state.idx+1<n)?'Image '+(state.idx+1)+' \u2192 '+(state.idx+2):'Images \u2192 Live';
 }
 function rotHtml(){
  if(!state||state.src!=='both')return '';
  const paused=state.rotPaused,ms=state.view==='website'?ROT.live:ROT.image;
  return '<span class="pv-rot'+(paused?' paused':'')+'"><button type="button" class="pv-ic pv-rotbtn" data-pv-rot aria-pressed="'+paused+'" aria-label="'+(paused?'Start auto-rotation through live site and images':'Pause auto-rotation')+'" title="'+(paused?'Play':'Pause')+' auto-rotation">'+(paused?MICON.play:MICON.pause)+'</button><span class="pv-rotmeta"><span class="pv-rotlbl">'+esc(rotLabel())+'</span><span class="pv-rottrack" aria-hidden="true"><i class="pv-rotfill'+(paused?' paused':'')+'" style="animation-duration:'+ms+'ms"></i></span></span></span>';
 }
 function renderBar(){
  const tab=state.src,s=tab==='both'?state.view:tab,P=state.P;let h='';
  if(s==='website'||s==='github'||s==='pdf'){
   const url=s==='github'?ghUrl(P.gh.full):(s==='pdf'?(P.pdf||P.doc):P.live);
   h+='<span class="pv-dots" aria-hidden="true"><i></i><i></i><i></i></span>';
   h+='<button type="button" class="pv-ic" data-pv-reload aria-label="Reload preview" title="Reload preview">'+MICON.refresh+'</button>';
   h+='<div class="pv-url" title="'+esc(url)+'">'+MICON.lock+'<span>'+esc(hlUrl(url))+'</span></div>';
   if(s==='website')h+='<span class="pv-dev" role="group" aria-label="Preview width">'+[['desk','Desktop'],['tab','Tablet'],['phone','Phone']].map(d=>'<button type="button" class="pv-ic'+(state.dev===d[0]?' on':'')+'" data-pv-dev="'+d[0]+'" aria-pressed="'+(state.dev===d[0])+'" aria-label="'+d[1]+' width" title="'+d[1]+'">'+MICON[d[0]]+'</button>').join('')+'</span>';
   if(s==='pdf'){h+='<span class="pv-pg" role="group" aria-label="PDF pages"><button type="button" class="pv-ic" data-pdf-page="-1" aria-label="Previous page" title="Previous page"'+(state.pdfPage<=1?' disabled':'')+'>\u2039</button><span class="pv-pgv" aria-live="polite">Page '+state.pdfPage+'</span><button type="button" class="pv-ic" data-pdf-page="1" aria-label="Next page" title="Next page">\u203a</button></span>';
    h+='<span class="pv-pg" role="group" aria-label="PDF zoom"><button type="button" class="pv-ic" data-pdf-zoom="-1" aria-label="Zoom out" title="Zoom out"'+(PDF_ZOOMS.indexOf(state.pdfZoom)<=0?' disabled':'')+'>\u2212</button><span class="pv-pgv" aria-live="polite">'+esc(pdfLabel())+'</span><button type="button" class="pv-ic" data-pdf-zoom="1" aria-label="Zoom in" title="Zoom in"'+(PDF_ZOOMS.indexOf(state.pdfZoom)>=PDF_ZOOMS.length-1?' disabled':'')+'>+</button><button type="button" class="pv-txt" data-pdf-zoom="fit" aria-label="Fit page" title="Fit page">Fit</button></span>';}
   h+=rotHtml();
   h+='<span class="pv-sp"></span><button type="button" class="pv-ic" data-pv-fs aria-label="'+(state.fs?'Exit fullscreen preview':'Fullscreen preview')+'" aria-pressed="'+state.fs+'" title="Fullscreen">'+(state.fs?MICON.shrink:MICON.fs)+'</button>';
   h+=s==='pdf'?'<a class="pv-open-new" href="'+esc(url)+'" download target="_blank" rel="noopener noreferrer">Download PDF '+MICON.ext+'</a>':'<a class="pv-open-new" href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">Open in new tab '+MICON.ext+'</a>';
  }else if(s==='image'){
   h+='<span class="pv-dots" aria-hidden="true"><i></i><i></i><i></i></span><div class="pv-url"><span>'+esc(P.title)+' \u00b7 image <b id="pvGalNo">'+(state.idx+1)+'</b> of '+P.images.length+'</span></div>';
   if(P.images.length>1)h+='<span class="pv-pg" role="group" aria-label="Image"><button type="button" class="pv-ic" data-gal-step="-1" aria-label="Previous image" title="Previous image">\u2039</button><button type="button" class="pv-ic" data-gal-step="1" aria-label="Next image" title="Next image">\u203a</button></span>';
   h+='<span class="pv-pg" role="group" aria-label="Zoom"><button type="button" class="pv-ic" data-gal-zoom="-1" aria-label="Zoom out" title="Zoom out">\u2212</button><span class="pv-pgv" id="pvZoomV" aria-live="polite">100%</span><button type="button" class="pv-ic" data-gal-zoom="1" aria-label="Zoom in" title="Zoom in">+</button><button type="button" class="pv-txt" data-gal-zoom="0" aria-label="Reset zoom" title="Reset zoom">Reset</button></span>';
   h+=rotHtml();
   h+='<span class="pv-sp"></span><button type="button" class="pv-ic" data-pv-fs aria-label="'+(state.fs?'Exit fullscreen preview':'Fullscreen preview')+'" aria-pressed="'+state.fs+'" title="Fullscreen">'+(state.fs?MICON.shrink:MICON.fs)+'</button><a class="pv-open-new" href="'+esc(P.images[state.idx])+'" target="_blank" rel="noopener noreferrer">Open original '+MICON.ext+'</a>';
  }else if(s==='doc'){
   h+='<span class="pv-dots" aria-hidden="true"><i></i><i></i><i></i></span><div class="pv-url">'+MICON.lock+'<span>'+esc(host(P.doc)||'document')+'</span></div><span class="pv-sp"></span><button type="button" class="pv-ic" data-pv-fs aria-label="'+(state.fs?'Exit fullscreen preview':'Fullscreen preview')+'" aria-pressed="'+state.fs+'" title="Fullscreen">'+(state.fs?MICON.shrink:MICON.fs)+'</button><a class="pv-open-new" href="'+esc(P.doc)+'" target="_blank" rel="noopener noreferrer">Open document '+MICON.ext+'</a>';
  }
  barEl.innerHTML=h;barEl.hidden=!h;
 }
 function renderFoot(){
  const P=state.P,tab=state.src,s=tab==='both'?state.view:tab,parts=[];
  const srcTxt={website:'Viewer: live website embedded in a sandboxed frame',github:'Viewer: GitHub repository details + README',image:'Viewer: image gallery',pdf:'Viewer: embedded PDF',doc:'Viewer: document link',brief:'Viewer: project brief'};
  if(tab==='both'){
   const alt=[];if(P.gh)alt.push('<a href="'+esc(P.repo)+'" target="_blank" rel="noopener noreferrer">Source on GitHub '+MICON.ext+'</a>');if(P.live)alt.push('<a href="'+esc(P.live)+'" target="_blank" rel="noopener noreferrer">Open live site '+MICON.ext+'</a>');
   parts.push('<span>Viewer: live site + screenshots, rotating automatically \u00b7 click inside to pause</span>');
   parts.push('<span class="pv-fsp"></span>'+alt.join('<span aria-hidden="true"> \u00b7 </span>'));
   footEl.innerHTML=parts.join('');footEl.hidden=!parts.length;return;
  }
  parts.push('<span>'+esc(srcTxt[s]||'')+'</span>');
  if(s==='github'||s==='website'){
   const alt=[];if(P.gh&&s!=='github')alt.push('<a href="'+esc(P.repo)+'" target="_blank" rel="noopener noreferrer">GitHub repository '+MICON.ext+'</a>');if(P.live&&s!=='website')alt.push('<a href="'+esc(P.live)+'" target="_blank" rel="noopener noreferrer">Live site '+MICON.ext+'</a>');if(P.gh&&s==='website')alt.push('<a href="'+esc(P.repo)+'" target="_blank" rel="noopener noreferrer">Source on GitHub '+MICON.ext+'</a>');
   if(s==='website')parts.push('<span>If embedding is refused by the site, a thumbnail fallback appears automatically.</span>');
   if(alt.length)parts.push('<span class="pv-fsp"></span>'+alt.join('<span aria-hidden="true"> \u00b7 </span>'));
  }else if(s==='pdf'||s==='doc'){
   parts.push('<span class="pv-fsp"></span><a href="'+esc(P.pdf||P.doc)+'"'+(s==='pdf'?' download':'')+' target="_blank" rel="noopener noreferrer">'+(s==='pdf'?'Download PDF':'Open document')+' '+MICON.ext+'</a>');
  }else if(s==='image'){
   parts.push('<span class="pv-fsp"></span><span>Use \u2190 \u2192 to browse, + \u2212 to zoom</span>');
  }
  footEl.innerHTML=parts.join('');footEl.hidden=!parts.length;
 }
 function setFs(v){if(!state)return;state.fs=!!v;root.classList.toggle('pv-full',state.fs);renderBar()}
 /* rotation timers: hold while paused, tab hidden, or reduced-motion is requested (until the visitor presses play) */
 function clearRot(){if(state&&state.rotTimer){clearTimeout(state.rotTimer);state.rotTimer=0}}
 function rotHold(){return !state||state.src!=='both'||state.rotPaused||document.visibilityState==='hidden'}
 function syncRotUI(){
  if(!state)return;const b=barEl.querySelector('[data-pv-rot]');if(!b)return;
  const paused=state.rotPaused;
  b.innerHTML=paused?MICON.play:MICON.pause;
  b.setAttribute('aria-pressed',String(paused));
  b.setAttribute('aria-label',paused?'Start auto-rotation through live site and images':'Pause auto-rotation');
  b.title=(paused?'Play':'Pause')+' auto-rotation';
  const wrap=b.closest('.pv-rot');if(wrap)wrap.classList.toggle('paused',paused);
  const l=barEl.querySelector('.pv-rotlbl');if(l)l.textContent=rotLabel();
  const f=barEl.querySelector('.pv-rotfill');
  if(f){
   f.classList.toggle('paused',paused);
   // restart the progress bar from zero for the new turn; the duration must be re-applied after the shorthand reset
   if(!paused){f.style.animation='none';void f.offsetWidth;f.style.animation=''}
   f.style.animationDuration=(state.view==='website'?ROT.live:ROT.image)+'ms';
  }
 }
 function scheduleRotate(gen){
  if(!state||state.src!=='both'||gen!==state.gen)return;
  clearRot();syncRotUI();
  if(rotHold())return;
  const d=state.view==='website'?ROT.live:ROT.image;
  state.rotTimer=setTimeout(()=>{if(!state)return;state.rotTimer=0;if(state.src!=='both'||gen!==state.gen)return;advanceRot()},d);
 }
 function advanceRot(){
  if(!state||state.src!=='both'||!state.panes)return;
  const n=state.P.images.length;
  if(state.view==='website'){state.idx=Math.min(state.idx||0,n-1);setView('image')}
  else{const nx=(state.idx||0)+1;if(nx>=n){state.idx=0;setView('website')}else{state.idx=nx;setView('image')}}
 }
 function setView(v){
  if(!state||state.src!=='both'||!state.panes||(v!=='website'&&v!=='image'))return;
  state.view=v;
  Object.keys(state.panes).forEach(k=>{state.panes[k].hidden=k!==v});
  renderBar();renderFoot();
  if(v==='image'&&state.gal){if(state.zoom!==1)galZoom(state.gen,0);galShow(state.gen,state.idx,true)}
  scheduleRotate(state.gen);
 }
 function rotPause(p,byUser){
  if(!state||state.src!=='both')return;
  state.rotPaused=!!p;if(byUser)state.rotUser=true;
  scheduleRotate(state.gen);
 }
 function render(opts){
  opts=opts||{};const tab=state.src,P=state.P,s=tab==='both'?state.view:tab;
  // cancel any in-flight work from the previous view
  state.gen++;const gen=state.gen;cleanup();
  state.bar=null;state.panes=null;state.rotRestart=null;
  srcEl.querySelectorAll('[data-pv-src]').forEach(b=>{const on=b.getAttribute('data-pv-src')===tab;b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))});
  barEl.innerHTML='';renderBar();renderFoot();
  barEl.hidden=false;
  bodyEl.className='pv-body pv-'+(tab==='both'?'both':s);bodyEl.scrollTop=0;
  state.frameLoaded=false;state.pdfLoaded=false;state.fbShown=false;
  if(tab==='both'&&P.live&&P.images.length){
   // live frame and gallery live side by side; rotation only toggles which one is visible, so the site keeps its loaded state
   bodyEl.innerHTML='<div class="pv-panes"><div class="pv-pane pv-pane-web" data-pane="website"'+(state.view==='website'?'':' hidden')+'></div><div class="pv-pane pv-pane-img" data-pane="image"'+(state.view==='image'?'':' hidden')+'></div></div>';
   state.panes={website:bodyEl.querySelector('[data-pane="website"]'),image:bodyEl.querySelector('[data-pane="image"]')};
   state.cleanup.push(clearRot);
   state.rotRestart=function(){if(state&&state.src==='both'&&state.view==='website')scheduleRotate(state.gen)};
   renderGallery(gen,state.panes.image);
   renderWebsite(gen,{skipCheck:opts.fresh&&!opts.recheck},state.panes.website);
   if(state.view==='image'&&state.gal)galShow(gen,state.idx,true);
   scheduleRotate(gen);
   return;
  }
  if(s==='website')renderWebsite(gen,{skipCheck:opts.fresh&&!opts.recheck});
  else if(s==='github')renderGithub(gen,opts);
  else if(s==='image')renderGallery(gen);
  else if(s==='pdf')renderPdf(gen,{skipCheck:opts.fresh});
  else if(s==='doc')renderDoc(gen);
  else renderBrief(gen);
 }
 function cleanup(){if(!state)return;state.cleanup.forEach(f=>{try{f()}catch(_){}});state.cleanup=[];if(state.frameTimer){clearTimeout(state.frameTimer);state.frameTimer=0}if(state.pdfTimer){clearTimeout(state.pdfTimer);state.pdfTimer=0}if(state.rotTimer){clearTimeout(state.rotTimer);state.rotTimer=0}}

 /* ---------- open / close / focus / keys ---------- */
 function focusables(){return Array.from(dlg.querySelectorAll('a[href],button:not([disabled]),iframe,input,select,textarea,[tabindex]:not([tabindex="-1"])')).filter(el=>el.offsetParent!==null||el.tagName==='IFRAME')}
 function onKey(e){
  if(!state)return;
  if(e.key==='Escape'){e.preventDefault();e.stopPropagation();if(state.fs)setFs(false);else close();return}
  if(e.key==='Tab'){const f=focusables();if(!f.length)return;const first=f[0],last=f[f.length-1],a=document.activeElement;if(e.shiftKey){if(a===first||!dlg.contains(a)){e.preventDefault();last.focus()}}else{if(a===last||!dlg.contains(a)){e.preventDefault();first.focus()}}return}
  const t=e.target,typing=t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'||t.tagName==='SELECT'),view=state.src==='both'?state.view:state.src;
  if(view==='image'&&state.gal&&!typing){
   if(e.key==='ArrowLeft'){e.preventDefault();e.stopPropagation();galShow(state.gen,state.idx-1)}
   else if(e.key==='ArrowRight'){e.preventDefault();e.stopPropagation();galShow(state.gen,state.idx+1)}
   else if(e.key==='Home'){e.preventDefault();galShow(state.gen,0)}
   else if(e.key==='End'){e.preventDefault();galShow(state.gen,state.P.images.length-1)}
   else if(e.key==='+'||e.key==='='){e.preventDefault();galZoom(state.gen,1)}
   else if(e.key==='-'||e.key==='_'){e.preventDefault();galZoom(state.gen,-1)}
   else if(e.key==='0'){e.preventDefault();galZoom(state.gen,0)}
  }else if(view==='pdf'&&state.pdf&&!typing){
   if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();e.stopPropagation();pdfSet(state.gen,{pdfPage:state.pdfPage-1})}
   else if(e.key==='ArrowRight'||e.key==='PageDown'){e.preventDefault();e.stopPropagation();pdfSet(state.gen,{pdfPage:state.pdfPage+1})}
   else if(e.key==='+'||e.key==='='){e.preventDefault();pdfSet(state.gen,{pdfZoom:PDF_ZOOMS[Math.min(PDF_ZOOMS.length-1,Math.max(0,PDF_ZOOMS.indexOf(state.pdfZoom)+1))]})}
   else if(e.key==='-'){e.preventDefault();pdfSet(state.gen,{pdfZoom:PDF_ZOOMS[Math.max(0,PDF_ZOOMS.indexOf(state.pdfZoom)-1)]})}
  }
 }
 function open(item,opener){
  if(!item)return;const P=fromItem(item);if(!P)return;if(state)close(true);
  // when a project has both a live site and screenshots the header offers Live | Images | Both (Both rotates on a timer)
  const both=!!(P.live&&P.images.length&&P.embed!==false);
  const srcs=[];
  if(P.live)srcs.push(['website','Live']);
  if(P.images.length)srcs.push(['image',P.images.length>1?'Images ('+P.images.length+')':'Images']);
  if(both)srcs.push(['both','Both']);
  if(P.gh)srcs.push(['github','GitHub']);
  if(P.pdf)srcs.push(['pdf','PDF']);
  if(P.doc&&!P.pdf)srcs.push(['doc','Document']);
  if(!srcs.length)srcs.push(['brief','Project brief']);
  let src='';
  if(both){const pref=loadPref();src=(pref==='website'||pref==='image'||pref==='both')?pref:'both'}
  else{src=P.type;if(!srcs.some(s=>s[0]===src))src=srcs.length?srcs[0][0]:'';if(src==='website'&&P.embed===false&&srcs.some(s=>s[0]==='image'))src='image'}
  state={P:P,item:item,src:src,srcs:srcs,both:both,view:src==='image'?'image':'website',gen:0,dev:'desk',idx:0,zoom:1,pdfPage:1,pdfZoom:'page-fit',fs:false,cleanup:[],timers:[],frameLoaded:false,pdfLoaded:false,gal:null,frame:null,pdf:null,bar:null,fbShown:false,panes:null,rotTimer:0,rotPaused:src==='both'&&REDUCE,rotUser:false,rotRestart:null};
  lastFocus=opener||document.activeElement;
  if(openT){clearTimeout(openT);openT=0}
  titleEl.textContent=P.title;
  srcEl.innerHTML=srcs.length>1?srcs.map(s=>'<button type="button" class="pv-tab" data-pv-src="'+s[0]+'">'+esc(s[1])+'</button>').join(''):'';
  srcEl.hidden=srcs.length<2;
  root.classList.remove('pv-full','on');root.hidden=false;document.body.classList.add('pv-open');
  inertDone=INERT.map(sel=>document.querySelector(sel)).filter(Boolean);inertDone.forEach(el=>{el.inert=true});
  document.addEventListener('keydown',onKey,true);
  render();
  openT=setTimeout(()=>{openT=0;root.classList.add('on');try{dlg.focus({preventScroll:true})}catch(_){dlg.focus()}},20);
 }
 function close(immediate){
  if(!state)return;const st=state;
  if(openT){clearTimeout(openT);openT=0}
  st.cleanup.forEach(f=>{try{f()}catch(_){}});
  state=null;
  try{st.frame&&st.frame.iframe&&st.frame.iframe.removeAttribute('src')}catch(_){}
  document.removeEventListener('keydown',onKey,true);
  inertDone.forEach(el=>{try{el.inert=false}catch(_){}});inertDone=[];
  root.classList.remove('on','pv-full');document.body.classList.remove('pv-open');
  if(closeT){clearTimeout(closeT);closeT=0}
  const fin=()=>{closeT=0;if(state)return;root.hidden=true;bodyEl.innerHTML='';barEl.innerHTML='';footEl.innerHTML='';barEl.hidden=true;footEl.hidden=true;const lf=lastFocus;lastFocus=null;if(lf&&document.contains(lf)){try{lf.focus({preventScroll:true})}catch(_){}}};
  if(immediate)fin();else closeT=setTimeout(fin,200);
 }

 /* ---------- source tabs (Live / Images / Both / GitHub / PDF / Document) ---------- */
 function switchTab(id,persist){
  if(!state||!id||!state.srcs.some(s=>s[0]===id))return false;
  if(id===state.src)return false;
  if(state.both&&persist&&(id==='website'||id==='image'||id==='both'))savePref(id);
  state.src=id;
  if(id==='website'||id==='image'||id==='both')state.view=id==='image'?'image':'website';
  if(id==='both'){state.rotPaused=!!REDUCE;state.rotUser=false;state.idx=0}
  render();
  return true;
 }

 /* ---------- clicks inside the modal ---------- */
 root.addEventListener('click',e=>{
  if(!state)return;const t=e.target;
  if(t.closest('[data-pv-close]')){e.preventDefault();if(state.fs&&t.closest('.pv-back'))setFs(false);else close();return}
  const src=t.closest('[data-pv-src]');if(src){const id=src.getAttribute('data-pv-src');if(id&&switchTab(id,true)){const b=srcEl.querySelector('[data-pv-src="'+id+'"]');if(b)b.focus()}return}
  if(t.closest('[data-pv-fs]')){setFs(!state.fs);return}
  if(t.closest('[data-pv-rot]')){rotPause(!state.rotPaused,true);const b=barEl.querySelector('[data-pv-rot]');if(b)b.focus();return}
  const dev=t.closest('[data-pv-dev]');if(dev){const d=dev.getAttribute('data-pv-dev');if(d&&state.frame){state.dev=d;state.frame.wrap.setAttribute('data-dev',d);renderBar();const b=barEl.querySelector('[data-pv-dev="'+d+'"]');if(b)b.focus()}return}
  if(t.closest('[data-pv-reload]')){const s=state.src==='both'?state.view:state.src;if(s==='website'&&state.frameReload){state.frameLoaded=false;state.fbShown=false;const wrapEl=state.frame.wrap;if(wrapEl){const l=wrapEl.querySelector('.pv-loading');if(l)l.hidden=false;const f=wrapEl.querySelector('.pv-fb');if(f)f.hidden=true}state.frameReload(true);if(state.src==='both')scheduleRotate(state.gen)}else if(s==='github'){render({fresh:true})}else if(s==='pdf'){render({fresh:true})}return}
  const sw=t.closest('[data-pv-switch]');if(sw){const id=sw.getAttribute('data-pv-switch');if(id&&switchTab(id,false)){const b=srcEl.querySelector('[data-pv-src="'+id+'"]');if(b)b.focus()}return}
  const rt=t.closest('[data-pv-retry]');if(rt){const s=state.src==='both'?state.view:state.src;if(s==='website'){state.fbShown=false;if(state.src==='both'){state.rotPaused=!!REDUCE;state.rotUser=false}render()}else render({fresh:true});return}
  const pg=t.closest('[data-pdf-page]');if(pg&&state.pdf){pdfSet(state.gen,{pdfPage:state.pdfPage+Number(pg.getAttribute('data-pdf-page'))});return}
  const pz=t.closest('[data-pdf-zoom]');if(pz&&state.pdf){const v=pz.getAttribute('data-pdf-zoom');if(v==='fit'){pdfSet(state.gen,{pdfZoom:'page-fit'})}else{const i=PDF_ZOOMS.indexOf(state.pdfZoom);pdfSet(state.gen,{pdfZoom:PDF_ZOOMS[Math.min(PDF_ZOOMS.length-1,Math.max(0,i+Number(v)))]})}return}
  const step=t.closest('[data-gal-step]');if(step&&state.gal){galShow(state.gen,state.idx+Number(step.getAttribute('data-gal-step')));return}
  const nav=t.closest('[data-gal-nav]');if(nav&&state.gal){galShow(state.gen,state.idx+Number(nav.getAttribute('data-gal-nav')));return}
  const th=t.closest('[data-gal-i]');if(th&&state.gal){galShow(state.gen,Number(th.getAttribute('data-gal-i')));return}
  const gz=t.closest('[data-gal-zoom]');if(gz&&state.gal){galZoom(state.gen,Number(gz.getAttribute('data-gal-zoom')));return}
  if(t.closest('[data-pv-ask]')){close(true);setTimeout(()=>{if(typeof openAgent==='function')openAgent()},60);return}
 });
 // taps on the dark backdrop outside the dialog close the preview (the dimmed .pv-back layer handles it via [data-pv-close])
 root.addEventListener('pointerdown',e=>{if(state&&e.target===root.querySelector('.pv-back')){}});
 // "Both" mode: touching the preview content or tabbing into the gallery hands control to the visitor (rotation pauses until play is pressed)
 bodyEl.addEventListener('pointerdown',e=>{if(state&&state.src==='both'&&state.panes&&!state.rotPaused&&e.target.closest('.pv-panes'))rotPause(true,false)},true);
 bodyEl.addEventListener('focusin',e=>{if(state&&state.src==='both'&&state.panes&&!state.rotPaused&&e.target.closest&&e.target.closest('.pv-pane-img'))rotPause(true,false)});
 // a background tab does not burn the live/screenshot turn; resume with a full turn when the visitor returns
 document.addEventListener('visibilitychange',()=>{if(state&&state.src==='both')scheduleRotate(state.gen)});
 // clicking inside the embedded site moves keyboard focus into the iframe (window blur): treat that as taking control too
 window.addEventListener('blur',()=>{if(state&&state.src==='both'&&state.panes&&!state.rotPaused&&document.activeElement&&document.activeElement.tagName==='IFRAME')rotPause(true,false)});
 // global delegation: project cards, Preview buttons and PDF rows open the modal with the right item
 document.addEventListener('click',e=>{
  const b=e.target.closest&&e.target.closest('[data-pv-open]');
  if(b){const pj=b.closest('.pj'),secId=pj&&pj.getAttribute('data-sec');const sec=S.find(x=>x.id===secId);const it=sec&&sec.items&&sec.items[Number(b.getAttribute('data-pv-open'))];if(it){e.preventDefault();open(it,b)}return}
  const l=e.target.closest&&e.target.closest('[data-pv-item]');
  if(l){const parts=l.getAttribute('data-pv-item').split(':');const sec=S.find(x=>x.id===parts[0]);const it=sec&&sec.items&&sec.items[Number(parts[1])];if(it){e.preventDefault();open(it,l)}}
 });

 return {meta:meta,has:has,host:host,keyOf:keyOf,open:open,close:close,icon:function(t){return TYPE_ICON[t]||MICON.file},mdToHtml:mdToHtml,safeLink:mdUrl,fromItem:fromItem,isOpen:function(){return !!state},state:function(){return state},_fallbackHtml:fallbackHtml,_mdInline:mdInline,_imgUrl:isImgUrl,_rot:ROT,_setRotation:function(o){if(o&&typeof o==='object'){if(+o.live>0)ROT.live=+o.live;if(+o.image>0)ROT.image=+o.image}}};
})();

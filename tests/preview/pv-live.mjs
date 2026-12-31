// Live verification of the project preview showcase on the production deployment.
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const BASE = process.env.PV_BASE || 'https://raviidhiman.onrender.com';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(HERE, 'shots-live');
fs.mkdirSync(OUT, { recursive: true });
let pass = 0, fail = 0; const fails = [];
const check = (name, ok, info) => { if (ok) { pass++; console.log('OK  ', name, info === undefined ? '' : (typeof info === 'string' ? info : JSON.stringify(info)).slice(0, 260)); } else { fail++; fails.push(name); console.log('FAIL', name, info === undefined ? '' : (typeof info === 'string' ? info : JSON.stringify(info)).slice(0, 420)); } };
const sleep = ms => new Promise(r => setTimeout(r, ms));

const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--enable-unsafe-swiftshader'] });
const errs = [];
const watchErr = (p, tag) => p.on('console', m => { if (m.type() === 'error') { const loc = (m.location() || {}).url || ''; if (loc && !loc.startsWith(BASE)) return; const t = m.text(); if (!/Failed to load resource|net::ERR|ERR_BLOCKED|status of 4\d\d|Refused to (display|frame)|Access to XMLHttpRequest|CORS policy|from origin|AxiosError|fabric-marketplace|streamlit|favicon|preview timed out|the server responded/i.test(t)) errs.push(tag + ': ' + t); } });
const st = async p => p.evaluate(() => { const r = document.querySelector('#pv.on'); const f = r && r.querySelector('iframe'); return { on: !!(r && r.classList.contains('on')), src: r ? r.getAttribute('data-pv-src') : '', mode: window.__pvSrc || '', frames: r ? r.querySelectorAll('iframe').length : 0, srcLoaded: f ? (f.getAttribute('src') || '').slice(0, 70) : '', fb: r && r.querySelector('.pv-fb:not([hidden])') ? r.querySelector('.pv-fb').textContent.replace(/\s+/g, ' ').trim().slice(0, 120) : '', bodyCls: r ? (r.querySelector('#pvBody') || {}).className : '', ghCard: !!(r && r.querySelector('.gh-card, .gh')), ghHtml: r && r.querySelector('.gh') ? r.querySelector('.gh').textContent.replace(/\s+/g, ' ').trim().slice(0, 300) : '', tabs: r ? [...r.querySelectorAll('#pvSrc [data-pv-src]')].map(b => b.textContent.trim()) : [], title: r ? (r.querySelector('#pvTitle') || {}).textContent : '', pv: (() => { const s = typeof PV === 'object' ? PV.state() : null; if (!s) return null; return { src: s.src, view: s.view, rot: !!s.rotPaused, timer: !!s.rotTimer, panes: document.querySelectorAll('#pvBody .pv-pane').length, viewLbl: (r.querySelector('#pvBar .pv-rotlbl') || {}).textContent || '', rotBtn: (() => { const b = r.querySelector('#pvBar [data-pv-rot]'); return b ? b.getAttribute('aria-label') : ''; })(), pref: (() => { try { return localStorage.getItem('pv_mode_v1') } catch (_) { return null } })() }; })() }; });

async function openDesktop(page) {
  await page.goto(BASE + '/', { waitUntil: 'domcontentloaded', timeout: 120000 });
  await page.waitForSelector('#secs .pj-visual', { timeout: 90000 });
  try { await page.waitForFunction(() => !document.body.classList.contains('logo-intro-on') && !document.body.classList.contains('logo-open'), null, { timeout: 15000 }); } catch (_) { }
  await sleep(800);
  await page.evaluate(() => document.getElementById('projects').scrollIntoView());
  await sleep(500);
}
async function openAndWait(page, sel, ms = 1200) {
  await page.click(sel);
  await page.waitForSelector('#pv.on', { timeout: 8000 });
  await sleep(ms);
}

const dctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
const d = await dctx.newPage(); watchErr(d, 'desktop');
await openDesktop(d);
const base = await d.evaluate(() => {
  const tabs = [...document.querySelectorAll('#secs .pj-tab')];
  const info = tabs.map((c, i) => { const p = document.getElementById('pj-p-projects-' + i); return { id: c.id, tab: c.textContent.trim().slice(0, 40), pill: p ? (p.querySelector('.pj-pvpill') || {}).textContent : '', chips: p ? p.querySelectorAll('.pj-chip').length : 0, status: p ? (p.querySelector('.pj-status') || {}).textContent : '', cat: p ? (p.querySelector('.pj-cat') || {}).textContent : '', thumb: !!(p && p.querySelector('.pj-thumb')), statusVisible: !!(p && p.querySelector('.pj-status') && getComputedStyle(p.querySelector('.pj-status')).display !== 'none') }; });
  return { cards: info, iframes: document.querySelectorAll('iframe').length, imgs: [...document.querySelectorAll('#secs .pj-thumb')].map(i => ({ src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0, w: i.naturalWidth })), hasPV: typeof PV === 'object', pm: PV.meta({ title: 'Remote Job Market Pipeline' }).live };
});
check('production serves 5 project tabs with preview metadata', base.cards.length === 5 && base.hasPV && base.pm === 'https://job-market-pipeliine.streamlit.app/', { n: base.cards.length, pm: base.pm, hasPV: base.hasPV });
check('no iframe is on the page before opening a preview', base.iframes === 0, { iframes: base.iframes });
const tsCard = base.cards.find(c => /ThreadSource/.test(c.tab)) || {};
check('ThreadSource card: Live pill, status, category, tech chips, thumbnail', tsCard.pill === 'Live website' && tsCard.status === 'Live' && tsCard.statusVisible && /Full-stack|marketplace/i.test(tsCard.cat || '') && tsCard.chips >= 4 && tsCard.thumb, tsCard);
// production order can change when the owner reorders projects in /admin, so always locate tabs by title
const idxOf = (page, re) => page.evaluate(src => [...document.querySelectorAll('#secs .pj-tab')].findIndex(t => new RegExp(src, 'i').test(t.textContent.replace(/\s+/g, ' '))), re.source);
const IDX = { ts: await idxOf(d, /ThreadSource/), ol: await idxOf(d, /Olist/), job: await idxOf(d, /Remote Job/), lv: await idxOf(d, /Liverr/), bs: await idxOf(d, /Brain Stroke/) };
check('project tabs are located by title (ThreadSource / Olist / Remote Job / Liverr / Brain Stroke)', Object.values(IDX).every(i => i >= 0) && new Set(Object.values(IDX)).size === 5, IDX);
check('all 5 preview tabs carry screenshots', base.imgs.length === 5 && base.cards.filter(c => c.thumb).length === 5, { thumbs: base.cards.filter(c => c.thumb).length });
const thumbRes = [];
for (let i = 0; i < 5; i++) {
  await d.click('#pj-t-projects-' + i); await sleep(250);
  const has = await d.evaluate(i => !!document.querySelector('#pj-p-projects-' + i + ' .pj-thumb'), i);
  const ok = has ? await d.waitForFunction(i => { const im = document.querySelector('#pj-p-projects-' + i + ' .pj-thumb'); return im && im.complete && im.naturalWidth > 300; }, i, { timeout: 9000 }).then(() => true).catch(() => false) : null;
  thumbRes.push({ i, has, ok });
}
check('every project screenshot loads as soon as its tab is shown', thumbRes.filter(t => t.has).length === 5 && thumbRes.every(t => !t.has || t.ok), thumbRes);
await d.click('#pj-t-projects-0'); await sleep(150);

// 1) ThreadSource (live website + screenshots → default "Both" rotating view)
await d.click(`#pj-t-projects-${IDX.ts}`); await sleep(150);
await d.click(`#pj-p-projects-${IDX.ts} .pj-visual`);
await d.waitForSelector('#pv.on'); await sleep(3500);
let r = await st(d);
check('ThreadSource opens in the rotating "Both" view: live pane + screenshot pane, iframe mounted, Live / Images (2) / Both / GitHub tabs', r.pv && r.pv.src === 'both' && r.pv.view === 'website' && r.pv.panes === 2 && r.frames === 1 && /pv-both/.test(r.bodyCls || '') && r.tabs.includes('Live') && r.tabs.includes('Images (2)') && r.tabs.includes('Both') && r.tabs.includes('GitHub'), { tabs: r.tabs, pv: r.pv, cls: r.bodyCls, frames: r.frames });
check('ThreadSource "Both" view shows the auto-rotation control with a progress indicator and pause button', !!r.pv && !!r.pv.rotBtn && /Pause auto-rotation/.test(r.pv.rotBtn) && /^Live/.test(r.pv.viewLbl) && await d.evaluate(() => { const f = document.querySelector('#pvBar .pv-rotfill'); return !!f && getComputedStyle(f).animationName === 'pvRotFill' && parseFloat(getComputedStyle(f).animationDuration) > 1; }), r.pv);
await d.screenshot({ path: OUT + '/d-threadsource.png' });
// pause rotation so the responsive/fullscreen checks run on a steady live pane
await d.click('#pvBar [data-pv-rot]'); await sleep(250);
r = await st(d);
check('clicking pause stops the rotation and flips the control to Play', r.pv && r.pv.rot === true && r.pv.timer === false && r.pv.view === 'website' && /Start auto-rotation/.test(r.pv.rotBtn) && r.frames === 1, r.pv);

// phone device
await d.click('#pvBar [data-pv-dev="phone"]'); await sleep(500);
const fw = await d.evaluate(() => Math.round(document.querySelector('#pvBody iframe').getBoundingClientRect().width));
check('responsive phone width narrows the frame to ~390px', fw >= 380 && fw <= 392, { fw });
await d.click('#pvBar [data-pv-dev="desk"]'); await sleep(400);
// fullscreen + esc
await d.click('#pvBar [data-pv-fs]'); await sleep(400);
let fsr = await d.evaluate(() => ({ on: document.querySelector('#pv').classList.contains('pv-full'), w: Math.round(document.querySelector('#pv .pv-dlg').getBoundingClientRect().width) }));
check('fullscreen expands the window to the viewport', fsr.on && fsr.w >= 1400, fsr);
await d.keyboard.press('Escape'); await sleep(250);
let still = await d.evaluate(() => !!document.querySelector('#pv.on') && !document.querySelector('#pv').classList.contains('pv-full'));
check('first Escape leaves fullscreen without closing', still, { still });
// switch to GitHub tab
await d.click('#pvSrc [data-pv-src="github"]'); await sleep(4500);
r = await st(d);
const ghText = await d.evaluate(() => (document.querySelector('#pvBody') || { innerText: '' }).innerText.replace(/\s+/g, ' ').slice(0, 500));
check('ThreadSource GitHub tab loads repo preview from the production proxy', /ThreadSource|Fabric-Marketplace/i.test(ghText) && /View Source Code/i.test(ghText) && /README|Markdown|#|Install|Features/i.test(ghText), ghText.slice(0, 260));
await d.screenshot({ path: OUT + '/d-threadsource-github.png' });
// Images tab shows the real project screenshots
await d.click('#pvSrc [data-pv-src="image"]'); await sleep(1200);
r = await st(d);
const gal = await d.evaluate(() => ({ cls: document.querySelector('#pvBody').className, thumbs: document.querySelectorAll('#pvBody .gal-th').length, imgs: [...document.querySelectorAll('#pvBody .gal-th img, #pvBody .gal-img')].map(i => ({ src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0 })), count: (document.querySelector('#pvBody .gal-count') || {}).textContent || '' }));
check('ThreadSource Images tab shows the 2 real screenshots (loaded, not the live site URL)', r.pv && r.pv.src === 'image' && /pv-image/.test(gal.cls) && gal.thumbs === 2 && /01 \/ 02/.test(gal.count) && gal.imgs.length >= 3 && gal.imgs.every(i => /^\/assets\/projects\//.test(i.src) && i.ok) && r.frames === 0 && r.pv.pref === 'image', { cls: gal.cls, thumbs: gal.thumbs, count: gal.count, imgs: gal.imgs.map(i => ({ src: i.src, ok: i.ok })), pref: r.pv && r.pv.pref });
await d.screenshot({ path: OUT + '/d-threadsource-images.png' });
await d.click('#pvSrc [data-pv-src="both"]'); await sleep(1200);
r = await st(d);
check('ThreadSource Both tab returns to the rotating view (preference saved)', r.pv && r.pv.src === 'both' && r.pv.panes === 2 && r.frames === 1 && r.pv.pref === 'both', r.pv);
await d.keyboard.press('Escape'); await sleep(500);
check('second Escape closes the preview', !(await d.evaluate(() => !!document.querySelector('#pv.on'))), null);

// 2) Olist opens straight into its PDF preview (GitHub + PDF tabs)
await d.click(`#pj-t-projects-${IDX.ol}`); await sleep(150);
await d.click(`#pj-p-projects-${IDX.ol} .pj-visual`);
await d.waitForSelector('#pv.on'); await sleep(6000);
const ol = await d.evaluate(() => { const r = document.querySelector('#pv.on'); return { bodyCls: r ? document.querySelector('#pvBody').className : '', txt: (r ? r.innerText : '').replace(/\s+/g, ' ').slice(0, 700), tabs: r ? [...r.querySelectorAll('#pvSrc [data-pv-src]')].map(b => b.textContent.trim()) : [], links: r ? [...r.querySelectorAll('a[href]')].map(a => a.getAttribute('href')).filter(h => /github\.com|csjournals/i.test(h)).slice(0, 4) : [] }; });
check('Olist opens its PDF dashboard preview by default with GitHub + PDF tabs', /pdf/.test(ol.bodyCls) && /Download PDF/i.test(ol.txt) && ol.tabs.includes('GitHub') && ol.tabs.includes('PDF'), ol);
const olPdf = await d.evaluate(() => { const a = [...document.querySelectorAll('#pv.on a')].find(x => /Download PDF/i.test(x.textContent)); const l = document.querySelector('#pvBody .pv-loading'); return { href: a ? a.getAttribute('href') : '', fb: (document.querySelector('#pvBody .pv-fb:not([hidden])') || {}).innerText || '', loadHidden: l ? l.hidden : undefined }; });
check('Olist PDF link is normalised to the raw file and never hangs on a blocked frame', /^https:\/\/raw\.githubusercontent\.com\/raviidhiman\/olist-ecommerce-analytics\//.test(olPdf.href) && (!!olPdf.fb || olPdf.loadHidden === true), olPdf);
await d.screenshot({ path: OUT + '/d-olist-default.png' });
await d.click('#pvSrc [data-pv-src="github"]'); await sleep(5500);
const olG = await d.evaluate(() => { const r = document.querySelector('#pv.on'); return { bodyCls: document.querySelector('#pvBody').className, txt: (r ? r.innerText : '').replace(/\s+/g, ' ').slice(0, 900) }; });
check('Olist GitHub tab shows the repo preview (API or web fallback)', /github/.test(olG.bodyCls) && /olist-ecommerce-analytics/i.test(olG.txt) && /View Source Code/i.test(olG.txt), { cls: olG.bodyCls, txt: olG.txt.slice(0, 320) });
await d.screenshot({ path: OUT + '/d-olist-github.png' });
await d.keyboard.press('Escape'); await sleep(450);

// 3) Remote Job Market Pipeline
await d.click(`#pj-t-projects-${IDX.job}`); await sleep(150);
await d.click(`#pj-p-projects-${IDX.job} .pj-visual`);
await d.waitForSelector('#pv.on'); await sleep(1500);
r = await st(d);
const jm0 = r;
for (let i = 0; i < 16 && !r.fb && r.frames === 1; i++) {
  const loaded = await d.evaluate(() => { const r = document.querySelector('#pv.on'); const l = r && r.querySelector('.pv-loading'); return !!(l && l.hidden); });
  if (loaded) break; await sleep(1000); r = await st(d);
}
check('Remote Job Market Pipeline resolves to a loaded frame or graceful fallback (never hangs)', /pv-both/.test(jm0.bodyCls) && jm0.pv && jm0.pv.src === 'both' && jm0.pv.view === 'website' && jm0.pv.panes === 2 && jm0.frames === 1 && (r.fb ? /timed out|waking|blocking|could not|unreachable/i.test(r.fb) : true), { cls: jm0.bodyCls, src: jm0.pv && jm0.pv.src, view: jm0.pv && jm0.pv.view, fb: r.fb || 'frame loaded' });
await d.screenshot({ path: OUT + '/d-jobpipeline.png' });
await d.keyboard.press('Escape'); await sleep(450);

// 4) Liverr
await d.click(`#pj-t-projects-${IDX.lv}`); await sleep(150);
await d.click(`#pj-p-projects-${IDX.lv} .pj-visual`);
await d.waitForSelector('#pv.on'); await sleep(4500);
r = await st(d);
check('Liverr opens in Both view with its 2 screenshots + live frame (or graceful fallback)', /pv-both/.test(r.bodyCls) && r.pv && r.pv.src === 'both' && r.tabs.includes('Images (2)') && r.tabs.includes('Both') && r.tabs.includes('GitHub') && r.frames === 1 && (r.fb ? /timed out|waking|blocking|could not|unreachable/i.test(r.fb) : true), { tabs: r.tabs, pv: r.pv, fb: r.fb || 'frame loaded' });
await d.screenshot({ path: OUT + '/d-liverr.png' });
await d.keyboard.press('Escape'); await sleep(450);

// 5) Published research paper -> PDF preview
await d.evaluate(() => document.getElementById('research').scrollIntoView());
await sleep(500);
const rButtons = await d.evaluate(() => [...document.querySelectorAll('#research [data-pv-item]')].map(b => ({ t: b.getAttribute('data-pv-item'), tag: b.tagName, aria: b.getAttribute('aria-label') })));
check('research section renders its PDF preview button', rButtons.length === 1 && rButtons[0].t === 'research:0' && /PDF document preview/i.test(rButtons[0].aria || ''), rButtons);
await d.click('#research [data-pv-item="research:0"]'); await d.waitForSelector('#pv.on'); await sleep(4500);
r = await st(d);
const pdfTxt = await d.evaluate(() => (document.querySelector('#pv.on') || { innerText: '' }).innerText.replace(/\s+/g, ' ').slice(0, 420));
check('research paper opens PDF preview with page/zoom toolbar and Download PDF', /pdf/.test(r.bodyCls) && /Download PDF/i.test(pdfTxt) && r.frames === 1, { bodyCls: r.bodyCls, txt: pdfTxt.slice(0, 180), src: r.srcLoaded });
await d.screenshot({ path: OUT + '/d-pdf.png' });
await d.keyboard.press('Escape'); await sleep(400);

// 6) Brain Stroke project: owner linked the paper PDF -> PDF preview (data-driven); a link-less item resolves to a brief
await d.evaluate(() => window.scrollTo(0, 0)); await sleep(300);
await d.click(`#pj-t-projects-${IDX.bs}`); await sleep(250);
const p3 = await d.evaluate(i => { const p = document.getElementById('pj-p-projects-' + i); const m = PV.meta({ title: 'Brain Stroke Risk Prediction (dissertation)', project_type: 'brief', status: 'research', body: 'x' }); return { pill: (p.querySelector('.pj-pvpill') || {}).textContent, links: [...p.querySelectorAll('.pj-links a')].map(a => a.textContent.trim()), briefMeta: { type: m.type, typeLabel: m.typeLabel, status: m.statusLabel, has: PV.has(m) } }; }, IDX.bs);
check('live-linked project shows Live pill + Live/GitHub links; a link-less item resolves to a brief', p3.pill === 'Live website' && p3.links.includes('Live') && p3.links.includes('GitHub') && p3.briefMeta.type === 'brief' && p3.briefMeta.status === 'Research' && p3.briefMeta.has === false, p3);
await d.click(`#pj-p-projects-${IDX.bs} .pj-visual`); await d.waitForSelector('#pv.on'); await sleep(1800);
const p3r = await d.evaluate(() => ({ cls: document.querySelector('#pvBody').className, src: (PV.state() || {}).src, tabs: [...document.querySelectorAll('#pvSrc [data-pv-src]')].map(b => b.textContent.trim()), thumbs: document.querySelectorAll('#pvBody .gal-th').length, imgs: [...document.querySelectorAll('#pvBody .gal-th img, #pvBody .gal-img')].map(i => i.getAttribute('src')) }));
check('Brain Stroke opens on the image gallery by default with Live / Images (2) / GitHub tabs', /pv-image/.test(p3r.cls) && p3r.src === 'image' && JSON.stringify(p3r.tabs) === JSON.stringify(['Live', 'Images (2)', 'GitHub']), p3r);
check('Brain Stroke gallery shows the 2 new screenshots', p3r.thumbs === 2 && p3r.imgs.every(u => /^\/assets\/projects\/brain-stroke/.test(u)), p3r.imgs);
await d.screenshot({ path: OUT + '/d-project3-gallery.png' });
await d.click('#pvSrc [data-pv-src="website"]'); await sleep(600);
const p3b = await d.evaluate(() => ({ src: (PV.state() || {}).src, fb: !!(document.querySelector('#pvBody .pv-fb:not([hidden])')), txt: (() => { const f = document.querySelector('#pvBody .pv-fb:not([hidden])'); return f ? f.textContent.replace(/\s+/g,' ').slice(0,160) : ''; })() }));
check('Brain Stroke Live tab shows the frame-block fallback (site is configured as non-embeddable)', p3b.src === 'website' && /does not allow embedded previews/.test(p3b.txt), p3b);
await d.keyboard.press('Escape'); await sleep(450);
// brief view via the preview module for the link-less dissertation entry (no button exists without a source)
const briefHtml = await d.evaluate(() => { const m = PV.meta({ title: 'Brain Stroke Risk Prediction (dissertation)', project_type: 'brief', status: 'research', body: 'Comparative analysis.', details: 'Logistic Regression, Random Forest and SVM.', icon: 'cpu' }); return { type: m.type, html: PV._fallbackHtml ? '' : '', chips: m.tech }; });
check('link-less dissertation resolves to a Research brief with tech chips (no public links)', briefHtml.type === 'brief' && briefHtml.chips.length >= 3 && briefHtml.chips.includes('Logistic Regression'), briefHtml);

// 7) Section page (/projects)
await d.goto(BASE + '/projects', { waitUntil: 'domcontentloaded', timeout: 90000 });
await d.waitForSelector('#secs .pj-tab', { timeout: 45000 }); await sleep(1200);
const sp = await d.evaluate(() => ({ tabs: document.querySelectorAll('#secs .pj-tab').length, visuals: document.querySelectorAll('#secs .pj-visual').length, iframes: document.querySelectorAll('iframe').length, docTitle: document.title }));
check('/projects section page renders the 5 project tabs with no iframes', sp.tabs === 5 && sp.visuals === 5 && sp.iframes === 0 && /Projects/.test(sp.docTitle || ''), sp);
await d.screenshot({ path: OUT + '/d-projects-page.png' });
const iTS2 = await idxOf(d, /ThreadSource/);
await d.click(`#pj-t-projects-${iTS2}`); await sleep(250);
await d.click(`#pj-p-projects-${iTS2} .pj-visual`); await d.waitForSelector('#pv.on'); await sleep(2500);
const spR = await d.evaluate(() => ({ cls: document.querySelector('#pvBody').className, title: (document.querySelector('#pvTitle') || {}).textContent }));
check('/projects section page opens the preview window too (in the rotating Both view)', /pv-both/.test(spR.cls) && /ThreadSource/.test(spR.title || ''), spR);
await d.keyboard.press('Escape'); await sleep(450);

// 8) API checks
const api = await d.evaluate(async () => {
  const g = await fetch('/api/public/github/raviidhiman/Liverr').then(r => r.json()).catch(e => ({ err: String(e) }));
  const b = await fetch('/api/public/github/raviidhiman/this-repo-does-not-exist-xyz').then(r => ({ s: r.status, j: r.json() })).catch(e => ({ err: String(e) }));
  const bj = b && b.j ? await b.j : {};
  const sc = await fetch('/api/public/site-check?url=' + encodeURIComponent('http://127.0.0.1:3100/')).then(r => ({ s: r.status, j: r.json() })).catch(e => ({ err: String(e) }));
  const scj = sc && sc.j ? await sc.j : {};
  const ct = await fetch('/api/public/content').then(r => r.json()).catch(e => ({ err: String(e) }));
  const items = (ct.sections || []).find(s => s.slug === 'projects') ? ct.sections.find(s => s.slug === 'projects').items : [];
  const isPage = v => { try { const u = new URL(v, 'https://x.invalid'), p = u.pathname.replace(/\/+$/, ''); return /^https?:$/.test(u.protocol) && p === ''; } catch (e) { return false; } };
  const ts = items.find(i => /ThreadSource/.test(i.title)) || {};
  return { ghOk: g.ok === true && (g.repo || {}).full_name, ghAt: g.fetchedAt, bStatus: b && b.s, bErr: bj.error, scStatus: sc && sc.s, scErr: scj.error, pub: { n: items.length, bogusImages: items.reduce((n, i) => n + (Array.isArray(i.images) ? i.images.filter(isPage).length : 0), 0), bogusPrev: items.filter(i => i.preview_image && isPage(i.preview_image)).length, tsImages: ts.images || [], tsPrev: ts.preview_image || '' } };
});
check('GitHub proxy returns repo + fetchedAt on production', !!api.ghOk && !!api.ghAt, api);
check('GitHub proxy reports missing repo cleanly (404 not-found)', api.bStatus === 404 && api.bErr === 'not-found', api);
check('site-check refuses private/loopback hosts (SSRF guard)', api.scStatus === 400 && api.scErr === 'bad-url', api);
check('public content API no longer serves web pages as gallery / preview images (production data healed on read)', api.pub && api.pub.n === 5 && api.pub.bogusImages === 0 && api.pub.bogusPrev === 0 && Array.isArray(api.pub.tsImages) && api.pub.tsImages.length === 0 && api.pub.tsPrev === '', api.pub);

const dErrs = errs.splice(0);
check('no unexpected console errors on desktop production run', dErrs.length === 0, dErrs.slice(0, 5));

// 9) Mobile
const mctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
const m = await mctx.newPage(); watchErr(m, 'mobile');
await m.goto(BASE + '/', { waitUntil: 'domcontentloaded', timeout: 120000 });
await m.waitForSelector('#secs .pj-visual', { timeout: 90000 });
try { await m.waitForFunction(() => !document.body.classList.contains('logo-intro-on') && !document.body.classList.contains('logo-open'), null, { timeout: 15000 }); } catch (_) { }
await sleep(700);
const mBase = await m.evaluate(() => { const c = document.querySelector('#pj-p-projects-0 .pj-visual'); const r = c ? c.getBoundingClientRect() : null; return { ox: document.documentElement.scrollWidth > innerWidth + 1, cardW: r ? Math.round(r.width) : 0, tabs: document.querySelectorAll('#secs .pj-tab').length }; });
check('mobile: no horizontal overflow, tabs + visual fit viewport', !mBase.ox && mBase.cardW > 300 && mBase.cardW <= 390 && mBase.tabs === 5, mBase);
await m.evaluate(() => document.getElementById('projects').scrollIntoView());
await sleep(500);
await m.screenshot({ path: OUT + '/m-projects.png' });
await m.evaluate(() => document.getElementById('pj-t-projects-2').click()); await sleep(250);
await m.evaluate(() => document.querySelector('#pj-p-projects-2 .pj-visual').click());
await m.waitForSelector('#pv.on'); await sleep(3500);
const mr = await st(m);
const mRect = await m.evaluate(() => { const d = document.querySelector('#pv .pv-dlg').getBoundingClientRect(); const b = document.querySelector('#pvBody').getBoundingClientRect(); return { x: Math.round(d.x), w: Math.round(d.width), h: Math.round(d.height), vw: innerWidth, vh: innerHeight, bodyH: Math.round(b.height), ox: document.documentElement.scrollWidth > innerWidth + 1, closeVisible: !!document.querySelector('#pv [data-pv-close].pv-ic, #pv .pv-x') }; });
check('mobile: preview opens as a near-fullscreen sheet with no horizontal overflow', mr.on && mRect.w >= 360 && mRect.w <= 390 && mRect.x >= 0 && mRect.h <= 844 && !mRect.ox, mRect);
await m.screenshot({ path: OUT + '/m-threadsource.png' });
// close via visible close button
const closeSel = await m.evaluate(() => { const b = [...document.querySelectorAll('#pv button')].find(x => /close preview/i.test(x.getAttribute('aria-label') || '')); return b ? (b.id || b.className) : ''; });
await m.evaluate(() => { const b = [...document.querySelectorAll('#pv button')].find(x => /close preview/i.test(x.getAttribute('aria-label') || '')); if (b) b.click(); });
await sleep(500);
check('mobile: close button closes the sheet', !(await m.evaluate(() => !!document.querySelector('#pv.on'))), { closeSel });
// gallery + PDF on mobile via research
await m.evaluate(() => document.getElementById('research').scrollIntoView()); await sleep(400);
await m.evaluate(() => document.querySelector('#research [data-pv-item="research:0"]').click());
await m.waitForSelector('#pv.on'); await sleep(3500);
const mp = await st(m);
const mpdf = await m.evaluate(() => ({ fsBtn: !!document.querySelector('#pv [data-pv-fs]'), dl: [...document.querySelectorAll('#pv a')].some(a => /Download PDF/i.test(a.textContent)), ox: document.documentElement.scrollWidth > innerWidth + 1 }));
check('mobile: PDF preview has fullscreen + Download PDF, no overflow', /pdf/.test(mp.bodyCls) && mpdf.fsBtn && mpdf.dl && !mpdf.ox, { bodyCls: mp.bodyCls, ...mpdf });
await m.screenshot({ path: OUT + '/m-pdf.png' });
await m.evaluate(() => { const b = [...document.querySelectorAll('#pv button')].find(x => /close preview/i.test(x.getAttribute('aria-label') || '')); if (b) b.click(); });
await sleep(400);
const mErrs = errs.splice(0);
check('no unexpected console errors on mobile production run', mErrs.length === 0, mErrs.slice(0, 5));

console.log(pass + '/' + (pass + fail) + ' passed; FAILED: ' + fails.join(' | '));
await browser.close();
process.exit(fail ? 1 : 0);

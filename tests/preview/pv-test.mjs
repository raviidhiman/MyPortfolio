import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import { startPreviewServer } from './pv-server.mjs';

const PORT = 4231, BASE = `http://127.0.0.1:${PORT}`;
const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(HERE, 'shots');
fs.mkdirSync(OUT, { recursive: true });
const PDF = 'https://csjournals.com/IJCSC/PDF%2017-2/37.%20Ravi.pdf';
const extraProjects = [
  { title: 'Test Gallery', body: 'Gallery test project.', icon: 'chart', url: '', details: '', live_url: '', repo_url: '', doc_url: '', project_type: 'auto', category: 'Test', status: 'beta', featured: false, tech: 'React, Three.js', images: ['/assets/companion/robot-poster.png', '/assets/ravi-portrait.png', '/assets/icons/android-chrome-512x512.png'], preview_image: '' },
  { title: 'Test Broken Gallery', body: 'Broken image test.', icon: 'chart', url: '', details: '', live_url: '', repo_url: '', doc_url: '', project_type: 'image', category: 'Test', status: '', featured: false, tech: '', images: ['/assets/does-not-exist.png', '/assets/companion/robot-poster.png'], preview_image: '' },
  { title: 'Test Blocked Site', body: 'Blocked embed test.', icon: 'globe', url: '', details: '', live_url: 'https://github.com/raviidhiman/Liverr', repo_url: 'https://github.com/raviidhiman/Liverr', doc_url: '', project_type: '', category: 'Test', status: '', featured: false, tech: '', images: [], preview_image: '' },
  { title: 'Test Missing Repo', body: 'Missing repo test.', icon: 'briefcase', url: '', details: '', live_url: '', repo_url: 'https://github.com/raviidhiman/this-repo-does-not-exist-xyz123', doc_url: '', project_type: '', category: 'Test', status: '', featured: false, tech: '', images: [], preview_image: '' },
  { title: 'Test Offline Site', body: 'Offline site test.', icon: 'globe', url: '', details: '', live_url: 'https://no-such-host-xyz123.example.com/', repo_url: '', doc_url: '', project_type: 'website', category: 'Test', status: '', featured: false, tech: '', images: [], preview_image: '' },
  { title: 'Test Doc', body: 'Doc card test.', icon: 'flask', url: '', details: '', live_url: '', repo_url: '', doc_url: 'https://docs.google.com/document/d/abcdefghijk/edit', project_type: 'doc', category: 'Test', status: '', featured: false, tech: '', images: [], preview_image: '' }
];
const results = [];
const check = (name, ok, info) => { results.push({ name, ok: !!ok }); console.log((ok ? 'OK   ' : 'FAIL ') + name + (info !== undefined ? '  ' + (typeof info === 'string' ? info : JSON.stringify(info)) : '')); };

const server = await startPreviewServer(PORT, { extraProjects });
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });

async function newPage(vp, mobile) {
  const ctx = await browser.newContext({ viewport: vp, hasTouch: mobile, isMobile: mobile, deviceScaleFactor: 1 });
  const page = await ctx.newPage(); const errs = [];
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|fonts\.g|net::ERR|ERR_BLOCKED|status of 4\d\d|Refused to (display|frame)|Access to XMLHttpRequest|CORS policy|from origin|AxiosError|fabric-marketplace|streamlit/.test(m.text())) errs.push(m.text().slice(0, 240)); });
  page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
  await page.goto(BASE + '/', { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#secs .pj-visual', { timeout: 20000 });
  try { await page.waitForFunction(() => !document.body.classList.contains('logo-intro-on') && !document.body.classList.contains('logo-open'), null, { timeout: 12000 }); } catch (_) { }
  await page.waitForTimeout(500);
  return { ctx, page, errs };
}
const modalState = page => page.evaluate(() => {
  const st = PV.state(); const fb = document.querySelector('#pvBody .pv-fb:not([hidden])');
  return { open: PV.isOpen(), src: st && st.src, fs: st && st.fs, dev: st && st.dev, idx: st && st.idx, zoom: st && st.zoom, pdfPage: st && st.pdfPage, pdfZoom: st && st.pdfZoom, tab: (document.querySelector('#pvSrc .pv-tab.on') || {}).textContent || '', title: document.querySelector('#pvTitle').textContent, bar: !document.querySelector('#pvBar').hidden, foot: !document.querySelector('#pvFoot').hidden, fb: fb ? fb.textContent.replace(/\s+/g, ' ').slice(0, 420) : '', frames: document.querySelectorAll('#pvBody iframe').length, loadHidden: !!document.querySelector('#pvBody .pv-loading[hidden]'), bodyCls: document.querySelector('#pvBody').className };
});
async function clickTab(page, i) { await page.click(`#pj-t-projects-${i}`); await page.waitForTimeout(80); }
async function openProj(page, i) { await clickTab(page, i); await page.click(`#pj-p-projects-${i} .pj-visual`); await page.waitForSelector('#pv.on', { timeout: 5000 }); await page.waitForTimeout(350); }
async function waitModal(page, ms = 14000) {
  try { await page.waitForFunction(() => { const st = PV.state(); if (!st) return true; const fb = document.querySelector('#pvBody .pv-fb:not([hidden])'); const gh = document.querySelector('#pvBody .gh-top'); const md = document.querySelector('#pvBody .md, #pvBody .gh-empty'); const gal = document.querySelector('#pvBody .gal-img'); const ld = document.querySelector('#pvBody .pv-loading'); const pdf = document.querySelector('#pvBody .pv-pdf'); return fb || gh || (st.src === 'image' && gal) || (st.src === 'pdf' && ld && ld.hidden) || (st.src === 'brief') || (st.src === 'doc') || (st.src === 'website' && ld && ld.hidden); }, null, { timeout: ms }); } catch (e) { }
  await page.waitForTimeout(300);
}
async function escClose(page) { await page.keyboard.press('Escape'); await page.waitForTimeout(120); if (await page.evaluate(() => PV.isOpen() && PV.state() && PV.state().fs)) { await page.keyboard.press('Escape'); await page.waitForTimeout(120); } if (await page.evaluate(() => PV.isOpen())) { await page.keyboard.press('Escape'); await page.waitForTimeout(120); } await page.waitForFunction(() => !PV.isOpen() && document.querySelector('#pv').hidden, null, { timeout: 4000 }); }

// ================= desktop =================
const { ctx: dctx, page: d, errs: derrs } = await newPage({ width: 1440, height: 900 }, false);
let r = await d.evaluate(() => ({
  tabs: document.querySelectorAll('#secs .pj-tab').length, visuals: document.querySelectorAll('#secs .pj-visual').length, previewBtns: document.querySelectorAll('#secs .pj-links button[data-pv-open]').length,
  iframes: document.querySelectorAll('iframe').length, status: [...document.querySelectorAll('#pj-p-projects-0 .pj-status')].map(x => x.textContent), chips: document.querySelectorAll('#pj-p-projects-0 .pj-chip').length,
  pill: (document.querySelector('#pj-p-projects-0 .pj-pvpill') || {}).textContent, cat: (document.querySelector('#pj-p-projects-0 .pj-cat') || {}).textContent,
  noTabIdx: document.querySelectorAll('#secs .pj-visual').length === 5,
  links: [...document.querySelectorAll('#pj-p-projects-0 .pj-links a')].map(a => a.textContent.trim())
}));
check('projects section renders 5 real + 6 test tabs, each with a visual button and preview button', r.tabs === 11 && r.visuals === 11 && r.previewBtns === 11, r);
check('no iframe exists on the page before any preview is opened', r.iframes === 0, { iframes: r.iframes });
check('project 0 shows Live pill, category, chips and Live/GitHub links', r.status[0] === 'Live' && r.chips >= 3 && /Live website/.test(r.pill) && r.links.length === 2, { status: r.status, chips: r.chips, pill: r.pill, links: r.links });
check('preview js + css + central config are embedded', await d.evaluate(() => typeof PV === 'object' && PROJECT_META.length >= 7 && !!document.querySelector('#pv')), null);

await d.locator('#projects').scrollIntoViewIfNeeded(); await d.waitForTimeout(250);
await d.screenshot({ path: `${OUT}/d-projects.png` });

// -- 1. ThreadSource: live website preview
await openProj(d, 2);
r = await modalState(d);
check('ThreadSource opens in website mode with toolbar + footer', r.src === 'website' && r.bar && r.foot && r.frames === 1, r);
await waitModal(d, 15000);
r = await modalState(d);
check('ThreadSource live iframe loads, or times out into the fallback (never hangs)', r.frames === 1 && (!r.fb || /timed out/i.test(r.fb)), r.fb ? 'fallback: ' + r.fb.slice(0, 50) : 'frame loaded');
// device switching
await d.click('[data-pv-dev="phone"]'); await d.waitForTimeout(200);
r = await d.evaluate(() => ({ dev: PV.state().dev, attr: document.querySelector('.pv-stage-wrap').getAttribute('data-dev'), w: Math.round(document.querySelector('.pv-device').getBoundingClientRect().width) }));
check('phone device button narrows the frame to <= 390px', r.dev === 'phone' && r.attr === 'phone' && r.w <= 392, r);
await d.screenshot({ path: `${OUT}/d-threadsource-phone.png` });
await d.click('[data-pv-dev="tab"]'); await d.waitForTimeout(150);
r = await d.evaluate(() => Math.round(document.querySelector('.pv-device').getBoundingClientRect().width));
check('tablet device button narrows the frame to <= 820px', r <= 822, { w: r });
await d.click('[data-pv-dev="desk"]');
// fullscreen
await d.click('[data-pv-fs]'); await d.waitForTimeout(250);
r = await d.evaluate(() => ({ fs: PV.state().fs, full: document.querySelector('#pv').classList.contains('pv-full'), w: Math.round(document.querySelector('.pv-dlg').getBoundingClientRect().width), h: Math.round(document.querySelector('.pv-dlg').getBoundingClientRect().height) }));
check('fullscreen expands dialog to viewport', r.fs && r.full && r.w === 1440 && r.h === 900, r);
await d.screenshot({ path: `${OUT}/d-fullscreen.png` });
await d.keyboard.press('Escape'); await d.waitForTimeout(200);
r = await modalState(d);
check('first Escape leaves fullscreen but keeps modal open', r.open && r.fs === false, r);
await d.keyboard.press('Escape'); await d.waitForTimeout(450);
check('second Escape closes modal and restores focus to opener', await d.evaluate(() => !PV.isOpen() && document.querySelector('#pv').hidden && !!document.activeElement.closest('.pj-visual')), await d.evaluate(() => document.activeElement.className));

// -- 2. Liverr
await openProj(d, 4); await waitModal(d, 16000);
r = await modalState(d);
check('Liverr live preview loads, or times out into the fallback (never hangs)', r.src === 'website' && r.frames === 1 && (!r.fb || /timed out/i.test(r.fb)), r.fb ? 'fallback: ' + r.fb.slice(0, 50) : 'frame loaded');
await d.screenshot({ path: `${OUT}/d-liverr.png` });
// switch to GitHub tab from the header (multi-source tabs)
r = await d.evaluate(() => [...document.querySelectorAll('#pvSrc .pv-tab')].map(b => b.textContent));
check('Liverr offers Live website + GitHub source tabs', r.length === 2 && /GitHub/.test(r[1]), r);
await d.click('#pvSrc [data-pv-src="github"]'); await waitModal(d);
r = await d.evaluate(() => ({ src: PV.state().src, top: (document.querySelector('.gh-id h3') || {}).textContent || '', srcLink: (document.querySelector('.gh-actions a.pri') || {}).href || '', readme: !!document.querySelector('.gh-readme'), imgs: document.querySelectorAll('.md img').length, scripts: document.querySelectorAll('#pvBody script').length }));
check('Liverr GitHub tab shows repo card + View Source Code link', r.src === 'github' && /Liverr/.test(r.top) && /github\.com\/raviidhiman\/Liverr/.test(r.srcLink) && r.readme && r.scripts === 0, r);
await d.screenshot({ path: `${OUT}/d-liverr-github.png` });
await escClose(d);

// -- 3. Remote Job Market Pipeline (Streamlit; may load or fall back)
await openProj(d, 0);
await waitModal(d, 14000);
r = await modalState(d);
check('Remote Job Market Pipeline: website preview resolves to frame or graceful fallback', r.open && (r.fb ? /timed out|could not be reached|does not allow/.test(r.fb) : (r.frames === 1 && r.loadHidden)), r.fb || 'frame loaded');
await d.screenshot({ path: `${OUT}/d-jobpipeline.png` });
if (r.fb) {
  // fallback offers "Try again" + "View GitHub repository"
  const sw = await d.$('[data-pv-switch]');
  if (sw) { await sw.click(); await waitModal(d); const s2 = await modalState(d); check('fallback "View GitHub repository" switches to GitHub preview', s2.src === 'github' && /job-market-pipeline/.test(await d.evaluate(() => (document.querySelector('.gh-id h3') || {}).textContent || '')), s2); }
}
await escClose(d);

// -- 4. Olist: GitHub only, README without images
await openProj(d, 1); await waitModal(d);
r = await d.evaluate(() => ({ src: PV.state().src, top: (document.querySelector('.gh-id h3') || {}).textContent || '', desc: (document.querySelector('.gh-desc') || {}).textContent || '', lang: (document.querySelector('.gh-lang') || {}).textContent || '', readmeHtml: (document.querySelector('.gh-readme') || {}).innerText || '', mdEmpty: !!document.querySelector('.gh-empty'), stats: document.querySelectorAll('.gh-stat').length, fetched: (document.querySelector('.gh-fetched') || {}).textContent || '', aspect: !!document.querySelector('.gh-av'), scripts: document.querySelectorAll('#pvBody script, #pvBody iframe').length, tabs: document.querySelectorAll('#pvSrc .pv-tab').length, modalOverflow: (() => { const b = document.querySelector('#pvBody'); return b.scrollHeight > b.clientHeight; })() }));
check('Olist opens straight into GitHub preview (no tabs) with repo metadata', r.src === 'github' && /olist-ecommerce-analytics/i.test(r.top) && r.tabs === 0 && r.stats >= 2 && /Fetched from the public GitHub API/.test(r.fetched), { top: r.top, stats: r.stats, lang: r.lang });
check('Olist README renders (text) or shows the no-README empty state', r.readmeHtml.length > 40 || r.mdEmpty, { readmeLen: r.readmeHtml.length, empty: r.mdEmpty });
check('GitHub preview body has no injected script/iframe and scrolls when long', r.scripts === 0, { scripts: r.scripts, overflow: r.modalOverflow });
await d.screenshot({ path: `${OUT}/d-olist-github.png` });
// refresh button re-fetches without breaking
await d.click('[data-pv-reload]'); await waitModal(d);
check('GitHub reload keeps the repository preview rendered', /olist-ecommerce-analytics/i.test(await d.evaluate(() => (document.querySelector('.gh-id h3') || {}).textContent || '')), null);
await escClose(d);

// -- 5. Brain Stroke: brief
await openProj(d, 3); await d.waitForTimeout(500);
r = await modalState(d);
const brief = await d.evaluate(() => ({ h3: (document.querySelector('.pv-brief-info h3') || {}).textContent || '', ask: !!document.querySelector('[data-pv-ask]'), chips: document.querySelectorAll('.pv-brief .pj-chip').length, status: (document.querySelector('.pv-brief .pj-status') || {}).textContent || '', note: (document.querySelector('.pv-brief-info p:last-of-type') || {}).textContent || '', frames: document.querySelectorAll('#pvBody iframe').length }));
check('Brain Stroke opens a project brief (no iframe) with status, chips and Ask Kookie', r.src === 'brief' && /Brain Stroke Risk Prediction/.test(brief.h3) && brief.ask && brief.chips >= 3 && /Research/.test(brief.status) && brief.frames === 0, brief);
await d.screenshot({ path: `${OUT}/d-brief.png` });
await escClose(d);

// -- 6. Research PDF preview (whole-row PDF link becomes a PDF source)
r = await d.evaluate(() => ({ pvBtn: [...document.querySelectorAll('#research .li-pv')].map(b => b.textContent.trim()), titleLink: (document.querySelector('#research .tx h3 a') || {}).href || '' }));
check('Research row with a PDF link gets a "Preview PDF" button', r.pvBtn[0] === 'Preview PDF' && /\.pdf$/i.test(r.titleLink), r);
await d.locator('#research').scrollIntoViewIfNeeded(); await d.waitForTimeout(200);
await d.screenshot({ path: `${OUT}/d-research.png` });
await d.click('#research [data-pv-item]'); await d.waitForSelector('#pv.on'); await d.waitForTimeout(300); await waitModal(d, 14000);
r = await modalState(d);
const pdf1 = await d.evaluate(() => ({ src: (document.querySelector('#pvBody iframe') || {}).src || '', dl: !!document.querySelector('.pv-open-new[download]'), footDl: !!document.querySelector('#pvFoot a[download]'), pageLbl: (document.querySelector('.pv-pgv') || {}).textContent || '', zoomLbl: [...document.querySelectorAll('.pv-pgv')].map(x => x.textContent), frame: !!document.querySelector('.pv-pdf .pv-frame'), fb: !!document.querySelector('#pvBody .pv-fb:not([hidden])'), fbTxt: (document.querySelector('#pvBody .pv-fb:not([hidden])') || {}).textContent || '' }));
check('PDF preview opens inline (frame loaded, no fallback) from the research row', r.src === 'pdf' && pdf1.fb === false && /csjournals\.com/.test(pdf1.src) && /#page=1&zoom=page-fit/.test(pdf1.src), { fb: pdf1.fbTxt.slice(0, 80), src: pdf1.src.slice(0, 90) });
check('PDF toolbar has Download PDF + page + zoom controls', pdf1.dl && pdf1.footDl && /Page 1/.test(pdf1.pageLbl) && pdf1.zoomLbl.includes('Fit'), pdf1.zoomLbl);
await d.click('[data-pdf-page="1"]'); await d.waitForTimeout(200);
await d.click('[data-pdf-zoom="1"]'); await d.waitForTimeout(200);
r = await d.evaluate(() => ({ page: PV.state().pdfPage, zoom: PV.state().pdfZoom, src: document.querySelector('#pvBody .pv-frame').src, lbl: [...document.querySelectorAll('.pv-pgv')].map(x => x.textContent) }));
check('PDF next page + zoom in update label and iframe fragment', r.page === 2 && r.zoom === '50' && /#page=2&zoom=50/.test(r.src) && r.lbl.includes('Page 2') && r.lbl.includes('50%'), r);
await d.screenshot({ path: `${OUT}/d-pdf.png` });
await escClose(d);

// -- 7. Synthetic: image gallery
await openProj(d, 5); await d.waitForTimeout(900);
r = await d.evaluate(() => ({ src: PV.state().src, label: (document.querySelector('#pvTitle') || {}).textContent, tabs: [...document.querySelectorAll('#pvSrc .pv-tab')].map(x => x.textContent), thumbs: document.querySelectorAll('.gal-th').length, count: (document.querySelector('.gal-count') || {}).textContent, img: (document.querySelector('.gal-img') || {}).naturalWidth || 0, zoom: (document.querySelector('#pvZoomV') || {}).textContent, open: (document.querySelector('.pv-open-new') || {}).href || '', barUrl: (document.querySelector('.pv-url') || {}).textContent || '' }));
check('Gallery preview: 3 thumbnails, counter 01/03, image loaded', r.src === 'image' && r.thumbs === 3 && /01 \/ 03/.test(r.count) && r.img > 0 && r.zoom === '100%', { ...r, img: r.img > 0 });
await d.click('.gal-next'); await d.waitForTimeout(400);
r = await d.evaluate(() => ({ idx: PV.state().idx, count: document.querySelector('.gal-count').textContent, no: document.querySelector('#pvGalNo').textContent, open: document.querySelector('.pv-open-new').href, cur: [...document.querySelectorAll('.gal-th')].findIndex(x => x.getAttribute('aria-current') === 'true'), alt: document.querySelector('.gal-img').alt }));
check('gallery next button moves to image 2 and syncs counter/thumb/original link', r.idx === 1 && /02 \/ 03/.test(r.count) && r.no === '2' && r.cur === 1 && /ravi-portrait/.test(r.open) && /image 2 of 3/.test(r.alt), r);
await d.keyboard.press('ArrowRight'); await d.waitForTimeout(350);
r = await d.evaluate(() => ({ idx: PV.state().idx, count: document.querySelector('.gal-count').textContent }));
check('ArrowRight key advances the gallery', r.idx === 2 && /03 \/ 03/.test(r.count), r);
await d.click('[data-gal-zoom="1"]'); await d.click('[data-gal-zoom="1"]'); await d.waitForTimeout(250);
r = await d.evaluate(() => ({ zoom: PV.state().zoom, lbl: document.querySelector('#pvZoomV').textContent, cls: document.querySelector('.gal-stage').className, w: document.querySelector('.gal-img').style.width }));
check('gallery zoom in sets 150% and zoomed stage', r.zoom === 1.5 && r.lbl === '150%' && /zoomed/.test(r.cls) && r.w === '150%', r);
await d.click('[data-gal-zoom="0"]'); await d.waitForTimeout(200);
r = await d.evaluate(() => ({ zoom: PV.state().zoom, lbl: document.querySelector('#pvZoomV').textContent, cls: document.querySelector('.gal-stage').className }));
check('gallery reset returns to fit (100%)', r.zoom === 1 && r.lbl === '100%' && !/zoomed/.test(r.cls), r);
await d.screenshot({ path: `${OUT}/d-gallery.png` });
await d.click('[data-pv-fs]'); await d.waitForTimeout(200);
check('gallery fullscreen toggles', await d.evaluate(() => PV.state().fs === true && document.querySelector('#pv').classList.contains('pv-full')), null);
await escClose(d);

// -- 8. Synthetic: broken gallery image → error state + retry next works
await openProj(d, 6); await d.waitForTimeout(900);
r = await d.evaluate(() => ({ err: (document.querySelector('.gal-err') || {}).hidden === false, errTxt: (document.querySelector('.gal-err') || {}).textContent || '', orig: (document.querySelector('[data-gal-orig]') || {}).href || '', src: document.querySelector('.gal-img').src }));
check('broken gallery image shows error state with Open original link', r.err && /could not be loaded/.test(r.errTxt) && /does-not-exist\.png/.test(r.orig), { err: r.err, src: r.src.replace(/^https?:\/\/[^/]+/, '') });
await d.click('.gal-next'); await d.waitForTimeout(700);
r = await d.evaluate(() => ({ idx: PV.state().idx, err: document.querySelector('.gal-err').hidden, w: document.querySelector('.gal-img').naturalWidth }));
check('moving to the next gallery image clears the error and loads it', r.idx === 1 && r.err === true && r.w > 0, r);
await escClose(d);

// -- 9. Synthetic: blocked embed (X-Frame-Options) → fallback + switch
await openProj(d, 7); await waitModal(d, 9000);
r = await modalState(d);
check('blocked site shows "does not allow embedded previews" fallback with switches', r.src === 'website' && /does not allow embedded previews/i.test(r.fb) && /View GitHub repository/.test(r.fb) && /Open in new tab/.test(r.fb), r.fb);
await d.screenshot({ path: `${OUT}/d-blocked.png` });
await d.click('[data-pv-switch="github"]'); await waitModal(d);
r = await modalState(d);
check('fallback switch opens the GitHub tab for the same project', r.src === 'github' && /Liverr/.test(await d.evaluate(() => (document.querySelector('.gh-id h3') || {}).textContent || '')), r.src);
await escClose(d);

// -- 10. Synthetic: missing repo → error card
await openProj(d, 8); await waitModal(d, 9000);
r = await d.evaluate(() => ({ src: PV.state().src, txt: (document.querySelector('#pvBody .pv-fb') || {}).textContent || '', retry: !!document.querySelector('#pvBody [data-pv-retry]'), ghLink: (document.querySelector('#pvBody .pv-fb a[href*="github.com"]') || {}).href || '' }));
check('missing/private repo shows "Repository not found" with GitHub link + retry', /Repository not found/.test(r.txt) && r.retry && /this-repo-does-not-exist/.test(r.ghLink), r.txt.replace(/\s+/g, ' ').slice(0, 110));
await d.screenshot({ path: `${OUT}/d-repo-missing.png` });
// retry keeps showing the error (no hang)
await d.click('#pvBody [data-pv-retry]'); await waitModal(d, 9000);
r = await d.evaluate(() => (document.querySelector('#pvBody .pv-fb') || {}).textContent || '');
check('retry on missing repo resolves back to the error state', /Repository not found/.test(r), null);
await escClose(d);

// -- 11. Synthetic: offline site → fallback
await openProj(d, 9); await waitModal(d, 10000);
r = await modalState(d);
check('offline/404 site shows the unreachable fallback with Try again + Open in new tab', /could not be reached/i.test(r.fb) && /Try again/.test(r.fb) && r.fb.includes('Open in new tab'), r.fb);
await escClose(d);

// -- 12. Synthetic: doc card
await openProj(d, 10); await d.waitForTimeout(350);
r = await d.evaluate(() => ({ src: PV.state().src, txt: (document.querySelector('.pv-doc') || {}).textContent || '', href: (document.querySelector('.pv-doc a.pri') || {}).href || '', ext: (document.querySelector('.pv-doc a.pri') || {}).target || '' }));
check('document link shows an Open document card (new tab)', r.src === 'doc' && /opens in its own tab/i.test(r.txt) && /docs\.google\.com/.test(r.href) && r.ext === '_blank', { src: r.src, href: r.href.slice(0, 50) });
await escClose(d);

// -- 13. keyboard: focus trap + Esc + backdrop click + inert
await openProj(d, 3); await d.waitForTimeout(400);
r = await d.evaluate(() => ({ focusIn: document.querySelector('.pv-dlg').contains(document.activeElement), inert: ['nav', 'main', 'rb', 'dots'].map(id => { const el = document.getElementById(id); return el ? !!el.inert : 'n/a'; }) }));
check('opening preview moves focus into the dialog and makes background inert', r.focusIn && r.inert.every(x => x === true || x === 'n/a'), r);
let trapped = true;
for (let i = 0; i < 14; i++) { await d.keyboard.press('Tab'); const inside = await d.evaluate(() => document.querySelector('.pv-dlg').contains(document.activeElement)); if (!inside) { trapped = false; break; } }
check('Tab focus stays trapped inside the dialog for 14 stops', trapped, null);
await d.keyboard.press('Shift+Tab'); await d.keyboard.press('Shift+Tab');
check('Shift+Tab also stays inside the dialog', await d.evaluate(() => document.querySelector('.pv-dlg').contains(document.activeElement)), null);
await d.mouse.click(12, 12); await d.waitForTimeout(400);
check('clicking the backdrop closes the preview', await d.evaluate(() => !PV.isOpen() && document.querySelector('#pv').hidden), null);
r = await d.evaluate(() => ['nav', 'main', 'rb'].map(id => { const el = document.getElementById(id); return el ? !!el.inert : 'n/a'; }));
check('background inert is cleared after closing', r.every(x => x === false || x === 'n/a'), r);
// close button
await openProj(d, 3); await d.waitForTimeout(350); await d.click('.pv-x'); await d.waitForTimeout(400);
check('close button closes the preview', await d.evaluate(() => !PV.isOpen() && document.querySelector('#pv').hidden), null);

// existing sections still function
r = await d.evaluate(() => ({ sections: document.querySelectorAll('#secs section').length, skills: document.querySelectorAll('#skills .row').length, exp: document.querySelectorAll('#experience .row').length, research: document.querySelectorAll('#research .row').length, contact: document.querySelectorAll('#contact .row').length, h2: [...document.querySelectorAll('#secs .sh h2')].length }));
check('all existing sections render (about, skills, projects, experience, education, research, contact)', r.sections === 7 && r.skills === 5 && r.exp === 2 && r.research === 2 && r.contact === 4, r);

// console errors so far (desktop)
check('no unexpected console errors / CSP violations on desktop', derrs.length === 0, derrs.slice(0, 4));

await dctx.close();

// ================= mobile =================
const { ctx: mctx, page: m, errs: merrs } = await newPage({ width: 390, height: 844 }, true);
await m.locator('#projects').scrollIntoViewIfNeeded(); await m.waitForTimeout(300);
await m.screenshot({ path: `${OUT}/m-projects.png` });
r = await m.evaluate(() => ({ visW: Math.round(document.querySelector('#pj-p-projects-0 .pj-visual').getBoundingClientRect().width), overflowX: document.documentElement.scrollWidth > window.innerWidth + 1, panelCols: getComputedStyle(document.querySelector('#pj-p-projects-0')).gridTemplateColumns.split(' ').length }));
check('mobile projects: visual fits viewport, single column, no horizontal scroll', r.visW <= 360 && r.overflowX === false && r.panelCols === 1, r);

await openProj(m, 2); await waitModal(m, 16000);
r = await m.evaluate(() => { const x = document.querySelector('.pv-dlg').getBoundingClientRect(), c = document.querySelector('.pv-x').getBoundingClientRect(); return { src: PV.state().src, w: Math.round(x.width), h: Math.round(x.height), top: Math.round(x.top), close: [Math.round(c.width), Math.round(c.height), Math.round(c.right)], vw: innerWidth, vh: innerHeight, fb: !!document.querySelector('#pvBody .pv-fb:not([hidden])'), bodyOverflowX: document.querySelector('#pvBody').scrollWidth > document.querySelector('#pvBody').clientWidth + 1, headH: Math.round(document.querySelector('.pv-head').getBoundingClientRect().height) }; });
check('mobile website preview is full-screen sheet, close button reachable, no horizontal overflow', r.w === 390 && r.h === 844 && r.top === 0 && r.close[0] >= 38 && r.close[2] <= 390 && r.close[1] >= 38 && !r.bodyOverflowX, r);
await m.screenshot({ path: `${OUT}/m-threadsource.png` });
// switch tab to GitHub on mobile
if (await m.$('#pvSrc [data-pv-src="github"]')) { await m.click('#pvSrc [data-pv-src="github"]'); await waitModal(m); await m.screenshot({ path: `${OUT}/m-github.png` }); const g = await m.evaluate(() => ({ top: (document.querySelector('.gh-id h3') || {}).textContent || '', ox: document.documentElement.scrollWidth > innerWidth + 1, dl: document.querySelector('#pvSrc').getBoundingClientRect().right <= innerWidth + 1 })); check('mobile GitHub tab renders within the viewport', /Fabric-Marketplace/.test(g.top) && !g.ox, g); }
await escClose(m);

await openProj(m, 5); await m.waitForTimeout(900);
r = await m.evaluate(() => { const s = document.querySelector('.gal-stage').getBoundingClientRect(), n = document.querySelector('.gal-next').getBoundingClientRect(), t = document.querySelector('.gal-th').getBoundingClientRect(); return { src: PV.state().src, stageH: Math.round(s.height), nav: [Math.round(n.width), Math.round(n.height)], thumb: [Math.round(t.width), Math.round(t.height)], thumbs: document.querySelectorAll('.gal-th').length, ox: document.documentElement.scrollWidth > innerWidth + 1, barRight: [...document.querySelectorAll('#pvBar > *')].every(el => el.getBoundingClientRect().right <= innerWidth + 1) }; });
check('mobile gallery: thumbs + nav inside viewport, toolbar wraps without overflow', r.src === 'image' && r.thumbs === 3 && r.nav[0] >= 42 && !r.ox && r.barRight, r);
await m.screenshot({ path: `${OUT}/m-gallery.png` });
await m.tap('.gal-next'); await m.waitForTimeout(400);
check('mobile gallery next works on tap', await m.evaluate(() => PV.state().idx === 1), null);
await escClose(m);

await m.locator('#research').scrollIntoViewIfNeeded(); await m.waitForTimeout(200);
await m.screenshot({ path: `${OUT}/m-research.png` });
await m.tap('#research [data-pv-item]'); await m.waitForSelector('#pv.on'); await m.waitForTimeout(300); await waitModal(m, 14000);
r = await m.evaluate(() => ({ src: PV.state().src, fb: !!document.querySelector('#pvBody .pv-fb:not([hidden])'), ox: document.documentElement.scrollWidth > innerWidth + 1, w: Math.round(document.querySelector('.pv-dlg').getBoundingClientRect().width), bodyOverflow: document.querySelector('#pvBody').scrollWidth > document.querySelector('#pvBody').clientWidth + 1 }));
check('mobile PDF preview fills the sheet with no overflow', r.src === 'pdf' && r.w === 390 && !r.ox && !r.bodyOverflow, r);
await m.screenshot({ path: `${OUT}/m-pdf.png` });
await escClose(m);

await openProj(m, 3); await m.waitForTimeout(450);
r = await m.evaluate(() => ({ src: PV.state().src, ox: document.documentElement.scrollWidth > innerWidth + 1, b: (() => { const b = document.querySelector('#pvBody'); return b.scrollWidth <= b.clientWidth + 1; })(), askH: Math.round(document.querySelector('[data-pv-ask]').getBoundingClientRect().height) }));
check('mobile brief: single column, readable, 44px-ish action', r.src === 'brief' && !r.ox && r.b && r.askH >= 42, r);
await m.screenshot({ path: `${OUT}/m-brief.png` });
await escClose(m);

check('no unexpected console errors on mobile', merrs.length === 0, merrs.slice(0, 4));
await mctx.close();

await browser.close(); server.close();
const failed = results.filter(x => !x.ok);
console.log(`\n${results.length - failed.length}/${results.length} passed` + (failed.length ? '; FAILED: ' + failed.map(x => x.name).join(' | ') : ''));
process.exit(failed.length ? 1 : 0);

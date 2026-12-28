// Local stand-in for server/index.js: static files + /api/public/content, /api/public/github/:owner/:repo, /api/public/site-check
// so the preview system can be tested against production-like CSP and API shapes without PostgreSQL.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const ROOT = path.resolve(HERE, '..', '..');
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'application/javascript', '.png': 'image/png', '.json': 'application/json', '.css': 'text/css', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.pdf': 'application/pdf' };
const CSP = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: blob: https:; connect-src 'self' blob: data:; frame-src https:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'";

const GH_TTL = 10 * 60e3, SC_TTL = 5 * 60e3, ghCache = new Map(), scCache = new Map();
const cleanRepoPart = s => typeof s === 'string' && /^[A-Za-z0-9_.-]{1,100}$/.test(s) && s !== '.' && s !== '..';
async function github(owner, repo) {
  repo = repo.replace(/\.git$/i, '');
  if (!cleanRepoPart(owner) || !cleanRepoPart(repo)) return [400, { error: 'bad-repository', message: 'That is not a valid GitHub repository address.' }];
  const key = (owner + '/' + repo).toLowerCase(), now = Date.now(), hit = ghCache.get(key);
  if (hit && hit.exp > now) return [hit.status, hit.body];
  const hdr = { 'user-agent': 'RaviDhimanPortfolio/1.0', accept: 'application/vnd.github+json', 'x-github-api-version': '2022-11-28' };
  const get = async (u, accept) => { const c = new AbortController(), t = setTimeout(() => c.abort(), 9000); try { return await fetch(u, { headers: accept ? { ...hdr, accept } : hdr, signal: c.signal }); } finally { clearTimeout(t); } };
  let out, status = 200, ttl = GH_TTL;
  try {
    const r = await get(`https://api.github.com/repos/${encodeURIComponent(owner)}/${encodeURIComponent(repo)}`);
    if (r.status === 404) { out = { error: 'not-found', message: 'Repository not found, or it is private.' }; status = 404; ttl = 2 * 60e3; }
    else if (r.status === 403 || r.status === 429) {
      const reset = Number(r.headers.get('x-ratelimit-reset')) * 1000 || now + 5 * 60e3;
      out = { error: 'rate-limited', message: 'GitHub is rate-limiting requests right now.', retryAt: new Date(reset).toISOString() }; status = 429; ttl = 60e3;
    } else if (!r.ok) throw new Error('GitHub responded ' + r.status);
    else {
      const j = await r.json(), login = (j.owner && j.owner.login) || owner, name = j.name || repo;
      let readme = null;
      try {
        const rr = await get(`https://api.github.com/repos/${encodeURIComponent(login)}/${encodeURIComponent(name)}/readme`, 'application/vnd.github.raw');
        if (rr.ok) readme = { markdown: (await rr.text()).slice(0, 80000) };
      } catch (e) { /* optional */ }
      out = { ok: true, repo: { full_name: j.full_name, name, owner: login, avatar: (j.owner && j.owner.avatar_url) || '', description: j.description || '', html_url: j.html_url, homepage: j.homepage || '', language: j.language || '', stars: j.stargazers_count || 0, forks: j.forks_count || 0, topics: Array.isArray(j.topics) ? j.topics.slice(0, 12) : [], default_branch: j.default_branch || 'main', license: (j.license && j.license.spdx_id) || '', updated_at: j.pushed_at || j.updated_at || null, archived: !!j.archived }, readme, fetchedAt: new Date().toISOString() };
    }
  } catch (e) { out = { error: 'unavailable', message: 'GitHub could not be reached right now.' }; status = 502; ttl = 45e3; }
  ghCache.set(key, { exp: Date.now() + ttl, status, body: out });
  return [status, out];
}
const publicHost = h => {
  h = String(h || '').toLowerCase().replace(/^\[|\]$/g, '');
  if (!h || h === 'localhost' || /\.(local|internal|localhost|home\.arpa)$/.test(h)) return false;
  if (h === '::1' || /^f[cd][0-9a-f]{2}:/.test(h) || /^fe80:/.test(h)) return false;
  if (/^\d{1,3}(\.\d{1,3}){3}$/.test(h)) { const p = h.split('.').map(Number); if (p.some(n => n > 255) || p[0] === 0 || p[0] === 10 || p[0] === 127 || (p[0] === 169 && p[1] === 254) || (p[0] === 192 && p[1] === 168) || (p[0] === 172 && p[1] >= 16 && p[1] <= 31) || (p[0] === 100 && p[1] >= 64 && p[1] <= 127)) return false; }
  return true;
};
async function siteCheck(raw) {
  let u; try { u = new URL(raw); } catch (e) { return [400, { error: 'bad-url', message: 'That is not a valid link.' }]; }
  if (!/^https?:$/.test(u.protocol) || !publicHost(u.hostname)) return [400, { error: 'bad-url', message: 'Only public http(s) links can be checked.' }];
  const key = u.href, now = Date.now(), hit = scCache.get(key);
  if (hit && hit.exp > now) return [200, hit.body];
  const out = { url: u.href, reachable: false, embeddable: 'unknown', reason: 'unreachable', status: 0, contentType: '', redirect: '', checkedAt: new Date().toISOString() };
  try {
    const c = new AbortController(), t = setTimeout(() => c.abort(), 7000);
    let r;
    try { r = await fetch(u.href, { redirect: 'manual', signal: c.signal, headers: { 'user-agent': 'Mozilla/5.0 (compatible; RaviDhimanPortfolioPreview/1.0)', accept: 'text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8' } }); } finally { clearTimeout(t); }
    const loc = r.headers.get('location');
    out.status = r.status; out.reachable = r.status >= 200 && r.status < 400;
    if (out.reachable && r.status >= 300 && loc) { try { out.redirect = new URL(loc, u).href; } catch (e) { } }
    out.contentType = (r.headers.get('content-type') || '').split(';')[0].toLowerCase();
    const xfo = (r.headers.get('x-frame-options') || '').toLowerCase();
    const fa = ((r.headers.get('content-security-policy') || '').match(/frame-ancestors\s+([^;]+)/i) || [])[1] || '';
    if (/deny|sameorigin/.test(xfo)) { out.embeddable = 'no'; out.reason = 'x-frame-options'; }
    else if (fa) { const toks = fa.trim().toLowerCase().split(/\s+/); if (toks.includes('none') || (!toks.includes('*') && !toks.includes('https:') && !toks.includes('http:'))) { out.embeddable = 'no'; out.reason = 'csp-frame-ancestors'; } else { out.embeddable = 'yes'; out.reason = 'ok'; } }
    else if (!out.reachable) out.reason = 'http-' + r.status;
    else if (/^(application\/pdf|text\/html|application\/xhtml)/.test(out.contentType)) { out.embeddable = 'yes'; out.reason = 'ok'; }
    else out.reason = 'content-type';
  } catch (e) { out.reason = (e && e.name === 'AbortError') ? 'timeout' : 'unreachable'; }
  scCache.set(key, { exp: Date.now() + SC_TTL, body: out });
  return [200, out];
}

export function contentPayload(extraProjects) {
  const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'server', 'seed.json'), 'utf8'));
  const sections = seed.sections.map((s, i) => ({
    id: i + 1, slug: s.slug, title: s.title, street: s.street, color: s.color, icon: s.icon, layout: s.layout,
    items: s.items.map(x => ({ title: x[0], body: x[1], icon: x[2], url: x[3] || '', details: x[4] || '', live_url: '', repo_url: '', doc_url: '', project_type: '', category: '', status: '', featured: false, tech: '', images: [], preview_image: '' }))
  }));
  if (extraProjects && extraProjects.length) sections.find(s => s.slug === 'projects').items.push(...extraProjects);
  return { settings: seed.settings, sections };
}

export function startPreviewServer(port, opts = {}) {
  const server = http.createServer(async (req, res) => {
    const u = new URL(req.url, 'http://x');
    const send = (status, body, type) => { res.writeHead(status, { 'content-type': type || 'application/json; charset=utf-8', 'cache-control': 'no-store', 'content-security-policy': CSP, 'x-content-type-options': 'nosniff', 'referrer-policy': 'strict-origin-when-cross-origin' }); res.end(typeof body === 'string' || Buffer.isBuffer(body) ? body : JSON.stringify(body)); };
    if (u.pathname === '/api/public/content') return send(200, contentPayload(opts.extraProjects));
    if (u.pathname.startsWith('/api/public/github/')) {
      const [, , , , owner, repo] = u.pathname.split('/');
      try { const [st, body] = await github(decodeURIComponent(owner), decodeURIComponent(repo)); return send(st, body); } catch (e) { return send(502, { error: 'unavailable' }); }
    }
    if (u.pathname === '/api/public/site-check') {
      if (opts.siteCheck) return send(200, opts.siteCheck(u.searchParams.get('url') || ''));
      try { const [st, body] = await siteCheck(u.searchParams.get('url') || ''); return send(st, body); } catch (e) { return send(502, { error: 'unavailable' }); }
    }
    let p = decodeURIComponent(u.pathname);
    if (p === '/') p = '/index.html';
    let f = path.join(ROOT, p);
    if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) {
      if (p.startsWith('/api/')) return send(404, {});
      if (p.startsWith('/assets/')) return send(404, 'not found', 'text/plain');
      f = path.join(ROOT, 'index.html');
    }
    res.writeHead(200, { 'content-type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream', 'cache-control': 'no-store', 'content-security-policy': CSP });
    res.end(fs.readFileSync(f));
  });
  return new Promise(r => server.listen(port, '127.0.0.1', () => r(server)));
}

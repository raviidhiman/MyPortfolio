# Project preview tests (Node + Playwright)

Browser tests for the dynamic project preview showcase (`tools/project_preview.js` / `.css`, `tools/projects.json`,
`/api/public/github/...`, `/api/public/site-check`). They use the locally installed Chrome (`channel: 'chrome'`).

    cd tests/preview
    npm install                 # playwright-core only (no browser download)
    npm test                    # local suite against the built index.html (~55 checks, desktop + phone)
    npm run live                # smoke test against the deployed site (default https://raviidhiman.onrender.com)

* `pv-server.mjs` serves the repository root the way the Express app does (CSP with `frame-src https:` / `img-src …
  https:`, the public content payload from `server/seed.json` plus extra test projects, a GitHub proxy and a
  site-check endpoint), so the suite runs without PostgreSQL or the Node server.
* `pv-test.mjs` covers: project cards/tabs and lazy loading (no iframe before opening), website preview (live frame,
  responsive widths, fullscreen, Escape layers, focus return), blocked / offline sites falling back, GitHub previews
  (normal repo, missing repo, README sanitising — no scripts/iframes, reload), image gallery (prev/next, zoom,
  fullscreen, broken image + error state, lazy loading), PDF preview (page/zoom controls, download link, fallback),
  document card, project brief (Ask Kookie), mobile sheet layout, empty states and console/CSP cleanliness.
  Screenshots are written to `tests/preview/shots/` (ignored by git).
* `pv-live.mjs` is the production smoke check: runs the same flows on the live deployment (set `PV_BASE` to point it
  somewhere else), verifies the real project data, the GitHub proxy / site-check APIs, CSP headers via behaviour,
  desktop + mobile, and writes screenshots to `tests/preview/shots-live/`.

The tests hit the real GitHub API (through the proxy) and the live project sites, so a run needs network access and can
take a couple of minutes; a wake-up delay from Render's free plan is tolerated.

# Project preview tests (Node + Playwright)

Browser tests for the dynamic project preview showcase (`tools/project_preview.js` / `.css`, `tools/projects.json`,
`/api/public/github/...`, `/api/public/site-check`). They use the locally installed Chrome (`channel: 'chrome'`).

    cd tests/preview
    npm install                 # playwright-core only (no browser download)
    npm test                    # local suite against the built index.html (~70 checks, desktop + phone + reduced motion)
    npm run live                # smoke test against the deployed site (default https://raviidhiman.onrender.com)

* `pv-server.mjs` serves the repository root the way the Express app does (CSP with `frame-src https:` / `img-src …
  https:`, the public content payload from `server/seed.json` plus extra test projects, a GitHub proxy and a
  site-check endpoint), so the suite runs without PostgreSQL or the Node server.
* `pv-test.mjs` covers: project cards/tabs and lazy loading (no iframe before opening), website preview (live frame,
  responsive widths, fullscreen, Escape layers, focus return), **Live / Images / Both** switching for a project with a
  live site plus screenshots (default Both, rotation live → screenshot 1 → screenshot 2 → live with the iframe staying
  mounted, pause on touching the content, pause/play button, saved `pv_mode_v1` preference restored on reopen,
  reduced-motion starts paused with no progress animation, Play opts in), rejection of web-page URLs stored in gallery /
  preview-image fields (the production ThreadSource data shape), blocked / offline sites falling back, GitHub previews
  (normal repo, missing repo, README sanitising — no scripts/iframes, reload), image gallery (prev/next, zoom,
  fullscreen, broken image + error state, lazy loading), PDF preview (page/zoom controls, download link, fallback),
  document card, project brief (Ask Kookie), mobile sheet layout, empty states and console/CSP cleanliness.
  Rotation timings are shortened per test through `PV._setRotation({live,image})` (restored afterwards).
  Synthetic projects (`Test Live Shots`, `Test Live Bad Shots`) are injected by `pv-server.mjs` through `extraProjects`.
  Screenshots are written to `tests/preview/shots/` (ignored by git).
* `pv-live.mjs` is the production smoke check: runs the same flows on the live deployment (set `PV_BASE` to point it
  somewhere else), verifies the real project data, the rotation control + progress bar, the Images tab (real screenshots,
  not page URLs), that `/api/public/content` no longer serves page URLs as gallery / preview images, the GitHub proxy /
  site-check APIs, CSP headers via behaviour, desktop + mobile, and writes screenshots to `tests/preview/shots-live/`.

The tests hit the real GitHub API (through the proxy) and the live project sites, so a run needs network access and can
take a couple of minutes; a wake-up delay from Render's free plan is tolerated.

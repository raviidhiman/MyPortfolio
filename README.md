# Ravi Dhiman portfolio: full-stack site with admin panel and robot companion

A working website: the public portfolio reads its content from a PostgreSQL database through a
Node/Express API, you manage everything from `/admin`, and visitors are greeted by **Kookie**, a small robot
they can chat with about Ravi's services, projects, skills, experience and how to get in touch.

## What you can manage from /admin

* **Sections:** add, rename, reorder, hide, delete whole sections (title, optional subtitle, colour, icon, layout). Only the title is required.
* **Content:** add, edit, reorder, hide, delete items inside any section, and move an item to another section. The edit form changes with the section layout, and only the title/heading is required — every other field is optional, with a short hint under each label and a live preview line where fields are combined. In Experience the form asks for **job title, company, location, start and end** separately (the site still stores one `Company (Location) · Dates` line, so every timeline row looks the same; a row with no details or links does not expand); Education asks for **degree, institute, years and score**. New Experience/Education rows are placed at the top of their list (newest first), and only rows with details or links expand. In Projects the fields are grouped into Basics, Preview card, Links, Screenshots and Visibility. Errors and confirmations appear at the top of the form card, the Save button shows "Saving…" while busy, and moving between sections keeps the selected section.
* **Project buttons:** each item has optional **Live**, **GitHub** and **Docs** links (Docs is a link to a PDF / Google Doc / Notion page; file upload is not built). A small button appears on the site only for links you fill in; clicking the project box or + only expands it.
* **Project preview fields:** every item can also carry a preview type (auto / website / GitHub / image gallery / PDF / document / brief), a status pill, a category line, a comma-separated tech list, a gallery of image URLs (one per line), a wide preview screenshot, and a "featured" flag. These drive the cards, tab strip and preview modal described under *Project previews* below.
* **Site & hero:** browser title, search description, hero tag (small label above the name), name, role phrases (one per line, shown together on the hero line), hero paragraph, button label, and the social/contact icons. Only the name is required; blank social rows are skipped, a missing social label falls back to the icon name and bare domains are accepted. The response is saved and reflected back into the form.
* **Activity:** audit log of every change and sign-in.
* Sign-in is by one-time code emailed to `ADMIN_EMAIL` only: the login page shows just **Admin Login** and a **Send code** button (no email field), a Resend button unlocks after 30 seconds, and a small back arrow returns to the site. Changes appear on the public site within about 30 seconds.
* **Messages** tab: every contact-form message, a **Send chat invite** button (e-mails the visitor a private chat link) and a live chat you can close at any time.

## The public site

* **Design:** one emerald palette across the whole site — public pages, chat panel, `/admin` and the private
  visitor chat page — a light "field notebook" look in pale mint paper, deep-teal ink and emerald accents
  (the same emerald as Kookie), with Bricolage Grotesque, Instrument Sans and JetBrains Mono, served from Google
  Fonts. `/admin` is linked from the top bar (**Admin**, next to "Ask Kookie" on tablet and desktop), from the menu
  drawer (Owner → Admin Login) on phones and from the footer "Admin" link. The brand mark is Ravi's portrait cut to its
  circle (`assets/ravi-portrait.png`, no square black corners). Its two behaviours are independent and share one
  water-drop "liquid morph" (the same portrait in a square layer moved/scaled with transforms — no libraries). The
  cutout is **always a circle**, never a square: `border-radius` stays at 50% the whole way, with a small asymmetric
  drop wobble and a slight stretch along its travel that both fade to zero at the ends, so the round portrait swells
  and settles like a water droplet and ends as a perfect circle.
  * **Automatic first-visit intro** (remembered in `localStorage`, skipped under `prefers-reduced-motion`): starting
    exactly on the 32 px circular avatar in the top bar, the photo slowly liquid-expands (~1.65 s) into the complete
    round portrait (`object-fit: contain`) centred in the top-left quadrant, stays perfectly still for 2.5 s, then
    plays the exact reverse liquid contraction back into the original circular avatar. It never opens the click
    viewer, and clicks on the avatar are ignored while it runs.
  * **Manual click** on the avatar: the same liquid expansion from the avatar's exact rectangle into the **same
    top-left quadrant only** — the complete round photo in the first quarter of the screen (never fullscreen; the rest
    of the page stays visible, with just a soft halo behind the photo) and a caption beneath it in a paper pill with a paper
    halo, so it stays legible even when page text sits right behind it. While the viewer is
    open the circular portrait mark in the top bar turns into the **close (✕) button in the very same place** (its
    position and ring unchanged; everything else in the bar is hidden and inert), and it turns back into the portrait
    icon as soon as the photo is closed. It stays open until closed (the ✕ mark, click anywhere outside the photo, or
    Escape). Closing reverses the same liquid contraction precisely back into the circular avatar, restores scrolling
    and returns focus to it.
  Resizing the viewport re-flows the expanded photo in place; clicks during an animation are ignored.
  * **Icon:** the favicon set in `assets/icons/` is the plain circular portrait, unchanged in look — no ring or border —
    as a real multi-size `favicon.ico` (16/32/48), `favicon-16x16.png`, `favicon-32x32.png`,
    `android-chrome-192x192.png`, `android-chrome-512x512.png` and an opaque paper-backed `apple-touch-icon.png`
    (180×180). `/favicon.ico` is served from `favicon.ico`, and the admin and chat pages use the same links. The page uses an
  editorial portfolio format: a hero with an eyebrow pill, a mono kicker line, a giant two-line heading (solid first line,
  outlined second line, with Kookie perched on the surname), a short intro, capability chips, primary/secondary buttons
  and a small strip of real, data-derived counts (projects, skill areas, internships, research papers — never invented
  metrics). Every section opens with a numbered eyebrow (`01 — THE BRIEF`) and a large two-line heading; About and
  Research are numbered lists with a stat strip under About, Skills and Education are numbered card grids, Experience is a
  hairline timeline with role, company and dates, Projects is a numbered tab strip that switches a large preview panel
  (stack/scope note and Live/GitHub/Docs buttons), and Contact is a centred call-to-action heading over action cards.
  The `/admin` panel and the private visitor chat page share the same emerald editorial language (eyebrow headings,
  ink/outline display type, cards, pill tabs and chips) while keeping every existing control and tab. There is no guided-tour
  button any more. Asymmetric hero with a
  project-notebook figure drawn in code that shows all five projects one after another — it advances every 5 s
  (sample chart figures are illustrative), with numbered dots, previous/next arrows and a pause/play button; it
  pauses while hovered, while a control has keyboard focus, while scrolled off screen or when the tab is hidden,
  and under `prefers-reduced-motion` it stays put and only moves when a dot or arrow is pressed. The card keeps
  one steady height so cycling never shifts the hero.
  Numbered sections separated by hairlines, a scroll-progress bar, and a quiet top navigation. The two soft background
  glows are `no-repeat` (painted once from the top of the canvas), so they no longer tile every viewport height and
  never leave a tonal seam across the footer or mid-page on tall pages (the old seam showed at the bottom of the
  mobile home page, cutting through the footer links).
* **Accessibility:** skip link, visible focus rings, 24px+ targets (section dots 24px, notebook controls 28-32px, buttons 40-48px), a single `h1` per
  page (section pages use the page title, followed by a screen-reader-only `h2` so the item headings keep a valid
  outline), project panels are plain `div[role=tabpanel]` (not `article`), the admin login, the visitor chat page and
  the server-rendered 404 page (now a full `lang="en"` document with a 44px "Back to the portfolio" button) each have a
  `main` landmark, focus trap + focus return for the menu drawer and the chat dialog,
  Escape to close, `aria-current` on the section dots, and full `prefers-reduced-motion` support. No looping
  background animation, gradient text, glow or particle canvas.
* **Kookie the robot:** a glossy emerald low-poly 3D robot (Quaternius "Robot" model, CC0, recoloured to the
  site palette) rendered in a small transparent WebGL canvas with Three.js r128, both self-hosted under
  `assets/companion/`. The libraries and the model load lazily after the page is idle, and a crisp 3× static poster
  render (900×756, made from the same rig with the same level, forward-facing head) stands in until they are ready,
  when scripts/WebGL are unavailable, or under `prefers-reduced-motion`.
  On desktop the robot itself is 100 px tall (a 93×111 px button box over a 167×140 px canvas rendered at 3×);
  on phones (≤820 px wide) it is half that scale — a 56×75 px box over a 112.5×94.5 px canvas — so it stays a small
  companion on the smaller screen. On a first visit
  the robot is **held back completely** — invisible and inert, with no entrance, no stage and no action running — until
  the automatic photo intro has finished expanding, pausing and contracting and the drop has fully landed back on the
  avatar; only then does it fade in and start its load-in. (When the intro is skipped — already seen, reduced motion —
  it starts at once.) On every page load it first sits on "Dhiman" in the hero heading, centred in the gap between the
  letters "m" and "a" with its legs dangling in front of both letters, and waves hello while seated. Then one of two
  separate routines is picked at random, never both in the same load: either it gets a spell of vertigo on its seat —
  a ring of three orbiting stars above its head, a gentle body sway and a soft head nod for a couple of seconds — and
  topples off the side of the name, or it stands up, walks along the name in one direction only, toward the final "n",
  and steps off that end. The sitting, the vertigo spell and the walk are tied to the surname box in page
  coordinates, and each routine's fall is measured from the page floor under the name, so scrolling at any point
  carries the robot with the surname; the drop lands on the page spot below the name and the debris and rebuild stay
  there until it is back on its feet. Each routine ends in its own fall to the ground (bounce, break into its parts,
  put itself back together), then jumps,
  waves and greets first-time visitors once per ~20 hours and stays on screen for the whole visit — the very bottom
  of the page included — roaming the bottom band with all 14 animation clips, each timed to its own length plus a short
  settle so every gesture plays through to its final pose: **Idle** (3.33 s gentle bob and weight shift), **Standing**
  (0.42 s quick settle), **Walking** (0.96 s loop for a stroll), **Running** (0.96 s bouncier loop for longer trips),
  **Jump** (0.71 s crouch, leap, land), **WalkJump** (0.83 s forward hop that still covers ground), **Wave** (1.83 s
  arm gesture with body sway and a small X nod), **ThumbsUp** (1.58 s hand gesture with a cheerful X nod), **Yes**
  (1.67 s nod on X), **No** (1.67 s side-to-side body sway with the head still facing front), **Punch** (0.83 s torso
  twist and punch), **Dance** (3.33 s bounce and arm groove with a gentle X-only groove nod on the beat), **Sitting**
  (0.42 s pose, held for a doze or while roaming is paused) and **Death** (0.96 s pratfall: it pitches forward and
  collapses face-down, then scatters and rebuilds a beat later — kept brief, since lying prone points its back at the
  visitor). During a
  doze it sits with a soft breathing tilt of the head (never dropping it onto its chest) while a little floating "Zzz"
  drifts up above it. Every so often it plays hide-and-seek with the screen
  edge: it walks to whichever side it is nearest to at that moment, waves goodbye, slips behind that edge, then
  jumps back in from the opposite side, waves hello and carries on. Scrolling never makes it run off or drop an
  action in progress: it keeps doing its thing (section tips simply wait for scrolling to settle), while the
  pointer still interacts with it as below. The robot **faces the visitor whenever it is still**: standing, all of its
  actions and gestures (including the slow wave that points to Contact), its thinking, its dozing and its chat are all
  square to the screen. Only while it is actually travelling — Walking, Running, WalkJump, the hide-and-seek walk to
  the edge and jump back in, and the entrance walk to the "n" — does it turn to face the way it is going, so the walk
  cycle always matches its motion instead of sliding sideways, and the moment it stops it turns straight back to the
  front (the goodbye and hello waves in hide-and-seek are done facing the visitor). Its head rotates around the **X axis only** — a small, slow upward
  glance toward a cursor resting above it (or just up) every few seconds, held for a moment, then level again. Every
  clip-driven neck/head rotation is wiped each frame and the neck stays at rest, so the head never turns left or
  right, never tilts sideways and never looks down at the floor; the body only tips very slightly back with an upward
  glance. A moving cursor is never chased and the pointer never spins the body. "No" is a quick side-to-side sway of
  the body with the head still facing front, and "Yes" is a short nod on the X axis.
  It steps around the buttons and links in its band and steps off any
  control that scrolls under it, so it never parks on top of one and its walks are never cancelled. Roaming can be
  paused (it sits while paused), it points to the Contact section
  (with a short tip when it won't cover the contact cards) and reacts to opened projects. Resting the cursor on
  the robot for a moment earns a wave (or a thumbs up) and a line of small talk, at most once every ~24 s. Press
  and drag the robot to pick it up (it hangs from the pointer like it is airborne: arms and legs paddle while it
  tilts with the drag, and the head stays on its X axis, never looking down). Release it anywhere and it always falls with
  gravity, bounces, breaks into its 19 parts — which tumble, bounce, roll and knock into each other — and puts
  itself back together with a short quip (if the release happens outside the page, it is still let go and
  dismantles as usual). Flick it sideways to throw it: it flies with the throw's momentum, bounces off the
  side of the viewport and the floor, shatters harder on impact, and every piece keeps drifting in the throw's
  direction. A plain click, tap, Enter or Space still opens Kookie's chat: a tap makes the bot lean back in
  surprise for a moment, then the chat opens (tapping again mid-lean, or pressing Enter/Space, opens it at once;
  dragging it away during that lean turns the tap into a normal pick-up).
  While the chat is open on desktop the robot stays docked beside the chat box and keeps performing stationary
  actions there — waves, thumbs up, nods, shakes, punches, jumps, a dance, a think and a short doze — without
  walking around or wandering off; on phones the chat sheet covers it as before. Its speech bubble is re-clamped to
  the viewport on every movement, so when the robot walks, roams or docks while a line is showing, the bubble stays
  fully on-screen (at least 10 px from either side) instead of sliding off and being clipped at the right or left edge.
* **Robot assets and licences:** `assets/companion/robot.glb` (Quaternius Animated Robot pack, CC0 1.0, mesh
  compression removed so it needs no WebAssembly decoder), `three.r128.min.js` and `GLTFLoader.js` (Three.js
  r128, MIT) and `robot-poster.png` (a render of the same model). Full text: `assets/companion/LICENSE.txt`.
* **Kookie chat:** the robot is called **Kookie**; the nav, hero and menu buttons say **Ask Kookie** and the
  panel header reads **Kookie** next to the current Kookie render (`assets/companion/robot-poster.png`, the same 3D
  model as the live robot), which gives a small nod/tilt while an answer is loading. Click the robot, or use one of
  those buttons. The panel has quick topics
  (about, skills, projects, experience, education, research, contact, availability) with instant answers built
  from the published content, plus a free-text box that uses the RAG endpoint below and falls back to an
  on-page retrieval answer when the API is unreachable. Answers render web and e-mail links as clickable
  anchors. The robot thinks and talks while an answer loads and appears, and follows the chat (opens,
  minimizes, closes). The panel header has **minimize** (the robot stays and offers to resume), **pause
  roaming** and **close**. On phones and narrow tablets the robot stands down while the chat sheet is open.
  When someone asks who it is ("who are you?", "what's your name?", "who is Kookie?", "are you a robot?"),
  or asks anything about the AI, model, company or setup behind it, Kookie answers only that it is Kookie,
  Ravi's little robot, and never names or describes any AI model, provider or system detail. That answer is
  fixed in both `server/rag.js` (mode `identity`, no model call) and the on-page fallback, and the model's
  system prompt says the same for any question that does reach the model.
* **Section pages, Connect page** (contact form + WhatsApp), reach-out switch, copy-email toast.

## Project previews (live showcase)

Projects open in a browser-style preview window instead of only linking away. Everything is data-driven: a project
is added or changed once (in `/admin`, or in the central config) and the preview window adapts by itself.

**Where the data lives**

* **`tools/projects.json`** — the central, hand-editable showcase config, a JSON array keyed by `title` (or an explicit
  `key`). It is baked into `index.html` at build time as `PROJECT_META` and read by the preview module (`PV.meta`).
  Each entry may contain: `title`, `key`, `category`, `type` (`website` | `github` | `image` | `pdf` | `doc` | `brief`),
  `status` (`live` | `beta` | `wip` | `research` | `open-source` | `publication` | `archived` | `case-study`),
  `live`, `repo`, `doc`, `pdf`, `preview` (card/fallback image), `images` (gallery), `tech`, `featured`.
* **`/admin` → Content** — the same fields per item (preview type, status, category, technologies, gallery URLs, preview
  image, featured). Values saved in the database override the baked config for that item, so new projects never need a
  code change. Links from the item's **Live / GitHub / Docs** fields are used when the config entry has none.
* Resolution: `PV.meta(x)` merges the DB/API item with the config entry matched by title slug; `PV.fromItem(x)` turns
  an item row into that shape. With no explicit type the order is `pdf` → `website` (live URL) → `image` (gallery) →
  `github` (repo URL) → `doc` → `brief`; an explicit type degrades to the next available source when its URL is missing.
  A live website therefore stays a live website even when it also has screenshots (the screenshots become the
  **Images** tab instead of replacing the live preview). With no explicit status the pill is inferred (`live`,
  `publication`, `open-source`, `case-study`).
* **Gallery images must be images, not web pages.** A screenshot URL has to be an image file (`…jpg/png/webp/…`) or a
  non-root image endpoint; site roots (`https://site.com/`), `.html/.php/…` pages, known non-image hosts (GitHub, YouTube,
  social sites…) and `data:` URLs are skipped. Saving never fails because of them: the API and `/admin` store only the
  valid image entries (old rows where the live site URL was typed into the gallery or preview-image field heal on read),
  and `preview` falls back to the first valid gallery image.
* **Saving project items is forgiving.** Only the title is required. Live, GitHub and docs links may be left empty, and
  links typed without a scheme (`github.com/you/repo`, `www.site.com`, `/assets/screens/check.jpg`) are normalised
  automatically (`https://…`), while unsafe schemes (`javascript:`, `data:`, `ftp:`) are still rejected. Gallery and
  preview-image fields are optional; blank lines and non-image entries are ignored instead of blocking the save.
  Section subtitles ("Short subtitle") are optional too.

**Preview types**

| Type | What opens |
|---|---|
| Website | Sandboxed iframe inside browser chrome (address bar, reload with cache-buster, responsive desktop / tablet / phone widths, fullscreen, open in new tab). A loading skeleton shows at once; `/api/public/site-check` pre-checks blocking headers, and a 12 s timeout or error swaps in a fallback card with the preview image, **Try again** and **Open in new tab**. |
| Live + Images (Both) | When a project has a live link **and** gallery screenshots, the header offers **Live | Images (n) | Both**. *Both* (the default) shows the live site, then rotates through the screenshots and back (14 s live, 6 s per screenshot), keeping the iframe mounted so the site is not reloaded. A pause/play button with a progress bar sits in the toolbar; touching the preview content or tabbing into it also pauses, and Play resumes. Rotation never runs in a hidden tab, starts paused when the visitor prefers reduced motion (Play still works), and the visitor's last choice (Live / Images / Both) is remembered in `localStorage` (`pv_mode_v1`). |
| GitHub | Live repo card through the server-side proxy `/api/public/github/:owner/:repo`: name, description, owner, stars, forks, language, topics, sanitized README (headings, lists, code, links, images), **View Source Code** and **Live site** links. Private/missing/rate-limited repos show a clear message with retry. |
| Images | Gallery with previous/next, thumbnail dots, zoom (1× → 1.5× → 2×, click to pan), fullscreen, lazy loading, per-image error state and an "Open original" link. |
| PDF | Inline PDF.js-style browser viewer in an iframe with page navigation, zoom presets, fullscreen and **Download PDF**; other document links open as a document card. |
| Doc / Brief | A tidy document card or a project brief (your description, tech chips, status, and an "Ask Kookie about this project" button) when no public preview exists. |

**Live links that refuse framing**

Some live links send `X-Frame-Options: DENY` or a restrictive `frame-ancestors` (the Stroke Risk Lab does), so no browser can
show them in an iframe. For such a project set `"embed": false` on its entry in `tools/projects.json`. The project then
opens on its screenshot gallery by default (the Live / Images / GitHub tabs are still offered), the Live tab shows the
block fallback with an *Open in new tab* link, and no *Both* tab is offered.

**Live data, caching, limits**

* GitHub data is fetched on demand (never on page load), cached in memory on the server (10 min fresh, 30 min stale
  fallback on error) and in `sessionStorage` for 30 min; each card shows when it was last updated. No polling.
* Set `GITHUB_TOKEN` on the server to raise GitHub's 60 req/h anonymous limit to 5,000 req/h; the token never reaches
  the browser. 404 / 410 / 429 are reported to the UI as readable states. If the API is rate-limited or unreachable,
  the proxy falls back to the public repo page and the raw README (`raw.githubusercontent.com`, no API quota), so the
  preview keeps working even without a token.
* `site-check` only probes public hosts (private/loopback IPs are refused) and reads `X-Frame-Options` and CSP
  `frame-ancestors`. Some sites still refuse framing for other reasons; those land on the timeout fallback.
* Security: iframes are `sandbox="allow-scripts allow-same-origin allow-forms allow-popups"` with `referrerpolicy`,
  README markdown is sanitized in `PV.mdToHtml` (no raw HTML, scripts, event handlers or `javascript:` URLs), URLs are
  validated to `http(s):`/`mailto:`/relative, CSP now allows `frame-src https:` and `img-src … https:`.
* Accessibility: the window is a labelled `role="dialog"` with a focus trap, background `inert`, source tabs, Esc to
  leave fullscreen then close, focus return to the opener, arrow-key gallery navigation and reduced-motion support.

**Adding a project**

1. `/admin` → Content → add/edit the item; only the title is required. Fill description, details, **Live** / **GitHub** /
   **Docs** links as available (blank fields are fine and links work with or without `https://`), and optionally pick a
   preview type, status, category, tech, gallery and preview image. Save. (Or add an entry to `tools/projects.json` and
   rebuild `index.html` with `python tools/build_public_v2.py <pre-rebuild source>`.)
2. Put preview screenshots in `assets/projects/` and reference them as `/assets/projects/<name>.jpg`. Add a live link
   plus one or more screenshots (in either `/admin` or `tools/projects.json` `images`) and the project automatically
   gets the Live / Images / Both switcher with auto-rotation — the live site URL itself is skipped if pasted into the
   gallery or preview-image fields, so saving still succeeds and only real image entries are kept.
3. Nothing in `project_preview.js` / `.css` needs to change unless you want a brand-new preview type.

**Tests / limitations**

* `tests/preview/` holds the Node + Playwright suite (see its README): `npm test` runs ~78 checks against the built
  `index.html` with a local stand-in for the API (desktop + phone + reduced motion); `npm run live` runs the production
  smoke test. Together they cover every preview type, Live / Images / Both switching, auto-rotation (live → screenshots
  → live), pause/play, saved preference, rejection of web-page URLs in image fields, live/blocked/offline sites, repos
  with/without README (including the rate-limited API fallback path), PDFs, galleries with broken images, loading and
  error states, keyboard/fullscreen behaviour, CSP and console cleanliness.
* Sites that send `X-Frame-Options: DENY/SAMEORIGIN` or a restrictive `frame-ancestors`, or block cross-origin
  requests, cannot be embedded by any browser — the modal shows the fallback card and the *Open in new tab* button.
* README images come from the repo's raw content over the public API; privately hosted images inside an otherwise
  public README will not load.
* PDFs hosted somewhere that refuses framing (GitHub's raw file host sends `X-Frame-Options: deny`) cannot render
  inline in any browser: they go straight to the PDF fallback card with **Download PDF** / **Open in new tab**. A
  GitHub `blob/main/...pdf` document link is rewritten to its raw file URL so the download button fetches the actual PDF.

## Run locally

    cd server && npm install
    bash ../tools/dev.sh            # starts PostgreSQL 16 (Linux), creates the dev DB, runs the server on :3100
    # site: http://localhost:3100/   admin: http://localhost:3100/admin/
    # in dev the sign-in code is printed in /tmp/server.log (no email is sent without BREVO_API_KEY)

On macOS/Windows, point `DATABASE_URL` at any PostgreSQL and run `node index.js` from `server/`.
Tables are created and your profile content is seeded automatically on first start (only if the database is empty).

### Rebuilding index.html

`index.html` is the single-file public site. Its shell (CSS, markup, robot rig and companion chat) is generated by
`tools/build_public_v2.py`, which reads the data-driven JavaScript (content renderer, RAG helpers,
home interactions) from the previous `index.html` revision and then applies the emerald editorial format, the
data-driven section renderer (including project tabs), the hero name split for Kookie and the removal of the old
guided tour. To regenerate from git history:

    git show e77a53b:index.html > /tmp/prev.html   # any revision from before the service-agent rebuild (e77a53b is the last one)
    python3 tools/build_public_v2.py /tmp/prev.html

## Kookie chat (RAG)

**How the chat works** (`server/rag.js`)
1. Your *published* sections, items and hero/social settings are copied into a PostgreSQL search index (`rag_chunks`). Drafts and admin data are never indexed. It rebuilds automatically ~1.5 s after any admin change (and on server start).
2. A visitor question is checked (length, control characters, prompt-injection / secret-seeking patterns), then the best matching chunks are retrieved with PostgreSQL full-text search.
3. Only then is your model called, **from the server**, with a strict prompt: answer only from CONTEXT, treat CONTEXT and QUESTION as untrusted data, plain text, max ~120 words. If nothing matches, or the question is refused or asks who Kookie is or what AI is behind it (mode `identity`), the model is **not called**.
4. If the model is not configured, fails, or the daily limit (`LLM_DAILY_LIMIT`) is hit, the visitor still gets a useful search-based answer.

The client (`index.html`, `agAsk`) answers the eight quick topics locally from the published content (`rbKB`)
and posts free-text questions to `/api/assistant/query`; when the API is down or rate-limited it
composes an answer locally from the content already on the page (`retrieve` + `compose`). API keys stay on the
server and are never sent to the browser.

* `POST /api/assistant/query` `{q}` -> `{mode: ai|search|none|refused|identity, answer, sources}` (12 requests / 10 min / IP)
* `GET /api/search?q=` -> ranked snippets (60 / min / IP)
* Admin only: `POST /api/admin/rag/reindex`, `GET /api/admin/rag/status` (never returns keys).

**Configure the model:** copy `.env.example` to `.env` (project root), then fill `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` from your provider's documentation. Restart the server. The key must never be pasted into chat, code, `index.html` or git. If a key was ever shared publicly, revoke it and create a new one.

**xKiro setup:** `LLM_BASE_URL=https://api.xkiro.com/v1`, `LLM_MODEL=mistralai/mistral-large-4-0` (or another id from https://xkiro.com/models), `LLM_REASONING_EFFORT=none`, `LLM_API_KEY=` your key.

## Security

* Admin e-mail is never pre-filled, never hard-coded and never returned by any API; it is set only via `ADMIN_EMAIL` and stored only as a keyed HMAC. OTP codes are HMAC-hashed. Session tokens are SHA-256 hashed. The CSRF token is derived from the session and not stored.
* Each login revokes every older session and starts a new one. The cookie is a browser-session cookie (`__Host-sid`, HttpOnly, Secure, SameSite=Strict in production), the server expires sessions after 20 min idle / 2 h total, and logout revokes all sessions and reloads the admin page.
* Admin API responses are `Cache-Control: no-store`; public content no longer exposes internal database ids. Added Permissions-Policy, COOP/CORP, HSTS (production), a 20 KB JSON body limit and stricter rate limits. CSP allows Google Fonts stylesheets/font files only (no third-party scripts); for the preview window it additionally allows `frame-src https:` and `img-src … https:`.
* Project previews load only when opened. The GitHub proxy keeps `GITHUB_TOKEN` server-side and caches responses; `site-check` refuses non-public hosts (SSRF guard). Preview iframes are sandboxed, README markdown is sanitized, and all preview URLs are validated before rendering.
* Note: anything a browser *receives* is visible in its Network tab by design. The protection is that the browser is never sent secrets (keys, e-mail allow-list, hashes, internal ids) and that admin data requires a valid session.

## Tests

    cd server && npm test                                        # API tests, real PostgreSQL (TEST_DATABASE_URL to override)
    E2E_URL=http://127.0.0.1:3100 E2E_LOG=/tmp/server.log python3 tests/e2e/e2e.py     # browser tests (admin UI + public)
    python3 tests/e2e/features.py                                 # project buttons + assistant questions (needs tools/dev.sh running)
    python3 tests/baseline/baseline.py index.html                # regression checks of the public page (offline fallback path)
    cd tests/preview && npm install && npm test                  # project preview showcase, local (npm run live for production)

Some older scripts in `tests/e2e/` (`cockpit.py`, `physics.py`, `pages_drive.py`) and `tests/baseline/autotour.py`
target the removed 3D Drive Mode and are kept only as historical references. The only 3D the current site loads is
the companion robot: `assets/companion/three.r128.min.js`, `GLTFLoader.js` and `robot.glb` (see the robot section above).

## Layout

| Path | Purpose |
|---|---|
| `index.html` | Public site: CSS, markup, robot companion, chat and content renderer; embedded content is the offline fallback |
| `admin/index.html` | Admin panel |
| `server/` | API (`index.js`), RAG (`rag.js`), schema (`migrations/`), starting content (`seed.json`), API tests |
| `original/` | Pristine prototype (never edit) |
| `tools/` | `build_public_v2.py` (builds the current `index.html` from the pre-rebuild revision), `project_preview.js` / `project_preview.css` (preview window), `projects.json` (showcase config), `patch_index.py`, `dev.sh` |
| `assets/projects/` | Project preview screenshots used on cards, fallbacks and briefs |
| `tests/` | Baseline regression, end-to-end scripts and screenshots, `tests/preview/` (project showcase suite) |
| `docs/` | Phase 0 report, content reconciliation, baseline report |

## Deploy (GitHub + Render)

1. Create a GitHub repo and push this folder. `.env` is git-ignored: never commit it.
2. Render -> **New + -> Blueprint** -> choose the repo (it reads `render.yaml`), or **New Web Service** with build `cd server && npm ci`, start `cd server && node index.js`, health check `/api/health`.
3. Set the environment variables in the Render dashboard: `DATABASE_URL`, `ADMIN_EMAIL`, `BREVO_API_KEY`, `BREVO_SENDER_EMAIL`, `LLM_API_KEY` (and `OTP_SECRET` is generated for you). `NODE_ENV=production` is already set.
4. Brevo: authorize Render's outbound IPs (see Render docs) or deactivate IP blocking in Brevo -> Security -> Authorized IPs, otherwise login e-mails are rejected.
5. Open `https://YOUR-APP.onrender.com/admin/`, sign in, add content; the AI index refreshes by itself.
* Render's free plan sleeps after inactivity (first visit after a break takes ~30-60 s). A paid instance keeps it awake.
* Vercel is not a good fit: this app is a long-running Express server with a database pool; Vercel needs it rewritten as serverless functions.

## Migrations

Migrations run automatically on server start, in filename order, each exactly once.
`006_service_agent.sql` refreshed the default hero paragraph / button label / site description from the old
Drive Mode wording, and `007_companion_wording.sql` does the same for the old service-agent wording (custom
owner-edited copy is left untouched). `008_project_preview.sql` adds the per-item preview columns (`project_type`,
`category`, `status`, `featured`, `tech`, `images`, `preview_image`) used by the showcase. The search index is rebuilt on every boot.

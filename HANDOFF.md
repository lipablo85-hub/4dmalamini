# 4D Malam Ini — handoff

Everything a fresh session needs to work on **www.4dmalamini.com**. Written 5 Nov 2026.

---

## 1. What it is

A mobile-first Malaysian 4D results site in four languages (EN / BM / 中文 / தமிழ்).
Static site generator → Cloudflare Pages. 12,181 prerendered HTML pages, no framework,
no server. The home page is a single-page app that polls a Cloudflare Function for live
results; everything else is prerendered HTML.

| | |
|---|---|
| Live | https://www.4dmalamini.com |
| Repo | `lipablo85-hub/4dmalamini` (GitHub) |
| Host | Cloudflare Pages, deployed by GitHub Actions on push to `main` |
| Owner | Site owner, timezone MYT (UTC+08:00) |

**Eleven operators**, keyed by a single letter throughout the codebase:

| Key | Operator | Rows | Draw time (DRAWM) |
|---|---|---|---|
| `M` | Magnum 4D | 841 | 7:00pm |
| `D` | Da Ma Cai 1+3D | 841 | 7:00pm |
| `T` | Sports Toto 4D | 841 | 7:00pm |
| `G` | GD Lotto 4D | 1,829 | 7:00pm |
| `N` | 9 Lotto 4D | 221 | 7:00pm (started 29 Mar 2026) |
| `S` | Singapore 4D | 777 | 6:30pm |
| `C` | Sarawak Cash Sweep | 825 | 7:00pm |
| `B` | Sabah 88 4D (Diriwan) | 840 | 7:00pm (added 5 Nov 2026) |
| `H` | Sandakan 4D | 840 | 7:00pm |
| `J` | Super J3 3PM | 18 | 3:00pm |
| `K` | Super J9 9PM | 17 | 9:00pm |

7,890+ draws total. Display order everywhere: … Cash Sweep → Sabah 88 → Sandakan (user's rule). **MKT** is the user's shorthand for Magnum + Da Ma Cai + Sports Toto —
the "big three" that draw Wed/Sat/Sun plus special draws.

---

## 2. Standing preferences (from the user)

- **"Always look for innovative, expert results."**
- **"Any web design or graphic design always streamline the size with optimized size and loads."**
  Page weight is a real constraint, not a nicety. Measure it; don't estimate.
- **Draft a visual before deploying any new design.** The established pattern is: build a
  working HTML draft with real data, publish it as an artifact, wait for approval, then build
  it for real. The user often picks between labelled options (A / B / C).
- Mobile-first. The site's pitch is being the fastest way to check a result.
- The user reviews carefully and spots misalignment. Check your own screenshots before
  presenting them.

---

## 3. Security constraints — do not break these

- **Never paste any API token in chat.** Tokens live only as GitHub repo secrets and are
  read inside workflows as `${{ secrets.NAME }}`.
- Secrets currently set: `CLOUDFLARE_API_TOKEN` (Pages deploy), `DISPATCH_TOKEN`
  (lets `/api/live` trigger `results.yml`), `CF_ZONE_TOKEN` (Zone → Single Redirect: Edit,
  scoped to this zone only — created 5 Nov for the redirect fix; safe to delete).
- The user's email is for identification only. Never send it to a third-party service.

---

## 4. Build and test

```bash
# full build (~2 min, writes 12k files)
python3 tools/build.py \
  --results malaysia_4d_draws_2021-2026.csv \
  --dict 4d_dictionary_template.csv \
  --img-src sprites --text dict_text \
  --site https://www.4dmalamini.com/ --out /tmp/sd1
```

Local preview server (the helper lives at `/tmp/gz9.py` in past sessions; any static server
with gzip works). Pick a fresh port each time:

```bash
sed 's/8769/8790/' /tmp/gz9.py > /tmp/gz_new.py
(python3 -I /tmp/gz_new.py /tmp/sd1 &)
```

> **Never run `pkill -f gz9.py`.** The pattern matches the agent's own command line and kills
> the shell. Just use a new port.

Playwright is available for screenshots, interaction tests and Core Web Vitals
(`PerformanceObserver` for CLS/LCP, `clock.install()` to fake draw times, route mocks for
`/api/live`).

---

## 5. File map

```
tools/
  build.py            orchestrator; home SPA prerender per language, _headers, assets,
                      IndexNow key file, calls every *_pages.py module
  page.template.html  the home SPA — markup + CSS + JS in one file. The biggest file.
  seo_pages.py        Site class (loads results + dictionary), date pages, number pages,
                      year/month archive silos, localize(), crumbs(), sitemap index
  seo_copy.py         the per-language SEO prose block on the home page
  op_pages.py         operator hubs (/magnum-4d-result/) + provider-year archives
  stats_pages.py      /4d-statistics/ incl. the provider filter
  popular_pages.py    /popular-4d-numbers/
  special_pages.py    /special-draw/
  check_pages.py      /check-4d-number/
  legal_pages.py      /privacy/ /terms/ /contact/
  about_pages.py      /about/   info_pages.py /info/   guide_pages.py /guide/
  sitemap_pages.py    the HTML sitemap at /sitemap/
  fetch_results.py    scrapes check4d + loto4d for nightly results
  backfill_*.py       one-off history backfills
  brand/op/tk.webp    10 operator logos in one 400×40 sprite (served /img/op/tk.webp)

malaysia_4d_draws_2021-2026.csv   the single source of truth for results
4d_dictionary_template.csv        4D dictionary (万字图) base
dict_text/                        per-number meanings, 4 languages, 10,000 entries
sprites/                          dictionary images

functions/api/live.js   Cloudflare Function: live results + auto-save dispatch
.github/workflows/      deploy.yml  results.yml  backfill.yml  check.yml
```

### URL structure

```
/  /ms/  /zh/  /ta/              home SPA per language
/keputusan/                      archive hub  (Malay namespace, no prefix)
/keputusan/2026/                 year hub
/keputusan/2026/11/              month silo
/keputusan/2026-11-04/           date page          ← indexed, never move these
/4d/8500-8999/                   500 numbers a page, one number = #8888   ← Malay namespace (see 31 Dec)
/4d/8888/  /4d/0000-0999/        old addresses, 301 to the group page
/{lang}/magnum-4d-result/        operator hub
/{lang}/magnum-4d-result/2025/   provider-year archive
/{lang}/4d-statistics/ popular-4d-numbers/ check-4d-number/ special-draw/
/{lang}/info/ guide/ about/ sitemap/ privacy/ terms/ contact/
/data-policy/                    single-language, shared
```

---

## 6. Gotchas that cost real time — read before editing

**Language routing.** `/keputusan/…` and `/4d/…` are the **Malay** namespace with no prefix.
`seo_pages.localize()` rewrites links per language: for non-Malay pages a date link becomes
`?d=YYYYMMDD` and a number link `?n=NNNN`. Two traps:
- `localize()` has an early return for `lang == "ms"` so it doesn't rewrite Malay pages. The
  `MSROOT` regex is the exception list of section roots that still need the `/ms/` prefix.
- **Anything JSON-encoded is invisible to `localize()`** because the quotes are escaped. The
  home footer ships all four language variants as a JSON blob (`FLINKS`) for the in-page
  language switcher; each variant must be passed through `SP.localize()` *before* encoding.
  This bug shipped once — English users got Malay pages from the footer.

**Audit links in a browser, not by reading HTML.** The home page builds much of itself in JS,
so a regex over the server-rendered markup misses the real DOM. The working audit loads each
language, switches language in-page, opens the tabs, and checks every *visible* link
(`offsetParent !== null`); hidden elements produce false positives — the per-language SEO
prose block is `hidden` rather than translated on switch.

**Cloudflare Pages `_headers` does not override — it JOINS.** A request matching several rules
inherits all of them, and a repeated header is concatenated with a comma. A `/*` baseline plus
per-path overrides produces `Cache-Control: max-age=0, must-revalidate, public, max-age=600…`.
Rules must be **non-overlapping**; `/*` carries security headers only.

**`cf-cache-status: DYNAMIC` on HTML is normal**, not a misconfiguration — it's Cloudflare's
documented default for HTML. Don't "fix" it without a Cache Rule; measure TTFB first.

**GitHub Actions**
- `gh workflow run` fails (no GraphQL access). Use
  `gh api -X POST repos/OWNER/REPO/actions/workflows/FILE/dispatches -f ref=main`.
- Inline Python inside a `run: |` block must stay indented. A line at column 0 terminates the
  YAML literal block, the workflow silently becomes invalid, and dispatch then fails with
  *"Workflow does not have 'workflow_dispatch' trigger"*. Prefer `jq`. Validate with
  `python3 -c "import yaml;yaml.safe_load(open(...))"` before pushing.
- The queue backs up for 20–40 minutes sometimes. Not a code problem; poll patiently.

**The sandbox cannot reach the live site.** Outbound HTTPS to 4dmalamini.com / loto4d /
check4d is blocked and WebFetch rejects non-allowlisted hosts. To check anything live, write
the checks into `.github/workflows/check.yml`, dispatch it, and read the log. That file is a
scratch probe — rewrite it freely.

**iOS 26 Safari ignores `theme-color`.** It tints its top/bottom bars from the sticky header and
the fixed bottom nav (or the body background), and a `backdrop-filter` on those bars stops the
sampling. Keep both bars solid theme colour with no blur (`themes.INLINE_CSS_TAIL`).

**The home prerender must match the script's first render.** The page script redraws the board
after first paint (it waits for `live.json`), so anything it adds or reorders above the fold
shifts the page. On 6 Nov this was CLS 0.58 on slow 4G: cards written Magnum-first and then
reordered for daily games, plus missing jackpot bars, 6D rows, ticker and special-draw pill.
`prerender_latest()` now writes cards in display order and includes those parts; the order
classes are set on `<html>` from a head script. Measure CLS with network throttling
(`/tmp/cls.py` pattern: Playwright, 150 ms / 1.6 Mbps, CPU x4), never on a fast local load.

**Verify every scripted edit.** A heredoc that does all its `s.replace()` work then writes at
the end will silently write nothing if an assertion fails partway. `grep` after each edit.

**Push routine**

```bash
git stash -q; git pull -q --rebase origin main; git stash pop -q
git push -q origin HEAD:main
```

Commit messages end with the attribution trailer the session's system-reminder specifies —
read it from the current session, it changes.

---

## 7. Current state (5 Nov 2026)

**Audit, all 12,181 pages:** 0 duplicate titles or descriptions, 0 over-length titles (>70) or
descriptions (>160), 0 broken internal links, 0 cross-language links, 0 orphan pages, 0 pages
missing from the sitemap, 26,226 JSON-LD blocks valid, hreflang fully reciprocal.

**Performance:** CLS 0, LCP 112–268 ms across page types. Home SPA HTML ~28 KB gz (6 Nov: the
~100 KB app script moved to `assets/app.<hash>.js`, `defer` in `<head>`, identical for all four
languages and cached forever); date pages ~6 KB gz; statistics 6 KB gz + a 12 KB deferred filter asset.

**Themes (6 Nov, `tools/themes.py` + `tools/theme_sky.py`):** header switch Black (default) /
Day / Starry Night on the four home pages. `themes.apply()` runs on the minified home HTML and
turns every role colour into a CSS variable (`ROLE` map: base shade -> role; palettes per theme),
SVG/meta attributes excluded. Day needs extra overrides (`DAY_FIX`). The Van Gogh sky is NOT in
the page: `assets/sky.<hash>.txt` (not .html: Pages redirects those) (~8 KB gz) is fetched only when Starry Night is active.
Choice kept in `localStorage.th`. GA4: user property `ui_theme` (set before `config`, so the first
page_view carries it) + event `theme_select {theme, theme_from}`; the user must register both as
custom dimensions in GA Admin. Static SEO/info pages are not themed yet (still navy).
If the home template's colours change, re-check `ROLE` covers the new shades.

**Lighthouse (6 Nov evening, mobile, from a GitHub runner):** scores 91-99 on Google's slow-4G
profile and 94-99 on a Malaysia-like 4G profile (60 ms, 20 Mbps); CLS 0-0.002; home TBT 140-280 ms
(was 450-780: content-visibility on off-screen sections, share images prepared only after the first
touch/scroll, board morphed in place). The remaining gap to 100 is FCP ~1.6-1.8 s, which is mostly
the simulated 150 ms round trips. `/4d/NNNN/` LCP is the 184 KB 25-picture AVIF sheet (2.8 s on
slow 4G, 0.8 s on 4G); single-picture files would need 10,000 more files and Pages allows 20,000
per deploy (we use ~12,200). The first Lighthouse run in a job is a cold outlier; read the second. PSI's keyless API quota is
often exhausted, so `check.yml` runs Lighthouse itself. hreflang verified on all 300 localized
pages (self-reference, reciprocity, x-default, canonical match); `/keputusan/` and `/4d/` are
single-language by design. Every sitemap URL now has `<lastmod>` (guides use their generator's
last commit; deploy checks out 300 commits for this).
**Live-window LCP (6 Nov):** during draw windows the wait card is drawn after live.json, so any
large late text becomes the LCP (was 4.4 s). `lvH()` puts each word of the live line in its own
flex item and `.sht b i` is inline-block, so nothing late outsizes the first-paint `#rdlabel`.
Keep new late-rendered text split or small. Rescan at 21:23 MYT: home EN 99, zh 97–98, ta 91–94,
ms 95, LCP 1.4–2.4 s.
**Board day (7 Nov):** before 14:55 the script orders cards by the previous day's results, so the
head-script order classes and `prerender_latest()` must use that same day (they used today's weekday,
which moved 9 Lotto to the top late after midnight on Wed/Sat/Sun: late logo LCP, ms CLS 0.071).
Now CLS 0 on all four homes. Logos of cards that can be first (build-first, G, N, J, K) carry
`fetchpriority=high`. gtag already loads after `load` + idle; its "unused JS" is unscored.

**Cloudflare Web Analytics is off** (6 Nov): its auto-injected `beacon.min.js` (10 KB, legacy JS,
a request chain) was the last Lighthouse warning and duplicated GA4. Turned off with
`PUT accounts/{id}/rum/site_info/{site_tag}` `auto_install:false` using `CLOUDFLARE_API_TOKEN`
(it can list and edit RUM sites); the site entry and its history are kept, so it can be turned back on.

**Caching** (`_headers`): archive 10 min + 1 day SWR, dictionary and provider-year 1 day +
7 day SWR, assets 1 year immutable, home and operator hubs `must-revalidate` (they show
tonight's draw), `/live.json` `no-store`.

**Redirects:** every entry point is one hop. The apex rule matches `http.host` so it catches
HTTP and HTTPS in one pass. HSTS is **off** — a deliberate open choice, not an oversight.

**Indexing:** sitemap *index* split into main / results / operators / dictionary so Search
Console reports per section. IndexNow fires on every deploy (Bing/Yandex). **Google's Indexing
API is deliberately not used** — it is documented as supported only for `JobPosting` and
`BroadcastEvent`, and using it for result pages risks revocation.

**Schema:** Dataset + BreadcrumbList + ItemList on date pages, ItemList on month/year hubs,
FAQPage on several (note: Google **retired the FAQ rich result on 7 May 2026** — the markup
is kept for machine comprehension, but it will not change the SERP).

**Known data gaps:** 24 (operator, date) pairs are genuinely unpublished by both sources —
Cash Sweep 16 (23 Aug–24 Sep 2023), Singapore 7 (Jul–Aug 2025), Sandakan 1 (20 Mar 2024), Sabah 88 1 (16 Nov 2024).
Backups: git tags `data-20261104-1859`, `data-20261104-1939`.

### Shipped 5 Nov
Year/month archive silos · provider-year pages · 5-level breadcrumbs · provider H2s on date
pages · ItemList schema · footer follows language · number-search hub · sitemap index ·
freshness lines + `dateModified` · privacy/terms/contact · cache headers · one-hop redirect ·
desktop footer and sheet alignment · provider filter on the statistics page · heat map caption (option A: real spread, 4 languages).
Home header logo intro (option D, "Van Gogh cloud"): SVG + CSS in `page.template.html`, +1.3 KB gz, plays once
(~2.9 s) then the old twinkle loop. Finished logo is the default; intro only under `prefers-reduced-motion: no-preference`.
Draft sources in the artifact "4D Malam Ini: logo intro D" (A-C in its earlier versions). Inner pages keep the static `mark.svg`.
Sabah 88 4D (key `B`, slug `sabah-88-4d-result`): 840 draws from check4d cross-checked with 4d2ulive (0 conflicts); draw 3950
(16 Nov 2024) unpublished by both. Logo sprite is now `img/op/tk11.webp` (11 tiles; `/img/*` is immutable, so a new sprite
needs a new file name). Ticker sprite positions come from the `TKI` map, not display order. Temp branch `sabah88-data` can be deleted.
Dictionary has three books (6 Nov): 4D Dream Numbers = the existing 10,000 (`dict_text/`, `sprites/`), Tua Pek Kong and
Guan Yin Ma 000-999 from 4D Lucky Book (`dict_books/tpk.json`, `gy.json`, `sprites_tpk/`, `sprites_gy/`, 200 px AVIF sheets made by
`tools/book_img.py`; owner states the images are free to use). Lucky Book's 万字图 is the same drawings as ours at half the
resolution, so only its extra wordings are kept (`dict_books/wz_alt.json`, 8th search-only field in each dict chunk). One search
covers all three; a 4-digit number matches the 3-digit books on its last 3 digits. Header results strip: Results tab only.
Temp branch `luckybook-data` (raw pull, 221 MB) can be deleted.

### 10 Nov: repo is public
GitHub Actions were blocked from 8 Nov 8:25pm (failed account payment), so results stopped saving and deploys
failed. The repo was made public (free Actions); before that, 4 commits' author emails were rewritten to the
noreply address (history rewritten, force-pushed) and the two old `data-20261104-*` tags deleted. Missed draws
8-9 Nov were backfilled (`backfill.yml` + a one-off `fetch_results.py --date` run). Note: pushes made by the
workflows' own token do not trigger `deploy.yml`; a push from a session does. The proxy here blocks tag
pushes, ref edits and repo-settings writes; do those in the browser. All Dataset JSON-LD carries
`license: CC BY 4.0` (owner's choice), explained on /data-policy/#licence.

### 12 Dec: dream-number pages, dream button, share cards
**Dream pages** (SEO play for "mimpi ular nombor ekor" / 梦见蛇 searches): 63 topics x 4 languages + a hub per language =
256 pages. `/dream/<topic>/` (EN), `/ms/mimpi/<topik>/` (BM, Malay search words in the address), `/zh/dream/<topic>/`,
`/ta/dream/<topic>/` (English slugs: non-Latin paths are risky on Pages). `tools/dream_topics.py` = topics, include/exclude
patterns on the Chinese meaning (hand-read; `python3 tools/dream_topics.py <slug>` lists a topic's matches), categories,
optional `LEAD` numbers and `GROUPS` (only Snake has groups). `tools/dream_img.py` packs each topic's pictures into AVIF
sheets of 30 tiles in `dream_img/` (committed: CI has no Pillow; ~4 min to run; rerun after changing topics).
`tools/dream_pages.py` builds the pages (FAQPage + ItemList + Breadcrumb schema, hreflang, honesty line that dream numbers
do not win more often) and `number_links()` adds "Mimpi berkaitan" chips to `/4d/NNNN/`. Sitemap group `sitemap-dreams.xml`.
3D book matches (Tua Pek Kong / Guan Yin) were only skimmed. Topic pages have a share row before the FAQ: `SHARE_JS` (assets/drs.*.js) draws a 1080x1350 card in the browser from the topic's own picture sheet (six numbers, call-to-action, site address), share text lists the lead numbers, link carries `utm_campaign=dream`. Review drafts: artifacts "Mimpi ular nombor 4D draft" and
"Dream pages plan". **Dream button**: `#dfab` in `page.template.html` (final design: child asleep in a bouncing gold moon, numbers 8173/1155/5016/1228 taking turns, the word on a gold band inside the circle as SVG text `#dfabt`), bottom right
above the bottom nav, links to the hub in the page language, GA event `dream_button`.
**Share cards**: footer call-to-action + `www.4dmalamini.com` bar; share text with the three prizes and a prompt; link has
`utm_source=share`. Canvas colours inside `resCard()` must be `rgb()`, never hex: `themes.py` rewrites hex to CSS variables,
which a canvas cannot read (the bar drew grey for a month).
**Live GD Lotto**: gdlotto.net refuses Cloudflare and GitHub (403); `/api/live` reads check4d + 4d2ulive.com + live4d2u.net
and keeps whichever has more numbers; sources re-read every 8 s, page polls every 15 s.
**My numbers**: provider chips (`4dmineop` in localStorage, default MKT, "All" chip); wins, highlights, toast and the live
line only count chosen providers. Home internals live inside `start(RAW)`, so Playwright tests must drive the UI
(click + clipboard / canvas hook), not call page functions.

### 12 Dec: language offer bubble, special-draw reminder
- **Language offer** (home page only, in `page.template.html` next to the `[data-lang]` click handler): an English
  home page opened on a phone set to Chinese, Malay or Tamil shows a small bubble (`.lbub`) under the language
  button. It only offers. It is skipped when a language is saved (`4dl`), on `?lang=` links and on /ms/ /zh/ /ta/.
  × ends it for good, it fades after 14 s, and it shows at most 3 times (`4dlb`). GA events `lang_offer`,
  `lang_offer_yes`, `lang_offer_no`. Reason: GA showed ~39% Chinese-setting browsers but few `/zh/` visits.
- **Special-draw pill** on the home page now shows only from 3 days before the draw until the draw night
  (`renderSpd()` and `prerender_spd()` in build.py must keep the same rule).

- **About page** has a sixth feature tab, Dream (`about.body.html`, `about.css` 6 columns, `about.js` `%6`;
  its translations are the `DREAM` dict at the end of `about_i18n.py`, link placeholder `{{dream}}`).

- **Add-to-phone-screen card** (`#hsa`, gold card above the home footer, 4 languages, keys `hs*`). Shown only to
  people who have not added the site: Android when Chrome offers `beforeinstallprompt` (captured early in the head
  as `window.__bip`), iPhone/iPad always until the three-step sheet is confirmed. Hidden inside the installed app,
  on desktop, in in-app browsers and once `localStorage 4dhs=1`. GA: `a2hs_tap`, `a2hs_installed`, `a2hs_ios_done`.
  Safari cannot tell whether an iPhone user really added the icon; "Got it" is taken as yes.

- **Sitemap** (12 Dec): the visitor page `/sitemap/` now lists all dream topics (120) by category and the three
  how-to-play guides (102 links per language). XML: dream pages take the later of their last win and the last
  commit to `dream_pages.py`; `/sitemap/` takes the last commit to `sitemap_pages.py`. Check after a build:
  XML URLs must equal built pages (12,503 on 12 Dec, 0 difference).

- **Dream topics 63 -> 120** (12 Dec): 57 topics added to `dream_topics.py` after reading every 4D match
  (3,446 of the 10,000 numbers now sit in at least one topic; 480 topic pages + 4 hubs). Three new categories:
  `travel`, `nature`, `food`. `LEAD` holds hand-picked lead numbers for the new topics. Entries about suicide and
  a few other sensitive ones are excluded on purpose. The 3D book matches of the new topics were read once and the
  wrong ones excluded. Hub pictures are now `hub-0..2.avif` (45 topics each, display order; only the first is
  preloaded); `python3 tools/dream_img.py --hub` rebuilds just those, a full run takes ~13 min (234 sheets, 12 MB).

### 16 Dec: 6D & Jackpot section was frozen at 1 Nov; a wrong prize order was saved
- **`extras.json` never updated after the first save of a day.** `save_extras()` compared the stored entry with
  itself (same dict object), so only the 19:00 pre-draw snapshot was kept: Toto 5D/6D and lotto, Da Ma Cai 3+3D,
  Magnum Gold/Life were last saved on 1 Nov and the home "6D & Jackpot" section showed that date. Fixed (copy
  before merging); 13 Dec was backfilled by hand. Draws between 4 Nov and 12 Dec cannot be recovered from the
  live page, so those dates have 4D jackpot amounts only.
- **Da Ma Cai 13 Dec was saved with 2nd and 3rd prize swapped** (the official feed showed them that way while
  the draw was still running, then corrected). Row fixed. The fetcher now rewrites a saved row when a later
  reading has the same 23 numbers in a different order (`CORRECTED` in the log); any other difference is still
  only logged as `CONFLICT`. Audit on 16 Dec: Da Ma Cai and Magnum rows since 1 Aug match the official sites
  (one Da Ma Cai date, 26 Sep, could not be fetched).

- **16 Dec follow-up:** extras now update every pass (Toto 5D/6D/lotto, Da Ma Cai 3+3D saved through the night).
  Magnum's official past-results feed still ended at 13 Dec at 20:30 although the result was out at 19:30, so
  `fetch_magnum()` now falls back to check4d (`parse_check4d_magnum`, same layout as Toto). Jackpot Gold numbers
  are saved even while check4d still shows blank prize amounts. Magnum 16 Dec row and Gold were added by hand.

### 17 Dec: 6D, 5D and jackpot draws inside the result cards (design B, always shown)
- The separate "6D & Jackpot" section (`#jx`, `renderJx`) is gone. `xin(k,x)` in the page script draws, inside the
  card and only for the card's own draw date: Toto 6D/5D/Supreme/Power/Star, Da Ma Cai 3+3D, Magnum Jackpot Gold
  and Life, Sabah 88 Lotto 6/45, 6, 5 and 3D. `xin()` in build.py writes the same markup: `prerender_latest` leaves
  `<!--XIN:k:date-->` markers and `board_xin()` fills them per language. Keep the two in step (card heights were
  identical with and without the script in all 4 languages on 17 Dec). Live/waiting cards show no extras.
- `board_lang` now also translates the Won / Partially won badges.

- **Language mix-up on the home page (17 Dec):** a visitor with a saved language (`4dl`, or `?lang=`) who opened the
  English home `/` got results in their language but the server-rendered intro, company links, schedule and FAQ
  in English (URL was rewritten to `/zh/` etc.). A tiny script first in `<head>` now loads `/ms/`, `/zh/` or `/ta/`
  itself (query and hash kept, `?lang=en` respected). The language pages are unaffected (path wins, as before).

- **GA4 events (17 Dec):** `result_view` {draw_date, source load|date|tab}, `historical_result_search` {search_term,
  source link|typed, mode}, `dictionary_search` {search_term, after 1.2 s idle}, `language_switch` {from, to, method
  menu|offer}, `share_result` {method, content_type result|dictionary|dream, item_id} (replaces `share`, also on dream
  pages), `add_to_home_screen` {method android_prompt|ios_steps} (replaces a2hs_installed/a2hs_ios_done; `a2hs_tap`
  stays). No notifications feature, so no `notification_subscribe`. `ga()` is now defined early in the app script.
  Local tests: do NOT abort `/api/**` or `live.json` in Playwright, or the app script never starts (the prerender
  then hides it; earlier "JS" checks were really no-JS until this was found).

- **GA custom dimensions (17 Dec, registered in GA):** Search term (search_term), Method (method), Content type
  (content_type), Draw date (draw_date), Action source (source), Language switched to (to), Theme picked (theme),
  plus the older user-scoped Theme (UI_theme). The site sent `ui_theme` until 17 Dec, so Theme was empty before then;
  it now sends `UI_theme`. Key event: `share_result` (to be starred once GA lists it, ~24 h after first hit).
  Search Console: the Google account signed in to the owner's Chrome has no Search Console properties; the site is
  verified under another account.

### 17 Dec: indexing recovery (Search Console: 353 indexed, 10,546 discovered-not-crawled, 1,498 crawled-not-indexed)
- Audit found no technical block: no noindex, no X-Robots-Tag, robots.txt open, one self-canonical per page,
  hreflang complete/reciprocal, all sitemap URLs canonical, 0 duplicate titles/descriptions, live URLs 200 in
  0.1-0.3 s for Googlebot UA, no 429. Google first saw the site ~5 Nov; indexed peaked ~1.7K around 8-13 Nov and
  fell ~14-16 Nov. The 10-14 Nov deploys were data backfills and housekeeping only.
- **Real problem: home-page query URLs.** `localize()` turned every date/number link on English, Chinese and Tamil
  pages into `/?d=YYYYMMDD` / `/?n=NNNN` (~50,000 links). Google crawled and indexed them (88 of 353 indexed) as
  duplicates of `/keputusan/DATE/` and `/4d/NNNN/`. Fixed: links stay on the static pages in all languages; date and
  number pages get a nofollow "English · 中文 · தமிழ்" row to the app view; `functions/index.js` (+ ms/zh/ta) set the
  canonical of `?n=` / `?d=` home requests to the static page (HTMLRewriter, also a `Link` header) and drop the home
  hreflang set. No redirects, no noindex. Shared code in `lib/canon.js`. Only those four exact paths run a function.
- **Sitemaps:** main, info, results-YYYY, operators, dictionary-0..9, dreams. Dream lastmod = max(newest win,
  `dream_topics.CONTENT_DATE`); legal pages use their text date; index entries carry each file's newest lastmod.
- Not done on purpose (user's rule): no deletion, redirects or noindex of date pages. (The rule covered number pages too until 30 Dec 2026, when the owner asked to pack them; see 31 Dec.)
- Source line (`verified()`) on date/number/statistics pages said results came "from the company's official site
  (check4d, loto4d)" — wrong: those are independent publishers. Now names the real split (official services for
  Magnum, Da Ma Cai, Super J3/J9; independent publishers for the rest), matching the data policy page.
- Duplicate prize numbers audit (17 Dec): every draw has 23 numbers; repeats occur in 2.3-3.8% of draws for the big
  companies (chance ~2.5%). Super J3's December repeats come straight from superj3.net's own feed. Cash Sweep,
  Sandakan and Super J9 never repeat (those games appear to draw without repeats). Operator pages showed the same
  newest draw as the home page in all languages.

### Open
- **HSTS** — user's decision, not started. Start at `max-age=86400`, no `includeSubDomains`,
  no `preload`. Hard to undo; see the reasoning in the session history.
- **Possible data errors (not yet checked against a source).** Chi-square tests on digit-by-position
  counts show two anomalies that start or stop at a date, which points at the data rather than the draws:
  Sandakan digit 4 is 12-15% of digits every month since Mar 2026 (16-17% in 1st-3rd prize; 10% is even);
  Magnum digit 7 is ~1 point low in each of 2022-2025, normal in 2026. Verify a sample against check4d and
  loto4d via `check.yml` before trusting either. No duplicate draws or malformed numbers were found.
- Filling the 24 data gaps needs a source neither check4d nor loto4d has.
- `CF_ZONE_TOKEN` can be deleted now that the redirect is fixed.

---

## 8. How to start the next session

1. Attach the repo: `mcp__claude-code-remote__add_repo` with owner `lipablo85-hub`,
   repo `4dmalamini`, then clone and `register_repo_root`.
2. Read this file and `README.md`.
3. Build once to `/tmp/` and confirm 12,181 pages with no errors before changing anything.
4. For anything visual, draft → artifact → approval → build → deploy → verify live via
   `check.yml`.

### 23 Dec: Super J3/J9 draw number and manual fallback
- Super J3/J9 publish **no draw number**: superj3.net's result page and 4d.today both show only date + session
  (3PM / 9PM), so `draw_no` stays blank and the site shows "–". Not a fetch bug.
- superj3.net shows two details we don't keep yet: the A-M special slot letters (blanks "-") and a **6D Jackpot**
  number per session (e.g. 22 Dec: 3PM 454490, 9PM 538725).
- 4d.today's Super J3/J9 page loads its numbers from `https://4d.today/wp-content/uploads/4d-results.json`
  (`{"generated_at", "html"}`, tables `table.tab10`). Found by a one-time GitHub probe on 24 Dec. It is now the
  **backup** in `_fetch_j`: used only when superj3.net is down or has no complete result for that draw.
  superj3.net's feed fields: FIRST/SECOND/THIRD (+ _pos letters), SP A-M, CS N-W, DATE, TIME. No draw number, no 6D
  field (6D = last two digits of 1st+2nd+3rd, which the site already shows).
- **Manual fallback:** `manual_results.csv` (same columns as the main CSV). Each results run adds any row from it
  whose operator + date is not already saved. A saved draw is never replaced; if the source later differs, the run
  logs CONFLICT. Specials and consolations: 10 each, blanks left out, as in the main CSV.

### 24 Dec: small fixes from the site watch
- **"Today" for the 3pm draw.** Super J3 said "Tonight · 3:00pm" (next-draw line, waiting card, date label before 6pm).
- **Checker keeps opening on MKT** (owner's default). When that view leaves wins out, a line under "Where it won" says how
  many, which is newest, and shows all on tap (`hxMore`, `.hx-more`).
- **"Check number" links** (bottom bar, footers, statistics, popular, guide, about) go to `/{lang}/check-4d-number/`, not
  `?tab=check`. A typed number opens `/4d/NNNN/` from the Malay page and `?n=` in the other three languages. "Dictionary"
  stays on `?tab=dict`: `/4d/` is Malay only and has no word search.
- Chinese and Tamil pages outside the old path list (check, privacy, terms, contact) linked to the English info, guide and
  sitemap pages; `bnav` and the footer now always use the page's own language.
- Footer Data line says "Results up to <newest draw>", since the header "Updated" time is when results were last checked.
- The no-JavaScript note sits below the results; special-draw text says six companies.
- Left as they are on purpose: the nofollow language row on date and number pages (`?d=` / `?n=`, 17 Dec), and the logo intro
  (option D), during which the site name appears after about 1.5 s.

### 25 Dec: jackpot estimates were one draw late; checker's draw count
- **"Next draw estimate"** came from check4d.org and was saved while check4d still showed the previous figure; the results
  run then ended, so Da Ma Cai was always one draw behind and Sports Toto stood at RM 7,929,000 / 547,000 from 28 Nov.
  `refresh_estimates()` now runs on every pass (also the 3pm and 9pm runs on other days). Da Ma Cai is read from the dated bar on
  damacai.com.my/home (`nextd` = the draw it is for), with check4d as fallback. An undated figure equal to the one known at the
  previous draw goes under `stale`, which the site doesn't show, so the line is left out rather than wrong.
- `extras.json`: Da Ma Cai 16-23 Dec corrected; Toto's frozen figure moved to `stale` on every saved date.
- Not yet run from GitHub: check the first run's log for "Da Ma Cai estimate: official page unavailable".
- **/check-4d-number/** counts draws (`site.ndraws`, 8,236 on 24 Dec) like the other pages; the FAQ also gives the draw days (1,879).

### 26 Dec: language buttons on company pages
- The 40 company pages and 200 company-year pages had `hreflang` in the head but no visible switch. `lng()` in `op_pages.py`
  adds the same EN / BM / 中文 / தமிழ் row the statistics and special-draw pages have; each button opens the same company
  and year in that language. About +170 bytes gzipped per page, no script.
- Still without a switch: `/check-4d-number/`, `/privacy/`, `/terms/`, `/contact/` (4 languages each).

### 27 Dec: old `?n=` / `?d=` addresses redirect to their pages (owner asked for it; replaces the 17 Dec canonical fix)
- Search Console (27 Dec): 9 of the 10 newest "crawled, not indexed" addresses were `/?n=NNNN` / `/?d=YYYYMMDD`: a canonical alone did
  not stop Google treating them as copies of the home page. `lib/oldlinks.js` (was `canon.js`), run by the same four
  home functions as before, now answers 301 to `/4d/NNNN/` or `/keputusan/YYYY-MM-DD/`, in all four languages. `utm_*`, `gclid`, `fbclid`
  are kept. Bad numbers and dates without a draw page still show the home page, never a dead end.
- **Inside the site use `#`, never `?n=` / `?d=`:** the app view is `/zh/#2813` and `/zh/#d=20260604` (language row on date and
  number pages, checker in EN/ZH/TA, dictionary share link, "Semak NNNN" button). The part after `#` never reaches the server, so Google sees
  one home page. A visitor still holding a saved older page is sent to the `#` form (302, by same-site Referer).
- The Facebook button in the dictionary shares `/4d/NNNN/` in every language, in case Facebook drops the part after `#`.
- The 301 is cached for a day only, so it can be undone. No new function route: `_redirects` cannot match a query string.
- Number and date pages themselves are untouched: none moved, deleted or noindexed.

### 28 Dec: Malay home page written in Malay from the server
- Google fetched `/ms/` on 27 Dec and left it out ("Crawled - currently not indexed", nothing blocked). Its HTML still had English that the
  script translated only after loading: card dates, date range, "42 times", special-draw pill, button names, the publisher description.
  `malay_home()` in build.py now writes them in Malay, with the script's own words and Intl `ms-MY` forms. It only warns when text is
  not found, so it can never stop a results build. If a label in the template changes, check the build log for `malay_home`.
- Same leftovers exist on `/zh/` and `/ta/` (unchanged). Company, jackpot and Da Ma Cai zodiac names stay as the companies write them.
- Button names (aria-label) stay in the page's first language when a visitor switches language without reloading.

### 28 Dec: Magnum 27 Dec (468/26) corrected by hand
- The row was saved at 19:24 on 27 Dec with 3rd prize 8589. Magnum's own feed: 3rd 2232, specials 8589 2091 3128 8867 9395 4668 7200 4686
  6667 1128. Row now matches the feed (all 23 numbers read on 28 Dec).
- **Cause:** `parse_check4d_magnum()` read check4d while the 3rd prize was still blank. `3rd\D*?(\d{4})` ran past the blank into the first
  special number, and the 11 specials then on the board (one still had to become the 3rd prize) were cut to 10. That passes `complete()`.
  Every later pass logged `CONFLICT Magnum 4D 2026-12-27`, which nobody sees. `parse_check4d_toto()` uses the same pattern.
- **Fixed in code on 28 Dec (owner's yes):** Magnum and Toto both go through `_c4d_board()`: each prize must stand between its own label and
  the next one, and there must be exactly 10 specials, else the board counts as unfinished and the next pass reads again. Repeats are allowed.
  Tested on 307 draws of 2026 replayed stage by stage (8,596 unfinished boards: 0 accepted, the old code took 1,228) and on check4d's real pages
  for 14 draw days, all 7 special draws of 2026 included.
- **GD Lotto got the same check on 29 Dec (owner's yes):** `parse_check4d_gd()` uses `_c4d_board()` too, and `parse_gd()` (GD's own page, which
  answers 403 to GitHub) no longer lets a blank prize run on into the next label. Replayed 362 draws of 2026 (7,964 unfinished boards: 0
  accepted, the old code took 362); check4d's real boards for 36 draw days match the saved rows.
- Same loose pattern still in the hand-run `backfill_gd.py` / `backfill_missing.py`: not changed, they read finished draws.

### 29 Dec: doubled words and the Super J3 & J9 sentence
- `put_name()` in `op_pages.py` fills `{n}` for all company pages and drops the extra 万字 / 4D when the company name already ends in it
  (今日新加坡万字万字成绩, 山打根万字万字成绩, "Semua keputusan 4D Magnum 4D", "Magnum 4D 4D முடிவுகள்"). Names and page addresses are unchanged.
- `TWO` holds the opening sentence and description of `/super-j3-j9-result/`: both draws, each with its own date and top three, newest first,
  so J3 leads between 3pm and 9pm. Prize numbers come first so a cut description in Google still shows them.

### 29 Dec: internal links, Sabah & Sarawak page, special draw labels, prize tables
Why: Search Console (27-28 Dec) had ~10,800 pages found but never visited and nearly all impressions on the home page, so links from strong pages come first.
- **Home numbers are links.** Every winning number and popular-number chip is `<a href="/4d/NNNN/">` (was a button): 3 -> about 265 linked number pages per home page,
  HTML ~90 bytes gz lighter. A plain tap is still caught by the click handler and checks the number in place; Ctrl/Cmd/Shift-click and long-press open the page.
  A number not drawn yet is an `<a>` without `href`. `nb` in `build.py` and in the page script must write the same markup. CSS targets `.slip a`, not `button`.
- **`/sabah-sarawak-4d-result/`** (4 languages, `tools/region_pages.py`, built from the end of `op_pages.build()`): the three draws, last 10 nights, numbers two of
  them drew on the same night, who runs each. Linked from the three company pages, home company list, archive and `/sitemap/`. Falls in `sitemap-operators.xml`.
- **Special draws:** `special_pages.days(site)` is the one list (announced dates + nights Magnum drew outside Wed/Sat/Sun). Past date pages carry "Cabutan Khas" in title,
  description and a label; `special_pages.note()` puts one line on the six companies' pages from 10 days before. It always names the date, never "today", because pages are
  only rebuilt when a result is saved. New dates: see "2027 special draws" below.
- `/special-draw/` compares number types on special and normal nights (`versus()`), recomputed on every build.
- **Prizes** for S, C, B, H: `PAY` in `op_pages.py`, with sources and the check date. Re-check at the source before changing.
- `/check-4d-number/` has language buttons (privacy, terms and contact still don't). `/4d-statistics/` names its newest draw and sources.
- `syncHash()` used `"#"+n`, which `<base href="/">` turned into `/#n` on /ms/ /zh/ /ta/, so a reload came back in English. It now keeps the path.
- Malay, Chinese and Tamil wording of the new page, table and notes: not yet read by a native speaker.
- **Safari blank card on draw nights:** with `content-visibility:auto` on `.rc`, WebKit left the first card on screen white for 5 to 10 s after opening the page during a
  draw (cards change order, then refill). Reproduced on the live build in Playwright WebKit with a real clock; Chromium was fine. Now the first three cards, and all
  cards while `#board` has `.on` (set in `renderLatest` when a draw is on), are always drawn. Speed unchanged (largest item 520-532 ms, layout shift 0).

### 29 Dec: 2027 special draws
- **To add a date: one line in `dates` in `tools/special_draws.json`.** Everything follows: `/special-draw/` in 4 languages (title, countdown, table, FAQ), the home page's
  link line and reminder, the notes on six company pages, and which nights the results fetch and the live board expect a draw. Put the letters of every company that shows it in `src`
  ("MC"), and the day you looked in `checked`. **When Magnum lists a date that was only on another site, add `M`**: until then the page says so, and only the companies in `src` get the note and logo.
- **Only dates a company shows on its own site.** Magnum: home page, Next draw, View more; real draws carry a draw number, months without numbers are only the usual Wed/Sat/Sun pattern.
  Cash Sweep's home page has "Upcoming Special Draw Dates"; Sandakan's ticker and Sabah 88's box name the next one. On 31 Dec 2026: 26 Jan 2027 (Magnum, draw 482/27, and Cash Sweep); 2 and 9 Feb 2027 on Cash Sweep only.
- 4d.today lists eight 2027 dates with no source. Its 2025 list has six nights with no draw and misses two real ones, so do not copy from it.
- `/special-draw/` always shows the year of the next draw (or this year if none is known), then the last four years month by month, then last year's results. `YR` holds the texts;
  the "eight a year", Chinese New Year and "last Tuesday" sentences are counted from the archive and drop out by themselves when no longer true. `CNY` has dates to 2030.
- Malay, Chinese and Tamil wording: not yet read by a native speaker.

### 31 Dec: New Year switch tested (branch `new-year-2027`)
- The results job, the build and `/api/live` were played from 31 Dec 2026 to 3 Jan 2027 on a copy with made-up draws and a faked clock. The switch itself works: new date, month, year and
  company-year pages, sitemap-results-2027.xml, menus, checker, counts. No old page is lost; numbering goes 470/26 -> 471/27, Sandakan starts at 001/27.
- Fixed on the way: a year with one draw day no longer reads "1 draws from 1 Jan to 1 Jan" (`dsc1` / `lead1` in `op_pages.py`, year hub and archive hub); a home page left open over
  New Year gets the new year in its year list (`newYear()`); the about page's (c) year follows the newest draw.
- `_fetch9()`: 9lotto.com shows no draw date in the text we read, so a draw counts as new when its number is higher. If the page ever writes the new year beside the old draw (1597/2026 -> 1597/2027), the
  old numbers would have been saved as 1 January's. The same 23 numbers as the last saved draw are now never taken (`NUMS9`).

### 30 Dec: "Next draw" moves on as soon as a draw is over
- `renderUpd()` kept a draw as "next" for 30 minutes after its start, so once the result was in the line still named it (6:30pm at 6:45, also 3pm, 7pm and 9pm).
  Now a started draw is never "next": the line says "Draw in progress" while a result is missing, then names the following draw. The special draw line (`renderSpd()`) is unchanged.

### 31 Dec: month pages name the right companies and months
- `/keputusan/YYYY/MM/`: the English line used the Malay month name ("Disember 2026"), and the intro credited only Magnum, Da Ma Cai and Sports Toto. `first3()` in `seo_pages.py` now names
  the companies whose first prizes the day cards really show (first three of the day), counted from the data on every build, also when only Super J3 is in on the 1st.

### 31 Dec: 10,000 number pages packed into 20
Why (owner's ask, 30 Dec: "keep numbers pack into few pages", "lesser than 100", "objective is google can keep"): Search Console had ~10,800 pages found and never visited, mostly
number pages. In three months they brought 16 clicks, none since 14 Nov, and Google kept 85 of them. A number page was mostly the same words as the next one.
- **`tools/number_groups.py`** builds `/4d/` and 20 pages of `PER` = 500 numbers. Each row: meaning in 4 languages, times won, last win (linked to its date page). Above the list: a summary
  in BM, English and Chinese, latest first prizes, most drawn, longest wait, repeat first prizes, all counted from the draws on every build. One set of pages for all languages.
- **Address of a number:** `/4d/6500-6999/#6609`. Python: `site.num(n)` / `NG.path(n)`; home page script: `NH(n)` (`__NPER__` is filled in by `build.py`); redirects: `lib/numhref.js`,
  whose `PER` must be changed by hand with the Python one. Never write `/4d/NNNN/` in a link: it works, but through a redirect. The Facebook button and the text on the share picture
  keep the short form on purpose (Facebook may drop the part after `#`).
- **A tap on a row** opens picture (240 px sheet), every win, Box, language links and share. The wins come from `/4dh/NN.json` (100 numbers a file, about 7 KB, noindex), so the page itself stays
  under about 40 KB compressed.
- **Old addresses:** `functions/4d/[n].js` answers 301 for `/4d/NNNN/` and the ten `/4d/k000-k999/` lists; `lib/oldlinks.js` sends `?n=` straight to the new place, so there is no chain.
  `_redirects` can't hold 10,000 rules (limit 2,100). Keep the function for good: old links and Google's list still point at these addresses.
- **Why 20:** on a slowed phone 10 and 20 pages start equally fast, but 10 pages weigh up to 71 KB compressed against 40 KB, with twice the elements. No `content-visibility` on the list: it saves
  about 0.1 s in Chromium and has left blank areas in Safari here before (29 Dec).
- Sitemaps `dictionary-0..9` are gone; `sitemap-numbers.xml` holds the hub's 20 pages and `/4d/`. `/4d/*` is cached for 10 minutes instead of a day, because the pages change with every draw.
- The Malay number checker now opens the number in the app (`/ms/#6609`) like the other three languages.
- **After every change here:** `python3 tools/check_numbers.py dist` (each number once, 190,000+ wins equal to the CSV, every link lands, no old address left).
- **Undo:** revert this commit and push; the 10,000 pages come back at their old addresses. Browsers may remember a redirect for up to a day.
- Malay, Chinese and Tamil wording: not yet read by a native speaker.

### 31 Dec: company pages linked from every inner page, Super J3 & J9 wording (branch google-hubs)
Why: Search Console, read 31 Dec. Nov 3-13 the 32 company pages that showed in Google brought 64 of 220 clicks and 4,150 of 12,000 impressions (116 different J3/J9 searches, ~1,960 impressions, position 7 to 9).
A Google core update began on 10 Nov, impressions fell on 12-13 Nov, and 266 of the 269 addresses Google has visited since 14 Nov were left out. `/ms/super-j3-j9-result/` was last visited on 5 Nov.
No other site links here. The pages have no technical fault.
- **`FCO` in `seo_pages.py`:** ten company links in the page's language at the foot of every page made by `page()`. English, Chinese and Tamil company pages had links from 8-13 pages, now about 200. ~170 bytes gzipped a page.
- **`FCO_M` (1 Jan 2027):** a second row under the companies, headed More / Lagi / 更多 / மேலும்: special draws, Sabah & Sarawak, 4D statistics, each in the page's language. ~60 bytes gzipped a page. The home and about pages have their own lists.
- **`/popular-4d-numbers/`:** the small second line is the number's own 4D dictionary (万字图) entry and now says so ("4D dictionary: Rest in peace"). It wraps instead of being cut.
- **Super J3 & J9:** titles name 3PM & 9PM (that is how people search), 28 past draws (14 days) instead of 10. Chinese company titles add the Latin name (`LATIN`).
- **"Every win since November 2021"** in the company FAQ now gives the real first date for 9 Lotto and Super J3 & J9 (`SINCE`).
- Date pages: numeric date under the heading (5/11/2026, as people type it) and one link to today's results.
- Number pages: the "Latest 1st prizes" table no longer runs 4 px past a 360 px wide screen.
- IndexNow (Bing) is also told about the company pages.
- Undo: revert this commit. No address, sitemap entry, result or home page changes.

### 31 Dec: what Analytics showed, and three changes (branch analytics-fixes)
Read in GA4 for 3-30 Dec against 5 Nov-2 Dec, without China. Small numbers: 456 visitors, 929 visits.
- **Never name an event parameter `source`, `medium`, `campaign`, `content` or `term`.** GA4 reads them as the visit's traffic source. `result_view` and `historical_result_search`
  sent `source: load|date|tab|typed|link` from 17 Dec, so 169 of 451 visits (17-30 Dec) lost their real source. Now `action_source`. In GA the dimension "Action source" must be made again on `action_source`.
- **Robots:** 1,129 "visitors" from China had a square 1600x1600 screen and stayed 0 seconds; 14 from Singapore had 1366x1366. No phone or PC has a square screen, so the three loaders
  (`page.template.html`, `seo_pages.py`, `about_pages.py`) skip Analytics when `screen.width===screen.height` or `navigator.webdriver`. The page itself still opens for them.
- **Company year pages:** 51 of ChatGPT's 103 new visitors (17-30 Dec) landed on `/{company}/YYYY/`, which began with January. The newest draw is now on top, the running year lists its newest month first,
  and the pages are cached 10 minutes instead of a day (they now change with every draw). About +200 bytes gzipped.
- **Home-screen card:** `#hsa` moved from under all the text to right after the results. 42 of 183 visitors scrolled to the end of the English home; the button was pressed once in four weeks. New event `a2hs_view`.
- ChatGPT's new visitors on `/?d=` and `/?n=` addresses fell from 108 (3-16 Dec) to about 30 (17-30 Dec), after those links left the site on 17 Dec. Timing fits; not proven. Date pages got 1.

## 1 Jan 2027: a second kind of robot kept out of Analytics (branch robot-filter-800)
- Seen in Analytics on 1 Jan: 13 of 24 visitors had a screen of exactly 800x600 (the default of automated browsers), opened only `/`, left within about a second. None 24-31 Dec.
- Same one-line loader as the 31 Dec filter (`page.template.html`, `seo_pages.py`, `about_pages.py`). On a screen of exactly 800x600, Analytics loads only after a tap, click, key press or mouse wheel, so a real person on such a screen still counts, with their page view. A scroll alone does not count there, because a script can scroll.
- Every other screen counts as before, short visits included. The page itself opens the same for everyone.
- A robot with a phone-like screen still counts; nothing in the page can tell it from a person.

### 2 Jan 2027: security check
- Draw numbers from outside feeds are printed into the pages as they stand, so they are checked twice: `draw_no()` in `fetch_results.py` and again in `build.py` (digits and "/" only, anything else is left blank and the results still go out). The reader opens https addresses only.
- `/api/live` no longer has a test switch or passes on a source's error text. Jobs are started only by a finished, unsaved draw.
- `_headers` carries the security rules for `/*`. **A new outside script, a frame or a form to another site must be added to the Content-Security-Policy line first**, or browsers refuse it. Functions' own answers don't get `_headers`; set headers in the Function.
- Workflows: `deploy.yml` and `check.yml` may only read the repo; actions are pinned to a commit (update the commit and the version comment together). `wrangler` stays at 4.156.2: the open `ws` warning is about its local test server, which we don't use, and no newer version is free of it.
- Removed as unused: `.wrangler/` (local leftovers), `netlify.toml`, the Apache `.htaccess`.

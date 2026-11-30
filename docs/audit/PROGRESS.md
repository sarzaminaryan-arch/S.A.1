# AUDIT PROGRESS — responsive cleanup (`audit/responsive-cleanup`)

> این فایل «حافظهٔ کار» است. اگر نشست قطع شد، از آخرین فازِ **ناتمام** ادامه بده.
> Branch: `audit/responsive-cleanup` (based on `main` @ `d35409c`)
> Restore point: tag `pre-audit-snapshot` (pushed to origin before the first change)

---

## Phase 0 — Safety net & ground truth ✅ DONE

| Item | Status | Note |
|---|---|---|
| Git tag `pre-audit-snapshot` | ✅ created + pushed | Restore point for the whole branch (see final report → Rollback). |
| Branch `audit/responsive-cleanup` | ✅ created from `main` | Never merged to `main`; PR opened at the end for review. |
| Parent theme untouched | ✅ | `wp-content/themes/sarzaminaryan/**` — read only. Protected in CI by `.github/workflows/protect.yml`. |
| Plugins / core untouched | ✅ | `wp-content/plugins/**` read only. |
| DB | ✅ never touched | No SQL, no `$wpdb->query()` executed by this work. |
| Repository file backup (DB) | ⚠️ NOT available in this environment | No `wp db export` can be made from this sandbox (no WordPress runtime, no site credentials). Git is the file safety net. **Owner must confirm an UpdraftPlus / host backup exists before deploying** (see final report §Needs human review #1). |

### Tooling available in this session (and what was substituted)

| Need | Availability | Substitution used |
|---|---|---|
| `php` binary (theme has CLI-style tests) | ❌ not installed, no apt network | PHP 8.4 running in WebAssembly (`php-wasm`) with the repo mounted through a virtual FS. All 40 standalone theme tests were run this way (**35 pass, 5 blocked only by missing `mbstring`** — pre-existing environment limit, not a code regression; recorded as the baseline). |
| Headless browser (Lighthouse / 8 breakpoints / overflow scan) | ⚠️ partially — the sandbox ships a Chromium build, but its system libraries (`libnss3`, `libnspr4`) are absent and package mirrors are blocked | Not available in this sandbox. Measured instead with a **static responsive audit** (every causal pattern grepped and fixed) + the repo's own regression tests + a new offline overflow test (`tests/test-responsive-overflow.php`). **Lighthouse before/after must be re-measured on the live site by the owner** (explicit checklist in the final report). |
| Live site / WP runtime | ❌ | Static analysis + standalone PHP tests. |

> **Decision (logged):** because no browser and no live WordPress exist in this environment, "it renders correctly" is proven by (a) static rule-by-rule fixes, (b) new + existing offline regression tests, (c) a fixture page (`docs/audit/responsive-fixture.html`) that reproduces the exact header/ticker/table/card markup so the owner can check breakpoints in DevTools in 30 seconds. Nothing in the final report claims a measured Lighthouse number that was not measured.

---

## Phase 1 — Learn before working ✅ DONE

### 1.1 Resources found in the connected GitHub account and repository

| Resource | Where | What was taken |
|---|---|---|
| `skill-SA-agent/` (project skill, 9 upstream forks) | repo root | `references/01-wordpress-theme-standards.md` (Theme Check list, enqueue order, template hierarchy, accessibility), `references/02-wordpress-security-hardening.md` (escaping/sanitizing matrix, nonce+capability rule, headers), `references/03-persian-rtl-jalali.md` (**logical properties, the `row-reverse` double-flip bug, Vazirmatn self-host, line-height 1.8 / 1.3, letter-spacing 0, Persian digits**), `references/04-seo-schema-google.md`. |
| `SOURCES.md` | `skill-SA-agent/` | Provenance of each rule so I followed the distilled standards rather than inventing them. |
| Upstream `WordPress/agent-skills` | distilled into the above (fork list in `SOURCES.md`) | Classic-theme workflow, wp-performance method, WP-CLI safety. |
| `AGENTS.md`, `AGENT_RULES.md`, `.agent/RULES.md`, `ARCHITECTURE.md` | repo root | House rules: child-theme-only delivery, GitHub as source of truth, no DB writes, fail-closed on live publishing. |
| `.memory/wiki/stack.md` | repo | Authoritative stack map (parent 1.1.0, child 2.27.0, `sa-2026.css` compiled Tailwind v3.4.17, Vazirmatn self-hosted, no jQuery, `filemtime()` versioning). |
| `docs/technical-audit-checklist.md`, `docs/theme-gaps.md`, `docs/live-site/performance-plan.md` | `docs/` | Prior findings to re-verify instead of re-discovering. |
| `.github/workflows/build-gates.yml` | repo | The CI gate list every commit must keep green (40 PHP tests + Python guards). |

> No other WordPress theme-audit skill exists in the account (`gh repo list`): `S.A.1`, `LearnEn`, `English-language-`, `theme-tools` (Shopify), `dawn` (Shopify). The project skill above is the authoritative reference set; official WordPress docs / MDN / web.dev rules are followed directly where the skill is silent.

### 1.2 Project map (what the audit is standing on)

| Layer | Reality |
|---|---|
| Parent `sarzaminaryan` 1.1.0 | 488-line `assets/css/main.css` + 12-line `main-rtl.css` + `fonts.css`; `assets/js/main.js` (menu/search toggles); `header.php` / `footer.php` with `.container`, `.site-content` grid `minmax(0,1fr) 320px`. |
| Child `sarzaminaryan-child` 2.27.0 | 45 `inc/*.php` modules (≈39.7k lines), 16 top-level templates, 60 template-parts, 40 standalone tests. |
| Design system | `assets/css/sa-2026.css` (**compiled Tailwind v3.4.17, 54 KB, not editable by hand**) + `assets/css/child.css` (8 777 lines, hand-written, logical properties) + 6 conditional stylesheets. |
| Templates in force | 2026 refresh: `header.php`, `footer.php`, `front-page.php`, `page.php`, `single*.php`, `template-parts/**`. `legacy/` holds the pre-refresh copies behind the `sa_2026_design_enabled()` kill-switch — **not rendered** while the 2026 design is on (default). |
| Builders | None (no Elementor/WPBakery). Gutenberg only for `post`/`page` bodies; CPTs are classic-editor with template parts. |
| Enqueues | Parent: `sarzaminaryan-fonts` → `-main` (+`-rtl`) → `-style`, script `sarzaminaryan-main` (defer, footer). Child: `sarzaminaryan-child` CSS/JS, then `sa-2026` (priority 21), conditional `landing` / `gallery` / dashboard / ready-articles / city-contrib. All versioned with `filemtime()`. |
| Breakpoints in the codebase | **21 different max-width breakpoints** in `child.css` (640 ×31, 480 ×5, 920 ×4, 900 ×4, 560 ×3, 520 ×3, 380 ×2, 780 ×2, 860, 820, 760, 767, 720, 1000, 1199) + Tailwind `sm 640 / md 768 / lg 1024` in `sa-2026.css`. Consolidated in Phase 4 to a documented token set. |

**Phase 1 status: ✅ committed (`docs/audit/PROGRESS.md`)** — see git log.

---

## Phase 2 — Full audit ✅ DONE

Report: `docs/audit/AUDIT.md` (8 sections, 4 critical / 18 important / 12 nice-to-have, every item with `file:line`).

Key numbers: 238 PHP files linted (0 syntax errors), 40 theme tests executed (35 pass / 5 blocked by the sandbox's missing `mbstring`, pre-existing), 21 distinct breakpoints catalogued, 0 unescaped template echoes, 0 `100vw`, 0 fixed-px layout containers, 4 overflow culprits that actually break the layout (cyber grid, `min-width:520px` tables, clipped Gutenberg tables, unstyled grid at 320px).

Decision logged: `child.css` (8 777 lines) is the largest structural debt; splitting it is out of scope for a "responsive cleanup" and is listed under *Needs human review* with a concrete extraction plan.

---

## Phase 3 — Cleanup & fixes ✅ DONE

| Commit | What | Audit items |
|---|---|---|
| `828bf66` | deleted unreferenced `assets/js/counter-buttons.js` (own commit, revertable alone) | 3.1 |
| `44041ba` | ABSPATH guard in 13 include/data files (+ removed 8 duplicate loose guards) | 3.3, 5.4 |
| `4abff0e` | `tabindex="-1"` on 28 `<main id="primary">` so the skip link really moves focus | 2.3, 7.2 |
| `ebcfd88` | `viewport-fit=cover`, removed unconditional smooth scroll, `body_class()` clean | 1.6, 2.1, 2.2 |
| `c6423bb` | body utility classes moved into a `body_class` filter (no `overflow-x-clip` mask) | 1.3, 2.2 |
| `66e5522` | responsive foundation layer appended to `child.css` + `100dvh` fallbacks | 7.3–7.8, 8.3, 8.4, 8.8, 8.9, 8.13 |

Verified after every commit: 238/238 PHP files lint clean; theme test suite identical to the pre-change baseline (35 pass, 5 environment-blocked).

---

## Phase 4 — Responsive implementation ✅ DONE

| Commit | What |
|---|---|
| `fe78d68` + `910b61b` | **The four real overflow causes**: intrinsic identity matrices, `min-width:520px` table rule removed (in the rule itself, not only by override), Gutenberg tables scroll instead of clipping, `overflow-wrap` on table cells + nowrap labels, map iframe at 16/9 |
| `a14151d` | Parent mobile-menu panel neutralised (`body.sa-2026`), parent smooth scroll overridden for reduced motion |
| `3b1339b` | Runtime `<style>` injection for submenus → static CSS in `child.css` |
| `6c310ba` | Header / comments / pagination / forms / galleries / embeds at 320–640 px + `@container` card rules |
| `9230bb4` | `docs/audit/responsive-fixture.html` — real markup + real CSS, live overflow readout and the widest offending element |
| `439151a` | `tests/test-responsive-overflow.php` wired into `build-gates.yml` |

Foundation (Phase 3 commit `66e5522`) already carried: box-sizing, `-webkit-text-size-adjust`,
`overflow-x: clip` safety net on `body`, media caps, `min-width:0`, overflow-wrap strategy,
`pre/code` wrapping, Persian typography (no letter-spacing/text-transform, 1.85/1.4 line-height,
`text-wrap: pretty/balance`), fluid `clamp()` tokens with a rem component, logical properties only,
fluid containers, `100dvh`, 44 px touch targets, 16 px form fields, reduced-motion kill-switch.

Breakpoint policy applied: every new rule uses only `30/40/48/64/80rem`. The 21 legacy queries in
`child.css` were intentionally **not** renumbered (200-line churn, zero visual gain); they are
documented in `AUDIT §9` with the mapping, so the next refactor is mechanical.

Verification available in this environment: CSS parses (postcss, all 11 stylesheets), 239 PHP files
lint clean, 36/36 runnable theme tests pass (incl. the new overflow guard), and the fixture page
reports overflow for the owner's browser pass.

---

## Phase 5 — Motion & visual polish ✅ DONE

### 5.1 Province ticker (3 commits)

| Commit | What |
|---|---|
| `459f066` | `inc/provinces.php` (31 names, one array, source of truth) + `inc/ticker.php` (`wp_body_open`, priority 1, one render, context guard, filter) + `template-parts/ticker/provinces.php` (`role=marquee`, Persian label, dual copy, second copy `aria-hidden`, no links, `esc_html()`) + include registration |
| `e42702f` | CSS: 2.25rem bar, palette colour, masked edges, `direction:ltr` track + `direction:rtl` items, `translate3d(0 → -50%)` linear infinite, `--ticker-duration` 75s/60s, reserved height, hover/focus pause, reduced-motion static + scrollable, print hidden |
| `f2868d3` + `743de7d`-equivalent (`ci`) | `tests/test-province-ticker.php` — verifies 31 names **character-for-character** against the owner's list, dual copy, hidden copy, zero `<a href>`, escaping, hook, context guard and every CSS contract; wired into `build-gates.yml` |

RTL reasoning recorded in the template header: the track is LTR so `translateX` keeps its sign, each item is RTL so the Persian text renders correctly; the visible result is right-to-left travel with names entering at the right edge.

Wide screens: one copy of the 31 names is ≈2 400 px, so the animated half always exceeds 2560 px; `copies` arg + `repeat()` in the template keeps the contract true if the list ever shrinks.

### 5.2 Visual effects (3 commits)

| Commit | What |
|---|---|
| `712e402` | CSS: scroll reveal (`animation-timeline: view()` inside `@supports`, JS fallback gated on `html.sa-reveal-ready`), card hover lift `-4px` + soft shadow, colour/underline transitions on links & buttons, `:active` press, subtle image zoom inside `overflow:hidden`, reading-progress bar (`scaleX`, `transform-origin: right`), back-to-top (44×44, Persian label, hidden until JS), sticky-header shadow class, 0.001 opacity page fade-in (no invisible content), menu/dropdown open animation |
| `210dc95` | `assets/js/motion.js` (vanilla, deferred, no deps, `filemtime` versioned): reveal IntersectionObserver, reading progress, back-to-top, header shadow. Passive + rAF-throttled listeners; returns immediately under `prefers-reduced-motion: reduce` |
| `18f1916` | `.sa-reveal` applied to the card grids (home, attraction, city, province). Class-only change |

Motion rules respected: transform/opacity only, 150–340 ms, one `cubic-bezier(.2,.7,.2,1)` token, no libraries, no CLS (heights reserved), nothing hidden without JS, and a global reduced-motion kill-switch.

Measured here: all 11 stylesheets parse (postcss), `motion.js`/`child.js`/`sa-2026.js` parse (Node `new Function`), 243 PHP files lint clean, 38/38 runnable theme tests pass (2 new). **Lighthouse numbers are not claimed** — no browser in this sandbox; the owner's measurement sheet is in the final report.

---

## Phase 6 — Final verification & delivery ✅ DONE

* `docs/audit/FINAL-REPORT.md` written (files changed, overflow culprits, autonomous decisions, verification matrix, needs-human-review, rollback, visible changes).
* Verification in this environment: **243/243** PHP files lint clean · **37 theme tests pass, 0 fail** (5 unrunnable only because the sandbox PHP lacks `mbstring`, identical to the pre-change baseline) · 11/11 stylesheets parse (postcss) · `motion.js`/`child.js`/`sa-2026.js` parse · parent/plugin/core diff **empty**.
* **Not measurable here:** `scrollWidth` at the 8 widths and Lighthouse before/after — no working browser (Chromium present but `libnss3`/`libnspr4` missing, mirrors blocked). Delivered instead: `docs/audit/responsive-fixture.html` (real CSS, live overflow readout, ticker self-check) + the owner measurement sheet in the final report. No Lighthouse number is claimed anywhere.
* PR opened from `audit/responsive-cleanup` into `main` with the summary. Nothing merged; `main` untouched.

## Post-review round — owner feedback on the live site (v2.30.0) ✅ DONE

Four owner reports, each in its own commit:

| Commit | Report | Fix |
|---|---|---|
| ticker | «بعد از یزد باید آذربایجان بیاید و همین‌طور بچرخد، جای خالی نباشد» | the `-50%` keyframe assumed both copies are exactly half the track; `assets/js/ticker.js` now measures copy #1 and writes `--ticker-shift`, so the last frame equals the first pixel for pixel. CSS fallback `calc(-100% / var(--ticker-copies))` |
| ticker | «دو طرفش را سفید نکن» | the `mask-image` edge fade is gone; the bar is painted edge to edge |
| featured images | attraction covers must show everywhere | `sa_show_attraction_image` defaults to **on**, the "article body only" context gate is removed, the card paints the real photo before the decorative diagram, and the global switch no longer governs attractions |
| random block | four random attractions at the end of every article, small thumb + title and four rows on mobile | `template-parts/attraction/random.php` + `tests/test-random-attractions.php` + ~200 lines of CSS with a `≤40rem` one-column rule |
| dashboard | the attractions list at the end of the dashboard must go | the section, its filters, `renderAttractions`, `CAT_ICONS`, the listeners, the three `state` keys, 1.6 KB of dead CSS and the nav pill all removed; KPI/table/filter note untouched |

Found and fixed on the way: `--sa-brand-dark`, `--sa-accent`, `--sa-line`, `--sa-surface`, `--sa-canvas`, `--sa-muted` were **never defined**, so the ticker rendered in the fallback turquoise `rgb(21 94 117)` instead of the navy palette. They are now defined once at the top of `child.css`, and the duplicate `--sa-ink` was consolidated.

Verification after the round: **38 pass / 0 fail** (5 unrunnable: `mbstring` missing in this sandbox), 244/244 PHP files lint clean, 7/7 stylesheets parse, 5/5 JS files parse.

### Session summary
28 commits · 62 files · +2 701 / −119 · tag `pre-audit-snapshot` · child theme 2.27.0 → 2.28.0 · 2 new CI gates.

## Round 2 verification (v2.30.0)

| Check | Result |
|---|---|
| Theme test suite (stderr-visible runner) | **38 pass / 0 fail**; 5 unrunnable (`mbstring` absent in this sandbox) |
| PHP lint | 244/244 clean |
| Stylesheets (postcss) | 7/7 parse |
| JS parse (`new Function`) | 5/5 — `ticker`, `motion`, `child`, `dashboard`, `sa-2026` |
| Dashboard orphan check | every `byId()` target either exists in `template-dashboard.php` or is injected by the script itself; **no dangling reference after the section was deleted** |
| Parent/plugin/core diff | still empty |

Not measurable here (no working browser): the visual loop at 8 widths. The fixture page now prints the measured `--ticker-shift`, whether an edge mask is present, and the ticker coverage verdict for the current viewport.

## Owner round v2.32.0 (2026-11-30) ✅ DONE

Owner request (with a mobile screenshot of the search page): header logo + blinking red dot + red name, new tagline, delete «فیلتر سریع», darker dashboard card, four compact pastel pillar cards, ten equal pastel recent cards with the category in red instead of the date.

| # | Owner words | What shipped | Where |
|---|---|---|---|
| 1 | «همون لوگو رو بیار هدر بذار گوشه بالا سمت راست… یک نقطه یا کره قرمز… چشمک زن باشه حتما» | the brand anchor is the first child of the header row (top-right in RTL); `sa_brand_logo('dark', 600)` (the footer asset, no redraw) + `.sa-hf-brand__dot` red, `aria-hidden`, `sa-brand-blink` keyframes, stopped under `prefers-reduced-motion`; brand name in palette red | `header.php`, `child.css` |
| 2 | «ایران را دوباره کشف کن رو تغییر بده به دانشنامه سفر و شناخت ایران زمین» | new tagline in the header, in the hero `h1` and in the footer; the old slogan no longer exists anywhere in the theme | `header.php`, `front-page.php`, `footer.php` |
| 3 | «بخشی به نام فیلتر سریع… همراه با جدول زیرش کامل حذف شود» | the chip group and the always-open suggestion panel are gone; the index feeds a hidden dropdown (`role=combobox`, Esc / ↑ / ↓, no HTML injection) so the hero ends right under the search field | `front-page.php`, `sa-2026.js`, `child.css` |
| 4 | «کادر آبی… بهتره تیره‌تر بشه» | `.sa-dashcard` = deep petrol `#101c2c` gradient with the grid pattern rebuilt into the background layers; the warm blur blob became `bg-white/5` so nothing reads pink | `front-page.php`, `child.css` |
| 5 | «چهار کادر… جمع‌وجور، مینیمال، ارتفاع نصف، کل کادر لینک» | `.sa-tiles` grid (2-up phones, 4-up desktop), `min-block-size: 4.9rem` (≈ half of the old tall cards), one anchor per card, pastel tones `navy/rose/amber/mint`, icon + title + one-line sub; both descriptions moved to the single `.sa-pillars-note` box under the «معماری دانشنامه» heading | `front-page.php`, `child.css` |
| 6 | «ده تا کادر برابر… پاستیلی شفاف، سایه عمیق، فونت ثابت، حذف تاریخ، دسته با قرمز گوشه» | `.sa-recent` grid of equal `min-block-size` cards, transparent pastel tints, deep soft shadow, title font size unchanged (`0.9rem`, `0.85rem` on phones), `line-clamp: 2`, and `sa-recent__kind` = `sa_type_badge()` label in `rgb(var(--sa-accent))` in the card corner; date removed | `front-page.php`, `child.css` |

Decisions logged (no owner question asked, per standing order):

* «صورتی/تیره‌تر» was read as **darker**, not pink — the card stays in the petrol family (`#101c2c`) so white text keeps its contrast; a pink dashboard would have broken the 60·30·10 palette.
* The four card labels follow the live nav labels (`sa_2026_nav_items()`): استان‌ها / شهرستان‌ها / جاذبه‌های گردشگری / آموزش و مهارت در طبیعت و جاده.
* The «فیلتر سریع» row was deleted together with the panel it filtered. The type filter was the only consumer of `data-sa-search-chip`; leaving the panel would have kept the page long. The search index, the `/` shortcut and the header search are untouched.
* The recent card category uses the real post-type label (`sa_entity_label()`), never an invented taxonomy: a card can show «استان»، «شهرستان»، «دیدنی»، «مقاله».

Verification in this environment: php-wasm (PHP 8.3) runner over all tracked files → **40 PASS / 0 FAIL / 5 ERR** (the five `mbstring`-dependent tests, identical to the v2.31.0 baseline) · `php-parser` AST lint over all 245 theme PHP files: 0 syntax errors · `node --check assets/js/sa-2026.js` OK · brace balance of all touched stylesheets 0 · Persian lint (`fa_lint.scan`, spacing on) clean for every new visible string. Not measurable here: real rendering/Lighthouse (no browser in the sandbox).

Rollback: reinstall the `sarzaminaryan-child-v2.31.0.zip` release, or `git revert -m 1 <merge>` of this round's merge commit.

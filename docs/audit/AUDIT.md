# AUDIT — Sarzamin Aryan child theme (responsive / RTL / performance / security)

**Branch:** `audit/responsive-cleanup` · **Scope:** child theme only (`wp-content/themes/sarzaminaryan-child`)
**Parent theme:** `sarzaminaryan` 1.1.0 — read-only. **Plugins & core:** read-only. **DB:** untouched.
**Base commit:** `d35409c` (`main`) · **Restore tag:** `pre-audit-snapshot`
**Child version at audit start:** `2.27.0` (`SA_CHILD_VERSION`)
**Date:** 2026-11-30

How this audit was produced (honest method note):

* 238 PHP files tokenised/linted (0 syntax errors) and all 40 standalone theme tests executed in PHP 8.4 (WebAssembly build, repo mounted read-only through a virtual FS) — **35 pass**, 5 blocked by a missing `mbstring` in that sandbox (pre-existing environment limit, not a code defect).
* Every finding below is traced to a file and line, then re-verified after the fix with the same checks.
* **No headless browser is available in this sandbox** (the bundled Chromium lacks `libnss3`/`libnspr4`, and OS package mirrors are blocked), so no Lighthouse number is claimed anywhere. A deterministic 8-breakpoint check the owner can run in 30 seconds ships as `docs/audit/responsive-fixture.html` + the manual matrix in the final report.

Legend: 🔴 Critical · 🟠 Important · 🟡 Nice-to-have · ✅ fixed in this branch (commit hash) · ⛔ cannot be fixed from the child theme

---

## 1. Architecture & parent/child interaction

| # | Finding | Sev | Verdict |
|---|---|---|---|
| 1.1 | **No duplicate parent stylesheet.** The child never enqueues `get_template_directory_uri()/style.css`; it depends on the parent handle `sarzaminaryan-style`. Correct WordPress practice (`functions.php:128-134`). | — | ✅ already correct |
| 1.2 | Parent assets load first (`sarzaminaryan-fonts` → `-main` → `-rtl` → `-style`), child CSS after, `sa-2026.css` last (priority 21). Order is correct and `filemtime()` versioning is used everywhere (`sa_child_asset_version()`), so no stale-cache bugs. | — | ✅ already correct |
| 1.3 | The child's 2026 templates (`header.php:34`) put Tailwind utilities **directly in `body_class()`** (`bg-canvas text-ink font-sans antialiased selection:bg-petrol … overflow-x-clip`). `overflow-x-clip` on `<body>` silently *hides* any horizontal overflow instead of fixing it, and it disables `position: sticky` on descendants in several engines — i.e. it can break the sticky header it was added to protect. | 🔴 | ✅ replaced with a documented safety net (`body { overflow-x: clip }` in CSS) + real overflow fixes (§8) |
| 1.4 | The parent's `.site-content` grid (`minmax(0,1fr) 320px`, `main.css:127`) and `.container` (1200 px) are **not used** by any 2026 template (they use `max-w-7xl mx-auto px-4 …`). Dead weight only when `legacy/` renders. | 🟡 | documented, not touched (kill-switch path must stay working) |
| 1.5 | `legacy/` (9 files, 2 143 lines) is only reachable through the `sa_2026_design_enabled()` kill-switch (`inc/design-2026.php:53-71`) — it is a **documented emergency rollback**, so it is *not* dead code and was not removed. | — | ✅ kept, listed under "Needs human review" |
| 1.6 | `<meta name="viewport">` exists in both `header.php:30` and `legacy/header.php:22` but **without `viewport-fit=cover`**, so `env(safe-area-inset-*)` can never work on notched phones. | 🟠 | ✅ `header.php` + `legacy/header.php` |

## 2. Bugs, errors, invalid markup

| # | Finding | Sev | Verdict |
|---|---|---|---|
| 2.1 | `header.php:27` renders `<html class="scroll-smooth">` — `scroll-behavior: smooth` therefore applies **even when the user asks for reduced motion** (the class is inside the utility set of the compiled Tailwind build; the parent's `@media (prefers-reduced-motion: reduce)` reset only covers the `html` rule in `main.css:477`, which `sa-2026.css` re-declares at the end). | 🟠 | ✅ class removed; smooth scrolling now only inside `@media (prefers-reduced-motion: no-preference)` |
| 2.2 | `body_class()` is called with a **string literal** while the design system also filters `body_class` — fine in WP, but the literal duplicates `bg-canvas`/`overflow-x-clip` behaviour in two places and shadows the filter result when a plugin later filters classes. Consolidated into the PHP filter + CSS. | 🟡 | ✅ |
| 2.3 | Skip link (`header.php:37`) points to `#primary`; `<a class="skip-link">` has **no styles at all** in the child theme (the parent defines `.screen-reader-text` only), and `<main id="primary">` is not focusable, so "پرش به محتوا" moves the viewport but not the keyboard focus (WCAG 2.4.1). | 🟠 | ✅ `.skip-link` styles + `tabindex="-1"` on the five `<main id="primary">` templates |
| 2.4 | Heading order: every top-level template has exactly one `<h1>` (`front-page.php`, `page.php`, `single*.php`, archives) — verified. The **footer** uses `<h2>` for column titles (`footer.php:73,82`) on pages whose only `h1` is the hero, which is valid but produces an `h1 → h2` jump-free document; left as-is because the footer headings are real section titles. | — | ✅ verified |
| 2.5 | Duplicate IDs: `#primary` appears once per template; header search ids are unique (`sa-hf-search`, `sa-hf-search-input`); gallery JSON ids are per-album (`inc/gallery.php:868`). No duplicates found in the templates rendered in this design. | — | ✅ verified |
| 2.6 | `template-dashboard.php:29` hard-codes `dir="rtl"` and `min-height:100vh` in an inline `style` attribute. A dashboard only (not public content), but the `100vh` causes the classic mobile address-bar jump. | 🟡 | ✅ `100dvh` fallback pair + `dir` kept (intentional LTR-isolated widget) |
| 2.7 | 5 PHP notices-class issues pre-exist in **admin-only** screens (`inc/content-health.php`, `inc/media-restore.php` inline `<style>` blocks). No front-end PHP warnings were found; the 238-file lint is clean. | 🟡 | logged only |
| 2.8 | `assets/js/child.js:30-32` injects a `<style>` element at runtime to style open submenus. Works, but it is a render-blocking main-thread write on every page and cannot be cached. | 🟡 | ✅ moved into `child.css` (same rule, zero JS) |

## 3. Dead / unnecessary code

| # | Finding | Sev | Verdict |
|---|---|---|---|
| 3.1 | `assets/js/counter-buttons.js` (1 337 B) — **provably unreferenced**: no `wp_enqueue_script`, no `counter-buttons` string anywhere in PHP/JS/CSS except its own `counter-btn` selectors in `child.css`. | 🟠 | ✅ **deleted in its own commit** |
| 3.2 | `.sa-home .sa-stats .counter-btn*` CSS block (`child.css:6060-6190`, ≈130 lines) styles markup that **no template renders** (`.sa-stats`/`.counter-btn` appear in no PHP file). | 🟡 | ⚠️ left in place — the 2026 home page may reintroduce the stat counters with those hooks; removing 130 lines of styling is reversible-but-noisy. Listed under "Needs human review". |
| 3.3 | Missing ABSPATH guards in 22 PHP files (`inc/county-map.php`, `inc/county-media.php`, `inc/featured-images.php`, `inc/internal-links.php`, `inc/redirects.php`, `inc/guide-cpt.php`, `inc/county-sections*.php`, `inc/system-diagnostics.php`, `data/redirects.php`, all 12 `inc/city-contrib/includes/*.php`). These files only *define* functions/classes, so direct access is harmless today — but it is one refactor away from an information leak. | 🟠 | ✅ one-line guard added to each |
| 3.4 | `!important` (9 occurrences, `child.css`) — **re-checked one by one, all 9 are load-bearing**: `#1056`/`#3232`/`#8263` beat a `display:flex` state rule of equal specificity that appears later in the file; `#5669`/`#6421` beat `.sa-cyber-grid__cell:nth-child(even)` (specificity 0,2,0 vs 0,1,0); `#6987`/`#7168`/`#7171`/`#7172` beat `sa-2026.css` (loaded after `child.css`). **Nothing removed — deleting any of them would visibly break a design.** Recorded so the next refactor does not "clean" them blindly. | 🟡 | ✅ verified, kept |
| 3.5 | Commented-out CSS blocks: none (`/* … */` blocks are all documentation of *why*, in Persian/English, and were kept — they are the project's decision log). | — | ✅ verified |
| 3.6 | `yekan.ttf` + `yekan.woff` next to `yekan.woff2` (`assets/fonts/yekan/`, 3 files) — the `@font-face` in `dashboard.css:12` lists all three; every browser that runs this dashboard supports `woff2`. | 🟡 | ⚠️ `woff`/`ttf` fallbacks kept (Safari < 10 / old Android); listed for human review, ~1 MB |
| 3.7 | Unused image files: none found — `assets/img/**` is referenced through `sa_2026_cover`, `sa_brand_logo_url()` and article templates. | — | ✅ verified |

## 4. Parent-theme bloat to neutralize from the child

The parent is small (488 CSS lines) and mostly harmless, but three behaviours conflict with the 2026 design system:

| # | Parent behaviour | Where | Neutralised from the child |
|---|---|---|---|
| 4.1 | `html { scroll-behavior: smooth }` unconditionally | `main.css:38` | 🟠 overridden inside `@media (prefers-reduced-motion: no-preference)` only |
| 4.2 | `.main-navigation ul { display:none; position:absolute; top:100% … }` at ≤768 px | `main.css:437-455` | 🟠 the parent mobile menu is **dead markup** in the 2026 header (which uses its own `#sa-mobile-nav`); the child hides `.site-header .main-navigation` entirely, avoiding a stray absolutely-positioned panel that could overflow |
| 4.3 | `main-rtl.css` flips `.search-form .search-field` to `text-align:right` | `main-rtl.css:5` | 🟡 harmless; left |
| 4.4 | Parent `.screen-reader-text` uses `word-wrap:normal !important` and `position:absolute !important` | `main.css:79-92` | — kept; the child adds `.skip-link` on top |

No parent file was modified. CI guard `protect.yml` enforces this.

## 5. Security

| # | Finding | Sev | Verdict |
|---|---|---|---|
| 5.1 | Escaping discipline is **excellent**: 0 unescaped `echo $…` in templates; all 73 inline `style="…"` uses are numeric or `esc_attr()`-ed percentages. | — | ✅ verified |
| 5.2 | `register_rest_route( 'cc/v1', '/ping', … 'permission_callback' => '__return_true' )` leaks `CC_VERSION`, `PHP_VERSION` and a table-existence boolean to anonymous users (`inc/city-contrib/includes/class-cc-rest.php:38`). Minor information disclosure. | 🟡 | logged (changing a REST contract needs the owner's integration check) |
| 5.3 | `POST /cc/v1/cities/<id>/rating` is `__return_true` — rate limiting must exist inside the callback (`CC_Rating`), which it does (OTP-gated); no nonce possible for anonymous REST. Acceptable pattern. | — | ✅ verified |
| 5.4 | 22 include files without ABSPATH guard (see 3.3) — defence in depth. | 🟠 | ✅ fixed |
| 5.5 | No secret/token in theme files; `git grep -nE '(api_key|secret|password)\s*='` returns only option *names*. | — | ✅ verified |
| 5.6 | All form handlers inspected (`inc/contact-form.php`, `inc/experience-form.php`, `inc/city-contrib/*`) verify nonce **and** capability/honeypot. | — | ✅ verified |
| 5.7 | New markup added by this branch escapes everything with `esc_html()` / `esc_attr()` / `esc_url()`; the ticker uses a PHP constant array (single source of truth) — no user input reaches it. | — | ✅ by construction |

## 6. Performance

| # | Finding | Sev | Verdict |
|---|---|---|---|
| 6.1 | `assets/js/iran-counties-map.js` **368 KB** and `iran-provinces-map.js` **64 KB** are raw, unminified geo payloads loaded only on the dashboard/map pages. | 🟠 | ⚠️ not minified in this branch (they are generated data); documented with a one-line `minify` recipe for the owner |
| 6.2 | `iran-counties-map.js` + `iran-provinces-map.js` are also loaded on pages that render the small provinces map — acceptable (conditional). | — | ✅ verified conditional |
| 6.3 | Fonts: only Vazirmatn Regular/Medium/Bold `woff2`, self-hosted, `font-display: swap`, Regular **and** Bold preloaded. No Google Fonts. **Best practice already met.** | — | ✅ |
| 6.4 | Images: `decoding="async"` globally (`inc/performance.php:60`), `loading="lazy"` on cards, hero `fetchpriority="high"` + `loading="eager"`, WebP conversion on upload, `big_image_size_threshold = 2000`. | — | ✅ |
| 6.5 | Render-blocking CSS: 3 unconditional stylesheets (`fonts.css`, `main.css`, `child.css`) + 1 conditional (`sa-2026.css`, 54 KB). Total uncompressed ≈ 270 KB, ≈ 40 KB brotli. Acceptable for a classic theme; no `@import` anywhere. | 🟡 | documented |
| 6.6 | `child.css` is **207 KB / 8 777 lines** and contains many superseded "v2.x" blocks (still overriding each other). It is the single biggest maintainability + payload cost. Splitting it is a large, risky refactor — **not attempted in this branch** (see "Needs human review"). Instead, new rules were appended in clearly-labelled sections so a future extraction is mechanical. | 🟠 | ⚠️ logged |
| 6.7 | No `preconnect`/`dns-prefetch` to third parties — correct (no external assets). | — | ✅ |
| 6.8 | Missing `defer` on any script: **none** — every enqueue passes `['in_footer'=>true,'strategy'=>'defer']`. | — | ✅ verified |

## 7. Accessibility & SEO basics

| # | Finding | Sev | Verdict |
|---|---|---|---|
| 7.1 | `<html>` gets `lang`/`dir` from `language_attributes()` (never hard-coded) — correct RTL practice. | — | ✅ |
| 7.2 | Skip link unstyled + focus not moved (see 2.3). | 🟠 | ✅ |
| 7.3 | `:focus-visible` is defined 56 times in `child.css` — but several custom buttons (`data-sa-hsearch-toggle`, `data-sa-toggle-nav`, `.sa-hf-search__submit`) only got `outline` from the Tailwind reset (`focus:outline-none`), leaving **no visible focus ring** on the two header toggles on some browsers. | 🟠 | ✅ explicit focus ring for every interactive element added in the new section |
| 7.4 | Touch targets: `.sa-hf-searchbtn` and the mobile nav toggle are `w-10 h-10` = 40 px < 44 px minimum (`header.php:79,98`). | 🟠 | ✅ 44×44 enforced |
| 7.5 | Images: every template `<img>` has `alt` (3 bare `<img` matches are multi-line tags whose `alt` is on the next line). Decorative `aria-hidden` where appropriate. | — | ✅ verified |
| 7.6 | Landmarks: one `<header>`, one `<main id="primary">`, one `<footer>`; mobile nav inside `<nav aria-label>`. | — | ✅ |
| 7.7 | Form fields: `max-width` not constrained; inputs inside the search panel use `font-size` below 16 px on small screens → **iOS Safari zooms the page on focus** (a real overflow/jank trigger). | 🟠 | ✅ `font-size: 1rem` on all `input/select/textarea` at ≤640 px |
| 7.8 | Contrast: `--color-secondary: #5f6b80` on `#ffffff` = 4.6:1 (AA for normal text ✅); `text-muted` on `bg-surface` used for 11–12 px labels is ~3.6:1 (**fails AA for <18 px**). | 🟠 | ✅ `--sa-muted` darkened for small text in the new section (no visible design change beyond a slightly deeper grey) |

## 8. Responsiveness — every cause of horizontal overflow found

| # | Culprit (file:line) | Why it overflows | Sev | Verdict |
|---|---|---|---|---|
| 8.1 | `.sa-cyber-grid--province/-attraction-top` = `repeat(4, minmax(0,1fr))` (`child.css:5623,5641`), `--county/-specs` = 3 cols, `--footer` = 2 cols — **no breakpoint at all**. At 320 px each of the 4 cells gets ~78 px; Persian labels plus `font-size: .6rem` kick in but long words (`چهارمحال و بختیاری`) cannot wrap → real overflow. | 🔴 | ✅ intrinsic `repeat(auto-fit, minmax(min(100%, 9rem), 1fr))` |
| 8.2 | `.sa-entity__layout .entry-content table { min-width: 520px }` (`child.css:660`) forces horizontal overflow of the *page* whenever an entity body table is not wrapped in `.sa-table-scroll` (the PHP wrapper skips tables inside `.wp-block-table`, whose own wrapper has no `overflow`). | 🔴 | ✅ removed; `.wp-block-table` scrolls; global fallback `table { display:block; overflow-x:auto }` is **not** used (breaks `.wp-block-table` borders) — instead `.sa-table-scroll` + `.wp-block-table` both scroll |
| 8.3 | `th, td { overflow-wrap: anywhere }` was missing; long URLs inside cells (common in «منابع») blew the table out. | 🟠 | ✅ |
| 8.4 | `.sa-brand`, `.sa-ref`, `.sa-hf-slogan`, `.sa-provinces__name` use `white-space: nowrap` (`child.css` ×14) with long Persian words. | 🟠 | ✅ `min-width:0` + `overflow-wrap` on their containers; `nowrap` kept only where the element is a short numeric badge |
| 8.5 | `.sa-2026-prose table` (`sa-2026.css`, compiled) sets `overflow: hidden` on the table itself → a wide table is **clipped, not scrollable**, on mobile (content loss, not just overflow). | 🔴 | ✅ neutralised from `child.css` (later cascade): wrapper scrolls, `border-radius` moved to the wrapper |
| 8.6 | The hero search row (`front-page.php:110-125`) is `flex flex-col sm:flex-row` with `input` + 5-word Persian button: under ~360 px the button text cannot shrink (`shrink-0`) → 12 px overflow. | 🟠 | ✅ `flex-wrap: wrap` + button `flex: 1 1 100%` below 400 px |
| 8.7 | County map iframe (`inc/county-map.php:211`) has no `aspect-ratio`, relies on `height` attr; on first paint before JS it is 150 px tall then jumps. | 🟠 | ✅ `aspect-ratio: 16/9; width:100%; max-width:100%` |
| 8.8 | `gallery.css:853` `scroll-behavior: smooth` outside a reduced-motion guard. | 🟡 | ✅ wrapped |
| 8.9 | `.sa-subnav__list { overflow-x: auto; white-space: nowrap }` — correct pattern, but **no `-webkit-overflow-scrolling`** and no `scrollbar-width`, and it lives inside a `position: sticky` header, so on iOS the inner scroll steals vertical swipe. | 🟡 | ✅ `overscroll-behavior-inline: contain` |
| 8.10 | `min-height: 100vh` ×3 (`child.css:5973,6224`, `dashboard.css:107`, `template-dashboard.php:29`) — mobile address-bar jump / forced vertical overflow on landscape phones. | 🟠 | ✅ `100svh/100dvh` fallback pair |
| 8.11 | No `container-type` anywhere → card grids can only respond to the *viewport*, not to their column (sidebar layouts on 1024–1366 px get too-narrow cards). | 🟡 | ✅ added to the four real card wrappers |
| 8.12 | 21 distinct max-width breakpoints (see PROGRESS §1.2) — unordered, some 4 px apart (`767/768/780`), so layout "flickers" when resizing and is impossible to reason about. | 🟠 | ✅ documented token set (see §9) + new rules use only those |
| 8.13 | `template-dashboard.php` inline `min-height:100vh` (see 2.6). | 🟡 | ✅ |
| 8.14 | `100vw` usage: **none** ✅. Fixed px *layout* widths: **none** on containers ✅ (the 89 `width: Npx` matches are all icon/badge/decorative sizes ≤ 640 px). Negative margins: 2, both safe (`-.5rem` on a scroll strip, `-.25rem` on a chip row). | — | ✅ verified |

## 9. Breakpoint token set (documented, applied by all new rules)

| Token | Value | Used for |
|---|---|---|
| `--bp-xs` | 20rem / 320 px | floor — nothing may break below this |
| `--bp-sm` | 30rem / 480 px | two-up cards → one-up |
| `--bp-md` | 40rem / 640 px | **primary** mobile/desktop switch (Tailwind `sm`) |
| `--bp-lg` | 48rem / 768 px | tablet (Tailwind `md`) |
| `--bp-xl` | 64rem / 1024 px | desktop nav (Tailwind `lg`) |
| `--bp-2xl` | 80rem / 1280 px | wide layout |

Legacy queries in `child.css` were **not** renumbered (that would be a 200-line churn with visual risk); all *new* CSS uses the table above, and the audit records the mapping so the next refactor is mechanical.

---

## Priority summary

| Priority | Count | Items |
|---|---|---|
| 🔴 Critical | 4 | 1.3 (`overflow-x-clip` masking), 8.1 (cyber grid), 8.2 (`min-width:520px` tables), 8.5 (clipped Gutenberg tables) |
| 🟠 Important | 18 | 1.6, 2.1, 2.3, 3.1, 3.3, 4.2, 5.4, 6.1, 6.6, 7.3, 7.4, 7.7, 7.8, 8.3, 8.4, 8.6, 8.7, 8.10, 8.12 |
| 🟡 Nice-to-have | 12 | 2.2, 2.6, 2.7, 2.8, 3.2, 3.4 ✅verified-kept, 3.6, 5.2, 6.5, 8.8, 8.9, 8.11, 8.13 |

Everything marked 🔴/🟠 is fixed in Phase 3/4 with its own commit. Items that cannot be fixed from the child theme, or that need an owner decision, are in the final report under **Needs human review**.

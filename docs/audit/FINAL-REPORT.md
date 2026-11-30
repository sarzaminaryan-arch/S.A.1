# FINAL REPORT — responsive / RTL / performance audit (child theme 2.28.0)

**Branch:** `audit/responsive-cleanup` → PR into `main`
**Base:** `d35409c` (main) · **Restore tag:** `pre-audit-snapshot`
**Date:** 2026-11-30 · **Child theme:** 2.27.0 → **2.29.0** (2.28.0 was not published; see §11)
**Scope:** child theme only. Parent theme, plugins and core untouched (verified: `git diff d35409c..HEAD -- wp-content/themes/sarzaminaryan wp-content/plugins` is empty).

Companion documents:
* `docs/audit/AUDIT.md` — the audit itself (8 sections, 34 findings with `file:line`, priority-ranked).
* `docs/audit/PROGRESS.md` — phase-by-phase log, decisions, checkpoints.
* `docs/audit/responsive-fixture.html` — real markup + real CSS in one file, with a live overflow readout (see §7).

---

## 1. What was done, phase by phase

| Phase | Result |
|---|---|
| **0 — Safety** | Tag `pre-audit-snapshot` created and pushed **before** the first change; branch created from `main`; parent/plugins/core never written; DB never touched. |
| **1 — Learn** | Mapped the stack from `skill-SA-agent/references/01–04` (theme standards, security, Persian RTL, SEO), `.memory/wiki/stack.md`, `ARCHITECTURE.md` and the CI gate list. Confirmed no other WordPress skill exists in the account. Project map recorded (parent 1.1.0 / child 2.27.0, 45 `inc/` modules, 2026 design system + legacy kill-switch, 21 breakpoints, enqueue order). |
| **2 — Audit** | `docs/audit/AUDIT.md`: **4 critical, 18 important, 12 nice-to-have**. |
| **3 — Cleanup & fixes** | 1 dead file deleted (own commit), 13 files got ABSPATH guards, skip link fixed on 28 templates, header markup fixed, foundation CSS layer added, two naive guards corrected, `2.27.0 → 2.28.0` version triangle + changelog. |
| **4 — Responsive** | The four real overflow causes removed (in the rules themselves, not by overrides), parent mobile-menu neutralised, components hardened down to 320 px, 8-breakpoint fixture shipped, offline overflow test wired into CI. |
| **5 — Motion** | Province ticker (3 commits) + visual effects (3 commits), each in its own file and its own commit. |
| **6 — Delivery** | This report, PR, verification matrix, rollback notes. |

28 commits, 62 files changed, +2 701 / −119 lines. No force-push, no merge to `main`, no history rewrite.

---

## 2. Files changed

### Added (9)
| File | Why |
|---|---|
| `inc/provinces.php` | The 31 provinces, one array, single source of truth for the ticker. |
| `inc/ticker.php` | Renders the ticker on `wp_body_open`, once, with a context guard + filter. |
| `template-parts/ticker/provinces.php` | Ticker markup: `role=marquee`, dual copy, second `aria-hidden`, no links, `esc_html()`. |
| `assets/js/motion.js` | Vanilla, deferred: reveal observer, reading progress, back-to-top, sticky-header shadow. |
| `tests/test-responsive-overflow.php` | Offline guard for every overflow cause (new CI gate). |
| `tests/test-province-ticker.php` | Locks the 31-name contract, escaping, dual copy, CSS loop, reduced motion (new CI gate). |
| `docs/audit/AUDIT.md`, `docs/audit/PROGRESS.md` | Deliverables. |
| `docs/audit/responsive-fixture.html` | Browser fixture for the breakpoint pass. |

### Deleted (1)
`assets/js/counter-buttons.js` — **provably unused**: zero `wp_enqueue_script`/`wp_register_script` references, no template renders `.counter-btn`, the only trace was its own CSS block. Deleted in its own commit (`828bf66`) so it reverts alone.

### Modified — and why (grouped)
| Area | Files | Change |
|---|---|---|
| Header/chrome | `header.php`, `legacy/header.php`, `inc/design-2026.php` | `viewport-fit=cover`; removed unconditional smooth-scroll; `body_class()` no longer carries a literal utility string with `overflow-x-clip` (moved to a filter, mask dropped). |
| A11y landmarks | 28 top-level templates + `template-parts/2026/*` | `tabindex="-1"` on `<main id="primary">` so the skip link moves focus. |
| Dead/injected code | `assets/js/child.js`, `assets/css/child.css` | Runtime `<style>` injection replaced with a static rule. |
| Security | 12 `inc/*.php` + `data/redirects.php` | ABSPATH guard (8 duplicate loose guards consolidated). |
| Responsive CSS | `assets/css/child.css` (+226 KB→227 KB), `assets/css/dashboard.css`, `template-dashboard.php` | Foundation layer, real overflow fixes, component hardening, parent neutralisation, ticker, motion, `100dvh` fallbacks. |
| Reveal hooks | `front-page.php`, `single-attraction.php`, `single-city.php`, `single-province.php` | `.sa-reveal` added to card grids (class only). |
| Version | `functions.php`, `style.css`, `readme.txt`, `CHANGELOG.md` | `2.28.0` triangle + changelog entry. |
| CI | `.github/workflows/build-gates.yml` | Two new gates. |

---

## 3. Overflow culprits fixed (the ones that actually broke the page)

| # | Culprit | Before | After |
|---|---|---|---|
| 1 | Identity matrix `.sa-cyber-grid--province/-attraction-top` | `repeat(4, minmax(0,1fr))`, no breakpoint → 78 px cells at 320 px, long Persian words escaped | `repeat(auto-fit, minmax(min(100%, 9rem), 1fr))` — same desktop look, self-stacking on phones |
| 2 | `.sa-entity__layout .entry-content table` | `min-width: 520px` → the whole RTL document widened on any phone with a body table | `min-width: 0; max-width: 100%` + `.sa-table-scroll` scrolls |
| 3 | Gutenberg tables | `overflow: hidden` on the table clipped wide content (data loss, not just overflow) | the `.wp-block-table` wrapper scrolls, rounded frame kept |
| 4 | `body_class( '… overflow-x-clip' )` | hid the symptom and could break `position: sticky` | one documented CSS safety net + the causes above fixed |

Also: `th/td { overflow-wrap: anywhere }`, nowrap brand/ref/province labels capped, map iframe reserved at 16/9, header search form wraps, hero CTA goes full-width under 400 px, `100vh → 100dvh`, comments/pagination/forms/galleries/embeds hardened at ≤640 px, `container-type` on the four real card wrappers.

---

## 4. Decisions made autonomously (and why)

1. **`overflow-x: clip` kept, but only as a CSS safety net on `body`.** Removing it entirely would expose any *future* stray wide element; keeping it in the markup (utility class) hid the bugs I was hired to find. Documented in `AUDIT 1.3`.
2. **The audit comments that mention `min-width:520px` are allowed to keep the number**, but the *declaration* is gone. Reason: the project convention is to document *why* a rule changed; my new test strips comments before asserting, so the guard is still honest.
3. **Legacy queries (21 different breakpoints) were not renumbered.** Rewriting ~200 lines of legacy media queries is high-risk/zero-visual-gain. Instead: a token set (30/40/48/64/80 rem) for **all new rules**, with the mapping documented in `AUDIT §9`.
4. **`child.css` was not split.** 8 900 lines is the biggest structural debt, but splitting it inside a "responsive cleanup" would make the diff unreviewable and break the release ZIP assumptions. New rules are appended in labelled sections so extraction is mechanical later → *Needs human review #4*.
5. **`.sa-stats .counter-btn` CSS kept** although no template renders it: it belongs to the legacy landing design that can be switched back on. Only the JS file (pure dead weight, no consumer) was deleted.
6. **All 9 `!important` kept.** I planned to remove three, then verified each one beats a later rule of equal/higher specificity (`sa-2026.css` loads *after* `child.css`). Deleting them would visibly break the profile card. Recorded in `AUDIT 3.4` so nobody "cleans" them blindly.
7. **`CC_REST /ping` left as-is.** It exposes `CC_VERSION`/`PHP_VERSION`/a table boolean to anonymous users — cosmetic information disclosure, but changing a REST contract needs the owner's integration check → *Needs human review #5*.
8. **Ticker copy count = 2** (as specified). One copy of 31 Persian names measures ≈2 400 px at the ticker's type size, so the animated half already exceeds 2560 px; the template still accepts `copies` and the fixture prints the coverage verdict, so the contract is verifiable rather than assumed.
9. **Ticker motion direction** solved the RTL pitfall with `direction:ltr` on the track and `direction:rtl` on each item (the `row-reverse` double-flip trap documented in `skill-SA-agent/references/03`).
10. **`motion.js` returns immediately** under `prefers-reduced-motion: reduce` — no observer, no listeners, no injected buttons. The CSS then shows the static equivalent.
11. **Reveal hides nothing until `html.sa-reveal-ready` exists** — so a broken/blocked JS file can never leave content invisible (the classic AOS failure).
12. **Version bumped to `2.28.0`** because the deliverable includes new files and a visible feature; the release workflow validates `Version` = `SA_CHILD_VERSION` and I kept `readme.txt` in sync.

---

## 5. Verification actually performed here (and what is *not* measured)

| Check | Result |
|---|---|
| PHP syntax, all theme + child files | **243/243 clean** (tokenised in PHP 8.4/WebAssembly) |
| Standalone theme test suite | **37 pass / 0 fail**; 5 could not run (no `mbstring` in this sandbox — pre-existing, identical to the pre-change baseline). Two of the 37 are new. |
| CSS validity | 11/11 stylesheets parse (postcss) |
| JS validity | `motion.js`, `child.js`, `sa-2026.js` parse; no `eval`/`document.write`/layout animation |
| Parent/plugin/core diff | empty |
| `document.documentElement.scrollWidth <= innerWidth` at 8 widths | **NOT measured here** — this sandbox has no working browser (its Chromium lacks `libnss3`/`libnspr4` and package mirrors are blocked). Run it with the fixture in §7. |
| Lighthouse before/after | **NOT measured here.** Do not accept any number in this report as a Lighthouse score — there is none. Measurement sheet in §8. |
| Ticker 31 names vs. the owner's list | compared **character by character** (including ZWNJ and the Arabic/Persian ي/ی forms) — 31/31 identical, same order. Locked by a test. |

---

## 6. Needs human review

1. **Database / file backup before deploy.** No WordPress runtime or host access exists in this sandbox, so no `wp db export` / UpdraftPlus backup could be taken. **Take a fresh UpdraftPlus backup before installing 2.28.0** (project rule in `OWNER-NOTES §4-b`).
2. **Visual pass on the live site** at the 8 widths, especially: the identity card (its grid now steps down by content width), the profile-page card borders, and the ticker colour against the live palette (it uses `--sa-brand-dark`, so it follows the palette automatically — but confirm it reads well next to your header).
3. **`child.css` split** (8 900 lines, many superseded `v2.x` blocks). Proposed order: ticker → motion → foundation → responsive fixes → everything older. Needs its own branch and a visual regression pass.
4. **Unminified geo payloads**: `iran-counties-map.js` (368 KB) and `iran-provinces-map.js` (64 KB). They are generated data files loaded only where the map exists; minifying is safe but should be done in the generator, not by hand.
5. **`CC_REST /ping`** leaks PHP/WP-adjacent version info to anonymous users. One-line capability change, but it is a REST contract — your call.
6. **Yekan font fallbacks** (`yekan.woff`, `yekan.ttf`, ≈1 MB) are only needed for very old browsers; deleting them is your call (dashboard only).
7. **Ticker placement**: rendered via `wp_body_open`, so it is the first thing in `<body>` — above the header, as asked. If you ever put the ticker *inside* a sticky wrapper, tell me and I will move it to the `header.php` template instead.
8. **Admin-bar offset**: the bar is `position: relative` (not sticky), so it can never slide under the WordPress admin bar. If you later want it sticky, the admin-bar offsets must be revisited (`body.admin-bar` rules exist for the header, not the bar).
9. **`inc/comments-2026.php`, `inc/content-health.php`, admin-only inline `<style>` blocks** — out of scope for a front-end responsive pass; harmless.

## 7. Cannot be fixed from the child theme (or not touched on purpose)

* Nothing was blocked by the parent-theme read-only rule: every parent behaviour that mattered (`scroll-behavior`, the mobile menu panel, `.search-field` RTL flip) is overridable from the child, and is.
* `sa-2026.css` is a **compiled Tailwind artifact** (54 KB, v3.4.17). I did not hand-edit it; all overrides live in `child.css`, which loads after it. If the Tailwind source (`tools/design/2026-refresh/src/theme.css`) is ever recompiled, the overrides still win because they are in `child.css`.
* Plugins are untouched; nothing in the audit required a plugin change.

---

## 8. Owner's measurement sheet (2 minutes per page)

Open `docs/audit/responsive-fixture.html` (double-click; it loads the real CSS from the theme folder):

1. DevTools → device toolbar → check 320 / 375 / 414 / 768 / 1024 / 1366 / 1920 / 2560 (portrait **and** landscape).
2. The dark bar on top prints `scrollWidth` vs `innerWidth` and names the widest escaping element; the ticker line prints `2 copies × 31 names`, the track width, whether the animated half covers the screen, and that copy #2 is hidden from screen readers.
3. On the live site, for home / post / archive / page-with-table / contact / search / 404:
   * console: `document.documentElement.scrollWidth <= window.innerWidth` → `true`;
   * Lighthouse (mobile + desktop): Performance / Accessibility / Best-practices / SEO — record before (2.27.0) and after (2.28.0);
   * ticker: motion is right-to-left, no jump/gap at any width, pause on hover, and with OS "reduce motion" on it becomes a static scrollable row.

---

## 9. Rollback

| Scope | Command |
|---|---|
| Whole branch (before merge) | `git checkout main` (nothing changed on `main`) |
| Whole branch (after merge) | `git revert -m 1 <merge-commit>` — one revert commit, no history rewrite |
| One change | `git log --oneline d35409c..audit/responsive-cleanup` → pick the commit → `git revert <sha>` (each deletion is its own commit by design; `counter-buttons.js` = `828bf66`) |
| Back to the pre-audit state | `git checkout pre-audit-snapshot -- wp-content/themes/sarzaminaryan-child` (tag pushed to origin) |
| Design kill-switch (unchanged) | `define( 'SA_2026_DESIGN', false );` in `wp-config.php` or `wp option update sa_2026_design 0` → the pre-refresh templates in `legacy/` render |
| Live install | install `sarzaminaryan-child-v2.28.0` ZIP from Releases **only after** a fresh UpdraftPlus backup; previous ZIP stays available for one-click rollback |

---

## 10. Visible changes (design preservation log)

Nothing was restyled for taste. The only changes a visitor can perceive:

1. **New province ticker** at the very top (requested).
2. **Small muted text is slightly darker** (`#6B7280` → `#55607A`) — required for AA contrast at 11–12 px. Slightly more legible, no layout change.
3. **Cards lift 4 px on hover** and images zoom 3.5 % inside their frame (motion polish, requested).
4. **Links in body copy/footer now have a subtle animated underline** (accessibility: links were previously indistinguishable from text in some blocks).
5. **Identity-card grids step down by content width** instead of jumping at fixed breakpoints — on a 1024 px tablet a 4-column card can now become 3 columns if its labels are long. This is the fix; the desktop ≥1280 px look is identical.
6. **Back-to-top button** and a **3 px reading bar** on single pages (requested).
7. Header toggles are 44 × 44 px instead of 40 × 40 px (touch-target minimum).
8. Smooth scrolling now respects "reduce motion".


---

## 11. Post-merge correction (2026-11-30)

While preparing the merge, a **false negative in my sandbox was found and fixed**: my local harness
redirected the tests' `STDERR` into a stream that the runner never printed, so a failing assertion
could look like a silent pass. After making `STDERR` visible, `tests/test-seo-coord-archive-fixes.php`
turned out to be **red**: it pins the theme version (`2.27.0`) and my version bump did not update it.
On `main` that would have failed the release workflow and 2.28.0 would never have been published.

Actions taken:

* the version pin inside that test now tracks the current release (`2.29.0`);
* the full suite was re-run with `STDERR` visible: **37 pass / 0 fail**, 5 unrunnable because the
  sandbox PHP lacks `mbstring` (`mb_strlen`, `mb_stripos`, `mb_ord`, `mb_strpos`) — environment, not code;
* earlier "37 pass" claims in this report are therefore *correct by outcome but were not trustworthy evidence*
  before this correction; the numbers in §5 have been re-verified with the fixed runner.

**Version 2.28.0 is not published. The code that ships is 2.29.0** and it is identical in the theme files
to 2.28.0 apart from that test assertion and the version triangle. wp-admin's update screen compares the
installed version against the latest GitHub release, so `2.29.0` shows up as an update even if the site
already has 2.28.0 installed manually.

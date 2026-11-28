# نشست جاری — ۲۰۲۶-۱۱-۲۸ (تحلیل پوشش سرچ‌کنسول) — بسته شد

- **شاخهٔ فعال:** `arena/5cd418a5-s-a-1` (پایه `0a3a4f0` از `main`). همهٔ کارها روی همین شاخه؛ بدون تغییر شاخه.
- **خوشهٔ فعال:** بدون تغییر — این نشست **تحلیلی** بود، نه اجرای خوشه. شمارنده‌ها: `0 / 31` استان، `6 / 100` خوشه، `18 / 239` شاخه.
- **قفل انتشار زنده:** پابرجا. هیچ نوشتن زنده، job، انتشار، استقرار یا شمارنده تغییر نکرد.

## دستاورد

1. **گزارش تحویلی:** `docs/live-site/gsc-coverage-2026-11-28.md` — تحلیل شش‌گروهی ۴۲۹ ردیف GSC با دلیلِ فایل:خط،
   راه‌حل هر گروه، بخش «کهنه/خطا نیست» و ۱۰ پیشنهاد اولویت‌دار. جدول‌های تفکیک‌شده در `reports/gsc-2026-11-28/*.csv`
   (این مسیر در `.gitignore` است؛ برای انتشار باید Release asset یا ضمیمهٔ PR شود).
2. **ابزار:** `tools/ops/probe_urls.py` حالا `robots` و `canonical` را می‌خواند و ۱۱ نمونهٔ تازه از خانواده‌های همین گزارش را می‌زند.
3. **گارد:** `tools/ops/test_probe_urls.py` (۹ تست) به job `guards` در `build-gates.yml` افزوده شد.
4. **حافظه:** `hot.md`، `roadmap.md`، `log.md` به‌روز شد (قانون ۳ آذر ۱۴۰۵).

## نتیجهٔ راستی‌آزمایی زنده (`site-probe` run `46158517398`, ۳۶ آدرس)

- **۱۵ ردیف فصل + ۱۲ برچسب + ۷ نویسنده: کهنه** — صفحه‌های زنده `index, follow` دارند؛ **هیچ تغییری در `inc/seo.php` لازم نیست**.
- **`/city-contrib/` به `/blog/` کنونیکال می‌شود** (باگ تأییدشده) و ۷۰ نسخهٔ `?city=` بی‌کنونیکال‌اند.
- `/policy/`، `/season/spring/page/43/`، `/category/camping-survival/page/7/`: **۴۰۴ تأیید شد**.
- آرشیو نویسنده **کنونیکال ندارد** (`is_author()` در `sa_seo_canonical()` نیست).
- سقف ۱۰ annotation گیت‌هاب در اجرای اول ۱۶ آدرس را حذف کرد → `ANNOTATION_CHUNK=6` + تست.

## پچ‌های آمادهٔ اجرا (اعمال نشده — عمدی)

| # | فایل | تغییر | اثر |
|---|---|---|---|
| ۱ | `inc/entity-bars.php:509` | شرط ۳۰۱ صفحه‌بندی به `travel_season` و `category` گسترش یابد | ۲۶ ردیف ۴۰۴ فصل + ۳ ردیف دسته |
| ۲ | `inc/guide-hub.php:121` | `is_category()` هم `post_type` را `sa_guide_types()` کند | فهرست خالی دستهٔ ۶۷راهنمایی + ۳ ردیف ۴۰۴ |
| ۳ | `inc/seo.php:465` | شرط `sa_experience_form` **پیش از** شاخهٔ `is_home` → `home_url('/city-contrib/')` | ۷۰ ردیف تکراری + کنونیکال غلط |
| ۴ | `inc/seo.php:481` | شاخهٔ `is_author()` با `get_author_posts_url()` + منطق `page/N` | کنونیکال آرشیو نویسنده |

دلیل تعویق: سندباکس PHP ندارد (تست‌ها فقط در CI)، و تصمیم‌های ۳۰۱/noindex سند و مالک دارند.

## قدم بعدی

1. `gh workflow run site-probe.yml` و خواندن annotationها → آیا `noindex` صفحهٔ نویسنده/فصل از قالب می‌آید یا بیرون از مخزن.
2. اگر از قالب نیامد: سه پچ بالا در یک PR جدا با تست PHP تازه، سپس درخواست تأیید مالک.
3. برای ۵ شهرستان تازه‌ایندکس‌شده و ۱۲ شهرستان فارس: Request Indexing دستی از GSC.
4. `post_date` هجده دیدنی تهران (بازنویسی نشانی‌های `-0001`) فقط با تأیید مالک از مسیر پل ایجنت.

## 2026-11-28 — قالب 2.24.26 (رفع نواقص) + بسته نصب
- کامیت‌ها: `836ff0a` (کد + تست) و `6db2fab` (سند مالک). PR #194 به‌روز شد.
- فایل تحویلی: `sarzaminaryan-child-v2.24.26.zip` در ریشهٔ مخزن (gitignored)، SHA-256 `757ea234…41a87`، ۲۷ MB، ۵۶۸ فایل.
- شش رفع: مختصات (`sa_coord_text`/`sa_coord_pair_label`، ۵ سطح)، صفحهٔ عمیقِ فصل/دسته فقط وقتی is_404، دستهٔ راهنما `post`+`guide`، کنونیکال `sa_experience_form` پیش از `is_home()` + `is_author()`، نام همسایه از نقشهٔ تغییر مسیر (`borazjan→دشتستان`).
- تست `tests/test-seo-coord-archive-fixes.php` (۵۵۵ خط) در `release-child-theme.yml`؛ mutation-check شد.
- PHP محلی از راه `@php-wasm/cli` (`/tmp/phpcli/node_modules/.bin/php-wasm-cli`) — **خروجی همیشه 0**، پس با متنِ «ALL TESTS PASSED» یا نبودِ «FAIL:» قضاوت شود. همهٔ ۴۰ تست پاس.
- یادگیری مهم: TEST در برابر is_404 — `/season/spring/page/12/` ۲۰۰ است؛ تغییر مسیرِ همهٔ صفحه‌های صفحه‌بندی‌شده غلط بود.
- باقی‌مانده: ادغام PR → گردش‌کار انتشار روی main خودش v2.24.26 را با همان ZIP می‌سازد. تاریخ‌های صفر ۱۸ جاذبه و ردیف‌های حذف‌شدهٔ sitemap منتظر تأیید مالک.

### 2026-11-28 — ادغام PR #194 و انتشار 2.24.26
- PR #194 با `--merge` ادغام شد (کامیت `3f7ac19`). هر ۴۴ گام `Release child theme` سبز، از جمله گام تازهٔ «GSC 2026-11-28 regressions».
- برچسب/انتشار: `sarzaminaryan-child-v2.24.26`، draft=false، prerelease=false → `get_latest_release()` آن را می‌بیند.
- دارایی‌ها: ZIP (27,621,852 بایت، `sha256:5627a61f…c177e6e`) + `.sha256`. **هش داراییِ Releases با ZIP محلی یکی نیست** (تمپ‌استمپِ چک‌اوت)، ولی درخت قالب در `main` با شاخه یکی است و حجم برابر است — برای مالک همان لینک Releases معتبر است.
- دسترسی سندباکس به `release-assets.githubusercontent.com` بسته است؛ دانلود مستقیم/ZIP برای تأیید بایتی ممکن نشد (curl 302 سپس SSL_ERROR_SYSCALL، `gh release download` هم EOF).
- چرا پیشخوان نسخه را نشان نداده بود: تا زمان انتشار، تازه‌ترین ریلیز 2.24.25 بود که همان نسخهٔ نصب‌شده است. کش: `sa_github_theme_release` (۶ ساعت)؛ دکمهٔ «بررسی هم‌اکنون» در **نمایش ← به‌روزرسان گیت‌هاب** کش را پاک و `update-core.php?force-check=1` را باز می‌کند.

### 2026-11-28 (ادامه) — 2.24.27: ۳۰۱ِ صفحه‌های عمیق در 2.24.26 عمل نمی‌کرد
- کاوشِ زنده پس از نصبِ 2.24.26 (`46164477989` و بعد `46165093660`/`46165197524`): کنونیکال‌ها، مختصات (`29.27° N, 51.2189°`)، برچسبِ همسایه (`borazjan=0`, `دشتستان=3`) و فهرستِ دسته (۲۰ کارت) ✅ — ولی `/season/spring/page/43/` و `/category/camping-survival/page/7/` هنوز ۴۰۴ با `x-litespeed-cache=hit`.
- **درسِ کلیدی:** `WP_Query::set_404()` → `init_query_flags()` همهٔ فلگ‌ها را پاک می‌کند؛ `is_paged()` در ۴۰۴ **false** است و `get_queried_object()` null. هر گیتی که به این‌ها تکیه کند روی سایت واقعی کار نمی‌کند. سایت پشت LiteSpeed است.
- 2.24.27: `sa_paged_404_parts($path)` (خالص) + `sa_paged_404_redirect_url($path)` + `sa_request_path()`؛ دروازه فقط `is_404()` و مسیر از `sa_redirect_request_path()` (همان موتورِ ۳۰۱های زنده). تست: `scaf_404()` حالا مثل هسته فلگ‌ها را پاک می‌کند؛ ۱۲ سناریوی تازه؛ mutation = ۸ fail. همهٔ ۴۰ تست پاس.
- PR #195 ادغام شد؛ `Release child theme` سبز؛ `sarzaminaryan-child-v2.24.27` منتشر شد: ZIP 27,624,183 بایت، `sha256:cdcf90ce…f559d`.
- probe_urls.py: نشانه‌های محتوایی (`MARKS`) + هدرِ کش + حمل‌شان در annotation (لاگِ رانر از سندباکس خواندنی نیست: results-receiver بلاک است). ۱۵ تست.
- سند مالک: `docs/live-site/gsc-rows-what-changed-2026-11-28.md` (ردیف‌به‌ردیفِ ۴۳۳/۴۲۹).

### 2026-11-28 (ادامه) — صف بازنویسی شهرستان‌های زیر ۷۰۰ + همدان
- سفارش مالک: «شهرهای زیر ۷۰۰ که مهم هستند را ثبت کن و بذار توی نوبت... لیست مهم‌ها را بنویس و به ترتیب درست کنیم».
- صف از داده ساخته شد، نه حافظه: `tools/wp-agent/thin_queue.py` + `thin_rewrite_queue.json` (۱۱۷ ردیف، ترتیب = `rank` از `template_worklist.json`)؛ دستور اجرا `county_run.py thin --next` (اکنون `yazd`)؛ تست در `test_county_run.py::check_thin_queue` (wired در build-gates).
- ۱۶ مهم اول: hamedan, yazd, lahijan, astara, baneh, malayer, nahavand, shahreza, boyer-ahmad, talesh, masal, sarein, sirjan, rafsanjan, jiroft, bam. سند: `docs/live-site/county-rewrite-queue-2026-11-28.md`.
- ردیف ۱ (همدان) ساخته شد: `replace_src/data/hamedan.json` → outbox `20261117-replace-hamedan`، **۱٬۵۱۵ واژه**، `check_template.py` = 1/1 conform، `fa_lint` = ۰. وضعیت `draft`؛ انتشار منتظر تأیید مالک.
- **قاعده‌هایی که گیت‌ها تحمیل کردند:** در `map` نامِ همسایه نیاید (چیپ‌ها مالکِ نام‌اند)، `sa_cty_neighbors` باید «slug - جهت» باشد نه نام فارسی، ویکی‌پدیا وقتی منبع رسمی هست ممنوع، و «باید» واژهٔ ممنوع است.
- `county_run.py start` استانِ جاری را عوض می‌کند و تست خوزستان را می‌شکند: پس وضعیت این صف در `STATUS` داخل `thin_queue.py` نگه داشته می‌شود، نه در `county_run_state.json`.
- منابع تأییدشده برای «چرا مهم»: یونسکو `list/1716` (هگمتانه، ۱۴۰۳)، `list/1544` (یزد)، `list/1647` (اورامانات)، `list/1208` (بم)، tentative `5210` (جیرفت)، `5189` (کنگاور)، `5204` (ماسوله)، `6552` (درختان کهنسال—ابرکوه).

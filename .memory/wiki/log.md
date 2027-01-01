## ۲۰۲۷-۰۱-۰۱ 00:45 UTC | ثبت نصب ۲٫۵۵٫۴۷ با شاهد زنده
- کاوش `identity` پس از نصب (ران `53064015335`) نسخهٔ ۲٫۵۵٫۴۷، `alternateName` فارسی، `noindex` آرشیوهای تاکسونومی و نقشهٔ سایت ۷۹۵ نشانی را تأیید کرد؛ کاوش مبنا ران `53059297848`.
- ابزار: `serp_identity_probe.py` حالا `installed_theme_version` را از سربرگ `style.css` (هر دو نام پوشه) می‌خواند؛ باگ «نسخهٔ خالی» با همان اصلاح رفع شد.
- سند `docs/site-analysis/PHASE-6-POSTINSTALL-2027-01-01.md` ثبت شد؛ بدهی‌ها بدون تغییر (blogname در تنظیمات، GSC، TTFB سمت هاست).

## ۲۰۲۷-۰۱-۰۱ 00:10 UTC | فاز ۶ — قالب ۲٫۵۵٫۴۷: هویت سایت در گوگل و آرشیوهای تاکسنومی
- کاوش `identity` (run `53059297848`, ۲۶ نشانی + نقشهٔ سایت ۸۱۲ URL): نشت نام «سرزمین ایرانی ها» در عنوان `/blog/` و `/feed/`، `alternateName` ناقص، `attraction-type` باز، هشت نشانی مردهٔ ۴۰۴.
- کد: `inc/seo.php` (هویت تک‌منبع، `is_tax` در آرشیو ثانویه، `attraction_type`/`ostan` در فهرست noindex، پاک‌سازی توضیح)، `inc/schema.php` (alternateName/description)، `inc/guide-hub.php`، `inc/experience-form.php`، `404.php`؛ دلتا ۸ فایل/۲۹۲٬۲۳۴B با SHA-256 `4a01249b…` و Drive `1M_8PvCFtC8D7nxa9zcpdRKTjGRug_xtU`.
- ابزار: `tools/site-audit/serp_identity_probe.py` + حالت `identity` در `site-probe.yml`؛ اصلاح پارسر عنوان `crawl_site.py` (PIT-42) و `test_crawl_meta.py`.
- گاردها: `tests/test-seo-site-identity-v2547.php` تازه؛ سه گارد نسخه/AI و گارد ۲٫۵۵٫۴۶ با قرارداد تازه هم‌گام؛ ۷۱/۷۱ PHP، ۲۳ پروژه، ۲۶ site-audit سبز.

## ۲۰۲۶-۱۲-۳۱ 23:40 UTC | فاز ۵ — قالب ۲٫۵۵٫۴۶: آرشیو noindex، عنوان ≤۶۰، TTFB/دارایی
- دلتای `2.55.45→2.55.46` (۵ فایل، ۲۷۲٬۹۹۸B، SHA-256 `9226c24dd127001c639d2314128a604a01f58a2441eb3950fe117d2fecabda29`) با baseline ۲٫۵۵٫۴۶ و round-trip PASS؛ Drive `1wnmRIDlgi1-7n73d6TuToWC5NllwVS3o` (عمومی/خواندنی) + فایل هش `1b_Dk3rRAczGOA3H7Uw3IginR6CvQUpLa`.
- سنجش واقعی کش/TTFB از رانر (run `53056428386`): هر ۷ صفحهٔ سنگین `hit` و TTFB گرم ~۵۲۰ms؛ صفحهٔ نخست ۱٬۱۰۲ms؛ ابزار `tools/site-audit/ttfb_cache_probe.py` + حالت `ttfb-cache` در `site-probe.yml`.
- گاردها: تست تازهٔ `test-seo-archives-titles-v2546.php`، هم‌گام‌سازی چهار گارد قدیمی با قرارداد ۶۰ نویسه/بدون برند، استاب گمشدهٔ `wp_style_is` در `test-dashboard-home.php`؛ ۷۰/۷۰ PHP و ۴۵ Python سبز.
- یادگیری‌ها: `PIT-40` (bump هم‌زمان build.py + theme.patch) و `PIT-41` (خروجی کاوش TTFB فقط با کامیت روی شاخه خواندنی است).

## ۲۰۲۶-۱۲-۳۱ 19:57 UTC | آغاز نشست تازه — PR572 ادغام‌شده، حافظه هم‌گام
- PR572 در `main` ادغام شد (`7c5a3dd`، 2026-12-30T22:30:06Z). شاخهٔ فعال نشست `arena/13fa1e88-s-a-1` روی همان کامیت؛ هیچ PR باز یا کار نیمه‌تمام روی شاخه نیست.
- هدر `SESSION-STATE.md` کهنه بود (شاخهٔ/پایهٔ/LAST_COMMIT/زمان نشست قبل) و با `git log`+`gh pr view` و ساعت UTC هم‌گام شد. هیچ تغییر محصول/سایت/DB انجام نشد.
- تاریخچه: `hot.md`/`roadmap.md` همچنان بدهی‌های PHASE-4-DEFERRED و D-21 باز را نگه می‌دارند؛ شروع کار تازه فقط با دستور مالک.

## ۲۰۲۶-۱۲-۳۰ | فاز چهارم — A2 کامل، تصمیم B ثبت، C پیش‌نویس، D باز (2026-12-30 20:31 UTC)
- شاخهٔ فعال `arena/537a46f2-s-a-1`؛ تحویل `300e817` با حفظ تاریخچه وارد شد. کد محصول همان `2.55.44`/مدل `1.6` است؛ هیچ نصب، نوشتن سایت یا تغییر robots/canonical انجام نشد.
- **A2 🟢:** snapshot زمینه‌دار ۷۶۴/۷۶۴ پاسخ 200 پس از بازکاوش شش خطای گذرا؛ هر ۱۴۷ Discovered تاریخی ورودی دارند، ۱۳۶ ورودی prose دارند؛ ۱۱ مورد (۵ آرشیو/۶ جاذبه) صف مطالعه‌اند نه orphan. پنج خطای نشست قبل دوباره 200 شدند.
- **D-20 🟡:** هشت جفت پیوند در ۶ صفحه به ۷ مبدأ ریدایرکت؛ مقصد هر هفت تازه تأیید شد. فایل پیش‌نویس href/wp_id آماده است، اما بدنه/FAQ-meta تازه و backup/preview لازم است؛ اعمال نشده.
- **B / D-16 🟢 تصمیم حفظ:** دو page/2 ناموجود 404؛ صفحه‌های واقعی ۲ و ۳ آرشیو جاذبه ۴۰ و ۱۴ مقصد جدید و canonical خودارجاع دارند؛ noindex عمومی و دلتای ۲٫۵۵٫۴۵ ساخته نشد.
- **C / D-18 🟡 اعمال:** شش پیش‌نویس عنوان ≤۷۲ و صف واقعی ۲۰ صفحهٔ Pages آماده؛ کوئری غالب جعل نشد، عنوان/متای ۲۰ مورد فعلاً حفظ می‌شود. فایل‌ها non-executable و بدون تغییر زنده‌اند.
- **D / D-21 🔴 داده/زمان:** export تازه + بازهٔ کامل ۲۸ روز لازم است (نصب ۳۰ دسامبر: زودتر از ۲۷ ژانویهٔ ۲۰۲۷ ممکن نیست). credential فقط برای مسیر API است؛ export دستی جایگزین مجاز است.
- **QA:** ۳۸ آزمون Python و compile سبز؛ گارد قدیمی کارت تصادفی (دابل esc_attr/انتظار alt خالی) اصلاح و با PHP-WASM PASS شد؛ CI کاملِ پس از رفع هنوز در انتظار است و سبز فرض نمی‌شود. TLS probe قدیمی نیز امن شد.
- **مراجع/قدم بعد:** `PHASE-4-A2-2026-12-30.md` و `PHASE-4-B-C-2026-12-30.md`؛ بازتولید آفلاین: `python3 tools/site-audit/rebuild_phase4.py`. ادامهٔ مجاز: بررسی گیت جدید ← خواندن امن بدنه/FAQ/meta هشت پیوند و شش عنوان ← backup/preview؛ اعمال فقط از مسیر مصوب. D-21 بسته نمی‌شود.

## ۲۰۲۶-۱۲-۳۰ | آغاز مجاز فاز چهارم — 2026-12-30 20:11 UTC
- مالک اجازهٔ کامل ادامه طبق رودمپ و فاز چهارم داد؛ ابتدا A2 (تطبیق Discovered/لینک بدنه)، سپس آماده‌سازی B و C؛ D به داده/زمان وابسته می‌ماند.
- کار تحویل تا `300e817` با تأیید مبنای مشترک `bdc4945` در شاخهٔ جاری `arena/537a46f2-s-a-1` ادغام شد؛ تعارض‌ها فقط حافظه بود، سوابق آخرین تحویل حفظ شد.
- یافتهٔ پژوهش اولیه: گراف فعلی فقط مقصدهای کل صفحه را دارد؛ صفر orphan به معنی کافی‌بودن لینک مرتبط بدنه یا رد همهٔ مشکلات لینک‌سازی نیست. برای A2 تفکیک بدنه از ناوبری لازم است.
- گیت ۲۸روزهٔ D-21 بسته نشده؛ مجوز امروز فقط شروع کار اجراییِ مجاز فاز چهارم است، نه ادعای اثر سئو یا تکمیل سنجش. نصب زنده خودکار انجام نمی‌شود.

## ۲۰۲۶-۱۲-۳۰ | **بازیابی ۲۷ کامیت نشست قبل تا `932fb48` در `arena/7a1dfd14-s-a-1` + راستی‌آزمایی خزل نهایی (alt ۰/۳٬۵۹۳، متا ۰ گمشده) + ترمیم متادیتای `crawl_meta`/`site_tree` (PIT-21)**
- کار نشست قبل روی شاخهٔ خواهر `arena/f7c0c335-s-a-1` بود؛ fetch + `merge --ff-only` بدون تعارض به شاخهٔ جاری آوردیم (فاز ۱/۲/۳ + قالب ۲٫۵۵٫۴۴). اعداد `live_inventory.csv` مستقلاً تأیید شدند (۷۶۴ ردیف، ۷۶۱×200، ۳ خطای واکشی، ۰ بدون alt از ۳٬۵۹۳، ۰ متای گمشده،canonical/H1 سالم). دو ادغام سنجش نهایی بدون `--sitemaps` متادیتا را خالی نوشته بودند؛ با بازاجرای `merge_crawl_parts.py --sitemaps` ردیف‌ها بی‌تغییر و متادیتا کامل شد. دروازهٔ رسمی فاز ۳ در انتظار D-21 + تأیید مالک؛ فاز ۴ ⛔.

## ۲۰۲۶-۱۲-۳۰ | **خزش G-01 کامل: ۶۰۰ صفحهٔ salvage + دو سگمنت موازی (seg600/seg696) = ۷۶۴/۷۶۴**
- run ترتیبی 52688568222 (بدون no-follow چون ورودی در workflow تعریف نشده بود) در ۶۰۰ صفحه لغو و خروجی جزئی‌اش کامیت شد؛ ترتیب آن دقیقاً `universe[:600]` جهان seed+sitemap بود، پس سگمنت‌های باقی‌مانده فقط offset=600 (‏۹۶) و offset=696 (‏۶۸) شدند.
- `crawl_site.py`: افزوده شد `--workers`، `--min-interval` (RateLimiter سراسری)، `--offset/--limit/--part-name` (خروجی `live_inventory.<part>.csv`)؛ workflow: ورودی‌های `no_follow/workers/min_interval/offset/limit/part_name`، گروه concurrency به‌ازای سگمنت، `--flush-every 25`، کامیت با `always()` + تلاش مجدد fetch/rebase/push. تست محلی با سرور لوکال (ترتیبی/موازی/سگمنت/گارد) سبز.
- PR ‏#569 برای نشاندن گردش‌کار جدید روی main ادغام شد؛ دو سگمنت موازی (≈۲٫۵ دقیقه) موفق؛ ادغام پارت‌ها و ingest: ۷۶۴ ردیف، همه 200، خطا ۰؛ G-01 بسته شد (PIT-19).

## ۲۰۲۶-۱۲-۳۰ | **دانلود و ورود خروجی دیتابیس زندهٔ وردپرس (۷۴۵ قلم) + گزارش ممیزی + بک‌آپ Updraft**
- مالک در پوشهٔ منبع Drive خروجی افزونهٔ `sa-live-article-audit 2.1.0` را گذاشت: `live-articles-20261230-023657.json` (۲۶٬۸۶۶٬۴۷۷B) + CSV هم‌ارز (۰ ناهمخوانی هش/واژه) و `audit-report-*` (مبنا `sa_ready_articles_data()`، ‏۱۰۵ قلم)؛ هر دو دانلود و با `ingest_wp_live_export.py` نرمال‌سازی شدند (`live_wp_export_inventory.csv` ‏۷۴۵ ردیف، `live_wp_audit_summary.csv`، `live_wp_audit_field_differences.csv` ‏۹۱۵ ردیف).
- بک‌آپ Updraft ‏2026-12-30-0558 (nonce `7c2d2fe6426c`): mu-plugins/plugins/db.gz دانلود و تست سلامت شدند (در گیت نمی‌روند)، `themes.zip` ‏۱۰۹٬۱۲۱٬۵۴۹B بالای سقف ۱۰۰MiB ابزار ماند (PIT-17)؛ لاگ: «backup succeeded and is now complete».
- راستی‌آزمایی متقاطع: sitemap ‏۷۶۴ = ۷۴۵ + ۱۹ تاکسونومی؛ legacy ‏۶۲۲ به زنده با wp_id ‏۶۱۸ وصل (۵۵۱ دقیق + ۶۷ post→guide)، ۴ مورد بی‌همتا فهرست شد (PIT-18)؛ G-08/G-09 در DATA-GAPS بسته شدند؛ گردش‌کار/ابزار خزش محدود از شاخهٔ قبلی به این شاخه منتقل شد (منتظر PR به main طبق PIT-13). خزش HTML کامل هنوز در جریان است.

## ۲۰۲۶-۱۲-۳۰ | **واگذاری site-audit راستی‌آزمایی و در حافظهٔ این شاخه ثبت شد**
- پوشهٔ Drive تحویل `1kYkiOCKmh8ppyVLeP9qIFxNUnlsIhR5k`: عمومی/فقط‌خواندنی، ۳ آیتم (HANDOFF + ‏`SITE-AUDIT-2026-12-30.zip` ‏۶٬۲۱۱٬۲۶۲B + ‏`MANIFEST.csv`)؛ کار روی شاخهٔ خواهر `arena/5c9c7631-s-a-1` (۷ کامیت جلوتر از `c477883`)، بدون PR؛ پوشهٔ منبع مالک (۴۶ فایل) بدون خروجی G-01.
- فاز ۲/۳ طبق HANDOFF §۷ بدون دستور مالک شروع نشد؛ درس `PIT-12` (شاخهٔ خواهر) در `pitfalls.md` ثبت شد.

## ۲۰۲۶-۱۲-۳۰ | **استخراج کامل درایو: ۱۹ export سرچ کنسول + ۲۵ اسکرین‌شات → دادهٔ سایت**

- دو ابزار تازه: `ingest_gsc_exports.py` (نرمال‌سازی ۵۵ جدول با provenance و dedupe هشی) و `build_live_batch2.py` (ایندکس اسکرین‌شات‌ها، واقعیت‌های wp-admin/GSC، robots/sitemap، mapping legacy↔GSC).
- تصاویر در گیت نمی‌مانند (`.gitignore`)، شناسهٔ Drive در `live_screenshots_index.csv`؛ فایل‌های خام zip در `live/_raw_gsc/`.
- PII: ایمیل مالک در صفحهٔ GSC ماسک شد.
- سند تازه: `docs/site-analysis/PHASE-1-LIVE-BATCH2.md`؛ `DATA-GAPS` (G-03 بسته، G-11/G-12 تازه)، `LEGACY-QUALITY` (§۸ تناقض legacy↔live)، `ROADMAP` و `README` هم‌گام شدند.

## ۲۰۲۶-۱۲-۳۰ | **آنالیز کل سایت — فاز ۰ کامل، فاز ۱ legacy تحویل‌شده**

- `docs/site-analysis/` ساخته شد: رودمپ ۰→۱۰۰، دامنه/دسترسی، نقشهٔ جمع‌آوری، واژه‌نامهٔ داده، شکاف‌ها، کیفیت legacy.
- `data/site-audit/{legacy,live,mapping,diff}` با تفکیک اجباری epoch؛ legacy ۸ فایل، live فقط قالب، mapping بذر ۶۲۲ سطری.
- `tools/site-audit/build_legacy_inventory.py` (بازتولید legacy) و `tools/site-audit/crawl_site.py` (خزش محترمانه، بدون تحلیل).
- هیچ حذف/ادغام/تغییری روی داده یا سایت انجام نشد؛ پیشنهاد Pruning فقط در سند.

## ۲۰۲۶-۱۲-۳۰ | **هم‌گام‌سازی حافظه در شروع نشست (بدون تغییر محصول)**

- هدر ماشین‌خوان به بالای `SESSION-STATE.md` افزوده شد (شاخه `arena/5c9c7631-s-a-1`، `LAST_COMMIT` = `c477883`، درخت پاک، ۰۱:۲۵ UTC) چون هدر قبلی ۱۲ نسخه/۱۷ روز کهنه بود (`2.55.14` → واقعی `2.55.40`).
- `hot.md` و `roadmap.md` با واقعیت هم‌گام شدند: آخرین تحویل `2.55.40`، آخرین نسخهٔ زندهٔ تأییدشده `2.55.19`، `DEBT-22` متن ۴۰/۱۰۰ و انیمیشن ۶۰/۹۹.
- فایل گمشدهٔ `.memory/wiki/pitfalls.md` ساخته شد (۱۰ دام عملیاتی با ارجاع به `bugs.md`/`learnings.md`) تا چک‌لیست «اول pitfalls» قابل اجرا باشد.

## ۲۰۲۶-۱۲-۲۹ | **زیردستهٔ «۱۰۰ رنکینگ» (`100-rankings`) برای `DEBT-22` ثبت شد**

- مدل داده ۱٫۶: `100-rankings` فرزند مستقیم `rankings-iran` در کنار زیردسته‌های موضوعی رتبه‌بندی؛ هر ۱۰۰ اسلاگ `RNK-001..100` در `data/topics.php` برنامه‌ریزی شدند (`build_topics.py` + `build_json.py` بازتولید شدند، ۱۱ ترم).
- قالب `2.55.22`: قاعدهٔ «ساخت دسته هنگام انتشار اولین مقاله» حفظ شد؛ دستهٔ خالی زنده ساخته نمی‌شود و در ارتقا حذف می‌شود. کانکتور وردپرس `invalid_site` و پل ایجنت بدون ساخت دستهٔ تازه است.
- بررسی: `build_topics.py --check` و `check_new_goals.py` پاس؛ یکتایی نگاشت (۱۶۱ مقاله) تأیید شد؛ `test-topics.php` برای CI به‌روزرسانی شد.

## ۲۰۲۶-۱۲-۲۸ | **انتشار، تست و تأیید زندهٔ نسخهٔ `2.55.14` (`2.55.13 → 2.55.14`)**

- **`2.55.13`:** رفع باگ سفیدروی‌سفید تیترهای مقالات (`child.css` و `m3.css` — آبی سرمه‌ای + خط عمودی کهربایی `#d97706` + بولد + بستن آکولاد `@media (max-width: 640px)` خط `2007` + استثنای `h3.sa-step` و حالت شب)؛ سبک‌سازی `/rankings/`؛ گسترش `robots.txt` (`/rankings/?*` و `/rankings/*/?*` مسدود برای `*`، مجاز برای `Googlebot`/`Bingbot`)؛ تکمیل سئو و JSON-LD برای `/rankings/` + ۹ فرزند + `/iran-map/`؛ پورت ورزش `2.55.12` (`sa_sports_repair_done_25513`)؛ اصلاح نمودارهای `dashboard.js` و حفظ ۴ ویژگی `rel="nofollow"` نسخهٔ `2.55.11/12`. بستهٔ کامل در Drive (`1tQQzQ5LdxGlxASpebsqRvzARGpPOpqXX`).
- **`2.55.14` (بر پایهٔ اسکرین‌شات‌های زنده):**
  - بستن کامل نشت مگاپِیج روی جست‌وجوی استان/شهر در `/rankings/` (`sa_rankings_section_offloaded`، حالت فشردهٔ `sa_rankings_lfs_sections_html( $resolve, true )`، فقط نتیجه + ۹ کارت پیشنهادی؛ `?sa_legacy=1` برای حالت قدیمی).
  - حذف بخش‌های اضافی زیر نقشه در `/iran-map/` (`#sa-filters`، `#kpis`، `#charts`، `#table` + دکمه‌های پرش مرتبط) و null-safe کردن کامل `dashboard.js`.
  - رفع کنتراست تیترهای سفید داخل `.bg-petrol` (`city/abarkuh` CTA) و `.sa-rank__banner` در `m3.css` + بازسازی `m3.min.css`.
  - تولید اصلاحیهٔ رسمی `sa-gp-delta/1` با `tools/gp-release/delta.py` روی پایهٔ دقیق `sa-gp-child-2.55.13.zip` (`sa-delta-2.55.13-to-2.55.14-official.zip`, `1JKCugn_PsrpGi1OtRC9P_nviISa4XByD`, `370,977 B`, SHA-256 `25f5ef7cae620e4cc2649a6345d5bfc637fa77a5b6ec9a0a6afd773c7e155c8e`) و بستهٔ کامل `sa-gp-child-2.55.14.zip` (`1R9mhU5d76Tm-KtMIBidIZJMD2ow-l-wV`, `28,857,799 B`, SHA-256 `c94ec3df94149d01208c0af6bcead5f2f1002a620701494aa2e63a5cc4ed344c`). فایل دلتای دستی قبلی (`13xyAOWDMDhNAYeACxwLAYml-ZUTzoqZf`) به سطل زباله منتقل شد.
  - مالک نصب و رفع ایرادات را روی سایت زنده تأیید کرد.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ ششم انیمیشن تایپ مقالات (`RNK-051..060`, ۶۰/۹۹)**

- افزودن پشتیبانی **`hot_items`/`cold_items` (`thermal_spectrum`)** و گرادیان آبی یخی `barAccentCold` در `render_ranking_anim.mjs` برای `RNK-051` (تنها فایل خاص کل `RNK-051..100`).
- رندر ۱۰ ویدیو در `507.1s`؛ کنترل بصری ۶ نمونه (`RNK-051/054/055/056/058/060`) — کاملاً تمیز و بدون برش/هم‌پوشانی.
- آپلود **`RNK-Anim-Batch06-RNK-051-RNK-060.zip`** (`1jVbrIAx8kW1PiU7oY59RiE2rT1uMs78N`, `11,991,375 B`, SHA-256 `4dde4fea5872e073751cf6d7fa3782984adaf40a4823c282b6fe77ed320ab62b`) به پوشهٔ `1VmyTuTqYSCLgsAH9BdDGvgPBQxFiON_F`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ پنجم انیمیشن تایپ مقالات (`RNK-041..050`, ۵۰/۹۹ — نیمهٔ پروژه)**

- رندر ۱۰ ویدیو در `517.4s` با ریتم `1.25s/1.75s` و صدای نرم‌تر/زیرتر کیبورد لپ‌تاپ.
- کنترل بصری ۶ نمونه (`RNK-041/042/047/048/049/050`) — کاملاً تمیز و بدون برش/هم‌پوشانی.
- آپلود **`RNK-Anim-Batch05-RNK-041-RNK-050.zip`** (`1HJnkEPMbyfhRweUebYSj4uo_xnFs_VzZ`, `12,662,915 B`, SHA-256 `2fedba102663d7393f001a6a836bc78e7e1297b75ef7981cb68961e124159038`) به پوشهٔ `1VmyTuTqYSCLgsAH9BdDGvgPBQxFiON_F`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ چهارم انیمیشن تایپ مقالات (`RNK-031..040`, ۴۰/۹۹)**

- رندر ۱۰ ویدیو در `551.6s` با ریتم `1.25s/1.75s` و صدای نرم‌تر/زیرتر کیبورد لپ‌تاپ.
- کنترل بصری ۵ نمونه (`RNK-031/033/034/038/040`) — کاملاً تمیز و بدون برش/هم‌پوشانی.
- آپلود **`RNK-Anim-Batch04-RNK-031-RNK-040.zip`** (`1TkanIHbaqaKoIeM3DwO_3FbyyVU1J6Lq`, `13,828,362 B`, SHA-256 `c88dbf238d4d97b4b948a2d23489def9a316a9090e20a03eae7e169bf556da29`) به پوشهٔ `1VmyTuTqYSCLgsAH9BdDGvgPBQxFiON_F`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ سوم انیمیشن تایپ مقالات (`RNK-021..030`, ۳۰/۹۹)**

- رندر ۱۰ ویدیو در `493.3s` با ریتم `1.25s/1.75s` و صدای نرم‌تر/زیرتر کیبورد لپ‌تاپ.
- کنترل بصری ۶ نمونه (`RNK-021/023/026/027/028/030`) — کاملاً تمیز و بدون برش/هم‌پوشانی.
- آپلود **`RNK-Anim-Batch03-RNK-021-RNK-030.zip`** (`1mnoOS6j-IaiEOnCYsQjDe67glYfuoIp1`, `12,556,202 B`, SHA-256 `8bb21eebf46e1018f5b206b9bee74fb0991f944cd9a5488b56b3a442339b1f55`) به پوشهٔ `1VmyTuTqYSCLgsAH9BdDGvgPBQxFiON_F`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ دوم انیمیشن تایپ مقالات (`RNK-011..020`, ۲۰/۹۹)**

- بازسازی محیط موقت `/tmp` (`sharp`, `imageio-ffmpeg`, `Vazirmatn`)؛ رندر ۱۰ ویدیو با ریتم `1.25s/1.75s` و صدای نرم‌تر/زیرتر (`mean -27.8 dB`).
- کنترل بصری ۷/۱۰ نمونه (`RNK-011/013/015/016/017/018/020`) — ۱۰۰٪ تمیز و بدون برش.
- آپلود **`RNK-Anim-Batch02-RNK-011-RNK-020.zip`** (`1EYkmyUtObF488zuAeec9f0_CJQoA5yOX`, `13,511,774 B`, SHA-256 `e6bacbae9622fcc24f08b6efc34bcf809bfb956ee059fde9857f82c48301ad73`) به پوشهٔ `1VmyTuTqYSCLgsAH9BdDGvgPBQxFiON_F`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ اول انیمیشن تایپ مقالات (`RNK-001..010`, ۱۰/۹۹)**

- اعمال بازخورد مالک: ریتم آرام‌تر (`1.25s` بین ردیف‌ها / `1.75s` بین بخش‌ها و پایان)، صدای نرم‌تر و زیرتر کیبورد لپ‌تاپ (`4.2–6.8 kHz`, `target=0.42`, `mean -28.2 dB`).
- افزودن پشتیبانی مقادیر منفی/`+`/`extra`/ارقام فارسی در `render_ranking_anim.mjs` و نوشتن `tools/infographics/run_rnk_batch.py` (۲ کارگر هم‌زمان + زیپ خودکار).
- رندر و کنترل بصری ۵ نمونهٔ پوششی (`RNK-003/005/006/007/009`)؛ آپلود **`RNK-Anim-Batch01-RNK-001-RNK-010.zip`** (`1j55KZILXOx-gDs-LIbtp0Gg3rJu2nuA4`, `12,526,480 B`, SHA-256 `0c7f83c8f5025ebc183f6b25a12942c6363cb920d2ae9fa4795a63bcf4f31638`) به پوشهٔ `1VmyTuTqYSCLgsAH9BdDGvgPBQxFiON_F`.

## ۲۰۲۶-۱۲-۲۷ (پروژه جدید) | **پایلوت انیمیشن تایپ مقالات رتبه‌بندی (`RNK-001`) با صدای تایپ کیبورد لپ‌تاپ**

- ساخت `tools/infographics/synth_laptop_typing.py` (سنتز استریوی `48kHz` صدای کیبورد لپ‌تاپ بدون کپی‌رایت با کلیک ترنزینت، thock، bounce، space/enter و پنینگ).
- ساخت `tools/infographics/render_ranking_anim.mjs` (`1080×1920`, `24fps`, H.264 + AAC، RTL `clipPath` بدون برش پس از اتمام تایپ + `<tspan>` کرنینگ فارسی + جداکنندهٔ هزارگان `٬` + شمارندهٔ زنده).
- رندر و بررسی بصری ۴/۴ کی‌فریم `RNK-001` (`25.15s`, `1.04 MB`, `mean -25.3 dB / max -1.9 dB`) و آپلود به Drive `1jZ_mZTg-6lqnYX7p0upugcNJXIMZeozJ` (MP4 `1pCKgqt-c44Nz1_M-Gmn9FEky7PI5guaa`). منتظر تأیید مالک برای بچ‌های ۱۰تایی.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ پایانی انیمیشن Batch 9 (`VS-07..09`) — تکمیل ۲۹/۲۹ دوئل GoT v3!**

- رندر و کنترل بصری ۶/۶ کی‌فریم `VS-07` (مازندران vs خوزستان — تساوی ۵–۵ میراث جهانی)، `VS-08` (بوشهر vs هرمزگان)، `VS-09` (همدان vs اردبیل — تساوی ۲–۲ میراث جهانی).
- `VS-Anim-Batch9-VS07-09.zip`: `1tCMOXGTxQdmk2xa6cWCNvOMjRQe3K3pV` (`9,826,474 B`, SHA-256 `d439a22a56875e93c4140349366c1235ee34faf646065ca68b60cb93c6a6754a`, ۱۲ فایل).
- **جمع‌بندی کل پروژهٔ انیمیشن GoT v3 (`VS-07..VS-35`):** **۲۹/۲۹ دوئل** · **۹ بچ‌زیپ** · **۱۱۶ فایل آمادهٔ انتشار** · **`92,387,699 B`** (~`88.1 MB`) · **۵۸/۵۸ کی‌فریم تأیید بصری**.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ انیمیشن Batch 8 (`VS-10..12`, ۳ دوئل)**

- رندر و کنترل بصری ۶/۶ کی‌فریم `VS-10` (سمنان vs البرز)، `VS-11` (مرکزی vs زنجان)، `VS-12` (سیستان و بلوچستان vs ایلام).
- اصلاح پویای اندازهٔ فونت هدر آمار در `tools/infographics/render_versus_v3_anim.mjs` برای نام‌های طولانی و بازرندر `VS-12` (`kf-0324.png` تأیید بصری شد).
- `VS-Anim-Batch8-VS10-12.zip`: `1KuapEpGEOkeHQfEz908uU6MCZyMWUIAh` (`9,449,342 B`, SHA-256 `2c7f33edef5a934919e2e771ba0d22bb73f19558a13484c3b6e4efeb964ef1b0`, ۱۲ فایل). پیشرفت کل: **۲۶/۲۹ دوئل GoT v3**.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ انیمیشن Batch 7 (`VS-13..15`, ۳ دوئل)**

- رندر و کنترل بصری ۶/۶ کی‌فریم `VS-13` (تهران vs اصفهان)، `VS-14` (فارس vs یزد)، `VS-15` (خراسان رضوی vs کرمان).
- `VS-Anim-Batch7-VS13-15.zip`: `1oKMZvqmTZSTlhgCc9GkmCxEIhpwTtHg2` (`9,391,377 B`, SHA-256 `a88899b18bf14968aedc3cfb14c24cab2fb5f39b5d1b2192c3ba94027eeb4c5d`, ۱۲ فایل). پیشرفت کل: **۲۳/۲۹ دوئل GoT v3**.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ انیمیشن Batch 6 (`VS-16..18`, ۳ دوئل)**

- رندر و کنترل بصری ۶/۶ کی‌فریم `VS-16` (آذربایجان شرقی vs گیلان)، `VS-17` (لرستان vs آذربایجان غربی)، `VS-18` (گلستان vs هرمزگان).
- `VS-Anim-Batch6-VS16-18.zip`: `1YKw4H_h7h8C8lUZYkqInkyf6ymoejH7e` (`9,549,272 B`, SHA-256 `b716997992c17dfc2c03565b9d3b5c7adc6063a1122f6e6e9fa198d10ebf2e16`, ۱۲ فایل). پیشرفت کل: **۲۰/۲۹ دوئل GoT v3**.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ انیمیشن Batch 5 (`VS-19..23`, ۵ دوئل)**

- رندر و کنترل بصری ۱۰/۱۰ کی‌فریم `VS-19` (خراسان جنوبی vs قزوین)، `VS-20` (چهارمحال و بختیاری vs کهگیلویه و بویراحمد)، `VS-21` (قم vs ایلام)، `VS-22` (خراسان شمالی vs زنجان)، `VS-23` (کردستان vs البرز).
- `VS-Anim-Batch5-VS19-23.zip`: `1-JYW2yyEhpedj4duz3fuaKL_Qb1R61xK` (`16,056,586 B`, SHA-256 `e4b0eefde2b793b445979778bebceca3e5a94f3410e42aae08bc22cb7d2a94bd`, ۲۰ فایل).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ انیمیشن Batch 4 — فصل ۱ (`VS-24..26`) — تکمیل ۱۲/۱۲ ابردربی!**

- رندر و کنترل بصری ۶/۶ کی‌فریم `VS-24` (خوزستان vs کرمان)، `VS-25` (آذربایجان شرقی vs خراسان رضوی)، `VS-26` (تهران vs فارس).
- `VS-Anim-Batch4-S1-VS24-26.zip`: `1HxBsB81QTRiX4f3gYufGBBf-DB_BCjPo` (`9,515,300 B`, SHA-256 `9ac19fcce2d5f00e7e559eb23ddcc4198fb7700555e062e8dfaccab4fbb97ce5`, ۱۲ فایل).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ انیمیشن Batch 3 — فصل ۲ (`VS-27..29`)**

- رندر و کنترل بصری ۶/۶ کی‌فریم `VS-27` (خراسان رضوی vs یزد)، `VS-28` (خوزستان vs آذربایجان شرقی)، `VS-29` (اصفهان vs فارس).
- `VS-Anim-Batch3-S2-VS27-29.zip`: `15ExTh5SKKwJpyxLuTj8k2G9uuyi5P8iw` (`9,539,603 B`, SHA-256 `34b4b712515878048e30ebc21f1357f76858671336ae7cc35f67d8211cc1ae8e`, ۱۲ فایل).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ‌زیپ انیمیشن Batch 1 (`VS-33..35`) + رندر و آپلود Batch 2 (`VS-30..32`, S3)**

- طبق دستور مالک (ارسال لینک دانلود فقط به‌صورت بچ‌زیپ در Drive):
  - `VS-Anim-Batch1-S4-VS33-35.zip`: `1704YRXQwW2R3Jhg8mws9cCe6yumAUh4i` (`9,572,672 B`, SHA-256 `fdb6d01e8ab4db0d405ea4c7642745b17dd9fd2df0ab82ba01ae7f30d35990e5`).
  - رندر و کنترل بصری ۶/۶ کی‌فریم `VS-30` (مازندران vs یزد)، `VS-31` (کرمانشاه vs خراسان جنوبی)، `VS-32` (گیلان vs سمنان).
  - `VS-Anim-Batch2-S3-VS30-32.zip`: `1QXTd-HjKpQv_k12-m5CSD7t-p51v5sZc` (`9,487,073 B`, SHA-256 `aea1274f0dd12c8eb2ac8225c14efc0c22fefefd30be71a710c6bb696ba4acb3`).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **انیمیشن سریالی فصل ۴ (`VS-33..VS-35`) + پکیج متن ۲۹ دوئل (`Instagram + YouTube Shorts`)**

- تأیید مالک و اصلاح نشانگر تایپ (`clipPath` هم‌عرض واژه در `render_versus_v3_anim.mjs`).
- ساخت `tools/infographics/build_anim_social_packs.py` برای تولید خودکار `instagram-caption.txt` و `youtube-shorts.txt` با لینک‌های واقعی `https://sarzaminaryan.ir/province/<slug>/` برای هر ۲۹ دوئل GoT v3 (`VS-07..VS-35`).
- رندر و آپلود ۳ پوشهٔ اختصاصی فصل ۴ در Drive `1RHRpKtjdtWh1TVwK__tYaXVSZUq7JI9H`: `VS-33` (`1USbv7NndqUwIlOP3hakAyHPRDwBtuBDe`, ۴/۴)، `VS-34` (`1B_yaPjIESvLbPdqhr8ibsJgQxgYiWanB`, ۴/۴)، `VS-35` (`1NFgUU9xlIyx7-K4VMIirRWn_RlDHBlHO`, ۴/۴).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **پروژهٔ انیمیشن دوئل‌ها — پایلوت `VS-33` + پژوهش ابزار و موسیقی مجاز GoT**

- نصب `imageio-ffmpeg` در `/tmp/pyff/` (`ffmpeg-linux-x86_64-v9.0.2`)، ساخت `tools/infographics/render_versus_v3_anim.mjs` و رندر پایلوت `VS-33` (`1080×1920`, `24fps`, `15s`, `360` فریم، `2,332,281 B` MP4) با بازبینی دیداری ۴ کی‌فریم (`2.2s`, `4.2s`, `9.0s`, `13.5s`).
- تدوین `docs/VERSUS-ANIMATION-AND-MUSIC-GUIDE.md` (مقایسهٔ ابزارها + ترک‌های مجاز Instagram Music و Royalty-Free `CC BY 4.0` از Alexander Nakarada، Scott Buckley، Pixabay، Uppbeat و AssetSmithy).
- آپلود MP4 (`1d-pBhHRm3tJeojuewWc1RuYAJhLEpm0K`) + ۴ کی‌فریم + مستند در Drive `1cQMvTFkajMw39AWNCku5Kyp-9SOtmuQi`. در انتظار تأیید مالک پیش از تولید انبوه.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **مستندسازی کامل اجرای دوئل‌ها + بستهٔ تقویم و کپشن `VS-01..VS-35`**

- ثبت `docs/VERSUS-DUEL-PLAYBOOK.md` (روش گام‌به‌گام، قرارداد ثابت ۷ شاخص، پالت‌ها، جدول ۳۱/۳۱ نشان، اسکریپت `۴–۳`، ابزارها/کانکتورها و IDهای بچ ۱–۱۱) و آپلود در Drive (`19KITNPTzB96Ih9mkcxglnxVAASi2uZxj`).
- تولید برنامه‌ای و ثبت `content-catalog/ranking-articles/VERSUS-PUBLISH-CALENDAR-AND-CAPTIONS.md` (`1,342` خط، `35` دوئل کامل با اعداد واقعی راستی‌آزمایی‌شده، تقویم ۱۲ هفته‌ای `2027-01-02` تا `2027-03-22`، کپشن اینستاگرام/تلگرام/استوری/Alt-text و پیوست ساختار مقالهٔ جامع سایت).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **بچ ۱۱ اَبَردربی‌های فصل ۴ (`VS-33`..`VS-35` — ۲۴ WebP, GoT v3)**

- رندر ۳ اَبَردربی فصل ۴ همگی `۴–۳` بدون تساوی (`VS-33` تهران vs مازندران، `VS-34` هرمزگان vs آذربایجان غربی، `VS-35` کرمان vs سمنان) + بازبینی دیداری ۶ featured PNG + ZIP (`1,014,038 B`, SHA-256 `a33ca00a…`) + آپلود ۷/۷ در Drive `1gUtM4BGqah_GQvVK-vAGw05kQnNRVQhp` (ZIP `1jlF65NCxrNqCkwreueGORceyqwhx5HTj`؛ PNGs `01` `1uWX0EV85n9B969zmtcIx7Qiz7e0M-xrA` · `02` `158xbXGQ88nZWBk942ELXCvWQS0vGSUaj` · `03` `1gTwEqWJyYyxrKvRmxMeicyvW2WUImcnO` · `04` `174-sLuSdZqg4R98je0QdFSZhPEROEPsl` · `05` `1Tfm95meUBx-7vMCgxRNhEzQAghkt5XRa` · `06` `14o16XhuR3I7o80osR7f8wzAiywHwJ7V-`) + به‌روزرسانی `DEBT-23` ردیف ۳۱ و `VERSUS-CAMPAIGN-ROADMAP.md`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **بچ ۱۰ اَبَردربی‌های فصل ۳ (`VS-30`..`VS-32` — ۲۴ WebP، ۳۱/۳۱ در GoT v3!)**

- افزودن نشان **`kermanshah`** (طاق‌بستان) به `render_versus_v3.mjs` → **۱۰۰٪ (`۳۱/۳۱`) استان‌های ایران اکنون در قالب GoT v3 با نشان هِرالدیک اختصاصی!**
- رندر ۳ اَبَردربی فصل ۳ همگی `۴–۳` بدون تساوی (`VS-30` مازندران vs یزد، `VS-31` کرمانشاه vs خراسان جنوبی، `VS-32` گیلان vs سمنان) + بازبینی دیداری ۶ featured PNG + ZIP (`1,001,172 B`, SHA-256 `f6483a33…`) + آپلود ۷/۷ در Drive `1nGrtkW7vsoPGzcys1g3PWRZ54G9fkBYl` (ZIP `1iHNCUIBCe0_BF-kuz77IeOFCi5f4J2As`؛ PNGs `01` `1-kQxhQ2vta5RTE_R_rB00yikT_SAbIOg` · `02` `1S_vPUuDcWjctBLxfGqC8pvj-1wVEHgk7` · `03` `1RB0_m7rJQ6dlsCoRaerJjVJIdFKckQU7` · `04` `1CrgWLQrMVoccK-sKep2x-ZOSEQUfY4MU` · `05` `1ChOVv41L0-9h92mcBkhpSW-MowYqDuIG` · `06` `1_sm79OemNwrfAAq8HW-Slqn9tZgkE5Th`) + به‌روزرسانی `DEBT-23` ردیف ۳۱ و `VERSUS-CAMPAIGN-ROADMAP.md`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **بچ ۹ اَبَردربی‌های فصل ۲ (`VS-27`..`VS-29` — ۲۴ WebP, GoT v3)**

- ساخت ۳ اَبَردربی فصل ۲ با ۷ شاخص ثابت یکپارچه (با `sports_diversity`): `VS-27` خراسان رضوی vs یزد (`۳–۴`), `VS-28` خوزستان vs آذربایجان شرقی (`۴–۳`), `VS-29` اصفهان vs فارس (`۵–۲` — ال‌کلاسیکوی میراث ایران).
- رندر ۲۴ WebP (`16.3–62.1 KB`, `budget_fails=[]`) + بازبینی دیداری ۶ featured PNG + ZIP (`1,009,342 B`, SHA-256 `6c7a6cac…`) + آپلود ۷/۷ در Drive `11WVezm6z0_F7yPXJDcx8hSS_RCuW-N3j` (ZIP `19_mm9tx10fttH7eHxCL8U_GDZySvVUnA`؛ PNGs `01` `1BpxqATYQs6qqR3-N1C_V55iBWF2uV5CP` · `02` `1AqpHEhTm9oRzbq0ZzD33yihsZNk29HUE` · `03` `1PqfOIC_W41EEdQH-huBhc7TrvVH7X8_Q` · `04` `1Pg0HqJ9NgGm7oEAgQLvZNKSJ1n-tfa6y` · `05` `1SRF2xHOL8C5hzDO7Q1g-WbrCevDAEDJp` · `06` `1SgOms9MjKilUfBlJ7YZzKiMEOtmmiLX-`) + به‌روزرسانی `DEBT-23` ردیف ۳۱ و `VERSUS-CAMPAIGN-ROADMAP.md`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **بچ ۸ اَبَردربی‌های فصل ۱ (`VS-24`..`VS-26` — ۲۴ WebP, GoT v3)**

- ساخت ۳ اَبَردربی تمام‌ستاره با تیتر **`اَبَردربی استانی سرزمین آریان`** و ۷ شاخص ثابت یکپارچه (با `sports_diversity`): `VS-24` خوزستان vs کرمان (`۴–۳`), `VS-25` آذربایجان شرقی vs خراسان رضوی (`۳–۴`), `VS-26` تهران vs فارس (`۵–۲` — ال‌کلاسیکوی ایران).
- رندر ۲۴ WebP (`15.7–60.8 KB`, `budget_fails=[]`) + بازبینی دیداری ۶ featured PNG + ZIP (`1,010,507 B`, SHA-256 `022f652d…`) + آپلود ۷/۷ در Drive `17Qw5rTfauFtoLFKgvo8QT6tN7HAuz5S3` (ZIP `1Z3zKZ77w-FAr7YeEHAXROUzUXbikYodb`؛ PNGs `01` `1TvuJk0i6uFfvW_fnoG9g7Xpefsp4wULt` · `02` `18RQLlKJSzKKtOeik5NBv879efGg0US6R` · `03` `1Lq4BcOeuJIkYApDRBt8U54Esbkm_3XIF` · `04` `1wLEEE-R6tjWDcPYPMWBQB9AtSxFnWWUe` · `05` `1803U1wECP9eZ_lEtrXxTqSoq7qU-AmIk` · `06` `1rnp2B-SapdxOHluNQsBtEzDLmcTKkBM1`) + به‌روزرسانی `DEBT-23` ردیف ۳۱ و `VERSUS-CAMPAIGN-ROADMAP.md`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **فینال بزرگ بچ ۷ (`VS-19`..`VS-23` — ۴۰ WebP، تکمیل ۳۱/۳۱ استان ایران!)**

- طبق دستور صریح مالک (`شاخص جایگزین قبلی ورزش رو برگردون`)، شاخص `sports_diversity` (`county-sports.csv` record count، مطابق B1–B3) بازگردانده شد و ۵ دوئل فینال بزرگ با نتیجهٔ نزدیک بدون تساوی (`۴–۳` / `۴–۳` / `۴–۳` / `۴–۳` / `۳–۴`) رندر شدند: `VS-19` خراسان جنوبی vs قزوین، `VS-20` چهارمحال و بختیاری vs کهگیلویه و بویراحمد، `VS-21` قم vs ایلام، `VS-22` خراسان شمالی vs زنجان، `VS-23` کردستان vs البرز.
- کشف و اصلاح خطای کپی‌پیست ویکی‌پدیا در جاده خراسان جنوبی (`849 km` از RMTO 1403 به‌جای ۲۷۶ کپی‌شده از چهارمحال) و تأیید دومنبعی جاده‌ها و کتابخانه‌های آبان/آذر ۱۴۰۵ برای هر ۷ استان در `content-catalog/external-verified/versus-batch7-sources.json`.
- افزودن ۷ نشان هِرالدیک تازه (`south_kh`, `qazvin`, `chb`, `kba`, `qom`, `north_kh`, `kurdistan`) به `render_versus_v3.mjs`، تولید `versus_v3_batch7_data.py` و `versus-v3-batch7-data.json`.
- رندر ۴۰ WebP (`15.6–65.2 KB`, `budget_fails=[]`) + بازبینی دیداری هر ۱۰ featured PNG + ZIP (`1,692,197 B`, SHA-256 `4c01b023…`) + آپلود ۱۱/۱۱ در Drive `148M7IfF4VcxNMcHtO3AMCk_y6dp0raHh` (ZIP `1vjxuMc-hJxCET0P58o894GQv_4AkdfJn`؛ PNGs `01` `1N9VJIPJtVCrYmSPeO_JqF_5x0LtnYUuY` · `02` `1_QGBIccnYMtGDrXGkkOCHezjCO5LTOi2` · `03` `1iaExxr9ijnMS-3PHlLrNx9WiT8re-Yvg` · `04` `1GHFRbsG3vLb4ansD9s67PtQdE5SxwEzK` · `05` `1cHjZQzLB5u_Tp6MK9ZAINHBh51SblhtK` · `06` `1HLzOES06ZKPqoemoDnMFGoTWxQ93HdNW` · `07` `1VLzthIOSlvoLtfEXHpKsGraznHMFE34J` · `08` `1I8sz9cRD-73wXCKlU9y1CRqeScMpNiLY` · `09` `19qp7_46cR3nY54hQEYv6RrXip2D4t0oB` · `10` `1brYbtFto718Cdx2M8CD7Q2MKjR-2a0Lb`) + به‌روزرسانی `DEBT-23` ردیف ۳۱ (`COMPLETE 31/31`) و `VERSUS-CAMPAIGN-ROADMAP.md`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **بچ ۶ دوئل استانی v3 (`VS-16`..`VS-18` — ۲۱/۲۱ استان دارای قدمت در GoT v3، ۲۴ WebP)**

- تکمیل پوشش GoT v3 برای تمام **۲۱ استان دارای امتیاز واقعی `اصالت و دیرینگی`**: `VS-16` آذربایجان شرقی vs گیلان (`۴–۳`، `ant` `35.6` گرد کردن استاندارد `35.55`), `VS-17` لرستان vs آذربایجان غربی (`۴–۳`), `VS-18` گلستان vs هرمزگان (`۴–۳`).
- به‌روزرسانی منابع کتابخانه آبان ۱۴۰۵ / نوامبر ۲۰۲۶ در `content-catalog/external-verified/versus-batch6-sources.json`: آ. غربی `107` (`irib-news.ir/fa/news/5943852` + `kurdpress.com/news/2802152`)، گلستان `74` (`borna.news/fa/news/2414543` + `akharinkhabar.ir/local/11079762`)، آ. شرقی `154` (`mehrnews.com/news/7007893` + `irib-news.ir/fa/news/5963970`)، لرستان `60` (`mehrnews.com/news/7007816` + `iqna.ir/fa/news/4388748`).
- افزودن ۵ نشان هِرالدیک تازه (`east_az`, `gilan`, `lorestan`, `west_az`, `golestan`) به `render_versus_v3.mjs`، تولید `versus_v3_batch6_data.py` و `versus-v3-batch6-data.json`.
- رندر ۲۴ WebP (`16.9–62.3 KB`, `budget_fails=[]`) + بازبینی دیداری ۶ featured + ۲ instagram PNG + ZIP (`1,023,338 B`, SHA-256 `c75c8b99…`) + آپلود ۷/۷ در Drive `1ZQDID-sn-a6SCWxS-bkdhgKUf2knXKty` (ZIP `1GPXj8M01ipUmc64NvY6APchYhETf5ShA`؛ PNGs `01` `1YkEUTMvUqyf-pKroLGVZap24DV_ktJnS` · `02` `19lILRsAaRSQ79r0g8hBeB_rq4hauDKV3` · `03` `1dmIyPEdaxlujFVLUpyAL7Rqeis_tXg7T` · `04` `1R09LNg8X-3RY-6wom3NsiY46NE8NYt_l` · `05` `1Qb-E_hmXcGjGkGg5B9-CV_mKnqurk8ZA` · `06` `1G6lZP_9qOpNkkB-2p2XxQG5gp2Nm2eZh`) + به‌روزرسانی `DEBT-23` ردیف ۳۱ و `VERSUS-CAMPAIGN-ROADMAP.md`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **بچ ۵ دوئل استانی v3 (`VS-13`..`VS-15` — دربی‌های تمام‌ستاره، همگی ۴–۳، ۲۴ WebP)**

- ارتقای ۳ دربی کلاسیک به قالب **GoT v3** با **۱۰۰٪ داده واقعی هر ۷ شاخص ثابت جدید** (`اصالت و دیرینگی` + `میراث` + `جاده` + `سواد` + `پزشک` + `کتابخانه ثابت` + `HDI`): `VS-13` تهران vs اصفهان (`۴–۳`)، `VS-14` فارس vs یزد (`۴–۳`)، `VS-15` خراسان رضوی vs کرمان (`۴–۳`).
- تأیید دومنبعی ۲۰۲۵/۲۰۲۶ کتابخانه‌های یزد (`111` — `yjc.ir/fa/news/9147440` + `tabnak.ir/fa/news/600993863`) و کرمان (`135` — `tabnak.ir/fa/news/4202208` + `yjc.ir/fa/news/9024937` `134`) در `content-catalog/external-verified/versus-batch5-sources.json`.
- افزودن ۶ نشان هِرالدیک تازه (`tehran`, `isfahan`, `fars`, `yazd`, `razavi`, `kerman`) به `render_versus_v3.mjs`، ساخت `versus_v3_batch5_data.py` و `versus-v3-batch5-data.json`.
- رندر ۲۴ WebP (`16.0–60.8 KB`, `budget_fails=[]`) + بازبینی دیداری ۶ featured PNG + ZIP (`990,609 B`, SHA-256 `a07a754e…`) + آپلود ۷/۷ در Drive `1oP7WhDmHjVfTpUFIgvh3-eSqeQ_4tGVN` + به‌روزرسانی `DEBT-23` ردیف ۳۱ و `VERSUS-CAMPAIGN-ROADMAP.md`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **بچ ۴ دوئل استانی v3 (`VS-10`..`VS-12`, ۲۴ WebP GoT) + جایگزینی `اصالت و دیرینگی`**

- اعمال تغییر ۷ شاخص ثابت به دستور مالک: جایگزینی `تنوع رشته‌های ورزشی` با `اصالت و دیرینگی (antiquity_province.json)`؛ حفظ ۶ شاخص قبلی از جمله `HDI`.
- ممیزی ۳۱ استان نشان داد ۱۰ استان مقدار `antiquity = None` دارند و دقیقاً ۶ استان بازی‌نشده دارای داده کامل هستند → طراحی ۳ دوئل متعادل: `VS-10` سمنان vs البرز (`۵–۲`)، `VS-11` مرکزی vs زنجان (`۵–۲`)، `VS-12` سیستان و بلوچستان vs ایلام (`۴–۳`).
- تکمیل حسابرسی دومنبعی `content-catalog/external-verified/versus-batch4-sources.json` (جاده‌ها: `fa.wikipedia` سپتامبر ۲۰۲۶ + `amarfact` RMTO 1403 + `tabnak`؛ کتابخانه‌های ثابت: `irib-news`, `mehrnews`, `defapress`, `hawarzagros`, `ensafnews`, `ghatreh/isna`, `iqna`).
- ارتقای `tools/infographics/render_versus_v3.mjs` (آرگومان‌های CLI، ۶ نشان خطی تازه، دوخطی‌سازی `SISTAN & BALUCHESTAN` روی پرچم و نرمال‌سازی فاصله در `warEnText`) + ساخت `versus_v3_batch4_data.py` و `versus-v3-batch4-data.json`.
- رندر ۲۴ WebP (`15.6–61.7 KB`, `budget_fails=[]`) + بازبینی دیداری ۶ featured + ۲ نمونه `instagram` + ZIP (`994,118 B`, SHA-256 `fe95319c…`).
- آپلود ۷/۷ فایل در Drive `13ii6ZruNi8VM3g-moAlKEQZ692bYOCXz` (ZIP `1oc5XGaalRnkTmnUUANgePwLCyAKPTUow` + PNGهای `01..06`) + به‌روزرسانی `DEBT-23` ردیف ۳۱ Google Sheet و `VERSUS-CAMPAIGN-ROADMAP.md`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **ثبت هدف جدید `DEBT-23` + تحویل بچ ۳ دوئل استانی v3 (`VS-07`..`VS-09`, ۲۴ WebP GoT)**

- ثبت رسمی هدف مداوم دوئل‌های ۳۱ استان (`DEBT-23`) در ردیف ۳۱ دفترکل Google Sheets و ساخت نقشهٔ راه `content-catalog/ranking-articles/VERSUS-CAMPAIGN-ROADMAP.md`.
- ارتقای موتور به `tools/infographics/render_versus_v3.mjs` (با `Cinzel-Black 900` استخراج‌شده از `@fontsource/cinzel` woff2)، `versus_v3_data.py` و `versus-v3-batch3-data.json`؛ ثبت حسابرسی دومنبعی `content-catalog/external-verified/versus-batch3-sources.json`.
- ۳ اصلاح نهایی روی `render_versus_v3.mjs`: (۱) جایگزینی برش‌های مثلثی با منحنی‌های شعله‌ای/سوخته ارگانیک، (۲) بازکردن خط پایین قاب داخلی بالای شعله‌ها، (۳) بالابردن `۴px` برچسب `تساوی`.
- رندر کامل ۲۴ WebP بدون هیچ خطای بودجه (`15.4–64.5 KB`) + بازبینی دیداری ۵ PNG (`VS-07`/`08`/`09` featured، `VS-07` shorts، `VS-09` stats) + ساخت `preview.html` و ZIP (`1,006,936 B`, SHA-256 `ab089183fa8bfe57631cb4ab29fd450f82b9e15c25361625cbd8a164c8fc8e8d`).
- **Drive `1cwOtkdy7XxQfh9cWLxt4V3Rkn5rHQswM`:** آپلود `06-VS-09-stats-hamadan-ardabil-1200x675.png` (`1IlalHQFg3Idq4QUzoY_vVzP2mIkvWhvW`) + نسخهٔ همگن `VS-08` با ۷ شاخص ثابت (`04-VS-08-stats-bushehr-hormozgan-FIXED7-1200x675.png` = `1YSQsEQU5sserpHe6P1CATaTVurvx5-KA` و `sarzaminaryan-infographics-versus-batch-3-fixed7.zip` = `1VrDpjuJ-RTMhChGrV-l5ZxKz_4JwID6Q`).
- قفل دائمی ۷ شاخص ثابت به دستور مالک («این هفت مورد رو دیگه ثابت نگه دار»): میراث جهانی، آزادراه/بزرگراه، سواد، پزشک، کتابخانه ثابت، تنوع ورزشی، HDI.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **سری دوئل استانی v2 (`VS-04`..`VS-06` — ۲۴ WebP، ۲ تصویر × ۴ سایز/دوئل) → تحویل و آپلود درایو**

- ساخت موتور جدید `tools/infographics/render_versus_v2.mjs` با پس‌زمینه بافت‌دار (`feTurbulence` + شبکه لوزی + نورافکن مورب + ذرات نورانی)، دو رنگ متضاد و نشان شش‌ضلعی `VS` در برابر استایل کاملاً یکسان و بی‌طرف برای هر دو استان (بدون امتیاز کل، بدون تیک برنده/بازنده و بدون CTA برنده در تصویر).
- طراحی نمادهای خطی اختصاصی هر استان روی کاور گرافیکی: لرستان (فلک‌الافلاک/بیشه/بلوط)، کرمانشاه (طاق‌بستان/بیستون)، آ. شرقی (ائل‌گلی/مقبره‌الشعرا/سهند)، آ. غربی (قره‌کلیسا/ارومیه)، گیلان (ماسوله/مزارع چای)، گلستان (گنبد قابوس/هیرکانی).
- اصلاح دیداری پس از بازبینی PNG: جابه‌جایی نمادهای خطی به پایین‌تر با شفافیت لطیف‌تر و رنگ هم‌خانواده با نور هر استان برای حذف تداخل با متن، و اصلاح شکل درختان بلوط، خانه‌های ماسوله و تپه‌های هیرکانی.
- QA & Drive: `18.7–91.6 KB`، WCAG `13.16–17.70:1`، ۰ تخطی از بودجه. آپلود درایو **`1Ub32bKYzj3U7rIuseG5Qn2GoW8NXWaQX`** (`1,322,063 B`، SHA-256 `6610200735e04a8f58b8b3f040a56009d8ac2006a2bb67b3cc2cc9c3e2f39262`). حسابرسی: `content-catalog/external-verified/versus-batch2-sources.json`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **سری دوئل استانی `VS-01`..`VS-03` (۱۲ WebP، سبک مینیمال بولد) → تحویل و آپلود درایو**

- طراحی و ساخت موتور اختصاصی دوئل استانی `tools/infographics/render_versus.mjs` و داده‌ساز `versus_data.py` (۷ شاخص: قدمت تاریخی، جاذبه و میراث جهانی، آزادراه و بزرگراه، سواد، پزشک، کتابخانه، تنوع رشته‌های ورزشی؛ با یادداشت شفاف‌سازی سرانه در `VS-01` و `VS-03`).
- خروجی: `VS-01` (تهران ۴ — ۳ اصفهان، تیره)، `VS-02` (فارس ۵ — ۲ خراسان رضوی، تیره)، `VS-03` (یزد ۳ — ۴ کرمان، روشن) در ۴ سایز استاندارد؛ بررسی دیداری PNG و اصلاح هم‌مرکزی برچسب/آیکون‌ها و نوارهای عمودی برد انجام شد.
- QA: `15.0–73.2 KB`، WCAG `7.24–17.85:1`، ۰ خطا. Drive **`1H_zrCASfotgmGXN7OvHgFsXGCQ1TaIfl`** (`599,041 B`، SHA-256 `c0ce416f18a0d449609a7754f9a5855298b91aff085bff0408a2d0534713fb41`). فایل حسابرسی: `content-catalog/external-verified/versus-batch1-sources.json`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ ۷ (`glass3d` — ۳۶ WebP با راستی‌آزمایی دومنبعی) → ۹۹/۱۰۰ مقاله (۳۹۶/۴۰۰ WebP)**

- راستی‌آزمایی ۱۰ موضوع غیردیتابیسی (`RNK-030, 048, 049, 084, 085, 086, 087, 088, 089, 090`) برابر شرط سخت‌گیرانهٔ مالک (**تأیید در حداقل ۲ منبع مستقل معتبر**)؛ ثبت کامل لینک‌ها و ارقام در `content-catalog/external-verified/batch7-verified-sources.json`.
- **۹ موضوع تأییدشده (`36` WebP):** `RNK-030` (بانک مرکزی اسفند ۱۴۰۳ — `hamshahrionline`/`banker`/`tabnak`), `RNK-048` (کتابخانه‌های عمومی بهمن ۱۴۰۳ — `namafar`/`jamejam`/`donya-e-eqtesad`), `RNK-049` (۴۰ رتبه برتر کنکور ۱۴۰۵ — شمارش دستی فهرست کامل `irib-news` + `eghtesadpress`/`ketabonline`/`avash`), `RNK-085` (نزاع پزشکی قانونی ۱۳۹۸ با تذکر روش‌شناختی پیگیری قانونی ≠ کل خشونت — `javanonline`/`hamshahrionline`/`mojnews`), `RNK-086` (PM2.5 وزارت بهداشت ۱۴۰۳ — `zoomit`/`alikonline`/`aftabeghtesad`/`parsine`), `RNK-087` (تلفات جاده‌ای ۱۴۰۳ — `transportsafety`/`borna`/`mehr`/`javanonline`), `RNK-088` (زلزله ۱۴۰۱ — `mehr`/`ecofact`/`econews`), `RNK-089` (فرونشست زمین بهمن ۱۴۰۳ — `ensafnews`/`rokna`/`iranjib`), `RNK-090` (امید به زندگی GBD 2023 — `PMC13122295`/`Lancet Global Health` + `healthdata.org` + `khabarjadid`/`tasvirefardaa`).
- **توقف صادقانهٔ `RNK-084`:** هیچ جدول رسمی واحد نرخ کل جرم شهری در ایران در ۲ منبع مستقل یافت نشد (`tabnak.ir`/`akharinkhabar.ir`)؛ بدون دادهٔ تأییدشده ساخته نشد.
- **اصلاح‌های دیداری پیش از تحویل:** تغییر `RNK-049` به `hero_bars`، فارسی‌سازی کامل زیرتیتر `RNK-086`، یکدست‌سازی `cm` روی `RNK-089`.
- **QA & آپلود:** `14.1–67.8 KB`، WCAG `7.45–17.85:1`، **۰ خطا و ۰ هشدار**. آپلود درایو **`1vHcEj9_sDZkIDXHzwL96TY0UNoh2YFaH`** (`1,402,838 B`، SHA-256 `ff576118aa4dea2695444c2b3ec8db7e9e16ec7b26e95997fc794567b3fb358d`). پیشرفت کل `DEBT-22`: **۹۹/۱۰۰ مقاله (۳۹۶/۴۰۰ WebP)**.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ ۶ (`glass3d` — ۸۰ WebP) → تکمیل ۱۰۰٪ `READY_IN_DB` (۹۰/۱۰۰ مقاله، ۳۶۰/۴۰۰ WebP)**

- ساخت `tools/infographics/batch6_data.py` و `batch6-data.json` برای ۲۰ مقالهٔ پایانی `READY_IN_DB` با استخراج مستقیم از `tourism_phase9.json`، `attractions.php`، `borders.php`، `rankings.php`، `county-sports.csv` و ۳۱ فایل `content-catalog/sports/provinces/*-football-born.csv`.
- **اصلاح‌های دیداری و دقت داده پیش از تحویل:** `RNK-019` (`"نیمی از ایران"` → `"حدود دوسوم کشور"` منطبق با **`۶۳٫۵٪`**)، `RNK-047` (کوتاه‌سازی `"صنایع دستی و هنرهای مردمی"` → `"صنایع دستی"` برای حذف برخورد متن با نوار افقی)، `RNK-074` (`=۲` برای تساوی سال ۲۰۲۳ `ارس (جلفا)`/`طبس` + برچسب `"ایران"` روی ردیف ۴)، `RNK-099` (حذف `SIS` انگلیسی داخل پرانتز زیرتیتر برای اصلاح bidi).
- **بچ ۶ (`RNK-018, 019, 020, 040, 047, 050, 058, 060, 064, 067, 074, 077, 078, 079, 080, 091, 094, 098, 099, 100` — `80` WebP):** `13.7–69.5 KB`، WCAG `6.09–17.66:1`، **۰ خطا و ۰ هشدار**. آپلود درایو **`1rSg7pK1i6SJHg1cCY3HmIjiHoYmaer-v`** (`3,271,156 B`، SHA-256 `fbcbfb0345de28be10e2498242db984933c38d93503e3e9d4987ce1417e40bfa`).
- پیشرفت کل `DEBT-22`: **۹۰/۱۰۰ مقاله (۳۶۰/۴۰۰ WebP — ۱۰۰٪ از ۹۰ مقالهٔ دارای داده زنده)**. باقی‌مانده: ۱۰ موضوع نیازمند دادهٔ بیرونی/تکمیلی (`RNK-030` + ۹ مورد `EXTERNAL_DATA_NEEDED`) و نگارش متن مقاله‌ها.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ ۵ (`glass3d` — ۸۰ WebP) → رسیدن به ۷۰/۱۰۰ (۲۸۰/۴۰۰ WebP)**

- ساخت `tools/infographics/batch5_data.py` با پارسر مستقیم `rankings.php` (۴۲۹ شهرستان و ۱۴ شاخص سرشماری ۱۳۹۵) + `tourism_phase9.json` + `county-sports.csv` + `county-welfare.csv`.
- رفع دیداری کنتراست برچسب بالاراست (`badge`) در `render_batch.mjs` (جابه‌جایی گوی‌های پس‌زمینه + رنگ `p.text`) و پشتیبانی `.php` و کلیدهای `tourism_phase9.json` در `qa_and_pack.py`.
- **بچ ۵ (`RNK-009, 010, 011, 015, 016, 017, 026, 029, 031, 032, 034, 035, 036, 037, 041, 042, 043, 044, 075, 093` — `80` WebP):** `13.5–64.4 KB`، WCAG `6.10–17.85:1`، **۰ خطا و ۰ هشدار**. آپلود درایو **`1y81aP4QmmqlFYZ7Zs279B-HCyh2KEFjb`** (`3,309,828 B`، SHA-256 `7ba08be1bf77c178287d28dfaea190680163756ae15232b9ee04487bd3e10185`).
- پیشرفت کل `DEBT-22`: **۷۰/۱۰۰ مقاله (۲۸۰/۴۰۰ WebP)**. گام بعدی: بچ ۶ (۲۰ مقاله باقی‌مانده `READY_IN_DB`).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ ۴ با استایل شیشه‌ای براق سه‌بعدی (`glass3d`) — عبور از نیمه راه ۵۰/۱۰۰ (۲۰۰/۴۰۰ WebP)**

- طبق دستور جدید مالک («زمینه کار شیشه‌ای براق و حس سه‌بعدی»)، موتور `tools/infographics/render_batch.mjs` به نسخه v2 (`glass3d`) ارتقا یافت: سایه عمق `feDropShadow`، کارت‌های شیشه‌ای با لبه درخشان `glRim` و انعکاس مورب `glSweep`، کره‌های شیشه‌ای شناور، شبکه پرسپکتیو سه‌بعدی، نوارهای براق استوانه‌ای و مدال‌های کروی سه‌بعدی.
- افزودن پشتیبانی CSV در `tools/infographics/qa_and_pack.py`؛ تبدیل ارقام `sub` به فارسی با `fa()` و حذف برچسب خالی «بیمارستان» در `RNK-081`؛ اعمال رتبه‌بندی مسابقه‌ای دقیق (`1=, 1=, 3, 4=, 4=, ..., 29=, 29=, 31`) در `RNK-027`.
- **بچ ۴ (`RNK-005, 022, 023, 024, 025, 027, 028, 046, 059, 065, 068, 070, 073, 081, 082, 083, 092, 095, 096, 097` — `80` WebP):** `12.9–68.9 KB`، WCAG `6.28–17.85:1`، **۰ خطا و ۰ هشدار**. آپلود درایو **`1EBG6t74i_1ub-kuye27ow2zJDQrPzrvM`** (`3,331,762 B`، SHA-256 `6f250cf0a078d5629e31cb89ed92d36ef743d79334a44a8c8bfd1fa8259bce7a`).
- پیشرفت کل `DEBT-22`: **۵۰/۱۰۰ مقاله (۲۰۰/۴۰۰ WebP)**. گام بعدی: بچ ۵.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل بچ ۳ (۶۰ WebP) و ساخت موتور قابل‌استفاده مجدد `DEBT-22` (جمعاً ۳۰/۱۰۰)**

- ساخت `tools/infographics/render_batch.mjs` (موتور ۶چیدمانی قابل‌استفاده مجدد برای همه بچ‌های آینده) و `tools/infographics/qa_and_pack.py` (QA خودکار + ساخت `preview.html` و ZIP).
- رفع قطعی باگ `hasArabic()` (جداکردن حروف از ارقام فارسی `U+06F0–U+06F9`) و گرهٔ مجزای `−` برای نمایش بی‌نقص دماهای منفی (`RNK-055: −۶٫۲°C`) و فاصله فارسی (`RNK-063: ۱٬۴۵۵ کیلومتر`) و جابه‌جایی برچسب سطح دریا روی `RNK-062`.
- **بچ ۳ (`RNK-012, 013, 014, 038, 039, 045, 055, 056, 057, 062, 063, 066, 069, 072, 076` — `60` WebP):** `10.5–67.7 KB`، WCAG `6.22–17.57:1`، **PASS**. آپلود درایو **`1ZEEBolQ_0wKxNPoHzEupDt3Z8senC59S`** (`2,015,977 B`، SHA-256 `79b4f9ab6df3fe7ecf5c9f2f4cca7b9a2b919ddc7961bc8482483bb927721bb3`).
- پیشرفت کل `DEBT-22`: **۳۰/۱۰۰ مقاله (۱۲۰/۴۰۰ WebP)**. گام بعدی: بچ ۴.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **تحویل پایلوت بچ ۱ (۲۰ WebP) و بچ ۲ (۴۰ WebP) پروژه اینفوگرافیک اول (`DEBT-22`)**

- ساخت `docs/ranking-articles/WRITING-AND-FILTER-STANDARD.md` (استاندارد ۱۲فیلتری گوگل + مشخصات ۴ سایز تصویر).
- راه‌اندازی موتور بومی RTL فارسی (`Sharp 0.35.6` / Pango + HarfBuzz + FriBidi + librsvg) با `Vazirmatn`/`Yekan` و لوگوی رسمی سرزمین آریان؛ رفع باگ معکوس‌شدن `text-anchor` در RTL `librsvg 2.63` و جداسازی اعداد `ltrNum` و `pctWord`.
- پایلوت بچ ۱ (`RNK-001, 004, 021, 033, 051` — `20` WebP، `12.8–60.8 KB`): ممیزی `qa_check.py` و بررسی چشمی ۱۰۰٪ PASS؛ آپلود درایو `1cyAP4-EKONky8pkQ3Ek848fLZTwjZZFM` (SHA `2fa298662be77a64b20ff22b6d2eb7cd0513c6bf1fced03c64631a48de6245f6`).
- بچ ۲ (`RNK-002, 003, 006, 007, 008, 052, 053, 054, 061, 071` — `40` WebP، `12.1–55.5 KB`): ممیزی `qa_batch2.py` و بررسی چشمی ۱۰۰٪ PASS؛ آپلود درایو `1Ntys_6dFLqirBQDvYIYfXtzcQDhtar5F` (SHA `9341f637232b73793b0daeee0a0e51ac5f55f2a45d160c8494a481580511833b`).
- پیشرفت کل `DEBT-22`: **۱۵/۱۰۰ مقاله (۶۰/۴۰۰ WebP)**. گام بعدی: بچ ۳.

## ۲۰۲۶-۱۲-۲۷ | **تحویل ۱۰۰ موضوع مقالهٔ رقابتی و رتبه‌بندی (`DEBT-22`) و پارک‌شدن `DEBT-06`**

- طبق چرخش راهبردی مالک (تمرکز ۱۰۰٪ روی رتبه‌بندی و مقایسهٔ استان‌ها و شهرستان‌ها، توقف تک‌جاذبه‌ها)، تمام ۴۴ شاخص زنده + منابع کمکی استخراج و ۱۰۰ مقالهٔ یکتا (`RNK-001`–`RNK-100`) با ۲۱ فیلد سئو ساخته و راستی‌آزمایی شدند (`content-catalog/ranking-articles/`).
- گوگل شیت مستقل ۱۰۰ ردیفی با تبدیل CSV فارسی (`topics-100-fa.csv`) ساخته شد: `1KtqpGevo4Uiki8txRg7g3qrgwmB5OOcex-5VFsIWC7Y`.
- دفترکل اصلی (`1QB3A-D_b7iStQreyAO04Pptl-8n3TcRHMC33YZc3Ofs`): `DEBT-06` ← `SUPERSEDED (PIVOT 2026-12-27)` / `PARKED`، ردیف ۳۰ **`DEBT-22`** ← `P0 — SOLE PRIMARY`، تب `۱۰۰_مقاله_رقابتی` (`1607033593`) با خلاصه و لینک شیت مستقل پر شد.
- Supabase (`yesseutgyatmxsaswghb`): جدول `public.ranking_article_topics` (۲۷ ستون، ۳ ایندکس، RLS فعال) ساخته شد و فایل `content-catalog/ranking-articles/seed_supabase.sql` (۱۰۰ ردیف دقیق) در مخزن قرار گرفت تا بدون خطر تایپ دستی با یک کلیک در SQL Editor اجرا شود. (خواندن مستقیم شیت `1KtqpGevo4Uiki8txRg7g3qrgwmB5OOcex-5VFsIWC7Y` از کانکتور `google_sheets` به‌دلیل محدودیت دامنهٔ OAuth `drive.file` رد شد.)

## ۲۰۲۶-۱۲-۲۶ | **`DEBT-05` بسته شد ✓ — تصاویر شاخص `516` دورود و `8086` آسیاب خرابه جلفا**

- تولید دو تصویر شاخص `WebP 800×600` با پس‌زمینهٔ طبیعت محوشده و نام فارسی واضح (`Vazirmatn Bold`، رندر شکل‌دهی‌شده RTL از الگوی `inc/og-card.php`) در مرکز قاب:
  - `tools/photos/files/owner-20261226-debt05/dorud.webp` (`12,484 B`، SHA `75165fb0…`، Drive `1KsE3rhXeSuYpxLnRsnc8MBAhALUXuy3H`).
  - `tools/photos/files/owner-20261226-debt05/asiab-kharabe-waterfall-jolfa.webp` (`15,580 B`، SHA `761afe50…`، Drive `1Fo7vTOoUNg35jUB5UxhoCzEx4NSiIcmh`).
- ثبت دسته `tools/photos/20261226-debt05-featured.json` + `README.md` در کامیت `472ac5a` (PR #559). `test_import_photos.py` و همهٔ چک‌های CI سبز (`52078589637`، `52078589632`، `52078582646`).
- به تأیید مالک `DEBT-05` در شیت `دفترکل_بدهی_سئو` (`C6:D6`، `I6:J6`) با وضعیت **`RESOLVED`** بسته شد. بدهی P1 بعدی: **`DEBT-06`** (۸ جاذبهٔ شاخص زیر ۶۰۰ واژه).

## ۲۰۲۶-۱۲-۲۶ | **نصب زندهٔ `2.55.10` و بسته‌شدن `DEBT-01` تأیید شد ✓**

- مالک نصب نسخهٔ **`2.55.10`** روی سایت زنده و پرداخت/بسته‌شدن **`DEBT-01`** را تأیید کرد. CI روی کامیت `c5963ec` (PR #559): `52021188342` (`Protect Critical Files` — `success`)، `52021188335` (`Build gates` PR — `success`)، `52021182640` (`Build gates` push — `success`)، `52021182570` (`Site probe` — `skipped`).
- بسته در `2.55.10`: `DEBT-01` (۵ ریدایرکت ۳۰۱ + بازنویسی خودکار `href` در `data/redirects.php` + گارد `tests/test-trust-bundle.php`) و اصلاح جزئی `DEBT-21` (`white-space: nowrap` روی `.sa-rank-method__table td code` در `assets/css/rankings.css`).
- آرشیو درایو (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`): `sa-delta-2.55.9-to-2.55.10.zip` (`1kjX5bPST_rsioQnqKGOr3l-or6njVha7`، `a596e7079637e65477a73bd72e0fec663fe7c83ce34ea4c994396a7e55065f1f`)، `sa-gp-child-2.55.10.zip` (`18HiIT2b8BeULwVJFQFdvnkMNgzuzUWZY`، `895895469fcd3b5c8d1244177c0fb4469046b542880a3ad2b06f6c009176ae4c`).
- `DEBT-04` (`collect.yml`) به‌دلیل تحریم گوگل/بینگ پارک شد. بدهی P0 بعدی: **`DEBT-05`** (`516` دورود و `8086` آبشار آسیاب خرابه جلفا).

## ۲۰۲۶-۱۲-۲۶ | **نصب زندهٔ `2.55.9` تأیید شد ✓**

- مالک نصب نسخهٔ **`2.55.9`** روی سایت زنده را تأیید کرد. CI روی کامیت `89053a8` (PR #559): `52006051295` (`Protect Critical Files` — `success`)، `52006051278` (`Build gates` PR — `success`، هر دو جاب سبز)، `52006045986` (`Build gates` push — `success`).
- نسخهٔ فعلی ثبت‌شده در حافظه: **`2.55.9`** (جایگزین `2.55.7` ترین‌ها در متادیتای نسخه؛ فایل‌های `inc/tarin-ha.php` و `assets/css/tarin-ha.css` بدون تغییر حفظ شدند).
- اقدامات باقی‌مانده: پاک‌سازی کش LiteSpeed/Cloudflare، Request Indexing در GSC، پایش CTR و رسیدگی به `DEBT-01`، `DEBT-04` و `DEBT-05`.

## ۲۰۲۶-۱۲-۲۶ | **ریلیز 2.55.9 — قلاب رتبه‌بندی و مقایسه در عنوان و متای شهرها و استان‌ها**

- افزودن `sa_seo_fa_digits()`، `sa_seo_ranking_hook()`، `sa_seo_city_rank_description()` و `sa_seo_province_rank_description()` در `inc/seo.php` + اتصال به `sa_seo_city_title()`، `sa_seo_province_title()`، `sa_seo_city_data_description()` و `sa_seo_description()` + به‌روزرسانی آرشیو استان‌ها و شهرستان‌ها.
- ارتقا به **`2.55.9`** (`style.css`، `functions.php`، `CHANGELOG.md`، `build.py`، `theme.patch`، `baselines/2.55.9.json`، `tests/test-seo-coord-archive-fixes.php`، `tests/test-seo-ranking-hooks-v2559.php`). `test_v01_and_build.py` سبز (`609 files`).
- آپلود درایو (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`): `2.55.7→2.55.9` (`1IGYEWKRV-evylqBBHbUs2YYeRLZT2lA-`، `75866142826aa2ec324e37639577c74f689475ab3da4e16e87f65d9230ddbd2c`)، `2.55.6→2.55.9` (`1r00qu_V8yLUtUjE48yVF_Z4RrlbMkAGP`، `27da5326868566f12de8729d0985f33f06557319c6fb22adf2d2b4982c57e7cb`)، `2.55.5→2.55.9` (`1SxztIlej1gwbccz4s-VWToMemeygpb16`، `fa1d7a937ee6559eebcf9747596287ceeb22f71608cd0b618aed9d83595ab28a`)، کامل (`1uHK-u47511z8iZBCCwr1Tj77yYUKHqTY`، `d05c2fc118cdc09ec33594daece3c12f525d20f0c9d3299467863164f825746b`).

## ۲۰۲۶-۱۲-۲۵ | **فهرست نهایی ورزش: راستی‌آزمایی کامل تمام شد — ۱۲۳ باشگاه، شیت‌های نهایی در درایو**

- **راستی‌آزمایی نهایی:** ترکیب لیگ برتر ۰۶–۱۴۰۵ (۱۸ تیم) و آزادگان ۰۶–۱۴۰۵ (۱۶ تیم) با جدول‌های رسمی/ویکی‌پدیا تطبیق داده شد — مطابقت کامل. مس شهربابک: صعود به‌عنوان نایب‌قهرمان آزادگان (ادعای قبلی «شکست نساجی در فینال» غلط بود) — کیومانfootball.csv و ردیف id 30 فایل یکپارچه اصلاح شد. مس رفسنجان: سقوط با حکم پلی‌آف (عدم حضور مقابل صنعت نفت آبادان، ۳۱ تیر ۱۴۰۵، ماده ۶۲) به ردیفش افزوده شد.
- **کاندیداها: ۶ از ۱۲ تأیید و ارتقا یافتند** (فولاد هرمزگان، شهرداری بندرعباس، آسمان گلستان، کشاورز رباط کریم، شاهین بجنورد، طلایی‌پوشان شاهرود) → فهرست ۱۱۷→۱۲۳. بنیان‌گذاری فولاد هرمزگان «نامشخص (حضور در جام حذفی از ۱۳۸۴)» شد (ادعای «دههٔ ۱۴۰۰» نقض). CANDIDATES بیلدر به ۶ مورد باز کاهش یافت (۵ تاریخی تهران RSSSF + آرارات ارومیه) و CSV کاندیداها بازتولید شد.
- **کرمانشاه:** شهاب کرمی → yes (ویکی‌پدیا؛ زادگاه اسلام‌آباد غرب)؛ کاوه رضایی نیازمند تأیید ماند (اختلاف منابع اسلام‌آباد غرب/گیلان‌غرب، کودکی در گیلان‌غرب) — به‌جای flip، یادداشت اختلاف منابع افزوده شد. البرز: نام «شهر آرکان البرز» در برنامهٔ رسمی هفتهٔ ۱ به سورس آرکا افزوده شد (نام باشگاه تغییری نکرد).
- **فایل‌های استانی هم‌گام شدند:** ۶ باشگاه تازه به ۶ فایل استان (+سورس قالب آسمان گلستان) اضافه شد؛ county-sports.csv ۶۴۱→۶۴۷ ردیف؛ data/sports.php = ۱۲۶ باشگاه deep-dive؛ پین گارد tests/test-sports-hub.php:112 → ۱۲۶. گاردها سبز (۳۱×۱۹، ۴۲۸ شهرستان، ۶۷ موضوع، ۱۲۳ باشگاه). تست‌های php-wasm سبز (sports-hub، analytics، seo-coord).
- **تحویل (درایو):** سه CSV نهایی با تبدیل خودکار به Google Sheet ساخته شدند: باشگاه‌ها (۱۲۳) `1FrxDOk2_xlF7zTqAABMssrPeoOfGorXTXuaLRelEN_c`، شهرستان‌ها (۶۴۷) `1sniG8ec2m50j0dTF9rBb_e3J8wQ25jHovrIKYRipMW0`، کاندیداهای باز (۶) `1EHqwhtLKfwp7ipVgUOl28lfiKPtWsYaQVvgS22o5yak` — در پوشهٔ `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`. خواندن از سمت Sheets برای حساب Drive مسدود بود (محدودیت میان‌کانکتوری مثل دور نخست) — صحت CSV ورودی با گاردها تضمین شد؛ سند راهنما (doc `1qjcejvqJ2Y92SmF078UHnFx-EJKmbsR2c6B2Fb-3Yto`) با خلاصهٔ نهایی + سه لینک append شد. مانیفست به‌روز شد.
- **وضعیت:** بچ محتوایی نهایی commit و PR می‌شود؛ نسخهٔ قالب هنوز 2.55.1 است (تغییر قالب فقط data/sports.php — با نصب دلتای بعدی یا انتشار، همراه می‌شود). ممنوعیت انتشار سایت پابرجا — تا تأیید مالک هیچ محتوایی روی سایت نمی‌رود.

## ۲۰۲۶-۱۲-۲۴ (شب) | **زنده 2.54.1 است — دلتای درست 2.54.1→2.55.1 ساخته و تحویل شد**

- **شواهد زنده (اسکرین‌شات مالک ۲۰:۱۹):** صفحهٔ sa-gp-delta «نسخهٔ بارگذاری‌شده: 2.54.1» نشان می‌دهد — مالک 2.54.1 را نصب کرده؛ حافظهٔ قبلی که «زنده 2.53.0» می‌گفت کهنه است. هشدار قرمز صفحهٔ دلتا یعنی «هش با فایل نمی‌خواند یا فایل از ۴ مگابایت بزرگ‌تر است».
- **دلتای درست برای نصب روی 2.54.1:** ۹ فایل (CHANGELOG.md، child.css+min، data/sports.php، functions.php، inc/activation.php، inc/analytics.php، inc/sports-hub.php، style.css) — ۳۶۲٬۸۷۴ بایت، درایو `1xrwQq1QhYcYQbATrxNcrsDZdqJOXorMY`، SHA-256 `d64cfe45e4e4327781b99c536828faadb3e6573d9d86460985ed15956b9067af`. شامل هاب ورزش 2.55.0 + GA4 روش الف 2.55.1. دلتای 2.53.0→2.55.1 (دیروز) روی 2.54.1 نصب نمی‌شود (هش فایل‌های قدیمی نمی‌خواند) — فقط بایگانی. ZIP کامل از سقف ۴ مگابایتِ صفحهٔ دلتا رد می‌شود و برای نصب دلتایی به‌کار نمی‌رود.
- **بیلد قطعی تأیید شد:** بازسازی ZIP کامل 2.55.1 در نشست تازه دقیقاً همان هش دیروز را داد (`975e2cd0…`) — baseline سازگار ماند.
- **پس از نصب:** پاک‌سازی کش LiteSpeed/Cloudflare؛ grep `G-VVY5879ZFG` ≥۱ و نبود `GTM-NQQNH38Z`/IDهای قدیمی؛ Realtime GA4؛ سپس جاب انتشار ورزش `20261223-02-sports-publish.json` (تأیید مالک در خود جاب ثبت است) + جاب تأیید فقط‌خواندنی.

## ۲۰۲۶-۱۲-۲۴ | نسخهٔ 2.55.1 — GA4 با gtag.js مستقیم (روش الف)

- کد GA4 `G-VVY5879ZFG` از `inc/analytics.php` با هوک `wp_head` (اولویت ۵) در همهٔ صفحات؛ روش ب (GTM) و کانتینر تداخلی و IDهای قدیمی در سورس قالب صفر؛ گارد تازه `tests/test-analytics.php` + گام build-gates. نسخه‌ها و baseline به 2.55.1 bumped. PR ‏#540 ادغام؛ CI سبز (php-wasm محلی هم سبز؛ ۴ تستِ نیازمند WP از قبل red محیطی بودند).
- دلتای 2.55.0→2.55.1 (۴ فایل) و پشتیبان 2.53.0→2.55.1 (۱۸ فایل) + ZIP کامل در Drive؛ هش‌ها در پیام تحویل. زنده هنوز 2.53.0؛ نصب دستی مالک؛ تأیید پس از نصب: کش، grep، Realtime.

## ۲۰۲۶-۱۲-۲۴ | فاز عمیق استان‌ها: البرز، فارس، گیلان

- البرز: ۳ باشگاه (فرد البرز آزادگان، آرکا البرز لیگ دسته دوم، بهمن کرج منحل ۱۳۷۹)، ۱ متولد (علی کریمی کرجی)، ۲ رکورد نیازمند تأیید شهر (تکواندو زندی/حاجی‌موسایی/ولی‌زاده، اسکیت یاحقی). سایپا از ۱۳۹۴ برگشته تهران (در فایل تهران).
- فارس: ۴ باشگاه (فجر سپاسی لیگ برتر، برق شیراز و شایان دیزل لیگ دسته دوم، پیام مخابرات منحل)، ۴ متولد (غلامحسین و امیرحسین پیروانی شیراز، افشین پیروانی کازرون، امید روانخواه فیروزآباد)، ۳ رکورد (هادی چوپان سپیدان مستر المپیا ۲۰۲۲، غلامرضا فرخی شیراز طلای جهان ۲۰۲۵/۱۴۰۵، محمدمهدی کشتکار داراب برنز جهان ۲۰۲۵).
- گیلان: ۹ باشگاه (ملوان لیگ برتر، سپیدرود/داماش/چوکا لیگ دسته دوم، شهرداری آستارا/پاس رشت/سینا کلاچای/شهرداری ماسال/شهرداری فومن لیگ دسته سوم)، ۳ متولد (فروزان رشت، رحیم‌زاده خمام، همرنگ خشکبیجار)، ۴ رکورد (محمود نامجو، آرمین هادی‌پور، محمد رهبری، علی آقامیرزایی). گیلان در ۱۴۰۵–۱۴۰۶ تیمی در آزادگان ندارد.
- `football-clubs.csv` ← ۱۰۸ باشگاه؛ `county-sports.csv` ← ۵۸۶ سطر (۹۱ شهرستان)؛ کاندیداها ← ۱۸؛ `check_new_goals.py` سبز. بخش‌های سه استان به سند راهنمای Docs اضافه شد.

## ۲۰۲۶-۱۲-۲۴ | فاز عمیق استان‌ها: خوزستان، آذربایجان شرقی، خراسان رضوی

- خوزستان: ۱۳ باشگاه (۳ لیگ برتر، ۲ آزادگان، ۲ لیگ دسته دوم)، ۵ متولد (مظلومی/شجاعی آبادان، ایرانپاک مسجدسلیمان، کعبی/حلوایی اهواز)، ۱۱ رکورد ورزشی. پنج شهر المپیک پاریس ۲۰۲۴ ثبت شد (بهبهان، دزفول، اندیمشک، ایذه، گتوند). نفت اهواز و شهرداری بندرماهشهر از کاندیداها به باشگاه تأییدشده منتقل شدند.
- آذربایجان شرقی: ۷ باشگاه (تراکتور لیگ برتر، کاراگستر شبستر آزادگان با خرید امتیاز مس سونگون در اردیبهشت ۱۴۰۵، رخش خودرو لیگ دسته دوم — ارتقا از کاندیدا)، ۵ متولد تبریزی، ۶ رکورد (کرمی میانه، هادی/یوسف‌زاده/پیرجهان تبریز، مس سونگون ورزقان).
- خراسان رضوی: ۶ باشگاه، همهٔ سطوح پایین/منحل (استان در ۱۴۰۵–۱۴۰۶ تیم فوتبال ملی ندارد)، ۲ متولد مشهدی (عنایتی، قوچان‌نژاد)، ۴ رکورد (محمدنژاد جوان طلای جهان ۲۰۲۶، جاوید، استقلال مشهد والیبال، دائم‌پناه فوتسال).
- `football-clubs.csv` ← ۱۰۲ باشگاه؛ `county-sports.csv` ← ۵۷۶ سطر (۸۶ شهرستان)؛ کاندیداها ← ۱۸؛ `check_new_goals.py` سبز. بخش‌های سه استان به سند راهنمای Docs اضافه شد.

## ۲۰۲۶-۱۲-۲۴ | فاز عمیق استان‌ها: تهران و اصفهان

- تهران: ۱۹ باشگاه (معرفی و بازیکنان معروف)، ۱۳ بازیکن متولد تهران، ۱۷ رکورد ورزشی جهانی/سطح استان. لیگ برتر ۱۴۰۵–۱۴۰۶ فقط استقلال، پرسپولیس، پیکان؛ آزادگان: هوادار، نیروی زمینی، آریو، سایپا. تصحیحات زادگاه: مظلومی (آبادان)، موحد (بابلسر)، نوشاد عالمیان (بابل)، نجمه خدمتی (بیرجند).
- اصفهان: ۷ باشگاه (سپاهان، ذوب‌آهن، سپاهان ب، ذوب‌آهن ب، رضوانی، سپاهان نوین، پلی‌اکریل)، ۲ بازیکن متولد استان (نویدکیا، حاج‌صفی)، ۱۴ رکورد (وزنه‌برداری لنجان، تکواندو، کشتی، والیبال، فوتسال بانوان، هندبال). سپاهان ب/ذوب‌آهن ب/رضوانی از کاندیداها خارج شدند؛ سپاهان نوین ۱۳۸۳ و ساختارش در ۱۴۰۵–۱۴۰۶ به سپاهان ب تغییر کرد.
- `football-clubs.csv` ← ۹۹ باشگاه؛ `county-sports.csv` ← ۵۶۳ سطر؛ کاندیداها ← ۲۱؛ `check_new_goals.py` سبز. بخش‌های تهران و اصفهان به سند راهنمای Docs اضافه شد.

## ۲۰۲۶-۱۲-۲۴ | ورزش شهرستان‌ها — دور نخست (Google فقط)

- یکپارچه‌سازی فوتبال: ۶۵ → ۹۴ باشگاه؛ ستون `county_slug` برای همه؛ ۲۹ باشگاه تاریخی اضافه شد (دارایی، عقاب، آرارات، ایران‌جوان بوشهر، شهرداری اردبیل، اتکا گرگان، شهاب زنجان، اترک بجنورد، نفت و گاز ایلام …). `county-sports.csv` (۵۴۲ سطر) و `sports-vocabulary.csv` (۳۲ رشته)؛ ۲۴ نامزد تأییدنشده جداگانه. `tools/build_sports_first_pass.py` (idempotent)؛ `check_new_goals.py` سبز.
- دور نخست در Drive: ۴ Sheet (football-clubs، county-sports، candidates، vocabulary) + سند راهنمای Docs؛ مانیفست در `content-catalog/sports/google-first-pass-manifest.json`. شیت خالیِ چندزبانهٔ اولیه به‌صورت پوسته باقی مانده (اتصال Sheets آن را می‌بیند، Drive نه) و سند Docs از دید Drive مخفی است — هر دو در مانیفست ثبت شدند.

## ۲۰۲۶-۱۲-۲۴ | نسخهٔ ۲.۵۴.۱ — فوتر تخت

- زیرمجموعه‌های رتبه‌بندی از فوتر حذف شد (`sa_2026_footer_explore()` لینک ساده؛ `footer.php` و `footer-home.php` تخت)؛ آکاردئون‌های هدر دست‌نخورده ماند. PR ‏#536 → ‏`fa87668`؛ دلتا ‏`e9390ee6…` و ZIP کامل ‏`bd4df085…` در Drive. زنده هنوز ۲.۵۳.۰ است؛ نصب دستی مالک.

## ۲۰۲۶-۱۲-۲۴ | هاب رتبه‌بندی ۲.۵۳.۰

- هر بخش `/rankings/` برگهٔ فرزند جدا با لینک مخصوص گرفت: `inc/rankings-hub.php` (رجیستری، شورت‌کد، نوار لینک متقابل، فیلتر `the_content`)؛ ناوبری پنجم؛ پیش‌نویس خودکار در فعال‌سازی؛ انتشار با جاب `20261224-rankings-hub-sections-2.53.0.json` پس از نصب.
- دلتای ۲.۵۲.۲→۲.۵۳.۰ ‏(۸ فایل، ‏`34f05c27…`) و پشتیبان ۲.۵۲.۱→۲.۵۳.۰ ‏(۲۴ فایل، ‏`5f7820ab…`)؛ ZIP کامل ‏`50681973…`. تست‌های rankings/hub/lfs با php-wasm سبز.
## ۲۰۲۶-۱۲-۲۳ | **درس تأکیدی مالک (دائمی): لینک دانلود فقط Drive/GitHub + هش در کدباکس**

- لینک دانلود هر تحویل همیشه از Google Drive (یا GitHub Release) باشد؛ لینک sandbox برای مالک کار نمی‌کند و تحویل نیست. هش SHA-256 همیشه در کدباکسِ جدا کنار لینک بیاید. مالک: «هر بار دارم میگم اینو» — قاعده در هر نشست و هر تحویل تکرار شود.
- ثبت‌شده به‌عنوان تلهٔ ۱۱ در همین فایل (§۲) و `[LEARN-20261223-01]` در `.memory/wiki/learnings.md`.

## ۲۰۲۶-۱۲-۲۳ | **نصب ایجنتی روی بیلد GP ناممکن ساختاری است؛ دلتای 2.52.1 آمادهٔ نصب دستی از صفحهٔ پوسته**

- **یافتهٔ ساختاری:** مسیر `theme-update` ایجنت روی سایت زنده جواب نمی‌دهد، چون `theme.patch` خط `'inc/github-updater.php'` را از بیلد GP حذف کرده و کلاس `SA_GitHub_Theme_Updater` هرگز بار نمی‌شود (`sa_agent_no_updater`، همان خطای ۱۵ و ۱۷ دسامبر). مسیر رسمی GP صفحهٔ «به‌روزرسانی پوسته» (`admin.php?page=sa-gp-delta`، کلاس `SA_GP_Delta`) است: آپلود دلتا + SHA-256 ← پیش‌نمایش ← نصب با پشتیبان فایل‌های تعویض‌شده و دکمهٔ بازگشت. این مسیر دستی/ادمین است.
- **سه تلاش نصب (هر سه بی‌تغییر روی سایت ماندند):** ‏-01 مکث ۹۰ ثانیه‌ای میزبان روی GET وضعیت؛ ‏-03 پشتیبان ابری در ۱۵۰۰ ثانیه تمام نشد و کار پیش از لمس قالب ایستاد (run ‏51321919481)؛ آن پشتیبان روی سرور ادامه یافت و کامل شد، چنان‌که تلاش -04 از دروازهٔ پشتیبان رد شد و به `sa_agent_no_updater` خورد. **نتیجه: پشتیبان کامل موفق تازه روی سرور موجود است.**
- **نسخهٔ 2.52.1** (روی 2.52.0 + تاریخ جلالی ویجت پیش‌نویس در `inc/setup.php` + مخرج امتیاز آزمونک در `inc/rankings-tourism.php:825`؛ baseline ‏`2.52.1.json` ‏۶۰۳ فایل): دلتا از 2.51.1 فقط ۵ فایل (236,909 بایت، SHA-256 ‏`9d09946dad92da0c6aff66b99a225cbc2aee23ac64350a8388f5dd248979a8d8`) و ZIP کامل (28,751,248 بایت، SHA-256 ‏`c019e7245c5360985567a9ce87b5863301d93ab225afd2db3e1baa0`) در پوشهٔ درایو `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`: دلتا `1hc1ad_v97k4kyImi1Rz3NkCJG-b0TA0A`، ZIP ‏`1AnE2WsHbGboMby-gCtOguA4itnJsDqkW` (+ فایل‌های `.sha256`). Release ‏`sarzaminaryan-child-v2.52.1` منتشر شد. PR ‏#523 ادغام (‏`0819f748`).
- **قدم بعدی (تنها گام دستی):** مالک در پیشخوان ← سرزمین آریان ← به‌روزرسانی پوسته: فایل `sa-delta-2.51.1-to-2.52.1.zip` + هش بالا ← «بررسی و نمایش تغییرات» ← «پشتیبان‌گیری و نصب اصلاحیه». بازگشت: همان صفحه ← «بازگردانی فایل‌ها». پس از نصب، جاب تأیید `20261223-05-theme-2.52.1-verify.json` (ping + probe، فقط‌خواندنی) دیسپچ و نتیجه خوانده می‌شود؛ سپس سطر CHANGELOG زنده و گزارش عملکرد. جاب‌های `-01` تا `-04` نتیجه دارند و هرگز دوباره دیسپچ نشوند.
- **ممیزی فرانت‌اند:** ۳۷ اسکرین‌شات (۱۳:۰۹ تا ۱۳:۳۹) دیده شد؛ ایراد بحرانی نبود. یافته‌های جزئی در پیوست `docs/visual-audit/WORK-MAP-2026-12-23.md` (چسبیدن دو پیوند در حریم خصوصی، مخرج آزمونک — در 2.52.1 اصلاح شد — راهنمای رنگ نقشه).

## ۲۰۲۶-۱۲-۲۳ | **timeout نصب 2.52.0 روی میزبان + اصلاح کلاینت wp-agent + جاب تلاش مجدد**

- **رخداد:** در run ‏51318471334 اولین درخواست نصب (`GET /theme-update` وضعیت) بیش از ۹۰ ثانیه روی میزبان مشترک مکث کرد و کلاینت قطع شد؛ **هیچ تغییری روی سایت انجام نشد**. کار وضعیت‌خوانی ‏`20261223-02` ‏(run ‏51320224211) ثابت کرد: نسخهٔ زنده **2.51.1**، هر سه probe ‏200 با عنوان. یعنی سرور هرگز وارد نصب نشد (نه خطای PHP قالب، نه نصب نیمه‌کاره).
- **PRهای ادغام‌شده به main:** ‏#519 (‏`c5750db`، قالب 2.52.0) ← Release ‏`sarzaminaryan-child-v2.52.0` منتشر شد (ZIP ‏28,881,930 بایت + هش) و گیت‌های ساخت همان کامیت سبز شدند؛ #520 (‏`cf934fa`، جاب وضعیت)؛ #521 (‏`1359ada`، اصلاح کلاینت + جاب تلاش مجدد).
- **اصلاح `tools/wp-agent/wp_agent.py`** (کامیت `dd4db08`): ‏`Client.call` پارامتر `timeout` گرفت (پیش‌فرض ۹۰ ثابت)؛ GET وضعیت پیش از نصب ۳۰۰ ثانیه؛ POST نصب ‏`THEME_INSTALL_TIMEOUT_SECONDS=900`؛ پس از خطای شبکه روی POST، آشتی خودکار: هر ۳۰ ثانیه `GET /ping` تا نسخهٔ برابر `expected` شود یا بودجهٔ ۶۰۰ ثانیه تمام شود. `JournalledClient` هم timeout را عبور می‌دهد. دابل‌های تست در `test_wp_agent_jobs.py` به‌روز شدند؛ هر سه فایل تست wp-agent محلی سبز.
- **درس دیسپچ:** گیت «build gates for this exact commit» تا سبز شدن گیت‌های همان کامیت ادغام روی main پاسخ red می‌دهد — دیسپچ نصب فقط بعد از سبز بودن گیت همان SHA (رخداد run ‏51319679463).
- **قدم بعدی:** سبز شدن گیت‌های ‏`1359ada` ← دیسپچ `tools/wp-agent/jobs/20261223-03-theme-2.52.0-console-retry.json` (پشتیبان کامل ← نصب 2.52.0 ← کش ← probe ← بازگشت 2.50.32) ← خواندن `results/20261223-03…json` و تأیید ping ‏`theme=2.52.0` ← خط CHANGELOG زنده + گزارش عملکرد. جاب‌های ‏`-01` و `-02` نتیجه دارند و هرگز نباید دوباره دیسپچ شوند.

## ۲۰۲۶-۱۲-۲۳ | **نقشهٔ کار ممیزی بصری و قالب 2.52.0 کنسول مدیریت پیشخوان؛ دلتا با هش در درایو**

- **نقشهٔ کار:** `docs/visual-audit/WORK-MAP-2026-12-23.md` — ترتیب فازها از پیشخوان تا صفحات سایت، روال ثابت «اول پشتیبان کامل، بعد تغییر با نسخهٔ بالاتر، قابل بازگشت با دلتا و هش»، و اینکه بخش‌های اصلی وردپرس دست‌نخورده می‌مانند. اجازهٔ مالک (همین نشست): تغییر استانداردِ تأییدشده با پژوهش پس از پشتیبان بدون پرسش تکمیلی انجام و گزارش عملکرد تحویل شود.
- **قالب 2.52.0** (در `inc/setup.php`، بدون دستکاری هسته و فایل‌های محافظت‌شده): چهار ویجت پیشخوان (وضعیت محتوا و تازه‌ترین پیش‌نویس‌ها با تاریخ جلالی، رده‌بندی‌ها و دسته‌ها با شمار زنده، مشارکت مردمی در انتظار بررسی، ابزارهای نگهداری)؛ منوی «سرزمین آریان» با حذف سلامت محتوا، پوشش شهرستان‌ها، بازیابی تصاویر، شبکه‌های اجتماعی، ربات تلگرام و مهاجرت راهنماها از منو (صفحه‌ها فعال‌اند، پیوند در ویجت ابزارها)؛ صفحهٔ تازهٔ «رده‌بندی‌ها و دسته‌ها» (`sa-taxonomies`)؛ ستون «مادر» و اقدام «افزودن زیردسته» در فهرست دسته‌ها. ویجت‌های اختصاصی پنهان‌شده فقط برای شناسه‌های همین کنسول، «قالب و مخزن» و گزارش رشد دوباره نمایان می‌شوند.
- **تاکسونومی‌های زنده:** `province_tax` ‏۳۱ سلسله‌مراتبی (ویرایش فقط مدیر کل)، `attraction_type` ‏پیکربندی ۱۲ و زنده ۱۷ سلسله‌مراتبی، `travel_season` ‏۴ و `travel_budget` ‏۳ و `travel_duration` ‏۴ تخت، `accommodation_type` رزرو و ثبت‌نشده. زیردسته فقط در دو تاکسونومی سلسله‌مراتبی ممکن است.
- **بسته و هش:** ZIP کامل `sa-gp-child-2.52.0.zip` (28,750,953 بایت، SHA-256 `86c9e6ce809dba8b55cbb0077d6cc7ad16aae99ec814b64d924732a8134a215b`)، دلتا از 2.51.1 فقط ۴ فایل (225,345 بایت، SHA-256 `42420d2193a27c9f93c9b160b30d5ad3bcad7acdd86c2ce28923e54456f8f603`)؛ baseline ‏`2.52.0.json` ‏(۶۰۳ فایل)، baseline ‏2.51.1 دست‌نخورده. در درایو پوشهٔ تحویل‌ها: دلتا `1VykmFCseeOa4CoPz9E9BfSe9aDv1e2-6`، ZIP کامل `1f1drqzw6jgyRCIa3HdtrMY_plQXOcWwl` (MD5 هر دو کنار فایل‌ها با `.sha256`).
- **آزمون:** build و `test_v01_and_build` سبز (V01/V02 و تطابق baseline ‏۶۰۳ فایل)، سینتکس PHP با parser سبز، `check_new_goals.py` و `build_topics.py --check` سبز. `test-delta.py` در این محیط به‌خاطر نبود ZIP آرشیوی قدیمی اجرا نشد (محیطی، ربطی به این تغییر ندارد).
- **گیت:** کامیت‌های `f6cbb0f` (نقشه)، `1de88e5` (قالب 2.52.0)، `8c11ee0` (کار نصب) روی PR ‏#519 پوش شد. کار نصب آماده در `tools/wp-agent/jobs/20261223-01-theme-2.52.0-console.json`: پشتیبان کامل UpdraftPlus ← نصب Release ‏2.52.0 ← کش ← probe ‏`/` و `/rankings/` و `/city/isfahan-city/` ← بازگشت به 2.50.32 در خرابی (بازگشت اصلی با دلتای آرشیوی 2.51.1).
- **قدم بعدی:** سبز شدن CI ‏PR #519 ← ادغام ← ساخت Release ‏2.52.0 ← dispatch کار نصب از main ← گزارش نتیجه از `results/`. روی سایت هنوز چیزی نصب نشده است.
- **فازهای باقی‌مانده:** هدف‌های جدید ۴ فاز (۳ تا ۶)؛ ممیزی بصری در فاز ۱ (پیشخوان) در حال استقرار است و بقیهٔ صفحه‌ها به ترتیب نقشه کار می‌آیند.

## ۲۰۲۶-۱۲-۲۳ | **باندل هدف‌های جدید پوش شد (PR #519) و پیش‌نویس هفت مقالهٔ فاز ۲ آماده شد**

- **باندل:** فایل `new-goals-foundation.bundle` از پوشهٔ `qwe` در درایو دانلود شد؛ SHA-256 آن (`07b05e916b…e30e`) و `git bundle verify` تأیید شد. هر ۱۰ کامیت روی پایهٔ `d3d126a` بدون squash، بدون بازنویسی تاریخچه و بدون force با fast-forward وارد شد و HEAD باندل دقیقاً `e82394d` ماند. چون نشست روی شاخهٔ `arena/7da9c44c-s-a-1` قفل است، همان شاخه پوش شد و PR #519 به `main` باز شد. **ادغام با مالک است** و ادغام، انتشار پوسته را هم اجرا می‌کند.
- **CI باندل:** هر سه چک اصلی PR سبز شدند: `Persian lint + county template + photo rules` (۲m۱۴s)، `check-protected-files` و `Build county pages`؛ دو چک site probe طبق روال skip شدند. چهار آزمون محیطی قبلی (`font-loading`، `guide-hub`، `internal-links`، `og-card`) در همین گیت سبز یا در دامنهٔ آن پوشش داده شدند و خطای واقعی تازه‌ای در CI نبود.
- **فاز ۲:** هفت پیش‌نویس تازه در `docs/new-goals/articles/` ساخته شد (موضوع‌های ۱، ۲، ۳، ۲۴، ۴۱، ۴۹، ۵۰)؛ همهٔ عددها از `content-catalog/new-goals/province-data.csv` و `football-clubs.csv` آمده‌اند. مقالهٔ ۲۴ با بیکاری تابستان ۱۴۰۵ بازنویسی شد (نه بهار ۱۴۰۴)، مقالهٔ ۴۱ تناقض مس سرچشمه، بهمن کرج و ملوان را با جای درست هر باشگاه رفع کرد و مقاله‌های ۴۹ و ۵۰ با بیکاری تابستان ۱۴۰۵ به‌روز شدند. وضعیت این هفت موضوع در `topics.csv` از `ready` به `draft` رفت و در `docs/new-goals/ROADMAP.md` فاز ۲ «پیش‌نویس‌ها آماده؛ درون‌ریزی و انتشار با مالک» ثبت شد. **هیچ مقاله‌ای روی سایت نرفته و `wp-agent` اجرا نشده است.**
- **بررسی فاز ۲:** `check_new_goals.py` و `build_topics.py --check` سبز؛ ابزار WXR هر ۱۳ پیش‌نویس را می‌خواند؛ لینک داخلی تکراری و عبارت ممنوع در بدنهٔ هفت متن تازه صفر است.
- **محدودیت باز:** منابع مقالهٔ ۴۱ (فوتبال) در پایان پیش‌نویس فقط نام منبع آمده و لینک کامل مقاله‌ای ندارد؛ پیش از انتشار، مالک آن‌ها را تکمیل و بازبینی می‌کند.
- **قدم بعدی:** مالک PR #519 را ادغام کند و پیش‌نویس‌های مقاله‌ها را بازبینی و درون‌ریزی کند؛ سپس فاز ۳ (فوتبال و ورزش).
- **فازهای باقی‌مانده از هدف‌های جدید:** ۴ فاز (۳ تا ۶)؛ نوشتن فاز ۲ تمام شد و درون‌ریزی و انتشارش با مالک است.

## ۲۰۲۶-۱۲-۲۳ | **پوستهٔ 2.51.1 روی سایت زنده نصب شد؛ پوشهٔ `qwe` در درایو ساخته شد**

- **گواه نصب:** تصویر پیشخوان مالک در ۲۰۲۶-۱۲-۲۳ ساعت ۱۳:۵۶، پیام «نسخهٔ 2.51.1 نصب شد». نسخهٔ قبلی سایت `2.50.32` بود. عبارت «نسخهٔ بارگذاری‌شده: 2.50.32» در همان صفحه از درخواست پیش از جایگزینی است و با باز کردن دوبارهٔ صفحه باید `2.51.1` شود.
- **تأییدنشده:** پاک‌شدن کش LiteSpeed و ظاهر صفحه‌ها پس از نصب.
- **مقاله‌ها:** به درخواست مالک پوشهٔ `qwe` در درایو ساخته شد (`1pQN6za_KEm9U5AeYzBylgpUVjx3auW1S`). سند یکپارچهٔ وضعیت، مقاله‌های ۶۱ تا ۶۶، `articles-61-66.xml` و `new-goals-foundation.bundle` (برای ارسال این شاخه به GitHub) در آن است. روی سایت هنوز مقاله‌ای وارد نشده است.
- **مبنای دلتای بعدی:** `tools/gp-release/baselines/2.51.1.json`.
- **قدم بعدی:** درون‌ریزی پیش‌نویس‌ها و بازبینی مالک، ارسال شاخهٔ `arena/new-goals-foundation-s-a-1` به GitHub، سپس فاز ۲.
- **فازهای باقی‌مانده از هدف‌های جدید:** ۵ فاز (۲ تا ۶).

## ۲۰۲۶-۱۲-۲۲ | **تحویل دلتای 2.51.1 و پیش‌نویس مقاله‌های ۶۱ تا ۶۶**

- **درخواست مالک:** دلتای قابل نصب با هش در Drive، ثبت کار در حافظهٔ گیت‌هاب، آغاز نوشتن مقاله‌ها.
- **تحویل:** دو دلتا به `2.51.1` (از `2.50.32` و از `2.50.31`) و ZIP کامل؛ شناسه‌ها، هش‌ها و روش نصب: `docs/live-site/theme-2.51.1-articles-61-66-delivery-2026-12-22.md`.
- **نوشته‌شده:** شش پیش‌نویس در `docs/new-goals/articles/`؛ `tools/new_goals_wxr.py` از آن‌ها فایل درون‌ریزی وردپرس می‌سازد (`DEC-20261222-05`). پوسته تغییری نکرد.
- **تأییدنشده:** نسخهٔ نصب‌شده روی سایت و نصب `2.51.1`. هیچ مقاله‌ای روی سایت نیست.
- **قدم بعدی:** نصب دلتا، درون‌ریزی پیش‌نویس‌ها و بازبینی مالک؛ سپس فاز ۲ (به‌روزرسانی ۷ مقالهٔ آماده).
- **فازهای باقی‌مانده از هدف‌های جدید:** ۵ فاز (۲ تا ۶)؛ نوشتن فاز ۱ تمام شد و انتشارش با اجازهٔ مالک است.

## ۲۰۲۶-۱۲-۲۲ | **هدف‌های جدید: دسته با انتشار مقاله، ثروت و فقر شهرها، پزشک و درمان (پوستهٔ 2.51.1)**

- **درخواست مالک:** دسته فقط با انتشار مقاله ساخته شود؛ دادهٔ شهرها و استان‌های ثروتمند و کم‌درآمد، شهرهای درمانی، پزشک، تولید سرانه و سپرده؛ بستن ابهام باشگاه‌ها.
- **انجام‌شده:** مدل v1.5 و پوستهٔ `2.51.1`؛ `county-welfare.csv` (۴۲۸ شهرستان)، `medical-cities.csv`، ۶ ستون تازه در `province-data.csv`؛ موضوع‌های ۶۱ تا ۶۷؛ هر ۲۱ ابهام فوتبال بسته شد. نقشهٔ راه: `docs/new-goals/ROADMAP.md`.
- **محدودیت داده:** اطلس رفاه برای شهرستان و سال‌های ۱۳۹۵ تا ۱۳۹۷ است؛ سپردهٔ بانکی، درآمد خانوار و تخت بیمارستان ۳۱ استان را کامل ندارند.
- **روی سایت زنده چیزی نصب یا منتشر نشده است.** قدم بعدی: ادغام شاخه، نصب `2.51.1`، سپس فاز ۱ (مقاله‌های ۶۱ تا ۶۶ به‌صورت پیش‌نویس).
- **بسته‌شده:** بیکاری، تورم، مساحت و اطلاعات پایه؛ دوباره پیگیری نشود.

## ۲۰۲۶-۱۲-۲۲ | **پایهٔ هدف‌های جدید: دسته‌های رتبه‌بندی، ورزش و فوتبال + دادهٔ ۳۱ استان (پوستهٔ 2.51.0)**

- **درخواست مالک:** پایهٔ هدف‌های جدید (داده، نقشهٔ راه، دسته‌ها) آماده شود؛ مقاله‌ها بعداً نوشته شوند. قاعدهٔ تاریخ: دوره‌ای که منبعش هر ۳۱ استان را دارد (`DEC-20261222-01`).
- **انجام‌شده:** ۲ دستهٔ مادر و ۹ زیردسته (مدل v1.4، `inc/topics.php`، `topic-hub.php`)؛ بیکاری تابستان ۱۴۰۵؛ `content-catalog/new-goals/` شامل دادهٔ ۳۱ استان، منابع، ۶۰ موضوع و ۶۵ باشگاه؛ نقشهٔ راه `docs/new-goals/ROADMAP.md`؛ پوستهٔ `2.51.0`.
- **آزمون محلی:** `validate`، ۶۷ آزمون `irangeo`، `check_new_goals.py`، بیلد پوسته و ۵۳ از ۵۷ آزمون PHP سبز. چهار آزمون (`font-loading`، `guide-hub`، `internal-links`، `og-card`) پیش از این تغییرها هم در این محیط (php-wasm) اجرا نمی‌شدند؛ نتیجهٔ آن‌ها با CI است.
- **روی سایت زنده چیزی نصب یا منتشر نشده است.** قدم بعدی: بازبینی و ادغام PR، نصب `2.51.0`، سپس فاز ۱ (به‌روزرسانی ۷ مقالهٔ آماده به‌صورت پیش‌نویس).
- **فازهای باقی‌مانده از هدف‌های جدید:** ۶ فاز (۱ تا ۶).

## ۲۰۲۶-۱۲-۲۱ | تشخیص و بازسازی سیستم کاری افزونهٔ گزارش رشد (v1.1.0) + اتصال collector موجود به snapshot و ریلیز داده

- **تشخیص مستند از کد واقعی v1.0.0 در Drive:** تک‌فایل PHP با `REPORT_JSON` هاردکد (گزارش ۲۰۲۶-۱۲-۱۶، GSC تا ۲۰۲۶-۱۲-۰۶)، فقط سه هوک (`wp_dashboard_setup`، `admin_menu`، `admin_enqueue_scripts`)، بدون settings/options/network/cron و بدون این‌که سورسش در مخزن باشد؛ به‌روزرسانی فقط با ویرایش کد و نصب دوباره ممکن بود. راهنمای ساخت Secretها از قبل در Drive موجود بود و نام‌های استانداردش (`GOOGLE_SERVICE_ACCOUNT_JSON`، `GSC_SITE_URL`، `GA4_PROPERTY_ID`، `BING_SITE_URL`، `BING_API_KEY`) مبنای کار قرار گرفت.
- **کشف مهم:** `scripts/collect.py` و ورک‌فلوی هفتگی `collect.yml` از قبل در مخزن بودند ولی به افزونه وصل نبودند و گزارش hostname نداشتند. به‌جای collector موازی، همان مسیر کامل شد: افزودن `ga4-hostnames.csv` به `collect_ga4` (شکست جزئی ایزوله)، تبدیل‌گر تازهٔ `tools/seo-analytics/snapshot_from_reports.py` (تجمیع GSC/GA4/Bing + ممیزی عمومی sitemap از `public_audit` + ۸ قاعدهٔ راهکار با شاهد)، و قدم‌های دانلود snapshot قبلی/اعتبارسنجی/انتشار ریلیز `growth-data-latest` داخل `collect.yml`.
- **افزونه در مخزن:** `wp-content/plugins/sarzamin-growth-dashboard/` شامل PHP ‏v1.1.0 (داده از `data/snapshot.json` یا آپشن اعتبارسنجی‌شده؛ Settings API با فید قفل‌شده به `api.github.com/repos/sarzaminaryan-arch/S.A.1/...`؛ دریافت/ایمپورت/ریست با nonce+capability؛ notice ترنزینتی؛ لینک تنظیمات در فهرست افزونه‌ها)، JS ‏v1.1 (بخش‌های بینگ/راهکار/تازگی + گارد بخش خالی + fallback رندر)، CSS افزوده، `uninstall.php`، `readme.txt`، راهنمای مالک `README.md`، تست مستقل و کلاس به‌روزرسان مشترک افزونه‌ها. ورک‌فلوی ریلیز افزونه و بیلدر ZIP هم اضافه شد.
- **QA:** تست collector سبز با فیک hostname جدید؛ ۵ تست تبدیل‌گر سبز شامل نبود query/secret در خروجی و رفتار `OK(0)`؛ harness نود روی هر دو snapshot (bundled و تازهٔ فیکسچر) سبز؛ `node --check` و py_compile سبز؛ هر چهار PHP با php-parser نود PARSE-OK. مرز گواه: باینری PHP و دسترسی زنده به APIهای گوگل/بینگ در سندباکس نبود؛ اجرای runtime افزونه و fetch واقعی در GitHub Actions/سایت مالک تأیید می‌شوند.
- **محدودیت ثبت‌شده:** دستگاه/کشور در collect.py نیست پس بخش مخاطب snapshot تازه خالی است؛ جمع GA4 از breakdown و غیر یکتا برچسب‌دار است؛ ایندکس از نمونهٔ عمومی sitemap است نه Page Indexing. روی سایت زنده هیچ نصب/تغییری انجام نشد.

## ۲۰۲۶-۱۲-۲۰ | تحویل نهایی Stage 1–4 «WP Persian Extractor»: reconcile shallow، commit/push، PR #515 مرج، ZIP/Drive و package smoke

- **Reconcile گیت:** وضعیت واقعی اولیه HEAD `3a781e5` و کل محصول untracked بود؛ `git ls-remote` همان شاخه را روی Stage 1 `ba2d761e6c2c1855d2fa8547c47e51bd3bc6d2a7` نشان داد. پس از backup و `fetch --deepen=50`، ancestry ثابت شد و ref/index هم‌تراز شد. hash پیش/پس ۹۴۸ فایل کاری یکسان بود. **Deviation صریح:** از `git reset --mixed` غیرمخرب استفاده شد، اگرچه ترجیح ثبت‌شده «بدون reset» بود؛ هیچ clean/hard reset یا ازدست‌رفتن byte فایل رخ نداد و این انحراف برای نشست‌های بعد ثبت می‌ماند.
- **Commit/PR/CI:** با stage صریح مسیرها (نه `git add -A`) commit `5c06a47916f73e05d429071a57e66173cc0a0ef3` ساخته و پوش شد؛ ۳۷ مسیر تغییرکرده و در نهایت ۳۸ فایل محصول tracked شدند. vendor و deliverables وارد commit نشدند. PR #515 ساخته و با merge commit `5c060f089f44471d60b1ba3a4c021cf0ece09f1c` مرج شد. اجرای `50818597339` و `50818706486` هر دو نهایتاً `success` شدند؛ wait اولیه فقط با `timeout 180` انجام شد و `gh run watch` استفاده نشد.
- **خطاهای harness/فرآیند این نوبت:** اجرای مجدد suite قدیمی با rc=127 متوقف شد چون `/tmp/wp-pe-run-stage4-suite.sh` در sandbox تازه نبود؛ `@php-wasm/node@3.0.54` دوباره نصب و به‌جای ادعای rerun، package smoke تازه ساخته شد. assert موقت نام `zipstream/zipstream` را اشتباه داشت و به نام واقعی `maennchen/zipstream-php` اصلاح شد؛ محصول تغییر نکرد. شمارش اولیهٔ stage هم ۳۷ مسیر تغییرکرده بود نه ۳۹ و gate پیش از commit اصلاح شد. trailing space متن رسمی OFL حفظ و از diff-check سایر مسیرها مستثنا شد تا hash رسمی لایسنس تغییر نکند.
- **ZIP:** `deliverables/wp-persian-extractor-1.0.0.zip` با ۹۳۴ فایل و `17,058,077` بایت ساخته شد؛ ریشهٔ استاندارد، vendor portable، فونت‌ها و TCPDF metrics دارد. CRC و تطابق byte-to-byte همهٔ ورودی‌ها با محصول مرج‌شده سبز ماند. SHA-256 `75bae5a8c1351a71208e8cf15176143c3404ee01a594ba7ca262262ffb071950` و MD5 `b663d7cde27afe6868f77a2f996a9b11`.
- **Drive:** ZIP با ID `1RK_3k78XqreuPXTcAVTaMDiGnqvdaNh5` و checksum با ID `1utJL48nPYe5tN8xda6tE-1gDyqGrQtfA` آپلود شد. visibility `PRIVATE`، owner حساب متصل مالک، size/MD5 منطبق و checksum دانلودشده دقیقاً برابر SHA-256 محلی بود. دسترسی عمومی اضافه نشد.
- **Package QA تازه:** runner جدید روی محتوای استخراج‌شده از ZIP با `package_smoke_rc=0` پاس شد؛ `php_token_parse_files=715`، XLSX `8,074` بایت/دو شیت با read-back، PDF `56,601` بایت با signature/EOF و `vazirmatn_fallback_warning=""`. static gate نسخهٔ `1.0.0`، هفت package، سه hash فونت/OFL، JS و diff-check (به‌جز OFL رسمی) سبز بود. suite قبلی Stage 2/3/4 با `suite_rc=0` پاس شده بود ولی به‌دلیل نبود runner موقت، اجرای مجدد آن ادعا نمی‌شود.
- **منبع کامل:** builder موقت جدید سند را از ۳۲ مسیر متنی بازتولید و read-back مستقل انجام داد؛ همهٔ blockها exact بودند. حجم نهایی `234,687` بایت و SHA-256 `1fe04d91ba7260661466bd066acb20536adc01285fde5bbc24d6319078f44252`. Drive ID سند `1y1oZgvcPGQhe_J0FcchCQBl5abFnPPi3` و checksum `1pHpOANPBUlZ3RcxnICBCY4QvsB15dDHM`؛ هر دو private و MD5 منطبق‌اند.
- **مرز و قدم بعدی:** هیچ نصب/live-site action انجام نشده و WordPress واقعی، مرورگر، Excel، visual shaping فارسی PDF و error_log سایت verify نشده‌اند. مالک با پشتیبان ZIP را جایگزین کند و افزونهٔ قدیمی را اول حذف نکند. سپس پرامپت Stage 5 را بفرستد؛ Stage 5/6 شروع نشده و **دو مرحله باقی مانده است**.
- `SESSION-STATE.md`، `current.md`، `hot.md`، `roadmap.md`، `stack.md`، `decisions.md`، `bugs.md`، `learnings.md`، `patterns.md` و `github-refs.md` نیز با همین outcome به‌روز شدند.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor `4/6` مرج/تحویل و **۲ مرحله باقی‌مانده (5 و 6)**.

## ۲۰۲۶-۱۲-۲۰ | Stage 4 «WP Persian Extractor»: XLSX/PDF/داشبورد/Composer کامل و suite نهایی سبز؛ بدون تحویل بسته یا Stage 5

- helper و exporterهای XLSX/PDF ساخته و اصلاح شدند؛ Vazirmatn Regular/Bold رسمی با OFL و متریک TCPDF اضافه شد. PhpSpreadsheet `2.4.10` و TCPDF `6.11.4` به‌همراه پنج وابستگی transitive در manifest/lock/vendor portable تثبیت شدند. ZipStream `3.1.2` به‌دلیل نیاز PHP 8.2 رد و `3.1.0` نگه داشته شد. fallback در نبود Vazirmatn از DejaVu Sans با هشدار فارسی استفاده می‌کند و نبود libraryها fatal نمی‌سازد.
- settings/view/CSS برای چهار فرمت و دو action تحلیل کامل شد. preview فقط summary و selections را پنج دقیقه در transient همان کاربر نگه می‌دارد و raw rows ذخیره نمی‌کند. analysis JSON کلید `data` ندارد. required fields در handler merge می‌شوند و کارت یازدهم `posts_without_category` اضافه شد؛ تست edge با fields=`post_id,title` و fixture محتوادار pages سبز است.
- مشکلات فرآیند/کد ثبت‌شده: regex گستردهٔ DOTALL شش extractor را خراب کرد و با exact-boundary recovery از `coding.patch` جبران شد؛ contract لیست‌محور `get_fields()` دوباره exact به baseline برگشت. خطای harness مقایسهٔ ZIP magic با single-quote نیز با double-quote رفع شد و محصول برای آن تغییر نکرد. explicit root version `1.0.0` خطای Git guessing/proc_open Composer در PHP-WASM را رفع کرد؛ content-hash نهایی `7eae54478a27dd2d2d2d5fafd0708fce` است.
- نتیجهٔ اجرای نهایی (`suite_rc=0`): lint ۷۱۵ PHP و parser مستقل ۲۳ فایل؛ Stage 2 `posts=10 pages=1 meta=2 links=3 multi_types=7`؛ Stage 3 `json_types=7 csv_rows=3 summary_keys=11 multi_csv_rows=3`؛ XLSX `15645` بایت/۸ شیت؛ PDF `87155` بایت/۱۵ صفحه/۱۲۱ نوشته/chunks `50/50/21`؛ fallback `128609`؛ preview `metrics=11 raw_rows_stored=no` و fallback تک‌نوع `required_content+categories=ok`؛ analysis JSON `1654` بایت؛ dashboard `cards=11 formats=4 analysis_buttons=2`؛ admin XLSX `8121` و PDF `56283` بایت با magic/MIME/length/security ordering و error log خالی. PO `156` occurrence/`124` msgid و Composer validate/dry-run نیز سبز بودند (فقط warningهای documented).
- `readme.txt` و PO به‌روز و `deliverables/wp-persian-extractor-stage4-source.md` با ۳۲ code blockExact ساخته شد؛ SHA-256 سند `6d8e1b5a9508cdf8b3c91e8f7758dea541e41734a12a123049a7ca77b574cf6a`. سند و نمونه‌های `/tmp` جایگزین تست real WP/Excel/browser/visual PDF نیستند.
- `SESSION-STATE.md`، `current.md`، `hot.md`، `roadmap.md`، `stack.md`، `decisions.md`، `bugs.md`، `learnings.md`، `patterns.md`، `github-refs.md` و همین لاگ هم‌زمان به‌روز شدند. HEAD `ba2d761`؛ Stage 2/3/4 uncommitted/unpushed؛ no Stage 5/commit/push/ZIP/Drive/release/workflow/live change.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `4/6` کد و QA محلی، **۲ مرحله باقی‌مانده (5 و 6)**.

## ۲۰۲۶-۱۲-۲۰ | مرحله ۳ «WP Persian Extractor»: CSV/JSON، analyzer، فرم هفت‌تب و دانلود admin-post کامل و QA محلی سبز

- interface و exporterهای CSV/JSON، `WP_PE_Analyzer` و `WP_PE_Export_Handler` ساخته شد. `class-plugin.php` exporterها را با glob خودکار بار می‌کند، handler را می‌سازد و `admin_post_wp_pe_export` را ثبت می‌کند. نسخهٔ bootstrap/readme/ترجمه به `1.0.0` رسید تا با `meta.version` خواسته‌شده یکی باشد.
- CSV از `php://temp` و `fputcsv(..., $delimiter, '"', '')` استفاده می‌کند؛ BOM، تنظیم `,`/`;`، برچسب‌های فارسی مشترک با checkboxها، join `|`, formula-injection defense و union `_type` برای multi پیاده شد. JSON با `json_encode` و flags موردنیاز به‌همراه HEX/UTF-8 substitute ساخته شد. sanitize در exporter و format-aware انجام می‌شود؛ raw echo فقط پس از sanitize و برای حفظ فرمت فایل است.
- Analyzer همهٔ ۱۱ کلید را عددی برمی‌گرداند؛ avg بر اساس `strlen` محتوای posts/pages دارای content است. Handler ورودی تکی، لیست و associative selections را normalize می‌کند، single را با `manager.extract` و multi را با `extract_multi` اجرا می‌کند و content/filename/mime برمی‌گرداند. نام فایل با `sanitize_file_name` ساخته می‌شود.
- `class-admin-settings.php` تنظیم delimiter و دادهٔ تب را recursive sanitize می‌کند. `settings-page.php` برای هر تب فیلدهای واقعی Manager و فیلترهای مرتبط را با nonce و دو submit دکمه می‌سازد؛ CSS واکنش‌گرا و logical/RTL است. دانلود به JavaScript وابسته نیست.
- تست دانلود ابتدا warning واقعی `preg_match(): Unknown modifier '$'` را به‌دلیل delimiter `#` در regex MIME نشان داد. delimiter به `~` تغییر کرد و اجرای مجدد محتوا، Content-Type، Content-Disposition، Content-Length، nosniff، robots و `exit` را سبز کرد. ثبت کامل در `BUG-20261220-02`.
- اجرای نهایی: `php-parser` و PHP 8.1 `TOKEN_PARSE` روی ۱۹/۱۹؛ Stage 3 behavior `ALL TESTS PASSED` + `json_types=7 csv_rows=3 summary_keys=11 multi_csv_rows=3`؛ seven views، integration/hook، direct download و admin-download همه سبز؛ Stage 2 regression `posts=10 pages=1 meta=2 links=3 multi_types=7`. پس از هر اجرا error log خالی بود. `git diff --check` و ABSPATH ۱۹/۱۹ سبز. نمونه‌ها در `/tmp/wp-pe-tests/stage3-sample.{csv,json}` ساخته و اعتبارسنجی شدند و وارد Git نشدند.
- محدودیت: stub/PHP-WASM جای WordPress واقعی، Excel فارسی، مرورگر واقعی و error_log سایت را نمی‌گیرد. مراحل ۲ و ۳ روی شاخهٔ جاری uncommitted/unpushed هستند؛ no commit/push/ZIP/Drive/release/tag/workflow/live change. کد کامل ۱۲ فایل + نمونه JSON و CSV سه‌خطی در پاسخ نهایی تحویل شد؛ Stage 4 منتظر تأیید صریح مالک است.
- `SESSION-STATE.md`، `current.md`، `hot.md`، `roadmap.md`، `stack.md`، `decisions.md`، `bugs.md`، `learnings.md` و همین لاگ هم‌زمان به‌روز شدند.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `3/6` کد و QA محلی، ۳ مرحله باقی‌مانده.

## ۲۰۲۶-۱۲-۲۰ | مرحله ۲ «WP Persian Extractor»: ده فایل کامل، auto-loader و QA رفتاری سبز (بدون commit و بدون مرحله ۳)

- نه فایل درخواست‌شده (interface، هفت extractor و manager) ساخته و `includes/class-plugin.php` با manager getter و بارگذاری خودکار `class-*.php` به‌روز شد. فهرست صریح `require_once` به‌دلیل نقض قاعدهٔ «class تازه + manager registration فقط» با auto-loader جایگزین شد. هیچ تولید فایل، UI یا extraction hook اضافه نشد.
- runner موفق از الگوی موجود مخزن استفاده کرد: `@php-wasm/node@3.0.54`، PHP 8.1.34 با DOM، `emscriptenOptions: { processId: 1 }` و `createNodeFsMountHandler()` + `php.mount()`؛ مسیرهای host مستقیماً داخل WASM mount شدند.
- نتیجهٔ نهایی: `ALL TESTS PASSED` + `posts=10 pages=1 meta=2 links=3 multi_types=7`؛ سپس `ALL TESTS PASSED` + `Plugin bootstrap and extractor auto-loading OK`؛ `ERROR LOG EMPTY AFTER BOTH RUNS`. همهٔ فیلترهای اعلام‌شده، field list دقیق، ورودی نامعتبر، alias و هفت خروجی `extract_multi` پوشش یافت. `TOKEN_PARSE` خود PHP 8.1 و `php-parser` هر ۱۴ فایل را قبول کردند و `git diff --check` سبز بود. Query args با منبع رسمی WordPress 6.4 تطبیق شد.
- محدودیت صریح: stubs جای WordPress واقعی را نمی‌گیرند؛ فعال‌سازی/integration و `error_log` واقعی سایت تأیید نشده‌اند. مرحله ۲ روی `arena/4faa0c39-s-a-1` uncommitted است؛ no ZIP/Drive/release/tag/workflow/live change. کد کامل + نمونهٔ manager در پاسخ نهایی تحویل شد؛ اکنون انتظار تأیید مالک برای مرحله ۳.
- `SESSION-STATE.md`، `hot.md`، `roadmap.md`، `current.md`، `decisions.md`، `bugs.md`، `learnings.md` و همین لاگ هم‌زمان به‌روز شدند.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `2/6` کد و QA محلی، ۴ مرحله باقی‌مانده.

## ۲۰۲۶-۱۲-۲۰ | مرحله ۱ «WP Persian Extractor» پس از توقف مسیر گیتهاب، از گوگل درایو تحویل شد

- کامیت `ba2d761` با ۹ فایل افزونه و حافظهٔ همان نشست روی `arena/4faa0c39-s-a-1` کامیت و پوش شد. آپلود release asset از محیط با `EOF` در `uploads.github.com` ناموفق بود؛ API اصلی نیز آپلود asset را پشتیبانی نکرد. ریلیز عمومی یا تگ ساخته نشد؛ draft خالی `490070075` باقی ماند. پیشنهاد workflow متوقف شد و هیچ فایل workflow ساخته نشد.
- با دستور بعدی مالک مسیر تحویل به گوگل درایو تغییر کرد. ابتدا جستجوی همنام صفر نتیجه داشت؛ سپس ZIP از `HEAD:wp-persian-extractor` داخل `deliverables/` ساخته و ساختار ۹فایلی و سلامت آرشیو بررسی شد. این مسیر با `.gitignore` مستثنا است و ZIP کامیت نشد.
- `google_drive:upload_file` موفق بود. خواندن نهایی `get_file` شناسه `1z6WRXcanSXeTjy-KNz0ZTL3pLm0Neu7o`، حجم ۸٬۲۳۲ بایت و MD5 `add03df429c098eaee44c29d95a3b120` را عیناً مطابق فایل محلی تأیید کرد. SHA-256 نهایی `8c4f507328a4ff131d830485ae9959d4012ffff3103c9c8621a60b953d0900d4` است.
- [دانلود مستقیم](https://drive.google.com/uc?id=1z6WRXcanSXeTjy-KNz0ZTL3pLm0Neu7o&export=download) · [نمایش Drive](https://drive.google.com/file/d/1z6WRXcanSXeTjy-KNz0ZTL3pLm0Neu7o/view?usp=drivesdk). visibility برابر `PRIVATE` و owner حساب متصل مالک است؛ هیچ دسترسی عمومی اضافه نشد.
- `SESSION-STATE.md`، `hot.md`، `roadmap.md`، `current.md` و همین لاگ هم‌زمان به‌روز شدند. مرحله ۲ شروع نشده و تغییر سایت زنده انجام نشده است.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `1/6`.

## ۲۰۲۶-۱۲-۲۰ | مرحله ۱ «WP Persian Extractor» پیاده‌سازی و تحویل شد

- ۹ فایل درخواست‌شده در `wp-persian-extractor/` ساخته شد؛ فقط اسکلت، فعال‌سازی جدول لاگ، منو و صفحهٔ تنظیمات RTL با هفت تب و Settings API. هیچ موتور استخراجی اضافه نشد.
- بازبینی کد: نوع callback فیلتر `admin_body_class` از آرایه به رشته اصلاح و اعمال کلاس RTL به screen افزونه محدود شد تا warning و اثر جانبی در سایر صفحات پیشخوان ایجاد نشود؛ capability در `render_page` و دو فاصلهٔ `PRIMARY KEY  (id)` برای `dbDelta` اضافه شد.
- PHP CLI موجود نبود؛ npm package موقت `php-parser` خارج از مخزن نصب و سینتکس هر ۵ فایل PHP با موفقیت parse شد. این آزمون جایگزین runtime وردپرس نیست و فعال‌سازی/عدم warning روی سایت باید توسط مالک تأیید شود. `gh run watch` استفاده نشد.
- `SESSION-STATE.md`، `hot.md`، `roadmap.md` و همین لاگ هم‌زمان به‌روز شدند. وضعیت: منتظر تأیید مالک؛ مرحله ۲ شروع نشده است.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `1/6` تحویل‌شده.

## ۲۰۲۶-۱۲-۲۰ | معرفی پروژهٔ «WP Persian Extractor» دریافت و تأیید شد (بدون کد)

- خوانش اجباری `SESSION-STATE.md` → `.memory/wiki/hot.md` → `.memory/wiki/roadmap.md` و `AGENTS.md` انجام شد؛ ۱۰ تلهٔ ممنوعه رعایت شد؛ `gh run watch` استفاده نشد؛ بدون اسکن اضافه و بدون تولید مقاله.
- پرامپت معرفی افزونهٔ وردپرس فارسی/RTL «WP Persian Extractor» (۶ مرحله) دریافت شد؛ طبق «وظیفهٔ فعلی» هیچ کدی نوشته نشد و فقط تأیید کوتاه فارسی ارسال شد؛ منتظر ارسال مرحله ۱ از سوی مالک.
- به‌روزرسانی هم‌زمان `SESSION-STATE.md`، `.memory/wiki/hot.md`، `.memory/wiki/roadmap.md` و همین لاگ انجام شد.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۲۰ | **هیروهای بخش‌های اصلی با پالت مینیمال (رتبه‌بندی مستثنا) — نصب `2.50.30` طبق گزارش مالک؛ QA مستقل باز**

- درخواست مالک: یکدست‌سازی هیروی تصویر مرجع برای بخش‌های اصلی؛ سفید حدود ۷۰٪، خاکستری روشن، کهربایی و سرمه‌ای، مینیمال؛ صفحهٔ رتبه‌بندی مستثنا.
- `m3.css`/`m3.min.css`: هیروهای آرشیو شهرستان/استان/دیدنی، جست‌وجو، هاب راهنما، راهنماهای مقاله، داشبورد نقشه و هیروی صفحهٔ «ترین‌ها»؛ `home.css`: هیروی صفحهٔ نخست (پشتیبانی تم تیره حفظ شد). selector هیروی رتبه‌بندی اضافه نشد؛ قاب عکس‌محور صفحات تکی حفظ شد. نگهبان طراحی در `test-design-2026.php`.
- هم‌زمان اصلاح ریسپانسیو مرحلهٔ قبل در `child.css`/`child.min.css` و تست overflow نگه داشته شد.
- QA ساخت: minifier `--check` و `git diff --check` سبز؛ PHP/browser اجرا نشد. نسخهٔ `2.50.30` ساخته شد؛ دلتا (۸ فایل، 342,614 B، SHA-256 `a10186cebeaf935569a8fbd36162ea1d44971549ae05a33ec5c4958bb7e91633`) و فایل هش در Drive تحویل شدند (ZIP ID `1vTjiqkKG-X-RBsQbCleyUXwur4nA7nyw`, checksum ID `1eDdNzYzaRK4zwrHitvEU4t_NzDydCjfe`). مالک اکنون نصب به‌روزرسانی‌ها را روی سایت زنده گزارش کرده؛ تأیید مستقل نسخه/ظاهر پس از نصب هنوز اجرا نشده.
- شرح ثبت انتشار و گام پروب read-only: `docs/live-site/theme-2.50.30-live-status-2026-12-20.md`.

## ۲۰۲۶-۱۲-۱۹ | **چیپ‌های کلمه‌ای به‌جای کارت‌های کادردارِ شهرستان‌ها (single-city + archive-city) + نسخه `2.50.27 → 2.50.28` تحویل شد**

- **درخواست مالک (۳ اسکرین‌شات):** نام شهرستان‌های هم‌استانی و لیست شهرستان‌های استان که هر نام در کادر بزرگ است → **مدل کوچک کلمه‌ای** مثل چیپ‌های فیلتر صفحهٔ استان (نمونهٔ موجود در سایت).
- **`single-city.php`:** گرید کارت‌های `sa-card-linked` + زیرنویس + `sa-stretched-link` حذف → `<ul flex flex-wrap gap-2>` با چیپ‌های `px-3 py-1.5 text-sm font-bold` هم‌شکلِ چیپ‌های v2.50.1؛ پیشوند «شهرستان » حذف؛ «بدون توضیح»؛ `data-sa-relation` + `#neighbor-counties-section` پابرجا. (marquer `grid-cols-4` تکی نبود → جایگزینی با python روی حلقهٔ `foreach ( $sa_siblings ...`).)
- **`archive-city.php`:** کارت‌های `sa-city-hub-chip` (تیتر+زیرنویس+فلش) → چیپ فقط با نام خام؛ **هر چهار `data-sa-hub-*` حفظ** (فیلتر پهنه/استان/جست‌وجو/شمارنده‌های `sa-2026.js`)؛ زیرنویس به `title` آنکر؛ `is-capital` با رنگ برند + وزن ۸۰۰. `child.css`: بلوک `.sa-city-hub-chip` به حداقل رسید (رنگ از utility های sa-2026)؛ ردهای `__sub/__arrow/...` حذف؛ `child.min` بازتولید.
- **نگهبان:** `test-design-2026` — دو assert تازه جایگزین assert قدیمی stretched-link شد؛ **درس:** assert باید متن منبع PHP را عیناً بگیرد (echo داخل attr باعث FAIL اول شد). ۵۲ سبز / ۴ محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build`، `git apply --check` سبز؛ php-wasm وسط نشست دوباره پاک شد → نصب مجدد.
- **دست‌نخورده:** «شهرهای هم‌استانی» بالای منابع و آکاردئون بخش‌های شهرستان جدا هستند؛ `archive-province` کلاس چیپ ندارد.
- **تحویل:** `2.50.28` (پنج نقطهٔ نگهبان + پچ؛ CHANGELOG تم/ریشه؛ `baselines/2.50.28.json` ۵۹۹ فایل)؛ دلتا **`sa-delta-2.50.27-to-2.50.28.zip`** (**۷ فایل**: `CHANGELOG.md`, `archive-city.php`, `assets/css/child.css`, `assets/css/child.min.css`, `functions.php`, `single-city.php`, `style.css`؛ `328,834` B، MD5 **`e00777e42ef4cd246d79b87cb57642c8`**، SHA-256 **`cfd00042e0fea9992fa9f011b3433d6570c28741465f0fd7b044d56dd8979999`**) در درایو **`1a8rxaqRQ5T65jbVCD34NfmjVwuCZl2oT`** (MD5-تأیید؛ `.sha256` `1NtRNgVEhqLEBOq0La6Oyzm5esDhz32pi`، `.md5` `1u2YmVyxsPkOEst8PCw-sjfCZQWpn7M2k`)؛ ZIP کامل `28,726,251` B، SHA-256 **`a2dee40b66e606067ded00faab37c2a54f155915c928da97c95f26190d1c5df0`**، درایو `18hYIlUzAv7NzzfE2PzL3-hb8dxWFO6ZI`.
- **نکات ادامه:** دلتای 2.50.27 (محتوی m3 + inc/toc.php) اگر نصب نشده با هم لازم است؛ PR `arena/e34f795e-s-a-1` ← `main`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب: پوستهٔ inline در `inc/toc.php` (سرور دارای CSS کهنه) + نسخه `2.50.27` و دلتای `2.50.26 → 2.50.27` تحویل شد**

- **بازخورد مالک (اسکرین‌شات ۱۸:۵۹):** «فهرست فقط مونده... بقیه درست شدند» — کارت شناسنامه حذف‌شده (PHP نصب شده) ولی TOC هنوز قرص قرمز/نوار تیرهٔ قدیمی.
- **ریشه‌یابی:** کد مخزن صفر قانون قرمز/تیره برای TOC دارد؛ enqueue با `filemtime` cache-bust است؛ پس **CSSِ سرور کهنه مانده** (نصب دستی PHP را اعمال کرده ولی `m3.min.css`/`child.css` قدیمی‌اند یا CDN کوئری را نادیده می‌گیرد) — HTML تازه است چون کارت رفته.
- **راه‌حل (2.50.27):** `sa_toc_head_skin()` در `inc/toc.php` روی `wp_head` (اولویت ۳۰) → `<style id="sa-toc-skin">` با تعریف‌های بلوک «۱۹» **+ `!important`** (قاب `2px #14161a`، سطح سفید، خط `#d4d4d8`، چیپ `#f4f4f5`، تیتر بدون قرص، آیکون بدون پس‌زمینه، لینک/شماره مشکی، فوکوس مشکی، `overflow:hidden` + `border-radius:0` روی summary) — با همان فرایند نصب `single-province.php` می‌رسد و روی هر CSS کهنه‌ای می‌نشیند. گیت: singular + enabled + بدون `_sa_no_toc` + `sa_toc_post_types` (شامل guide).
- **نگهبان:** بند ۸ `test-toc` چهار assert تازه (`id="sa-toc-skin"`، `border:2px solid #14161a!important`، `background:#fff!important`، ثبت `add_action` روی `wp_head`)؛ ۵۲ سبز / ۴ محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build`، `git apply --check` سبز؛ php-wasm سندباکس جدید پاک بود → نصب مجدد.
- **نسخه/ساخت:** `2.50.27` در پنج نقطهٔ نگهبان + ۴ رشتهٔ پچ؛ CHANGELOG تم/ریشه؛ `baselines/2.50.27.json` (`599` فایل).
- **تحویل:** دلتا **`sa-delta-2.50.26-to-2.50.27.zip`** (**۶ فایل**: `CHANGELOG.md`, `assets/css/m3.css`, `assets/css/m3.min.css`, `functions.php`, `inc/toc.php`, `style.css`؛ `240,792` B، MD5 **`9584e525fa026d63eece6fef31ae9c70`**، SHA-256 **`286ab9192ef4ad63b8e6845d38944b148fea1d67a0d32a4cc9aaaae2795a024e`**) در درایو **`18WUSEJ8m6ILK248fQTZTo5upVAn4GRBT`** آپلود و MD5-تأیید شد (`.sha256` `187asXwa8UyQ_-_wF58ZSPuHY6pbBkhrP`، `.md5` `11ke9_RUBpejP5PKorz_4McM58y752alU`)؛ ZIP کامل `sa-gp-child-2.50.27.zip` (`28,725,426` B، SHA-256 **`f026643f3856f3607a3abd70be86e9efa5becc75b8932efe59745d48e43a4f55`**، MD5 `b07d31ba3cf24bd2df26fcd3eb070a4e`) درایو `1530IBeO8WbR90QGJKCM33LjTsx-ALacI`.
- **نکات ادامه:** پاسخ = ریشهٔ مشکل (CSS کهنه) + نصب دلتا + refresh سخت/پاک‌سازی CDN + `m3.min.css` را هم جایگزین کند؛ PR `arena/aff94a9f-s-a-1` ← `main`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب: قاب مشکی/طوسی مینیمال + حذف کارت شناسنامهٔ ۳۱ استان + نسخه `2.50.26` و دلتای `2.50.25 → 2.50.26` تحویل شد**

- **درخواست مالک (۳ اسکرین‌شات):** فهرست مطالب ساده/سبک/سفید/مینیمال ولی ناحیهٔ دورش واضح با **قاب مشکی و طوسی**؛ و در صفحهٔ استان‌ها چون اطلاعات کلیدی تمیز زیر تیتر می‌آید، کارت «شناسنامه و داده‌های کلیدی استان» از هر ۳۱ استان حذف شود. اسکرین‌شات‌ها ظاهر قدیمیِ زنده (نوار تیره/قرص قرمز از نسخهٔ نصب‌نشده) را نشان می‌دهند.
- **فایکس TOC:** بلوک «۱۹» انتهای `m3.css` — بازتعریف `--sa-toc-amber*` به `#14161a`/`#f4f4f5` (همهٔ کاربردهای var خودکار خاکستری/مشکی) + قاب `border: 2px solid #14161a`، خط `#d4d4d8` زیر نوار خلاصه، تیتر بدون قرص، چیپ/هار `#f4f4f5`، فوکوس مشکی؛ فونت/۴8px/`overflow-wrap` دست‌نخورده؛ `m3.min.css` بازتولید.
- **حذف کارت شناسنامه:** `single-province.php` — div `lg:col-span-5` (خطوط ۱۲۴–۱۹۹) با assert عمق حذف، ستون محتوا ← `lg:col-span-12`؛ **یادداشت سرشماری زیر نوار رتبه جابه‌جا شد** با `sa_2026_census_note( sa_fa_digits( (string) $sa_pop_year ), true )` تا پین‌های `test-rankings.php:832` و `test-design-2026.php:251` بدون تغییر تست سبز بمانند.
- **`theme.patch`:** پچ در کپی موقتِ build اعمال می‌شود و سمت قدیمش باید با درخت کاری یکی باشد؛ دو هنک `@@ -157`/`@@ -166` داخل کارت حذف‌شده → **۱۷ خط از پچ حذف** (هنک `@@ -89` «به‌روزرسانی: <time>» ماند)؛ `git apply --check` سبز. php-wasm سندباکس جدید پاک بود → نصب مجدد `@php-wasm/node`.
- **تست/نسخه:** بند ۸ `test-toc` به‌روز (قاب مشکی + خط طوسی + چیپ خاکستری + نبودِ کارت + بودِ census note)؛ ۵۲ سبز / ۴ محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build`، پروتکل ۷/۷؛ `2.50.26` در پنج نقطهٔ نگهبان + `theme.patch`؛ CHANGELOG تم/ریشه؛ `baselines/2.50.26.json` (`599` فایل).
- **تحویل:** دلتا **`sa-delta-2.50.25-to-2.50.26.zip`** (**۶ فایل**: `CHANGELOG.md`, `assets/css/m3.css`, `assets/css/m3.min.css`, `functions.php`, `single-province.php`, `style.css`؛ **`239,255` B**، MD5 **`445372e17eb97f5608cd9f0ffdecd1c8`**، SHA-256 **`8b0f41f59b2ff9c0e4a391694b8a5a64e0574bcc24de748c5f25242f77d976b2`**) در درایو **`1zYRpv5XhKT_O6AKh3aUgNb1UX1URjp2z`** آپلود و MD5-تأیید شد (`.sha256` `1whQc-1jibEgtr9osCwiU0MJPjbv28siD`، `.md5` `1G02WErwFdvYpbuTTQql010OqtH-MhF1e`)؛ ZIP کامل `sa-gp-child-2.50.26.zip` (`28,723,804` B، SHA-256 **`1fbb8685a2672e94a5876809ca492e3649eb6533563b46c89fb4d64f4f170388`**، MD5 `c4089431d537b8a6e4c98e4f5a51d220`) درایو `1J-DsM3J6HHpIYTpcqUoPHh7g8PPRDyKc`.
- **نکات ادامه:** سایت زنده تا نصب دستی مالک؛ PR شاخه ← `main` برای CI؛ با هر جابه‌جایی خط بالای `single-province.php:89` هنک `@@ -89` پچ باید دوباره چک شود.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب سفید/کهربایی (مرور و ادغام PR #506) + «راهنمای برگزیده» + نسخه `2.50.25` و دلتای `2.50.24 → 2.50.25` تحویل شد**

- **مرور PR #506 (به دستور مالک، قبل از هر کاری):** PR از قبل MERGED بود (`e0e1da3`)؛ ۴ فایل (`m3.css`/`m3.min.css`/`single-province.php`/`test-toc.php`) و پوشش کامل دستور (پوستهٔ سفید/کهربایی `#sa-toc` در همهٔ قالب‌ها، فونت آکاردئون و ۴8px دست‌نخورده، kicker «روایت تحریریه» ← «راهنمای برگزیده» فقط در `single-province.php` — تنها محل وجودش). اما **دو ورک‌فلوی main قرمز بودند** (Build gates + Release child theme؛ روی `9e42053` سبز): ریشهٔ محتمل = تغییر فایلِ تم بدون bump نسخه → ناهمخوانی `baselines/2.50.23.json` → شکست `test_v01_and_build.py` (لاگ blob از سندباکس EOF می‌خورد؛ annotation ها عمومی).
- **ادغام و حل تعارض:** `origin/main` ← این شاخه؛ تنها تعارض دُم `m3.css` (بلوک‌های ۱۶–۱۸ حفظ + پوستهٔ PR به‌عنوان لایهٔ آخر)؛ `m3.min.css` بازتولید (source-sha `1dd3c5010a4c3fb9…`، `--check` سبز). بازبینی تداخل: مارکاپ TOC = `__summary`/`__badge` (سازگار با سلکتورهای PR)؛ رگه‌های `child.css` (num سرمه‌ای، هاور `#ede9dd`، `__count` مرده) زیر m3 بازنده‌اند — دوباره‌کاری لازم نیست.
- **نسخه/ساخت:** `2.50.25` در پنج نقطهٔ نگهبان + `theme.patch` (هر۴ رشته)؛ CHANGELOG تم/ریشه؛ `baselines/2.50.25.json` (`599` فایل). تست: ۵۲ سبز / ۴ محیطیِ از پیش موجود؛ `test-toc` با ادعاهای جدید PASS (۱۰۵ مقاله)؛ `minify --check`، `test_v01_and_build`، پروتکل ۷/۷ سبز.
- **تحویل:** دلتا **`sa-delta-2.50.24-to-2.50.25.zip`** (**۶ فایل**: `CHANGELOG.md`, `assets/css/m3.css`, `assets/css/m3.min.css`, `functions.php`, `single-province.php`, `style.css`؛ **`238,838` B**، MD5 **`589e2b009ba06ea713d77ea07652f15c`**، SHA-256 **`2656c62a7c58c31ef131d56ffa38291dbed39cd264f0545a4bc32e5d05aff808`**) در درایو **`1h4Z70p50KSprH7UXpR7_ISwM_uRut2AG`** آپلود و MD5-تأیید شد (`.sha256` `1eYu8yeiNQLCsl_vNkh2qA7TxQWqceh99`، `.md5` `1SBhkVODoD61fGiNftaEy1pM7UDXBtZ6Y`)؛ ZIP کامل `sa-gp-child-2.50.25.zip` (`28,723,388` B، SHA-256 **`0ff4b2ffce1eb3015538260f7a140a0c70ad7429a1780ce7786dd6b86cba48db`**، MD5 `28c919042f1831a00feb092991e282ef`) درایو `1o596O-NBAZevPO-fz9PaBb6ljYbTnHqo`.
- **نکات ادامه:** سایت زنده تا نصب دستی مالک؛ PR شاخه ← `main` برای سبزشدن CI واقعی (php) و بستن قرمزی main؛ درس: تغییر فایلِ تم روی main بدون bump+baseline = قرمزی هر دو ورک‌فلو.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **رفع باگ «منوی همبرگری کلاً نمایش داده نمی‌شد» + نسخه `2.50.24` و دلتای `2.50.23 → 2.50.24` تحویل شد**

- **ریشه (تأییدشده با CSS Filter Effects 2 + MDN + Chromium issue):** `#sa-mobile-nav` فرزند مستقیم `<header … backdrop-blur-md …>` بود؛ `backdrop-filter` با مقدار غیر از `none` برای فرزندان `position: fixed` بلاکِ containing می‌سازد → `top:4rem;bottom:0` پنل داخل باکسِ 4rem هدر صفر می‌شد و پنل/بک‌دپ/شیت رسم نمی‌شدند؛ دکمه با `initNav()` درست به ✕ می‌چرخید. باگ با دلتای 2.50.23 (کوچِ صفحهٔ نخست به هدر استاندارد) آشکار شد؛ اسکرین‌شات‌های مالک (fp و `/rankings/`) همین را نشان می‌داد.
- **فایکس:** بلوک کامل پنل (کامنت `v2.50.24 (۱۴۰۵/۰۹/۲۹)` + markup) از داخل `<header>` به سطح `body` و بلافاصله بعد از `</header>` منتقل شد (`header.php` ۲۰۰ خط: `</header>` :137، پنل :147→انتها، input جست‌وجو :160)؛ هدر `@@ -149,7 +149,7 @@` در `tools/gp-release/theme.patch` به `@@ -159,7 +159,7 @@` تغییر کرد و `git apply --check` از داخل پوشهٔ تم پاک است؛ `docs/audit/responsive-fixture.html` هم آینه‌ای منتقل شد (پنل بعد از `</header>` :180). ظاهر شیشه‌ای هدر دست‌نخورده.
- **نسخه/ساخت:** `2.50.24` در `style.css:8`، `functions.php:17`، `build.py:19`، هر ۴ رشتهٔ `theme.patch` (functions :44-45 + style :551/:555) و نگهبان `test-seo-coord-archive-fixes.php:617`؛ CHANGELOG تم (`## 2.50.24`) و CHANGELOG ریشه ثبت شد؛ `baselines/2.50.24.json` (`599` فایل) ساخته شد.
- **تست:** ۵۲ PHP-WASM سبز / ۴ شکست محیطیِ از پیش موجود (همان ۴ تا)؛ `minify-css.py --check`، `test_v01_and_build.py` و `test_memory_protocol` سبز.
- **تحویل:** دلتا **`sa-delta-2.50.23-to-2.50.24.zip`** (**۴ فایل**: `CHANGELOG.md`, `functions.php`, `header.php`, `style.css`؛ **`216,754` B**، MD5 **`b01879160d760da7f83355f4319e4665`**، SHA-256 **`ca7ec4095f20ac107421b985fcd716dad1096bcb9f8723cdaf4df277296fee3e`**) در درایو **`1PR7gtRJs4HWGMzkvKUrDYsTjGiHMJOs3`** آپلود و MD5-تأیید شد (`.sha256` = `1I5dyFok8RgpOyyRlrKggwbVl9vfb2N0b`، `.md5` = `1u3gHWaY_Y_98VH-d92lZnjxnVi-M6s2u`)؛ ZIP کامل `sa-gp-child-2.50.24.zip` (`28,721,944` B، SHA-256 **`5fa218c70b7eaa782cafedc0f7690c65821d5d36281f99362e4ee969aa7da2cc`**، MD5 `ada40a07c189eb8544be99e6bdcd9e95`، درایو `1PGlTKAqpgz2OOJunWf4fxBm5C-isiaDd`)؛ پوشهٔ دلتاها `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`.
- **نکات ادامه:** سایت زنده تا نصب دستی مالک؛ `delta.py` پوزیشنال‌هایش PATH است (baseline JSON/zip، نه رشتهٔ نسخه)؛ بررسی پچ فقط از داخل پوشهٔ تم؛ `tests/` داخل zip کامل نیست؛ هیچ تستی به داخل‌بودن پنل در header گیر نمی‌دهد.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **بازطراحی سراسری مالک + نسخه `2.50.23` و دلتای `2.50.22 → 2.50.23` تحویل شد**

- **بازطراحی سراسری (دستور مالک:۸۰٪ سفید +۲۰٪ سرمه‌ای/کهربایی، خط آبی عناوین بجای کادر، فهرست مطالب کارتی، موبایل‌فرندلی):** بلوک «۱۸» `m3.css` (canvas/surface سفید + `--sa-line: 201 209 224` + قاعدهٔ سراسری `border-inline-start: 4px solid currentColor` با `font-weight: 800` + `.sa-2026-prose` `16px` + فیلدهای فرم `≥16px` زیر `640px`)؛ `child.css` (حذف کادرهای بژ/سایهٔ عمیق از `entry-content h2`، هدر آرشیو/مقاله/بخش، `single-attraction h2`؛ `.sa-section__title`/`.sa-card__title` تک‌خطی+بولد؛ `.sa-toc` کارت سفید اِلِواتِد + چیپ/حلقهٔ کهربایی)؛ `rankings.css` (`.sa-rank__tile-label` بولد)؛ `archive-attraction.php` (هیروی سفید، چیپ فعال `bg-petrol`، دکمهٔ ثبت تجربه سرمه‌ای)؛ `front-page.php` (`get_header()`/`get_footer()` استاندارد + `#primary tabindex=-1`). استثناهای مالک با `:not([id="story-heading"])` و `:not(.font-bold)` حفظ شدند.
- **نسخه/ساخت/تحویل:** `2.50.23` در `style.css`/`functions.php`/`build.py`/`theme.patch` + نگهبان `test-seo-coord-archive-fixes.php`؛ `baselines/2.50.23.json` (`599` فایل) ساخته شد؛ `test_v01_and_build.py` سبز. دلتا **`sa-delta-2.50.22-to-2.50.23.zip`** (`14` فایل، **`363,529` B**، MD5 **`ec279b7146615361956e02d19c234585`**، SHA-256 **`d3fa6b845a487a91de411e0a443f57ac87ec26b9f90f83a7062a4a1e0ca9f391`**) در درایو (**`1ZhCPJ77e5bTDwsW018sxXakxwiles2Ku`**) آپلود و MD5-تأیید شد؛ ZIP کامل `sa-gp-child-2.50.23.zip` (`28,721,050` B، SHA-256 `b450928de5f6c1bb6e62f3e77dc5bc05afdb475a2a38c9b090d040e59f3995bb`) در `deliverables/`. آزمون‌ها: ۵۲ PHP-WASM سبز / ۴ شکست محیطیِ از پیش موجود، `minify --check` و `test_memory_protocol` ۷/۷ سبز. نصب با مالک؛ سایت زنده تا آن زمان `2.50.22`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC. Progress: `11/13` operational phases closed.

## ۲۰۲۶-۱۲-۱۹ | **درخواست طراحی مالک: فوتر آبی تیره با نقطهٔ کهربایی + منوی همبرگریِ «ستون سمت راست» (در `2.50.23` بسته‌بندی شد)**

- **فوتر (همهٔ صفحات):** `footer.php` کلاس `sa-footer-dark` گرفت؛ پس‌زمینه `rgb(var(--sa-brand-dark))` (#1D2D44)، لاک‌آپ رسمی به نسخهٔ سفید (`sa_brand_logo_url('light', 480)` — `logo-light-480.webp`) تغییر کرد و `tests/test-brand-logo.php` با آن هم‌سان شد؛ سرعنوان‌ها/متن‌ها/حاشیه‌ها روشن و hover لینک‌ها کهربایی شد. جلوی هر لینک فهرست و دکمهٔ «ثبت تجربه و مشارکت» یک دایرهٔ ۷px زرد کهربایی `#fbbf24` با `::before` می‌نشیند. همه در بلوک «۱۶» انتهای `assets/css/m3.css` (آخرین لایهٔ بارگذاری) + بازتولید `m3.min.css` با `tools/dev/minify-css.py`.
- **فوتر صفحهٔ نخست:** `footer-home.php` ← `sa_brand_logo('light', 480)`؛ `home.css`: سطح آبی تیره، چیپ‌های نیمه‌شفاف روشن با نقطهٔ کهربایی داخل هر چیپ، تگ‌لاین `#aebdd4` و فوکوس کهربایی.
- **منوی همبرگری:** شیت `sa-mobile-glass__sheet` به ستون سفید `right:0` با عرض `min(86vw, 21rem)` تبدیل شد (تک‌ستونه `minmax(0,1fr)`، تیترها `0.83rem/800`، `overflow-wrap` و اسکرول عمودی داخل ستون → هیچ لینکی از صفحه بیرون نمی‌رود) — بلوک «۱۷» انتهای `m3.css`. صفحهٔ نخست: `sa-fp-nav` زیر ۶۴۰px ستون سفید سمت راست با لینک‌های `13px` بولد شد و کلیک بیرون در `home.js` آن را می‌بندد.
- **پیش‌نمایش/آزمون:** `docs/audit/responsive-fixture.html` به‌روز شد (لینک‌های `m3.css`/`home.css` که جا افتاده بود، مارکاپ دقیق فوتر، مارکاپ `sa-mobile-glass` + بخش صفحهٔ نخست با هر دو منو و هارنس باز/بستن) و روی پورت `8093` سرو می‌شود. **۵۱ تست PHP-WASM سبز**؛ ۴ شکست فقط‌محیطی از پیش موجود (`test-font-loading`/`test-guide-hub` = نیازمند قالب والد، `test-internal-links`/`test-og-card` = نیازمند `STDOUT`/`STDERR` در runner) و `test-tarin-ha` هم `89/89` سبز. `minify-css.py --check` و `node --check home.js` سبز.
- **بدون انتشار:** نسخه/دلتا/`build.py` تغییری نکرد؛ تغییرات از مسیر مشترک (`wp-content/themes/sarzaminaryan-child` ← اسکلت `sa-gp-child`) با بستهٔ بعدی به سایت می‌رسد.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **بستن فاز `11` با اسکیپ موارد دسترسی‌ناپذیر ⏭**

- **دستور مالک:** موارد بدون دسترسی را عبور کن و اگر مورد دیگری نیست فاز را تمام کن. ممیزی مخزن نشان داد `11-b` تا `11-d` فقط به منابع رسمی در دسترس‌نشده یا دادهٔ موجود وابسته‌اند؛ بنابراین این زیرموج‌ها اسکیپ شدند و فاز `11` با این وضعیت بسته شد، نه با ادعای تکمیل داده‌ها.
- **نتایج:** `11-a` (`2.50.22`) زنده و بدون تغییر است؛ `43` شاخص زنده، LFS تابستان ۱۴۰۴ درجهٔ `A` و قفل `SIS v1` تا `2027-03-18` حفظ شدند. هیچ شاخص/عدد/صفحهٔ جدید منتشر نشد.
- **GitHub:** PR #503 → `cffc5a7039dce295aa704420d17c0a27804d744f`؛ PR #504 → `7bafee8c745fd82de367b712718d06f326a66f99`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC. Progress: `11/13` operational phases closed (`10` complete + Phase `11` with skips).

## ۲۰۲۶-۱۲-۱۹ | **بستن `PR #503` (`2.50.22` → `cffc5a7039dce295aa704420d17c0a27804d744f`)**

- **ادغام و تأیید زنده:** با انتخاب `merge_squash` توسط مالک، PR #503 با `--squash` ادغام شد. قبل از ادغام، CI مرتبط سبز و بررسی زندهٔ `2.50.22` شامل `43` شاخص، ارتفاع `483/483`، خمام `−16`، فرخ‌شهر `2107`، سه شاخص اقلیمی NASA، LFS تابستان ۱۴۰۴ درجهٔ `A` و قفل `SIS v1` تا `2027-03-18` موفق بود.
- **remaining phases: 3** — Phase `10` data-blocked، Phase `11` زیرموج‌های `11-b`+، Phase `12` موارد خارجی/GSC.

## ۲۰۲۶-۱۲-۱۸/۱۹ | **بستن `PR #502` (`2.50.21` → `849c9ea`) و تحویل `sa-gp-child 2.50.22` (فاز `11-الف`: ارتفاع و اقلیم از منابع باز)**

- **تأیید زنده و ادغام `PR #502` (`2.50.21`):** بررسی زنده (`8/8` `fetch_page`) روی `style.css`، `/rankings/methodology/`، `/`، `population`، `lfs=tehran`، `sis` و `/province/tehran/` تأیید شد؛ PR `#502` با `--squash` در `main` ادغام شد (`849c9ea`). مالک با `ask_user` اجرای کامل موج `11-الف` (`full_11a_dem_plus_nasa`) و حفظ LFS روی تابستان ۱۴۰۴ درجهٔ `A` (`keep_1404_q2`) را تأیید کرد.
- **فاز `11-الف` (`sa-gp-child 2.50.22` — `36 → 43` شاخص زنده):** دریافت قطعی ارتفاع `483/483` شهرستان (شامل تکمیل ۴ مختصات جدید: بام و صفی‌آباد `1,233 m`، ترکمانچای `1,621 m`، فرخ‌شهر `2,107 m`، میمه و وزوان `2,005 m`) + `31/31` مرکز استان از `Copernicus DEM GLO-90` via `Open-Meteo Elevation API` (۵ درخواست دسته‌ای، درجهٔ `A`) و اقلیم ۲۵سالهٔ (`2001–2025`) `31/31` مرکز استان از `NASA POWER v2.10.2` (`MERRA-2` / `CERES SYN1deg`، درجهٔ `B`). ساخت ۲ اسنپ‌شات خام JSON، `irangeo/scripts/build_phase11.py` (متصل به `validate --check-build`)، `8` CSV خام، `7` فایل YAML، `8` JSON رتبه‌بندی‌شده، بازتولید `evolution_meta.json` (`peer_groups` `23 → 24`، `SIS v1.0` صفر تغییر) و `data/rankings-irangeo.php` (`1,430,561 B`، `28` شاخص، `5,181` ردیف، `diff=0`). در `inc/rankings.php`: جداسازی مقادیر ۵۴ شهرستان جدید در `$data['extra_counties']` با `sa_rankings_rows_for_indicator()` (حفظ پایهٔ `429` سرشماری)، نمایش یادداشت ارتفاع در `sa_rankings_missing_html()` و جدول مقایسه، فرمت منفی RTL (`LRM + −`) برای `precise=false`، حذف ستاره‌های قضاوتی برای هر ۷ شاخص جدید، کادر `.sa-rank__meta-note` با افشای شفاف تفکیک `~50 km` و اختلاف ارتفاع مدل سلول (البرز `2,429 m` در برابر کرج `1,341 m`، سمنان `+570 m`، خراسان رضوی `+527 m`، ایلام `−500 m`)، توضیح فارسی ساده در `sa_rankings_plain()`، و به‌روزرسانی `§5`/`§6` روش‌شناسی و `Dataset` JSON-LD (`43` شاخص). آزمون‌ها سبز (`irangeo` `58/58` با `PyYAML`، `ruff` تمیز، `validate --check-build` `0` مغایرت، `report --strict` `248,121 / 389,120` B، `test-rankings` `48,203`، `test-rankings-lfs` `144`، `test-seo-coord-archive-fixes`، `test-tarin-ha` `89/89`، `test-dashboard-home`، `test-css-min`، `test-heading-levels`، `test-ai-visibility`، `TOKEN_PARSE` `6/6`، `test_irangeo_slides` `3/3`، `test_relation_html` `2/2`، `test_no_array_cast_selftest` `17/17`، `test_memory_protocol` `7/7`، `test_live_write_policy` `5/5`، `test_v01_and_build.py` `599` فایل). دلتای `sa-delta-2.50.21-to-2.50.22.zip` (`6` فایل، `441,887` B، MD5 `8585f25f2c7d27f1993273abe0699b3f`، SHA-256 `da74364b1b72684e75fddba94b8ac1940ba4955f3fefdc73f5829e746aa8e491`) در درایو (**`1JcFN_YwrNeLGKMtHhkUDqyFQxawP2lCq`**) آپلود و MD5-تأیید شد.

## ۲۰۲۶-۱۲-۱۸ | **بستن `PR #501` (`2.50.20` → `69004b4`) و تحویل `sa-gp-child 2.50.21` (زیرساخت کامل فاز `10`)**

- **ادغام `PR #501` (`2.50.20`):** با دستور صریح مالک (`ask_user`: `yes_merge`, `wait_pdf_grade_a`, `full_prep_25021`)، PR `#501` با `--squash` در `main` ادغام شد (`69004b4`). آینهٔ رسمی PDF نیروی کار تابستان ۱۴۰۵ در خبرگزاری مهر (`media.mehrnews.com/d/2026/12/17/0/6305050.pdf`) یافت شد اما به دلیل نبود جدول `ToUnicode` فونت فارسی، جداول آن در `fetch_page` خالی خوانده می‌شوند؛ بنابراین سایت زنده روی تابستان ۱۴۰۴ درجهٔ `A` نگه داشته شد تا مالک تصویر/PDF جدول ۲ را ارسال کند.
- **زیرساخت کامل فاز `10` (`sa-gp-child 2.50.21`):** افزودن `irangeo/scripts/ingest_lfs.py` + `test_lfs.py` (متصل به `validate --check-build`)، افزودن کلیدهای `lfs_confidence`/`lfs_prev_period`/`lfs_prev_national` در `data/rankings-lfs.php`، حذف کامل رشته‌های ثابت «تابستان ۱۴۰۴ / ۱۴۰۴/۰۷/۱۶ / ۷٫۰ تا ۷٫۷» از `front-page.php`، `template-rankings.php`، `inc/rankings-lfs.php` و `inc/rankings.php` با `sa_rankings_lfs_period_label()` و حفظ ۳ سطر گردشگری VFR. گسترش `ingest_census_1405.py` به ۸ شاخص رسمی (جهت صعودی برای `unemployment_rate`، بارگذاری پایهٔ ۱۳۹۵ از `rankings.php`، `--all-metrics` ۱۷ قالب، `compute_derived_metrics`، `load_split_map` و `reconcile_split_counties` بدون حدس روی ۵۴ شهرستان جدید). پشتیبانی `methodology_break`/`boundary_adjusted` و سرستون پویای `sa_rankings_rank_delta_meta()` + بخش `§8` (`#method-census-1405`) در `/rankings/methodology/` (و جابه‌جایی FAQ به `§9`). افزودن `irangeo/drafts/sis_v2_draft.json` (خارج از `specs/`)، `simulate_sis_v2.py`، `test_sis_v2.py` و گزارش `docs/iran-city-ranking/06-SIS-V2-SENSITIVITY-REPORT.md` (`v2_doc05` `ρ=0.9593`، `v2_dedup` `ρ=0.9355`؛ حساسیت `8/12/16%`؛ `SIS v1` زنده تا `2027-03-18` قفل ماند). آزمون‌ها سبز (`irangeo` `55/55`، `ruff check/format` تمیز، `validate --check-build` `0` مغایرت، `report --strict` `247,879 / 389,120` B، `test-rankings` `45,424`، `test-rankings-lfs` `144`، `test-seo-coord-archive-fixes`، `test-tarin-ha` `89/89`، `TOKEN_PARSE` `9/9`، `test_relation_html` `2/2`، `test_no_array_cast_selftest` `17/17`، `test_memory_protocol` `7/7`، `test_v01_and_build.py` `599` فایل). دلتای `sa-delta-2.50.20-to-2.50.21.zip` (`9` فایل، `316,334` B، MD5 `2328b7ca97320acd776d8ffdfc02c8cb`، SHA-256 `cd9a0352756b4f3a3615d785a6948325586a4d90eea2539bf984af8e52ada06c`) در درایو (**`1WTk_zmuAb0m5EXEJ_MuW83XC-1cJLRvH`**) آپلود شد.

## ۲۰۲۶-۱۲-۱۸ | **بستن `PR #500` (`2.50.19` → `8231472`) و تحویل `sa-gp-child 2.50.20` (تکمیل بخش‌های داخل قالب فاز `12`)**

- **تأیید زنده و ادغام `PR #500` (`2.50.19`):** ممیزی زنده روی `style.css`، `/rankings/`، `?f_season=sp&f_honor=wh`، `?level=province&indicator=world_honors_total`، `?c1=tehran-city&c2=isfahan-city`، `/rankings/methodology/`، `/city/isfahan-city/` و `/province/isfahan/` تأیید شد؛ PR `#500` با `--squash` در `main` ادغام شد (`8231472`). مالک دستور دائمی داد در پایان هر گزارش تعداد فازهای باقی‌مانده تا اتمام ذکر شود.
- **تکمیل بخش‌های داخل قالب فاز `12` (`sa-gp-child 2.50.20`):** ساخت خط‌لولهٔ قطعی `irangeo/scripts/build_phase12.py` (`python3 -m irangeo build-phase12` + `test_phase12.py`) و خروجی `quiz_phase12.json` و `data/rankings-quiz.php` (`18,285` B، `24` سؤال ۴گزینه‌ای: `18` درجهٔ `A` + `6` کارت `verified` یونسکو؛ صفر `conflicted`/`template_only`، ضد تساوی، بُر زدن با SHA-256). افزودن `sa_rankings_quiz_html()` در `inc/rankings-tourism.php` (SSR + fallback `<details>`)، اتصال به `template-rankings.php` و `sa_rankings_page_content()`، کارت دهم میان‌بُر `#sa-rank-quiz`، `initRankingsQuiz()` در `rankings.js` (`innerHTML=1`, `http=0`)، استایل‌های hex/rgba در `rankings.css`. هم‌ترازی جدول مقایسه (برچسب `(توصیفی)` برای شاخص‌های جغرافیایی بدون `is-top` و بدون `(کمتر = بهتر)`؛ جمع فوتر هم‌تراز با خلاصهٔ خودکار) و تبدیل `<aside class="sa-rank-notables">` به `<div role="note">`. آزمون‌ها سبز (`irangeo` `43/43`، `ruff`، `validate --check-build`، `report --strict` `246,347 / 389,120` B، `test-rankings` `45,419`، `test-rankings-lfs` `141`، `test-seo-coord-archive-fixes`، `test-dashboard-home`، `test-tarin-ha` `89/89`، `TOKEN_PARSE` `5/5`، `test_relation_html` `2/2`، `test_no_array_cast_selftest` `17/17`، `test_memory_protocol` `7/7`، `test_v01_and_build.py` `599` فایل). دلتای `sa-delta-2.50.19-to-2.50.20.zip` (`9` فایل، `327,416` B، MD5 `23e1abf4310e6bb822a4de3048b75af4`، SHA-256 `8693eeeb1876b430a8d35a035936e9c9346b4aec8874e9edfe9f47f0e64fb786`) در درایو (**`1mjezT_SZiFhchoLdZGdZXrqwq3lQjw6_`**) آپلود شد.

## ۲۰۲۶-۱۲-۱۸ | **بستن فاز `9` (`PR #499` → `9c94bb4`) و تحویل `sa-gp-child 2.50.19` (پالایش `9` + `10-الف` + `12`)**

- **تأیید زنده و ادغام `PR #499` (`2.50.18`):** پس از بررسی `style.css`، `/rankings/`، `/iran-map/`، `/dashboard/`، `?indicator=latitude_deg`، `?indicator=world_honors_total`، `?f_season=sp&f_honor=wh` (`12/61` SSR) و `/rankings/methodology/`، PR `#499` به `main` ادغام شد (`9c94bb4`).
- **پالایش و توسعه (`sa-gp-child 2.50.19`):** رفع فاصله تا تهران یابنده در `build_phase9.py` (`1/483 → 479/483` با استفاده مجدد از `_load_county_coords` فاز `8`)، برچسب `پایتخت` برای تهران، سال‌های بدون ویرگول (`sa_rankings_tourism_year`)، لینک مستقیم `sa_rankings_entity_url()` در PHP/JS، حذف `..` در ۴ YAML جدید، به‌روزرسانی روش‌شناسی (`۳۵ شاخص پایه` + منابع یونسکو/UN Tourism/فصلی) و `Dataset` JSON-LD (`۳۶ شاخص`). افزودن `irangeo/scripts/ingest_census_1405.py` + `test_census_1405.py` + `docs/iran-city-ranking/05-CENSUS-1405-AND-SIS-V2-PLAN.md` (بدون عدد پیش‌دستانه؛ LFS تابستان ۱۴۰۵ با `۷٫۸٪` در انتظار دریافت مستقیم PDF `nirooyekar05-02.pdf`). افزودن رادار SVG خالص ۶ خوشهٔ `SIS` (`sa_rankings_sis_radar_svg`)، خلاصهٔ خودکار دوئل، نوار چهره‌های نامدار `/tarin-ha/` (`sa_rankings_notable_people_html`) و `tools/instagram/export_irangeo_slides.py` + تست. آزمون‌ها سبز (`irangeo` `41/41`، `export_irangeo_slides` `3/3`، `ruff`، `validate --check-build` `0` مغایرت، `test-rankings` `45,412`، `test-rankings-lfs` `141`، `test-seo-coord-archive-fixes`، `test-dashboard-home`، `test-tarin-ha` `89/89`، `TOKEN_PARSE` `5/5`، `test_relation_html` `2/2`، `test_no_array_cast_selftest` `17/17`، `test_memory_protocol` `7/7`، `test_v01_and_build.py` `598` فایل). دلتای `sa-delta-2.50.18-to-2.50.19.zip` (`9` فایل، `461,642` B، MD5 `2bbe06ff3af41c7292e5ba4385d0f109`، SHA-256 `5b8e1abb2e3149a8fbb98c95557828cdb9fd98b16c9231d1c46ca76ca2dec0db`) در درایو (**`1OCkUzgDHJwnH_FgBZizf2UohZiCeHe2h`**) آپلود شد.

## ۲۰۲۶-۱۲-۱۸ | **ادغام `PR #498` (`2.50.17` → `cd1442a`) + تکمیل فنی فاز `9` نسل ۲ (`sa-gp-child 2.50.18`)**

- **ادغام `PR #498` (`2.50.17` — فاز `8`):** پس از تأیید زنده روی `sarzaminaryan.ir` (`Version: 2.50.17`)، `PR #498` در `main` ادغام شد (`cd1442a`). اسلاگ داشبورد توسط مالک به `/iran-map/` تغییر یافت.
- **فاز `9` (`sa-gp-child 2.50.18`):** ساخت `build_phase9.py` (قفل داده‌های رسمی یونسکو ۲۰۲۶ و UN Tourism BTV Dec 10, 2026 PDF و `score.py`)، افزودن ۴ شاخص استانی جدید درجهٔ `A` (`32 → 36`: `unesco_wh_dossiers_count`, `unesco_wh_standalone_count`, `unesco_biosphere_count`, `world_honors_total`)، پیاده‌سازی ۳ بخش `#sa-rank-global`، `#sa-rank-finder` (SSR + JS روی `483` شهرستان، `noindex` فیلترها) و `#sa-rank-seasonal` (درجهٔ `B` با هشدار سهم دیدار اقوام `52%`/`59%`) در `inc/rankings-tourism.php`، نشان خنثی «توصیفی» برای ۵ شاخص جغرافیایی، هم‌ترازی کامل `iran-map` + ریدایرکت `301` از `/dashboard/`، اصلاح نشان کندوان/مرنجاب و اصلاح یادداشت `موئیل` (Upgrade Programme) در `04-V2-RESEARCH-AND-ROADMAP.md`. آزمون‌ها سبز (`irangeo` `37/37`، `ruff`، `test-rankings` `45,404`، `test-rankings-lfs` `141`، `TOKEN_PARSE` ۱۰/۱۰، `report --strict` `235,896 / 389,120` B، `test_v01_and_build.py`). دلتای مستقیم `sa-delta-2.50.17-to-2.50.18.zip` (`14` فایل، `495,544` B، MD5 `6cecc02b49291b7d77c122eba46ce1e7`، SHA-256 `fe91f87de1e975f61129d0c63d4430b003bd4e95084f8c7d451ea2937ce3f4e8`) در درایو (**`1lliGUvihLHS5Wd0XNyWgVUrGvBoq95it`**) آپلود و هش‌چک شد.

## ۲۰۲۶-۱۲-۱۸ | **ادغام `PR #497` (`2.50.15` → `5d314b7`) و تکمیل فنی فاز `8` نسل ۲ (`sa-gp-child 2.50.16`)**

- **ادغام `PR #497` (`2.50.15` — پیش‌فاز تثبیت):** بستهٔ ترکیبی `sa-delta-2.50.13-to-2.50.15.zip` (`19` فایل، `354,105` B، MD5 `79358f695e6f58edf49a70a772f34401`، درایو `1G5hRk0UvRe0jPym_5cnUSrIuXA9xkRnA`) توسط مالک نصب و تأیید شد (رفع بریدگی موبایل `/rankings/methodology/`، سرتیترهای متحرک HTML/CSS، قفل `noindex, follow` + `X-Robots-Tag` جست‌وجوها، `#method-ownership`، PDF واترمارک‌دار `?sa_rank_pdf=1`، و تک‌دکمهٔ اشتراک‌گذاری زرد). `PR #497` در `main` ادغام شد (`5d314b7`).
- **تکمیل فنی فاز `8` (`sa-gp-child 2.50.16`):** (۱) نقشهٔ تعاملی ۴۷۸ شهرستان با بارگذاری تنبل (`IntersectionObserver`، بدون `innerHTML`، زوم استانی + بازنشانی، `0` بایت اضافه در نمای استان)؛ (۲) افزودن ۷ شاخص جدید با درجهٔ `A` در `irangeo` (`25 → 32` شاخص فعال، `build_phase8.py` قطعی: فاصله تا تهران/مرکز استان، عرض/طول جغرافیایی، استان‌های هم‌مرز، تعداد و بُعد خانوار ۱۳۹۵؛ `SIS v1.0` بی‌تغییر)؛ (۳) رفع `[BUG-20261218-02]` با ۱۲ اصلاح در `data/province-profiles.json` (جمع خانوار دقیق `24,196,035`، جمعیت `79,926,270`، شهرستان `483`) + قفل CI؛ (۴) همگام‌سازی `data/attractions.php` با ۳۰ پروندهٔ میراث جهانی یونسکو ایران تا ۲۰۲۶ (`80 → 87`، نشان الموت و جنگل ابر + ۷ پروندهٔ جدید + `aliases`) و شفاف‌سازی `87 vs 94` در داشبورد؛ (۵) کارت جمع‌وجور «رتبه و موقعیت» در بالای صفحات شهرستان و استان. آزمون‌ها سبز (`test-rankings` `44,889`، `test-rankings-lfs` `141`، `irangeo` `30/30`، `ruff`، `report --strict` `221,617 / 389,120` B، `test_v01_and_build.py`). دلتای `sa-delta-2.50.15-to-2.50.16.zip` (`11` فایل، `455,217` B، MD5 `a48cce7e5a5a5596cc745a44f5aa8c79`) در درایو (**`1y4zTn442PUjsEYdbOV4KXaeV-DuSfe3w`**) آپلود شد (منسوخ‌شده با `2.50.17` و نصب‌نشده).
- **اصلاحیهٔ `2.50.17` روی PR `#498`:** بررسی زنده تأیید کرد سایت هنوز روی `2.50.15` است؛ گام ۲۵ CI (`render-contract-fixture`) لینک دوم استان در `.sa-rank-strip__loc` را گرفت (`expected 1, found 2`). با تبدیل نام استان در `.sa-rank-strip__loc` به `<strong>` (افزودن گارد رگرسیون در `test-rankings.php` → `44,890` چک)، دقیق‌سازی یادداشت نقشه (`پلدختر، مانه و ۴ شهرستان تازه‌تأسیس`) و افزودن تطبیق `aliases` در `sa_dashboard_attractions_with_articles()` (`inc/dashboard.php`)، نسخهٔ `2.50.17` با دلتای ترکیبی مستقیم `sa-delta-2.50.15-to-2.50.17.zip` (`11` فایل، `455,793` B، MD5 `26944da15b9328b39f642b990d93c691`، SHA-256 `9242b1124cc78eab3406b610e5bed51a0575876ffe9bc8ef2c8b7fab770a6c8b`) ساخته، با قرارداد `SA_GP_Delta` و دلتای نصب‌شدهٔ `2.50.13 → 2.50.15` راستی‌آزمایی و در درایو (**`1rjCoUx_s3M7nuiJhRmcIixyCmta4iAr_`**) آپلود شد.

## ۲۰۲۶-۱۲-۱۸ | **کارهای تکمیلی فاز `7` (`PR #496` → `33ad40a` + دلتای `2.50.14`) و پژوهش/فازبندی نسل ۲ (`فاز ۸ تا ۱۲`)**

- **PR #496** پس از سبز شدن چک‌ها در `main` ادغام شد (`33ad40a`). بستهٔ اصلاحات تکمیلی `sa-gp-child 2.50.14` (رفع ۲ نکتهٔ ظاهری فاز `7` + CSV `peer`؛ `4` فایل، `253,879` B، MD5 `c3b776d36aa4d7cd78e08fd484ed7df1`، درایو `1g-RBotBeykE-kacvzJelz_xlc54_lOk_`) ساخته و با تست‌های PHP-WASM (`37,239` / `141`) و `irangeo` (`26/26`) تأیید شد. سند پژوهش و نقشهٔ راه پیشنهادی نسل ۲ (`docs/iran-city-ranking/04-V2-RESEARCH-AND-ROADMAP.md`، **فازهای `8` تا `12`**) تدوین شد و منتظر تأیید مالک است.

## ۲۰۲۶-۱۲-۱۸ | **بستن فاز `7` (`2.50.13` ✅) — تکمیل کامل نقشهٔ راه (`۸ از ۸` فاز فعال)**

- **بستن فاز `7`:** PR #495 در `4a79ae8` ادغام (`Build gates` `50318723507` و `Release child theme` `50318723502` سبز). پس از نصب دلتا توسط مالک (`1fnwMGSn0ntqzW6HQW8oj3pzggOBrynyI`)، `wp-agent.yml` **`50319323175`** (`7793fe9`) سبز شد (`theme=2.50.13`، متای `8227` به ۲۵ شاخص با `backup_id=8242`، `cache-purge: all`، **۱۵/۱۵ پروب HTTP `200`**، `Dataset` فقط روی `/rankings/`، `follow, noindex` روی ۶ فیلتر، CSVهای `sis` بدون کش `7,499` B / `107,598` B). بازبینی زنده (`fetch_page`) همگی قابلیت‌های فاز `7` و رفع هر ۴ نکتهٔ فاز `6` را تأیید کرد؛ `docs/live-site/rankings-2.50.13-status.md` بسته شد و **۸/۸ فاز فعال** به پایان رسید. موعد بازنگری ۹۰روزهٔ وزن‌های `SIS v1`: **`2027-03-18` (۲۷ اسفند ۱۴۰۵)**.

## ۲۰۲۶-۱۲-۱۸ | بستن فاز `6` (`2.50.12` ✅) و آمادهٔ نصب شدن فاز `7` (`sa-gp-child 2.50.13` — ۷ از ۸ بسته)

- **بستن فاز `6`:** PR #494 در `778efd92` ادغام (`Build gates` `50311781608` و `Release child theme` `50311781514` سبز). پس از نصب دلتا توسط مالک، `wp-agent.yml` **`50312329896`** (`a0309200`) سبز شد (`id=8239`، `backup_id=8240`، انتشار `/rankings/methodology/`، `cache-purge: all`، ۱۳/۱۳ پروب HTTP `200`). ۸ صفحهٔ زنده بازبینی و `docs/live-site/rankings-2.50.12-status.md` بسته شد.
- **تکمیل فنی فاز `7` (`DEC-20261218-07`):** افزودن `SIS v1` (۶ خوشه `۲۰/۲۰/۲۰/۱۵/۱۵/۱۰`، درجهٔ `B`، صفر شمارش مضاعف، بازتوزیع وزن شهرستان ۹۰٪←۱۰۰٪، اسلایدر SSR-امن بدون `innerHTML` با `#w=...`)، گروه‌های همتا (`113/228/88` × `19` شاخص، فیلتر `?peer=` `noindex`)، `rank_delta` ۱۳۹۰→۱۳۹۵ هم‌تراز طبس (`10` جابه‌جایی در `population`/`density`/`share`)، پایش آفلاین `python3 -m irangeo report --strict`، موعد بازنگری ۹۰روزه (`2027-03-18` / ۲۷ اسفند ۱۴۰۵)، و رفع هر ۴ نکتهٔ فاز `6`. دلتای ۷فایلی `sa-delta-2.50.12-to-2.50.13.zip` (`364,417` B، MD5 `41047505367a2e3ef927d31eb6c71a8f`) در درایو (`1fnwMGSn0ntqzW6HQW8oj3pzggOBrynyI`) آپلود شد. منتظر «نصب شد» مالک ← اجرای `20261218-p7-verify-2.50.13.json` ← بستن فاز `7` (**۸/۸**).

## ۲۰۲۶-۱۲-۱۸ | بستن فاز `5` (`2.50.11` ✅) و آمادهٔ نصب شدن فاز `6` (`sa-gp-child 2.50.12` — ۶ از ۸ بسته)

- **بستن فاز `5`:** PR #493 در `3d6e1d4` ادغام (`Build gates` `50283682297` و `Release child theme` `50283682083` سبز). پس از نصب دلتا توسط مالک، `wp-agent.yml` **`50308170456`** (`56419c5`) سبز شد (`theme=2.50.11`، متای `8227` به «۲۴ شاخص رسمی» با `backup_id: 8238`، `cache-purge: all`، ۱۹/۱۹ پروب HTTP `200`، `Dataset` فقط روی `/rankings/`). ۹ صفحهٔ زنده بازبینی و `docs/live-site/rankings-2.50.11-status.md` بسته شد.
- **تکمیل فنی فاز `6` (`DEC-20261218-06`):** ارتقای کامل اسکیمای `Dataset` روی `/rankings/` کانونیکال (`identifier`، `version`، `dateModified`، `keywords`، `measurementTechnique`، `spatialCoverage` با `Q794`/`IR` و **۲۴ `DataDownload` CSV**؛ بدون `FAQPage`/`Table`)، ساخت صفحهٔ عمومی روش‌شناسی `/rankings/methodology/` (`sa_rankings_methodology_page_html()` + فیلتر خودکار `the_content` + `[sa_rankings_methodology]` + جدول دقیق امتیاز/ستاره مطابق `irangeo/engine/scoring.py` + لینک‌های دوسویه + اصلاح متن گرد کردن + ترجمهٔ `Rankings` در breadcrumb فرزند)، افزودن `sa_rankings_sitemap_lastmod()` (بدون نشانی `noindex`)، افزودن `/rankings/` و `/rankings/methodology/` به `/llms.txt` و افزودن `twitter:description`/`twitter:image` به `inc/seo.php`.
- **آزمون و تحویل:** ۱۴/۱۴ تست PHP WASM (`test-rankings.php` `35,374`، `test-rankings-lfs.php` `141`، `test-ai-visibility`، `test-seo-*` و …)، کل تست‌های Python (`fa_lint` بدون خطا، `live_write_policy`، `wp_agent_jobs`، `upsert_publish` و …) و `test_v01_and_build.py` (`baselines/2.50.12.json`، `593` فایل) سبز؛ دلتای ۶فایلی `sa-delta-2.50.11-to-2.50.12.zip` (`272,218` B، SHA-256 `9954c1d2…676ed1`، MD5 `3994bddd57755aa97682b74813a34a0b`) در درایو (`1lgdsDXqXv_tD8RgZ5AWXHgLr-tQCkiZP`) آپلود و تطبیق MD5 شد. منتظر «نصب شد» مالک ← اجرای `20261218-p6-verify-2.50.12.json` ← بستن فاز `6` ← شروع فاز `7`.

## ۲۰۲۶-۱۲-۱۸ | بستن فاز `4` (`2.50.10` ✅) و آمادهٔ نصب شدن فاز `5` موج ۱ (`sa-gp-child 2.50.11` — ۵ از ۸ بسته)

- **بستن فاز `4`:** PR #492 در `01218c2` ادغام (`Build gates` `50279067291` و `Release child theme` `50279067021` سبز). پس از نصب دلتا توسط مالک، `wp-agent.yml` **`50280353426`** (`b9dd6ce`) سبز شد (`theme=2.50.10`، متای `8227` به «۱۶ شاخص رسمی» با `backup_id: 8237`، `cache-purge: all`، ۱۷/۱۷ پروب HTTP `200`). ۹ صفحهٔ زنده بازبینی و `docs/live-site/rankings-2.50.10-status.md` بسته شد.
- **تکمیل فنی فاز `5` — موج ۱ (`DEC-20261218-05`):** رد `data/province-profiles.json` تاییدنشده (`+440,201` اختلاف خانوار، `[BUG-20261218-02]`)؛ افزودن ۸ شاخص رسمی با اطمینان `A` از سرشماری ۱۳۹۰/۱۳۹۵ (`16 → 24` شاخص زنده: ۴ استانی + ۴ استان+۴۲۹ شهرستان، هم‌ترازی طبس `69,658` در رشد `1390–1395` با رقم کشوری `1.240084%`). `build_wave1.py`، ۱۲ CSV خام، ۲۴ خروجی JSON/CSV، بازتولید `data/rankings-irangeo.php` (`452,228` B، `9` شاخص، `1,995` ردیف، **۰ اختلاف**)، به‌روزرسانی `inc/rankings.php` (خواندن `palette`، CSV با `0` اعشار، ۸ میان‌بُر، منفی RTL، ۸ خوانش ساده، منبع طبس، `Dataset` پویا با `2011/2025-09`).
- **آزمون و تحویل:** `ruff`، `validate --check-build`، `pytest`/`unittest` (`25/25`)، `test-rankings.php` (`35,292`)، `test-rankings-lfs.php` (`141`)، `test-seo-coord-archive-fixes.php`، `test_live_write_policy.py` (`5/5`) و `test_v01_and_build.py` (`baselines/2.50.11.json`، `593` فایل) سبز؛ دلتای ۵فایلی `sa-delta-2.50.10-to-2.50.11.zip` (`273,289` B، SHA-256 `bc348c6a…8b9275`، MD5 `666cbbcbd493402130086e83c4ad7eb3`) در درایو (`1-BjImERCgU1orMqkevwsfUbMx8lWs27S`) آپلود و تطبیق MD5 شد. منتظر «نصب شد» مالک ← اجرای `20261218-p5-verify-2.50.11.json` ← بستن فاز `5` ← شروع فاز `6`.

## ۲۰۲۶-۱۲-۱۸ | بستن فاز `3` (`2.50.9` ✅) و آمادهٔ نصب شدن فاز `4` (`sa-gp-child 2.50.10` — ۴ از ۸ بسته)

- **بستن فاز `3`:** PR #491 در `19d95ab` ادغام (`Build gates` `50274341863` و `Release child theme` `50274341570` سبز). پس از نصب دلتا توسط مالک، `wp-agent.yml` **`50275574721`** (`e445726`) سبز شد (`theme=2.50.9`، `cache-purge: all`، ۱۴/۱۴ پروب HTTP `200`). ۸ صفحهٔ زنده بازبینی و `docs/live-site/rankings-2.50.9-status.md` بسته شد.
- **تکمیل فنی فاز `4` (`DEC-20261218-04`):** ارتقای لایهٔ نمایش بدون‌پلاگین `/rankings/` در `inc/rankings.php`، `template-rankings.php`، `assets/js/rankings.js` و `assets/css/rankings.css` (نوار کاوش، نقشهٔ عمومی ۳۱ استان با `data/rankings-map.php` و پالت‌های `sequential`/`semantic` + تولتیپ شناور RTL، حذف تکرار LFS روی فیلترها، امتیاز/ستاره/نشان `≈ تقریبی` فقط برای `C`، نوار متادیتا و هشدار پوشش `<60%`، مرتب‌سازی SSR با `aria-sort`، CSV عمومی `?sa_rank_csv=1`، ۱۲ جفت مقایسهٔ سریع، کارت اشتراک‌گذاری `layout="card"` ۳۲۰×۴۲۰ + JSON، `DataDownload` در `Dataset`، و به‌روزرسانی متای سئوی `8227` به «۱۶ شاخص رسمی»). بدون تغییر در `inc/rankings-lfs.php` و `front-page.php`.
- **آزمون و تحویل:** `test-rankings.php` (`27,400`)، `test-rankings-lfs.php` (`141`)، `test-seo-coord-archive-fixes.php`، `node --check`، `test_live_write_policy.py` (`5/5`) و `test_v01_and_build.py` (`baselines/2.50.10.json`، `593` فایل) سبز؛ دلتای ۷فایلی `sa-delta-2.50.9-to-2.50.10.zip` (`252,490` B، SHA-256 `6ed29b38…f77c9`، MD5 `3e91fa8571ea271657330012c7a52d73`) در درایو (`1wJ7LY9xzTZbHzsyhhIVEjBL1YuiMWncX`) آپلود و تطبیق MD5 شد. منتظر «نصب شد» مالک ← اجرای `20261218-p4-verify-2.50.10.json` ← بستن فاز `4` ← شروع فاز `5`.

## ۲۰۲۶-۱۲-۱۸ | فاز `3` ⏳ آمادهٔ نصب (`sa-gp-child 2.50.9` — پایلوت تراکم جمعیت ۳۱ استان)

- PR #490 (فاز `1`) در `6e23541` ادغام و `Build gates` push **`50270963787`** سبز شد.
- در ممیزی سند ۱۲، `[BUG-20261218-01]` کشف و رفع شد: مساحت ۷ استان در `data/region-facts.php` (`1,638,053` ← `1,628,771` کم²، از جمله تهران `18,814→13,692` و البرز `5,833→5,122`) با جدول رسمی مرکز آمار هم‌تراز و در CI قفل شد.
- `population_density.yaml` + CSV خام + خروجی‌های JSON/CSV + `irangeo/scripts/export_php.py` (`export-php` و `diff` با **۰ اختلاف**) + لایهٔ قطعی `data/rankings-irangeo.php` ساخته و بدون پلاگین در `inc/rankings.php` (همراه `sa_rankings_score()` و قفل پیش‌نمایش مدیر `?ranking_preview=1`) متصل شد (`DEC-20261218-03`).
- `24/24` آزمون پایتون سبز، `ruff` پاک؛ دلتای ۶فایلی `sa-delta-2.50.8-to-2.50.9.zip` (`236,730` B، SHA-256 `59540623…57bcabbf`، MD5 `97c129a6a05aa8509ccd5e7216fe13da`) در درایو (`1akVA8mh00MGq-7eYN9JtkYTy6aKqjoEi`) آپلود شد. منتظر نصب مالک ← اجرای `20261218-p3-verify-2.50.9.json` ← شروع فاز `4`.

## ۲۰۲۶-۱۲-۱۸ | تکمیل فاز `1` (`irangeo/engine/` ✅ — ۳ از ۸ فاز فعال)

- اجرای `Build gates` روی `345b9a6` (`50265819580`) سبز تأیید شد.
- موتور رتبه‌بندی و امتیازدهی `irangeo/engine/{scoring,ranking}.py` + CLI (`python3 -m irangeo rank`) + ۷ فیلد اختیاری spec + ۲ ورودی/خروجی پایلوت در `irangeo/data/out/` ساخته و با `23/23` آزمون (از جمله تطابق ۶٬۴۷۱/۶٬۴۷۱ با ۱۵ شاخص زندهٔ PHP و تکرارپذیری بایت‌به‌بایت) تأیید شد (`DEC-20261218-02`).
- دستور دائمی گزارش پایان فاز مالک نیز در `DEC-20261218-02` و `next-session.md` ثبت شد. فاز بعدی: **فاز `3` (پایلوت تراکم جمعیت)** — ۵ فاز فعال باقی‌مانده (`3, 4, 5, 6, 7`).

## ۲۰۲۶-۱۲-۱۸ | بستن فاز `0-الف` (`2.50.8` ✅) و تکمیل فاز `0` (`irangeo/` ✅)

- پس از نصب `sa-gp-child 2.50.8` توسط مالک، کار `20261217-r0-verify-2.50.8.json` با اجرای **`50263437344`** (`a1146b3`) سبز شد: `theme=2.50.8`، `cache-purge: all`، ۱۴/۱۴ پروب (۳ فایل `2.50.7` ← `404`، `Dataset` فقط روی `/rankings/`، `follow, noindex` روی فیلترها). بررسی زندهٔ ۴ نشانی نیز تکمیل و `docs/live-site/rankings-2.50.8-status.md` بسته شد.
- فاز `0` (`irangeo/`) ساخته و با `ruff`، `PyYAML`، `validate --check-build` و `pytest` (`10/10`) تأیید شد: `masters.json` (۵۱۴ موجودیت)، `aliases.json` (۱۴۷ نگاشت دقیق بدون fuzzy)، `_template.yaml` + ۱۵ spec زندهٔ YAML (تطابق ۱:۱ با `data/rankings*.php`)، گیت CI در `build-gates.yml`، و ثبت `DEC-20261218-01`. فاز بعدی: **فاز `1` (`irangeo/engine/`)** (فاز `2` `sz-rank` طبق `DEC-20261217-07` منسوخ است).

## ۲۰۲۶-۱۲-۱۷ | فاز ۰-الف رتبه‌بندی (`2.50.8`) — ثبت `DEC-20261217-08` و آمادهٔ نصب

- آزمون زندهٔ `wp-agent` (PR #487، اجرای `50167410439` → `94c7308`) سبز شد و تأیید کرد سایت زنده همچنان روی `2.50.7` است.
- پس از بررسی مستندات Google Search Central و WordPress Developer Handbook، تصمیم‌های `DEC-20261217-08` ثبت شدند (بدون REST ZIP deploy روی Application Password؛ فیلترهای `/rankings/` قابل خزش `noindex, follow`؛ `Dataset` JSON-LD فقط کانونیکال؛ نصب یک‌ضرب `2.50.7→2.50.8`).
- نسخهٔ **`sa-gp-child 2.50.8`** روی پایهٔ `2.50.6` ساخته شد (اصلاح `direction` بیکاری و `cdir='auto'`، برچسب دوره روی استان، حذف تکرار جدول ۳۱ استان، متن ۱۴+۱، نگاشت اسلاگ `isfahan`→`isfahan-city`، حذف ویرگول `(۱۳۹۵)`، اسکیمای `Dataset` کانونیکال، گاردهای رگرسیون، و کار `20261217-r0-verify-2.50.8.json`). گزارش: `docs/live-site/rankings-2.50.8-status.md`.

## ۲۰۲۶-۱۲-۱۷ | فاز ۰-الف رتبه‌بندی — گزارش زنده، بستن PR #486 و ثبت `DEC-20261217-07`

- گزارش سایت زنده تهیه شد (`site-probe.yml` سبز: `50163730589` و `50163735639`). ناهماهنگی `sa-gp-child 2.50.7` (درایو `1C311Ct5gj5lS-pLCfD4NdSEw0ym1lAdm`) در برابر `main` (`2.50.6`) ردیابی شد.
- به دستور مالک: PR #486 بسته شد (شاخه محفوظ)، مسیر **بدون پلاگین** طبق برنامهٔ اولیه تثبیت شد، و کارهای `20261217-r0-wp-agent-test.json` (آزمون زندهٔ `wp-agent`) و `20261217-r0-verify-2.50.6.json` (تأیید پس از بازگشت `2.50.7 → 2.50.6`) اضافه شدند. بازگشت قالب نیازمند کلیک مالک روی «بازگردانی فایل‌ها» در `wp-admin/admin.php?page=sa-gp-delta` است (`wp-agent` مسیر REST برای `SA_GP_Delta` ندارد).

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — **F17 ✅ · پروندهٔ نسخهٔ ۰.۱ بسته شد (۱۸/۱۸)** (`sa-gp-child 2.50.6` زنده)

- PR #483 ادغام شد (`761acfc`)، مالک `sa-gp-child 2.50.6` را نصب کرد و کار نهایی `wp-agent` (`50088271258`، `backup_id: 8235`) متاهای `sa_seo_title`/`sa_seo_description` برگهٔ `8227` را به‌روز کرد، کش LiteSpeed را پاک کرد و تأیید زنده گرفت (`follow, noindex` خالص روی فیلترها، CSV پاک `4,142` B، تیتر/توضیح/بنر جامع). گزارش: `docs/live-site/rankings-2.50.6-status.md`.

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — F16 ✅ (`2.50.5` تأیید زنده) و تحویل دلتای نهایی `2.50.5 → 2.50.6` (`F17 ⏳`)

- **F16 ✅:** PR #482 ادغام (`c2b38f6`)، نصب زندهٔ `2.50.5` و پروب `wp-agent` (`50084656466`): CSV پاک (`4,142` B، بدون هشدار و کش)، `<h1>` فارسی، ODbL، تهران `۲۱`، بنر و چیپ فعال و مورد پسند مالک.
- **F17 ⏳ (`2.50.6`):** اولویت `sa_rankings_robots` از ۱۰ به ۳۰ رسید (`noindex, follow` خالص بدون `index` کنار آن) و تیتر بنر/چیپ/`<h1>` به دستور مالک از «نرخ بیکاری» به «رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران» تغییر یافت (بدون دست‌زدن به ظاهر بنر). دلتای `sa-delta-2.50.5-to-2.50.6.zip` (۶ فایل، ۲۲۰٬۶۴۵ B، SHA-256 `84990b9d6279a3bc2ebd0a55150977c9c98c7ef7cfc7d389a98a4218d8e18dae`) در درایو (`19HGE7BEIvgliT1Y5GOTlABtDUswpqTht`) آپلود و هش‌چک شد. کار نهایی آماده: `20261217-f17-rankings-2.50.6-close.json`.

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — F12–F15 ✅، رفع ۷ ایراد زندهٔ F13 + بنر F15، و تحویل دلتای `2.50.4 → 2.50.5`

- **F12 ✅:** نصب زندهٔ `sa-gp-child 2.50.4` با `style.css` و `wp-agent ping` (`50076331897`، PR #481) تأیید شد.
- **F13/F14 ✅:** پروب فقط‌خواندنی `20261217-f13-rankings-probe.json` (`50076331897`) و ممیزی کد ۷ ایراد واقعی روی `2.50.4` یافت (`[BUG-20261217-01]`: هشدار `Deprecated: fputcsv()` PHP 8.4 درون CSV کش‌شده، نبود `.sa-rank-page` در مسیر `page.php`، حذف `.sa-lfs__hero` در `lfsSelect()`، `<h1>` انگلیسی، نبود ODbL در HTML، `index,follow` ماندن `?lfs=`/`?indicator=population`، و خطای شمارش `better` در تساوی‌ها ۲۳→۲۱ و ۱۲→۱۱). گزارش کامل فارسی در `docs/live-site/rankings-2.50.4-status.md` ثبت شد.
- **F15 ✅ و F16 ⏳ (`2.50.5`، PR #482):** پس از F14، هر ۷ ایراد رفع شد + بنر معرفی HTML+CSS خالص `.sa-fp-rank-banner` (بدون `<img>`) و چیپ در «چهار مسیر اصلی» + حذف `placeholder` تکراری `template-dashboard.php` + اتصال `test-rankings-lfs.php` به `build-gates.yml` (CI سبز `50078046548`). دلتای `sa-delta-2.50.4-to-2.50.5.zip` (۱۰ فایل، ۲۵۰٬۳۱۹ B، SHA-256 `98cd12b03bcd2bef1d0f0faf1fc9e6a55c0744fe5aa35a89ef9cd5da9e8504f4`، MD5 `0ef085b6fe03588d2937290b702a0505`) در درایو (`1v7PFb2XO97dvOGA06NWEX4ciCh7g7xgN`) بارگذاری و هش‌چک شد. گزارش: `docs/live-site/rankings-2.50.5-status.md`. کار پروب پس‌از‌نصب آماده است (`20261217-f16-rankings-2.50.5-probe.json`).

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — F12: تصحیح نسخهٔ زنده (`sa-gp-child 2.50.3`) و تحویل دلتای `2.50.3 → 2.50.4` به درایو

- **ریشه‌یابی شکست F12:** بررسی `theme.patch`، `inc/agent-ops.php`، `inc/agent-bridge.php` و `tools/gp-release/files/inc/gp-delta.php` تأیید کرد `sa-gp-child` عمداً `inc/github-updater.php` را بار نمی‌کند (بنابراین `theme-update` همیشه `sa_agent_no_updater` می‌دهد) و `SA_GP_Delta` هیچ مسیر REST در `sa-agent/v1` ندارد (فقط پیشخوان مدیر).
- **تصحیح نسخهٔ زنده:** ادعای قبلی `2.46.1` اشتباه خواندن پوستهٔ غیرفعال `sarzaminaryan-child` بود. پوستهٔ فعال زنده با سه شاهد (`theme-mods` نتیجهٔ `20261217-f12`، واکشی زندهٔ `sa-gp-child/style.css` و اسکرین‌شات پیشخوان مالک) **`sa-gp-child 2.50.3`** تأیید شد (`TD-07` درست بود).
- **تحویل دلتا:** `build.py` (تطابق ۱۰۰٪ با `baselines/2.50.4.json`، ۵۹۲ فایل، SHA-256 `56fd310d21ff49e5ff450020fc5759f943276b0cca993301e482bdd8be7e7e8b`) + `delta.py` ← `sa-delta-2.50.3-to-2.50.4.zip` (۱۰ فایل، ۲۵۶٬۸۲۵ بایت، SHA-256 `ed58d9eafe045bd1d71ea5eab3f99982503977dd11aa86aeacfb36e9a33b7a1a`، MD5 `7e2275742ed3b37e9f1f336ef630651e`). در پوشهٔ درایو `رتبه بندی شهرهای ایران` (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`) با شناسهٔ `1WNL7gBjCd_EWRHh03_YkU1EK7hJClJpx` بارگذاری و تطابق حجم/MD5/SHA-256 تأیید شد. سند: `docs/live-site/rankings-2.50.4-status.md`. (یادداشت: در این حساب درایو، پوشهٔ قدیمی `1bIiDR-TxvYuB2_kpNzcL06sj9Nmh1M_h` وجود نداشت.)
- **وضعیت:** هیچ نوشتنی روی سایت انجام نشد؛ **F12 منتظر نصب دستی مالک** از «سرزمین آریان ← به‌روزرسانی پوسته»، سپس F13–F17.

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ (ادامه): F9–F11 کامل شد، F12 با sa_agent_no_updater مسدود — توقف دستوری مالک تا همین‌جا

- **F9 ✅:** گیت‌های `ecbfc8d` سبز → `gh pr merge 475 --merge` → `386d20a`.
- **F10 ✅:** `release-child-theme.yml` run `50042662275` سبز؛ تگ + Release `sarzaminaryan-child-v2.50.4` (Latest).
- **F11 ✅:** PR #476 (فایل کار) ادغام؛ job `20261217-f11` (run `50045309883`) متای `sa_seo_title` روی صفحهٔ 8227 نوشت + cache-purge + probe: `<title>` زنده فارسی، robots `index,follow`، canonical خودش. نکته: تغییر post_title با 409 سایت رد می‌شود؛ متا مسیر درست است.
- **درس dispatch:** اولین اجرای F11 با «Build gate waiting» شکست چون بلافاصله بعد از merge اجرا شد؛ صبر تا سبز شدن build-gates همان SHA، بعد dispatch (به‌عنوان گیت محلی با `check_build_gate.py` قبل از dispatch تکرار شد).
- **F12 ⛔:** PR #477 (فایل کار + تیک‌های PHASES) ادغام (`13c4f09`)؛ job `20261217-f12-theme-2.50.4` (run `50048085610`) با `HTTP 500 sa_agent_no_updater` شکست — dead-end قدیمی `learnings.md` (قالب زنده updater ندارد). مسیر درست: `build.py`+`delta.py` → درایو → پیشخوان. **کشف مهم:** style.css زنده (با cache-buster) = **2.46.1**؛ ادعای «2.50.3 زنده» در TD-07 احتمالاً مثبت کاذب (آخرین theme-update موفق `20261208-theme-2.46.1`).
- **توقف دستوری مالک («تا همینجا ثبت کن. ادامه برای بعد»):** حافظه به‌روز شد؛ نشست بعدی از F12 (مسیر جایگین نصب) آغاز می‌شود.

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱: پیاده‌سازی کامل نرخ بیکاری استان‌ها (2.50.4) در PR #475 با گیت‌های سبز + پروتکل ادامهٔ خودکار فازبه‌فاز

- **F0–F8:** داده (تابستان ۱۴۰۴ با اعتبارسنجی سه‌گانه)، نقشهٔ ۳۱ استان (GeoJSON ODbL، corr=0.9698)، `inc/rankings-lfs.php` (جست‌وجو/کارت/نقشه/فهرست/CSV/بازخورد)، اتصال قالب/JS/CSS، نسخه 2.50.4، مستندات (I-11، رأی تک‌صفحه)، بازبازی گیت GP (`baselines/2.50.4.json`). تست: `test-rankings-lfs` ۱۱۸ + `test-rankings` ۲۷٬۲۰۷ سبز؛ ۵۲/۵۶ محلی. PR **#475** گیت‌ها سبز.
- **پروتکل مالک:** ادامهٔ خودکار تا اتمام پروژه + مجوز انتشار هر فاز قابل انتشار؛ ثبت در `PHASES.md` و `.memory/next-session.md`؛ فازهای F9–F17 (ادغام، ریلیز، عنوان، نصب زنده، راستی‌آزمایی، گزارش، بنر معرفی صفحهٔ اصلی، انتشار بنر، بستن).

## ۲۰۲۶-۱۲-۱۶ | ادغام PR #473، بستن تمام ۷ PR و ۵ Issue باز و ثبت کامل بدهی‌ها (`TD-09`–`TD-13`)

- **ادغام و پاک‌سازی PRها و Issueها (به دستور مالک):** **PR #473** با کامیت `06cd3ee` در `main` ادغام شد. تمام **۷ PR بازِ پیشین** (`#446`، `#423`، `#421`، `#389`، `#373`، `#304`، `#179`) و تمام **۵ Issue باز** (`#426`، `#427`، `#429`، `#432`، `#433` با وضعیت `not planned`) با کامنت توضیحی بسته شدند تا هیچ مورد بازی نماند. شاخه‌های بایگانی `origin/arena/dfebbd05-s-a-1` (`TD-02`) و `origin/arena/dd191150-s-a-1` (`TD-11`) حذف نشده‌اند.
- **ثبت بدهی:** `TD-06` به‌روزرسانی و `TD-09` تا `TD-13` (شامل `V02` سمت هاست، جلفا `8086`، PR #304 و `#426/#427` و `county-waves.json`، Issueهای `#429/#432/#433`، و باقی‌ماندهٔ `V03`–`V39` / بررسی دیداری `2.50.3`) به `docs/ops/TECH-DEBT.md` افزوده شدند. کار تازه تا دستور بعدی مالک متوقف است.

## ۲۰۲۶-۱۲-۱۶ | ادغام فاز ۲ (`PR #472`) و تکمیل فاز ۳ (`V01`/`V02`/جلفا) و فاز ۴ (مستندات و تریاژ)

- **ادغام فاز ۲:** PR #472 در `main` (`8dde0fec`) ادغام شد و `Build gates` روی `main` (`49921675947`) سبز شد. اجرای دستی فقط‌خواندنی `collect.yml` (`49921692965`) گام‌های `Install collector dependencies`، `Publish step summary` و `Upload report artifact` (`site-reports-49921692965`، `1821` بایت) را با موفقیت گذراند و از طریق annotations تأیید کرد که فعلاً **۰ از ۵ Secret** تنظیم شده است.
- **تأیید زندهٔ `2.50.3` (`TD-07`):** بررسی فقط‌خواندنی `/rankings/` و `/city/bileh-savar/` تأیید کرد که `sa-gp-child 2.50.3` روی سایت زنده نصب شده است (مقایسهٔ ۲–۳ شهرستان، فهرست ۳۱ استان/۴۸۳ شهرستان، نوار بالای «رتبه در ایران» و عددهای گردشده).
- **فاز ۳:** مشخص شد `V01` (`inc/telegram-bot.php`) در قالب فعال زنده `sa-gp-child` از `2.46.3` درون `tools/gp-release/theme.patch` رفع شده است؛ برای حفاظت دائمی، `tools/gp-release/test-v01-telegram-bot.php` (شامل شبیه‌سازی double-sanitize `#21989`) و `tools/gp-release/test_v01_and_build.py` (تطبیق کامل `baselines/2.50.3.json` و ۵۸۹ فایل + گاردهای `V01`/`V02`) ساخته و به `build-gates.yml` متصل شدند. هم‌ترازی قالب پایهٔ قدیمی `sarzaminaryan-child/inc/telegram-bot.php` به `TD-08` (هنگام `2.50.4`) موکول شد. برای `V02` چک‌لیست هاست `docs/ops/V02-PHP-ERROR-DISPLAY-CHECKLIST.md` نوشته شد (`S80` خصوصی ماند و صفر فراخوانی نمایش خطا در قالب تأیید شد). برای جلفا، بررسی فقط‌خواندنی زنده تأیید کرد نوشتهٔ `8086` در وضعیت `publish` است و هنوز HTML قدیمی ایستا دارد (به دلیل شرط `draft` در `article-zip.php:189–190` و تلهٔ `visit-guide.php:8–10`)؛ نتیجه در `docs/live-site/attraction-tracker/NEXT.md` ثبت شد.
- **فاز ۴:** گزارش تریاژ `docs/ops/TRIAGE-2026-12-16.md` (۷ PR، ۵ Issue، شاخهٔ `arena/dfebbd05-s-a-1`) نوشته شد (بدون بستن/حذف خودسرانه). `docs/ops/TECH-DEBT.md`، `PROJECT_STATUS.md`، `tools/gp-release/README.md`، `docs/live-site/rankings-2.50.3-status.md`، `SESSION-STATE.md`، `.agent/STATUS.md` و `.memory/` همگام‌سازی شدند.
- **وضعیت سایت زنده:** صفر نوشتن روی وردپرس.

## ۲۰۲۶-۱۲-۱۶ | ادغام فاز ۱ (`v2.50.3`)، ثبت بدهی فنی و تکمیل فاز ۲ (`collect.py` / `collect.yml`)

- **تکمیل و ادغام فاز ۱:** در نخستین اجرای CI روی PR #471 (`49916938026`)، پس از سبز شدن `no-array-cast`، گام `render-contract-fixture` روی تکرار پیوند استان←شهرستان در `#ranking-section` خطا داد (`[article]: expected 1, found 2`). با کامیت `c49a5900` پیوندهای سادهٔ درون `<section id="ranking-section">` در `tools/live-site/check_relation_html.py` از شمارش تکرار `[article]` مستثنا شدند (با تست در `test_relation_html.py` و مستندسازی در `docs/live-site/province-links/standard.md`). پس از سبز شدن `Protect Critical Files` (`49917680723`) و `Build gates` (`49917680696` و `49917664502`)، PR #471 در `main` (`534dc854`) ادغام شد. `Release child theme` (`49919385310`) ریلیز `sarzaminaryan-child-v2.50.3` را منتشر کرد و `Build gates` روی `main` (`49919385417`) سبز شد.
- **ثبت بدهی فنی:** دفترچهٔ `docs/ops/TECH-DEBT.md` با ۷ مورد (`TD-01` تا `TD-07`) ایجاد شد.
- **فاز ۲ (`scripts/collect.py` و `.github/workflows/collect.yml`):** پس از پژوهش روی GitHub Actions secrets، `googleapiclient.http` (`num_retries` و `socket.setdefaulttimeout`) و Bing Webmaster API، کل اسکریپت `scripts/collect.py` مقاوم‌سازی شد (بارگذاری تنبل و کش‌شدهٔ `google_credentials()` درون `try/except`، JSON خام/BOM و `base64`، نرمال‌سازی `GA4_PROPERTY_ID`، پیام خطای امن بدون نشت راز/`apikey`، بازآزمایی، تولید همیشگی `summary.json`/`summary.md` و `GITHUB_STEP_SUMMARY`). ۱۰ آزمون آفلاین در `scripts/test_collect.py` نوشته و به `build-gates.yml` متصل شدند. راهنمای `docs/ops/ANALYTICS-COLLECT-SETUP.md` ایجاد شد.
- **وضعیت سایت زنده:** هیچ نوشتنی روی وردپرس انجام نشد.

## ۲۰۲۶-۱۲-۱۶ | فاز ۱ — همگام‌سازی رتبه‌بندی ملی `2.50.3` و رفع ۴ مثبت کاذب `test_no_array_cast.py`

- **دستور کار:** اجرای فاز ۱ از برنامهٔ ۴فازی: آوردن کار رتبه‌بندی ملی `2.50.3` (`arena/dfebbd05-s-a-1`) روی `main`، رفع ۴ خطای `Array to string` در CI و باز کردن PR (با پژوهش در گیت‌هاب/گوگل برای راهکار بهتر و سریع‌تر).
- **یافته:** هر ۴ خطای `inc/rankings.php` (۱۴۸۰، ۱۷۶۸، ۱۸۸۰، ۱۸۹۴) در run `49663288693` مثبت کاذبِ `tools/live-site/test_no_array_cast.py` بودند؛ تمام ۱۰۸ فراخوانی `esc_*` و ورودی‌های `$_GET` (از مسیر `sanitize_text_field`) بازبینی شدند. ۲۷ فایل خام `county-*.txt` (~۲ مگابایت از موج `w28/w29` در ۱۰ دسامبر، دارای نسخه در Google Docs) و `tools/content-metadata/runs/ingest-last.log` عمداً روی `arena/dfebbd05-s-a-1` نگه داشته شدند تا ریشهٔ `main` با فایل‌های خام آلوده نشود و چیزی حذف نگردد.
- **تغییرات:** انتقال ۳۴ فایل رتبه‌بندی `2.50.0–2.50.3` (شامل `.memory/wiki/learnings.md` و `decisions.md` و `stack.md`) بدون تغییر در درخت `wp-content/themes/sarzaminaryan-child/`؛ ارتقای `tools/live-site/test_no_array_cast.py` (پوشاندن HTML/رشته/توضیح/heredoc، حوزهٔ تابع، پیش‌فرض پارامتر، `global` و `use(...)`، تفکیک سه‌تایی امن از `?:` و `??`، پیش‌فیلتر `RISKY`) و افزودن ۱۷ سنجه به `tools/live-site/test_no_array_cast_selftest.py`.
- **راستی‌آزمایی محلی:** `build.py` بستهٔ `sa-gp-child-2.50.3.zip` را با همان `SHA-256 78424a9c9a08ec00624cdc40f7679c7da7c780768821a19992505f6a87057631` و تطابق دقیق `baselines/2.50.3.json` ساخت؛ `test_no_array_cast.py` (۰ خطا، ~۰٫۵۵ ثانیه)؛ `test_no_array_cast_selftest.py` (۱۷/۱۷ سبز)؛ `node --check` برای `rankings.js` و `php-wasm-runner.mjs`؛ آزمون‌های پایتونِ `test_memory_protocol`، `test_ci_coverage`، `test_workflow_safety`، `test_build_gate`، `test_changed_counties`، `test_relation_html`، `test_render_fanout` همگی سبز.
- **وضعیت سایت زنده:** هیچ نوشتنی روی وردپرس انجام نشد.

## ۲۰۲۶-۱۲-۱۵ | بازسازی بخش آموزش کمپینگ — متن‌ها پاک، قالب‌ها منتشر، اجرای زنده منتظر نصب دلتا

- پوشهٔ درایو «آموزش و بقا» (۱۰ فایل) خوانده شد؛ گزارش `docs/camping-education/REBUILD-REPORT-2026-12-15.md`، بریف یکپارچه، مقالهٔ تازهٔ `backpack-packing-guide` (۵ FAQ، ۳ کارت WebP تولیدی). رد ماشینی از ۶۸ مقاله پاک شد (۵ مقاله ویرایش لحن)؛ لینت ۰ هشدار؛ `ready-guides.php` ۶۸ راهنما.
- قالب قدیمی ۲.۴۶.۱→۲.۴۶.۲: PR #449 ادغام؛ Build gates روی main پس از سه آزمون ناهمخوان (MAIN_CITY، figcaption کارت جایگزین، و `'12 // LICENSE_PLATE'`/`'13 // AREA_CODE'` در `section-identity.php` — PR #450) برای نخستین بار از ۱۳ دسامبر سبز شد؛ Release 2.46.2 منتشر. افزونهٔ ممیزی ۱.۲.۳.
- اجرای زندهٔ job ۰۱ در گام `theme-update` ایستاد: قالب فعال `sa-gp-child 2.46.10` به‌روزرسان گیت‌هاب ندارد. بستهٔ GP ۲.۴۶.۱۱ با `tools/gp-release/build.py` ساخته و دلتای ۸ فایلی به پوشهٔ تحویل‌های درایو رفت؛ job ۰۲ بدون theme-update و با پیش‌شرط `ping require_theme=2.46.11` (ویژگی تازهٔ `wp_agent.py`) آماده است (PR #451).
- **اجرای زنده انجام شد:** مالک دلتا را نصب کرد؛ job 02 (run 49510096706) موفق: ping قالب ۲.۴۶.۱۱، ۶۷ به‌روزرسانی پشتیبان‌دار، راهنمای تازه ID 8224 منتشر، کش پاک، پروب ۲۰۰.
- ابزار تازه: `tools/dev/php-wasm-runner.mjs` اجرای آزمون‌های PHP قالب بدون php محلی.

## ۲۰۲۶-۱۲-۱۴ | برنامهٔ اختصاصی الگوی جاذبه‌ها — تصمیم مالک، ۳ پایلوت و پژوهش لنگرها (بدون تغییر سایت)

- **دامنهٔ مالک:** قالب واحد + ۳ پایلوت برای تأیید، بعد گسترش به ۶۰؛ نقشه «شماتیک تمام‌خودکار» از مقصد/پارکینگ/شهر نزدیک/مختصات تأییدشده (سبز خودرو، خط‌چین پیاده، نشان سایت، مقیاس تقریبی؛ بدون ادعای مسیر دقیق) و دانلود SVG؛ امتیاز هر محور یک نمرهٔ واحد از دادهٔ وب + خوانش نظرها، با جملهٔ «پس از پژوهش از سطح اینترنت و نظرات مردم در سایت‌های مختلف…، به ترتیب این‌گونه گزارش شده» و بدون نام منبع در متن نمایان؛ منابع فقط در `report.sources` (پنل «منابع:» + ۴ برچسب اول با «؛»).
- **پایلوت‌ها (از `queue.csv`، نه در `live.csv`):** `ahvaz-karun-riverfront` (اهواز ۲۷۱ / خوزستان ۲۵۷) · `fandoqlu-forest-ardabil` (نمین ۱۴۶ / اردبیل ۳۳) · `shorabil-lake-ardabil` (اردبیل ۱۴۱ / اردبیل ۳۳). پیش‌نویس‌های قدیمی در `docs/live-site/attraction-drafts/{khuzestan,ardabil}/` باید بازنویسی شوند (جملهٔ تکراری، «تجربهٔ میدانی من»، مختصات قدیمی).
- **سند کامل:** `docs/live-site/attraction-tracker/PLAN-2026-12-14-template-3-pilots.md` — تصمیم‌ها، قواعد `sa-trip-draft/1` و whitelist متا، زنجیرهٔ اعتبار عکس، قواعد نقشه و KSES، ۸ محور `sa_trip_axes`، لنگرهای مختصات، وضعیت کاورها، تعارض‌های عددی، پرچم‌های باز و گام‌ها.
- **لنگرهای تازه (فقط Nominatim؛ Overpass در دسترس نیست):** فندقلو relation 9709958 → ۳۸٫۳۹۵۷۳/۴۸٫۵۵۷۵۴ (پارکینگ در OSM ثبت نیست؛ «پارکینگ» در کادر فندقلو خالی)؛ نمین ۳۸٫۴۲۴۰/۴۸٫۴۸۴۰؛ تله‌کابین حیران way 447684919 → ۳۸٫۴۱۷۳۵/۴۸٫۵۷۷۲۵؛ جاده تله‌کابین فندقلو ۳۸٫۴۱۰۸۷/۴۸٫۵۶۹۴۱؛ خانقاه–فندقلو ۳۸٫۳۹۵۰۳/۴۸٫۵۳۲۶۰. اهواز، شورابیل و پل‌ها/پارکینگ‌های ساحلی از قبل ثبت‌اند (سند بخش ۶).
- **کاور:** شورابیل آماده (panoramio، Alireza Javaheri، CC BY 3.0، ۴۹۲۸×۳۲۶۴؛ جایگزین‌ها CC BY-SA 4.0). فندقلو: گزینه‌های تازهٔ تأییدشده `File:Ardebil.jpg` (۴۰۳۲×۳۰۲۴، IranMinaEbrahimi، CC BY-SA 4.0) و سری `Autumn in the Namin Forest 1–12 (Mehr, 2025)` (۱۲۸۰×۸۵۳، Mohammad Dashti، CC BY 4.0) در برابر پانوراما ۱۲۴۷۲×۲۷۷۰. کارون: کاور تأییدشدهٔ با ابعاد کافی **ندارد** (فقط ۱۰۰۰×۶۶۷ «Karun River hosting migratory birds 01» و ۱۰۰۰×۶۶۲، هر دو CC BY 4.0) → نیازمند فایل مالک (`sa-archive`)، اصل Commons یا همان کیفیت پایین.
- **ابزار:** زیر php-wasm گارد `if ('cli' !== PHP_SAPI) exit;` در `tools/visit-lab/preview.php` بی‌صدا ۰ بایت می‌دهد (`PHP_SAPI === 'wasm'`)؛ رفع: پذیرش `cli`+`wasm`. API ویکی‌انبار فقط با `fetch_page`؛ `curl` مستقیم rc=35/000؛ `image_search` نام دقیق فایل را هدف نمی‌گیرد؛ Nominatim همیشه `viewbox`+`bounded=1`.
- **انجام‌نشده (عمدی):** هیچ فایل کد/قالب/دادهٔ پایلوت ساخته یا تغییر نکرد و هیچ انتشار/تغییر زنده‌ای نیست. قدم بعد: تعیین کاور فندقلو/کارون با مالک ← وصلهٔ گارد SAPI ← ساخت `tools/attraction-lab/` و ۳ بستهٔ پایلوت ← تأیید مالک ← دستهٔ ۶۰.

## ۲۰۲۶-۱۲-۱۴ | ۴۰۳ گوشی با VPN در برابر سایت سالم — بدون تغییر سایت

- **گزارش مالک:** اسکرین‌شات گوشی (VPN روشن) صفحهٔ `403 Forbidden — Access to this resource on the server is denied!` روی دامنهٔ اصلی نشان می‌داد؛ همهٔ مرورگرهای همان گوشی.
- **سنجش همان شب با کاوش فقط‌خواندنی رانر GitHub** (`site-probe.yml`، run `49402932348`، job `probe` `152057379062`، ۲۱:۵۷–۲۱:۵۸ UTC): **۳۱/۳۸ مسیر ۲۰۰، صفر ۴۰۳**؛ پنج ۳۰۱ عمدی، یک ۴۰۱ عادی ping بی‌احراز، `/this-page-should-be-404-xyz/` → ۴۰۴ درست؛ `/`، `/wp-login.php`، `/wp-json/`، `/province/tehran/`، `/city/tabriz/`، `/travel-guide/`، `/wp-sitemap.xml` سالم. DNS: `A → 88.135.68.12` بدون AAAA. **سایت سالم است؛ ۴۰۳ مخصوص IP همان اتصال VPN است** (صفحهٔ پیش‌فرض LiteSpeed پیش از وردپرس).
- **رد فرضیه‌های کد/افزونه:** Wordfence/iThemes روی سایت نیست؛ قالب هیچ ۴۰۳ صفحه‌ای نمی‌سازد؛ تنها `Deny from`/`Require all denied` مخزن `.htaccess` پوشهٔ پشتیبان `inc/guide-migrate.php` (`wp-content/sa-guide-backups/`) است که بی‌ربط به ریشه است. `.htaccess` ریشه در Git نیست.
- **تحویل:** سند `docs/ops/403-BLOCKED-VISITOR-2026-12-14.md` (سنجش + دستور کار مالک: تست بدون VPN، دیدن IP، IP Blocker سی‌پنل، Metrics → Errors، تیکت میزبان‌فا ۹۱۰۰۱۳۷۹-۰۲۱ با متن آماده)؛ `BUG-20261214-01` در `bugs.md`؛ `LEARN-20261214-01` در `learnings.md`.
- **هیچ تغییر زنده، `.htaccess`، افزونه یا تنظیم هاست انجام نشد.** قدم بعد: نتیجهٔ تست بدون VPN مالک؛ اگر باز شد ← پرونده از سمت سایت بسته است.

## ۲۰۲۶-۱۲-۱۴ | توقف موقت پروندهٔ مستقل آنالیز — دستور مالک

- پوشهٔ تخصصی `tools/seo-analytics/` مستقل از کد سایت تثبیت شد؛ `docs/site-analytics.md` نقشهٔ ابزارها، گزارش/دادهٔ خصوصی تاریخ‌دار، Drive/Sheets و محدودیت‌ها را ثبت می‌کند. README ریشه، TOOLBOX و README تخصصی به آن ارجاع دارند؛ دادهٔ حساب در Git عمومی قرار نگرفت.
- مالک خواست PR #447 ادغام و پرونده تا بعد بسته/متوقف شود. وضعیت نهایی ادغام در خود PR مرجع است؛ درخواست ادغام به معنی deploy یا فعال‌کردن collector نیست. تا دستور بعدی کار تازه، نصب/OAuth، trigger یا ممیزی جدید انجام نشود.
- ۷ تست Node و۵ Python قبلاً موفق؛ گیت کلی کارت MAIN_CITY خطا دارد و رفع/دورزدن آن در این پرونده انجام نشده است. هیچ تغییر سایت یا ارسال ایندکس مجاز/اجرا نشد.

## ۲۰۲۶-۱۲-۱۴ | گسترش مجاز ممیزی Google/Bing — سایت دست‌نخورده

- مجوز مالک برای استخراج و ممیزی فقط‌خواندنی گسترش یافت؛ اجرای تغییر سایت، robots/noindex، canonical، redirect، tag، ارسال sitemap یا درخواست index همچنان مجاز نشده است. صفر نوشتن زنده.
- ایمیل‌های Bing/Clarity و خروجی‌های اضافی Drive خوانده و منابع نامرتبط قرنطینه شدند. تصاویر تاریخی از وضعیت زنده جدا و تطبیق مستقل روزانهٔ دو خروجی GSC انجام شد. گزارش تفصیلی/متریک و شناسه‌های حساب فقط در مسیر ignored خصوصی و دفتر Sheets است، نه Git عمومی.
- `public_audit.py` و job دستی GET-only به `site-probe.yml` افزوده شد: HTTPS/TLS معتبر، origin محدود، سقف زمان/اندازه/تعداد، بدون secrets و بدون deploy. اجرای نهایی `49279158754` موفق؛ ۳۵ نمونه و همهٔ۷sitemap فرزند خوانده شد. این شواهد عمومی اثبات ایندکس یا لاگ موتور جست‌وجو نیستند.
- دانلود artifact به blob محدود بود؛ متادیتای صرفاً عمومی از API annotations بازیابی شد. تله: سقف notice در هر گام۱۰است، نه۴۸؛ خروجی فشرده و تست round-trip اصلاح شد. dispatch workflow تازه تا ثبت در default branch ممکن است404دهد؛ از `site-probe.yml -f mode=seo-evidence` روی همین شاخه استفاده شود.
- collector اجازهٔ دقیق فرستنده Bing/Clarity دارد؛ ۷ تست Node +۵ تست Python محلی موفق. خطای تشابه‌دامنه در توسعه با تست کشف و پیش از اجرای collector اصلاح شد. این موفقیت برابر CIسبز نیست؛ Build gates قبلاً در کارت MAIN_CITY شکست داشته و تغییر سایت برای رفع آن انجام نشد.
- گزارش پایه نهایتاً Driveشد؛ بارگذاری محاسبات مجدداً rate-limit خورد. گزارش تکمیلی وJSONممیزی در `tools/seo-analytics/private/2026-12-14/` تحویل محلی؛ collector/OAuth/trigger/APIخصوصی GSC/GA/Bing و تحلیل خودکار آینده فعال نشده‌اند. دفتر Sheets با مجوز جدید و نتایج به‌روز شد.
- قدم بعد: دادهٔ تازه/URLهای خصوصی پنل و انتساب GA، بررسی نتیجهٔ گوگل در برابرsnapshot فعلی، پیشنهاد موردی برای تأیید مالک؛ بدون تغییر زنده و بدون ارسال اطلاعات حساب به Gitعمومی.

## ۲۰۲۶-۱۲-۱۴ | دفتر مستقل تحلیل SEO — بدون تغییر سایت

- به درخواست مالک، `tools/seo-analytics/` جدا از سایت ساخته شد: Apps Script collector با Gmail فقط‌خواندنی، آرشیو MIME/پیوست، dedup، lock، قرنطینه property و ثبت needs_analysis؛ هیچ مسیر نوشتن سایت ندارد.
- Gmail خوانده شد؛ دفتر ۸برگی Sheets و آرشیو تاریخ‌دار Drive ساخته و دو خروجی سرچ‌کنسول snapshot شدند. گزارش خصوصی و دادهٔ حساب در `tools/seo-analytics/private/` و Drive/Sheets هستند؛ مخزن عمومی است و داده/شناسهٔ پیام نباید به Git برود.
- مهم: collector فقط آمادهٔ نصب است؛ Apps Script/OAuth/trigger اجرا نشده و تحلیل خودکار آینده یا sync دادهٔ خصوصی به GitHub فعال نیست. گزارش‌ها با property نامطمئن نباید ترکیب شوند.
- سقف انتقال فایل مانع بارگذاری گزارش کامل، محاسبات و بستهٔ نصب شد؛ شواهد استخراجی در Drive و خلاصه در Sheets ذخیره شد. گزارش کامل در فایل‌های نشست تحویل می‌شود.
- مرحلهٔ بعد: نصب و OAuth توسط مالک در Google، تأیید مقصد خصوصی و انتساب property، دادهٔ تازه و بررسی فقط‌خواندنی؛ هیچ پیشنهاد اجرایی تا تأیید صریح مالک اعمال نمی‌شود. کار زندهٔ قبلی جلفا در این نشست دست‌نخورده ماند.

## ۲۰۲۶-۱۲-۱۳ | وضعیت نهایی این مرحله

بازنویسی شهرستان‌ها پایان یافت؛ ۱۳۵/۱۳۵ در سه تطبیق تأیید شد. استخراج ۶۷۴ مقاله تمام، تحلیل سایت در جریان است. [مرجع مشترک](../../docs/live-site/audit-2026-12-13/)؛ ۳۹ ردیف باز، ابتدا V01 و V02. گزارش علائم است، نه دستور تغییر. داده خام و عکس پیشخوان عمومی نشود.

## ۲۰۲۶-۱۲-۱۳ — تحویل نوبت‌های ۱۰ و ۱۱ و بستن صف

**پایان صف تحویل شهرستان‌ها: ۱۳۵/۱۳۵، باقی‌مانده صفر (۲۰۲۶-۱۲-۱۳).** با دستور مالک ترتیب حفظ و دو نوبت آخر ۹+۹ شد.

- نوبت ۱۰: [batch10-counties.zip](https://drive.google.com/file/d/1e9G_FhCgDHJ2wVkZshRJKwpInHdBGYvL/view) و ۹ تکی در import-ready؛ 12006 واژه بدنه، PHP ۹/۹، شنگل شش‌تایی و امضا درون دسته و مقابل 117 متن قبلی صفر. MD5 هر ده فایل مطابق نسخه محلی.
- نوبت ۱۱: [batch11-counties.zip](https://drive.google.com/file/d/16zBBhKMWqrpt3FXiR_i0lgWEVMzhTBsF/view) و ۹ تکی در import-ready؛ 12069 واژه بدنه، PHP ۹/۹، شنگل شش‌تایی و امضا درون دسته و مقابل 126 متن قبلی صفر. MD5 هر ده فایل مطابق نسخه محلی.

فقط بسته‌های درون‌ریزی تحویل شد؛ این دو نوبت روی سایت درون‌ریزی یا منتشر نشدند. شناسه‌ها و مبنای داده‌ها در `docs/live-site/county-import-delivery-process.md` §۶.۱۱ و §۶.۱۲.

## ۲۰۲۶-۱۲-۱۳ — تحویل w32

**نوبت ۹ تحویل شد (۲۰۲۶-۱۲-۱۳)** — [batch9-counties.zip](https://drive.google.com/file/d/1tCXx7RXm6HEaeGCxy4-bJ4hMZ3OJ_8te/view) و ۱۴ زیپ تکی در import-ready، تطبیق MD5 هر ۱۵ فایل. PHP: ۱۴/۱۴، شنگل شش‌تایی و امضا درون نوبت و نسبت به ۱۰۳ متن پیشین: صفر. بدون انتشار در سایت.

**بعدی: نوبت ۱۰ — ۱۵ شهرستان، ورزنه تا بیضا**؛ فهرست در `docs/live-site/county-import-sop-remaining-101.md` و شناسه‌های نوبت ۹ در `docs/live-site/county-import-delivery-process.md` §۶.۱۰. از ۱۳۵ شهرستان، ۱۱۷ تحویل و ۱۸ باقی مانده است.

## ۲۰۲۶-۱۲-۱۱ — یتیم واقعی صفر: اصلاح شمارش لینک قالبی

- **تست قرارداد لینک طبق دستور مالک:** ۴ هاب (`/city/` ۲۲۷۲ · `/travel-guide/` ۵۹۶ · `/province/` ۵۸۶ · `/attraction/` ۴۸۴)؛ پسوند `-city` فقط روی ۱ شهر (`isfahan-city`). هنجار = نامک بدون پسوند.
- **ریشه:** `seo_audit.py` سه لینک قالبی را نمی‌دید — `design-2026.php:818`، `single-city.php:46`، `section-identity.php:466`.
- **اعتبارسنجی زنده:** `/city/ramshir/` سالم (۲٬۲۸۰ واژه) · `/province/khuzestan/` کارت رامشیر لینک‌دار · `/province/kermanshah/` هر ۴ شهر کارت دارند.
- **نتیجه:** ۴۰ شهر بدون لینک بدنه → ۳۲ کارت استان + ۸ مرکز استان → **صفر یتیم واقعی**.
- **۲۸ شهر باقی‌مانده نبودند:** همه بازسازی‌شده، `post_date` ۲۰۲۶-۱۰-۰۲…۰۷.
- `test_seo_audit.py` تازه — ۲۰ بررسی ALL PASS. `db-truth.json` `orphan_total: 0`.
- PR #438 `ea30e8bf` · GitHub #430 CLOSED · LAK-41 Done.

---

## ۲۰۲۶-۱۲-۱۱ — صندوق ابزار v1.0 + تصحیح «۴۲ یتیم» ← ۲۸

- **صندوق ابزار:** `docs/TOOLBOX.md` (۱۲ بخش) + `tools/toolbox/build_toolbox.py` (منبع یکتا) + ۶ CSV در `docs/toolbox/` = ۲۰۶ ردیف (۱۰۸ ابزار + ۴۵ Drive + ۱۱ شیت + ۲۵ Supabase + ۱۵ Linear + ۲ Notion).
- **شیت** `1VgdnSoflpzhtMs8RRHkjN7kB6jvl6FD7KplmowjmJCo` با ۷ برگ؛ سند Drive `1tG2WP1T…`؛ هر دو در پوشهٔ `1U3UdLclK…` و ستاره‌دار.
- **تصحیح یتیم:** ۴۲ ← **۲۸**. تفکیک ۴۸۳ شهر: ۴۴۳ حل‌شده · ۱۲ لینک-هست-تارگت-خالی (۶۱ لینک) · ۲۸ بدون لینک. اثبات: `/city/tehran/` سالم است.
- **دو ادعای رد‌شده:** نامک‌های `-city` غلط بود (۴۷۳ از ۴۸۳ نامک بدون پسوند) · «۳۹ شهر در رجیستری نیست» غلط (فقط ۸ مرکز استان).
- **`db-truth.json` ردیابی شد** (در `.gitignore` بود و تصحیح گم می‌شد).
- **PR #435** `154c8156` (صندوق) · **PR #436** `63abf48e` (تصحیح یتیم). GitHub #430 و Linear LAK-41 بازنویسی شدند.

---

## ۲۰۲۶-۱۲-۱۱ — فاز ۲: Supabase + تحلیل لینک/تکرار + داشبورد

- ساخت schema `cm_*` (posts/meta/links/targets/dups/imports/config) با RLS و RPCهای security-definer.
- `import_csv.py`, `analyze_links.py`, `dup_check.py`, `arm_ingest.py` + گردش‌کار `content-metadata-ingest.yml` (push-trigger روی `trigger/ingest.json`).
- اجرای واقعی: ۶۸۱ مقاله، ۴٬۳۳۰ لینک، ۹۲۵ مقصد، ۱۱ شکست: ۵ داخلی + ۱۰۵ زیرساختی، ۰ تکرار.
- داشبورد Sheets `1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg`؛ توضیح در plan §۱۳.
- فایل Drive پس از واردکردن دوباره خصوصی شد.

# معماری و اسکلت‌گذاری خط تولید متادیتای محتوا — ۲۰۲۶-۱۲-۱۱

- **دستور مالک:** «استخراج مهم‌ترین اطلاعات ۶۰۰ مقاله، ویرایش گروهی، جایگزاری تمیز؛ لایه‌لایه و وظیفه‌تکی؛ اول تحقیق.»
- **تحقیق:** منابع گوگل (title link, snippet, meta tags)، وردپرس رسمی (REST pagination, Application Passwords, `register_post_meta`, `register_rest_route` + `permission_callback`)، Yoast REST meta، و مخازن GitHub `trimarkdigital/yoast-bulk-meta`، `WPPlugins/bulk-seo-meta-editor-for-ai-agents`، `CrawlCove/wordpress-seo-connector`، `ItinerisLtd/wp-cli-post-meta-import`، `aamirtechs/wp-seo-doctor`، Rank Math KB، techearl.
- **خروجی‌ها:** سند معماری، افزونهٔ فقط‌خواندنی، Google Sheets PoC (۲۵ ردیف، README، اعتبارسنجی، قالب شرطی، قفل ستون)، `program-state.json`، Linear LAK-31…LAK-39 با برچسب «متادیتا»، Notion A-31، به‌روزرسانی چهار فایل حافظه.
- **دام‌های ثبت‌شده برای نشست بعد:** خواندن >۱۵۰ ردیف Sheet برش می‌خورد → بازهٔ ۱۲۰تایی؛ `per_page` وردپرس ≤۱۰۰؛ `200 OK` اثبات ذخیرهٔ متا نیست → verify؛ `register_post_meta` بدون `show_in_rest`/`auth_callback` نوشتن را بی‌صدا دور می‌ریزد؛ منبع سئو `sa_*` است نه `rank_math_*`.
- **نوشتن زنده:** صفر. تا تأیید مالک، `apply` ممنوع.

# انتشار زندهٔ سمیرم (اصفهان) طبق فرمول سایت — ۲۰۲۶-۱۲-۱۰

- **دستور مالک:** «این شهرستان سمیرم اصفهتن رو طبق فرمول سایت منتشر کن» با الزام رعایت ۱۰ تلهٔ ممنوعه `SESSION-STATE.md`، ممنوعیت `gh run watch` و به‌روزرسانی هم‌زمان `.memory/` و `SESSION-STATE.md`.
- **کار انجام‌شده:** ساخت `replace_src/data/semirom.json` از مقالهٔ مالک در قالب تمپلیت منتخب (هفت بخش اجباری + `food`، ۲٬۲۶۳ واژه، دو منبع مستقل، پیوند یک‌بار به استان اصفهان و دو شهرستان هم‌مرز)، بریف `briefs/semirom.md`، بیلد با `county_page.py`، جاب `jobs/20261210-w27-semirom.json`.
- **گیت‌ها:** `check_template` ۱/۱ OK · `selected_template_filter` PASS (تکی و با پیکرهٔ زنده) · `voice_strip --check` = ۰. رفع‌ها: استناد درون‌متنی («در گزارش‌های…»)، «لازم است»، «باید»، پیوند تکراری `/city/shahreza/`، حذف خط ویکی‌پدیا.
- **انتشار:** PR #424 merge → Build gates `48608997021` success → `wp-agent` `48609854326` success → backup `7828` → probe `/city/semirom/` `200`. نتیجه: `results/20261210-w27-semirom.json`.
- **شمارنده:** ۳۴۶/۴۸۳ (`w27` ۱۱/۲۰). گام بعد: ۹ شهرستان باقی‌ماندهٔ `w27` و ارتقای `minudasht`.

# ادامهٔ نوشتن مقالات شهرستان — موج `w27` دستهٔ ۱ منتشر شد — ۲۰۲۶-۱۲-۰۹

- **دستور مالک:** «ادامه نوشتن مقالات شهرستان» + تأیید انتشار («چرا منتشر نکردی...؟»). خواندن اجباری انجام شد: `SESSION-STATE.md`، `.memory/wiki/hot.md`، `.memory/wiki/roadmap.md` (+ `AGENTS.md`).
- **۵ شهرستان دستهٔ ۱ `w27` منتشر شد:** `khalkhal` (`145`/`7784`, اردبیل)، `khormoj`/دشتی (`204`/`7786`, بوشهر)، `ramian` (`445`/`7788`, گلستان)، `sib-va-suran` (`313`/`7790`, سیستان و بلوچستان)، `kavar` (`337`/`7792`, فارس).
- **کارهای انجام‌شده:** ساخت/بازنویسی `replace_src/data/<slug>.json`؛ ارتقای `ramian` از پیش‌نویس قدیمی (حذف استناد درون‌متنی/کلید source در پاراگراف‌ها، افزودن `modern/food/food_list`، تکمیل متا، اصلاح مختصات/جمعیت شهری)؛ ساخت بریف‌های `docs/live-site/briefs/{khalkhal,khormoj,ramian,sib-va-suran,kavar}.md`؛ ساخت outbox با `county_page.py`؛ جاب `tools/wp-agent/jobs/20261209-w27-batch-1.json`.
- **گیت‌ها:** build 5/5 PASS؛ `check_template.py` 5/5 PASS؛ `voice_strip --check` = 0 باقی‌مانده برای هر ۵؛ `selected_template_filter.py` بدون FAIL (NOTE نرم)؛ هم‌پوشانی شینگل ۸واژه‌ای درون‌دسته ۰.
- **رفع‌های حین گیت:** حذف حرف عربی «ة» در منبع `cgie_khormoj` (khormoj)؛ حذف عبارت جای‌نگهدار «انجام شود» (kavar)؛ بازنویسی ۲ جمله برای حذف هم‌پوشانی شینگل (khormoj/kavar).
- **انتشار:** PR #416 merge → Build gates main `48408957856` سبز → `wp-agent` run `48409743103` **success** → cache-purge + probe **۵/۵ HTTP 200**. نتیجه `tools/wp-agent/results/20261209-w27-batch-1.json`.
- **شمارندهٔ زنده:** **۳۴۰/۴۸۳** (`w27` تا این لحظه ۵/۲۰).
- **گام بعد:** دستهٔ ۲ `w27` (`takab`, `divandarreh`*، `garmsar`, `germi`, `ahram`)؛ ارتقای `divandarreh`/`minudasht` پیش از انتشار.

# نسخهٔ `2.46.0` قالب فرزند (فاز ۵): یکپارچه‌سازی سه‌بعدی ۴ هاب مادر، منوی همبرگری شیشه‌ای مات و رفع باگ اپرا با `/iran-map/` — ۲۰۲۶-۱۲-۰۸

- **رفع دائمی مشکل «نقشه تعاملی» در اپرا (`inc/dashboard.php`, `inc/guide-hub.php`, `inc/seo.php`, `template-dashboard.php`, `front-page.php`, `template-tarin-ha.php`):** افزودن مسیرهای مجازی `/iran-map/` و `/interactive-map/` (`sa_iran_map=1`) با پاسخ `200`، کانونیکال به `/dashboard/`، تابع `sa_dashboard_nav_url()` و بازنویسی خودکار منوی دیتابیس (`wp_nav_menu_objects`) برای عبور از ریدایرکت ۳۰۱ کش‌شدهٔ قدیمی در اپرا.
- **منوی همبرگری شیشه‌ای مات و تکمیل هدر/فوتر (`header.php`, `footer.php`, `inc/design-2026.php`, `assets/css/child.css`, `assets/js/sa-2026.js`):** طراحی پنل موبایل Frosted-Glass با دکمهٔ متحرک سه‌خطی به ضربدر، جست‌وجوی سریع، کارت‌های ۷ بخش اصلی و لینک‌های اعتماد تأییدشده (`sa_seeded_page_link()` شامل `privacy` و `/city-contrib/`).
- **بازطراحی سه‌بعدی ۴ هاب اصلی و تک‌صفحهٔ راهنما (`archive-province.php`, `archive-city.php`, `archive-attraction.php`, `legacy/archive-{province,city}.php`, `inc/guide-hub.php`, `template-parts/2026/guide-hub.php`, `template-parts/content-single-post.php`, `inc/seo.php`):** اطلس ۳۱ استان با فیلتر ۵ پهنه و فهرست متنی قابل‌خزش؛ هاب یکپارچه و بدون‌تکرار شهرستان‌ها به تفکیک استان با عنوان سئوی `شهرستان‌های ایران`؛ جست‌وجوی `sa_q` و حذف تکرار `شهرستان شهرستان` در گنجینهٔ دیدنی‌ها؛ و هدر سه‌بعدی و عنوان «مهارت‌های طبیعت‌گردی، کمپینگ و سفر» در `/travel-guide/` و صفحات تکی راهنما.

# نسخهٔ `2.45.1` قالب فرزند: بازطراحی صفحهٔ نخست (`/`)، پالایش نقشهٔ تعاملی (`/dashboard/`)، رفع فیلتر زمانی «ترین‌ها» (`/tarin-ha/`) و درگاه واحد `SESSION-STATE.md` — ۲۰۲۶-۱۲-۰۸

- **صفحهٔ نخست (`front-page.php`, `inc/home-sections.php`, `inc/design-2026.php`, `inc/schema.php`, `data/attractions.php`, `assets/css/child.css`, `assets/css/sa-2026.css`):** افزودن قاب بصری هیرو (`fetchpriority="high"`) و گسترش ایندکس جست‌وجوی آنی به راهنماهای سفر؛ چیدمان ۶ نماد میراث جهانی/ژئوپارک از ۶ استان متمایز در صدر `data/attractions.php` با نگاشت `aliases` نامک‌های زندهٔ وردپرس؛ افزودن کاوشگر ۵پهنه‌ای ۳۱ استان (`sa_home_province_regions()`) و ویترین ۴ راهنمای سفر (`sa_home_featured_guides()`) با کاور WebP؛ اصلاح پیوند مقالات اخیر به `/city/` و افزودن نود `CollectionPage` (`hasPart`) در JSON-LD.
- **نقشهٔ تعاملی (`template-dashboard.php`, `assets/css/dashboard.css`, `assets/js/dashboard.js`, `inc/seo.php`):** حذف تکرار لوگو و دکمهٔ بازگشت در حالت قاب‌دار (`body.sa-dash--framed`)، افزودن پیوند متقابل به `/tarin-ha/` و آرشیوهای استان/شهر، حذف پسوندهای انگلیسی زائد در تب‌ها و رفع نشت CSS در توضیح متای سئو.
- **ترین‌های سرزمین آریان (`inc/tarin-ha.php`, `template-tarin-ha.php`, `assets/css/tarin-ha.css`, `tests/test-tarin-ha.php`, `inc/seo.php`):** افزودن `sa_tarin_ha_resolve_era()` تا هر ۱۳۶ چهره به‌طور قطعی در `pre` (`۲۶`) یا `post` (`۱۱۰`) قرار بگیرند (`pre + post === 136`)، ارتقای هدر ویترینی با ۴ شاخص کلیدی و پیوند مستقیم به `/dashboard/` و افزودن توضیح متای اختصاصی سئو.
- **حافظهٔ عملیاتی (`SESSION-STATE.md`, `AGENTS.md`, `.memory/`):** تثبیت `SESSION-STATE.md` به‌عنوان درگاه کانونی شروع نشست برای پرامپت ثابت مالک؛ تولید مقالهٔ جدید فعلاً در نقطهٔ **۳۳۵/۴۸۳** به دستور مالک متوقف است.

# فاز ۳ — پژوهش، نگارش، یکتاسازی و انتشار زندهٔ ۱۵ شهرستان باقی‌ماندهٔ موج `w26` (۲۰/۲۰ زنده → ۳۳۵/۴۸۳) — ۲۰۲۶-۱۲-۰۸

- **ممیزی و پژوهش مستند (`docs/live-site/briefs/*.md`):** ممیزی هر ۲۰ شهرستان موج `w26` نشان داد ۵ شهرستان (`tuyserkan`, `asadabad`, `kahnuj`, `astara`, `rigan`) از پیش زنده و `PASS` هستند، ۵ شهرستان پیش‌نویس خام داشتند و ۱۰ شهرستان فاقد داده بودند. برای هر ۱۵ شهرستان، بریف پژوهشی مستند با URLهای عمیق (صفر منبع ویکی‌پدیا و صفر URL ریشهٔ دامنه) و بررسی اسلاگ‌های مجاز همسایه در `data/counties.php` تدوین شد.
- **ساخت، یکتاسازی و عبور ۲۰/۲۰ از گیت‌ها (PR #409 → `3929f48`):** هر ۱۵ فایل `tools/wp-agent/replace_src/data/<slug>.json` و بسته‌های `outbox/20261117-replace-<slug>/` با `county_page.py` کامپایل شدند؛ با متنوع‌سازی جملات سرشماری `intro[1]` و سوخت‌گیری `stay`، خروجی `wave_overlap.py w26` از `9` جفت بالای ۴ به **`0` جفت بالای ۴** رسید (`selected_template_filter` ۲۰/۲۰ `PASS`، `voice_strip --check` = `0`).
- **انتشار زنده در سه دستهٔ ۵تایی (`wp-agent.yml` مسیر A):**
  - دستهٔ ۱ (`20261208-w26-batch-1.json`، run `48289690781` → `e12eaae`): `bagh-e-malek` `276`/`7747`, `aran-bidgol` `167`/`7749`, `ganaveh` `203`/`7751`, `abadeh` `333`/`7753`, `mahmudabad` `537`/`7755` — پروب ۵/۵ `200`.
  - دستهٔ ۲ (`20261208-w26-batch-2.json`، run `48290213646` → `0234c1b`): `konarak` `312`/`7757`, `bavi` `277`/`7759`, `bostanabad` `108`/`7761`, `damghan` `298`/`7763`, `omidiyeh` `272`/`7765` — پروب ۵/۵ `200`.
  - دستهٔ ۳ (`20261208-w26-batch-3.json`، run `48291344762` → `1f3e70c`): `eqlid` `334`/`7767`, `shahin-dezh` `136`/`7769`, `lamerd` `335`/`7771`, `sepidan` `336`/`7773`, `bijar` `397`/`7775` — پروب ۵/۵ `200`.
- **همگام‌سازی کاتالوگ و Linear:** `tools/catalog/build_catalog.py` با `W26_LIVE_SLUGS` به‌روز شد و `content-catalog/` شمار جدید **۳۳۵ زنده / ۱۴۸ مانده** را ثبت کرد؛ ایشو `LAK-27` به `Done` منتقل شد.

# تکمیل کامل عملیات اول (فاز ۱ + فاز ۲): قالب `2.44.0`، مهاجرت ۶۷ راهنمای کمپینگ، بستن ۲۰/۲۰ موج `w25` و ارتقای CTR سرچ کنسول — ۲۰۲۶-۱۲-۰۸

- **فاز ۱ — ارتقای استاندارد ۲۰۲۶ و مهاجرت راهنماها (`48222579920`، کامیت `5292031`):**
  - انتشار و نصب نسخهٔ `2.44.0` قالب فرزند `sarzaminaryan-child` (PRهای #403 و #404؛ حذف اسکیمای بازنشستهٔ `FAQPage` می ۲۰۲۶ از تمام صفحات با حفظ نمایش آکاردئونی پرسش‌ها).
  - مهاجرت کامل **۶۷/۶۷** مقالهٔ کمپینگ و بقا به پست‌تایپ مستقل `guide` (`migrated_count: 67`, `pending_count: 0`, پشتیبان `guides-20261120-201223.json`)؛ حذف `wp-sitemap-posts-post-1.xml` از `/wp-sitemap.xml` و رفع ایندکس دوگانهٔ سرچ کنسول.
- **فاز ۲ — تکمیل موج `w25` و جهش CTR صفحهٔ اول گوگل (`48223050804`, `48224828504`, `48225487159`):**
  - بازنویسی ضدتکرار و انتشار ۷ شهرستان دستهٔ ت موج `w25` (`firuzabad` `330`/`7709`, `esfarayen` `72`/`7711`, `sardasht` `134`/`7713`, `qayenat` `243`/`7715`, `malekan` `115`/`7717`, `azarshahr` `106`/`7719`, `astaneh-ye-ashrafiyeh` `460`/`7721`) با کاهش هم‌پوشانی شینگل ۸واژه‌ای موج `w25` از `88` به **`0`**، به‌همراه پاک‌سازی ۵ صفحهٔ دیگر موج `w25` (`buin-zahra` `355`/`7723`, `naqadeh` `139`/`7725`, `sarab` `112`/`7727`, `ramhormoz` `285`/`7729`, `masjed-soleyman` `292`/`7731`) و پروب ۱۲/۱۲ `200`.
  - بازنویسی و انتشار متای سئوی ۷ شهرستان پرنمایش صفحهٔ اول گوگل با CTR پایین (`baharestan` `220`/`7733`, `andimeshk` `274`/`7735`, `shahreza` `164`/`7737`, `karun` `289`/`7739`, `roshtkhar` `1309`/`7741`, `raz-jargalan` `77`/`7743`, `miandoab` `138`/`7745`) و پروب ۷/۷ `200`.
- **رفع باگ‌های زیرساختی `wp-agent` (PRهای #405، #406، #407):**
  - `[BUG-20261208-06]`: بازآزمایی ۳نوبتهٔ TCP در `probe_url()` و مکث ۸ثانیه‌ای استقرار کارگرهای LiteSpeed پس از `cache-purge` کامل در `theme-update` + ذخیرهٔ رسید خطای سطح بالای `refused`.
  - `[BUG-20261208-07]`: پاک‌سازی `active['intent']` بین گام‌های پیاپی `update` در `job_state.py` و شکار `TimeoutError`/`OSError` در `Client.call()` + قابلیت `acknowledge_reconciled_job`.
- **به‌روزرسانی کاتالوگ و شمارنده‌ها:** `content-catalog/` و `docs/live-site/wave-plan-w25-plus.md` بازتولید شدند؛ شمار شهرستان‌های زنده **۳۱۹ از ۴۸۳** و باقی‌مانده **۱۶۴** (`۶۰` پیش‌نویس موجود، `۱۰۴` بدون متن).

# استقرار کاتالوگ جامع ۴بخشی (`content-catalog/`)، اتصال شیت سرچ کنسول ۲۰۲۶-۱۲-۰۸ و سبک‌سازی ایمن مخزن — ۲۰۲۶-۱۲-۰۸

- پژوهش کامل استانداردهای ۲۰۲۶ گوگل (E-E-A-T مقاصد سفر، GEO، بازنشستگی ریچ‌ریزالت `FAQPage` از ۷ می ۲۰۲۶ و الزام هم‌خوانی ۱۰۰٪ متن با JSON-LD) انجام شد.
- شیت سرچ کنسول `1qoV_r3Z7IU-gtDc0YcrqTxrZG246Lc0eo0LSyNnKSvY` خوانده شد و در `content-catalog/data/gsc-2026-12-08.json` ذخیره گردید (شناسایی ۲۵ مقالهٔ کمپینگ با ایندکس دوگانهٔ `/<slug>/` و `/travel-guide/<slug>/` که طبق قانون ایمنی بدون دست‌زدن به سایت زنده برای تصمیم مالک گزارش شد، به علاوهٔ فهرست شهرستان‌های پرنمایش با CTR پایین در صفحهٔ اول گوگل).
- ابزار `tools/catalog/build_catalog.py` + `tools/catalog/test_catalog.py` نوشته شد و ۶ سند کاتالوگ مرجع در `content-catalog/` تولید گردید.
- حدود ۲۱ مگابایت فایل منسوخ و بی‌ارجاع (`reports/cleanup/`, `backups/cleanup-20261018-180852/`, `piano_laxpartem/`, `attachments/`, `samples/` و ۱۸ مورد یتیم در `outbox/` و `results/`) با حفظ کامل قفل `jobs↔results` حذف شد. تله‌های پلتفرم در `[LEARN-20261208-02]` و `SESSION-STATE.md` ثبت شدند.

# راه‌اندازی نقش هماهنگ‌کنندهٔ محتوا، راستی‌آزمایی کانکتورها و ساخت `SESSION-STATE.md` — ۲۰۲۶-۱۲-۰۸

- پروتکل شروع نشست کامل اجرا شد؛ `SESSION-STATE.md` در ریشهٔ مخزن ساخته شد؛ اتصال زندهٔ `Supabase` (`articles`, `sources`, `embeddings`, `vector`), `Linear` (`LAK`), `Notion` و `Google Docs/Drive` بررسی و تأیید شد. شمارندهٔ زنده بدون تغییر: **۳۱۲ از ۴۸۳** شهرستان.

# انتشار پاک‌سازی صدا (۸ صفحهٔ زندهٔ w25) — ۲۰۲۶-۱۲-۰۸

- دو PR: `#400` (قاعده + گارد + ابزار + پاک‌سازی w25) و `#401` (پاک‌سازی همهٔ ۳۷۴ پیش‌نویس: ۲۰۷ جمله خودکار، ۴۷ دستی، `left_for_hands=0`) — هر دو squash-merge شدند.
- انتشار: run `48004458163` → ۸ صفحه `update` + `cache-purge` + `probe 8/8 = 200`؛ پشتیبان‌ها `7682`–`7696`.
- ۱۳ پیش‌نویس نسل قبل (بدون بخش `modern`) در `replace_src/voice_manual_fixes.json` به‌عنوان `legacy_drafts_pending_rewrite` ثبت شده‌اند و هنگام بازنویسی پاک می‌شوند.

# ممنوعیت استناد درون‌متنی + پاک‌سازی موج ۲۵ — ۲۰۲۶-۱۲-۰۸

- **دستور مالک:** دیگر هیچ متنی با «به گفتهٔ …»، «به گزارش …»، «به معرفی …»، «همان منبع»، «به نقل از»، «به روایت» یا نام خبرگزاری نوشته نمی‌شود؛ منابع فقط در پایان صفحه.
- **زیرساخت:** §۹٫۱ در `county-selected-template.md` + قانون ۱۴ در `AGENTS.md`؛ گارد `check_voice()` در `check_template.py` (FAIL) با تست؛ ابزار `voice_strip.py` (تشخیص/اصلاح خودکار، حفظ تورفتگی فایل، نگه‌داشتن تاریخ‌ها).
- **نتیجهٔ پاک‌سازی:** ۴۵۱ مورد در بدنهٔ ۱۳۳ فایل؛ ۱۴۹ جمله خودکار + ۴۹ جمله w25 دستی + ۵۹ بازنویسی دستی از پیش انجام‌شده؛ w25 صفر مورد. باقی: ۴۹ جمله در پیش‌نویس‌های w26–w34 (گارد جدید مانع انتشارشان می‌شود).
- **انتشار:** `jobs/20261208-w25-voice-clean.json` (۸ صفحهٔ زنده) — منتظر اجرا.

# انتشار دستهٔ ب موج ۲۵ + رفع قفل دروازهٔ گیت — ۲۰۲۶-۱۲-۰۸

- **دستهٔ ب (۵ شهرستان):** `jobs/20261208-w25-batch-b-tidy.json`، اجرای `47996138343`، `ok: true` — بناب `109`/`7664`، کبودرآهنگ `1926`/`7666`، دماوند `216`/`7668`، سراب `112`/`7670`، بوئین‌زهرا `355`/`7672`؛ `cache-purge [109,1926,216,112,355]`؛ `probe` ۵/۵ `200` + `index, follow` + `h1=1` + `og:image 200`. شمار زنده: ۳۰۸.
- **دستهٔ پ (۴ شهرستان):** تلاش اول `47996323780` در گام «Verify build gates» شکست (`BUG-20261208-04`)؛ پس از رفع دروازه (PR #398) اجرای `47997374932` موفق شد: دشت آزادگان `283`/`7674`، رودبار جنوب `1858`/`7676`، رامهرمز `285`/`7678`، مسجدسلیمان `292`/`7680`؛ `cache-purge` ۴ شناسه؛ `probe` ۴/۴ `200` + `index, follow` + `h1=1` + `og:image`. **شمار زنده: ۳۱۲**.

# موج `w25` — ضدتکرار و آماده‌سازی دستهٔ ب و پ، نقشهٔ موج‌به‌موج — ۲۰۲۶-۱۲-۰۸

- **وضعیت صف:** ۳۰۳/۴۸۳ زنده، ۱۸۰ مانده؛ ۱۶ شهرستان موج `w25` باقی است و همه پیش‌نویس دارند.
- **گیت‌های ۱۶ شهرستان:** همه با `county_page.py` بازسازی شدند؛ فیلتر منتخب ابتدا ۴ FAIL داشت (فیروزآباد، اسفراین، ملکان، آستانه اشرفیه — تکرار مفهوم `modern` با `history`/`introduction`) که با بازنویسی/حذف همان پاراگراف رفع شد؛ گارد نثر بوئین‌زهرا یک ایراد داشت (۷ جمله با آغاز «معرفی سایت») که متنوع شد.
- **ضدتکرار:** سنجهٔ `wave_overlap w25` پس از بازسازی نشان داد بیشترین تداخل موج، پاراگراف‌های قالبی مشترک است (فیروزآباد↔اسفراین ۸۸، قائنات↔آذرشهر ۶۰، سردشت↔آستانه ۴۳). دستهٔ ب و پ با بازنویسی ۱۰ پاراگراف قالبی، هم‌پوشانی درون‌دسته را به **صفر** رساندند؛ دستهٔ ت (۷ شهرستان) در صف است.
- **کارها:** `jobs/20261208-w25-batch-b-tidy.json`، `jobs/20261208-w25-batch-c-tidy.json` (پرچم تأیید مالک false)؛ ابزار `replace_src/wave_dup_worklist.py`؛ سند `docs/live-site/wave-plan-w25-plus.md`.

# انتشار نسخهٔ مرتب‌شدهٔ دستهٔ الف `w25` + قاعدهٔ سه‌دقیقه‌ای انتظار CI — ۲۰۲۶-۱۲-۰۸

- **انتشار:** پس از PR #393 (ادغام `d3f506e`) و سبزشدن `Build gates` روی `main` (`47988059477`)، اجرای `wp-agent.yml` شمارهٔ `47988696385` کار `20261208-w25-batch-a-tidy.json` را در **۸۷ ثانیه** تمام کرد: ۴/۴ `update` (`aqqala`/`7656`, `naqadeh`/`7658`, `gachsaran`/`7660`, `kalaleh`/`7662`)، `cache-purge` ۴ شناسه، `probe` ۴/۴ `200` + `index, follow` + `h1=1` + `og:image=200`. نتیجه در `tools/wp-agent/results/20261208-w25-batch-a-tidy.json` (کمیت `b7c06a5`).
- **قاعدهٔ تازهٔ مالک:** انتظار برای CI حداکثر سه دقیقه؛ ابزار `tools/wp-agent/wait_run.py` + ممنوعیت `gh run watch`؛ باگ `[BUG-20261208-01]` و درس `[LEARN-20261208-01]` ثبت شد.
- **سرعت CI:** گام «Reciprocal county link counts» ۲m۴۲s بود؛ `render_contract_fixture.py` موازی شد (`--jobs 4`) + `test_render_fanout.py`؛ هدف: هیچ چک PR از سه دقیقه نگذرد (`BUG-20261208-03`).
- **ادغام PR #394** (`79a843b`, 2026-12-08): `Build gates` روی مرج success؛ چک lint از 3m21s به 2m39s، گام رندر قرارداد از 2m42s به ~1m49s؛ گام `protect` اکنون اعتبار YAML همهٔ گردش‌کارها را هم می‌سنجد.
- **صف:** ۲۹۹/۴۸۳ زنده، ۱۸۴ مانده؛ گام بعد رفع هم‌پوشانی ۱۶ شهرستان دیگر `w25` پیش از انتشار.

# پاس مرتب‌سازی چهار شهرستان دستهٔ الف موج ۲۵ (آق‌قلا/نقده/گچساران/کلاله) و انتشار نسخهٔ پاک‌سازی‌شده — ۲۰۲۶-۱۲-۰۸

- **یافته:** هر چهار صفحه در `02:21` UTC همان روز زنده شده بودند، اما متن منتشرشده سه ایراد داشت که گیت رباتیک نمی‌بیند: پاراگراف روش‌نگارش در `intro` سه صفحه، جمله‌های افشای شکاف پژوهشی، و دو خطای واقعی (مراوه‌تپه به‌عنوان بخش کلاله؛ مرکز گچساران به‌جای دوگنبدان). جزئیات: `docs/live-site/w25-batch-a-tidy-2026-12-08.md`.
- **تغییرها:** بازنویسی `intro`/`history`/`map`/`stay`/`economy`/`modern` و لیست‌ها در چهار `replace_src/data/<slug>.json`، بازسازی `outbox/20261117-replace-*` با `county_page.py`، پاک‌سازی عنوان منبع، و `sa_seo_description` تازه؛ `sa_facts_checked = 2026-12-08`.
- **گیت‌ها:** `selected_template_filter` ۴/۴ PASS (۱٬۴۷۵–۱٬۶۹۱ واژه)، `check_template` ۴/۴، `fa_lint` ۰، `prose_guard` ۴/۴ `score=0`، `wave_overlap w25` بدون جفت بالای ۴ میان این چهار.
- **سرعت CI:** گام «Reciprocal county link counts» ۲m۴۲s بود؛ `render_contract_fixture.py` موازی شد (`--jobs 4`) + `test_render_fanout.py`؛ هدف: هیچ چک PR از سه دقیقه نگذرد (`BUG-20261208-03`).
- **ادغام PR #394** (`79a843b`, 2026-12-08): `Build gates` روی مرج success؛ چک lint از 3m21s به 2m39s، گام رندر قرارداد از 2m42s به ~1m49s؛ گام `protect` اکنون اعتبار YAML همهٔ گردش‌کارها را هم می‌سنجد.
- **صف:** ۲۹۹ از ۴۸۳ زنده، ۱۸۴ مانده؛ موج بعدی `w25` بخش دوم.

# انتشار زندهٔ موج ۲۰عددی w22 (۲۳۶–۲۵۵ از ۴۸۳: خرم‌بید تا ابوموسی) — ۲۰۲۶-۱۲-۰۶

- **گیت و انتشار:** PR #375 (`add3097`) پس از سبزن‌شدن `Persian lint + county template + photo rules` (۴m۴۴s)، `Build county pages` و `check-protected-files` ادغام شد؛ `Build gates` روی `main` (`47646922365`) سبز شد و `wp-agent.yml` با کار `tools/wp-agent/jobs/20261206-w22-publish.json` در اجرای `47647364300` هر ۲۰ شهرستان را با مسیر A منتشر کرد (پشتیبان‌های `7360`–`7398`، `cache-purge` ۲۰ شناسه، `probe` ۲۰/۲۰ `200` + `index, follow`).
- **اصلاح گارد کهنه:** `tools/wp-agent/test_memory_protocol.py` شمار `delivered=215/remaining=268` را ثابت کرده بود (از PR موج `w21`) و با هر موج تازه می‌شکست؛ حالا به‌جای عدد ثابت، سازگاری درونی را می‌سنجد (`delivered+remaining=total` و `delivered` برابر شمار شهرستان‌های علامت‌خورده).
- **جمع تحویل زنده:** **۲۵۵ از ۴۸۳** (`w01`–`w22`)، مانده **۲۲۸**؛ موج بعدی `w23`.

# آماده‌سازی کامل موج ۲۰عددی w22 (شماره‌های ۲۳۶–۲۵۵ از ۴۸۳: خرم‌بید تا ابوموسی) + بازنویسی ضدتکرار سراسری — ۲۰۲۶-۱۲-۰۶

- **پژوهش، نگارش و کامپایل ۲۰ شهرستان `w22`:** بریف‌های مستند در `docs/live-site/briefs/`، داده‌های JSON در `tools/wp-agent/replace_src/data/` (تولیدشده با `w22_lib.py` + `w22_a/b/c.py`) و بسته‌های `tools/wp-agent/outbox/20261117-replace-<slug>/` برای `khorrambid` `344`, `bavanat` `345`, `mehdishahr` `300`, `farashband` `346`, `mirjaveh` `321`, `savadkuh` `543`, `taft` `1942`, `gologah` `544`, `bahmai` `434`, `saman` `231`, `firuzkuh` `217`, `boshruyeh` `248`, `savadkuh-shomali` `545`, `kelardasht` `546`, `landeh` `436`, `basht` `437`, `nir` `151`, `simorgh` `547`, `sarein` `142`, `abumusa` `641`. واژه‌ها ۱۴۳۱–۱۶۹۰؛ هر صفحه دست‌کم یک پیوند `/province/` و (برای `boshruyeh`) پیوند جاذبهٔ زنده.
- **بازنویسی ضدتکرار (دستاورد اصلی):** با سنجهٔ هم‌پوشانی ۸واژه‌ای پس از نرمال‌سازی ZWNJ/نشانه‌گذاری، بدترین جفت‌ها از `bahmai/landeh = 207`, `nir/sarein = 129`, `landeh/basht = 74`, `firuzkuh/kelardasht = 52` به حداکثر `6` رسید (سقف موج منتشرشدهٔ `w21` روی سایت = `4`؛ میانهٔ این موج = `1`). حدود ۷۰ بند مشترک — اقلیم، تاریخ صفوی/قاجار، موسیقی محلی، کوچ ایل، آبگرم و ایمنی، سفره و سوغات، اقامت، فرمول جمعیت و فهرست‌های غذا — با متن اختصاصی هر شهرستان جایگزین شد؛ همهٔ بندهای تکراری درون‌فایلی هم حذف شدند.
- **کنترل کیفیت:** `check_template.py` = ۲۰/۲۰ سازگار (۰ منبع ویکی‌پدیا) · `fa_lint.py` = ۶۰ فایل، ۰ ایراد · `prose_guard.py` = ۲۰/۲۰ `ok=True, score=0` · `selected_template_filter.py` = ۲۰/۲۰ PASS. پروندهٔ انتشار `tools/wp-agent/jobs/20261206-w22-publish.json` (`ping` + ۲۰ `update` + `cache-purge` + `probe`, `rollback_on_fail: true`, `retry_attempts: 5`) آماده و در شاخهٔ `arena/fd9d9d79-s-a-1` ثبت شد؛ هیچ نوشتن زنده‌ای در این نشست انجام نشد (شمار زنده = ۲۳۵/۴۸۳ پس از انتشار `w21`).

# آماده‌سازی کامل موج ۲۰عددی w21 (شماره‌های ۲۱۶–۲۳۵ از ۴۸۳: آبیک تا پارسیان) — ۲۰۲۶-۱۲-۰۶

- **پژوهش، نگارش و کامپایل ۲۰ شهرستان `w21`:** بریف‌های مستند در `docs/live-site/briefs/`، داده‌های JSON در `tools/wp-agent/replace_src/data/` (شامل بازنویسی کامل سه پروندهٔ قدیمی `ramsar`، `fahraj` و `abarkuh` به «تمپلیت منتخب شهرستان» با بخش `modern` ۱۴۰۴–۱۴۰۵) و خروجی‌های `tools/wp-agent/outbox/20261117-replace-<slug>/` برای هر ۲۰ شهرستان (`abyek` `356`, `fuman` `462`, `sarpol-e-zahab` `421`, `joybar` `538`, `selseleh` `520`, `ramsar` `539` با پیوند یکتا به ۳ جاذبهٔ زندهٔ جواهرآباد، جنگل دالخانی و تله‌کابین رامسر، `pol-e-dokhtar` `522`, `dalgan` `316`, `fahraj` `501`, `mehr` `341`, `freydunkenar` `540`, `jask` `642`, `khamir` `647`, `miandorud` `541`, `kharameh` `342`, `gerash` `343`, `abbasabad` `542`, `mehriz` `1939`, `abarkuh` `1940`, `parsian` `646`) تولید شدند.
- **کنترل کیفیت و پروندهٔ مسیر A:** هر ۲۰ صفحه از `check_template.py` (۲۰/۲۰ سازگار، ۰ منبع ویکی‌پدیا)، `selected_template_filter.py` روی خروجی زندهٔ سایت (`google_drive/live-articles-20261205-020324.json`، `fails=0`، `warns=0`، همپوشانی ۸واژه‌ای `<p>` = `0`) و `prose_guard.py` (`ok=True`) عبور کردند. پروندهٔ انتشار مستقیم `tools/wp-agent/jobs/20261206-w21-publish.json` با `rollback_on_fail: true`، بازآزمایی ۵ نوبته (`5→10→20→40`) و `expected_slug` دقیق آماده و در شاخهٔ `arena/fd9d9d79-s-a-1` ثبت شد (هنوز روی سایت زنده منتشر نشده؛ شمار زنده = ۲۱۵/۴۸۳).

# انتشار زندهٔ موج ۲۰عددی w20 + ریلیز county-wave-w20 و تکمیل ۲۱۵ شهرستان (۱۹۶–۲۱۵ از ۴۸۳) — ۲۰۲۶-۱۲-۰۴

- **پیش‌نیاز گیت و اجرا:** PR #368 (`7637dcd`) داده‌های v3، خروجی‌های `outbox/20261117-replace-*` و جاب `tools/wp-agent/jobs/20261204-w20-publish.json` را برای ۲۰ شهرستان موج بیستم روی `main` آورد و `Build gates` (`event == push`, run `47417869926`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47418937325` کار انتشار را در ۲ دقیقه و ۷ ثانیه بدون خطا به پایان رساند (`cad54d1`) و اجرای `county-wave-release.yml` شمارهٔ `47418941022` ریلیز گیت‌هاب `county-wave-w20` را با ۲۲ دارایی منتشر کرد.
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261204-w20-publish.json`):** هر ۲۰ شهرستان `w20` (`abhar` `83`, `delfan` `518`, `nik-shahr` `311`, `nowshahr` `532`, `aligudarz` `519`, `babolsar` `533`, `rudan` `643`, `borujen` `232`, `nur` `534`, `neka` `535`, `bahar` `1927`, `mamasani` `331`, `chalus` `536`, `neyriz` `332`, `khomeyn` `568`, `kamyaran` `403`, `meybod` `1937`, `azadshahr` `444`, `farsan` `234`, `rudbar` `461`) با پشتیبان‌های `7275`–`7313` منتشر، کش ۲۰ شناسه پاک، و `probe` زنده ۲۰/۲۰ وضعیت `200`، `index, follow`، یک `H1`، اسکیمای `FAQPage` و تصویر `og:image` سالم (`200`) تأیید شد. مجموع منتشرشده‌ها = ۲۱۵/۴۸۳، باقی‌مانده = ۲۶۸.

# بازچینی صف شهرستان‌ها به موج‌های بیست‌عددی (`w20`–`w34`) و اولویت سطل GSC `Discovered` — ۲۰۲۶-۱۲-۰۴

- **تحلیل سطل `Discovered – currently not indexed` (`Coverage-Drilldown-2026-11-24 (10).zip`):** از **۹۰** شهرستان این سطل (`92` در برآورد `2026-11-28`)، **۱۹** شهرستان در موج‌های `w01`–`w19` قبلاً با تمپلیت منتخب منتشر شده بودند و **۷۱** شهرستان در صف ۲۸۸تایی باقی‌مانده قرار داشتند.
- **ساختار جدید صف (`tools/wp-agent/data/county-waves.json` با `schema: sa-county-waves/1.2`, `wave_size: 20`):**
  - `w01`–`w19`: **۱۹۵** شهر تحویل‌شده (`w01`–`w18` هرکدام ۱۰ و `w19` شامل ۱۰ شهر اصلی + ۵ شهر پایانی فاز ۱ از `noindex-13`).
  - `w20`–`w23` (۴ موج × ۲۰ = ۸۰ شهر): کل **۷۱** شهر باقی‌ماندهٔ `GSC Discovered` به ترتیب جمعیت ۱۳۹۵ نزولی + **۹** شهر باقی‌ماندهٔ `second-100` (`rudsar`, `langarud`, `sonqor`, `harsin`, `javanrud`, `paveh`, `shaft`, `ravansar`, `siahkal`).
  - `w24` (۲۰ شهر): ۲۰ شهر پرجمعیت بعدی (`tonekabon` تا `shabestar`) — اتمام قطعی موارد فاز ۲ سطل `Discovered` در ۵ موج اول.
  - `w25`–`w34` (۱۸۸ شهر): ۹ موج ۲۰تایی + `w34` هشت‌تایی بر اساس جمعیت ۱۳۹۵ و تازه‌تأسیس‌ها.
- **به‌روزرسانی ابزارها و مستندات:** `tools/wp-agent/county_waves.py`، `tools/wp-agent/wave_report.py`، `.github/workflows/county-wave-release.yml` و `docs/live-site/county-rewrite-waves.md` به‌روز شدند.

# نسخهٔ ۲.۴۳.۱ قالب و استقلال `/city/bushehr/` (`ID=201`) طبق تصمیم `#30` — ۲۰۲۶-۱۲-۰۴

- **تغییرات قالب و داده (`PR #365` → `c53a4fd`):** ریدایرکت `'/city/bushehr/' => '/city/bushehr-county/'` از `wp-content/themes/sarzaminaryan-child/data/redirects.php` برداشته شد (`'/city/bushehr-city/'` باقی ماند)، تست‌های `test-seo-cleanup-v240.php` و `test-seo-coord-archive-fixes.php` به‌روز شدند، نسخه به `2.43.1` ارتقا یافت و در `tools/wp-agent/replace_src/data/bushehr-county.json` پیوند متقابل به `/city/bushehr/` افزوده شد.
- **انتشار و تأیید زنده (`47346347032` → `fddf6db`):** پس از سبز شدن `release-child-theme` (`47345513525`) و `Build gates` (`47345513553`)، جاب `tools/wp-agent/jobs/20261204-theme-2.43.1-bushehr.json` قالب را به `2.43.1` ارتقا داد، پست `211` (`bushehr-county`, پشتیبان `7269`) را به‌روز و کل کش را پاک کرد. `probe` زنده روی `/city/bushehr/` و `/city/bushehr-county/` هر دو `200`, `index, follow`, `canonical` خودشان، `h1=1` و `index-gate` نتیجهٔ `count: 0` (`by_reason: {}`) برگرداند.

# فاز ۱ پاک‌سازی کامل ۱۳ صفحه `noindex` سایت زنده (`noindex = 0`؛ ۱۹۵/۴۸۳) — ۲۰۲۶-۱۲-۰۴

- **پیش‌نیاز گیت و انتشار مسیر A:** PR #362 (`c21b349`, ادغام `2dade6b`) داده‌ها، خروجی‌های `outbox/20261117-replace-*` و جاب `tools/wp-agent/jobs/20261204-noindex-13-publish.json` را روی `main` آورد و `Build gates` (`47338201407`) سبز شد. اجرای `wp-agent.yml` شمارهٔ `47339037591` (کمیت نتیجه `b6a92cf`) هر ۱۳ `update` (`mirabad` `140`/`7243`, `chaharborj` `133`/`7245`, `aslanduz` `149`/`7247`, `angut` `152`/`7249`, `chaharbagh` `186`/`7251`, `eshqabad` `251`/`7253`, `saleh-abad` `1313`/`7255`, `mian-jolgeh` `1317`/`7257`, `golbahar` `1321`/`7259`, `haftkel` `293`/`7261`, `dargazin` `1298`/`7263`, `margoun` `485`/`7265`, `bushehr` `201`/`7267`) و `cache-purge` را با موفقیت انجام داد.
- **یافتهٔ `bushehr` (`ID=201`) و راستی‌آزمایی نهایی:** در مرحلهٔ `probe` جاب اصلی، هر ۱۲ شهرستان `200` و `index, follow` گرفتند اما `/city/bushehr/` به‌علت ریدایرکت ۳۰۱ تعریف‌شده در `wp-content/themes/sarzaminaryan-child/data/redirects.php` (نسخهٔ `v2.40.0`: `'/city/bushehr/' => '/city/bushehr-county/'`) کد `301` داد. برای اجرای `index-gate`، جاب فقط‌خواندنی `tools/wp-agent/jobs/20261204-noindex-13-verify.json` با PR #363 (`3cccbbf` → `2d66b66`, `Build gates` `47341079641`) ثبت و در `wp-agent.yml` شمارهٔ `47341623751` (کمیت `6918567`) اجرا شد: هر ۱۳ نشانی (`12` شهرستان + `/city/bushehr-county/`) وضعیت `200`, `index, follow`, `h1=1`, `og:image=200` گرفتند و `index-gate` زنده با نتیجهٔ `count: 0`, `by_reason: {}` تأیید کرد که هیچ شهرستانی در سایت زنده در حالت `noindex` باقی نمانده است. مجموع تحویل صف = ۱۹۵/۴۸۳، باقی‌مانده = ۲۸۸.

# انتشار زندهٔ موج‌های w17–w18 و بخش اول w19 و تکمیل ۱۸۳ شهرستان (۱۶۱–۱۸۳ از ۴۸۳) — ۲۰۲۶-۱۲-۰۴

- **پیش‌نیاز گیت و اجرا:** PR #360 (`a7e3e0e`, ادغام `fef0dba`) داده‌ها، خروجی‌های `outbox`، گراف پیوند و پروندهٔ مسیر A را روی `main` آورد و `Build gates` (`event == push`, run `47268116667`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47268765724` کار `tools/wp-agent/jobs/20261204-w17-w19-publish.json` را در ۲ دقیقه و ۱۳ ثانیه بدون خطا به پایان رساند (`21ad76f`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261204-w17-w19-publish.json`):** هر ۲۳ شهرستان `w17` (`khondab` `571`, `darmiyan` `246`, `varzaqan` `117`, `khalilabad` `1304`, `nehbandan` `244`, `mahvelat` `1316`, `fereydan` `170`, `joghatai` `1302`, `chaypareh` `132`, `bandar-e-gaz` `452`), `w18` (`chaldoran` `125`, `sarvabad` `400`, `darreh-shahr` `194`, `poldasht` `130`, `eshtehard` `187`, `firuzeh` `1315`, `kalat` `1319`, `salas-e-babajani` `483`, `deylam` `210`, `mehran` `190`) و ۳ شهرستان اول `w19` (`farahan` `574`, `torkamanchay` `1299`, `hurand` `120`) با پشتیبان‌های `7197`–`7241` منتشر، کش ۲۳ شناسه پاک، و `probe` زنده ۲۳/۲۳ وضعیت `200`، `index, follow`، یک `H1`، `map_iframe` با مختصات و تصویر `og:image` سالم (`200`) تأیید شد. مجموع منتشرشده‌ها = ۱۸۳/۴۸۳، باقی‌مانده = ۳۰۰.

# انتشار زندهٔ موج‌های w14–w16 و تکمیل ۱۶۰ شهرستان (w01–w16، موج‌های ۳ تا ۵ از ۱۰۰ اولویت‌دار دوم) — ۲۰۲۶-۱۲-۰۴

- **پیش‌نیاز گیت و اجرا:** PR #358 (`9b2cb8b`, ادغام `ccd45d8`) داده‌ها، خروجی‌های `outbox`، گراف پیوند `--wave w12..w16` و پروندهٔ مسیر A را روی `main` آورد و `Build gates` (`event == push`, run `47259735528`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47260331153` کار `tools/wp-agent/jobs/20261204-w14-w16-publish.json` را در ۲ دقیقه و ۲۸ ثانیه بدون خطا به پایان رساند (`ef1c5cd`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261204-w14-w16-publish.json`):** هر ۳۰ شهرستان `w14` (`aliabad` `1872`, `sowme-eh-sara` `1832`, `borkhar` `166`, `shazand` `567`, `taybad` `1263`, `kangan` `205`, `razan` `1928`, `karun` `289`, `samalqan` `76`, `fariman` `1314`), `w15` (`ardakan` `1938`, `sarakhs` `1311`, `maku` `126`, `gonabad` `70`, `pishva` `223`, `bastak` `645`, `torkaman` `1877`, `qaleh-ganj` `500`, `bardaskan` `1260`, `oshnavieh` `127`) و `w16` (`rezvanshahr` `464`, `binalud` `1322`, `hajjiabad` `1892`, `heris` `118`, `zaveh` `1310`, `roshtkhar` `1309`, `raz-jargalan` `77`, `hashtrud` `119`, `gilan-e-gharb` `484`, `bakharz` `1254`) با پشتیبان‌های `7137`–`7195` منتشر، کش ۳۰ شناسه پاک، و `probe` زنده ۳۰/۳۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`200`) تأیید شد. مجموع منتشرشده‌های شانزده موج = ۱۶۰/۴۸۳، باقی‌مانده = ۳۲۳.

# انتشار زندهٔ موج w13 و تکمیل ۱۳۰ شهرستان (w01–w13، موج ۲ از ۱۰۰ اولویت‌دار دوم) — ۲۰۲۶-۱۲-۰۴

- **پیش‌نیاز گیت و اجرا:** PR #356 (`27374ca`, ادغام `be33d84`) داده‌ها، خروجی‌های `outbox`، گراف پیوند `--wave w13` و پروندهٔ مسیر A را روی `main` آورد و `Build gates` (`event == push`, run `47245969510`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47246685899` کار `tools/wp-agent/jobs/20261204-w13-publish.json` را در ۱ دقیقه و ۳۸ ثانیه بدون خطا به پایان رساند (`8a3633c`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261204-w13-publish.json`):** هر ۱۰ شهرستان `w13` (`narmashir` `505`, `ravar` `506`, `ardestan` `171`, `arzuiyeh` `507`, `rabor` `509`, `shahr-e-babak` `495`, `baft` `497`, `kangavar` `425`, `chenaran` `1318`, `nazarabad` `185`) با پشتیبان‌های `7117`–`7135` منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`county-<slug>.webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` برای `w13` در کل ۱۳۰ صفحهٔ `w01`–`w13` = `0`. مجموع منتشرشده‌های سیزده موج = ۱۳۰/۴۸۳، باقی‌مانده = ۳۵۳.

# انتشار زندهٔ موج w12 و تکمیل ۱۲۰ شهرستان (w01–w12، آغاز ۱۰۰ اولویت‌دار دوم) — ۲۰۲۶-۱۲-۰۴

- **بازچینی ۱۰۰ شهرستان دوم و پیش‌نیاز گیت:** صف `w12`–`w21` در `tools/wp-agent/data/county-waves.json` و `docs/live-site/second-100-priority-waves.md` به ۱۰۰ شهرستان اولویت‌دار (`۸۵` `noindex`/کم‌واژه/`no_places`/دروازه + `۱۵` مرزی `۷۰۵–۷۴۹` واژه) بازچینی شد. PR #354 (`91d834d`, ادغام `1014353`) داده‌ها، خروجی‌های `outbox`، گراف پیوند `--wave w12` و پروندهٔ مسیر A را روی `main` آورد و `Build gates` (`event == push`, run `47237561255`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47238936846` کار `tools/wp-agent/jobs/20261203-w12-publish.json` را بدون خطا به پایان رساند (`60bcc2d`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w12-publish.json`):** هر ۱۰ شهرستان `w12` (`maneh` `74`, `anar` `508`, `buin-miandasht` `178`, `harand` `180`, `kohgiluyeh` `431`, `golpayegan` `168`, `anbarabad` `498`, `bardsir` `499`, `tiran-karvan` `169`, `manujan` `502`) با پشتیبان‌های `7097`–`7115` منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` برای `w12` در کل ۱۲۰ صفحهٔ `w01`–`w12` = `0`. مجموع منتشرشده‌های دوازده موج = ۱۲۰/۴۸۳، باقی‌مانده = ۳۶۳.

# انتشار زندهٔ موج w11 و تکمیل ۱۱۰ شهرستان (w01–w11) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #346 (`e3daebc`, ادغام `dfe492c`, ۱۰ شهرستان `w11` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، داده‌های بازنویسی‌شده، خروجی‌های `outbox`، گراف پیوند `--wave w11` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47175228619`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47176275938` کار `tools/wp-agent/jobs/20261203-w11-publish.json` را در ۱ دقیقه و ۳۰ ثانیه بدون خطا به پایان رساند (`3e2b781`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w11-publish.json`):** هر ۱۰ شهرستان `w11` (`quchan` `68`, `khash` `309`, `takestan` `353`, `andimeshk` `274`, `khorramshahr` `281`, `pardis` `222`, `behshahr` `530`, `kashmar` `69`, `lahijan` `455`, `kuhdasht` `517`) با پشتیبان‌های `7076`–`7094` (و snapshotهای `wp-agent-backups-47176275938`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` برای `w11` در کل ۱۱۰ صفحهٔ `w01`–`w11` = `0`. مجموع منتشرشده‌های یازده موج = ۱۱۰/۴۸۳، باقی‌مانده = ۳۷۳.

# انتشار زندهٔ موج w10 و تکمیل ۱۰۰ شهرستان (w01–w10) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #344 (`a9f0341`, ۱۰ شهرستان `w10` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها، خروجی‌های `outbox`، گراف پیوند `--wave w10` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47154751834`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47155454081` کار `tools/wp-agent/jobs/20261203-w10-publish.json` را بدون خطا به پایان رساند (`764aacb`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w10-publish.json`):** هر ۱۰ شهرستان `w10` (`salmas` `135`, `marivan` `404`, `shushtar` `288`, `saravan` `307`, `sarbaz` `308`, `mianeh` `116`, `behbahan` `279`, `nahavand` `1925`, `parsabad` `144`, `dorud` `516`) با پشتیبان‌های `7056`–`7074` (و snapshotهای `wp-agent-backups-47155454081`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`200`) تأیید شد (`dorud` فاقد تصویر شاخص سفارشی است و از `sa-og/city-516-859afff924.jpg` استفاده کرد). همپوشانی ۸واژه‌ای `<p>` برای `w10` در کل ۱۰۰ صفحهٔ `w01`–`w10` = `0`. مجموع منتشرشده‌های ده موج = ۱۰۰/۴۸۳، باقی‌مانده = ۳۸۳.

# انتشار زندهٔ موج w09 و تکمیل ۹۰ شهرستان (w01–w09) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #342 (`3d0b50a`, ۱۰ شهرستان `w09` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها و خروجی‌های `outbox` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47146882675`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47147927600` کار `tools/wp-agent/jobs/20261203-w09-publish.json` را در ۱ دقیقه و ۲۶ ثانیه بدون خطا به پایان رساند (`36add60`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w09-publish.json`):** هر ۱۰ شهرستان `w09` (`saqqez` `401`, `torbat-heydarieh` `66`, `shahrud` `297`, `larestan` `327`, `lordegan` `233`, `shush` `287`, `fasa` `328`, `darab` `329`, `talesh` `454`, `izeh` `275`) با پشتیبان‌های `7036`–`7054` (و snapshotهای `wp-agent-backups-47147927600`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` برای `w09` در کل ۹۰ صفحهٔ `w01`–`w09` = `0`. مجموع منتشرشده‌های نه موج = ۹۰/۴۸۳، باقی‌مانده = ۳۹۳.

# انتشار زندهٔ موج w08 و تکمیل ۸۰ شهرستان (w01–w08) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #340 (`5f08b85`, ۱۰ شهرستان `w08` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها و خروجی‌های `outbox` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47133497222`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47134589589` کار `tools/wp-agent/jobs/20261203-w08-publish.json` را در ۱ دقیقه و ۳۱ ثانیه بدون خطا به پایان رساند (`3c8b78b`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w08-publish.json`):** هر ۱۰ شهرستان `w08` (`iranshahr` `306`, `dashtestan` `212`, `bukan` `129`, `falavarjan` `162`, `marand` `102`, `alborz-qazvin` `354`, `mahabad` `123`, `shahin-shahr-meymeh` `163`, `jahrom` `326`, `bam` `493`) با پشتیبان‌های `7016`–`7034` (و snapshotهای `wp-agent-backups-47134589589`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` برای `w08` در کل ۸۰ صفحهٔ `w01`–`w08` = `0`. مجموع منتشرشده‌های هشت موج = ۸۰/۴۸۳، باقی‌مانده = ۴۰۳.

# انتشار زندهٔ موج w07 و تکمیل ۷۰ شهرستان (w01–w07) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #338 (`baecb44`, ۱۰ شهرستان `w07` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها و خروجی‌های `outbox` و پروندهٔ مسیر A و صف اصلاح پیوندهای گراف سایت) روی `main` ادغام و `Build gates` (`event == push`, run `47116437357`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47117269819` کار `tools/wp-agent/jobs/20261203-w07-publish.json` را در ۱ دقیقه و ۵۱ ثانیه بدون خطا به پایان رساند (`9ff1d28`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w07-publish.json`):** هر ۱۰ شهرستان `w07` (`chabahar` `305`, `miandoab` `138`, `fardis` `183`, `qarchak` `227`, `torbatjam` `67`, `kazerun` `325`, `lenjan` `161`, `maragheh` `101`, `savojablogh` `184`, `minab` `639`) با پشتیبان‌های `6996`–`7014` (و snapshotهای `wp-agent-backups-47117269819`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` در ۷۰ صفحهٔ `w01`–`w07` = `0`. مجموع منتشرشده‌های هفت موج = ۷۰/۴۸۳، باقی‌مانده = ۴۱۳.

# انتشار زندهٔ موج w06 و تکمیل ۶۰ شهرستان (w01–w06) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #335 (`e937805`, ۱۰ شهرستان `w06` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها و خروجی‌های `outbox` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47095863583`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47096680674` کار `tools/wp-agent/jobs/20261203-w06-publish.json` را در ۱ دقیقه و ۴۴ ثانیه بدون خطا به پایان رساند (`65b648e`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w06-publish.json`):** هر ۱۰ شهرستان `w06` (`qaemshahr` `529`, `jiroft` `492`, `sabzevar` `65`, `boyer-ahmad` `430`, `abadan` `269`, `mahshahr` `278`, `robat-karim` `224`, `malayer` `1924`, `varamin` `218`, `saveh` `566`) با پشتیبان‌های `6976`–`6994` (و snapshotهای `wp-agent-backups-47096680674`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` در ۶۰ صفحهٔ `w01`–`w06` = `0`. مجموع منتشرشده‌های شش موج = ۶۰/۴۸۳، باقی‌مانده = ۴۲۳.

# انتشار زندهٔ موج w05 و تکمیل ۵۰ شهرستان (w01–w05) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #333 (`0702b41`, ۱۰ شهرستان `w05` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها و خروجی‌های `outbox` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47087821935`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47088583767` کار `tools/wp-agent/jobs/20261203-w05-publish.json` را در ۱ دقیقه و ۲۷ ثانیه بدون خطا به پایان رساند (`8919081`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w05-publish.json`):** هر ۱۰ شهرستان `w05` (`rey` `214`, `gonbad-e-kavus` `440`, `khoy` `122`, `borujerd` `515`, `sirjan` `490`, `marvdasht` `324`, `khomeyni-shahr` `159`, `najafabad` `160`, `qods` `226`, `rafsanjan` `491`) با پشتیبان‌های `6956`–`6974` (و snapshotهای `wp-agent-backups-47088583767`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` در ۵۰ صفحهٔ `w01`–`w05` = `0`. مجموع منتشرشده‌های پنج موج = ۵۰/۴۸۳، باقی‌مانده = ۴۳۳.

# انتشار زندهٔ موج w04 و تکمیل ۴۰ شهرستان (w01 + w02 + w03 + w04) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #331 (`0dbba0f`, ۱۰ شهرستان `w04` به‌همراه ۱۰ بریف در `docs/live-site/briefs/` و پروندهٔ مسیر A) روی `main` ادغام (`1a28bed`) و `Build gates` (`event == push`, run `47080107169`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47080663857` کار `tools/wp-agent/jobs/20261203-w04-publish.json` را در ۱ دقیقه و ۴۳ ثانیه بدون خطا به پایان رساند (`ad2d92d`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w04-publish.json`):** هر ۱۰ شهرستان `w04` (`shahriar` `225`, `baharestan` `220`, `neyshabur` `64`, `dezful` `282`, `amol` `528`, `malard` `228`, `kashan` `154`, `pakdasht` `221`, `kerman` `489`, `qazvin` `352`) با پشتیبان‌های `6936`–`6954` (و snapshotهای `wp-agent-backups-47080663857`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم تأیید شد. همپوشانی ۸واژه‌ای `<p>` در ۴۰ صفحهٔ `w01`–`w04` = `0`. مجموع منتشرشده‌های چهار موج = ۴۰/۴۸۳، باقی‌مانده = ۴۴۳.

# انتشار زندهٔ موج w03 و تکمیل ۳۰ شهرستان (w01 + w02 + w03) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #329 (`5e847af`, ۱۰ شهرستان `w03` به‌همراه سند درس‌آموخته‌های مسیر A در `docs/live-site/path-a-runbook-lessons-2026-12-03.md`) روی `main` ادغام (`14b45d6`) و `Build gates` (`event == push`, run `47071919936`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47072694706` کار `tools/wp-agent/jobs/20261203-w03-publish.json` را در ۱ دقیقه و ۲۸ ثانیه بدون خطا به پایان رساند (`0d473bc`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w03-publish.json`):** هر ۱۰ شهرستان `w03` (`khorramabad` `514`, `sari` `526`, `sanandaj` `395`, `gorgan` `439`, `bojnord` `71`, `sharekurd` `1899`, `bushehr-county` `211`, `birjand` `241`, `ilam` `189`, `semnan` `296`) با پشتیبان‌های `6916`–`6934` (و snapshotهای `wp-agent-backups-47072694706`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم (`200`) تأیید شد. همپوشانی ۸واژه‌ای در ۳۰ صفحهٔ `w01`+`w02`+`w03` = `0`. مجموع منتشرشده‌های سه موج = ۳۰/۴۸۳، باقی‌مانده = ۴۵۳.

# انتشار زندهٔ موج w01 و تکمیل تحویل ۲۰ شهرستان (w01 + w02) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** پس از PR #327 و سبز شدن `Build gates` روی `main` (`47026981440` برای کمیت `96e8399`)، اجرای `wp-agent.yml` شمارهٔ `47027702894` کار `tools/wp-agent/jobs/20261203-w01-publish.json` را در ۱ دقیقه و ۳۵ ثانیه بدون خطا و با صفر بازآزمایی به پایان رساند.
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w01-publish.json`):** هر ۱۰ شهرستان `w01` (`tehran`..`urmia`) با پشتیبان‌های `6896`–`6914` (و snapshotهای `wp-agent-backups-47027702894`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1` و نقشهٔ باز (`2` iframe) تأیید شد. مجموع منتشرشده‌های دو موج = ۲۰/۲۰ سبز.

# انتشار زندهٔ موج w02 و رفع خطای sync_ready_article — ۲۰۲۶-۱۲-۰۳

- **تشخیص و رفع خطای اجرای `47024378804`:** تنظیم `sync_ready_article: true` در `20261203-w02-updates.json` باعث ارجاع به `sa_agent_resolve_ready_sync_args` در `agent-bridge.php` و جست‌وجو در `ready-articles` قالب به‌جای داده‌های `outbox` شد (۴۰۴ `sa_agent_no_ready_article`). در کارهای تازهٔ `20261203-w02-publish.json` و `20261203-w01-publish.json` فیلد `sync_ready_article` حذف و `excerpt` صریح درج شد (PR #326، `Build gates` `47025514073` سبز).
- **انتشار موفق موج `w02` (`47025938088`, `1m40s`):** هر ۱۰ شهرستان با پشتیبان‌های `6876`–`6894` (بدون نیاز به بازآزمایی و با ذخیرهٔ snapshotهای پیش از نوشتن در `wp-agent-backups-47025938088`) منتشر، کش هر ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1` و نقشهٔ باز (`2` iframe) تأیید شد.

# سیاست دو-مسیره و آماده‌سازی موج w02 — ۲۰۲۶-۱۲-۰۳

- **اجرای حکم ادغام PR #324:** PR #324 (`w01`) روی `main` ادغام (`672baf3`) و ریلیز `county-wave-w01` منتشر شد.
- **سیاست دو-مسیره (۱۴۰۵/۰۹/۱۲):** `docs/live-site/publish-policy-2026-12-03.md`، `.github/workflows/wp-agent.yml` (`path-a-direct-publish`)، `tools/wp-agent/test_live_write_policy.py` (`TwoTrackPublishPolicyTest`)، `--expected-slug` و بازآزمایی ۵ نوبته (`5s → 10s → 20s → 40s`) در `wp_agent.py` و آزمون‌های `test_wp_agent_jobs.py` تکمیل و سبز شدند.
- **موج w02 (۱۰ شهرستان رشت تا زنجان):** ۶ پروندهٔ موجود (`rasht`, `hamedan`, `yazd`, `ardabil`, `eslamshahr`, `zanjan`) ارتقا یافتند و ۴ پروندهٔ تازه (`zahedan`, `bandar-e-abbas`, `arak`, `babol`) همراه با ۱۰ بریف در `docs/live-site/briefs/` و پژوهش ۱۴۰۴–۱۴۰۵ ساخته شدند؛ `sa_schema_sameas` نادرست زنده در زاهدان، اسلامشهر و بابل اصلاح شد.
- **اعتبارسنجی w02:** `county_page.py`, `check_template.py`, `selected_template_filter.py --meta --corpus google_drive/live-articles-20261202-220740.json` **۱۰/۱۰ PASS**؛ `fa_lint.py` روی ۱۰ HTML **۰ خطا**؛ همپوشانی ۸واژه‌ای بین ۱۰ صفحه = **۰**. بدون تولید ZIP مسیر B، کار `tools/wp-agent/jobs/20261203-w02-updates.json` آمادهٔ اجرا در مسیر A روی `main` شد.

# موج w01 — ۱۰ شهرستان نخست (تهران تا ارومیه) — ۲۰۲۶-۱۲-۰۳

- خروجی زندهٔ سایت (`google_drive/live-articles-20261202-220740.json`, ۴۸۴ شهرستان و ۹۳ جاذبه، خارج از git) برای بررسی ۸ اختلاف اسلاگ زنده/رجیستری، فهرست جاذبه‌های منتشرشده و سنجش تکرار ۸واژه‌ای واکاوی شد.
- **تطبیق اسلاگ دوگانه و گردش‌کار:** `county_waves.py`, `make_county_zip.py`, `wave_report.py` برای خواندن و بسته‌بندی هر دو نامک (`tehran`/`tehran-city`, `ahvaz`/`ahvaz-city`, `qom`/`qom-city` و همتایان) به‌روز شدند؛ `.github/workflows/county-wave-release.yml` با `--meta` اصلاح شد.
- **تولید و بازنویسی ۱۰ شهرستان `w01`:** داده‌های `tehran`, `mashhad`, `karaj`, `shiraz`, `tabriz`, `ahvaz`, `qom` بازنویسی و بخش `modern` با داده‌های ۱۴۰۴–۱۴۰۵، ۲–۳ منبع غیرریشه/غیر‌ویکی، پیوند استان و جاذبه‌های زنده تکمیل شد؛ `isfahan-city`, `kermanshah`, `urmia` از نو در `tools/wp-agent/replace_src/data/` ساخته و بریف‌های ۱۰گانه در `docs/live-site/briefs/` ثبت شدند.
- **صحت‌سنجی:** `check_template.py` ۱۰/۱۰ سبز؛ `make_county_zip.py` ۱۰/۱۰ PASS هم با `--corpus` و هم بدون `--corpus`؛ همپوشانی ۸واژه‌ای بین ۱۰ صفحهٔ `w01` = ۰؛ `wave_report.py --wave w01` → `10/10` (`10/483` انجام‌شده، `473` مانده). آزمون‌های پایتونِ `tools/wp-agent/test_*.py` و `test_memory_protocol.py` سبز. هیچ نوشتن زنده‌ای به سایت انجام نشد.

# درخواست ۶ مالک — پیوند درونی، صف موجی، تحویل ده‌تایی — ۲۰۲۶-۱۲-۰۳

- ممیزی پیوند داخلی (رندر قالب + CI) انجام شد؛ قانون §۷٫۵ به تمپلیت افزوده شد (پیوند استان + پیوند جاذبه‌های منتشرشده در متن).
- فیلتر: `URL_IN_TEXT` فقط بیرونی؛ `INTERNAL_LINK`، `check_internal_links`، `load_links_index`، `province_of` (fallback `counties.php`)؛ `run(links=)`؛ `page.relations` از رجیستری. خودآزمون: ۴ مورد تازه، ۲۴ ok.
- درون‌ریز PHP: پیوند استان اجباری، لینک بیرونی فقط غیرهم‌میزبان؛ تست سه مورد تازه، سبز با php-wasm.
- صف موجی: `county_waves.py` (۴۸۳/۴۹ موج/۰ تحویل)، `wave_report.py` (REPORT.md + manifest.json)، گردش‌کار `county-wave-release.yml` (Release `county-wave-wNN`)، سند `county-rewrite-waves.md`.
- پرامپت نشست بعد، CHANGELOG ۲.۳۹.۰ و حافظه به‌روز شد. دادهٔ جمعیت ۱۳۹۵ از مخزن jalilian/iran2016census (GPL-3.0) در `tools/wp-agent/data/county-population-1395.csv`.
- بازخورد مالک (۳ آذر): ۹۳ جاذبهٔ زنده (اصلاح ۳۹) → NOTE فهرست کهنه در فیلتر + مستندات؛ بررسی ۶ نام شهرستان (بدون تغییر فایل)؛ دستور مرج کامل PR #۳۲۳ → مرج شد.
- یادداشت sandbox: در ابتدای این نشست مخزن روی base (`89cb661`) بازکلون شده بود؛ با `fetch` + `reset --hard origin/arena/c4b278b7-s-a-1` بازیابی شد (بدون force-push).

# درون‌ریز ZIP شهرستان — ۲۰۲۶-۱۲-۰۲

- نمونهٔ درون‌ریز در قالب `inc/draft-zip-import.php` ساخته شد: فقط مدیر، nonce، ZIP شهرستان‌های موجود، بدون استخراج، پیش‌نویس جدا و ارجاع به مقصد؛ نسخهٔ قالب ۲.۳۸.۲. هیچ تغییر یا انتشار سایت زنده‌ای انجام نشده است.
- آزمون محلی PHP/WASM با شبیه‌ساز توابع وردپرس و ZIP بازساختهٔ ۱۰تایی A3 موفق بود؛ بستهٔ Release قبلی واکشی نشده است. تست واقعی وردپرس، افزونه‌ها و هاست و CI هنوز انجام نشده؛ مسیر را آمادهٔ نصب یا قابل استفاده در سایت اعلام نکنید. مسیر و محدودیت‌ها: `docs/live-site/draft-zip-import-guide.md`.
- گام بعد: آزمون یکپارچهٔ وردپرس و ایمنی ثبت پیش‌نویس و متا، کنترل محدودیت‌های ZIP و تداخل افزونه‌ها، CI سبز و سپس بررسی/ادغام مجاز؛ نصب قالب به عهدهٔ مالک. سایر انواع مقاله و شهرستان جدید پشتیبانی نمی‌شوند. کار ۳۹ شهرستان همچنان باز است.

# وضعیت پروندهٔ ۳۹ شهرستان — ۲۰۲۶-۱۲-۰۲

- تطبیق نقشهٔ راه انجام شد: ۲۸ بازنویسی در A4/A5/A6 (۱۰/۱۰/۸) و موج چهارم شامل پنج ثبت جای دیدنی و شش درخواست ایندکس؛ جدول ۳۹ شناسه و وضعیت باز در `docs/live-site/thin-39-four-wave-plan-2026-12-02.md`.
- سنقر صرفاً متن آزمایشی قرنطینه است، **آمادهٔ درون‌ریزی نیست**: ادعاها و منابع نیازمند بررسی، بازدید اول‌شخص اثبات‌نشده، نویسهٔ چینی، ارجاع همسایهٔ نادرست و بررسی‌نشدن وضعیت زنده/سئو. گارد قالب پس از علامت قرنطینه عمداً رد می‌شود. هیچ مورد از ۳۹ مورد تکمیل یا بسته‌بندی نشده و هیچ نوشتن زنده‌ای انجام نشده است.
- گام بعد: تحقیق واقعی و تطبیق فقط‌خواندنی صفحهٔ موجود، بازنویسی سنقر و منابع دقیق، سپس همهٔ گاردها و کنترل دستی؛ اجرای ۳۸ مورد دیگر طبق برنامه. ثبت جای دیدنی و درخواست ایندکس را جدا از بازنویسی دنبال کن.

## 2026-12-02 (night) — A3 delivered; Release immutability fixed

- تشخیص علت واقعی خرابی Release: مخزن immutable releases دارد؛ `gh release delete --cleanup-tag` + `create` همیشه شکست می‌خورد و بارگذاری روی Release منتشرشده ۴۲۲ می‌دهد.
- `drafts-bundle.yml`: ورودی اختیاری `release_tag`؛ الگوی draft → upload → publish؛ تلاش مجدد ۳ بار؛ ثبت خطا با `::error::`.
- تحویل نهایی: `drafts-a3-v3` / `sarzaminaryan-drafts-a3.zip` (۱۶۲٬۰۲۸ بایت، run 46963175371). بازسازی محلی تأیید کرد: ۱۰ item، «شهرستان …» ×۱۰، ۳۴۸ متا.
- `drafts-a2-sample-v2` با عنوان‌های درست دوباره ساخته شد.

- **۲۰۲۶-۱۲-۰۲ (۱۴۰۵/۰۹/۱۱): موج A3 به‌صورت پیش‌نویس.** ده شهرستان (اردکان، خمام، رودسر، اشکذر، لنگرود، فامنین، املش، پاوه، سیاهکل، دالاهو) با قالب هفت‌بخشی نوشته شد؛ ۱۲٬۲۲۹ واژه، ۱۰/۱۰ سبز در `check_template.py`. بستهٔ `drafts-a3` (run `46960107900`) روی Release گیت‌هاب. رفع باگ: عنوان WXR از نامک به «شهرستان <name>» تغییر کرد. هیچ تماسی با سایت زنده انجام نشد.
- **۲۰۲۶-۱۲-۰۲ (۱۴۰۵/۰۹/۱۲):** اولین بستهٔ پیش‌نویس با مسیر تازه: Release `drafts-a2-sample` (run `46949634317`) — WXR ۱٫۲ با دو `draft` + HTML/متا/JSON. قفل `wp-agent.yml` و تست‌های `test_draft_bundle.py`/`test_live_write_policy.py` در PR #316 merge شد (`8a93317`). نکتهٔ عملیاتی: از ~۱۸:۵۹ UTC pushها workflow run نمی‌سازند؛ `gh workflow run build-gates.yml --ref <branch>` راه درست ساختن گیت است.
- **۲۰۲۶-۱۲-۰۲ (۱۴۰۵/۰۹/۱۲): تغییر سیاست — توقف کامل نوشتن زنده.** به دستور مالک، از این پس فقط پیش‌نویس تحویل می‌شود: `build_draft_bundle.py` (WXR ۱٫۲ با وضعیت `draft` + HTML/متا در ZIP) و گردش‌کار `drafts-bundle.yml` برای انتشار ZIP به‌صورت Release گیت‌هاب. `wp-agent.yml` با ورودی اجباری `live_write_ack` قفل شد (پیش‌فرض: توقف)، به‌همراه تست `test_live_write_policy.py` در Build gates. دلیل: حادثهٔ «Too many connections» (۱۰۴۰) روی هاست اشتراکی در ۱۹:۲۶ UTC، حدود ۵۵ دقیقه پس از آخرین تماس موفق ما (۱۸:۳۱ UTC)؛ سایت خودبه‌خود برگشت. تحلیل: `docs/live-site/no-live-writes-policy-2026-12-02.md`.
- **۲۰۲۶-۱۲-۰۲ (۱۴۰۵/۰۹/۱۲):** انتشار زندهٔ موج A2 — فهرج (۵۰۱) و بهمئی (۴۳۴) با نسخهٔ v3 (۱٬۲۱۵ و ۱٬۲۰۸ واژه؛ `2/2` سبز). پیش‌پرواز `46935399932`، کار `20261202-wave-a2-updates.json` (run `46941094249`)، پشتیبان‌های ۶۸۱۹ و ۶۸۲۱، هر دو `200` و `index, follow`. اصلاح مختصات بهمئی از متای زنده (۳۰٫۸۹۴۹/۵۰٫۱۱۶۱) و `sa_province_id` ۴۱۰. مانع: ممنوعیت واژهٔ «باید» در قالب؛ گیت `cancelled` با `gh run rerun` جبران شد. باقی‌ماندهٔ ۶۳: **۴۹**.
- **۲۰۲۶-۱۲-۰۲ (۱۴۰۵/۰۹/۱۱):** انتشار زندهٔ موج A1 — ۱۲ شهرستان کم‌متن (زرند ۴۹۴، کهنوج ۱۸۵۰، صحنه ۴۲۳، ریگان ۵۰۳، رودبار جنوب ۱۸۵۸، جازموریان ۱۸۶۰، دهاقان ۱۷۴، فاریاب ۵۱۰، چادگان ۱۷۶، کوهپایه ۱۷۹، گنبکی ۵۱۳، کوهبنان ۵۱۱) با نسخهٔ v3 (۱۲۰۱–۱۴۶۸ واژه، ۱۲/۱۲ سبز در `check_template.py`). کار `20261202-wave-a1-updates.json` (run `46934222832`)، پیش‌پرواز `46933503408`، پشتیبان‌های ۶۷۹۵–۶۸۱۷. همهٔ ۱۲ نشانی `200` و `index, follow`. باقی‌ماندهٔ ۶۳ شهرستان: **۵۱**. رفع مانع: بازنویسی خواندن runها در `check_build_gate.py` (فیلتر سرور خالی برمی‌گشت) + متای مختصات/`sa_province_id`.
# نشست ۲۰۲۶-۱۲-۰۲ (عصر) — قالب ۲.۳۸.۱: ریسپانسیوِ «چهار دیدنی دیگر»، شش گنجینه، کادر سفیدِ «ترین‌ها» (فقط مخزنی)

- درخواست مالک: «مقالات نازکِ بازنویسی‌نشده را لیست کن» → فهرست ۹۷ شهرستان (از ۱۱۷؛ ۲۰ done) از `tools/wp-agent/thin_rewrite_queue.json` در `docs/live-site/thin-rewrite-todo-2026-12-02.md` (گروه‌بندی استانی + جدول rank/slug/gap). بررسی: هیچ پیش‌نویس/bستهٔ شهرستانی برای این ۹۷ مورد در مخزن نیست؛ شمارندهٔ ۲۰/۱۱۷ معتبر.
- مالک پوشهٔ Drive با خروجی زندهٔ ۲۲:۰۷ UTC را داد؛ تطبیق: ۴۸ مورد از ۹۷ از ۲۸ نوامبر تا امشب بازنویسی شده (۳۴ در ۱۲-۰۱، ۱۴ موج A1/A2 امروز)، ۴۹ دست‌نخورده که فقط **۱۵** زیر گیت ۷۰۰ است؛ ۳۴ مرزی ۷۰۰–۷۵۰ + ۸ مرزی خارج از صف؛ ۹ مورد no_places. تفاوت روش شمارش افزونهٔ ممیزی (توکن فاصله) با گیت قالب (`\p{L}+`) عامل «۵۰ در برابر ۱۵» است؛ الگوریتم گیت روی محتوای JSON خروجی بازشاخت و با `index-gate` ±۴ هم‌خوان شد. `thin_rewrite_queue.json` عمداً همگام نشد (نشست‌های موازی فعال). سند بازنویسی‌شده: `docs/live-site/thin-rewrite-todo-2026-12-02.md`.
- درخواست مالک: سنجش تمپلیت اصلی در برابر قدیمی روی همهٔ شهرستان‌ها → `tools/wp-agent/template_census.py` + `docs/live-site/template-census-2026-12-02.md` (v3 ۴۴ · v2 ۸۱ · قدیمی ۳۵۹). پیگیری مالک: تعریف «تمپلیت منتخب» (شش اجباری + modern/food/notables شرطی) → پیش‌نویس ۱ (`county-master-template-selected.md`)، فیلتر ۱ عبور/۱۲۲ ایراد کوچک/۳۶۱ ساخت.
- **دستور نهایی مالک (همان شب):** روش نوشتن (پژوهش محلی/استانی + نظر مردم در گوگل‌مپ/شبکه‌های اجتماعی + تحولات و کمبودهای اخیر + هشدارها + هتل/اقامتگاه/بیمارستان/اورژانس + چالش‌ها) در بخش `modern` با واژهٔ آزاد؛ راوی اول‌شخص مؤدبانه؛ برداشت‌های خودم؛ فیلتر رباتیک با محل خطا؛ **حذف کامل تمپلیت‌های قبلی — فقط یک تمپلیت: «تمپلیت منتخب شهرستان»** (`docs/live-site/county-selected-template.md`)؛ بازنویسی روی همان اسلاگ؛ بدون عدد ریز؛ منابع ۲–۳ خط «اسم صفحه نه سایت»؛ هدف: تکمیل ساختار همهٔ شهرستان‌ها؛ پرامپت نشست بعد با تأکید بر روش نوشتن و فیلتر؛ مسیر ZIP در پیشخوان (انتشار/پیش‌نویس، تکی/گروهی)؛ یک ZIP برای هر شهرستان. تحویل: فیلتر مستقل + `make_county_zip.py` + قالب ۲.۳۹.۰ (`inc/county-import.php`) + پرامپت بازنویسی‌شده + حافظه پاک‌سازی‌شده. فیلتر روی ۴۸۴: PASS ۰ · ردِ نشانگر‌دار ۱۲۵ · بدون نشانگر ۳۵۹. **CI:** چهار دور اصلاح تا سبز شدن Build gates — نگهبان آرایه (`$m`)، برخورد نام `sa_county_import_apply` با `inc/geo-import.php` در fixture رندر واقعی وردپرس (→ پیشوند `sa_county_zip_*`)، closureهای تست بدون `use ($titles/$filler)`؛ wrapper `run_shown` در `build-gates.yml` خروجی شکست را annotation می‌کند؛ `tools/dev/php-wasm-runner.mjs` تست‌های PHP را محلی اجرا می‌کند. **ادغام main (۲.۳۸.۲):** مخزن shallow بود → `git fetch --unshallow`؛ نسخه ۲.۳۹.۰ حفظ؛ درون‌ریز آزمایشی ZIP پیش‌نویس از includes بیرون گرفته شد (تنها مسیر = «ورود مقالات شهرستان (ZIP)»). PR #۳۲۳ برای مالک.
- اسکرین‌شات مالک: فایرفاکس اندروید با «سایت دسکتاپ» (≈ ۹۸۰px) روی صفحهٔ یک جاذبه در مشهد؛ «چهار دیدنی دیگر برای دیدن» چهار ستونِ تنگ با متنِ یک‌کلمه‌در‌خط.
- تحویل: `child.css` (`.sa-rand__list` ۲×۲ پایه / ۴ ستون از 72rem؛ `.sa-pop-grid` ۳×۲ از 64rem؛ `.sa-dashcard__tarin` سفید/قرمز/سایهٔ عمیق با `:active`)، `front-page.php` (کلاس‌های لینک، `popular_treasures( 6 )`، زیرتیتر)، `inc/home-sections.php` (پیش‌فرض ۶)، تست‌ها (`test-random-attractions` ۶b، `test-home-rails`، `test-tarin-ha` ۱۸j–۱۸l)، نسخه ۲.۳۸.۱ در سه فایل + pin + CHANGELOG.
- اعتبارسنجی محلی: PHP نبود؛ regexهای تست با پایتون روی فایل‌های واقعی شبیه‌سازی شد (همه سبز)، ۱۲ کلاس Tailwindِ نشانه‌گذاری جدید در `sa-2026.css` کامپایل‌شده موجودند (بدون rebuild)، tree-sitter-php همهٔ فایل‌های PHP را بدون خطا parse کرد، آکولادهای child.css متوازن.
- PR **#307** (شامل commit حافظهٔ قبلی `c9c585a`) بعد از Build gates سبز merge شد (`99ee959`)؛ workflow «Release child theme» سبز → `sarzaminaryan-child-v2.38.1` (ZIP ۲۷.۸MB + sha256). لینک دانلود به مالک داده شد.
- sandbox در ابتدای نشست دوباره clone شده بود (HEAD روی `89cb661`)؛ با `git reset origin/arena/c4b278b7-s-a-1` (بدون force) هم‌تراز شد.

# نشست ۲۰۲۶-۱۲-۰۲ — صفحهٔ اول ۲.۳۸.۰ + افزونهٔ یک‌بارمصرف پانویس‌ها/جدول‌ها (فقط مخزنی، بدون تماس زنده)

- درخواست مالک با سه اسکرین‌شات موبایل: حذف کادر «شناسنامهٔ چهره‌ها» و تبدیلش به یک لینک قرمز زیر «ورود به داشبورد تعاملی» (جای «کاوش در فهرست استان‌ها»)؛ حذف متن اضافهٔ زیر «مقالات اخیر دانشنامه»؛ پاک‌سازی «اعداد ریزی» (نشانگرهای پانویس) و همهٔ جدول‌های مقالات از کل سایت با یک افزونهٔ یک‌بارمصرف.
- تحویل قالب ۲.۳۸.۰: `front-page.php` (حذف `#tarin-section`، لینک `sa-dashcard__tarin` قرمز با fallback، حذف دو یادداشت چیدمان)، `inc/tarin-ha.php` + `tarin-ha.css` (حذف CSS مردهٔ کارت و enqueue صفحهٔ اول)، نسخه در سه فایل، CHANGELOG، تست‌های `test-tarin-ha.php`/`test-home-rails.php` هم‌راستا.
- تحویل افزونه `sa-refs-tables-fix` ۱.۰.۰: موتور مستقل از وردپرس (حذف `<sup>` فقط‌رقمی شامل نمونهٔ escape‌شده، لینک بیرونیِ آزاد → متن با محافظت از figcaption/license/source-boxes، جدول → فهرست گلوله‌ای یا حذف + تیتر خالی)، لایهٔ اجرا با پیش‌نمایش/پشتیبان/گزارش/بازگردانی، `readme.txt`، `uninstall.php`، ۱۴ فیکسچر + `test-engine.php`، گام CI، workflow انتشار، سازندهٔ ZIP. موتور پیش از پورت PHP با آینهٔ موقت روی ۳۹۲ HTML واقعی سنجیده شد (۶٬۷۸۰/۲۲۲/۲۴۶؛ صفر باقی‌مانده؛ صفر نشتی نگهبان).
- اعتبارسنجی محلی: PHP در دسترس نبود؛ همهٔ فایل‌های PHP تغییرکرده با tree-sitter-php بدون خطا parse شدند؛ تست واقعی در CI.
- هیچ نوشتن زنده‌ای انجام نشد؛ افزونه روی سایت نصب نیست. گام بعد: نصب قالب و افزونه توسط مالک، اجرای پیش‌نمایش → اعمال → راستی‌آزمایی موبایل → حذف افزونه. ثبت تصمیم: `DEC-20261202-01/02`. push شد؛ Build gates سبز؛ Release `refs-tables-fix-v1.0.0` (ZIP+sha256) خودکار منتشر شد؛ PR **#305** باز شد؛ به دستور مالک merge شد (`1e1124a`). workflow «Release child theme» روی pin سخت‌کدِ نسخه در `tests/test-seo-coord-archive-fixes.php:617-618` (`2.37.1`) شکست خورد → pin به `2.38.0` به‌روز شد (PR بعدی) و ریلیز `sarzaminaryan-child-v2.38.0` ساخته شد. **درس:** با هر bump نسخه، همین pin هم باید عوض شود. PR **#306** (pin) merge شد (`0182394`)؛ ریلیز قالب `sarzaminaryan-child-v2.38.0` (ZIP ۲۷.۸MB + sha256) و ریلیز افزونه `refs-tables-fix-v1.0.0` هر دو منتشر و لینک مستقیم به مالک داده شد.

# نشست ۲۰۲۶-۱۲-۰۱ — بانک سؤال «حدس شهر ایران» (کار محتوایی، بدون تماس زنده)

- درخواست مالک: بانک سؤال قابل‌راستی‌آزمایی با منبع برای صفحهٔ معمای شهر؛ منبع‌یابی وب تأیید شد.
- تحویل: `tools/question-bank/iran_city_quiz_bank.json` (۵۲ کارت: ۳۷ آمادهٔ انتشار، ۴ دارای اختلاف منبع، ۱۱ فقط قالب)، گارد `validate_bank.py` (اجباری‌کردن تعریف محدوده، سال، منبع خوانده‌شده با یادداشت، ارقام فارسی و فیلتر `fa_lint`)، تست `test_question_bank.py` (۲۸ تست)، سند راهنما `docs/content/iran-city-guess-question-bank.md` با جدول‌های خودکار (`--emit-doc`/`--check-doc`) و فهرست ۶۲ قالب `docs/content/iran-city-quiz-templates.md`.
- دروازهٔ CI: گام تازه در `build-gates.yml` (job guards) + تست پوشش در `tools/wp-agent/test_ci_coverage.py`.
- یافته‌های داده: مرتفع‌ترین شهر فریدونشهر (۲۴۹۰ و ۲۵۳۰ متر، اختلاف منابع)؛ پربارش‌ترین ایستگاه بندرانزلی ۱۶۶۲ میلی‌متر (میانگین ۱۹۹۱–۲۰۱۵) در برابر روایت رایج «رشت»؛ رکورد گرما اهواز ۵۳ تا ۵۳٫۷ درجه ۲۰۱۷ با رقیب آبادان ۵۳ درجه ۲۰۲۲؛ جمعیت ۱۳۹۵ تهران/مشهد/اصفهان/کرج/تبریز و رتبهٔ هشتم اهواز؛ ثبت یزد ۲۰۱۷، هگمتانه ۲۰۲۴، باغ فین و شوشتر؛ رشت شهر خلاق خوراک‌شناسی ۲۰۱۵.
- اصلاح‌های کیفیت: کارت C-006 (سرنخ نادرست «بیش از یک میلیون») بازنویسی و منبع‌دار شد؛ K-013 و M-002 که منبع نادرست داشتند به «فقط قالب» برگشتند و در سند ثبت شد.
- هیچ نوشتن زنده، انتشار وردپرس، تغییر دادهٔ شهرستان یا شمارندهٔ خوشه انجام نشد؛ شمارنده‌های `done` دست‌نخورده‌اند. وضعیت production و safe-lock تغییر نکرد.
- گام بعد: پرکردن ۱۱ کارت قالب (عکس/صدای مجوزدار، مجموعهٔ مختصات یکسان، جدول سال مترو)، رفع ۴ اختلاف منبع، افزودن کارت‌های سرانه با دادهٔ سالانه، و اتصال کارت‌ها به خوشهٔ استان مربوط.

---

# به‌روزرسانی لاگ — ۲۰۲۶-۱۱-۳۰ — تهران v6

- job فقط‌خواندنی `20261201-tehran-v6-county-diff-preflight.json` در run `46447486496` موفق و نتیجه در `tools/wp-agent/results/20261201-tehran-v6-county-diff-preflight.json` ثبت شد: اسلامشهر `219` و پاکدشت `221` publish، probe هر دو 200؛ live متن‌ها با v6 تفاوت داشتند (0.2691 و 0.1543 similarity). thumbnail فعلی 4462 و 4468؛ مجوز/manifest در این اجرا تأیید نشد.
- job دو جایگزینی `tools/wp-agent/jobs/20261201-tehran-v6-county-updates.json` اضافه شد. PR #252 merge شد، SHA `948acb7799b9a610e55464cca562802902b65e08`; Build gates `46449071265` موفق. Probe PR skipped.
- **Dispatch نوشتنی intentionally انجام نشد**: `.agent/RULES.md` صریحاً hosted runner بدون state/journal پایدار را fail-closed می‌کند؛ DEC-20261130-02 این مانع را لغو نکرد. GitHub API برای خواندن repository variable دسترسی نداد (403). هیچ write یا rollback اجرا نشد. تصمیم نهایی فعلاً safe-lock است.
- محلی: قالب شهرستان 8/8، fa_lint بسته v6: 56 فایل/0 مورد؛ test_wp_agent_jobs و test_job_state_recovery سبز؛ diff-check سبز. شمارنده `done` تغییر ندارد.

---

# نشست ۲۰۲۶-۱۱-۳۰ (سوم، پایان) — تأیید کامل مالک برای انتشار؛ handoff برای نشست بعد

- مالک پس از دریافت گزارش PR #247 (ادغام‌شده `17c3f4e`) نوشت: «مرج کن و پیام برای نشست بعد رو اماده کن و بفرست که اجازه کامل داره موارد بدون مشکل رو منتشر کنه، تایید من رو کامل داره»
- ثبت تصمیم: `DEC-20261130-01` (محدودهٔ تأیید = موارد «بدون مشکل» با شرط‌های گیت/عکس/بدون ابهام/غیرمذهبی/غیرمنسوخ/شناسهٔ قطعی؛ مستثنا: اماکن مذهبی، جمکران، batch7) و `DEC-20261130-02` (مسیر مجاز = runner میزبانی‌شده با dispatch دستی از `main` پس از gate، `rollback_on_fail`، موج ≤۱۰؛ پیشنهاد پانویس تاریخ‌دار روی `.agent/RULES.md`).
- پیام نشست بعد ساخته شد: `docs/live-site/NEXT-SESSION-PROMPT-2026-11-30.md` (۷ موج اجرایی به ترتیب + شروع/پایان نشست). به گزارش یک به‌روزرسانی بالای فایل افزوده شد.
- حافظه (`hot`, `roadmap`, `decisions`, `STATUS`, `session/current`) همگام شد. **هیچ نوشتن زنده‌ای انجام نشد.**

---

# نشست ۲۰۲۶-۱۱-۳۰ (سوم) — گزارش پیش‌نویس‌های منتشرنشده، مقایسه با سایت زنده و موانع انتشار

- نقشهٔ سایت زنده (attraction/city/province) گرفته و با `docs/live-site/attraction-drafts/` و `outbox/` مقایسه شد: ۹۳ جاذبهٔ زنده؛ ۶۲ پیش‌نویس تازهٔ منتشرنشده؛ ۵۷ جایگزین منتشرنشده (۳۱ live-replacements + ۸ اصفهان + ۱۸ v6 تهران)؛ v6 تهران (۸ شهرستان + هاب ۴۳) و ۳۵ بستهٔ بازنویسی شهرستان ۱۵–۱۹ نوامبر هرگز زنده نشده‌اند (شاهد: `lastmod` زنده قدیمی‌تر از بسته؛ هفتکل/دزفول/طبس بازبینی مستقیم). صف نازک ۹۷ مانده، بدون پیش‌نویس.
- job فقط‌خواندنی `20261201-isfahan-three-attractions-preflight.json` از `main` اجرا شد (run `46422022637`، `ok: true`): قالب ۲.۲۷.۰؛ اصفهان ۳۴۲۹ = ۱۹۸۸ واژه/۰ عکس؛ نجف‌آباد ۱۶۰ = ۹۲۵ واژه/۴ عکس (۴۷۰۲ مجاز برای ارگ)؛ خوانسار ۱۷۵ = ۷۱۰ واژه/۱ عکس نامتناسب؛ سه جاذبهٔ هدف ۴۰۴. هیچ نوشتنی انجام نشد.
- `chain.py` روی ۹۳ پیش‌نویس: ۴ زرد / ۸۹ قرمز؛ قرمزها مکانیکی (جدول ۳۱، URL برهنه/لاتین ۵۶، جای‌نگهدار ۴، FAQ، `sa_city_id` کیش ۶، طول). گزارش‌های `tools/attraction-pipeline/out/<slug>/` تولید شد.
- یافته‌های زنده: ۳۷ جاذبه `lastmod=-0001`؛ `tabas-attractions` → `/city/tabas/`؛ artifact جدول/`\\|`/«پیش‌نویس پژوهشی» روی شهرستان‌های زنده؛ `HTTP 500` گذرا روی `/city/isfahan-city/`.
- تحویل: `docs/live-site/unpublished-drafts-report-2026-11-30.md` (گزارش کامل + موانع/راه‌حل + «قابل انتشار همین الان» + ۲۶ بند باقی‌ماندهٔ کار + پیوست زنجیره) و `docs/live-site/briefs/live-sitemap-{attraction,city}-2026-11-30.txt`. حافظه (`hot`, `roadmap`, `log`, `.agent/STATUS.md`, لاگ دسته) به‌روز شد. شمارنده‌های خوشه/نازک دست‌نخورده.

---

# ادامهٔ نشست ۲۰۲۶-۱۱-۳۰ — شمارنده‌ها و ادغام PR #245

- شمارش مستقیم: `topic_clusters_100.json` = ۶ خوشه done، ۲ in_progress، ۹۲ todo؛ شاخه‌ها ۱۸ done، ۲۲ موجود زنده نیازمند ممیزی، ۱۹۹ todo. `thin_rewrite_queue.json` = ۲۰ done از ۱۱۷، ۹۷ باقی‌مانده. کاتالوگ جاذبهٔ ۲۸ نوامبر = ۵۷ زنده، ۹۹ پیش‌نویس تازه، ۵۷ پیش‌نویس جایگزین.
- PRهای #242–#244 قبلاً ادغام شده بودند؛ PR #245 (`Prepare Isfahan attraction preflight and correct city links`) نیز در ۲۰۲۶-۱۱-۳۰ ادغام شد، merge commit `72429dddf71c9cd56db673aed3bed938acc36696`. Build gates، Protect Critical Files و county build پاس شدند؛ Site probe عمداً skipped ماند. شاخهٔ فعال با main همگام و پاک است.
- تست محلی با `.venv`: ۲۳ pytest پاس؛ تست‌های attraction chain، Farsi lint، prose, county template/run، memory/cluster, wp-agent jobs/safety/recovery/reconciliation, photo import، py_compile و `git diff --check` پاس. PHP در محیط محلی موجود نبود؛ CI کامل گیت‌هاب سبز شد به‌جز Site probe که skipped بود.
- هیچ عملیات زندهٔ وردپرس، انتشار، عکس-import یا probe انجام نشد.
- paired rewrite county+attraction برای اصفهان/خوانسار/نجف‌آباد هنوز تکمیل نشده؛ این بدهی در hot/roadmap ثبت شد و شمارنده‌ها حفظ شدند.

---

# نشست ۲۰۲۶-۱۱-۳۰ — سه تصویر ارسالی مالک: بازبینی محلی، preflight و انتشار انجام نشد

- `chain.py` روی ناژوان، خوانسار و ارگ دوباره اجرا شد: هر سه زرد/بدون قرمز؛ تعداد واژه‌ها ۱۱۷۱، ۱۲۱۲، ۱۱۸۲. جزئیات هشدارهای Hazm/AI/lint و قیدهای عمومی در `docs/live-site/briefs/isfahan-owner-submitted-review-2026-11-30.md`.
- مشاهدهٔ مستقیم تصاویر: ناژوان تصویر نوشته‌دار و کلاژی است؛ خوانسار دو نما را در یک قاب ترکیب می‌کند؛ برای محل دقیق هر دو نما شاهد مستقل نیافتیم. alt/noteهای manifest اصلاح شد؛ alt ارگ هم توصیفی‌تر شد.
- منابع: مهر چشمهٔ «مرزنگوش» پارک سرچشمه را ذکر می‌کند، اما وصل آن به دشت/عکس را ثابت نمی‌کند. منابع ارگ دربارهٔ عصر صفوی و قاجار متعارض‌اند؛ frontmatter و meta سن بنا به «نامشخص» تغییر کرد.
- HTML سه مقاله در outbox دوباره ساخت؛ JSON meta ناژوان و ارگ همگام شد. آزمون واردساز تصویر و ایمنی job + `git diff --check` موفق.
- job فقط‌خواندنی روی شاخهٔ فعال است، نه main؛ workflow main-only است و runner بدون journal/storage پایدار production مجاز نیست. هیچ job/درخواست زنده‌ای اجرا نشد؛ عکس import و مقاله‌ها publish نشده‌اند؛ هیچ live id/receipt/status تازه‌ای نداریم.
- شمارنده‌ها تغییر نکردند. گام بعد: بستن بدهی مکان/منابع و کیفیت محتوا؛ تأمین runner پایدار؛ اجرای مجاز preflight فقط‌خواندنی از main؛ سپس تصمیم انتشار و راستی‌آزمایی طبق قاعدهٔ سه گیت.

---

# نشست ۲۰۲۶-۱۱-۳۰ — پیش‌پرواز استان ۳ اصفهان (زنده مسدود)

- شناسهٔ شهرستان اصفهان در دادهٔ مرجع، رودمپ و پیش‌نویس‌های مربوط از `153` به `3429` و مسیر به `/city/isfahan-city/` اصلاح شد.
- مانیفست پنج‌عکسی photo-first ساخته شد؛ هنوز import نشده است. هشت مقالهٔ موجود به‌عنوان جانشینی با شناسهٔ زنده علامت خوردند.
- `chain.py` روی ۱۶ فایل اجرا شد: ۴ زرد، ۱۲ قرمز؛ مقاله‌ها برای انتشار آماده نیستند. هیچ job یا عملیات زنده اجرا نشد؛ runner پایدار مشترک فراهم نیست.
- گزارش: `docs/live-site/briefs/isfahan-preflight-2026-11-30.md`. شمارنده‌ها تغییر نکردند.

---

## ۲۰۲۶-۱۱-۲۹ (قالب فرزند ۲.۲۶.۰ — داشبورد روشن‌تر + «یکان»؛ + اصلاح‌های پس‌انتشار ۲.۲۵.۰)

**نتیجهٔ انتشار (اقتدار مخزن):** PR **`#238`** (CI سبز: Protect Critical Files، Persian lint/Build gates، County build) ادغام شد (`b66a683`)؛ گردش‌کار `Release child theme` → **ریلیز `sarzaminaryan-child-v2.26.0` منتشر شد** (`sarzaminaryan-child-v2.26.0.zip` + `.sha256`؛ ۲۰۲۶-۱۱-۲۹T18:13Z؛ run `46293926931`). همهٔ ۴۰ گارد قالب و تست‌های افزونه‌ها زیر `@php-wasm/cli` سبز بودند. **هیچ نصب زنده‌ای انجام نشد** — منتظر پشتیبان تازهٔ UpdraftPlus مالک (OWNER-NOTES §4-b).

**درخواست مالک:** داشبورد «روشن‌تر، سرخ‌تر، خلوت‌تر» + اتمام مسیر انتشار تا ریلیز.

**کار انجام‌شده:**
1. داشبورد: پس‌زمینهٔ سرمه‌ایِ روشن‌تر `#24304C` (سطوح `#2D3A58`/`#364366`/`#414F78`؛ شیار `#1E2742`)، گرید ۳۲px پررنگ‌تر؛ دو اسکن‌لاین قرمز کالابریا `#F03F2B` بالا→پایین (گسترهٔ «slow» ۱۴s و «erratic» ۹s؛ زیر `prefers-reduced-motion: reduce` خاموش)؛ فونت «یکان» (B Yekan، MIT، `yekan-font@1.0.0`) آفلاین و فقط در داشبورد.
2. حذف همهٔ تله‌متری/کدهای EN داشبورد (`SYS.*`/`KPI.*`/`CHART.*`/`Stage`/`HUD`/`RADAR`/نام‌های EN دریاها و استان‌ها)؛ ارقام فارسی؛ CSV → `iran-provinces.csv`؛ پاک‌سازی قواعد CSS بلااستفاده و `letter-spacing`.
3. اصلاح‌های پس‌انتشار ۲.۲۵.۰ (c7d14e9): `--sa-canvas: 250 249 245` اکنون از منبع `theme.css` کامپایل می‌شود (`build.sh`، بی‌تفاوتِ artifact)، سایه‌های عمیق‌تر کارت‌ها، تیترهای بخش قرمز بی‌برش، چیپ `.sa-toc__count` قرمز، TOC موبایلی کوچک‌تر، حذف خط اعتبار `sa-archive`.
4. نسخه‌ها = **2.26.0** هم‌زمان در `style.css` / `SA_CHILD_VERSION` / `Stable tag` / CHANGELOG ریشه و قالب / `readme.txt` / `OWNER-NOTES.md` §۴ و §4-b / گارد `test-seo-coord-archive-fixes.php`.
5. گاردها در CI و زیر `@php-wasm/cli` سبز. **هیچ نصب زنده‌ای انجام نشد**؛ دروازهٔ نصب زنده = پشتیبان تازهٔ UpdraftPlus → تگ `sarzaminaryan-child-v2.26.0` → تأیید پس از نصب؛ بازگشت فوری با سوئیچ `sa_2026_design` (ROLLBACK §۱).

---

## ۲۰۲۶-۱۱-۲۹ (قالب فرزند ۲.۲۵.۰ — پالت ۶۰·۳۰·۱۰ در کل سایت)

**نتیجهٔ انتشار (اقتدار مخزن):** PRهای `#234` (کد+مستندات، CI سبز)، `#235` و `#236` (رفع دو پین کهنهٔ گارد county-insights که دروازهٔ انتشار گرفت — هالهٔ `rgba(244,63,94→240,63,43` و برچسب `rgba(16,54,120→42,66,98`)) همگی ادغام شدند. گردش‌کار `Release child theme` → **ریلیز `sarzaminaryan-child-v2.25.0` منتشر شد** (ZIP ‎27,625,065 بایت + SHA-256؛ ۲۰۲۶-۱۱-۲۹T17:14Z). همهٔ ۴۰ گارد قالب و تست‌های افزونه‌ها زیر `@php-wasm/cli` سبز بودند. **هیچ نصب زنده‌ای انجام نشد** — منتظر پشتیبان تازهٔ UpdraftPlus مالک (OWNER-NOTES §4-b).

**درخواست مالک:** «پالت کل سایت» — اعمال پالت ۶۰·۳۰·۱۰ (کرم `#F4F0E6` / سرمه‌ای `#2A4262` / قرمز کالابریا `#F03F2B`) روی کل سایت و مرج کار نشست قبلی. کار نشست قبل در مخزن موجود نبود؛ بازپیاده‌سازی کامل از صفر انجام شد.

**کار انجام‌شده:**
1. بازنویسی `tools/design/2026-refresh/src/theme.css` (یک بلاک توکن واحد برای `:root` و هر دو دامنهٔ alias؛ `--sa-accent: 240 63 43`) و کامپایل مجدد `sa-2026.css`؛ `child.css` بازیابی شد و با نگاشت هدفمند (شش پاس + اصلاح پس از census: سایهٔ نرم، خط‌چین رنگ‌ها، گچِ اتکریم) طبق «سندیس رنگ» بازچینش شد؛ پنج استایل دیگر (`landing`, `gallery`, `city-contrib`, `dashboard`, `ready-articles`) هم به همان بدل شدند.
2. یکپارچه‌سازی «شناسنامه»ها (استان/شهرستان/جاذبه) روی یک بلاک ۶۰·۳۰·۱۰ در `child.css`؛ دشبورد تیره حفظ ولی نئون/فوکوس/مرز/تله‌متری به `#FF6B4A`/کرم تغییر کرد؛ رنگ‌های درون PHP و JS (`entity-bars.php` `sa_bar_colors()`، `og-card.php`، `county-fallback-card.php`، `seo.php` theme-color، `geo-counties.php`، `gallery.php`، `admin.php`، `education.php`، `ready-articles.php`، `card-entity.php` (۱۲ اکسنت → ۳ اکسنت کالابریا)، `dashboard.js` (COUNTRY_COLORS/DONUT_COLORS/lerpColor)، `ready-articles.js`) همگام شدند.
3. گاردها به نسخه و پالت تازه هم‌تراز: `test-article-cards.php` (رمپ سرمه‌ای + `var(--sa-ink,#2a4262)`)، `test-design-2026.php` (`#fce3df` + `.sa-license-credit #6B7280` حفظ)، `test-fallback-card.php` (سرمه‌ای/قرمز)، `test-seo-coord-archive-fixes.php` (نسخه ۲.۲۵.۰). معنایی سبز/قرمز فرم‌ها، کهربایی «در انتظار»، وضعیت‌های هستهٔ WP و `legacy/` عمداً دست‌نخورده؛ گاردهای `#111827`/`#6B7280` سر جای خود.
4. مستندات: `CHANGELOG.md` (ریشه)، `wp-content/themes/sarzaminaryan-child/CHANGELOG.md` (`## 2.25.0`)، `readme.txt` (`= 2.25.0 =` + `Stable tag: 2.25.0`)، `style.css` (`Version: 2.25.0`)، `functions.php` (`SA_CHILD_VERSION = 2.25.0`)، `docs/design/2026-11-refresh/OWNER-NOTES.md` **§۴** (جدول نگاشت قبل→بعد) و **§4-b** (دروازهٔ نصب پس از پشتیبان UpdraftPlus)، `docs/design/2026-11-refresh/README.md`، `.memory/{hot,roadmap,log}.md`.
5. PHP محلی در دسترس نبود؛ گاردها در CI اجرا می‌شوند. **هیچ نصب زنده‌ای انجام نشد**؛ دروازهٔ نصب زنده = پشتیبان تازهٔ UpdraftPlus → تگ `sarzaminaryan-child-v2.25.0` → تأیید پس از نصب؛ بازگشت فوری با سوئیچ `sa_2026_design` (ROLLBACK §۱).

---

## ۲۰۲۶-۱۱-۲۹ (تکمیل ۱۰۰٪ شاخه‌های گیلان `21/21` و خراسان رضوی `10/10` — واردسازی ۴ عکس WebP + انتشار ۴ جاذبهٔ ماسال و مشهد)

**درخواست مالک:** ارسال ۳ عکس اختصاصی برای **غار آویشو ماسال**، **پارک طبیعی هفت‌حوض مشهد** و **سرزمین موج‌های آبی مشهد** + دستور صریح نگارش و انتشار **حرم امام رضا در مشهد** صرفاً از نظر مکانی و رفاهی (ساختار و شکل فضایی، رفت‌وآمد، اسکان، رفاهیات، کمبودها، راه‌کارهای پیش روی مسافران و هشدارهای مهم — بدون هیچ سخن دربارهٔ مقدس بودن، اسلام یا آرامش معنوی).

**کار انجام‌شده:**
1. تبدیل ۳ تصویر ارسالی مالک به WebP چهار‌به‌سه زیر ۱۰۰ کیلوبایت در `tools/photos/files/` (`sa-archive`) + راستی‌آزمایی تصویر آزاد ویکی‌انبار `File:Imam_Reza_shrine.jpg` (`CC BY-SA 3.0`، عکاس `mohammad hosein tabatabaeian`)؛ واردسازی هر ۴ تصویر در اجرای `46274954529` (PR `#230`) با شناسه‌های **`5848`** تا **`5851`** (`refused: []`, `failed: []`).
2. تدوین مقالات کامل بالای ۱۲۰۰ واژه برای `avishu-cave-masal` (۱۵۳۴ واژه) و `imam-reza-shrine` (۲۰۵۳ واژه، صرفاً مکانی و رفاهی با صفر واژهٔ مذهبی/تبلیغی) در کنار مقالات آمادهٔ `water-waves-land` (۱۴۱۶ واژه) و `haft-hooz-park` (۱۳۴۳ واژه)؛ عبور از `chain.py`، `fa_lint` و `prose_guard`.
3. کامپایل HTML/meta در `tools/wp-agent/outbox/20261129-mashhad-masal/` با `_thumbnail_id` متصل (`5848..5851`) و اجرای انتشار زنده در PRهای `#231` و `#232` (اجراهای `46275967264` و `46277663622`، `ok: true`): انتشار زندهٔ پست‌های **`5852`** (`water-waves-land`)، **`5855`** (`haft-hooz-park`)، **`5858`** (`avishu-cave-masal`) و **`5861`** (`imam-reza-shrine`)؛ به‌روزرسانی لینک‌سازی ۴لایه در `414`, `50`, `5753`, `5828`, `5825`؛ پاک‌سازی کش `[50, 63, 64, 414, 466]` و تأیید `HTTP 200` در هر ۱۱ نشانی `probe`. هر **۲۱ از ۲۱ شاخهٔ گیلان** و **۱۰ از ۱۰ شاخهٔ خراسان رضوی** کامل شد و کل جاذبه‌های منتشرشدهٔ سایت به **`93`** رسید؛ شمارنده‌های چرخهٔ خوشه‌ای (`0/31` استان، `6/100` خوشه، `18/239` شاخه) دست‌نخورده ماندند.

---

## ۲۰۲۶-۱۱-۲۹ (استان ۲ خراسان رضوی — واردسازی ۷ عکس WebP + انتشار زندهٔ ۷ جاذبهٔ مشهد و نیشابور + تکمیل خوشهٔ `#34` نیشابور)

**درخواست مالک:** «استان بعدی به ترتیب اولویت کامل به همین شکل جلو برو تا آخر هر جا تصویر شاخص مناسب یا آزاد نبود اسم جاذبه را به فارسی بنویس من در پیام بعدی عکس رو می‌فرستم».

**کار انجام‌شده:**
1. بررسی هر ۱۰ شاخهٔ استان ۲ (**خراسان رضوی**، `wp_id=50`: خوشهٔ `#2` مشهد با ۷ شاخه و خوشهٔ `#34` نیشابور با ۳ شاخه)؛ راستی‌آزمایی و ثبت ۷ عکس آزاد ویکی‌انبار در `tools/photos/20261129-razavi-khorasan-photos.json` و واردسازی چهار‌به‌سه WebP زیر ۱۰۰ کیلوبایت پیش از انتشار در اجرای `46269540750` (PR `#227`) با شناسه‌های `5818` تا `5824` (`refused: []`, `failed: []`).
2. تدوین ۹ مقالهٔ کامل بالای ۱۲۰۰ واژه با لحن یکدست «تو»، منابع غیرویکی‌پدیایی و خوانایی `45..57` در `docs/live-site/attraction-drafts/razavi-khorasan/` (شامل ۲ مقالهٔ بدون عکس آزاد مشهد: `water-waves-land` و `haft-hooz-park` بدون هیچ لینک ورودی زنده)؛ نگه‌داشتن `imam-reza-shrine` تا تصمیم مالک بر پایهٔ قاعدهٔ اماکن مذهبی.
3. کامپایل بسته‌های HTML/meta در `tools/wp-agent/outbox/20261129-razavi-khorasan/` با `_thumbnail_id` متصل (`5818..5824`) و لینک‌سازی ۴لایهٔ `target="_self"`، به‌روزرسانی صفحهٔ `/province/razavi-khorasan/` (`50`)، ادغام PR `#228`، سبز شدن `Build gates` (`46270173224`) و اجرای ۱۹گامی `wp-agent` (`46270627824`, `ok: true`): انتشار زندهٔ پست‌های **`5825`** (`ferdowsi-tomb`), **`5828`** (`koohsangi-park`), **`5831`** (`torqabeh`), **`5834`** (`shandiz`), **`5837`** (`khayyam-tomb`), **`5840`** (`attar-tomb`) و **`5843`** (`wooden-village-neyshabur`)؛ پاک‌سازی کش `[50, 63, 64]` و تأیید `HTTP 200` در هر ۱۱ نشانی `probe`. خوشهٔ `#34` نیشابور ۳ از ۳ کامل شد و کل جاذبه‌های منتشرشدهٔ سایت به **`89`** رسید؛ شمارنده‌های چرخهٔ خوشه‌ای (`0/31` استان، `6/100` خوشه، `18/239` شاخه) دست‌نخورده ماندند.

---

## ۲۰۲۶-۱۱-۲۹ (ادامهٔ نشست جاذبه‌ها — موج ۲ گیلان + تکمیل لینک‌سازی متقابل ۴لایه در سراسر گیلان)

**درخواست مالک:** «ادامه بده و لینک‌سازی متقابل هم انجام بده»؛ سپس تأیید `publish_4_and_reciprocal_links` (انتشار ۴ جاذبهٔ موج ۲ گیلان با عکس مجوزدار WebP، نگه‌داشتن `talesh-rail-sled` تا دریافت عکس مجوزدار، به‌روزرسانی لینک‌سازی ۴لایهٔ گیلان و پاک‌سازی کش ۸ شهرستان).

**کار انجام‌شده:**
1. بررسی ویکی‌انبار و منابع آزاد برای ۵ جاذبهٔ تالش و رودبار؛ تأیید پیوست موجود `5653` برای داماش رودبار و یافتن ۳ عکس آزاد ویکی‌انبار برای سوباتان تالش (`File:سوباتان.JPG`, `CC BY-SA 3.0`)، ساحل و جنگل گیسوم (`CC BY 3.0`) و دریاچه ویستان بره‌سر (`CC BY-SA 4.0`) با تنظیم `"preserve_thumbnail": true` در `tools/photos/20261129-gilan-wave2-photos.json`؛ توقف `talesh-rail-sled` در مرحلهٔ ۲ به‌علت نبود هیچ عکس آزاد؛ واردسازی/بهینه‌سازی WebP در اجرای `46259942479` (PR `#221`) با شناسه‌های `4785` (بازاستفادهٔ WebP)، `5762` و `5763` (`refused: []`, `failed: []`).
2. بازنویسی کامل‌الجملهٔ هر ۵ مقالهٔ موج ۲ گیلان (۱۲۰۴–۱۳۲۸ واژه، خوانایی ۶۶–۷۰، لحن «تو»، منابع معتبر غیرویکی‌پدیایی، صفر خطای `fa_lint`/`prose_guard`) و تکمیل لینک‌سازی متقابل ۴لایه (`target="_self"`, بدون تکرار مقصد، حداکثر ۳ لینک در هر بند) روی صفحهٔ استان گیلان (`414` با لینک به هر ۱۹ جاذبهٔ زندهٔ گیلان) و هر ۱۸ جاذبهٔ مخزن‌محور گیلان بدون تغییر بدنهٔ شهرستان‌ها (کارت‌های خودکار `data-sa-relation` قالب مسئول لینک شهرستان ← جاذبه‌اند).
3. ادغام PR `#222`، سبز شدن `Build gates` (`46260842687`) و اجرای ۲۷گامی `wp-agent` (`46261296051`, `ok: true`): انتشار `5764` (`subatan-talesh`)، `5767` (`gisoum-beach-talesh`)، `5770` (`damash-rudbar`) و `5773` (`vistan-lake-rudbar`)؛ به‌روزرسانی `414` و ۱۴ جاذبهٔ زنده (`2331, 5689, 5692, 5695, 5732..5759`؛ پشتیبان‌های `5765..5804`)؛ پاک‌سازی کش LiteSpeed روی `[414, 453, 454, 455, 458, 461, 462, 463, 466, 2630]`.
4. بلافاصله پس از ارسال عکس اختصاصی مالک برای `talesh-rail-sled` (`tools/photos/files/talesh-rail-sled.webp`, ۵۸۰×۴۳۵ WebP با حجم ۹۴٫۴ کیلوبایت، کد `sa-archive`): واردسازی پیوست `5806` در اجرای `46264017334` (PR `#224`) و انتشار پست **`5807`** (`talesh-rail-sled`, پشتیبان `5808`) همراه به‌روزرسانی لینک‌سازی ۴لایهٔ `414, 5764, 5767, 5750` و پاک‌سازی کش `[414, 454, 455]` در اجرای `46264960065` (PR `#225`, `ok: true`, هر ۶ آدرس `probe` کد `200`). اکنون **۲۰ از ۲۱ شاخهٔ گیلان** زنده است و کل جاذبه‌های منتشرشدهٔ سایت به **`82`** رسید؛ شمارنده‌های چرخهٔ خوشه‌ای (`0/31` استان، `6/100` خوشه، `18/239` شاخه) دست‌نخورده ماندند.

---

## ۲۰۲۶-۱۱-۲۹ (نشست جاذبه‌ها — موج ۱ گیلان: ۱۰ جاذبه با تصویر شاخص مجوزدار پیش از انتشار)

**درخواست مالک:** ادامهٔ انتشار جاذبه‌ها طبق `docs/live-site/attraction-publish-law.md`؛ انتخاب مالک: «گیلان — ۱۰ تای اول از ۱۸ مانده»، سپس تأیید `approve_all_10` (وارد کردن ۲ عکس آزاد جدید و انتشار هر ۱۰ جاذبه با تصویر شاخص؛ نگه‌داشتن غار آویشو به‌علت نبود عکس آزاد).

**کار انجام‌شده:**
1. بررسی هر ۸ شهرستان گیلان و بسته‌های عکس واردشده (`20261127-attractions-featured-c` با شناسه‌های `5651..5663`)؛ یافتن و راستی‌آزمایی ۲ عکس آزاد ویکی‌انبار برای `lahijan-ahrar-cable-car` (`CC BY 3.0`, `Nikpay`) و `olsablangah-masal` (`CC BY-SA 4.0`, `Rasool abbasi17`)؛ ثبت `tools/photos/20261129-gilan-wave1-photos.json` و وارد کردن آن‌ها پیش از انتشار در اجرای `46249763616` (PR `#218`) با پیوست‌های `5730` و `5731` (`failed: []`, `refused: []`).
2. بازنویسی کامل‌الجملهٔ هر ۱۰ مقالهٔ موج ۱ گیلان در `docs/live-site/attraction-drafts/gilan/` (۱۲۴۰–۱۲۸۸ واژه، خوانایی ۶۶–۷۰، لحن یکدست «تو»، بدون جدول و بدون سال میلادی/اعشار چهاررقمی `۱۹../۲۰..` در متن فارسی، عبور کامل از `chain.py` مراحل ۱–۶ و ۹ و `fa_lint`/`prose_guard`).
3. ساخت بستهٔ `tools/wp-agent/outbox/20261129-gilan-wave1/` با اتصال مستقیم `_thumbnail_id` در `.meta.json` هر ۱۰ جاذبه پیش از انتشار، ادغام PR `#219`، سبز شدن `Build gates` (`46250349263`) و اجرای `wp-agent` (`46250801665`): انتشار موفق هر ۱۰ پست (`5732, 5735, 5738, 5741, 5744, 5747, 5750, 5753, 5756, 5759`؛ پشتیبان‌ها `5733..5760`) و تأیید `probe` زنده (`200`, `index, follow`, `h1=1`, WebP `<100KB`). کل جاذبه‌های زندهٔ سایت به `77` رسید؛ شمارنده‌های خوشه‌ای (`0/31` استان، `6/100` خوشه، `18/239` شاخه) دست‌نخورده ماندند.

---

## ۲۰۲۶-۱۱-۲۹ (نشست جاذبه‌ها — انتشار موج ۱ و ۲ + تصاویر شاخص + قانون دائمی)

**درخواست مالک:** انتشار انبوه جاذبه‌ها (۱۲ جاذبه)، سپس «تصاویر شاخص برایشان بگیر»، سپس «سند قانون مو به مو بنویس و مرج کن و پیام نشست بعد را توی کدباکس بگذار».

**کار انجام‌شده:** تالاب انزلی (۲۳۳۱) منتشر و تأیید شد؛ موج‌های ۱ و ۲ با `sa_agent_publish_draft` منتشر شدند (پست‌های ۵۶۷۴ تا ۵۷۰۷ + زندهٔ جانشینی ۲۳۵۴ و ۲۳۲۵)؛ jamkaran به‌دستور مالک trash باقی ماند؛ تصاویر شاخص برای ۱۰ پست با manifestهای `tools/photos/*.json` و `featured-photo-set` تنظیم شد (runهای 46219789801 از 46217912190 که روی jamkaran شکست خورد)؛ PRهای این دورهٔ جاذبه‌ها مرج شدند؛ آخرین‌ها #214 (job retry)، #215 (لاگ نهایی) و #216 (تصمیم‌های مالک) — main tip = `63d7a39`.
**تازه ثبت‌شده:** قانون انتشار جاذبه‌ها `docs/live-site/attraction-publish-law.md` + ارجاع در `AGENTS.md` بند ۱۳، `AGENT_RULES.md` و `.agent/RULES.md` و `CLAUDE.md` + پیام نشست بعد `docs/live-site/NEXT-SESSION-PROMPT-2026-11-29.md` (کدباکس).

## ۲۰۲۶-۱۱-۲۸ (نشست GSC) — تحلیل شش‌گروهی پوشش سرچ‌کنسول و ارتقای ابزار کاوش

**درخواست مالک:** پوشهٔ Drive با شش خروجی Coverage-Drilldown؛ «خطاهای سایت را بررسی، تقسیم‌بندی، دلیل و راه‌حل بده و خودت هم پیشنهاد بده».

**کار انجام‌شده:**
1. تجزیه و تطبیق کامل ۴۲۹ ردیف (404=۴۹، noindex=۱۴۷، redirect=۲۱، crawled=۳۲، duplicate=۷۰، discovered=۱۱۰) با دادهٔ زندهٔ
   دروازهٔ ایندکس (`tools/wp-agent/results/20261124-thin-gate-verify.json`)، رجیستری ۶۲۲ مقاله و کد قالب.
2. گزارش تحلیلی `docs/live-site/gsc-coverage-2026-11-28.md` (۱۲ بخش: خلاصهٔ اجرایی، تبصرهٔ کهنگی داده، شش گروه با دلیل
   فایل:خط و راه‌حل، باگ‌های تازه، بخش «کهنه/خطا نیست»، ۱۰ پیشنهاد اولویت‌دار).
3. **ارتقای `tools/ops/probe_urls.py`:** استخراج متای `robots` و `canonical`، یازده نمونهٔ تازه از خانواده‌های همین گزارش،
   و چاپ آن‌ها در جدول و annotationهای Actions — تا «منبع noindex» (قالب یا بیرون از مخزن) پیش از هر تغییر روشن شود.
4. **گارد `tools/ops/test_probe_urls.py`** (۹ تست، سبز محلی) + ثبت به‌عنوان step در job `guards` فایل `build-gates.yml`.

**تشخیص‌های تازه:** صفحه‌بندی فصل/دسته هیچ نگهبان ۳۰۱ ندارد (۲۹ ردیف ۴۰۴) · ۷۰ نسخهٔ `?city` بدون کنونیکال (خزش زنده ۲۲–۲۵ نوامبر) ·
`lastmod -0001-11-30` برای ۱۸ دیدنی و همان ۱۷ ردیف crawled · دستهٔ کمپینگ «۶۷ راهنما» با فهرست خالی (`post_type=post`) ·
مختصات با جداکنندهٔ اعشار فارسی در `single-city.php:317` و `single-attraction.php:110` · `bushehr` مادر خوشه خودش noindex.

5. **راستی‌آزمایی زنده از رانر:** `site-probe` run `46158517398` (۳۶ آدرس). سه فرض رد شد (فصل/برچسب/نویسنده همه `index, follow` — ردیف‌های
   GSC کهنه‌اند) و دو باگ تأیید شد: کنونیکال غلط `/city-contrib/` → `/blog/`، و نبود کنونیکال در آرشیو نویسنده.
   در اجرای نخست (`46158353326`) سقف ۱۰ annotation گیت‌هاب شانزده آدرس را حذف کرد؛ با `ANNOTATION_CHUNK=6` + تست تازه رفع شد.

**انجام نشد (عمدی):** هیچ نوشتن زنده، هیچ استقرار، هیچ درخواست ایندکس، و هیچ تغییر رفتاری در `inc/seo.php`/`inc/entity-bars.php`/`inc/guide-hub.php`
(پچ‌ها دقیق مستند شدند تا در نشست بعد با گارد PHP و در یک PR جدا اعمال شوند).

---

## ۲۰۲۶-۱۱-۲۸ — تشخیص و رفع ۴۰۴ شدن مسیرهای موجودیت (PR #186)

**گزارش مالک:** «چک کن دوباره سایت بازم کار نمی‌کنه! صفحات داخلی هم مثلا استان‌ها و یکی از جاذبه هارو تست کن الان»

**کار انجام‌شده:**
1. ساخت `tools/ops/probe_urls.py` — کاوش فقط‌خواندنی با کد وضعیت واقعی (چون سندباکس به IPهای ایرانی دسترسی ندارد و `fetch_page` کد وضعیت نمی‌دهد).
2. ساخت `.github/workflows/site-probe.yml` — اجرای دستی روی رانر GitHub؛ نتایج از طریق annotation خوانده می‌شود (لاگ و artifact از این شبکه با EOF شکست می‌خورند).
3. تشخیص: صفحه‌های ساده ۲۰۰، همهٔ مسیرهای CPT ۴۰۴، و `‎/?province=tehran` ۲۰۰ → `rewrite_rules` کهنه، نه خرابی PHP.
4. ابطال فرضیهٔ ۴۰۳: `r.jina.ai` برای همهٔ آدرس‌ها (حتی صفحهٔ اصلی) ۴۰۳ می‌دهد؛ مربوط به خود jina است.
5. ساخت `inc/rewrite-heal.php` (v2.24.23) + آزمون ۱۱ سنجه‌ای + گزارش `docs/ops/REWRITE-404-OUTAGE-2026-11-28.md`.
6. سه باگ در حین کار که CI گرفت: کلید rewrite بدون `^` ذخیره می‌شود؛ flush بی‌اثر نباید در هر درخواست تکرار شود (transient یک‌ساعته)؛ `HOUR_IN_SECONDS` در آزمون مستقل تعریف نیست.

**وضعیت:** PR #186، هر سه چک سبز، ریشه در قالب رفع شد؛ رفع فوری دستی هم به مالک داده شد.

---

# گزارش کوتاه نشست‌ها (Session Log)

- **۲۰۲۶-۱۱-۲۷ (ادامه — رفع باگ `changed_counties.py` در برابر force-push):** هنگام ادغام PR #185، گام «Build county pages changed in this push» قرمز شد و علتش این بود: `github.event.before` بعد از rebase/force-push به کامیتی اشاره می‌کرد که دیگر در مخزن نیست، `git diff` خطا می‌داد و اسکریپت — که عمداً fail-closed نوشته شده بود — با کد ۱ می‌مرد (در حالی که هیچ فایل شهرستانی تغییر نکرده بود). اصلاح: `commit_exists()` با `git cat-file -e` و تابع `fallback_base()` که به‌ترتیب `origin/main` ← `origin/master` ← `HEAD~1` را امتحان می‌کند و فقط اگر هیچ مبنایی نبود کل درخت را بررسی می‌کند. تست `test_changed_counties.py` هم به‌روز شد (انتظار قبلی «خطا بدهد» به «با والدِ head کار کند» تغییر کرد). آموزش: **fail-closed در این اسکریپت به‌معنای «نمی‌توانم فایل‌های تغییریافته را تشخیص دهم» بود، نه «محتوا مشکوک است»** — و rebase عادی همین حالت را می‌سازد.
- **۲۰۲۶-۱۱-۲۷ (نشست سوم — تأیید بازیابی سایت و ثبت نتیجه):** مالک گزارش داد «کلا از داخل هاست تغییر دامنه دادم، به دامنهٔ اصلی و قدیمی» و اسکرین phpMyAdmin را فرستاد که در آن `siteurl` و `home` هر دو `https://sarzaminaryan.ir` شده‌اند (ردیف‌های ۲ و ۳). سنجش از بیرون: **صفحهٔ اصلی کامل با HTTP 200 باز شد** — عنوان «سرزمین آریان | دانشنامه ایران عزیز از نمای متفاوت»، `wp-json` هم `url` و `home` را `https://sarzaminaryan.ir` برمی‌گرداند و namespaceهای `sa-agent/v1` و `cc/v1` و `litespeed/v3` حاضرند. شمارنده‌های صفحهٔ اصلی با دادهٔ ۲۵ نوامبر هم‌خوان: استان ۳۱ / شهرستان ۴۸۳ / دیدنی ۵۶ / راهنما ۶۷. آدرس تصاویر و OG هم همه `sarzaminaryan.ir` شده‌اند. **نکتهٔ مهم:** `tools/ops/site_health.py` از این سندباکس همچنان `down` می‌دهد ولی این نشانهٔ خرابی نیست — خروجی مستقیم HTTP/TLS به IPهای ایرانی از این محیط بسته می‌شود (empty reply / TLS EOF) در حالی که پروکسی بیرونی همان دامنه را کامل باز می‌کند. تحویل: سند `docs/ops/SITE-RESTORED-2026-11-27.md` + بستهٔ `domain-typo-fix.sql` برای ۲۰۱ نوشتهٔ باقی‌مانده. شمارنده‌ها دست‌نخورده: `0/31` استان، `6/100` خوشه، `18/239` شاخه.

- **۲۰۲۶-۱۱-۲۷ (نشست دوم — کشف ریشهٔ واقعی: تایپوی دامنه در `wp_options`):** مالک تصریح کرد «خطای تایپی بوده، دامنهٔ جدیدی نداشتیم؛ فقط `sarzaminaryan.ir` هست». با این سرنخ، دادهٔ ۲۵ نوامبر دوباره بازخوانی شد و ریشه پیدا شد: `IR_options` ردیف‌های ۲ و ۳ (`siteurl`, `home`) مقدار **`https://sarzaminyaran.ir`** دارند — یک **y** اضافه؛ آن دامنه `NXDOMAIN` است. یعنی وردپرس هر بازدید را به آدرس مرده ریدایرکت می‌کرد. **تشخیص قبلی («سند/دامنه به vhost وصل نیست») باطل شد** و هر سه سند قبلی با هدر «تصحیح» علامت‌گذاری شدند. محدودهٔ کامل تایپو با پیمایش همهٔ جدول‌ها: `options` ۷ ردیف (۲ بحرانی + litespeed crawler-sitemap + googlesiteskit + ۳ گزارش افزونه)، `posts.post_content` ۲۰۱ ردیف (آدرس **تصویر** در جاذبه ۳۱/راهنما ۶۷/صفحه ۵/ناوبری ۱/پیوست ۳/بازبینی ۹۴)، `postmeta` ۱۰۵، `users.user_url` ۱، `iaa_reports` ۱۰۷، `clarity` ۴۶٬۷۵۴. **`guid` پاک است (۰ مورد)** → هیچ مهاجرت لینک دائمی لازم نیست؛ هیچ لینک داخلی متنی آسیب ندیده (فقط آدرس تصویرها). تحویل: `tools/ops/domain_typo_fix.py` + SQL آمادهٔ `docs/ops/sql/domain-typo-fix.sql` (پشتیبان → پیش‌شمارش → `REPLACE` محدود → راستی‌آزمایی → دستور بازگردانی) + سند `docs/ops/DOMAIN-TYPO-FIX-2026-11-27.md` + ۷ تست `tools/ops/test_domain_typo_fix.py` در CI. **اعتبارسنجی واقعی:** SQL روی کپی پایگاه‌داده اجرا شد؛ هر ۵ شمارنده صفر، `siteurl`/`home` = `https://sarzaminaryan.ir`، و مقدار سریالایز Site Kit با `s:25` همچنان ۲۵ نویسه (جایگزینی ۱۳→۱۳ هم‌طول است، پس سریالایز نمی‌شکند). **هیچ نوشتن زنده‌ای انجام نشد**؛ اجرا در phpMyAdmin با تصمیم مالک است.

- **۲۰۲۶-۱۱-۲۷ (ادامه — رفع قرمزی دروازهٔ بیلد و سبزشدن کامل CI):** در جریان این نشست معلوم شد گردش‌کار `build-gates` **از کامیت `68c1142` حتی اجرا نمی‌شد** (YAML نامعتبر: گام `- name: Site health tool (... vs down vs ok)` بدون گیومه، و کل فایل خطای «mapping values are not allowed here» می‌داد؛ runها با ۰ job فوراً fail می‌شدند). گیومه‌گذاری شد و گردش‌کار از نو اجرا شد؛ سپس **دلیل قرمزی قدیمی‌تر روی `main`** هم پیدا شد: قاعدهٔ تازهٔ `fa_lint` (دستور مالک، ممنوعیت عبارت‌های دیوانی مثل «بررسی شود/استعلام شود/بررسی گردد») با پیش‌نویس قدیمی `tools/wp-agent/outbox/20261121-editorial-pilot/dorud-516.html` تعارض داشت و `test_audit_remediation.py` را می‌شکست؛ سه جمله با لحن مستقیم بازنویسی شد («پیش از رفتن از محیط‌زیست محلی … را بپرسید»، «پیش از حرکت از راهنمای محلی بپرسید»، «برای یک برنامهٔ کوتاه در دسترس است») بدون تغییر معنا یا ادعای تازه. نتیجه: هر دو job گردش‌کار `build-gates` (گاردها با ۳۰ گام + بیلد صفحات شهرستان) **سبز** شدند — اولین اجرای کامل و موفق از ۲۰۲۶-۱۱-۲۵. آموزش: «قرمز بودن CI می‌تواند از خودِ فایل workflow باشد، نه از تست‌ها»؛ پیش از بررسی تست‌ها، اعتبار YAML را با `yaml.safe_load` بسنج. تحویل در PR #182.

- **۲۰۲۶-۱۱-۲۷ (۱۴۰۵/۰۹/۰۶ — تحلیل کامل پوشهٔ Drive، ساخت نقشهٔ سایت از داده و تحویل گزارش ساده):** به دستور مالک «اطلاعات پوشه را کامل آنالیز کن، ساختار کلی را مطابق اسکرین و فایل‌های سایت درست کن و در گیت‌هاب بگذار»، پوشهٔ Drive کامل‌تر خوانده شد. **کشف مهم:** فایل `localhost.csv` (۵۴٫۵MB) یک جدول نیست، بلکه **خروجی کامل phpMyAdmin از ۳۰+ جدول** (`IR_*`، ۲۸۶ سربرگ، ۱۹۶٬۱۲۲ ردیف) و **تازه‌تر از دامپ اکتبر** (تا ۲۰۲۶-۱۱-۲۵). این snapshot اعداد پیشین را به‌روز کرد: استان ۳۱ / شهرستان ۴۸۴ منتشر + ۱۴ پیش‌نویس / جاذبه ۵۶ / **راهنمای سفر ۶۷** (CPT تازه، در دامپ اکتبر صفر) / region ۵۹ / ۴۰۰ پشتیبان خصوصی `sa_agent_backup`. اعداد مرجع دامپ اکتبر (که ابزار روی آن اجرا شد): استان ۳۱ / شهرستان ۴۸۷ / جاذبه ۲۲ / صفحه ۵. تحویل‌ها: ابزار تازهٔ **`tools/ops/site_structure.py`** (بدون وابستگی، دامپ را در SQLite موقت بار می‌کند و فقط عدد می‌دهد: شمارش نوع‌محتوا، بودجهٔ واژه، پوشش متا، توزیع استانی، تاکسونومی، وضعیت `iaa_*`، دامنه/SSL) + ۴ تست آفلاین `tools/ops/test_site_structure.py` (هر ۴ سبز؛ به `build-gates.yml` اضافه شد) + **`docs/live-site/SITE-MAP.md`** (نقشهٔ کامل ۱۲ بخشی: URL map، تاکسونومی، توزیع ۳۱ استان، آناتومی ۱۴ بخشی صفحهٔ شهرستان از روی `template-parts/county/*`، موتور ممیزی، دامنه/SSL) + خروجی ماشینی `docs/live-site/SITE-STRUCTURE.{md,json}` + **`docs/live-site/OWNER-SUMMARY-2026-11-27.md`** (گزارش سادهٔ فارسی برای مالک). **سه یافتهٔ تازه که فرض قبلی مخزن را باطل کرد:** (۱) موتور ممیزی `iaa_*` **ساخته شده و اجرا شده است** (۱۰۷ گزارش، ۲٬۴۸۸ ایراد، ۱٬۲۰۲ ادعای تأییدشده، میانگین ۶۷٫۷) در حالی که `docs/gap-report.md` آن را «پیاده‌سازی‌نشده» می‌دانست؛ (۲) SEO واقعی سایت از متای اختصاصی قالب (`sa_seo_title/description/sources/faq`، پوشش ۱۰۰٪) می‌آید نه Rank Math (فقط ۶ نوشته متای `rank_math*` دارند) و Rank Math رایگان و Pro هم‌زمان نصب‌اند؛ (۳) گزینهٔ `active_plugins` خالی (`a:0:{}`) است ولی LiteSpeed (۲۰۳ گزینه) و Rank Math نصب و فعال‌اند — باید با `wp plugin list` روشن شود. **هیچ نوشتن زنده، هیچ تغییر هاست/پایگاه‌داده و هیچ شغلی اجرا نشد**؛ شمارنده‌ها دست‌نخورده: `0 / 31` استان، `6 / 100` خوشه، `18 / 239` شاخه.

- **۲۰۲۶-۱۱-۲۷ (۱۴۰۵/۰۹/۰۶ — قطعی دامنهٔ زنده: تشخیص فقط‌خواندنی، بدون هیچ تغییر روی سایت):** مالک گزارش کرد دامنه در هاست به حالت Addon Domain منتقل شده و «ارتباط سایت کاملاً قطع شده» است. سنجش دومسیره انجام شد: `python3 tools/ops/site_health.py` (ابزار تازهٔ همین نشست) و fetcher بیرونی. یافته‌ها: DNS سالم (`A 88.135.68.12`، `www` CNAME همان، NS `dns1..4.mizbanfadns.net`، MX/SPF سالم = ایمیل برقرار)، **پورت ۸۰ صفحهٔ پیش‌فرض cPanel** (`/cgi-sys/defaultwebpage.cgi`) و **پورت ۴۴۳ قطع TLS با EOF و بدون گواهی**؛ `/wp-json/` از بیرون در دسترس نیست. آخرین گواهی ثبت‌شده در crt.sh: Let's Encrypt، ۷ اکتبر ۲۰۲۶ (اعتبار تا ۵ ژانویه ۲۰۲۷) یعنی vhost و SSL تا پیش از تغییر دامنه برقرار بوده. تشخیص: **دامنه روی سرور vhost/Document Root و گواهی ندارد**؛ مشکل لایهٔ هاست/دامنه است، نه وردپرس/مخزن. تحویل: سند `docs/ops/DOMAIN-DOWN-2026-11-27.md` (ریشه‌های محتمل + دستور کار ۸ گامی cPanel با SQL اصلاح `home`/`siteurl` و `.htaccess` اضطراری)، ابزار `tools/ops/site_health.py` + تست آفلاین `tools/ops/test_site_health.py`، ثبت `BUG-20261127-01` در `bugs.md` و `LEARN-20261127-01` در `learnings.md`. **هیچ نوشتن زنده، هیچ تغییر هاست، هیچ کامیت محتوایی و هیچ تغییر شمارنده‌ای رخ نداد**؛ شمارنده‌ها همچنان `0/31` استان، `6/100` خوشه، `18/239` شاخه.

- **۲۰۲۶-۱۱-۲۵ (۱۴۰۵/۰۹/۰۴ — ادغام مخزنی و پیام نشست بعد، به دستور «مرج کن و نشست بعدی رو پیام بده»):** شاخهٔ `arena/37309193-s-a-1` که سه کامیت محلی `c53a745` (همگامسازی حافظه + ممیزی تمپلیت مستر + پیشنویسهای تهران v6)، `f469d0c` (تصحیح «شهر سوم = اصفهان #3» و قفل سه رتبهٔ نخست) و `7abd5cb` (انتقال درخت کامل ۱۰۰ خوشه / ۲۳۹ شاخه به `.memory/wiki/cluster-tree.md` + گارد CI) را بالاتر از پایهٔ `71336b3` داشت، به `origin` پوش و **درخواست ادغام شمارهٔ ۱۷۸** (`https://github.com/sarzaminaryan-arch/S.A.1/pull/178`، پایه `main`) گشوده شد. پیام آغاز نشست بعد در `docs/live-site/NEXT-SESSION-PROMPT-2026-11-25.md` نگاشته و همراه بهروزرسانی پایاننشست `.memory/wiki/{hot,roadmap,log}.md`، `.memory/session/current.md` و `.agent/STATUS.md` به همان PR افزوده شد. ادغام مخزنی مشروط به سبزشدن ۱۰۰٪ چکهای CI است و هیچ نگهبان/قفلی دور زده نشد؛ نتیجه و شناسهٔ کامیت را با `gh pr view 178` و `git log -1 origin/main` بسنج. **هیچ نوشتن زندهای، شغل انتشار، استقرار یا تغییر شمارندهای رخ نداد:** شمارندهها همچنان `0 / 31` استان، `6 / 100` خوشه منتشرشده، `2 / 100` پیشنویس محلی، `18 / 239` شاخه و `18 / 18` تصویر شاخص تهران. پایان عملیات مخزنی تهران / آغاز عملیات بعدی (شهر دوم مشهد «استان ۲» سپس شهر سوم اصفهان «استان ۳») اعلام شد.
- **۲۰۲۶-۱۱-۲۵ (۱۴۰۵/۰۹/۰۴ — ثبت پیشرفت، ممیزی تمپلیت مستر شهرستان، بازنویسی و لینکسازی ۴ لایهٔ استان تهران؛ نشست بسته شد):** شاخهٔ `arena/37309193-s-a-1`. نخست رکوردهای عقبمانده همگام شد: شغل `20261124-tehran-attraction-featured-apply` (`ok: true`, `23:50 UTC` روز قبل) با `photos-import` بیخطا و ۱۸ `featured-photo-set`، ممیزی نهایی `has_featured=32 / suppressed=24 / no_featured=0` یعنی **تصاویر ۱۸ جاذبهٔ خوشهٔ تهران کامل شد** (یادداشت کهنهٔ «هیچ batch اجرا نشد» اصلاح گردید)؛ همچنین ۱۰ پیشنویس محلی جاذبهٔ خراسان رضوی و شغل بدون نتیجهٔ `20261124-razavi-khorasan-cluster-publish` بهعنوان «آمادهٔ شروع، اجرا نشده» ثبت شد. سپس ابزارهای `tools/wp-agent/cluster_ops.py` و `build_pakdasht.py` ساخته شد: **مقالهٔ مادر تازهٔ #60 پاکدشت (`221`, ۱۵۸۹ واژه)** از شواهد ازپیشتأییدشدهٔ مخزن (`county-experiences.php`, `registry/live-articles.json`, `region-facts.php`) بدون پژوهش وب تازه، اصلاح بستهٔ SEO هشت شهرستان (عنوان <۶۰ و توضیح ۱۴۰–۱۵۵ کاراکتر)، افزودن `sa_province_id` به اسلامشهر، گسترش سه صفحهٔ زیر بودجهٔ واژه (شهریار/ورامین/فیروزکوه)، و نرمالسازی لینکهای داخلی طبق §۵ سند مستر (استان ↔ شهرستان، شهرستان ↔ جاذبه، جاذبه ↔ شهرستان، جاذبه ↔ جاذبهٔ هممسیر؛ `_self`، یک لینک به هر مقصد، انکر طبیعی). خروجی `outbox/20261125-tehran-cluster-v6/` = ۲۷ صفحه/۵۶ فایل؛ ممیزی `tools/wp-agent/results/20261125-cluster-template-audit.json` و `docs/live-site/cluster-template-audit-2026-11-25.md`: **پیش از نشست ۲۴ فایل/۳۸ ایراد ← پس از نشست ۲۷ از ۲۷ سالم**؛ `fa_lint` ۰ مسئله و `check_template.py guard` = `8/8`. `topic_clusters_100.json` از حالت «همه `todo`» به `6 done` خوشه + `18 done` شاخه + `2 draft_local` همگام شد؛ `hot.md`, `roadmap.md`, `stack.md`, `session/current.md`, `.agent/{STATUS,ROADMAP}.md` و `docs/live-site/topic-cluster-roadmap.md` بهروز شدند؛ دو تصمیم (تفاوت سند مستر/کد، قفل انتشار) و یک آموزش/باگ در `decisions.md`, `learnings.md`, `bugs.md` ثبت گردید. سند `docs/live-site/HANDOFF-2026-11-25.md` **پایان عملیات تهران (مخزنی) و آغاز عملیات استان ۲ خراسان رضوی** را اعلام کرد. طبق `.agent/RULES.md` (runner fail-closed) **هیچ نوشتن زندهای، job اجراشده یا PR انجام نشد**؛ شمارندهٔ استان همچنان `0 / 31` و خوشهها `6 / 100` است. عبارت پایانی «شهر شوم» در همان نشست بعداً توسط مالک به «شهر سوم = اصفهان» تصحیح شد؛ یادداشت تصحیح در سطر بعد ثبت گردید.
- **۲۰۲۶-۱۱-۲۵ (تصحیح همان نشست — خوانش «شهر سوم» و ترتیب رودمپ):** مالک تصریح کرد «اصفهان شماره 3 بود با 7 شاخه جاذبه… اولی تهران بود و 8 شاخه و دوم مشهد بود 7 شاخه جاذبه». تفسیر اشتباه «شهر شوم ← شوش / خوزستان» از `.memory/wiki/{hot,roadmap,session/current}.md`، `.agent/{STATUS,ROADMAP}.md`، `docs/live-site/HANDOFF-2026-11-25.md` و `docs/live-site/topic-cluster-roadmap.md` حذف شد. ترتیب قفلشده از `tools/wp-agent/topic_clusters_100.json`: **#1 تهران ۸ شاخه (استان ۱ `43`)** ⬅️ **#2 مشهد ۷ شاخه (استان ۲ `50`)** ⬅️ **#3 اصفهان ۷ شاخه (استان ۳ `35`)**؛ استان ۳ = ۶ خوشه / ۱۵ شاخه با هاب `35`. گارد تازهٔ `test_memory_protocol.py::test_first_three_clusters_and_province_order` مانع تکرار این خطا در CI شد. هیچ انتشار زندهای و هیچ تغییر ترتیب ۳۱ استانی رخ نداد؛ اصفهان «شهر سوم / در نوبت» است، نه «عملیات شروعشده».
- **۲۰۲۶-۱۱-۲۵ (پاسخ به «مگه این لیست رو نداری توی حافظه؟» — درخت کامل به `.memory/` منتقل شد):** مالک متن کامل راهبرد «روش دوم / انتشار خوشهای» و فهرست درختی ۱۰۰ شهرستان / ۲۳۹ شاخهٔ جاذبه را بازفرستاد. راستیآزمایی شد که همان لیست از پیش در `tools/wp-agent/topic_clusters_100.json` (`100` خوشه، `239` شاخه، صفرشاخهها `[35,58,60,75,80]`) و `docs/live-site/topic-cluster-roadmap.md` وجود دارد و راهبرد در `DEC-20261124-01` + `.agent/RULES.md` §دامنه مصوب است؛ اشکال این بود که `.memory/` فقط به آن ارجاع میداد. اینک `.memory/wiki/cluster-tree.md` با همان JSON تولید شد (شامل `#1 تهران 8` / `#2 مشهد 7` / `#3 اصفهان 7`، قانون خوشه، Topical Authority و قانون شهرهای بدون شاخه) و `test_memory_protocol.py` وجود ۱۰۰ رتبه، ۲۳۹ عنوان و ۵ تمرکز صفرشاخه را در CI قفل کرد. `hot.md`, `roadmap.md`, `session/current.md`, `.agent/STATUS.md`, `HANDOFF-2026-11-25.md` و `topic-cluster-roadmap.md` به فایل تازه ارجاع دادند. **هیچ ترتیب، وضعیت خوشه یا انتشار زندهای تغییر نکرد.**
- **۲۰۲۶-۱۱-۲۴ (۱۴۰۵/۰۹/۰۳ — ممیزی تصویر شاخص جاذبه‌ها، تحویل فهرست به مالک و تحلیل noindex؛ نشست بسته شد):** شغل فقط‌خواندنی `20261124-attraction-featured-audit` (PR `#174`) تأیید کرد: از ۵۶ جاذبهٔ منتشرشده ۱۴ تا تصویر شاخص دارند، ۲۴ تا توسط مالک مخفی شده و **۱۸ جاذبهٔ خوشهٔ تهران (5468 تا 5519) بدون تصویر شاخص‌اند**؛ فهرست شناسه/نامک/عنوان فارسی + نام انگلیسی هر ۱۸ تا مستقیم به مالک تحویل شد و مالک تصمیم گرفت جست‌وجو/دانلود/جایگذاری تصاویر مجوزدار را خودش انجام دهد (هیچ batch وارداتی نوشته یا اجرا نشد؛ مسیر `tools/photos` + `photos-import` فقط بازبینی شد). سپس تحلیل زندهٔ `index-gate` از `results/20261124-thin-gate-verify.json`: **۱۳۰ noindex = ۳۳ صفحه زیر ۷۰۰ واژه (۱۷ `low_depth` + ۱۶ `no_places`) + ۹۷ صفحهٔ ≥۷۰۰ فقط `no_places`**؛ فهرست شماره‌گذاری‌شدهٔ ۳۳ تایی به مالک داده شد؛ تقاطع با `topic_clusters_100` و `season-priority-1405` نشان داد **هیچ‌کدام از ۳۳ تا پرجسجو نیستند**، اما **۸ شهرستان پرجسجو noindex** (بوشهر، مهران، بم، ماکو، بانه، مریوان، ترکمن، علی‌آباد کتول) همه با متن ≥۷۰۰ و فقط `no_places`‌اند — ارزان‌ترین برد: بوشهر با ثبتِ یک جای دیدنی. تأکید مالک: دستیار از این پس فقط روی متن مقالات تمرکز دارد. همهٔ کارها merge شد و `main` تمیز است (`5e3b5eb`، بدون PR باز).
- **۲۰۲۶-۱۱-۲۴ (۱۴۰۵/۰۹/۰۳ — دروازهٔ ۷۰۰ واژه تا استقرار زنده + ادامهٔ خوشهٔ تهران):** تصمیم قطعی مالک (آستانهٔ ۷۰۰ واژه، `noindex, follow`، بدون 410/301، بدون Disallow، خزش باز) در قالب `2.24.22` پیاده شد (`SA_COUNTY_MIN_INDEX_WORDS` در `inc/helpers.php`، زنجیرهٔ manual←thin_text←no_places←low_depth، تست‌های `tests/test-index-gate.php` با فیکسچرهای 720/695/700)؛ PR `#168` ادغام، ریلیز `sarzaminaryan-child-v2.24.22` منتشر، شغل‌های `20261124-theme-2.24.22-update` (run 45474497639) و `20261124-thin-gate-verify` (run 45476053933) با موفقیت اجرا شد: **۴۸۴ شهر = ۳۵۴ index / ۱۱۳ no_places / ۱۷ low_depth، صفر نقض زیر ۷۰۰، robots و سایت‌مپ راستی‌آزمایی شد**؛ نتیجه در سند طرح §۸ (PR `#170`) ثبت شد (تخمین registry ≈۲۰۴ باطل — آینده از `index-gate` زنده). سپس چرخهٔ خوشهٔ تهران ادامه یافت: شغل `v5` در ping شکست خورد (گذرا، نتیجه ثبت شد)، `v5b` (PR `#171/172`) کش را پاک و ۹ صفحهٔ تغییریافته (استان + تهران + ۵ شهرستان + ۲ جاذبه) را `200/h1=1/index` probe کرد؛ ۶ خوشه از ۸ خوشهٔ تهران و هر ۱۸ شاخه منتشر و به‌روز شد (`.memory/wiki/*` و `.agent/ROADMAP.md` به‌روز؛ شناسه‌های کهنه اصلاح شد). باقی‌مانده: اسلامشهر (219) و پاکدشت (221) سپس نهایی‌سازی استان.
- **۲۰۲۶-۱۱-۲۴ (۱۴۰۵/۰۹/۰۳ — یکپارچه‌سازی کامل سیستم خوشه‌ای، پرامپت‌ها، قالب `v2.24.20` و چرخهٔ اجرای استانی):** در شاخهٔ `arena/948ec92c-s-a-1` تمام ۶ فرمان معماری مالک در سند جامع `docs/live-site/CLUSTER-SYSTEM-MASTER.md` و نسخهٔ `2.24.20` قالب فرزند یکپارچه شد: (۱) ترکیب فرمول صفحه‌آرایی جدید شهرستان با `single-city.php` با اولویت چیدمان جدید (مسیر صفحه + تاریخ به‌روزرسانی ⬅️ `H1` + باکس `TL;DR` + تصویر شاخص واقعی WebP با ابعاد صریح و بدون SVG خام ⬅️ همسایه‌ها و شناسنامه با ردیف تقسیمات کشوری ⬅️ راهنمای جامع و نقشه ⬅️ آب‌وهوای ۴ فصل ⬅️ جاذبه‌ها و گالری مجوزدار)؛ (۲) بازآرایی `single-attraction.php` با قرار دادن «کارت اطلاعات سریع بازدید» بلافاصله زیر تصویر شاخص، ستون متنی `76ch` و کارت‌های هم‌مسیر `sa-stretched-link`؛ (۳) افزودن تبصرهٔ ظریف سرشماری رسمی ۱۳۹۵ (`sa_2026_census_note`) در `single-city.php` و `single-province.php` و کریدیت بسیار ظریف و کوچک طوسی (`#6B7280`, `.sa-license-credit`) زیر تصاویر مجوزدار + پشتیبانی نقشهٔ تعاملی بدون قفل اسکرول موبایل در `city` و `attraction` (`inc/county-map.php`)؛ (۴) افزودن مسیر نگهبان‌دار `sa_agent_publish_draft` (`POST /sa-agent/v1/post/<id>/publish` و `wp_agent.py publish-draft`) برای چرخهٔ «پیش‌نویس خوشه ⬅️ انتشار هم‌زمان خوشه ⬅️ نهایی‌سازی استان»؛ (۵) ثبت ۳ تصمیم ویژه (`#10 کیش` ⬅️ `/city/kish/`, `#30 بوشهر` ⬅️ `/city/bushehr/` `201`, `#41 یاسوج` ⬅️ `/city/boyer-ahmad/` `430`) و صف اجرایی ۳۱ استان در `topic_clusters_100.json` و `topic-cluster-roadmap.md`.
- **۲۰۲۶-۱۱-۲۴ (۱۴۰۵/۰۹/۰۳ — تصویب استراتژی انتشار خوشه‌ای ۱۰۰ شهرستان + الزامی‌شدن ثبت حافظهٔ پایان نشست):** در شاخهٔ `arena/948ec92c-s-a-1` نقشهٔ راه جدید مالک (**Topic Cluster Strategy**: ۱۰۰ شهرستان پرجستجو + ۲۳۹ شاخهٔ جاذبهٔ پرجستجو با لینک‌سازی داخلی دوطرفه و تمرکز ویژه روی ۵ شهر بدون شاخه) در `docs/live-site/topic-cluster-roadmap.md`، `tools/wp-agent/topic_clusters_100.json` و `.memory/wiki/roadmap.md` ثبت شد؛ قانون اجباری ثبت پیشرفت کار در `.memory/` در پایان هر نشست در تمام اسناد ورودی ایجنت (`AGENTS.md`, `.agent/RULES.md`, `CLAUDE.md`, `AGENT_RULES.md`) یکپارچه شد؛ گارد رگرسیون `tools/wp-agent/test_memory_protocol.py` به CI افزوده شد و باگ ایزوله‌نبودن `test_county_run.py` برطرف گردید.
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۳ — همگام‌سازی رویدادهای `PR #137` تا `PR #151`):** انتشار نسخهٔ `2.24.19` قالب فرزند و بازسازی ۱۴ استان پایانی (تکمیل **۳۱ از ۳۱ استان** روی سایت زنده در کار `20261123-06`)؛ آزادسازی نمایش تصاویر شاخص در سراسر سایت به‌جز `/province/` و `/city/` و تأیید سلامت با `featured-audit` (`20261123-09` و `11`)؛ بازسازی و انتشار زندهٔ ۵ شهرستان با قالب `v3` (`اهواز 271`، `خرم‌آباد 514`، `دشت آزادگان 283`، `بندر ماهشهر 278`، `کرخه 593`) و ثبت پیش‌نویس‌های محلی ۱۷ شهرستان خوزستان برای بازبینی در `PR #151`.
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲ — فاز ۱ رفع باگ‌های بوشهر و اصفهان):** در شاخهٔ `arena/a2d1e561-s-a-1` نسخهٔ `2.24.18` قالب فرزند تدوین شد: رفع باگ مرز نیم‌فاصله در `sa_autolink_fragment()` (`inc/internal-links.php`) تا «شهرستان کوهپایه‌ای جم» در بوشهر به `/city/kuhpayeh/` پیوند نخورد، به‌روزرسانی `county_count` اصفهان از `28` به `29` در `data/province-profiles.json` و افزودن `meymeh-vazvan` به `data/region-facts.php`، افزودن تست‌های رگرسیون در `tests/test-internal-links.php` و `tests/test-province-county-links.php` و ایجاد جاب `tools/wp-agent/jobs/20261123-04-theme-22418-zwnj-isfahan-count.json`.
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲):** ادغام PR `#135` در `main` (`bc426f1`) و اجرای موفق جاب تجمیعی `20261123-03-provinces-batch-12-rebuild.json` (`wp-agent` run `45102324636`, کامیت نتیجه `6a66322`, کدهای پشتیبان `5393..5415`) با راستی‌آزمایی زندهٔ همهٔ ۱۲ استان (`?sa_verify=28`).
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲):** ادغام PR `#134` در `main` (`1cd9092`, گیت `45099207145`) و اجرای موفق جاب `20261123-02` بازسازی استان البرز (`wp_id=37`, `backup_id=5391`, اجرای `45099712805`, کامیت نتیجه `6f4a3e3`) همراه راستی‌آزمایی زندهٔ `/province/alborz/?sa_verify=27`؛ سپس در شاخهٔ `arena/a3de905b-s-a-1`، ۱۲ جاب منفرد `03` تا `14` در جاب واحد `20261123-03-provinces-batch-12-rebuild.json` تجمیع شدند تا با یک `wp-agent.yml` هر ۱۲ استان باقی‌مانده منتشر شوند.
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲):** بازسازی کامل ۱۳ استان (`37` البرز، `47` خراسان جنوبی، `41` بوشهر، `257` خوزستان، `259` سمنان، `35` اصفهان، `45` چهارمحال و بختیاری، `265` قزوین، `52` خراسان شمالی، `33` اردبیل، `261` سیستان و بلوچستان، `31` آذربایجان غربی و `412` گلستان) در شاخهٔ `arena/be31ae89-s-a-1` (جاب‌های `20261123-02` تا `20261123-14`): الگوی ۱۰ بخشی یکپارچه، پوشش تراز جمعیتی تمام شهرستان‌های فعلی و تفکیک‌شدهٔ ۱۳۹۷–۱۴۰۳ بر پایهٔ سرشماری ۱۳۹۵، محافظت `.sa-autolink-off` برای نام استان‌های هم‌مرز و شهرستان‌ها، پیوند مستقیم جاذبه‌های زنده، ۵ پرسش پرتکرار و ۷ منبع یکتای `200 OK` برای هر استان؛ پاک‌سازی کامل یادداشت جاب‌ها و عبور تمام ۳۹ فایل خروجی از `fa_lint.py --spacing` و `test_wp_agent_jobs.py`.
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲):** ادغام PR مربوط به نسخهٔ `2.24.17` قالب فرزند (`c75e4e0` روی `main`) و اجرای موفق جاب `20261123-01-theme-22417-card-anchor-text.json` (`wp-agent` run `45095302150`) همراه راستی‌آزمایی زندهٔ `.sa-card-linked` / `.sa-stretched-link`.

- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲):** اصلاح انکر تکست کارت‌های لینک‌دار در نسخهٔ `2.24.17` قالب فرزند (شاخهٔ `arena/d4d14c45-s-a-1`): تبدیل کارت‌های شهرستان در `single-province.php`، کارت‌های شهرستان‌های هم‌استانی در `single-city.php` و کارت‌های استان/تازه‌ترین‌ها در `front-page.php` به `<article class="sa-card-linked">` با `<a class="sa-stretched-link">` صرفاً روی عنوان و پوشش کلیک‌پذیر کل کارت با `::after` در `assets/css/child.css`، افزودن گاردهای بخش ۶ در `tests/test-design-2026.php` و ایجاد جاب `20261123-01-theme-22417-card-anchor-text.json`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۲):** ادغام PR `#132` و اجرای موفق جاب `20261122-21` بازسازی استان کردستان (`wp_id=393`, run `45092748328`, `e278249`) همراه با راستی‌آزمایی زندهٔ `/province/kurdistan/`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۲):** بازسازی صفحهٔ استان کردستان (`393`) با الگوی ۱۰ بخشی لرستان، همدان و زنجان در شاخهٔ `arena/7b589faf-s-a-1`: جایگزینی بخش‌ها و جدول‌های تکراری، پاورقی‌های شکسته و لینک اشتباه اصفهان با ۱۰ بخش استاندارد، نثر سه‌بندی ۱۰ شهرستان (`۱٬۶۰۳٬۰۱۱` نفر سرشماری ۱۳۹۵) با `sa-autolink-off`، محافظت `sa-autolink-off` برای ۴ استان هم‌مرز، ۵ آکاردئون FAQ و ۷ منبع مستقیم `200 OK` (`whc.unesco.org` پرونده‌های `1647` و `6193`، `unesco.ir`، ایرانیکا، CGIE، استانداری کردستان، ویزیت ایران) و جاب `20261122-21-province-kurdistan-rebuild.json`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۲):** ادغام PR `#131` (`30b089b`) و اجرای موفق جاب `20261122-20` بازسازی استان زنجان (`wp_id=54`, `backup_id=5385`, run `45085657888`, `8c00634`) همراه با راستی‌آزمایی زندهٔ `/province/zanjan/`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** بازسازی صفحهٔ استان زنجان (`54`) با الگوی ۱۰ بخشی لرستان و همدان در شاخهٔ `arena/199b4d7d-s-a-1`: جایگزینی ۴۱ تیتر شلوغ، ۴٬۲۲۷ کلمه و ۱۵۲ پاورقی با ۱۰ بخش کوتاه، نثر سه‌بندی ۸ شهرستان (`۱٬۰۵۷٬۴۶۱` نفر سرشماری ۱۳۹۵) با `sa-autolink-off`، حفاظت `sa-autolink-off` برای ۷ استان هم‌مرز، ۵ آکاردئون FAQ و ۷ منبع مستقیم `200 OK` (`whc.unesco.org` پرونده‌های `1188` و `6198`، بریتانیکا، ایرانیکا، CGIE، ویزیت ایران، مهر) و جاب `20261122-20-province-zanjan-rebuild.json`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** ادغام PR `#130` (`d1061d2`) و اجرای موفق جاب `20261122-19` بازسازی استان همدان (`wp_id=628`, `backup_id=5383`, run `45082598383`, `5893c9d`) همراه با راستی‌آزمایی زندهٔ `/province/hamadan/`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** بازسازی صفحهٔ استان همدان (`628`) بر پایهٔ فرمول ۱۰ بخشی لرستان در شاخهٔ `arena/76314a55-s-a-1`: رفع تناقض «۹ شهرستان» به «۱۰ شهرستان» (پس از تفکیک درگزین از رزن در اسفند ۱۳۹۷ و هم‌تراز با `province-profiles.json` و ۱۰ شهرستان منتشرشدهٔ سایت)، تدوین `hamadan-628.html` و `hamadan-628.meta.json` (۰ خطای `fa_lint.py`، نثر ۳بندی شهرستان‌ها با `sa-autolink-off`، محافظت ۶ استان هم‌مرز، پیوندهای راستی‌آزمایی‌شده شامل `/attraction/ali-sadr-cave-hamedan-guide/`، ۵ آکاردئون FAQ و ۷ منبع معتبر مستقیم `200 OK`) و ساخت جاب `20261122-19-province-hamadan-rebuild.json`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** ادغام PR `#129` (`8485e5a`)، انتشار ریلیز `v2.24.16` قالب فرزند و اجرای کامل جاب `20261122-18` لرستان (`782cb91`, `backup_id=5381`) همراه با راستی‌آزمایی زندهٔ `/province/lorestan/` و `/province/kermanshah/` (همه HTTP `200`).
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** اصلاح صفحهٔ استان لرستان (`478`) و انتشار نسخهٔ `2.24.16` قالب فرزند: جایگزینی `remove_attribute('href')` در `sa_2026_relation_content()` با `sa_2026_unwrap_relation_links()`، حذف ۱۲ باکس تکراری شهرستان از بخش ۴ لرستان و جایگزینی با نثر جمعیت‌شناختی سه‌پهنه، حذف لینک‌های استان‌های هم‌مرز از متن با `sa-autolink-off`، حذف برچسب «لینک‌سازی افقی» در `single-province.php`، کوتاه‌سازی ۱۰ تیتر بخش و افزودن استایل `body.sa-2026` در `child.css` (خط زیرین خوانای فارسی با `text-underline-offset: 6px` و تیترهای تک‌خطی سبز روشن `#E7F5EC`)؛ همهٔ گاردهای آفلاین و `build-gates` (`45078857776`) سبز شد.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** ایجاد ساختار حافظهٔ پایدار `.memory/` (`wiki/` و `session/current.md`) و تکمیل `AGENTS.md` با پروتکل شروع/پایان نشست، قانون ضد تکرار، الگوی باگ/آموزش، و الزامات فنی RTL/CWV/SEO؛ ثبت وضعیت پشتهٔ فعلی `sarzaminaryan-child` `2.24.15` در `stack.md`، الگوها/تصمیم‌ها/باگ‌ها/آموزش‌های مستند مخزن، و جستجوی هدفمند گیت‌هاب همراه ثبت ۵ مرجع کلیدی (`benchmarkstudios/barebones`, `gregsullivan/_tw`, `rastikerdar/vazirmatn`, `carlosuhart/seo-audit-skills`, `flyntwp/flynt`) در `github-refs.md`.
- **۲۰۲۶-۱۲-۰۶ (نشست چهارم — موج `w23` ساخته شد؛ ۲۷۵/۴۸۳):** در شاخهٔ `arena/fd9d9d79-s-a-1` بیست شهرستان `rask`…`siahkal` (ردیف‌های ۲۵۶–۲۷۵) ساخته و از هر چهار نگهبان آفلاین گذشتند (فیلتر ۲۰/۲۰ PASS، قالب ۲۰/۲۰، `fa_lint` ۰ ایراد، `prose_guard` ۲۰/۲۰؛ واژه‌ها ۱۳۹۱–۱۷۷۸). **دستاورد اصلی:** سنجهٔ تکرار ۸واژه‌ای بین‌صفحه‌ای از ۶۱۸ جمله در ۲۱۱ خوشه به صفر رسید و هیچ جفتی بالای ۴ نیست — با چهار پاس ابزار یکتاسازی (`w23_uniq.py` + `w23u_a/b/c/d.py`، حدود ۶۰۰ بازنویسی، هر کدام با `MISS`-sweep) و یکتاسازی آیتم‌های `people_list/economy_list/stay_list/food_list` که در بدنه رندر می‌شوند و شینگل می‌سازند. چهار درس تازه در `docs/live-site/RUNBOOK-w23-plus-2026-12-06.md` بخش ۱۷ ثبت شد: بازنویسی در سطح پاراگراف نه جمله؛ کوتیشن درون JSON با بک‌اسلش سه‌گانه؛ الگوی «در <شهر>،» سقف ۸٪ `prose_guard` را می‌شکند؛ کف واژه‌ها با بازنویسی افت می‌کند. ابزار تازه `tools/wp-agent/replace_src/wave_overlap.py` ساخته شد. پروندهٔ انتشار `tools/wp-agent/jobs/20261206-w23-publish.json` آماده است. `county-waves.json` به `w23.status=delivered` / `delivered=275` / مانده `208` رسید. هنوز هیچ نوشتن زنده‌ای اجرا نشده است.
- **۲۰۲۶-۱۲-۰۶ (نشست چهارم — انتشار زندهٔ `w23`؛ ۲۷۵/۴۸۳):** PR #376 (`3bde7df`) → `Build gates` روی `main` (`47654115168`) → اجرای `47654628523` کار `20261206-w23-publish.json`: ۲۰/۲۰ `status: publish` (راسک `1327` … سیاهکل `468`)، پشتیبان‌های `7400`–`7438`. **خطای واقعی:** در پروندهٔ انتشار گام‌های `cache-purge` و `probe` جا افتاده بود؛ افزودنشان (PR #377) بی‌اثر ماند چون `wp_agent.py` با `Result already exists; do not rerun the job` هر اجرای دوبارهٔ همان نام کار را رد می‌کند — پس کار جداگانهٔ `20261206-w23-verify.json` (PR #378) ساخته شد و در اجرای `47657136883` `cache-purge` ۲۰ شناسه + `probe` ۲۰/۲۰ `200` با `index, follow` و `h1=1` را تأیید کرد. ریلیز `county-wave-w23` با ۲۲ دارایی منتشر شد. شمار زنده **۲۷۵/۴۸۳**، مانده **۲۰۸**.
- **۲۰۲۶-۱۲-۰۶ (نشست چهارم، ادامه — ساخت و انتشار زندهٔ `w24`؛ ۲۹۵/۴۸۳):** بیست شهرستان تنکابن (`531`) تا شبستر (`113`)، ردیف‌های ۲۷۶–۲۹۵، از صفر ساخته شدند (`replace_src/w24_a.py` … `w24_h.py` + پرکردن‌های `w24_fill1..8.py`). هر چهار نگهبان آفلاین سبز: فیلتر ۲۰/۲۰ PASS، `check_template` ۲۰/۲۰، `fa_lint` ۰ ایراد، واژه‌ها ۱٬۳۷۶–۱٬۶۷۶. **کار اصلی این موج رسیدن به هم‌پوشانی صفر بود:** سنجهٔ `wave_overlap.py w24` در آغاز ۸۸ جفت بالای ۴ نشان می‌داد؛ سه لایه بازنویسی لازم شد — (۱) ابزار تازهٔ `replace_src/w24_unique.py` با دیکشنری `NEW{(slug, section, index)}` روی ۱۰۵ خط، (۲) بازنویسی متن‌هایی که سنجه نمی‌بیند (`modern`, `meta.sa_faq`, `meta.sa_cty_climate/language`) با پیمایش بازگشتی JSON، (۳) صیقل جمله‌های کوتاه `stay/people/food/economy` و چهار الگوی چرخشی برای جملهٔ جمعیت در `intro[1]` با حفظ پیوند استان. نتیجه: **۰ جفت بالای ۴**. انتشار: PR #382 (`0eeafb6`) → `Build gates` روی `main` (`47666320589`) → اجرای `47667260244` کار `20261206-w24-publish.json` (۲۳ گام): ۲۰/۲۰ `status: publish`، پشتیبان‌ها `7440`–`7478`، `cache-purge` ۲۰ شناسه، `probe` ۲۰/۲۰ `200`. کار جداگانهٔ `20261206-w24-verify.json` (PR #383 → `eaa24ed`، اجرای `47668883516`) همان ۲۰/۲۰ `200` را با `index, follow` و `h1=1` تأیید کرد. **دو درس عملیاتی تازه:** ورودی `job` در `wp-agent.yml` باید مسیر کامل `tools/wp-agent/jobs/<name>.json` باشد (اجرای `47666913036` با نام کوتاه رد شد)؛ و گام «Verify build gates» تا سبز شدن `build-gates.yml` روی SHA **مرج** انتشار را قفل می‌کند (اجراهای `47666339714` و `47668238735`). `county-waves.json` به `w24.status=delivered`، `delivered=295`، `remaining=188` رسید.
- **۲۰۲۶-۱۲-۱۲ (شب — نوبت ۲ درون‌ریزی شهرستان‌ها):** ۶ شهرستان گروه B (گتوند/رامشیر/اندیکا/هویزه/هندیجان/آغاجاری) با موتور `build_batch2.py`+`batch2_data.py` وصله و بسته‌بندی شدند؛ همه سبز (۱٬۰۲۲–۱٬۰۷۳ واژه)، کنترل شنگل ۵تایی بدنه بین ۲۲ مقاله (جدید+منتشره) به صفر رسید (۴ دور FINAL_FIX). `batch2-counties.zip` در پوشهٔ import-ready بارگذاری شد (`16yq4GO0lkckAEHyGQ4g2fPHmBIeOFALg`) — طبق قانون مالک فقط زیپ ترکیبی ارسال شد.
- ۲۰۲۶-۱۲-۱۲ — نوبت ۳ (۱۲ شهرستان بازسازی ساختاری نیمهٔ اول) ساخته و تحویل شد: همه سبز (۱٬۲۷۱–۱٬۴۲۷ واژه)، شنگل ۵تایی ۰/۰ در همهٔ جهات، `batch3-counties.zip` → `1dHScCTSSrRBpnDN8jPgZ4qvSjLWd2ryi`. ابزار: batch3_data.py/batch3_fix.py/build_batch3.py.
- ۲۰۲۶-۱۲-۱۲ (شب-۴) — نوبت‌های ۴ و ۵ و ۶ پیش‌تر تحویل شدند (batch4=`1vXyqFWdyUBgYBlzQTuFvNg6CpLMBPWkM`، batch5=`11mEjy80HsLn82p9tddMzQsTvAoBDn0n5`، batch6=`1X113w5FjAk_0TbgxE8k9_UZqPIjJeGfk`). نوبت ۷ (۱۴ شهر: rostam…sarvestan) هم ساخته و تحویل شد: همه سبز (BAD: 0؛ ۱٬۰۰۲–۱٬۰۱۴ واژه)، شنگل ۶تایی ۰/۰ (B7×corpus و B7×B7؛ حذف h2/h3 قالبی) در ۴ دور replace هدفمند، `batch7-counties.zip` → `1SMU9t_ErNIk00WJAX4chtphMgzOz6qvD` + ۱۴ زیپ تکی در پوشهٔ import-ready. ابزار: batch7_data*.py/batch7_extra.py/build_batch7.py/run_shingle7.py. بعدی: نوبت ۸ (۱۱ شهر: khoshab…pasargad).
- ۲۰۲۶-۱۲-۱۲ (پایان نشست) — به دستور مالک، «برگهٔ روش مو به موی نوبت ۸» نوشته شد: `docs/live-site/county-import-runbook-batch8.md` (گام ۱–۱۲ عین مسیر نوبت ۷ + جدول REG_POP آمادهٔ ۱۱ شهر + جدول دام‌های اثبات‌شده)؛ در SOP (`county-import-sop-remaining-101.md` تیک نوبت ۷ + اشاره‌گر نوبت ۸)، `SESSION-STATE.md` §۰ و `hot.md` گره خورد. نشست بعد نوبت ۸ (khoshab…pasargad) را مو به مو اجرا می‌کند.

- **نوبت ۸ تحویل شد (۲۰۲۶-۱۲-۱۳)** — ۱۱ شهرستان، [batch8-counties.zip](https://drive.google.com/file/d/1fOwbcQ_nn0_WiS7gZ5LndZVdCHE2cQip/view) و ۱۱ زیپ تکی در import-ready. آزمون PHP: ۱۱/۱۱؛ شنگل و امضای مشترک با نوبت‌های ۱–۷ و درون ۸: صفر. انتشار انجام نشد. بعدی: نوبت ۹؛ §۶.۹ سند تحویل.

### ۲۰۲۶-۱۲-۱۳ — فرزند GeneratePress ۲.۴۶.۳
[درس‌ها و وضعیت V01–V39](../../docs/live-site/gp-2.46.3.md) · [بستهٔ مستقل و قرارداد ZIP](../../tools/gp-release/README.md). کد و آزمون محلی با نصب روی دامنه یکی نیست؛ پس از تأیید سایت سراغ جاذبه‌ها بروید.

- ۲۰۲۶-۱۲-۲۳ — بچ ۵ ورزش (مازندران/کرمان/یزد): ۹ فایل عمیق در `content-catalog/sports/provinces/`؛ بیلدر +۳ باشگاه (شهرداری نوشهر، دریا آرین بابل، پرواز سیمرغ؛ id ۱۰۹–۱۱۱)، ۱۳ بذر ورزشی جدید، کاندیداها ۱۸→۱۶؛ اصلاح ردیف‌های پایه: شموشک نوشهر (احیا با امتیاز شهرداری نوشهر) و شهید قندی یزد (`league-2`)؛ کیانوش رستمی کرمانشاهی است نه کرمانی؛ اتحاد معین یزد (لیگ ۴) و مس نوین کرمان (تأییدنشده) ثبت نشدند. بازتولید + محافظ سبز: ۱۱۱ باشگاه، ۵۹۸ ردیف، ۹۵ شهرستان، ۱۶ کاندیدا. راهنمای Docs به‌روزرسانی شد. انتشار در سایت انجام نشد.

- ۲۰۲۶-۱۲-۲۳ — رفع ابهام نام‌ها + بچ ۶ ورزش (لرستان/بوشهر/قزوین): داریوش یزدانی (شیراز، فوتبالیست استقلال/لژیونر) به متولدین فارس اضافه شد؛ حسن یزدانی چراتی (جویبار، کشتی) و امامعلی حبیبی گودرزی با نام کامل؛ چهار غیرفوتبالی (حبیبی، موحد، سلیمی، رضایی) از متولدین فوتبال مازندران حذف شدند؛ تولد هانیه رستمیان (تهران/ساری) با تذکر ثبت شد. ۹ فایل عمیق جدید؛ بیلدر +۲ باشگاه (ملوان بوشهر، فجر قزوین؛ id ۱۱۲–۱۱۳) +۷ بذر؛ کاندیداها ۱۶→۱۴؛ محافظ سبز: ۱۱۳ باشگاه، ۶۰۷ ردیف، ۹۵ شهرستان، ۱۴ کاندیدا. راهنمای Docs به‌روزرسانی شد. انتشار در سایت انجام نشد.

- ۲۰۲۶-۱۲-۲۳ — بچ ۷ ورزش (اردبیل/همدان/آذربایجان غربی): ۹ فایل عمیق جدید در `content-catalog/sports/provinces/` (اردبیل ۲/۱/۸، همدان ۲/۲/۵، آذربایجان غربی ۱/۰/۱)؛ بیلدر +۱ باشگاه (پادیاب خلخال؛ id ۱۱۴)، +۱۴ بذر ورزشی، واژهٔ «ووشو» (۳۷ رشته)؛ کاندیداها ۱۴→۱۳؛ پادیاب خلخال با اختلاف واگذاری به پرسپولیس (در مهر ۱۴۰۵) و آرارات ارومیه همچنان کاندیدا. جمال میرزایی با `needs-check` (شهر دقیق تولد صریح نیست). بازتولید + محافظ سبز: ۱۱۴ باشگاه، ۶۱۸ ردیف، ۹۹ شهرستان، ۱۳ کاندیدا. راهنمای Docs به‌روزرسانی شد. انتشار در سایت انجام نشد.

- ۲۰۲۶-۱۲-۲۳ — بچ ۸ ورزش (پنج‌استانی: کردستان/چهارمحال و بختیاری/سمنان/خراسان جنوبی/زنجان): ۱۵ فایل عمیق جدید در `content-catalog/sports/provinces/`؛ بیلدر +۲ باشگاه (بام شهرکرد و هف سمنان؛ id ۱۱۵–۱۱۶)، +۱۱ بذر ورزشی، واژهٔ «کیک‌بوکسینگ» (۳۸ رشته)؛ آبیدر سنندج (قهرمان لیگ برتر استان) فقط در فایل عمیق، نه ADDITIONS؛ فایل‌های فوتبال کردستان/خراسان جنوبی و متولدین چهارمحال/سمنان سربرگ‌خالی یا استانی‌اند. بازتولید + محافظ سبز: ۱۱۶ باشگاه، ۶۲۸ ردیف، ۱۰۲ شهرستان، ۱۳ کاندیدا. راهنمای Docs به‌روزرسانی شد. انتشار در سایت انجام نشد.

- ۲۰۲۶-۱۲-۲۳ — بچ پایانی ورزش (نه‌استانی: قم/مرکزی/ایلام/گلستان/هرمزگان/کرمانشاه/کهگیلویه و بویراحمد/سیستان و بلوچستان/خراسان شمالی): ۲۷ فایل عمیق جدید؛ بیلدر +۱ باشگاه (دنا یاسوج؛ id ۱۱۷) +۲۱ بذر ورزشی؛ دنا از کاندیداها ارتقا یافت (۱۳→۱۲). بازتولید + محافظ سبز: ۱۱۷ باشگاه، ۶۴۳ ردیف شهرستان-ورزش، ۱۰۸ شهرستان با ادعا، ۱۲ کاندیدا. مهدی طارمی به متولدین بوشهر افزوده شد؛ کاوه رضایی و شهاب کرمی `needs-check`. راهنمای Docs به‌روزرسانی شد. انتشار در سایت انجام نشد. گام بعدی: بازبینی راستی‌آزمایی کامل و فهرست نهایی.

- ۲۰۲۶-۱۲-۲۳ — بازبینی راستی‌آزمایی کامل کاتالوگ ورزش و فهرست نهایی (`docs/new-goals/sports-final-list.md`): رفع ۵ اسلاگ نامعتبر، حذف تکراری صباباتری از تهران، افزودن کوثر لرستان و داماش لرستان، یکدست‌سازی طرح ۸ فایل ورزشی قدیمی، ارتقای ۱۳ ردیف needs-check به تأییدشده با منابع قوی‌تر. محافظ سبز: ۱۱۷ باشگاه، ۶۴۱ ردیف، ۱۱۰ شهرستان، ۱۲ کاندیدا. انتشار در سایت انجام نشد.

## ۲۰۲۶-۱۲-۲۵ (بعدازظهر) | **PR #543 ادغام شد؛ زنده 2.55.2 تأیید شد؛ 2.55.3 با باکس افتخارات ورزشی ساخته شد**

- **ادغام:** PR #543 (فهرست نهایی ورزش + ریلیز 2.55.2) با دستور مالک merge شد. اسکرین‌شات مالک: قالب فرزند **نگارش 2.55.2 فعال** است — دلتای 2.54.1→2.55.2 نصب شده و GA4 + دادهٔ ورزش روی سایت است (چک G-VVY5879ZFG در سورس هنوز از مالک پرسیده نشده/بی‌جواب).
- **پاسخ به مالک:** برگه‌های ورزش پیش‌نویس‌اند (برگه‌ها ← پیش‌نویس ← «ورزش ایران — باشگاه‌ها و ورزشکاران استان‌ها» + ۳۱ استان؛ پیش‌نمایش ممکن است) — «دسته ورزش» در منوی اصلی هنوز اضافه نشده چون انتشار منوط به تأیید صریح مالک است؛ آیتم منو با همان جاب انتشار اضافه می‌شود.
- **درخواست تازهٔ مالک (پیاده شد):** (۱) هر تیم/ورزشکار به شهر خودش لینک شود؛ (۲) باکس «افتخارات ورزشی» در صفحات شهرستان. در 2.55.3 هر دو: `sa_sports_county_url` (فقط صفحهٔ منتشرشده، وگرنه متن ساده — هرگز 404)، لینک «شهرستان …» در کارت‌های باشگاه/فوتبالیست/ورزشکار، و باکس در `single-city.php` (تیم‌ها و ورزشکاران + متولدین + باشگاه‌ها؛ لینک بخش ورزش فقط پس از انتشار استان).
- **دادهٔ تازه:** `tools/build_sports_theme_data.py` اکنون `data/sports-counties.php` هم می‌سازد — نقشهٔ **۱۰۸ شهرستان** (فقط verified=yes؛ فیلتر verified برای باشگاه‌ها هم اضافه شد — دفاعی، امروز ۰ ردیف غیرتأیید). شمار باشگاه‌ها همان ۱۲۶.
- **تست‌ها:** ۸ چک تازه در test-sports-hub.php (جمعاً ۲۵ سبز) + analytics + seo-coord سبز. مینیفای CSS هم‌گام.
- **تحویل 2.55.3:** ZIP کامل `8d5ba965bdaea46f9df6a14ce11b6bc6b78e142bafb34bab61ab712cffbb2221` (درایو `1AYWtC6TaT0sOQu-qBq_vf4w4FN4WG06a`)؛ **دلتای نصبی 2.55.2→2.55.3** (۹ فایل، ۳۹۷٬۳۸۴ بایت) `ce4da0d84d2e5c6e10aa56c958e9cadfdef98f92dcef448939b850446f6778e1` درایو `1VSRVkYBLECE5KKKlwU4-b6dWwJXcoViM` — مالک از پیشخوان نصب می‌کند.
- **انتظار پس از نصب 2.55.3:** باکس افتخارات روی صفحات شهرستان‌های دارای داده ظاهر می‌شود (بدون لینک به بخش ورزش تا زمان تأیید انتشار) — این تغییر روی صفحات منتشرشدهٔ فعلی است و خودش «انتشار ورزش» نیست.

## ۲۰۲۶-۱۲-۲۵ (شب) | **مالک: برگه‌های ورزش وارد سایت شدند؛ فرمان افزودن لینک ورزش به فهرست‌ها (فوتر + همبرگری)**

- **تأیید مالک:** «بله وارد شدند مرسی، لینکشو توی فهرست‌ها جاده، هم فوتر هم همبرگری» — برگه‌های ورزش روی سایت زنده شدند (مالک خودش منتشر کرده؛ جاب 20261223-02 دیگر اجرا نمی‌شود). ممنوعیت انتشار ورزش عملاً با اقدام مالک برطرف شد.
- **پیاده‌سازی فرمان فهرست‌ها:** فرمان تازهٔ رانر `nav-menu` در tools/wp-agent/wp_agent.py — از REST هستهٔ وردپرس (`/wp-json/wp/v2/menus` + `/wp/v2/menu-items`) با همان اعتبارنامهٔ اپ‌پسورد؛ بدون تغییر قالب (دلتای تازه لازم نیست). امنیت‌ها: فقط لینک به برگهٔ منتشرشده (`--verify-page-slug`)، بدون تکرارِ لینک موجود (idempotent)، بایگانی وضعیت فهرست سمت رانر پیش از تغییر، رجوع خودکار از شکل title.raw به رشتهٔ ساده در خطای 400. جاب `20261225-01-sports-menu.json`: ping → content-probe /sports/ → nav-menu primary (همبرگری) → nav-menu footer (فوتر) → content-probe صفحهٔ اصلی با نشانگر «sarzaminaryan.ir/sports/».
- **گارد:** +۱ بلوک تست در test_wp_agent_jobs.py (رد پیش‌نویس، idempotency، fallback عنوان، نگاشت step). همهٔ تست‌های آفلاین سبز.
- **جریان اجرا:** PR #545 → ادغام در main → `gh workflow run wp-agent.yml -f job=tools/wp-agent/jobs/20261225-01-sports-menu.json -f live_write_ack=owner-explicit-approval` (دستور مالک، سیاست owner-explicit-approval). فایل نتیجه در results/ ثبت می‌شود.
- **باز تا تأیید:** چک GA4 (grep «G-VVY5879ZFG» در سورس پس از پاک‌سازی کش) هنوز بی‌جواب از مالک.

## ۲۰۲۶-۱۲-۲۵ (شب ۲) | **برگه‌های ورزش ساخته/منتشر شدند و لینک منو اضافه شد؛ 2.55.4 برای لینک فهرست‌های واقعی قالب**

- **دستور مالک:** «بله وارد شدند مرسی، لینکشو توی فهرست‌ها جاده، هم فوتر هم همبرگری». جریان اجرا: PRهای 544→549→550 ادغام شدند.
- **کشف‌های زنجیره:** (۱) قالب زنده = 2.55.3 (مالک دلتا را نصب کرده). (۲) `/sports/` 404 بود → گارد nav-menu درست رد کرد؛ بازرسی فقط‌خواندنی (جاب 03) ثابت کرد برگه‌های ورزش اصلاً وجود ندارند — `sa_sports_repair` هرگز اجرا نشده بود (دلیل دقیقش هنوز نامشخص؛ احتمال: گیت نسخه). (۳) منوهای وردپرسی اصلاً رندر نمی‌شوند — ناوبری سایت کدنویسی‌شده است (نوار دسکتاپ ۵ آیتمی + همبرگری `sa_2026_mobile_nav_groups` + فوتر `sa_2026_footer_explore`).
- **جاب 20261225-04 (سبز):** ۳۲ برگه ورزش دقیقاً مطابق `sa_sports_repair` ساخته و منتشر شد؛ /sports/ → 200. آیتم منو به منوهای وردپرسی هم اضافه شد (unused؛ بی‌ضرر). جاب 05: کش پاک شد؛ صفحهٔ اصلی بدون نشانگر منو → علت: فهرست‌های واقعی قالب.
- **ریلیز 2.55.4 (برای لینک فهرست‌های واقعی):** `sa_topic_hub_url` — آیتم همبرگری ورزش وقتی هاب منتشر است ظاهر می‌شود (حتی بدون مقالهٔ دسته)؛ فوتر «ورزش و فوتبال» شرطی؛ `sa_sports_repair` برگه‌های استانی بی‌والد را به فرزندی هاب می‌گیرد (برگه‌های جاب 04 در سطح بالا ساخته شدند — /sports/tehran/ فعلاً 301 می‌دهد تا repair آنها را فرزندی کند) + اجرای یک‌بارهٔ تضمینی `sa_sports_repair_done_2554`. نوار دسکتاپ پنج‌آیتمی می‌ماند (طراحی خود مالک v2.54.0).
- **تحویل 2.55.4:** دلتای نصبی 2.55.3→2.55.4 (۶ فایل، ۲۴۷٬۴۹۹ بایت) SHA `18a4007beff389dbe6274f06650dfdc8ce8247eeb4e1209ee167f801ac78ce56` درایو `1aSqIjanFwMLiZH46plawf0iAwidoLxYG`. گارد تازه در test-sports-hub (۳ چک استاتیک)؛ همهٔ تست‌ها سبز.
- **پس از نصب 2.55.4 توسط مالک:** repair خودکار اجرا می‌شود (اتصال والد) → جاب وریفای نهایی (پروب /province/ نشانگر همبرگری + صفحهٔ اصلی نشانگر فوتر + /sports/tehran/ → 200). آیتم‌های وردپرسی اضافه‌شده به منوهای «اصلی/پابرگ» بی‌اثرند — بعداً می‌توان در پیشخوان حذفشان کرد.
- **باز:** چک GA4 هنوز بی‌جواب از مالک.


## ۲۰۲۶-۱۲-۲۵ (ادامهٔ شب ۲) | **برگهٔ «ورزش ایران» کامل شد: رتبه‌بندی استانی + سئوی اختصاصی + لینک دسکتاپ — ریلیز 2.55.5**

- **فرمان مالک:** برگهٔ مستقل «ورزش ایران» در /sports/ با استانداردهای گوگل، دسته‌بندی استانی تیم‌ها، رتبه‌بندی ورزشی استان‌ها و لینک در فهرست‌های واقعی؛ مالک گزارش کرد روی سایت فقط باکس افتخارات شهرستان‌ها به‌روز شده و برگه/لینک ورزش دیده نمی‌شود.
- **علت روشن:** سایت زنده هنوز روی **2.55.3** است (ping جاب 06، امروز ۰۰:۰۹ UTC) — ریلیز 2.55.4 هرگز نصب نشد. پس 2.55.5 دلتای مستقیم از 2.55.3 دارد و 2.55.4 را دور می‌زند.
- **پیاده‌سازی 2.55.5:** (۱) جدول «رتبه‌بندی ورزشی استان‌ها» در هاب (امتیاز شفاف: لیگ برتر ۱۰/آزادگان ۶/دسته‌دو ۳/دسته‌سه ۲/سایر ۱ + متولد استان ۲ + ورزشکار جهانی ۴؛ فقط verified). (۲) `sa_sports_province_url()` برگه‌های بی‌والد منتشرشدهٔ جاب 04 (`/<slug>/`) را هم لینک واقعی می‌کند؛ باکس شهرستان هم وصل می‌شود. (۳) سئوی اختصاصی هاب/استان در `inc/seo.php` + اسکیمای CollectionPage+ItemList/WebPage در `inc/schema.php` + بذر متای دروازهٔ انتشار فقط وقتی خالی (`sa_sports_seed_seo_meta` در repair + گیت یک‌بارهٔ `sa_sports_repair_done_2555`). (۴) آیتم شرطی «ورزش ایران» در نوار دسکتاپ (ششم، بعد از گنجینه) — قفل قدیمی تست به‌روز شد؛ فوتر dedupe شد (یک لینک).
- **تست‌ها:** بخش ۸ تازه در test-sports-hub.php؛ test-rankings-hub، test-seo-coord-archive-fixes، test-design-2026، test-nav-accordion، test-seo-single-source — همه سبز (php-wasm محلی).
- **تحویل 2.55.5:** ZIP کامل (۲۸٬۸۳۶٬۷۴۰ بایت) SHA `5372c9c5882cb474b294b5b285d93d4ed8379254dc301a1ab227c9989eec8f4b`؛ دلتای نصبی **2.55.3→2.55.5** (۱۱ فایل، ۳۸۱٬۱۹۷ بایت) SHA `8c67a08f6eb9b9921a6db9e0271c14577dbed2c272696e42328e536c0f9656b4`؛ دلتای پشتیبان 2.55.4→2.55.5 (۱۰ فایل، ۳۷۷٬۷۴۰ بایت) SHA `b588de31a48b248cd0703d9ca97a98a83d9317ce8a83f597eede2b8e7ed3d786`. آپلود درایو پس از merge.
- **جاب 07** (`20261225-07-sports-2555-recon.json`، فقط‌خواندنی) پس از merge از main اجرا می‌شود: ping نسخهٔ زنده + پروب /sports/ (نشانگر رتبه‌بندی) + /sports/tehran/ + صفحهٔ اصلی (نشانگر «ورزش ایران»). پس از نصب مالک: جاب وریفای دوم (همین نشانگرها باید حاضر شوند + /sports/tehran/ ‏200).
- **باز:** چک GA4 هنوز بی‌جواب از مالک.


- **تحویل درایو 2.55.5:** دلتای 2.55.3→2.55.5 درایو `10myipGL0sjbIVXnjPul7GexcRrC8yHLb`؛ پشتیبان 2.55.4→2.55.5 درایو `1iezQcKihEdj5IFuNuDwNF08fmavDGWfR`؛ ZIP کامل درایو `1UGC6WyRj_jz1jQ_l6r4HOR2usyy_db0P` (همگی پوشهٔ `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`).
- **نتیجهٔ جاب 07 (recon پیش‌از‌نصب، سبز):** زنده 2.55.3 تأیید شد؛ /sports/ ‏200 با گرید و بدون رتبه‌بندی؛ /sports/tehran/ ‏301؛ صفحهٔ اصلی بدون «ورزش ایران» — دقیقاً حالت پیش‌از‌نصب. **گام بعد:** مالک دلتای 2.55.3→2.55.5 را نصب می‌کند؛ سپس جاب 08 (`20261225-08-sports-2555-verify.json`) از main اجرا می‌شود (ping ‏2.55.5 + حضور رتبه‌بندی و لینک دسکتاپ + /sports/tehran/ ‏200).

## ۲۰۲۶-۱۲-۲۵ (ادامه) | **2.55.5 روی زنده تأیید شد (جاب 08)؛ کارت‌های رتبه‌بندی + هدر/جستجو/فیلتر هاب — 2.55.6**

- **وریفای جاب 08 (سبز):** قالب زنده 2.55.5؛ /sports/ ‏200 با رتبه‌بندی و لینک دسکتاپ «ورزش ایران»؛ اما **/sports/tehran/ هنوز 301** — فرزندی‌شدن برگه‌های یتیم جاب 04 انجام نشده (علت دقیق با جاب 09 تشخیصی پس از merge مشخص می‌شود).
- **فرمان مالک (با اسکرین‌شات موبایل):** جدول رتبه‌بندی در موبایل بد رندر می‌شود؛ هر استان در کادر جدا، دسکتاپ سه‌ستونه/موبایل یک‌ستونه، همهٔ آمار با عنوان بالای مقدار و به ترتیب فعلی، فقط امتیاز زرد کهربایی؛ عناوین و کلمات مهم بولد؛ برای ورزش مثل بقیهٔ سربرگ‌ها: بخش هدر بالا + فیلتر و جستجوی سریع اول صفحه (مثل استان‌ها/شهرستان‌ها).
- **پیاده‌سازی 2.55.6:** جدول ← کارت استان (گرید ۳/۲/۱ ستونه، امتیاز `#b45309`)؛ قالب تازهٔ `page-sports.php` با هدر گرادیانی + جستجوی سریع (`data-sa-hub-search`) + شمارندهٔ زنده؛ پیل‌های فیلتر لیگ (premier/azadegan/league2/lower) و کلیدواژهٔ استان+شهرستان‌ها روی کارت‌ها؛ sa-2026.js توکن‌محور شد (سازگار با مقادیر تک‌توکنی قبلی)؛ تعمیر فرزندی‌شدن سخت‌گیرانه (همهٔ هم‌اسلاگ‌ها، فرزندیِ یتیم منتشرشده، سطل‌کردن پیش‌نویس رقیب، گیت `sa_sports_repair_done_2556`).
- **تحویل 2.55.6:** دلتای نصبی **2.55.5→2.55.6** (۹ فایل، ۳۵۰٬۱۹۶ بایت) SHA `f11571f4dd554d97d6c68c14d4ea9536435f16c0d553640ba0b738c15aff3846`؛ ZIP کامل SHA `0ee8513927789f0eaac9ef2cb362d2a0af3d250d889e1e16e1aaac89a989749c`. آپلود درایو پس از merge.
- **جاب 09** تشخیصی فرزندی‌شدن (فقط‌خواندنی) پس از merge از main اجرا می‌شود.
- **باز:** چک GA4 هنوز بی‌جواب از مالک.


- **نتیجهٔ جاب 09 (تشخیص فرزندی‌شدن، سبز):** برگهٔ تهران (id 8358) منتشره و هنوز یتیم است — /tehran/ ‏200 ولی /sports/tehran/ ‏301. تعمیر سخت‌گیرانهٔ 2.55.6 (جستجوی هم‌اسلاگ با get_posts) هنگام نصب اجرا می‌شود و همهٔ ۳۱ برگه را فرزندی هاب می‌کند.
- **تحویل درایو 2.55.6:** دلتا درایو `1r-syw8X5wKJ-amH8gil44HcAJSJ-U1Vw`؛ ZIP کامل درایو `1XbCE-AWo1OBEdsA2uKFIsV_28JoMRaCD`.
- **یادداشت گارد:** تست test-rankings.php برش activation بین sa_rankings_repair و sa_create_default_menu را برای نبودن رشتهٔ 'publish' می‌گردد — رشتهٔ وضعیت در کمکی `sa_sports_post_is_published` (sports-hub.php) متمرکز شد.

## ۲۰۲۶-۱۲-۲۵ (ادامه) | **تحلیل دو اکسپورت سرچ کنسول مالک: Breadcrumbs و Subscribed Content هر دو سبز**

- مالک در پوشهٔ درایو «سرچ کنسول» دو اکسپورت + دو اسکرین‌شات گذاشت و پرسید چرا تأیید شدند و فرقشان با بقیه چیست. سند: `docs/live-site/gsc-enhancements-2026-12-25.md`.
- **Breadcrumbs:** قالب همه‌جا BreadcrumbList یکدست صادر می‌کند؛ Invalid همیشه صفر، Valid از ۸ اکتبر (۱) تا ۲۳ دسامبر (۱۲۷) — رشد خزش صفحات. هر دو فایل ایراد خالی.
- **Subscribed Content:** از فاز ۷ (2.47.7) اسکیمای Article ویژگی `isAccessibleForFree=true` دارد (دیدنی‌ها بر اساس قیمت بلیط false+publicAccess). صفر تا ۱۵ دسامبر، سپس ۱۹ صفحه تا ۲۳ دسامبر (خزش ۱۷–۲۲ دسامبر) — بعد از نصب‌های میانی دسامبر. برای سایت رایگان خنثی است.
- **فرق با بقیه:** Enhancements فقط صحت دادهٔ ساخت‌یافته را می‌سنجد (الگوی واحد قالب ← همه صفحات یک‌جا سبز)؛ ایرادهای Pages مسئلهٔ خزش/ایندکس‌اند و جدا از اسکیما هستند.

## ۲۰۲۶-۱۲-۲۹ | **تحویل بچ چهارم متن `RNK-031..040` (`DEBT-22`)**

- دو بچ‌زیپ `RNK-Batch04a-031-to-035.zip` و `RNK-Batch04b-036-to-040.zip` + CSV ‏`v4-Batch4` در پوشهٔ درایو `RNK-100-Publish-Ready`؛ هر ۱۰ مقاله ۱۲/۱۲ فیلتر PASS (از جمله `ANTI_DUP` با حداکثر هم‌پوشانی ۲۴ شینگل ۸واژه‌ای — هم‌تراز سابقهٔ v3).
- نکتهٔ نگاشت تصویر ۰۳۱/۰۳۲ در `build_batch04.py` (`IMG_PAIR_ID`) ثبت شد؛ تصاویر مبدأ در `tools/ranking-articles/assets-batch04/`.

## ۲۰۲۶-۱۲-۳۰ | **استخراج گزارش PDF مالک (GA4 ۶ روزه + وضعیت سایت) — فاز ۱ بدون قضاوت**

- مالک ۴۵ مین فایل را در پوشهٔ Drive `1XEdGgoJbkE9q7Fky7SijPx0oR_HuLDQr` گذاشت؛ دانلود و بایگانی خام در `data/site-audit/live/_raw_reports/report_2026-12-30.pdf`.
- `pypdf` تنها راه استخراج در سندباکس است (pdftotext/poppler نیست). متن فارسی به‌صورت گلیف‌های نمایشی درمی‌آید ⇒ جدول‌های عددی ماشینی، بخش‌های متنی دستی با `validity=transcribed_from_report`.
- `tools/site-audit/ingest_pdf_report.py` سه بار اصلاح شد: (۱) جدول ۵۰ URL پارامتری ستون‌هایش جابه‌جا می‌شود ⇒ اعداد خام + `numbers_count` به‌جای حدس؛ (۲) شماره‌های چسبیده به نام نقشهٔ سایت (`...province-1.xml31`); (۳) ردیف‌های صفحه که عدد اول به انتهای مسیر چسبیده بود (`/category/.../28`) با `fix_glued`; (۴) robots.txt با فیلتر ASCII به‌جای regex سخت‌گیرانه.
- کنترل کیفیت: `page_view` رویدادها = ۳٬۶۹۴ = شاخص کل ✅ · جمع کانال‌ها ۲٬۶۵۵ ✅ · دستگاه ۲٬۶۴۰ و روزانه ۲٬۶۲۷ (اختلاف کوچک، `needs-review`).
- مستندسازی: سند تازهٔ `PHASE-1-REPORT-2026-12-30.md` + به‌روزرسانی `README`، `ROADMAP`، `DATA-GAPS` (G-13/G-14)، `DATA-DICTIONARY §۸`، `LEGACY-QUALITY §۹`.

## ۲۰۲۶-۱۲-۳۰ | **استخراج نسخهٔ کلین‌شدهٔ گزارش PDF (v2) + جدول مقایسه**

- پوشهٔ Drive به ۴۶ آیتم رسید؛ آیتم تازه نسخهٔ دوم همان گزارش (۱۶ صفحه) بود — کلین‌شده یعنی افزودن بخش «ترافیک تمیز».
- `ingest_pdf_report_v2.py` بخش تازه را ماشینی پارس می‌کند ولی برچسب‌های فارسی گلیف نمایشی‌اند، پس خلاصهٔ ۸ سطری **بر اساس ترتیب چاپ** نگاشت شد (`metric_key_source=printed_row_order`)؛ دو ردیف چسبیدهٔ جدول صفحات با `fix_glued` ترمیم شد.
- QC شمارشی نوشته شد (۱۱ بررسی) — ۴ مورد «مساوی» و ۵ مورد `differs_needs_review` (جمع کانال/دستگاه با جمع کل) و یک مورد برش نمایشی.
- درس: نسخهٔ دوم را جای v1 ننویس؛ پیشوند `report_v2_` + `diff/report_v1_vs_v2.csv` + تأیید «جدول‌های v1 بدون تغییر» با مقایسهٔ متن.

## ۲۰۲۶-۱۲-۳۰ | **بسته‌بندی کامل تحویل + سند ادامهٔ کار**

- ساخت درخت تحویل: `01-docs`, `02-data-legacy`, `03-data-live/{gsc,facts,report-v1,report-v2,_raw_reports,screenshots}`, `04-mapping`, `05-diff`, `06-tools` + `MANIFEST.csv` (sha256، تعداد سطر، data_epoch) + `00-HANDOFF.md`.
- آپلود در Drive: ساخت پوشهٔ `1kYkiOCKmh8ppyVLeP9qIFxNUnlsIhR5k`، آپلود zip (۶MB) + MANIFEST + تبدیل HANDOFF به Google Doc؛ `make_public` با نقش reader.
- نسخه‌دار کردن سند در مخزن: `docs/site-analysis/HANDOFF-2026-12-30.md` (کامیت `1b8b7f2`) و افزودن لینک پوشه به README.
- نکته: zipهای خام GSC در بسته نیستند (در پوشهٔ اصلی Drive مالک باقی‌اند و هش‌شان در `live_gsc_source_files.csv` ثبت است) — در HANDOFF صریح ذکر شد.

## 2026-12-30 — Phase 4 / Phase A (Google-guideline plan, owner order)
- Commit 5981daf: crawl_site.py now records `link_targets` (target URLs joined by " | ") and `fragment_links` per row; smoke-tested on local server (OK).
- Plan doc: docs/site-analysis/PHASE-4-EXECUTION-2026-12-30.md (phases A–D; D blocked on GSC export + 28-day window).
- Dispatched workflow 473793498 (Site audit crawl) on arena/7a1dfd14-s-a-1: part linkg-a (offset 0, limit 382) run 52828202387; part linkg-b (offset 382, limit 382) run 52828206375. Outputs will commit to this branch as live_inventory.linkg-{a,b}.csv.

## 2026-12-30 — بستن نشست
- فاز A داده‌برداری کامل (runs 52828202387 و 52828206375 موفق؛ کامیت‌های 22b1962 و 0274230). نتیجه: ۰ صفحهٔ سالم بدون لینک ورودی؛ فرضیهٔ کمبود لینک داخلی رد شد (لینک‌های قالبی).
- نامکمل: A2 (تطبیق ۱۴۷ Discovered، بازبینی ۲ URL خطای اتصال)، B (منتظر تأیید)، C (آماده)، D (مسدود).
- LAST_COMMIT ثبت‌شده در SESSION-STATE: آخرین کامیت کد/داده قبل از بستن نشست؛ کامیت بستن: bc39bc2.

## ۲۰۲۶-۱۲-۳۰ 20:38 UTC — پیگیری PR572 و رفع گارد قدیمی دوم
- PR پیش‌نویس #572 روی همین شاخه باز است؛ push/PR runs شماره‌های 52834242535 و 52834298785 **failure** شدند، این بار فقط در `test-home-v232.php`؛ گارد قبلی کارت تصادفی در CI عبور کرد.
- گارد خانه هنوز چهار مسیر/شش گنجینه می‌خواست؛ با قرارداد موجود ۲٫۵۵٫۱۷/۲۶ (هشت hub بدون URL تکراری، پنج گنجینه و پنج مقاله) هماهنگ و گارد تک-anchor تقویت شد. محصول تغییر نکرد.
- ۴۵ تست Python و سه گارد PHP-WASM خانه/ریل/کارت تصادفی PASS؛ بازتولید ۱۹ فایل phase4 byte-identical و diff-check سبز. اجرای مستقیم WASM بدون processId شکست؛ runner موجود مسیر معتبر است.
- نمایش «0s» ابزار انتظار ناشی نبود timestamp در خروجی gh بود، نه صفرشدن واقعی زمان؛ اکنون unknown یا startedAt/started_at معتبر نمایش داده می‌شود و تست دارد. بودجهٔ انتظار رعایت شد، روی همان run دوباره منتظر نماندیم.
- CI پس از این اصلاح هنوز اجرا نشده/نامعلوم؛ ادغام و انتشار ممنوع تا سبزشدن واقعی. ادامه: نتیجهٔ گیت تازه، سپس خواندن امن raw meta/body/FAQ و backup/preview برای C؛ هیچ live write انجام نشده، D-21 باز است.

## ۲۰۲۶-۱۲-۳۰ 20:54 UTC — مجوز تحویل دلتا و انتقال کمبود داده به بدهی
- دستور تازهٔ مالک: کمبود اطلاعات را به بدهی بسپار و اصلاح‌های مستند کد را با نسخه/دلتا/هش در Drive برای نصب دستی تحویل بده.
- محصول مخزن/بسته **۲٫۵۵٫۴۵**، زندهٔ تأییدشده همچنان **۲٫۵۵٫۴۴**/مدل۱٫۶. پنج href FAQ با هم‌گامی دو قالب و resolver موجود بدنه اصلاح شد؛ هیچ ویرایش DB یا اعمال زنده‌ای صورت نگرفت.
- D-18 (شش عنوان + ۲۰ بازنویسی)، سه href بدنه/پاک‌سازی دائمی FAQ، مطالعهٔ۱۱مورد، exportهای GSC و D-21 طبق `PHASE-4-DEFERRED-2026-12-30.md` پذیرفته و معوق‌اند. D-16 تصمیم حفظ؛ noindex جدید نداریم.
- گیت قبلی 52835486625 **failure** در گارد منسوخ robots بود؛ تست رفتاری قوی‌تر جایگزین شد. runner WASM با CLI/چیدمان مخزن هم‌گام شد و تست جدید پنج href روی دو قالب PASS است؛ ۴۵ Python سبز. گاردهای pinned با نسخه هم‌گام شدند.
- ساخت deterministic و baseline۱۰۴۱فایل + round-trip کل دلتا PASS. دلتا۵فایل/۲۴۴۳۸۱بایت؛ SHA256 `4281209bdea6e47d0a48dedb3abf1a08c576ba38fc35325db0720d57bef213f9`. تست native CI تازه و آپلود Drive هنوز لازم‌اند؛ سبز/تحویل‌شده فرض نشوند.

## ۲۰۲۶-۱۲-۳۰ 21:00 UTC — تحویل نهایی ۲٫۵۵٫۴۵ آمادهٔ نصب دستی
- سورس **50ba325**، PR572 پیش‌نویس؛ هر دو CI کامل **52837909204 / 52837899293 = success** (native guards + county artifact). ۴۵ Python و۳۸PHP-WASM، baseline۱۰۴۱فایل/round-trip و بازتولیدA2 سبز. پس از این نتیجه فقط اسناد/حافظه تغییر کرد؛ گیت احتمالی آن کامیت مستقل است.
- دلتا **۲٫۵۵٫۴۴→۲٫۵۵٫۴۵**،۵فایل/۲۴۴۳۸۱بایت؛ SHA256 **4281209bdea6e47d0a48dedb3abf1a08c576ba38fc35325db0720d57bef213f9**. Drive ZIP=`1H6BI9cRSEKrt9i4LBp9JyPHimmsTTnYE` وSHA=`1CwVBCUDAK0clt2ScBUgS6RfECryPuMFC`؛ هر دو anyone reader،SHA/حجمDrive دوباره برابر تأیید شد.
- نصب خودکار/نوشتنDB/merge/release انجام نشد؛ زندهٔ تأییدشده هنوز۲٫۵۵٫۴۴/مدل۱٫۶ است. مالک با backup و ابزار «به‌روزرسانی پوسته» نصب می‌کند؛ سپس پاک‌سازی کش و کاوش چهار راهنما/پنج href لازم است.
- اصلاح فقط مسیر رندرFAQ است؛ ششtitle،سهhrefبدنه،پاک‌سازی دائمیmeta،۲۰بازنویسی،۱۱مطالعه وGSC/D-21 بدهی پذیرفته‌شده و معوق‌اند. صفحه‌بندی واقعی حفظ شد؛ noindex جدید نداریم.
- مرجع تحویل/نصب/لینک‌ها: `docs/site-analysis/PHASE-4-DELIVERY-2.55.45-2026-12-30.md`؛ مرجع بدهی: `PHASE-4-DEFERRED-2026-12-30.md`. قدم بعد فقط پس از نصب/دادهٔ تازه؛ کار مستقل تازه شروع نشود.

## ۲۰۲۶-۱۲-۳۰ 21:20 UTC — اعلام نصب مالک
- مالک نصب دلتای ۲٫۵۵٫۴۵ و پاک‌سازی کش را صریحاً اعلام کرد؛ وضعیت نصب «تأیید مالک» است، نه «کاوش مستقل پس از نصب».
- کار فوری باقی‌مانده: بررسی فقط‌خواندنی چهار راهنما/پنج href، مقصدهای200 و حفظ FAQ/canonical/robots؛ هنوز اجرا نشده و بسته از نظر سنجش زنده بسته نیست.
- بدهی‌های پذیرفته‌شدهٔ PHASE-4-DEFERRED همچنان معوق‌اند؛ D-21 حداقل۲۷ژانویه۲۰۲۷+تأخیرGSC. PR572 پیش‌نویس و ادغام‌نشده؛ نصب اصلاحیه مستقل از ادغام مخزن است.
- کاربر فقط پرسید چه باقی مانده؛ کد/نسخه/بستهٔ تازه یا تغییر زنده‌ای آغاز نشد.

## ۲۰۲۶-۱۲-۳۰ 22:22 UTC — دستور صریح ادغام و هم‌ترازی مخزن/سایت
- مالک ادغام PR572 و هم‌ترازی main با نسخهٔ نصب‌شده۲٫۵۵٫۴۵ را صریحاً مجاز کرد؛ این مجوز جدید جایگزین انتظار ادغام است، نه مجوز تغییر محتوای سایت.
- محیط تازه با index پایه باز شد؛ git fetch و reset --mixed به111e0d7 تمام کد/شواهد pushشده و۷فایل یادداشت نصب را بدون حذف بازیابی کرد. فایل گمشده‌ای مشاهده نشد؛ محصول تغییر نکرد.
- PR572 هنوز OPEN/DRAFT/MERGEABLE/CLEAN و گیت‌های111e0d7 موفق‌اند. پیش از merge، یادداشت نصب و راستی‌آزمایی عمومی ثبت و گیت HEAD تازه بررسی می‌شود.
- فهرست allowlisted بازکاوش با حفظ۲۴URL قبلی،۹URL مستقیم منبع/مقصد FAQ گرفت (۳۳URL)؛ snapshot جدید جدا ذخیره می‌شود و با A2 تاریخی مخلوط نمی‌شود.
- انطباق قابل اثبات: سورس/بیلدmain با بستهٔ تحویلی + نتیجهٔ عمومی پنجhref؛ تطبیق بیت‌به‌بیت تمام فایل‌های خصوصی هاست/DB بدون snapshot مصوب ادعا نمی‌شود. بدهی‌ها همچنان معوق‌اند.

## ۲۰۲۶-۱۲-۳۰ 22:24 UTC — راستی‌آزمایی نصب موفق؛ آمادهٔ ادغام پس از گیت HEAD
- run52851926718 موفق؛۳۳URL/۳۱×200/دو404شناخته‌شده/خطای اتصال۰. چهار منبع وپنج مقصد راهنما مستقیم200 وself-canonical/index هستند؛پنجhref باanchorقبلی مستقیم وhrefقدیمی حذف شده است.
- title/meta/canonical/robots/H1 چهارمنبع برابر snapshotقبل؛ صفحه‌بندی واقعی حفظ شد. شواهد خامp4installed وگزارشPHASE-4-POSTINSTALL ذخیره شد، نه overlay تاریخیA2.
- بیلد GP۲٫۵۵٫۴۵/۱۰۴۱فایل وSHAکامل359c4004… باbaselineتحویل برابر؛۴۵PythonPASS. هیچ تغییرمحصول/نصب‌مجدد/DBwrite انجام نشد.
- PR572 با مجوز مالک Ready شد؛ HEADبوتِ خروجی1a51e88 گیتaction_required بدونjob گرفت، نه شکست تست. ثبت شواهد با push انسانی، گیت استاندارد آخرینHEAD را ایجاد می‌کند؛ بدون bypass/--admin/--auto ادغام خواهد شد.
- بدهی‌ها معوق؛ همسانی کامل فایل‌های خصوصی هاست/DB قابل ادعا نیست. اکنون merge هنوز انجام نشده و نتیجه باید پس از gh pr merge بررسی شود.

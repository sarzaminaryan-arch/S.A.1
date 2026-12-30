## ۲۰۲۶-۱۲-۳۰ | **✅ فاز ۱ سئو: بستهٔ رفع آماده شد — دلتای 2.55.41 + هش در درایو و رجیستر بدهی D-01..D-17؛ دروازه فاز ۲ منتظر تأیید نصب مالک**
- دستور مالک: با اطلاعات موجود مشکلات حل شود، ناقص‌ها بدهی ثبت شود و با یک دلتا+هش راه ورود به فاز ۲ باز شود. ساخته شد: **دلتای `sa-gp-delta-2.55.40-to-2.55.41.zip`** (۲۶۲٬۲۳۹B، ‏۴ فایل؛ SHA-256 ‏`564fdf40…b471171`) در درایو (`1XJyylM5xHyRsuKO4wh5rvenAUM0EdFFg`) + ZIP کامل (`c04527f6…0d0c65`، هش در baseline ریپو). رفع کدی فقط دو مورد امن: جانشین متای آرشیوهای attraction_type/دسته‌ها (SEO-06) و noindex صفحه‌بندی دسته‌ها (SEO-13) در `inc/seo.php`؛ تست `test_v01_and_build.py` سبز و گارد بخش ۵ب به `test-seo-coord-archive-fixes.php` افزوده شد (PHP در CI). `theme.patch` هم برای نسخهٔ جدید به‌روز شد. **روی سایت نصب نشده** — نصب پس بک‌آپ+استیجینگ با تأیید مالک.
- **رجیستر بدهی:** `docs/site-analysis/PHASE-1-DEBT-REGISTER-2026-12-30.md` (D-01..D-17) + بخش ۴ سند اجرا: داده‌های نیامده (Duplicate/noindex/Discovered تازه، Sitemaps، Links، PSI پنج URL)، محتوا (لینک بدنه، alt ‏۱۱۵۶، عنوان‌های بلند)، عملکرد (INP)، سرور/پیشخوان، و تصمیم‌های ردیفی. دروازه فاز ۲ چهار گام دارد: تأیید رجیستر ← تست/نصب دلتا ← تعیین تکلیف 🔴/probe_error ← تأیید صریح مالک. فاز ۲ هنوز شروع نشده است.

## ۲۰۲۶-۱۲-۳۰ | **✅ فاز ۱ سئو: فهرست کامل Coverage رسید و کاوش شد — از ۴۸تای 404 فقط ۲ تا زنده 404 است**
- منبع: ۴ ZIP تازه در پوشهٔ «ممیزی» درایو (۱۳:۱۸Z): Drilldown ‏redirect ×۵۲، ‏404 ×۴۸، ‏crawled ×۷ + ‏Validation ‏404 (۴۵ ‏Pending و ۳ ‏Failed). ثبت در `data/site-audit/phase1/gsc_coverage_2026-12-30/` (جدول نرمال ۱۰۷ ردیفی + extracted + crosscheck؛ خود ZIPها طبق `*.zip` در `.gitignore` کامیت نشدند و شناسه‌های Drive در منبع `SRC-GSC-COVERAGE-20261230` ثبت است).
- کاوش دور سوم (`52758605418`) روی ۵۱ URL لفظیِ پوشش‌داده‌نشده؛ جدول تصمیم **۲۱۴ ردیفی** شد. ‏Redirect: ‏۵۱ از ۵۲ حالا 301 تک‌پرش به 200 دارند و ۱ مورد (`23328-sar-agha-seyed-village`) خطای SSL گذرا گرفت (re-probe لازم؛ ERR ≠ ‏404). ‏404: فقط `/wp-json/sa-public/v1/presence` و `/برگه-نمونه/` زنده 404 تأیید شدند (ردیف 🔴 فاز ۲)؛ ۲۸تا مستقیم 200 (۲۶ صفحه‌بندی: ۲۳ ‏noindex + کمپینگ ۵–۷ ‏index، + دو نمونهٔ قدیمی)؛ ۱۰تا ریدایرکت به مقصد زنده؛ `?page_id=8` پرش اول 301 به `/contact/` تأیید و واکشی نهایی تایم‌اوت؛ ۷ ردیف wildcard ردیف تصمیم جدا نمی‌گیرند. ‏Crawled ‏۷تایی هر ۷ زنده 200/index.
- ماندهٔ فاز ۱: فهرست تازهٔ Duplicate‏(۸۵)/noindex/Discovered + ‏Sitemaps به‌ازای هر زیرنقشه + Links (**داده ندارم**)، PSI پنج URL، تأیید ردیفی جدول ۲۱۴تایی و تأیید صریح ورود به فاز ۲. فاز ۲ ⛔.

## ۲۰۲۶-۱۲-۳۰ | **✅ فاز ۱ سئو: سلامت سایت وردپرس رسید — فهرست افزونه‌ها بسته شد؛ GSC و ۵ PSI مانده**
- سلامت سایت: اسکرین‌شات Status با وضعیت **Good/خوب + ۴ پیشنهاد بهبود** (حذف افزونهٔ غیرفعال، نبود پوستهٔ پیش‌فرض وردپرس، رویداد ازموعدگذشتهٔ `sa_social_bulk_event`، نبود آبجکت‌کش دائمی) + متن Info در `data/site-audit/phase1/` (`wp-site-health-status-2026-12-30.jpg`، `wp-site-health-info_2026-12-30.txt`، `phase1_wp_site_health_2026-12-30.csv` با ۵۸ ردیف). یافته‌ها: قالب فعال `sa-gp-child 2.55.40`؛ فعال‌ها LiteSpeed Cache ‏۷٫۹٫۶، UpdraftPlus ‏۱٫۲۶٫۱۷، ممیزی مقالات زنده ‏۲٫۱٫۰؛ غیرفعال Perfmatters ‏۲٫۶٫۴؛ mu-plugins: ورود تک‌کلیکهٔ میزبان‌فا، حذف بخش‌های اضافی/هاب رتبه‌بندی، WP Toolkit؛ سرور LiteSpeed/PHP ‏۸٫۴٫۲۹ + MariaDB ‏۱۱٫۴٫۱۴. قیدها: اندازهٔ مسیرها `loading...` = **داده ندارم** (نه صفر)؛ نسخهٔ والد Info ‏۳٫۶٫۱ در برابر ۳٫۱ قبلی = `needs-review`.
- ثبت در سند اجرا (§۲-۲ و چک‌لیست)، `DATA-GAPS` در G-12، و منبع `SRC-WP-SITE-HEALTH-20261230` در `live_source_inventory.csv`. هیچ اقدام اجرایی روی سایت انجام نشد.
- ماندهٔ فاز ۱: Export کامل GSC ‏(۴۸×404 و ۵۲×redirect + Sitemaps/Links)، PSI پنج URL ‏(`baharestan`، trash-bag، بیشه، nature، ‎`/rankings/‎`)، تأیید ردیفی جدول تصمیم، و تأیید صریح ورود به فاز ۲. فاز ۲ ⛔.

## ۲۰۲۶-۱۲-۳۰ | **✅ فاز ۱ سئو: PSI صفحهٔ اصلی + Query×Page سه کوئری وارد شد؛ دو قلم مانده فقط با لاگین مالک**
- PSI موبایل صفحهٔ اصلی (اسکرین‌شات + CSV در `data/site-audit/phase1/`): Performance ‏۸۶، بقیهٔ دسته‌ها ۱۰۰؛ میدانی فقط INP ‏۲۱۳ms ‏Failed (LCP ‏۱٫۹s و CLS ‏۰ قبول)؛ آزمایشگاهی FCP/LCP ‏۲٫۷s، TBT ‏۰، CLS ‏۰٫۰۰۷. گپ CWV برای صفحهٔ اصلی بسته شد؛ ۵ URL نمونهٔ دیگر 🟡.
- Query×Page (تب Pages شیت + صفحهٔ ۱۷ PDF نسخهٔ v3 که = v2 + همان صفحه است؛ PDF خام و متن در `live/_raw_reports/report_2026-12-30_v3.pdf`): اندیمشک کجاست→`/city/andimeshk/`، ملارد کجاست→`/city/malard/`، گراز→`/travel-guide/wild-boar-encounter/` (قدیمی با 301) — هر سه 200 زنده؛ رقیب دوم ثبت نشده ⇒ cannibalization برای این ۳ کوئری تأیید نشد (اطمینان متوسط‌ـ‌بالا). اختلاف عملکرد اندیمشک ‏(شیت: ۵ کلیک/۹٫۸۱ در برابر export ریپو: ۱۰ کلیک/۹٫۰۳، نمایش یکسان) با برچسب needs-review در `phase1_query_pages.csv` نگه داشته شد.
- ماندهٔ فاز ۱ (فقط با ورود مالک به GSC/WP یا آپلود ZIP در Drive): Export کامل Coverage ‏(۴۸تای 404 و ۵۲تای ریدایرکت؛ API این فهرست را نمی‌دهد) + اسکرین‌شات سلامت سایت ← Info + PSI پنج URL دیگر. فاز ۲ ⛔.
- ⚠️ CI: گام `test-home-v232.php` در Build gates قرمز است ولی **پیش‌موجود روی `main` در `bdc4945`** (run ‏52693522228) و دیف این شاخه هیچ فایل قالبی را لمس نمی‌کند — مربوط به فاز ۱ نیست؛ رفعش کار جداگانهٔ قالب است.

## ۲۰۲۶-۱۲-۳۰ | **✅ فاز ۱ سئو: کاوش ۱۶۳ URL تمام شد — فرضیهٔ دوگانگی ریشه‌ای رد شد (همه 301 فعال‌اند)**
- نتیجهٔ کاوش زنده (۲ دور Actions، دور۲ نهایی): ۱۶۲×‏200 + ‎`/food/`‎ ‏410؛ صفر 404/خطا/زنجیرهٔ چندپرشه. جدول تصمیم پیش‌نویس: `data/site-audit/phase1/PHASE-1-DECISION-TABLE.csv` (۱۶۳ ردیف؛ ۸۵ ردیف «بدون تغییر — ریدایرکت فعال»، شامل هر ۶۵ جفت ریشه‌ای→‎`/travel-guide/‎` و `/city/isfahan/`→`isfahan-city` با ۳۴۷ کلیک GSC مجموع).
- نکات تازهٔ تأییدشده: ۶۲ URL خارج از sitemap با `noindex,follow` (صفحه‌بندی آرشیوها — توضیح بخشی از شمار noindex در GSC)؛ فقط ۶ URL زندهٔ index خارج از sitemap که صفحات ۲–۴ ‎`/category/camping-survival/‎` در آن‌اند؛ نمونه‌های 404 اکتبر (`vank-cathedral`، `shah-cheragh`) اکنون 200 مستقیم؛ ۷ شهر Crawled-not-indexed فنی سالم.
- باقی‌ماندهٔ فاز ۱: دادهٔ مالک (re-export GSC کامل ۴۸/۵۲/۸۵، سلامت سایت/PSI، Query×Page برای ۳ کوئری) ← تأیید ردیفی جدول تصمیم ← تأیید دروازه. فاز ۲ ⛔.

## ۲۰۲۶-۱۲-۳۰ | **▶ فاز ۱ سئو شروع شد (فقط خواندنی) — کاوش خودکار ۱۶۳ URL در GitHub Actions**
- دستور مالک: «فاز یک رو شروع کن». سند اجرا: `docs/site-analysis/PHASE-1-EXECUTION-2026-12-30.md`.
- ساخته شد: `data/site-audit/phase1/phase1_url_testlist.csv` (۱۶۳ URL = GSC Top1000/ایندکس‌شده‌های خارج خزش + ۲ نمونهٔ 404 + ۷ شهر Crawled-not-indexed؛ ۶۵ همتای زندهٔ مشخص)؛ ابزار `tools/site-audit/phase1_probe.py` (GET فقط‌خواندنی، ثبت زنجیرهٔ ریدایرکت+وضعیت نهایی+title/robots/canonical) و گردش‌کار `.github/workflows/phase1-url-probe.yml` (خروجی به شاخه کامیت می‌شود)؛ سندباکس به دامنه TLS نمی‌رسد (PIT-11، دوباره تأیید شد).
- یافتهٔ پیش از کاوش: `/attraction/vank-cathedral/` و `/attraction/shah-cheragh/` (نمونهٔ 404 در GSC، خزش اکتبر) در خزش ۳۰ دسامبر 200‌اند — حکم با کاوش زنده.
- پس از کاوش: جدول تصمیم پیش‌نویس (`phase1/PHASE-1-DECISION-TABLE.csv`)؛ سپس منتظر دادهٔ مالک (۲-۱ re-export، ۲-۲ سلامت سایت/PSI، ۲-۳ Query×Page) و تأیید ردیفی. فاز ۲ ⛔.

## ۲۰۲۶-۱۲-۳۰ | **🧭 فازبندی ۵گانهٔ سئو ثبت شد — قانون دروازه: هر فاز فقط با تأیید تکمیل+رفع مشکل فاز قبل**
- دستور مالک: مراحل فازبندی شود؛ هر بار فقط یک فاز انجام و تکمیل شود؛ ورود به فاز بعد = تأیید تکمیل و رفع مشکل فاز قبل. سند: `docs/site-analysis/PHASE-PLAN-2026-12-30.md` (فاز۱ خواندنی/ممیزی ← فاز۲ پاک‌سازی فنی ایندکس ← فاز۳ پاک‌سازی محتوایی ← فاز۴ استانداردسازی ← فاز۵ رشد).
- وضعیت فعلی: فاز۱ ـ گزارش 🟢؛ بستن گام‌های خواندنی (re-export GSC + `curl` سرور + سلامت سایت/PSI) 🟡 منتظر دادهٔ مالک؛ فاز۲–۵ ⛔. هیچ تغییری روی سایت انجام نشده است.

## ۲۰۲۶-۱۲-۳۰ | **🔎 فاز ۱ سئو (ممیزی+پاک‌سازی) تحویل شد — منتظر تأیید مالک؛ فاز ۲/۳ ⛔**
- گزارش: `docs/site-analysis/PHASE-1-SEO-AUDIT-2026-12-30.md` (بخش‌های الف–هـ، ۱۴ وظیفهٔ SEO-01..14 با قالب شناسه|مشکل|اقدام|ریسک|معیار، ماتریس ۲۰ صفحهٔ پتانسیل + جفت‌های ریشه‌ای/‎travel-guide‎). هیچ تغییری روی سایت انجام نشد.
- یافته‌های کلیدیِ تأییدشده: ایندکس ۵۸۹/۱٬۰۷۶ (Discovered ‏۱۴۷ — هر ۱۴۷ در sitemap زنده‌اند؛ noindex ‏۱۴۶ در GSC در برابر index,follow هر ۷۶۴ در خزش ۱۲-۳۰ ⇒ نیاز به re-export)؛ ۴۸ تا 404 و ۵۲ ریدایرکت و ۸۵ duplicate بدون canonical (canonicalهای زنده سالم‌اند)؛ متای غایب ۱۸ آرشیو نوع جاذبه؛ alt غایب ۱٬۱۵۶/۳٬۶۰۵؛ CWV/افزونه‌ها/بک‌لینک = داده ندارم.
- فرضیهٔ اصلی cannibalization: URLهای ریشه‌ای قدیمی راهنما (مثل `/trash-bag-emergency-raincoat/` با ۱۳۲ کلیک) در برابر نسخهٔ زندهٔ ‎`/travel-guide/…/‎` و `/city/isfahan/` در برابر `/city/isfahan-city/` — اثباتش فقط با `curl -sIL` روی سرور (سندباکس مسدود است، PIT-11).
- قدم بعدی فقط پس از تأیید مالک: گام‌های ۱–۳ خواندنی (re-export GSC + curl + سلامت سایت/PSI) ← جدول تصمیم ۴۸تای 404 ← اجرا روی استیجینگ.

## ۲۰۲۶-۱۲-۳۰ | **🕷 خزش HTML کامل شد — سگمنت‌های موازی سریع، ۷۶۴/۷۶۴ همه 200**
- خزش ترتیبیِ قبلی (دنبال‌کننده‌لینک، صف ۲۲٬۹۹۷تایی) لغو شد؛ فقط ۶۰۰ صفحه‌اش (همه 200) salvage شد (PIT-19). خزنده بازطراحی شد: حالت سگمنت موازی `--workers` + محدودکنندهٔ سراسری شروع درخواست (`--min-interval`) + `--offset/--limit/--part-name`؛ گردش‌کار هم ورودی‌های سرعت/سگمنت گرفت و گروه concurrency به‌ازای هر سگمنت شد تا سگمنت‌ها واقعاً موازی اجرا شوند.
- دو سگمنت پایانی (offset 600 و 696) موازی رفتند و در ~۲٫۵ دقیقه تمام شدند؛ با جزئیِ قبلی ادغام شدند (`merge_crawl_parts.py`): **۷۶۴/۷۶۴ URL، همه HTTP 200، صفر خطا** → `live/live_inventory.csv` + `site_tree.json` + `crawl_meta.json` (complete=true) و ردیف SRC-LIVE-CRAWL کامل شد.
- واقعیت‌های خام خزش (تحلیل با فاز ۲): canonical خودارجاع برای هر ۷۶۴؛ robots meta روی همه؛ schema روی همه؛ meta description غایب ۱۸ صفحه؛ تصاویر رندرشده ۳٬۶۰۵ که ۱٬۱۵۶ تا alt ندارد؛ میانگین واژهٔ رندرشده ۲٬۹۱۶.
- G-01 در DATA-GAPS بسته شد. قدم بعدی فاز ۱: Mapping نهایی legacy↔live (۱-د، باwp_id از خروجی WP + URLهای خزش) ← آمار بدون قضاوت (۱-ه).

## ۲۰۲۶-۱۲-۳۰ | **📥 فایل‌های تازهٔ مالک دانلود و وارد شد — خروجی دیتابیس زنده کامل است؛ HTML هنوز در خزش**
- ۱۰ فایل تازهٔ پوشهٔ منبع Drive (02:30–02:37 UTC) دانلود شد: خروجی افزونهٔ `sa-live-article-audit` (‏۷۴۵ قلم publish: city 483، attraction 94، guide 68، page 49، province 31، post 20؛ JSON+CSV دقیقاً یکسان)، گزارش ممیزی قالب↔زنده (مبنا ۱۰۵: یکسان ۶۷، متفاوت ۲۰، مقایسه‌نشده ۱۸)، لاگ Updraft (بک‌آپ موفق کامل)، اسکرین‌شات Advanced Tools، و بک‌آپ‌ها (mu-plugins ‏۲۸۸ فایل و plugins ‏۲٬۸۵۱ فایل و db.gz سلامت‌سنجی شدند؛ فقط محلی در `google_drive/`، هرگز کامیت نمی‌شوند). `themes.zip` ‏(۱۰۹٬۱۲۱٬۵۴۹B) به‌علت سقف ۱۰۰MiB دانلود نشد — فقط شناسنامه‌اش ثبت شد (PIT-17).
- ورود: `live/live_wp_export_inventory.csv` + خلاصه/تفاوت‌های ممیزی + خام CSV/گزارش در `live/_raw_reports/owner_wp_export_2026-12-30/`؛ سه ردیف تازه در `live_source_inventory.csv` (SRC-WP-LIVE-EXPORT / SRC-WP-AUDIT-REPORT / SRC-UPDRAFT-BACKUP-20261230)؛ ابزار `tools/site-audit/ingest_wp_live_export.py`.
- تطبیق‌های قطعی: نقشهٔ سایت ۷۶۴ = ۷۴۵ قلم زنده + ۱۹ آرشیو تاکسونومی (هیچ قلمی بیرون نقشه نیست)؛ legacy↔live با wp_id: ‏۶۱۸ از ۶۲۲ (۵۵۱ کلید دقیق + ۶۷ تغییر نوع post→guide)؛ فقط ۴ رکورد legacy همتای زنده ندارد: `city:borazjan`، `city:bushehr-county`، `city:isfahan`، `attraction:tabas-attractions` (PIT-18).
- G-08 (دسترسی CMS) و G-09 (robots/sitemap) بسته شدند؛ در `DATA-GAPS` ثبت شد. باقی‌ماندهٔ فاز ۱: خزش HTML رندرشده (run محدود ۷۶۵ URL در جریان — `52688568222`) ← Mapping نهایی (۱-د) ← آمار بدون قضاوت (۱-ه). فاز ۲ ⛔ تا دستور مالک.

## ۲۰۲۶-۱۲-۳۰ | **📦 واگذاری site-audit به این نشست راستی‌آزمایی شد — G-01 نرسیده؛ فاز ۲ ⛔**
- پوشهٔ تحویل Drive `1kYkiOCKmh8ppyVLeP9qIFxNUnlsIhR5k` (عمومی/فقط‌خواندنی، ۳ آیتم: HANDOFF Doc + ‏`SITE-AUDIT-2026-12-30.zip` ‏۶٬۲۱۱٬۲۶۲B + ‏`MANIFEST.csv`) تأیید شد.
- کل کار فاز ۰/۱ روی شاخهٔ خواهر `arena/5c9c7631-s-a-1` است (`82befc2`…`d161bb3`، ‏۷ کامیت جلوتر از `c477883`)؛ روی `main`/شاخهٔ جاری نیست و PR بازی ندارد. اسناد: `docs/site-analysis/HANDOFF-2026-12-30.md` (در آن شاخه).
- پوشهٔ منبع مالک `1XEdGgoJbkE9q7Fky7SijPx0oR_HuLDQr` (۴۶ فایل) چک شد: تازه‌ترین، PDF کلین‌شده 02:14 UTC؛ دادهٔ خزش HTML (G-01) نرسیده. قدم بعدی فقط پس از رسیدن G-01: استخراج ← Mapping نهایی ۱-د (فعلاً 🟡 ‏۴۳۲/۶۲۲) ← آمار بدون قضاوت ۱-ه. فاز ۲/۳ بدون دستور مالک شروع نمی‌شود.
- این رکورد در `SESSION-STATE.md` و `.memory/wiki/log.md` هم نشست؛ درس شاخهٔ خواهر: `PIT-12` در `pitfalls.md`.

## ۲۰۲۶-۱۲-۳۰ | **📦 تحویل نهایی مرحله: پوشهٔ Drive «آنالیز کامل سایت — بستهٔ ۲۰۲۶-۱۲-۳۰»**

- **پوشه (عمومی/خواندنی):** https://drive.google.com/drive/folders/1kYkiOCKmh8ppyVLeP9qIFxNUnlsIhR5k — سه آیتم:
  1. `۰۰ — از اینجا شروع کنید (HANDOFF)` (Google Doc) — درخواست اولیه، وضعیت ۴ فاز، اعداد کلیدی، تناقض‌ها، شکاف G-01 + ۳ راه‌حل، لینک‌ها، متن آمادهٔ ادامه.
  2. `SITE-AUDIT-2026-12-30.zip` (۶MB، ۱۵۱ فایل) — ۱۰ سند + legacy + ۵۵ جدول GSC + ۱۴ واقعیت + گزارش v1/v2 + ۲ PDF خام + ۲۵ اسکرین‌شات + mapping + diff + ۶ ابزار.
  3. `MANIFEST.csv` — sha256/حجم/تعداد سطر/data_epoch هر ۱۵۱ فایل.
- **در مخزن:** `docs/site-analysis/HANDOFF-2026-12-30.md` (+ لینک پوشه در README) — کامیت `1b8b7f2`.
- **قاعدهٔ ادامه:** نشست جدید از همان HANDOFF شروع می‌کند؛ G-01 تنها شکاف بزرگ؛ فاز ۲ فقط با دستور مالک.
- **درس:** `/deliverables/` از قبل در `.gitignore` بود؛ بسته‌ها فقط در Drive نگه داشته می‌شوند و سند تعاملی در `docs/` نسخه‌دار می‌شود.

## ۲۰۲۶-۱۲-۳۰ | **🧹 فاز ۱-ج (ادامه): نسخهٔ کلین‌شدهٔ گزارش PDF — بخش تازهٔ «ترافیک تمیز» (۶ جدول + QC + diff)**

- مالک نسخهٔ دوم («کلین‌شده») همان گزارش را در پوشهٔ Drive گذاشت: `1Pu27M2Y8bAqKISxpiu6sKD-To9EZph9V` (۱۶ صفحه، ۱۴۸KB). دانلود → `live/_raw_reports/report_2026-12-30_v2.pdf`؛ نسخهٔ v1 دست‌نخورده ماند.
- **تفاوت دو نسخه:** فقط صفحهٔ ۱۶ تازه است — «تحلیل ترافیک تمیز بدون Direct دسکتاپ مشکوک (Clean_Traffic)» + یادداشت بازنویسی‌شدهٔ صفحهٔ ۱. **هیچ عددی در جدول‌های قبلی تغییر نکرد** (با diff متن تأیید شد).
- ابزار تازه: `tools/site-audit/ingest_pdf_report_v2.py` → `live/report_v2_{meta,clean_summary,clean_daily,clean_channels,clean_devices,clean_pages,qc}.csv` + `diff/report_v1_vs_v2.csv` + `live/report_2026-12-30_v2_text.txt` + منبع `SRC-PDF-REPORT-V2`.
- **اعداد ترافیک تمیز (۶ روز):** کاربران ۸۳۹ از ۲٬۵۳۳ (۳۳٫۱٪) · نشست ۹۳۳ از ۲٬۶۲۶ (۳۵٫۵٪) · بازدید ۱٬۷۷۵ از ۳٬۶۹۴ (۴۸٪) · تعامل ۷۰٫۱٪ · پرش ۲۹٫۹٪. کانال‌های تمیز: Organic ۸۱۹ · Direct موبایل/تبلت ۷۵ · Unassigned ۲۸ · AI Assistant ۲۴ · Referral ۱۱. `/rankings/` در ترافیک تمیز فقط ۵۹ بازدید/۲۱ نشست.
- **QC:** جمع روزانه = ۹۳۳/۱٬۷۷۵/۳٬۶۹۴ ✅؛ اما جمع کانال‌ها ۹۵۷ نشست (Δ۲۴) و ۸۶۴ کاربر (Δ۲۵)، جمع دستگاه‌ها ۹۴۱ (Δ۸) و ۸۴۲ (Δ۳) → `needs-review`.
- **تناقض تازه:** کاربران کل ۲٬۵۵۸ (v1) ↔ ۲٬۵۳۳ (v2) · نشست ۲٬۶۵۵ ↔ ۲٬۶۲۶ · متعامل ۸۷۲ ↔ ۸۷۳.
- سند: `docs/site-analysis/PHASE-1-REPORT-2026-12-30-v2.md`؛ `DATA-DICTIONARY §۹`؛ `LEGACY-QUALITY §۱۰`.
- **قدم بعدی:** همان G-01 (خزش HTML). فاز ۲ شروع نمی‌شود.

## ۲۰۲۶-۱۲-۳۰ | **📄 فاز ۱-ج (ادامه): گزارش PDF مالک استخراج شد — GA4 شش‌روزه + وضعیت سایت (۱۷ جدول، ۲۵۲ سطر)**

- مالک فایل تازه‌ای در همان پوشهٔ Drive گذاشت: «گزارش آماری و وضعیت سایت | sarzaminaryan.ir — 2026-12-30.pdf» (۱۵ صفحه، ۱۳۲KB، ۴۵ مین آیتم پوشه). دانلود → `live/_raw_reports/report_2026-12-30.pdf` (نسخهٔ خام نگه داشته شد).
- ابزار تازه: `tools/site-audit/ingest_pdf_report.py` (pypdf) → ۱۷ جدول `live/report_*.csv` + `report_2026-12-30_text.txt` + `live_robots_txt_from_report_2026-12-30.txt`؛ یک ردیف `SRC-PDF-REPORT` در `live_source_inventory.csv`.
- **هستهٔ دادهٔ تازه:** GA4 `properties/570202014`، بازهٔ ۲۰۲۶-۱۲-۲۴→۱۲-۲۹ (۶ روز): ۲٬۵۵۸ کاربر / ۲٬۶۵۵ نشست / ۳٬۶۹۴ بازدید / تعامل ۳۲٫۸۴٪ / پرش ۶۷٫۱۶٪ / ۰ رویداد کلیدی. کانال‌ها: Direct ۱٬۷۷۳ · Organic ۸۱۹ · **AI Assistant ۲۴** · Referral ۱۱. کشورها: Iran ۹۰۴ نشست.
- **`/rankings/` = ۱٬۹۱۵ بازدید** عمدتاً Direct/desktop با ۲٫۱۷s و ۳۷۵x۸۱۲؛ ۵۰ URL پارامتری هم ثبت شد (ستون‌ها در لایهٔ متن PDF جابه‌جا می‌شوند ⇒ اعداد خام + `numbers_count`).
- **وضعیت سایت:** همهٔ ۹ URL نمونه ۲۰۰ و `index,follow`؛ `wp-sitemap.xml` ۸ زیرنقشه / ۷۶۴ URL — **جاذبه ۹۴** (↔ ۴۹ wp-admin ↔ ۳۹ legacy) · **`llms.txt` فعال (۱٬۸۳۴B) — یافتهٔ تازه**.
- **تناقض‌های تازه (ثبت، نه رفع):** جاذبه ۹۴/۴۹/۳۹ · پست ۲۰↔۲۱ · redirect ۵۳↔۵۲ · کلیک GSC ۲٫۱K/۱٫۲K/۱٫۸۸K · نشست GA4 ۲٬۶۵۵ ↔ ۲٬۶۴۰ ↔ ۲٬۶۲۷ · **robots دو نسخه** (گزارش `?*` + `/rankings/*/?*`، اسکرین `?$` + `?*`).
- سند: `docs/site-analysis/PHASE-1-REPORT-2026-12-30.md`؛ `LEGACY-QUALITY §۹`؛ `DATA-GAPS` G-13/G-14؛ `DATA-DICTIONARY §۸`.
- **قدم بعدی:** همان G-01 (خزش HTML) تنها شکاف بزرگ است؛ فاز ۲ شروع نمی‌شود.

## ۲۰۲۶-۱۲-۳۰ | **📥 فاز ۱-ج: استخراج کامل درایو (GSC + ۲۵ اسکرین‌شات) — ۵۵ جدول، ۸٬۵۳۷ سطر**

- **پوشهٔ Drive «اسکرین صفحات سایت برای انالیز»** (`1XEdGgoJbkE9q7Fky7SijPx0oR_HuLDQr`) ۴۴ فایل داشت: ۱۹ export سرچ کنسول + ۲۵ اسکرین‌شات موبایل. همه دانلود شد.
- **GSC:** `tools/site-audit/ingest_gsc_exports.py` → ۵۵ جدول `data/site-audit/live/gsc_*.csv` (Performance ۳/۶ ماه، Generative AI، Page indexing + ۴ drilldown + ۳ برش URLهای ایندکس‌شده، Crawl stats، Breadcrumbs). `live_gsc_source_files.csv` هش و تکراری‌ها را ثبت می‌کند.
- **اسکرین‌شات‌ها:** `tools/site-audit/build_live_batch2.py` → `live_screenshots_index.csv` (۲۵) + `live_wp_admin_snapshot.csv` (۱۳) + `live_gsc_property_facts.csv` (۱۰) + `live_gsc_headline_metrics.csv` (۲۲) + `live_gsc_indexing_reasons.csv` (۱۵) + رونویسی robots.txt و sitemap index.
- **اعداد تأییدشدهٔ زنده:** ۳٬۲۰۹ کلیک / ۲۲۳٬۸۵۲ نمایش (۳ ماه) · ۵۸۹ ایندکس‌شده / ۴۸۷ ایندکس‌نشده · ۸٫۰۲K خزش ۹۰ روزه · پوستهٔ زنده ۲٫۵۵٫۴۰ (بازگشت ۲٫۵۵٫۳۹) · robots ۵۹۳ بایت.
- **Mapping:** `mapping/mapping_legacy_gsc_pages.csv` — ۴۳۲/۶۲۲ رکورد legacy در ۱٬۰۰۰ صفحهٔ اول GSC؛ ۱۱۴ URL تازه در GSC.
- **تناقض‌های تازه (ثبت‌شده):** جاذبه ۳۹ ↔ ۴۹ · شهرستان ۴۸۵ ↔ ۴۸۳ · راهنما ۶۷ ↔ ۶۸ · property GSC افزوده ۱۲/۱۶ ولی داده از ۹/۲۹.
- **تنها شکاف بزرگ باقی‌مانده:** خزش HTML (G-01). گزینهٔ خودکار تازه: سرویس‌اکانت `gsc-arian-bot` Owner در GSC است → با کلید در Secrets می‌توان GSC را کامل کشید (G-11).

## ۲۰۲۶-۱۲-۳۰ | **🗺️ فاز ۰ + شروع فاز ۱ آنالیز کل سایت (جمع‌آوری بدون قضاوت)**

- **رودمپ ۴ فازی نوشته شد:** `docs/site-analysis/ROADMAP-0-100.md` (۰ آماده‌سازی، ۱ جمع‌آوری، ۲ تحلیل، ۳ گزارش/اولویت) + `PHASE-0-scope-and-access.md`، `PHASE-1-collection-plan.md`، `DATA-DICTIONARY.md`، `DATA-GAPS.md`، `LEGACY-QUALITY.md`، `README.md`.
- **دستهٔ اول داده (legacy) تحویل شد:** `data/site-audit/legacy/` — ۸ فایل (~۷۵۰KB): منابع ۹، رجیستری ۶۲۲ سطری (۳۸ ستون)، لینک‌چک ۹۲۵، مسیرهای صفحه ۷، KPI ۵۰، Drive Sheets ۱۱، Supabase ۱۱، Linear/Notion ۵. همه با `data_epoch/source_system/collected_at/data_date/validity`.
- **بذر Mapping:** `mapping/mapping_legacy_to_live_seed.csv` ۶۲۲ سطر (سمت legacy، `match_confidence=pending`) — بدون هیچ ادغام.
- **ابزار خزش آماده:** `tools/site-audit/crawl_site.py` (robots-aware، تأخیر ۱٫۵s، سقف ۳۰۰، خروجی inventory CSV + site_tree.json + sitemaps + robots + meta). در سندباکس خود دامنه در دسترس نیست — اجرا روی ماشین مالک.
- **تناقض‌های ثبت‌شده (نه رفع‌شده):** ۶۸۱ / ۶۷۴ / ۶۲۲ برای کل پست‌ها · جاذبه ۳۹ ↔ ۹۳ · `cm_imports` ۲ ↔ ۴.
- **قدم بعدی:** دریافت ZIP خزش (G-01) + CSV گوگل سرچ کنسول (G-03)؛ سپس فاز ۱-د Mapping/Diff و آمار بدون قضاوت.

## ۲۰۲۶-۱۲-۳۰ | **🔎 هم‌گام‌سازی حافظه (بدون تغییر محصول) — `hot.md` و `roadmap.md` ۱۲ نسخه عقب بودند**

- **وضعیت واقعی (از `SESSION-STATE.md` + `git log`):** شاخهٔ `arena/5c9c7631-s-a-1` روی `c477883` (merge PR #567)، درخت پاک؛ آخرین تحویل قالب **`2.55.40`** (۲۹ دسامبر — اصلاح توزیع عرض ستون در `sa-table-fit.js`).
- **زنجیرهٔ تحویل‌شدهٔ ۲۹ دسامبر (`2.55.28`→`2.55.40`):** فایل‌شدن retroactive مقالات RNK زیر «۱۰۰ رنکینگ»، قانون نهایی جدول‌ها + JS فیت، ستون مقاله/TOC، FAQ، دکمه‌های منابع/کارت‌های مرتبط، حذف قاب‌های موبایل و گاتر ۱۶px. همه به‌شکل دلتا/کامل در Drive با `.sha256`؛ **تأیید بصری مالک روی `2.55.36`–`2.55.40` باز است** و نصب زندهٔ `2.55.20`–`2.55.40` در حافظه ثبت نشده (آخرین نسخهٔ تأییدشدهٔ زنده: `2.55.19`).
- **`DEBT-22`:** متن `RNK-001..040` تحویل‌شده (**۴۰/۱۰۰**؛ بچ بعدی `RNK-041..050`)؛ انیمیشن تایپ **۶۰/۹۹** (بچ بعدی `RNK-061..070`).
- **قدم بعدی:** منتظر دستور مالک — یا چک بصری نسخه‌های `2.55.36`–`2.55.40`، یا بچ ۵ متن RNK. هیچ کار تازه‌ای خودسرانه شروع نمی‌شود.
- **درس (`PIT-03`):** `hot.md`/`roadmap.md` فقط پایان نشست به‌روز می‌شدند و ۱۲ نسخه عقب افتادند؛ از این پس **با هر تحویل نسخه** یک سطر در `hot.md` هم نوشته می‌شود.

## ۲۰۲۶-۱۲-۲۹ | **✅ قالب `2.55.27` — مقالات RNK موجود خودکار زیر «۱۰۰ رنکینگ» فایل می‌شوند**

- ایراد مالک: کلیک روی «۱۰۰ رنکینگ» به هاب برمی‌گشت و ۳۰ مقالهٔ اول پیدا نمی‌شدند (دستهٔ انتقالی بسته‌های ورود). مهاجرت یک‌بارهٔ `sa_topics_file_existing_rankings()` هنگام ارتقا + اصلاح قاعدهٔ انتشار؛ دستهٔ والد+۱۰۰ رنکینگ در صورت وجود مقاله ساخته و مقالات refile می‌شوند.
- دلتا `2.55.26→2.55.27` (`16kuPHXE9pNZs1daJk1DBEdbNlYv4x_RY`، SHA-256 `c5588b447c24f576e040ae69d308a9067a6fdfdd3729172ab57717254bd0633a`) در Drive؛ تست topics/hub/home-rails سبز.

## ۲۰۲۶-۱۲-۲۹ | **✅ قالب `2.55.26` — باکس «۱۰۰ رنکینگ» جای «مقالات و دانستنی‌ها» + تب/کارت در هاب رتبه‌بندی**

- صفحهٔ اول: باکس «مقالات و دانستنی‌ها» ← «۱۰۰ رنکینگ» (`front-page.php`؛ لینک آرشیو دسته پس از انتشار اولین RNK، پیش از آن هاب `#sa-100-rankings`). هاب `/rankings/`: تب نوار سریع + کارت دهم (خارج از رجیستری ۹ بخش).
- دلتا `2.55.25→2.55.26` (`12Ovmc_7SbGW85xuBASs_3Q_QSr_vL_9T`، SHA-256 `2087f142b4ee883386e79aafa6117b345bd29abe43d69300ea1549c8d7923906`) و ZIP کامل (`1unDaT127aN6Yv9n02DtoQVt7_OsjUTGW`) در Drive تحویل شد؛ تست‌های rankings-hub/home-rails/topics با PHP-WASM سبز.

## ۲۰۲۶-۱۲-۲۹ | **✅ تحویل زندهٔ قالب `2.55.25` — دلتای رسمی `2.55.24 → 2.55.25` («۱۰۰ رنکینگ» + مدل ۱٫۶)**

- مالک تأیید کرد زنده روی خط موازی تا **`2.55.24`** است (هرگز در Git نبود)؛ پس `2.55.22` این شاخه برای تحویل به **`2.55.25`** رفت. مبنای دلتا: ZIP کامل `2.55.20` درایو + زنجیرهٔ دلتاهای رسمی؛ همهٔ هش‌های old/new تطابق داشتند.
- دلتا `sa-delta-2.55.24-to-2.55.25.zip` (۴ فایل، `235,553 B`، SHA-256 `e95ca292b30086b297e17e99be543037fb1dfdadb9d35c6d9cbf14b4405f43e6`) در پوشهٔ `release-v2.55.20` (`1ydcKhfpBzABXvtsXCwFH2PnDC-LuIns1`) و پوشهٔ تحویل رسمی (`1RhEaDzKb_Yfq-ISNQnECuoZ_DT_FQ06O`)؛ ZIP کامل `2.55.25` (`1NLwGdc88Z2UMU0mxnbs5LX3tTtM_C7H5`، SHA `07950dbb26f1aafdceca460e769d93fedfff00f74ff63fc4f86934d0be00d10d`). نصب دستی مالک از «سرزمین آریان ← به‌روزرسانی پوسته» با هش جدا؛ دستهٔ خالی ساخته نمی‌شود (`2.51.1`).
- مخزن هم‌گام شد: نسخه `2.55.25`، ادغام سورس خط موازی (`breadcrumbs`/`content-2026`/`schema`/`article-zip` overlay)، `build.py`/`theme.patch` و baselineهای `2.55.24/25`؛ بازتولید `build.py` همان SHA را داد و `test_v01_and_build` سبز شد.

## ۲۰۲۶-۱۲-۲۹ | **🧩 زیردستهٔ «۱۰۰ رنکینگ» برای مقالات RNK ثبت شد — مدل داده ۱٫۶ / قالب ۲٫۵۵٫۲۲**

- `100-rankings` («۱۰۰ رنکینگ») فرزند مستقیم `rankings-iran` شد و هر ۱۰۰ اسلاگ `RNK-001..100` در `data/topics.php` زیر آن برنامه‌ریزی شدند؛ در کنار زیردسته‌های موضوعی رتبه‌بندی قرار می‌گیرد، نه دسته‌ای جدا و هم‌سطح.
- طبق قاعدهٔ `2.51.1` دستهٔ خالی زنده ساخته نمی‌شود؛ هنگام انتشار اولین مقالهٔ RNK همراه والد ساخته می‌شود. کانکتور وردپرس `invalid_site` بود و پل ایجنت دستهٔ تازه نمی‌سازد.
- گاردهای پایتون (`build_topics --check` و `check_new_goals`) پاس؛ گام بعد بچ پنجم `RNK-041..050` با `category_slug: 100-rankings`.

## ۲۰۲۶-۱۲-۲۹ | **✅ بچ چهارم متن مقالات رقابتی (`RNK-031..040`) تحویل شد — `DEBT-22` (خوشهٔ بازار کار و بیکاری)**

- **تحویل درایو (پوشهٔ `RNK-100-Publish-Ready`):**
  - `RNK-Batch04a-031-to-035.zip` (`1bi0qMv1qEejgR9e9Z1ohc3yyARlxjEOB`, `317,490 B`, SHA-256 `0851b0172e9a13b6770532d87f4942771d74824795842a5dc47a455254ceea22`)
  - `RNK-Batch04b-036-to-040.zip` (`1-j0MZeUx2PNusWmG0DY1cDW40WkgqQ86`, `297,841 B`, SHA-256 `df6b17d16066edc40a9c786ab3551165e6c911d659b661fd07a895530ebb31cc`)
  - `RNK-100-SEO-Schema-Clean-v4-Batch4.csv` (`1YJIxtbQQJXW1geLn45TfONO-MCtDE-N4`) — ردیف‌های ۰۳۱–۰۴۰: `PACKED_READY_FOR_WP` + `12/12 PASS`.
- **قالب:** عین بچ‌های ۱–۳ نسخهٔ v3 (`article.json` + `content.html` + `cover.webp` + `serp_thumb.webp` + `filter-report.json/.md`)؛ هر ۱۰ مقاله ۱۲/۱۲ فیلتر PASS؛ شمار واژه‌ها بین `1708` تا `2137` (هدف موضوع ± بازهٔ مجاز `−150..+400`).
- **منابع داده (فقط مخزن، صفر عدد ساختگی):** سرشماری ۱۳۹۵ (`rankings.php` + `rankings-irangeo.php` برای فارغ‌التحصیلان) برای ۰۳۱، ۰۳۲، ۰۳۴–۰۳۹؛ طرح آمارگیری نیروی کار تابستان ۱۴۰۵ (`rankings-lfs.php`) برای ۰۳۳ و نقطهٔ پایان ۰۴۰؛ جدول تغییر ۱۳۹۵→۱۴۰۵ در ۰۴۰.
- **تصاویر:** هر ۱۰ اینفوگرافی (۴ سایز) از بچ‌های تحویل‌شدهٔ قبلی؛ کنترل بصری هر ۱۰ featured سالم. ⚠️ در بچ اینفوگرافیک، محتوای ۰۳۱/۰۳۲ نسبت به `topics-100.json` جابه‌جا بود (۰۳۱=بالاترین/اسلام‌آباد غرب ۳۸٫۷٪) — در بیلدر تصویر هر مقاله بر پایهٔ موضوع خودش جفت شد (`IMG_PAIR_ID`) تا `IMG_SYNC` پاس شود.
- **ابزارها (مخزن):** `tools/ranking-articles/batch04_prose_a..e.py` + `build_batch04.py` + `assets-batch04/` (۴۰ WebP).
- **گام بعد:** بچ پنجم `RNK-041..050` (خوشهٔ بعدی در `topics-100.json`) با همین بیلدر/قالب.

## ۲۰۲۶-۱۲-۲۸ | **✅ قالب `2.55.14` زنده و تأییدشده (`2.55.13 → 2.55.14`) — هاب سبک `/rankings/` بدون نشت + پاک‌سازی `/iran-map/` + تیترها و کنتراست ✓**

- **تیترها:** `h2–h6` آبی سرمه‌ای (`#16233a`/`#1e2f47`) + خط عمودی کهربایی (`#d97706`) + بولد + رفع آکولاد باز `@media (max-width: 640px)` در `m3.css` + استثنای `h3.sa-step` و حالت شب + بازگرداندن رنگ سفید روی باکس‌های سرمه‌ای (`.bg-petrol` و `.sa-rank__banner`).
- **`/rankings/`:** هاب ۹ کارتی سبک + بستن کامل نشت مگاپِیج روی جست‌وجوی هر استان/شهر (`?lfs=lorestan` و … فقط کارت نتیجه + ۹ کارت پیشنهادی، بدون ۵۱۴ لینک دایرکتوری؛ حالت قدیمی فقط با `?sa_legacy=1`) + حفظ `rel="nofollow"` نسخهٔ `2.55.11/12`.
- **`/iran-map/`:** حذف بخش‌های شلوغ زیر نقشه (`#sa-filters`، `#kpis`، `#charts`، `#table`)، حفظ نقشهٔ ۲مرحله‌ای + اسکیمای `WebApplication`/`Dataset` + null-safe کامل `dashboard.js`.
- **`robots.txt` + SEO + ورزش:** مسدودسازی `/rankings/?*` و `/rankings/*/?*` برای `*` (با `Allow` برای `Googlebot`/`Bingbot`)، عنوان/متا/JSON-LD کامل `/rankings/` و ۹ فرزند، پورت ورزش `2.55.12` با `sa_sports_repair_done_25513`.
- **درایو (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`):** کامل `2.55.14` (`1R9mhU5d76Tm-KtMIBidIZJMD2ow-l-wV`, SHA `c94ec3df…`) · دلتای رسمی `sa-gp-delta/1` `2.55.13 → 2.55.14` (`1JKCugn_PsrpGi1OtRC9P_nviISa4XByD`, `370,977 B`, SHA `25f5ef7c…`). **همیشه دلتا را با `tools/gp-release/delta.py` بساز!**

## ۲۰۲۶-۱۲-۲۷ (پروژه جدید) | **⌨️ انیمیشن تایپ ۱۰۰ مقاله (`DEBT-22`) — Batch 1 (`RNK-001..010`) آماده ✓**

- **تنظیمات تأییدشدهٔ مالک:** ریتم آرام‌تر (`1.25s` / `1.75s`, ~`30s`) + صدای نرم‌تر و زیرتر کیبورد لپ‌تاپ (`4.2–6.8 kHz`, `mean -28.2 dB`) + تحویل به‌صورت **بچ‌زیپ ۱۰تایی**.
- **پوشهٔ مادر Drive (`RNK-Animated-Reels-Shorts`):** `1VmyTuTqYSCLgsAH9BdDGvgPBQxFiON_F`
  - **Batch 1 (`RNK-001..010`):** `1j55KZILXOx-gDs-LIbtp0Gg3rJu2nuA4` (`12.53 MB`, ۲۰ فایل, SHA `0c7f83c8…`)
  - **Batch 2 (`RNK-011..020`):** `1EYkmyUtObF488zuAeec9f0_CJQoA5yOX` (`13.51 MB`, ۲۰ فایل, SHA `e6bacbae…`)
  - **Batch 3 (`RNK-021..030`):** `1mnoOS6j-IaiEOnCYsQjDe67glYfuoIp1` (`12.56 MB`, ۲۰ فایل, SHA `8bb21eeb…`)
  - **Batch 4 (`RNK-031..040`):** `1TkanIHbaqaKoIeM3DwO_3FbyyVU1J6Lq` (`13.83 MB`, ۲۰ فایل, SHA `c88dbf23…`)
  - **Batch 5 (`RNK-041..050`):** `1HJnkEPMbyfhRweUebYSj4uo_xnFs_VzZ` (`12.66 MB`, ۲۰ فایل, SHA `2fedba10…`)
  - **Batch 6 (`RNK-051..060`):** `1jVbrIAx8kW1PiU7oY59RiE2rT1uMs78N` (`11.99 MB`, ۲۰ فایل, SHA `4dde4fea…`, شامل `thermal_spectrum`) — **۶۰/۹۹ کامل!**
- **ابزارها:** `synth_laptop_typing.py` · `render_ranking_anim.mjs` · `run_rnk_batch.py`. بعدی: **Batch 7 (`RNK-061..070`)**.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **🎬 انیمیشن فصل ۴ (`VS-33..VS-35`) — پوشهٔ اختصاصی + Reels/Shorts ✓**

- **قالب واحد:** `1080×1920` (`9:16`, `24fps`, `15s` H.264) برای Instagram Reels و YouTube Shorts + کاور PNG + کپشن IG + تیتر/هشتگ/توضیحات YouTube با لینک زندهٔ `sarzaminaryan.ir/province/<slug>/`.
- **سیاست تحویل مالک:** هر نوبت فقط لینک دانلود **بچ زیپ** از Drive فرستاده شود.
- **بچ‌زیپ‌های آماده (`1RHRpKtjdtWh1TVwK__tYaXVSZUq7JI9H`):**
  - Batch 1 (`VS-33..35`, S4): `1704YRXQwW2R3Jhg8mws9cCe6yumAUh4i` (`9.57 MB`, SHA `fdb6d01e…`).
  - Batch 2 (`VS-30..32`, S3): `1QXTd-HjKpQv_k12-m5CSD7t-p51v5sZc` (`9.49 MB`, SHA `aea1274f…`).
  - Batch 3 (`VS-27..29`, S2): `15ExTh5SKKwJpyxLuTj8k2G9uuyi5P8iw` (`9.54 MB`, SHA `34b4b712…`).
  - Batch 4 (`VS-24..26`, S1): `1HxBsB81QTRiX4f3gYufGBBf-DB_BCjPo` (`9.52 MB`, SHA `9ac19fcc…`) — **۱۲/۱۲ ابردربی کامل شد!**
  - Batch 5 (`VS-19..23`, ۵ دوئل): `1-JYW2yyEhpedj4duz3fuaKL_Qb1R61xK` (`16.06 MB`, SHA `e4b0eefd…`).
  - Batch 6 (`VS-16..18`, ۳ دوئل): `1YKw4H_h7h8C8lUZYkqInkyf6ymoejH7e` (`9.55 MB`, SHA `b7169979…`).
  - Batch 7 (`VS-13..15`, ۳ دوئل): `1oKMZvqmTZSTlhgCc9GkmCxEIhpwTtHg2` (`9.39 MB`, SHA `a88899b1…`).
  - Batch 8 (`VS-10..12`, ۳ دوئل): `1KuapEpGEOkeHQfEz908uU6MCZyMWUIAh` (`9.45 MB`, SHA `2c7f33ed…`).
  - Batch 9 (`VS-07..09`, ۳ دوئل — فینال!): `1tCMOXGTxQdmk2xa6cWCNvOMjRQe3K3pV` (`9.83 MB`, SHA `d439a22a…`).
  - **✅ ۲۹/۲۹ دوئل GoT v3 کامل شد (`9` بچ‌زیپ · `116` فایل · `92.39 MB`).**
- **مولد پکیج متن ۲۹ دوئل:** `tools/infographics/build_anim_social_packs.py`.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **🎬 پایلوت انیمیشن دوئل `VS-33` (تهران vs مازندران — منتظر تأیید) ✓**

- **موتور:** `tools/infographics/render_versus_v3_anim.mjs` (`SVG + Sharp + FFmpeg`، `1080×1920`, `24fps`, `15s`, `2.22 MB` MP4).
- **Drive (`1cQMvTFkajMw39AWNCku5Kyp-9SOtmuQi`):** MP4 **`1d-pBhHRm3tJeojuewWc1RuYAJhLEpm0K`** + ۴ کی‌فریم PNG + راهنمای ابزار و موسیقی مجاز (`docs/VERSUS-ANIMATION-AND-MUSIC-GUIDE.md`).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **📘 پلی‌بوک اجرا + تقویم و کپشن‌های کامل `VS-01..VS-35` ✓**

- **`docs/VERSUS-DUEL-PLAYBOOK.md`** (Drive `19KITNPTzB96Ih9mkcxglnxVAASi2uZxj`) — راهنمای ۱۲مرحله‌ای کامل، ابزارها/کانکتورها، جدول ۳۱/۳۱ نشان و پالت خاندان‌ها، تله‌های داده.
- **`content-catalog/ranking-articles/VERSUS-PUBLISH-CALENDAR-AND-CAPTIONS.md`** — تقویم ۱۲ هفته‌ای (`2027-01-02` تا `2027-03-22`) + کپشن اینستاگرام/تلگرام/استوری/Alt-text هر ۳۵ دوئل با اعداد واقعی.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **⚔️ بچ ۱۱ اَبَردربی‌های فصل ۴ (`VS-33`..`VS-35`, ۲۴ WebP, GoT v3) ✓**

- **همگی `۴–۳` بدون تساوی (`budget_fails=[]`):** `VS-33` تهران vs مازندران · `VS-34` هرمزگان vs آذربایجان غربی · `VS-35` کرمان vs سمنان.
- **Drive (`1gUtM4BGqah_GQvVK-vAGw05kQnNRVQhp` — ۷/۷):** ZIP **`1jlF65NCxrNqCkwreueGORceyqwhx5HTj`** (`1,014,038 B`, SHA `a33ca00a…`) + ۶ PNG.
- **کل `DEBT-23`:** **۳۵ دوئل / `۳۱/۳۱` استان همگی در GoT v3 / `۲۶۸` WebP!**

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **👑 بچ ۱۰ اَبَردربی‌های فصل ۳ (`VS-30`..`VS-32`, ۲۴ WebP) — ۳۱/۳۱ در GoT v3! ✓**

- **همگی `۴–۳` بدون تساوی (`budget_fails=[]`):** `VS-30` مازندران vs یزد (`0.823/0.824`!) · `VS-31` کرمانشاه (طاق‌بستان) vs خراسان جنوبی · `VS-32` گیلان vs سمنان.
- **Drive (`1nGrtkW7vsoPGzcys1g3PWRZ54G9fkBYl` — ۷/۷):** ZIP **`1iHNCUIBCe0_BF-kuz77IeOFCi5f4J2As`** (`1,001,172 B`, SHA `f6483a33…`) + ۶ PNG.
- **کل `DEBT-23`:** **۳۲ دوئل / `۳۱/۳۱` استان همگی در GoT v3 / `۲۴۴` WebP!**

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **⚔️ بچ ۹ اَبَردربی‌های فصل ۲ (`VS-27`..`VS-29`, ۲۴ WebP, GoT v3) ✓**

- **۳ اَبَردربی فصل ۲ (`budget_fails=[]`, ۷ شاخص با ورزش):** `VS-27` خراسان رضوی vs یزد **`۳–۴`** · `VS-28` خوزستان vs آ. شرقی **`۴–۳`** · `VS-29` اصفهان vs فارس **`۵–۲`**.
- **Drive (`11WVezm6z0_F7yPXJDcx8hSS_RCuW-N3j` — ۷/۷):** ZIP **`19_mm9tx10fttH7eHxCL8U_GDZySvVUnA`** (`1,009,342 B`, SHA `6c7a6cac…`) + ۶ PNG.
- **کل `DEBT-23`:** **۲۹ دوئل / ۳۱ از ۳۱ استان / ۲۲۰ WebP!**

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **⚔️ بچ ۸ اَبَردربی‌های فصل ۱ (`VS-24`..`VS-26`, ۲۴ WebP, GoT v3) ✓**

- **۳ اَبَردربی (۷ شاخص ثابت یکپارچه با ورزش, `budget_fails=[]`):** `VS-24` خوزستان vs کرمان **`۴–۳`** · `VS-25` آ. شرقی vs خراسان رضوی **`۳–۴`** · `VS-26` تهران vs فارس **`۵–۲`**.
- **Drive (`17Qw5rTfauFtoLFKgvo8QT6tN7HAuz5S3` — ۷/۷):** ZIP **`1Z3zKZ77w-FAr7YeEHAXROUzUXbikYodb`** (`1,010,507 B`, SHA `022f652d…`) + ۶ PNG.
- **کل `DEBT-23`:** **۲۶ دوئل / ۳۱ از ۳۱ استان / ۱۹۶ WebP!**

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **🏆 فینال بزرگ بچ ۷ (`VS-19`..`VS-23`، ۴۰ WebP، بازگشت `تنوع ورزشی`) — ۳۱/۳۱ استان کامل شد! ✓**

- **دستور مالک:** بازگشت `sports_diversity` (`county-sports.csv`) → تکمیل **۳۱ از ۳۱ استان ایران** در قالب **GoT v3** با **۱۰۰٪ داده واقعی** (`VS-19` خراسان جنوبی vs قزوین `۴–۳` · `VS-20` چهارمحال و بختیاری vs کهگیلویه و بویراحمد `۴–۳` · `VS-21` قم vs ایلام `۴–۳` · `VS-22` خراسان شمالی vs زنجان `۴–۳` · `VS-23` کردستان vs البرز `۳–۴`).
- **Drive (`148M7IfF4VcxNMcHtO3AMCk_y6dp0raHh` — ۱۱/۱۱):** ZIP **`1vjxuMc-hJxCET0P58o894GQv_4AkdfJn`** (`1,692,197 B`, SHA `4c01b023…`) + ۱۰ PNG.
- **وضعیت کل `DEBT-23`:** **کامل شد — ۲۳ دوئل / ۳۱ از ۳۱ استان / ۱۷۲ WebP!**

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **بچ ۶ دوئل استانی v3 (`VS-16`..`VS-18` — ۲۱/۲۱ استان دارای قدمت در GoT v3، همگی ۴–۳، ۲۴ WebP) ✓**

- **بچ ۶ (`16.9–62.3 KB`, `budget_fails=[]`, ۱۰۰٪ داده واقعی):** `VS-16` آ. شرقی (`Targaryen`) vs گیلان (`Tyrell`) **`۴–۳`** · `VS-17` لرستان (`Lannister`) vs آ. غربی (`Arryn`) **`۴–۳`** · `VS-18` گلستان (`Baratheon`) vs هرمزگان (`Martell`) **`۴–۳`**.
- **آپدیت‌های تازه ۱۴۰۵:** آ. غربی `107` (قبلاً `102`) و گلستان `74` (قبلاً `77`).
- **Drive (`1ZQDID-sn-a6SCWxS-bkdhgKUf2knXKty` — ۷/۷):** ZIP **`1GPXj8M01ipUmc64NvY6APchYhETf5ShA`** (`1,023,338 B`, SHA `c75c8b99…`) + ۶ PNG.
- **پوشش کل `DEBT-23`:** **۱۸ دوئل / ۲۴ استان متمایز / ۱۳۲ WebP / `۲۱/۲۱` استان دارای قدمت در GoT v3!**

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **بچ ۵ دوئل استانی v3 (`VS-13`..`VS-15` — دربی‌های تمام‌ستاره، همگی ۴–۳، ۲۴ WebP) ✓**

- **بچ ۵ (`16.0–60.8 KB`, `budget_fails=[]`, ۱۰۰٪ داده واقعی هر ۷ شاخص ثابت جدید):** `VS-13` تهران (`Targaryen`) vs اصفهان (`Arryn`) **`۴–۳`** · `VS-14` فارس (`Lannister`) vs یزد (`Baratheon`) **`۴–۳`** · `VS-15` خراسان رضوی (`Tyrell`) vs کرمان (`Martell`) **`۴–۳`**.
- **Drive (`1oP7WhDmHjVfTpUFIgvh3-eSqeQ_4tGVN` — ۷/۷):** ZIP **`13XLeXeHBIkls7Y8qxz1pctsPbj6w-hOD`** (`990,609 B`, SHA `a07a754e…`) + ۶ PNG (`01..06`).
- **پوشش کل `DEBT-23`:** **۱۵ دوئل / ۲۴ استان متمایز / ۱۰۸ WebP**.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **بچ ۴ دوئل استانی v3 (`VS-10`..`VS-12`, ۲۴ WebP GoT) + جایگزینی `اصالت و دیرینگی` ✓**

- **تغییر ۷ شاخص ثابت مالک:** `اصالت و دیرینگی (antiquity_province.json)` جایگزین `تنوع رشته‌های ورزشی` شد (۶ شاخص دیگر + `HDI` ثابت).
- **بچ ۴ (`15.6–61.7 KB`, `budget_fails=[]`):** `VS-10` سمنان (`Targaryen`) vs البرز (`Arryn`) `۵–۲` · `VS-11` مرکزی (`Lannister`) vs زنجان (`Baratheon`) `۵–۲` · `VS-12` سیستان و بلوچستان (`Martell`) vs ایلام (`Tyrell`) `۴–۳`.
- **Drive (`13ii6ZruNi8VM3g-moAlKEQZ692bYOCXz` — ۷/۷):** ZIP **`1oc5XGaalRnkTmnUUANgePwLCyAKPTUow`** (`994,118 B`, SHA `fe95319c…`) + ۶ PNG (`01..06`).
- **ممیزی `antiquity`:** ۲۱ استان دارای مقدار، ۱۰ استان `None`. پوشش کل: **۱۲ دوئل / ۲۴ استان / ۸۴ WebP**؛ ۷ استان باقی‌مانده همگی `antiquity = None` دارند و منتظر تصمیم مالک هستند.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **هدف جدید `DEBT-23` + دوئل استانی v3 (`VS-07`..`VS-09`, قالب GoT، ۲۴ WebP) ✓**

- **هدف جدید (`DEBT-23`):** کمپین مداوم دوئل‌های ۳۱ استان در ردیف ۳۱ دفترکل (`1QB3A-D_b7iStQreyAO04Pptl-8n3TcRHMC33YZc3Ofs`) و **`content-catalog/ranking-articles/VERSUS-CAMPAIGN-ROADMAP.md`** (۹ دوئل / ۱۸ استان پوشش‌داده‌شده / ۶۰ WebP؛ باقی‌مانده: ۱۳ استان تازه + دربی‌های بین‌منطقه‌ای).
- **موتور v3 (`tools/infographics/render_versus_v3.mjs`):** پرچم‌های نبرد Game of Thrones با لبهٔ شعله‌ای/سوخته ارگانیک، `Cinzel-Black 900`، شمشیر متقاطع، نشان `VS`؛ اینفوگرافی آمار ۷ شاخص با عدد خالص + برندهٔ سبز زمردی (`#34d399`) بدون جمع کل/تاج/CTA.
- **بچ ۳ (`VS-07` مازندران vs خوزستان `۳–۳–۱` · `VS-08` بوشهر vs هرمزگان `۳–۴` · `VS-09` همدان vs اردبیل `۴–۲–۱`):** `15.4–64.5 KB`، ۰ تخطی بودجه. حسابرسی: `versus-batch3-sources.json`.
- **Drive (`1cwOtkdy7XxQfh9cWLxt4V3Rkn5rHQswM`):** ZIP همگن `fixed7` (**`1VrDpjuJ-RTMhChGrV-l5ZxKz_4JwID6Q`**, `1,007,457 B`, SHA `ddc87df6…`) + **۷/۷ کامل** PNGها (`06`: `1IlalHQFg3Idq4QUzoY_vVzP2mIkvWhvW`، `04-FIXED7`: `1YSQsEQU5sserpHe6P1CATaTVurvx5-KA`).
- **۷ شاخص ثابت دائمی (قفل‌شده ۲۰۲۶-۱۲-۲۷):** میراث و آثار جهانی · آزادراه و بزرگراه (کیلومتر) · نرخ سواد (درصد) · پزشک (در ۱۰ هزار نفر) · کتابخانه عمومی (ثابت) · تنوع رشته‌های ورزشی · شاخص توسعه انسانی (HDI).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **سری دوئل استانی v2 (`VS-04`..`VS-06`): ۲۴ WebP بافت‌دار و بی‌طرف ✓**

- **موتور v2:** `tools/infographics/render_versus_v2.mjs` + `versus_v2_data.py` + `versus-v2-data.json` + حسابرسی `content-catalog/external-verified/versus-batch2-sources.json`.
- **قاعده ثابت مالک:** هر بار ۳ دوئل × ۲ تصویر (کاور گرافیکی با نمادهای خطی + اینفوگرافی ۷ شاخص) × ۴ سایز = ۸ WebP/دوئل (۲۴ WebP/بچ)؛ بافت‌دار دو رنگ متضاد؛ نشان `VS` متمایز؛ هر دو استان یک فرمت/سایز/رنگ؛ **بدون زیرنویس برنده، بدون امتیاز کل، بدون نشان `✓`/`−`**.
- **سری دوم:** `VS-04` لرستان vs کرمانشاه · `VS-05` آ. شرقی vs آ. غربی · `VS-06` گیلان vs گلستان — Drive **`1Ub32bKYzj3U7rIuseG5Qn2GoW8NXWaQX`** (`1,322,063 B`، SHA `66102007…`، `18.7–91.6 KB`، WCAG `13.16–17.70:1`).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **سری دوئل استانی (`VS-01`..`VS-03`): ۱۲ WebP مینیمال/بولد تحویل شد ✓**

- **موتور جدید:** `tools/infographics/render_versus.mjs` + `versus_data.py` + `versus-data.json` + حسابرسی منابع `content-catalog/external-verified/versus-batch1-sources.json`.
- **۳ دوئل نزدیک (۷ شاخص: قدمت، میراث، جاده، سواد، پزشک، کتابخانه، ورزش):** `VS-01` تهران **۴—۳** اصفهان (تیره) · `VS-02` فارس **۵—۲** خراسان رضوی (تیره) · `VS-03` یزد **۳—۴** کرمان (روشن). برنده نهایی به انتخاب مخاطب.
- **QA & Drive:** `15.0–73.2 KB`، WCAG `7.24–17.85:1`، Drive **`1H_zrCASfotgmGXN7OvHgFsXGCQ1TaIfl`** (`599,041 B`، SHA `c0ce416f…`). فقط تصویرمحور (بدون مقاله).

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **اینفوگرافیک اول (`DEBT-22`): ۹۹/۱۰۰ مقاله (۳۹۶/۴۰۰ WebP — بچ ۷ تأییدشده با ۲ منبع ✓)**

- **بچ ۱–۶ (`360` WebP):** `1cyAP4…` / `1Ntys_6…` / `1ZEEBol…` / `1EBG6t7…` / `1y81aP4…` / `1rSg7pK…` (۱۰۰٪ `READY_IN_DB`).
- **بچ ۷ (`36` WebP — `glass3d`، ۹ مقالهٔ بیرونی ۲منبعی):** `RNK-030, 048, 049, 085, 086, 087, 088, 089, 090` — Drive **`1vHcEj9_sDZkIDXHzwL96TY0UNoh2YFaH`** (`1,402,838 B`، SHA `ff576118…`) — PASS (`14.1–67.8 KB`, WCAG `7.45–17.85:1`, ۰ هشدار). فایل حسابرسی: `content-catalog/external-verified/batch7-verified-sources.json`.
- **`RNK-084` صادقانه متوقف شد:** هیچ جدول رسمی واحد نرخ کل جرم شهری در ایران وجود ندارد (تأیید `tabnak.ir` + `akharinkhabar.ir`)؛ بدون ۲ منبع مستقل اینفوگرافیک ساخته نشد.
- **باقی‌مانده:** تصمیم مالک روی `RNK-084`، اجرای `seed_supabase.sql` در Supabase، و آغاز **نگارش متن مقاله‌ها**. قالب زنده `2.55.10` بدون تغییر.

## ۲۰۲۶-۱۲-۲۷ (ادامه) | **اینفوگرافیک اول (`DEBT-22`): ۹۰/۱۰۰ مقاله (۳۶۰/۴۰۰ WebP — ۱۰۰٪ `READY_IN_DB` ✓)**

- **بچ ۱–۵ (`280` WebP):** درایو `1cyAP4…` / `1Ntys_6…` / `1ZEEBol…` / `1EBG6t7…` / `1y81aP4…`.
- **بچ ۶ (`80` WebP — `glass3d`، ۲۰ مقالهٔ پایانی `READY_IN_DB`):** `RNK-018, 019, 020, 040, 047, 050, 058, 060, 064, 067, 074, 077, 078, 079, 080, 091, 094, 098, 099, 100` — Drive **`1rSg7pK1i6SJHg1cCY3HmIjiHoYmaer-v`** (`3,271,156 B`، SHA `fbcbfb03…`) — PASS (`13.7–69.5 KB`, WCAG `6.09–17.66:1`, ۰ هشدار).
- **باقی‌مانده:** ۱۰ موضوع نیازمند دادهٔ بیرونی/تکمیلی (`1 PARTIAL_DATA` + `9 EXTERNAL_DATA_NEEDED`) و نگارش متن مقاله‌ها. قالب زنده `2.55.10` بدون تغییر.

## ۲۰۲۶-۱۲-۲۷ | **چرخش راهبردی مالک: ۱۰۰ مقالهٔ رقابتی و رتبه‌بندی (`DEBT-22` — تنها بدهی اصلی باز)**

- **تصمیم مالک:** توقف کار روی تک‌جاذبه‌ها (`DEBT-06` ← `SUPERSEDED / PARKED`). تمرکز کل سایت روی **رتبه‌بندی و مقایسهٔ استان‌ها و شهرستان‌ها** با مقالات رقابتی اختصاصی.
- **تحویل ۱۰۰ موضوع سئوشده (`RNK-001`–`RNK-100`):** `90 READY_IN_DB` / `1 PARTIAL_DATA` / `9 EXTERNAL_DATA_NEEDED` · `49 استان / 42 شهرستان / 9 ترکیبی` · `P1: 47 / P2: 33 / P3: 10 / P4: 10` · میانگین `1,836` واژه (`183,650` کل) · سقف متاتایتل `61` و متادسکریپشن `123` · ۱۰۰٪ حضور دقیق کلیدواژهٔ اصلی در لید.
- **ذخیره‌سازی و لینک‌ها:**
  - مخزن: `content-catalog/ranking-articles/` (`topics-100.csv`, `topics-100-fa.csv`, `topics-100.json`, `README.md`, `seed_supabase.sql`).
  - شیت مستقل ۱۰۰ ردیف کامل: `1KtqpGevo4Uiki8txRg7g3qrgwmB5OOcex-5VFsIWC7Y`.
  - دفترکل `1QB3A-D_b7iStQreyAO04Pptl-8n3TcRHMC33YZc3Ofs`: `DEBT-06` پارک شد، `DEBT-22` به‌عنوان **تنها بدهی اصلی باز** ثبت شد، تب `۱۰۰_مقاله_رقابتی` پر شد.
  - Supabase `yesseutgyatmxsaswghb`: جدول `public.ranking_article_topics` (RLS فعال) + اسکریپت `seed_supabase.sql` آمادهٔ اجرای یک‌کلیک در SQL Editor.
- **تنها کار باقی‌مانده:** تولید متن و تصویر شاخص ۱۰۰ مقاله طبق ترتیب انتخابی مالک (`2.55.10` بدون تغییر کد/قالب).

## ۲۰۲۶-۱۲-۲۶ | **`DEBT-05` بسته شد ✓ — تصاویر شاخص طبیعت محوشده برای دورود (`516`) و آسیاب خرابه (`8086`)**

- دو تصویر شاخص `WebP 800×600` با پس‌زمینهٔ طبیعت محوشده و نام فارسی (`Vazirmatn Bold`) در مرکز ساخته، بررسی دیداری، در مخزن ثبت (`472ac5a`، PR #559) و در Drive (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`) آپلود شدند: `dorud.webp` (`12,484 B`، `1KsE3rhXeSuYpxLnRsnc8MBAhALUXuy3H`) و `asiab-kharabe-waterfall-jolfa.webp` (`15,580 B`، `1Fo7vTOoUNg35jUB5UxhoCzEx4NSiIcmh`).
- CI کامیت `472ac5a` همگی سبز: `52078589637` (`Protect Critical Files`)، `52078589632` (`Build gates` PR)، `52078582646` (`Build gates` push). به دستور مالک `DEBT-05` در شیت `دفترکل_بدهی_سئو` بسته شد (`RESOLVED`).
- **بدهی P1 بعدی:** **`DEBT-06`** (غنی‌سازی ۸ جاذبهٔ شاخص زیر ۶۰۰ واژه).

## ۲۰۲۶-۱۲-۲۶ | **زنده: `2.55.10` نصب شد ✓ — `DEBT-01` بسته شد + اصلاح جزئی `DEBT-21`**

- مالک نصب **`2.55.10`** روی سایت زنده و بسته‌شدن **`DEBT-01`** را تأیید کرد. CI کامیت `c5963ec` (PR #559) کاملاً سبز: `52021188342` (`Protect Critical Files`)، `52021188335` (`Build gates` PR)، `52021182640` (`Build gates` push).
- **`DEBT-01` ✅ بسته:** ۵ نگاشت ۳۰۱ بدون زنجیره در `data/redirects.php` (`1298` درگزین: `/city/hamadan/` → `/city/hamedan/`؛ `1942` تفت: `abarkuh-city`، `ashkezar-city`، `mehriz-city`، `yazd-city` → نامک کانونی منتشرشده) + بازنویسی خودکار `href` داخل `the_content` + گارد در `tests/test-trust-bundle.php`.
- **`DEBT-21` (جزئی) ✅:** `white-space: nowrap` روی `.sa-rank-method__table td code` در `assets/css/rankings.css`.
- درایو (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`): دلتا `2.55.9→2.55.10` (`1kjX5bPST_rsioQnqKGOr3l-or6njVha7`، `a596e707…`)، کامل `2.55.10` (`18HiIT2b8BeULwVJFQFdvnkMNgzuzUWZY`، `89589546…`).
- وضعیت بدهی‌ها: `DEBT-03` ✅ (کد) | `DEBT-04` ⏸ (پارک به‌دلیل تحریم گوگل/بینگ) | `DEBT-05` ✅ (بسته شد، کامیت `472ac5a`) | بعدی: **`DEBT-06`** (۸ جاذبهٔ شاخص زیر ۶۰۰ واژه).

## ۲۰۲۶-۱۲-۲۶ | **قبلی: `2.55.9` — قلاب رتبه‌بندی و مقایسه + اصلاحات سئوی SERP موبایل**

- مالک نصب **`2.55.9`** روی سایت زنده را تأیید کرد (سازگار با `2.55.7` ترین‌ها؛ `inc/tarin-ha.php` و `assets/css/tarin-ha.css` دست‌نخورده). CI کامیت `89053a8` (PR #559) کاملاً سبز: `52006051278` (PR)، `52006051295` (Protect Critical Files)، `52006045986` (push).
- فعال روی زنده: `sa_seo_ranking_hook()` / `sa_seo_city_rank_description()` / `sa_seo_province_rank_description()` + تیتر و آرشیوهای رتبه‌بندی (۴۳ استانی / ۲۵ شهرستانی، ۳۱ استان، ۴۲۹ شهرستان) + `data-nosnippet` روی TOC + `WebSite.alternateName` و حذف دامنهٔ خام + `sa_schema_image()` / `WebPage.primaryImageOfPage` / `og:image:type` + حذف سراسری `sa_noindex=1` از همهٔ زیرنقشه‌های XML (`DEBT-03`).
- بعدی: پاک‌سازی کش LiteSpeed/Cloudflare، Request Indexing در GSC، پایش CTR، و پیگیری بدهی‌های باز (`DEBT-01`، `DEBT-04`، `DEBT-05`).

## ۲۰۲۶-۱۲-۲۵ | **دو اکسپورت Enhancements سرچ کنسول هر دو سبز (Breadcrumbs + Subscribed Content)**

- Breadcrumbs: Invalid همیشه صفر، Valid ‏۱←۱۲۷ (۸ اکتبر تا ۲۳ دسامبر) — BreadcrumbList یکدست قالب.
- Subscribed Content: از ۱۶ دسامبر ۱۹ صفحه — `isAccessibleForFree` اسکیمای Article (فاز ۷) پس از نصب‌های میانی دسامبر شناسایی شد؛ برای سایت رایگان خنثی.
- سند تحلیل: `docs/live-site/gsc-enhancements-2026-12-25.md`. سبز بودن Enhancements ربطی به ایرادهای Pages/ایندکس ندارد.

## ۲۰۲۶-۱۲-۲۵ | **زنده 2.55.5 تأیید شد؛ 2.55.6: کارت‌های رتبه‌بندی + هدر/جستجو/فیلتر ورزش**

- جاب 08 سبز: رتبه‌بندی و لینک دسکتاپ روی زنده کار می‌کنند؛ /sports/tehran/ هنوز 301 (فرزندی‌شدن یتیم‌ها انجام نشده — تعمیر در 2.55.6 سخت‌گیرانه شد، تشخیص قطعی با جاب 09).
- به فرمان مالک جدول رتبه‌بندی ← کارت هر استان (۳ ستون دسکتاپ/۱ ستون موبایل، امتیاز کهربایی)؛ `page-sports.php` هدر + جستجوی سریع + فیلتر لیگ مثل هاب‌های استان/شهرستان.
- دلتای 2.55.5→2.55.6 آماده (۹ فایل، `f11571f4…`) — آپلود درایو پس از merge.
- جاب 09 تأیید کرد تهران هنوز یتیم است؛ تحویل درایو: دلتا `1r-syw8X5wKJ-amH8gil44HcAJSJ-U1Vw`.

## ۲۰۲۶-۱۲-۲۵ | **ورزش ایران 2.55.5: رتبه‌بندی استانی + سئوی اختصاصی + لینک دسکتاپ؛ زنده هنوز 2.55.3**

- علت دیده‌نشدن ورزش روی سایت: قالب زنده 2.55.3 است (جاب 06) و 2.55.4 نصب نشده — مالک فقط باکس شهرستان‌ها را دیده. 2.55.5 دلتای مستقیم 2.55.3→2.55.5 دارد (۱۱ فایل، `8c67a08f…`) + پشتیبان 2.55.4→2.55.5.
- هاب /sports/ جدول رتبه‌بندی ۳۱ استان گرفت (امتیاز چاپ‌شده کنار جدول، فقط verified)؛ برگه‌های استانی بی‌والد جاب 04 تا پیش از فرزندی‌شدن هم لینک واقعی‌اند.
- سئوی اختصاصی: عنوان/توضیح ویژه + اسکیمای CollectionPage/ItemList هاب و WebPage استان؛ متای انتشار فقط در خلأ بذر می‌شود. نوار دسکتاپ آیتم شرطی «ورزش ایران» گرفت (بعد از گنجینه)؛ فوتر dedupe.
- جاب 07 فقط‌خواندنی پس از merge از main: ping + پروب نشانگرهای پیش‌از‌نصب. وریفای پس از نصب مالک با جاب دوم.
- **تحویل و پروب:** دلتای 2.55.3→2.55.5 درایو `10myipGL0sjbIVXnjPul7GexcRrC8yHLb` (+پشتیبان و ZIP کامل)؛ جاب 07 پیش‌از‌نصب سبز (زنده 2.55.3، رتبه‌بندی غایب، /sports/tehran/ ‏301). پس از نصب مالک → جاب 08 وریفای از main.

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

## ۲۰۲۶-۱۲-۲۴ | GA4 روش الف روی قالب 2.55.1 — در انتظار نصب دستی مالک

- `inc/analytics.php`: تگ gtag.js با `G-VVY5879ZFG` در `wp_head` (اولویت ۵) همهٔ صفحات؛ بدون GTM؛ کانتینر ممنوع و IDهای قدیمی در کل سورس قالب صفر (گارد `tests/test-analytics.php` در CI سبز). PR ‏#540 ادغام شد؛ baseline `2.55.1.json` (۶۰۷ فایل).
- درایو: دلتای 2.55.0→2.55.1 (۴ فایل، `1Sv8SbaLCwrvFhDJjxxgC6TYSMXdWjTuO`)، دلتای پشتیبان 2.53.0→2.55.1 (۱۸ فایل، `1FQ5RZcFxcjsSKhKKJllLYnB_wJSHZ5Aw`)، ZIP کامل (`1W9N2IY6OFXFO9WuDOC-OFl1Gfxm00qEP`). زنده هنوز 2.53.0 (نصب 2.55.0 ایجنتی روی پشتیبان منقطع شد — نتیجه `40cf11b`)؛ با دلتای پشتیبان مالک مستقیم به 2.55.1 می‌رود. پس از نصب: کش LiteSpeed/Cloudflare، grep شناسهٔ تازه و نبود قدیمی‌ها، Realtime GA4؛ جاب انتشار ورزش `20261223-02` فقط پس از نصب.

## ۲۰۲۶-۱۲-۲۴ | فاز عمیق استان‌ها: البرز، فارس، گیلان

- البرز: ۳ باشگاه + ۱ بازیکن متولد کرج (کریمی) + ۲ رکورد نیازمند تأیید (`alborz-*.csv`)؛ تیم لیگ برتر ندارد، سایپا از ۱۳۹۴ برگشته تهران. فارس: ۴ باشگاه + ۴ متولد (پیروانی‌ها و روانخواه) + ۳ رکورد (چوپان سپیدان، فرخی شیراز، کشتکار داراب) (`fars-*.csv`). گیلان: ۹ باشگاه + ۳ متولد رشت/خمام + ۴ رکورد (نامجو، هادی‌پور، رهبری، آقامیرزایی) (`gilan-*.csv`)؛ تیمی در آزادگان ندارد. فایل یکپارچه: ۱۰۸ باشگاه (۱۸/۱۶/۷۴)، county-sports ۵۸۶ سطر در ۹۱ شهرستان، کاندیداها ۱۸؛ نگهبان سبز. راهنمای Docs به‌روزرسانی شد؛ انتشار سایت هنوز ممنوع.

## ۲۰۲۶-۱۲-۲۴ | فاز عمیق استان‌ها: خوزستان، آذربایجان شرقی، خراسان رضوی

- خوزستان: ۱۳ باشگاه + ۵ بازیکن متولد استان + ۱۱ رکورد (`khuzestan-*.csv`)؛ پنج شهر المپیک پاریس ۲۰۲۴ (بهبهان، دزفول، اندیمشک، ایذه، گتوند)؛ نفت اهواز و شهرداری بندرماهشهر از کاندیداها ارتقا یافتند. آذربایجان شرقی: ۷ باشگاه + ۵ بازیکن تبریزی + ۶ رکورد (`east-azerbaijan-*.csv`)؛ کاراگستر شبستر (خرید امتیاز مس سونگون)، رخش خودرو ارتقا یافت. خراسان رضوی: ۶ باشگاه (همهٔ سطوح پایین/منحل؛ در ۱۴۰۵–۱۴۰۶ تیم ملی فوتبال ندارد) + ۲ بازیکن مشهدی + ۴ رکورد (`razavi-khorasan-*.csv`). فایل یکپارچه: ۱۰۲ باشگاه (۱۸/۱۶/۶۸)، county-sports ۵۷۶ سطر در ۸۶ شهرستان، کاندیداها ۱۸؛ نگهبان سبز. راهنمای Docs با سه بخش جدید به‌روزرسانی شد؛ انتشار سایت هنوز ممنوع.

## ۲۰۲۶-۱۲-۲۴ | فاز عمیق استان‌ها: تهران و اصفهان

- تهران: ۱۹ باشگاه با معرفی + ۱۳ بازیکن متولد تهران + ۱۷ رکورد ورزشی (`content-catalog/sports/provinces/tehran-*.csv`)؛ لیگ برتر فقط ۳ تیم تهرانی. اصفهان: ۷ باشگاه + ۲ بازیکن متولد استان + ۱۴ رکورد (`isfahan-*.csv`)؛ سپاهان ب، ذوب‌آهن ب و رضوانی از کاندیداها به باشگاه تأییدشده منتقل شدند. فایل یکپارچه: ۹۹ باشگاه (۱۸/۱۶/۶۵)، county-sports ۵۶۳ سطر، کاندیداها ۲۱؛ نگهبان سبز. تصحیح مهم: سوریان متولد شهرری است. راهنمای Docs با هر دو بخش به‌روزرسانی شد؛ انتشار سایت هنوز ممنوع.

## ۲۰۲۶-۱۲-۲۴ | دور نخست ورزش شهرستان‌ها + ۲.۵۴.۱

- فوتبال: ۹۴ باشگاه (از ۶۵) با `county_slug`؛ ۲۷ استان پوشش‌دار؛ ۴ استان بدون باشگاه فوتبال ملیِ تأییدشده (کردستان، چهارمحال و بختیاری، سمنان، خراسان جنوبی). `content-catalog/sports/` + `tools/build_sports_first_pass.py`؛ نگهبان سبز. دور نخست فقط در Google (۴ Sheet + سند راهنما؛ مانیفست در مخزن)؛ انتشار سایت شروع نشده است.
- ۲.۵۴.۱ (PR ‏#536 → ‏`fa87668`): فوتر تخت، بدون زیرمجموعهٔ رتبه‌بندی؛ دلتا ‏`e9390ee6…` آمادهٔ نصب دستی. زنده هنوز ۲.۵۳.۰.

## ۲۰۲۶-۱۲-۲۴ | **هاب رتبه‌بندی ۲.۵۳.۰ روی زنده منتشر شد — هشت برگهٔ فرزند زنده‌اند**

- مالک دلتای پشتیبان ۲.۵۲.۱→۲.۵۳.۰ را نصب کرد. PR ‏#532 و ‏#533 ادغام شدند؛ شغل r2 (run ‏51468329411) موفق: هر ۱۹ گام؛ هشت برگهٔ فرزند منتشر شدند (unemployment ‏8262، indicators ‏8265، compare ‏8268، unesco ‏8271، finder ‏8274، seasonal ‏8277، quiz ‏8280، directory ‏8283)؛ کش پاک؛ هر ۱۱ پروب ‏200 + یک H1 + `index, follow`. نتیجه روی main: ‏`680033a`.
- درس‌ها: در دیسپچ wp-agent همیشه مسیر کامل شغل را بدهید؛ شورت‌کد در `visible_text` هر دو نگهبان (fa_lint/prose_guard) حذف شد تا محتوای فقط‌شورت‌کد از فیلتر املا رد نشود.

## ۲۰۲۶-۱۲-۲۴ | **هاب رتبه‌بندی ۲.۵۳.۰: هر بخش یک برگهٔ جدا (در انتظار نصب دستی دلتا)**

- **درخواست مالک (اسکرین‌شات‌های /rankings/):** رتبه‌بندی هاب پنجم دانشنامه است (پس از استان‌ها، شهرستان‌ها، گنجینه دیدنی‌ها و مهارت‌های طبیعت‌گردی) و هر بخش — بیکاری، جدول شاخص‌ها، مقایسه، یونسکو، یابندهٔ مقصد، تقاضای فصلی، آزمونک، فهرست، روش‌شناسی — برگهٔ جدا با لینک مخصوص و لینک داخلی متقابل بین همهٔ بخش‌ها بگیرد.
- **پیاده‌سازی:** `inc/rankings-hub.php` (رجیستری ۹ بخش، `sa_rankings_section_url()` با پس‌افتادن به لنگر هاب تا پیش از انتشار، شورت‌کد `[sa_rankings_section]` + فیلتر `the_content` و نوار هاب)؛ کارت‌های هاب و پیل‌های explore به برگهٔ فرزند منتشرشده لینک می‌دهند؛ ناوبری دسکتاپ و موبایل رتبه‌بندی را به جایگاه پنجم بردند؛ `page.php` برگه‌های بخش را تمام‌عرض می‌کند؛ `sa_rankings_repair()` هشت برگهٔ فرزند را **فقط پیش‌نویس** می‌سازد. لینک‌های داخلی LFS عمداً روی هاب ماندند (زنجیرهٔ چندلایه؛ جست‌وجو روی هاب هم نتیجه را نشان می‌دهد).
- **بسته:** ZIP کامل ۲.۵۳.۰ ‏(۲۸٬۷۵۹٬۷۶۵ بایت، SHA-256 `50681973fbb1ad781a294a245413cc6890c19f7de653b1655680e0f9a02b8ee3`)؛ دلتا از ۲.۵۲.۲ ‏(۸ فایل، ۱۳۰٬۴۷۸ بایت، SHA-256 `34f05c271b4dafc48883740d8bde6b340c0fe22e603b49473cbbf3d49da2db9f`) و دلتای پشتیبان از ۲.۵۲.۱ ‏(۲۴ فایل، ۸۴۸٬۰۰۹ بایت، `5f7820abc5055f74cdc52fb914c229955e369dd8bcfd409196be4048eae52925`). baseline ‏`2.53.0.json` ساخته شد. تست جدید `tests/test-rankings-hub.php` + `build-gates.yml` با php-wasm سبز (به‌همراه `test-rankings.php` و `test-rankings-lfs.php`).
- **تحویل درایو (پوشهٔ `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`):** دلتا ۲.۵۲.۲→۲.۵۳.۰ `1RtpMFSOz6j88P_0INoOWmCRNABwf8-49`؛ دلتای پشتیبان ۲.۵۲.۱→۲.۵۳.۰ `1yGLOKT36J-rd1HIuM4bEUJx34DScWYcF`؛ ZIP کامل `1V5oQt0LfDDYib1KAsYlC3BeM6KDaTBAS`.
- **قدم بعدی:** نصب دستی دلتا توسط مالک (پیشخوان ← سرزمین آریان ← به‌روزرسانی پوسته) ← پس از سبز شدن گیت‌های همان کامیت روی main و نصب، دیسپچ جاب `20261224-rankings-hub-sections-2.53.0.json` (انتشار هشت برگهٔ فرزند با `owner_approved_publish` + کش + پروب). زنده فعلاً ۲.۵۲.۱؛ ۲.۵۲.۲ هنوز نصب نشده (دلتای پشتیبان از ۲.۵۲.۱ برای همین آماده است).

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

## ۲۰۲۶-۱۲-۲۱ | **افزونهٔ گزارش رشد v1.1.0 وارد مخزن شد؛ چرخهٔ GSC/GA4/Bing از گیت‌هاب تا داشبورد وصل است (نصب زنده و اجرای نخست با مالک)**

- **تشخیص v1.0.0:** افزونه فقط ZIP در Drive بود و داخل مخزن گیت‌هاب نبود؛ کل گزارش ۱۶ دسامبر داخل رشتهٔ PHP هاردکد بود، بدون `register_setting`/صفحهٔ تنظیمات/شبکه/cron — به همین دلیل لینک تنظیمات نداشت و داده‌اش منجمد مانده بود (GSC تا ۶ دسامبر، ایندکس از ایمیل‌های اعتبارسنجی، GA4‏ `OK(0)` با انتساب تأییدنشده).
- **ساخته‌شده در این نشست:** `wp-content/plugins/sarzamin-growth-dashboard/` نسخهٔ ۱٫۱٫۰ با همان ظاهر/slug قبلی: `data/snapshot.json` جدا از کد، Settings API (فید قفل‌شده به ریلیز همین مخزن + آستانهٔ کهنگی)، دکمهٔ دریافت از گیت‌هاب و ایمپورت دستی با nonce/capability و اعتبارسنجی اسکیما/دامنه/عدم نشت secret، هشدار کهنگی، بخش بینگ و راهکارها در JS، به‌روزرسان گیت‌هاب و `uninstall.php`.
- **خط لوله:** `collect_ga4` گزارش hostname گرفت (`ga4-hostnames.csv`)؛ تبدیل‌گر تازهٔ `tools/seo-analytics/snapshot_from_reports.py` خروجی خام را بدون query/secret به اسنپ‌شات تجمیعی + راهکارهای قاعده‌مند تبدیل می‌کند؛ ورک‌فلوی `collect.yml` آن را در ریلیز `growth-data-latest` منتشر می‌کند. راهنمای مالک: `wp-content/plugins/sarzamin-growth-dashboard/README.md`.
- **تست:** `scripts/test_collect.py` سبز با فیک hostname؛ تست تازهٔ تبدیل‌گر سبز (عدم نشت query/secret، انتساب hostname، صفر ردیف GA4، sitemap/noindex)؛ harness نود رندر هر دو snapshot قدیمی و تازه سبز؛ سینتکس هر ۴ فایل PHP با php-parser سبز. اجرای واقعی PHP و فراخوانی زندهٔ API در این سندباکس ممکن نبود (php باینری و دسترسی به googleapis نداریم) و در ورک‌فلوهای GitHub اجرا می‌شوند.
- **قدم بعدی مالک:** پنج Secret استاندارد همین نام‌ها در Settings ← Secrets همین مخزن باشد؛ یک‌بار اجرای دستی ورک‌فلو؛ نصب ZIP v1.1.0 روی قبلی؛ زدن «دریافت آخرین داده از گیت‌هاب». هیچ secret در چت/مخزن لازم نیست.

## ۲۰۲۶-۱۲-۲۰ | **WP Persian Extractor Stage 1–4 مرج شد؛ ZIP کامل 1.0.0 در Drive خصوصی آمادهٔ نصب مالک است**

- **مرجع گیت:** PR #515 (`MERGED`) · commit محصول `5c06a47916f73e05d429071a57e66173cc0a0ef3` · merge commit `5c060f089f44471d60b1ba3a4c021cf0ece09f1c`. هر دو اجرای CI `50818597339` و `50818706486` سبز شدند؛ ۳۸ فایل محصول در `main` است.
- **دانلود به‌روزرسانی:** https://drive.google.com/file/d/1RK_3k78XqreuPXTcAVTaMDiGnqvdaNh5/view?usp=drivesdk — فایل `wp-persian-extractor-1.0.0.zip`، ۹۳۴ فایل، `17,058,077` بایت، شامل vendor/فونت/متریک. SHA-256 `75bae5a8c1351a71208e8cf15176143c3404ee01a594ba7ca262262ffb071950` · MD5 `b663d7cde27afe6868f77a2f996a9b11` · checksum Drive `1utJL48nPYe5tN8xda6tE-1gDyqGrQtfA`. visibility `PRIVATE` و size/MD5/checksum تأیید شده است.
- **منبع کامل:** `deliverables/wp-persian-extractor-stage4-source.md` با ۳۲/۳۲ بلاک exact، `234,687` بایت، SHA-256 `1fe04d91ba7260661466bd066acb20536adc01285fde5bbc24d6319078f44252`؛ Drive `1y1oZgvcPGQhe_J0FcchCQBl5abFnPPi3` و checksum `1pHpOANPBUlZ3RcxnICBCY4QvsB15dDHM`.
- **QA:** package smoke از خود ZIP با `package_smoke_rc=0`؛ ۷۱۵ PHP token-parse، XLSX دو شیت، PDF `56,601` بایتی و بدون fallback Vazirmatn. CRC/byte-identity سبز. suite قبلی Stage 2/3/4 با `suite_rc=0` پاس شده بود؛ runner موقت آن در sandbox تازه نبود و rerun ادعا نمی‌شود.
- **نصب ایمن:** ابتدا پشتیبان؛ سپس Upload ZIP و تأیید جایگزینی. افزونهٔ 0.1.0 را قبل از جایگزینی حذف نکنید چون `uninstall.php` می‌تواند تنظیمات و لاگ را پاک کند. Composer برای این ZIP لازم نیست؛ فقط نصب مستقیم از Git به `composer install --no-dev --optimize-autoloader` نیاز دارد.
- **مرز گواه/فرآیند:** نصب واقعی WP، مرورگر، Excel، visual shaping PDF و error_log سایت verify نشده‌اند. deviation استفاده از `reset --mixed` غیرمخرب در هم‌ترازسازی shallow با وجود ترجیح «بدون reset» در SESSION-STATE/log افشا شده؛ hash ۹۴۸ فایل کاری تغییر نکرد.
- **قدم بعدی:** پرامپت **Stage 5 (REST API/امنیت)** را بفرستید. Stage 5/6 شروع نشده و **دو مرحله باقی مانده است**.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC؛ WP Persian Extractor `4/6` مرج/تحویل و **۲ مرحله باقی‌مانده**.

## ۲026-12-20 | مرحله ۴ «WP Persian Extractor» از نظر کد و QA محلی کامل شد؛ تحویل بسته و integration واقعی هنوز باز است

- **دامنهٔ انجام‌شده:** XLSX با PhpSpreadsheet، PDF با TCPDF و Vazirmatn، helper مشترک، fallback فونت، پیش‌نمایش تحلیل در همان صفحه، دانلود JSON تحلیل، داشبورد ۱۱کارت، Composer portable، فونت/متریک، readme و کاتالوگ فارسی تکمیل شد. قرارداد list-based `get_fields()` interface و هفت extractor به baseline مراحل ۲/۳ بازگشت و تطبیق exact آن تأیید شد.
- **رفتار نهایی:** چهار فرمت CSV/JSON/XLSX/PDF و دو action تحلیل با nonce/capability کار می‌کنند. فیلدهای لازم analyzer خودکار merge می‌شوند؛ حتی انتخاب فقط `post_id,title` باعث صفر/خالی کاذب در content، categories، links یا SEO نمی‌شود. فیلدها/فیلترهای تب فعال حفظ و سایر نوع‌ها با حداقل فیلد لازم استخراج می‌شوند و انتخاب خالی نوع‌ها به تب فعال با همان merge fallback می‌کند. داشبورد هر ۱۱ metric از جمله `posts_without_category` را نمایش می‌دهد.
- **QA نهایی با `suite_rc=0`:** PHP 8.1.34 token parser هر ۷۱۵ فایل شامل vendor و parser مستقل ۲۳ فایل دست‌نویس را پذیرفت؛ Stage 2 `posts=10 pages=1 meta=2 links=3 multi_types=7` و Stage 3 `json_types=7 csv_rows=3 summary_keys=11 multi_csv_rows=3` سبز ماند. XLSX `15645` بایت/۸ شیت، PDF `87155` بایت/۱۵ صفحه/۱۲۱ نوشته با chunks `50/50/21`، fallback `128609` بایت، preview با ۱۱ metric و بدون raw transient، analysis JSON `1654` بایت، dashboard `cards=11 formats=4 analysis_buttons=2` و دانلودهای admin XLSX `8121`/PDF `56283` بایت همگی سبز بودند؛ error log هر harness خالی بود.
- **بستهٔ وابستگی/ترجمه:** هفت package portable با content-hash `7eae54478a27dd2d2d2d5fafd0708fce`؛ vendor smoke، `composer validate` و install dry-run موفق با warningهای غیرمسدودکننده. PO شامل ۱۵۶ occurrence و ۱۲۴ msgid یکتا با پوشش کامل است. `git diff --check`، JS syntax، ساختار هشت‌شیت XLSX، هش فونت‌ها و نبود مسیر موقت در metadata سبز است.
- **تحویل منبع:** `deliverables/wp-persian-extractor-stage4-source.md` شامل ۳۲ code block کامل و exact از همهٔ فایل‌های متنی خارج از vendor است؛ حجم `232698` بایت و SHA-256 `6d8e1b5a9508cdf8b3c91e8f7758dea541e41734a12a123049a7ca77b574cf6a`. `vendor/` و باینری‌های فونت در workspace هستند و در سند متنی تکثیر نشده‌اند.
- **مرز گواه:** این نتایج stub/PHP-WASM هستند. WordPress واقعی، فعال‌سازی، دانلود واقعی مرورگر، rendering واقعی Excel، visual shaping فارسی PDF و `error_log` سایت هنوز verify نشده‌اند؛ بنابراین delivery-ready اعلام نمی‌شود.
- **وضعیت گیت/قدم بعدی:** HEAD همچنان `ba2d761` روی `arena/4faa0c39-s-a-1` است؛ Stage 1 پوش‌شده و Stage 2/3/4 **uncommitted/unpushed** هستند. هیچ Stage 5، commit/push تازه، ZIP، Drive، tag/release، workflow یا live-site action انجام نشده است. قدم بعدی فقط با دستور صریح مالک: Stage 5 (REST API/امنیت)، سپس Stage 6 (تست/مستندسازی/بسته‌بندی).
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `4/6` از نظر کد و QA محلی، **۲ مرحله باقی‌مانده (5 و 6)** و integration واقعی وردپرس هنوز باز.

## ۲026-12-20 | مرحله ۳ «WP Persian Extractor» پیاده‌سازی و از نظر محلی آزموده شد؛ کد کامل تحویل شد، بدون commit و بدون شروع مرحله ۴

- **دامنهٔ انجام‌شده:** پنج فایل جدید `includes/exporters/interface-exporter.php`، `class-csv-exporter.php`، `class-json-exporter.php`، `includes/class-analyzer.php` و `includes/class-export-handler.php`؛ همچنین نسخهٔ کامل هفت فایل integration/UI/metadata شامل `class-plugin.php`، `class-admin-settings.php`، `admin/views/settings-page.php`، `admin/css/admin.css`، bootstrap، `readme.txt` و فایل ترجمه. نسخهٔ افزونه و `meta.version` اکنون `1.0.0` است.
- **رفتار:** CSV با BOM UTF-8، جداکنندهٔ ذخیره‌شونده `,`/`;`، هدر فارسی، `fputcsv` با escape خالی، join آرایه‌ها با `|`، خنثی‌سازی formula injection و ستون `_type` با union فیلدها برای چندنوع. JSON دقیقاً `meta/summary/selections/data` دارد. Analyzer هر ۱۱ کلید عددی را همیشه برمی‌گرداند و میانگین `strlen` محتوای نوشته‌ها و برگه‌های دارای `content` را محاسبه می‌کند. Handler نوع تکی، لیست نوع‌ها و selections انجمن‌شده را پشتیبانی می‌کند؛ single از `manager.extract` و multi از `extract_multi` استفاده می‌کند.
- **UI و امنیت:** هر هفت تب checkboxهای واقعی فیلد و فیلترهای مرتبط دارند؛ دکمه‌های «استخراج و دانلود CSV/JSON» فرم استاندارد `admin-post.php` هستند و به JavaScript وابسته نیستند. `manage_options`، nonce تنظیمات و nonce مستقل export، sanitize/escape، `sanitize_file_name`، هدرهای attachment/nosniff/noindex و `exit` پیاده شد. sanitize خروجی format-aware است تا ساختار CSV/JSON خراب نشود.
- **QA موفق نهایی:** `php-parser` و `token_get_all(..., TOKEN_PARSE)` در PHP `8.1.34` هر ۱۹ فایل PHP را پذیرفتند؛ `git diff --check` و guard `ABSPATH` برای ۱۹/۱۹ سبز. Behavioral harness: `ALL TESTS PASSED` با `json_types=7 csv_rows=3 summary_keys=11 multi_csv_rows=3`؛ رندر هر هفت تب، bootstrap/auto-loading/getter/hook، دانلود مستقیم و admin-post کامل همگی `ALL TESTS PASSED` داشتند؛ رگرسیون مرحله ۲ نیز `posts=10 pages=1 meta=2 links=3 multi_types=7` بود. پس از هر اجرا `error_log` همان harness خالی بود. نمونهٔ واقعی CSV دارای BOM و دقیقاً ۳ خط و نمونهٔ JSON دارای چهار بخش و ۱۱ metric عددی است.
- **باگ یافت و رفع‌شده:** regex اعتبارسنجی MIME به‌دلیل delimiter `#` و `#` داخل character-class warning تولید می‌کرد؛ تست دانلود آن را گرفت و با delimiter `~` رفع شد. جزئیات در `BUG-20261220-02`.
- **مرز گواه:** این‌ها آزمون stub/PHP-WASM هستند. نصب و فعال‌سازی واقعی وردپرس، بازکردن واقعی در Excel فارسی، کلیک واقعی مرورگر و `error_log` سایت هنوز بررسی نشده‌اند و از نتایج harness استنتاج نمی‌شوند.
- **وضعیت گیت/تحویل:** مرحله ۱ در `ba2d761` پوش شده؛ مراحل ۲ و ۳ روی `arena/4faa0c39-s-a-1` **uncommitted/unpushed** هستند. هیچ ZIP/Drive upload، tag، release، workflow یا تغییر سایت زنده انجام نشده است. کد کامل ۱۲ فایل جدید/تغییریافتهٔ مرحله ۳ + نمونه JSON و CSV سه‌خطی در پاسخ نهایی همین نوبت تحویل شد.
- **قدم بعدی:** انتظار تأیید صریح مالک؛ مرحله ۴ شروع نشده و بدون دستور تازه مجاز نیست.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `3/6` از نظر کد و QA محلی، با ۳ مرحلهٔ باقی‌مانده و integration واقعی وردپرس هنوز باز.

## ۲026-12-20 | مرحله ۲ «WP Persian Extractor» پیاده‌سازی و از نظر محلی آزموده شد؛ کد کامل تحویل شد، بدون commit و بدون شروع مرحله ۳

- **دامنهٔ انجام‌شده:** دقیقاً interface، هفت extractor و `WP_PE_Extract_Manager`؛ نه فایل جدید/تغییریافته شامل `includes/class-plugin.php` در درخت کاری شاخهٔ `arena/4faa0c39-s-a-1` موجود است. داده فقط در حافظه برگردانده می‌شود؛ هیچ CSV/JSON/XLSX/PDF، ZIP مرحله ۲، UI تازه، extraction hook، REST/AJAX endpoint، آپلود Drive، release/tag/workflow یا تغییر سایت زنده ساخته نشده است.
- **رفتار:** فیلدها و فیلترهای درخواست‌شده برای posts/pages/postmeta/users/comments/links/seo؛ `meta_keys` اجباری با رشتهٔ comma-separated یا آرایه؛ canonical key `postmeta` با alias `meta`؛ `fields=[]` یعنی همهٔ فیلدها؛ `extract_multi` نتایج را با کلید نوع داده برمی‌گرداند. برای Users فیلتر `search` و برای SEO فیلترهای `post_type`، `post_id` و `source_plugin` نیز پوشش داده شد. افزودن extractor اکنون فقط class تازه + ثبت در manager لازم دارد؛ `class-plugin.php` فایل‌های `includes/extractors/class-*.php` را خودکار بار می‌کند.
- **QA موفق:** PHP `8.1.34` WASM با DOM؛ parser خود PHP (`TOKEN_PARSE`) و `php-parser` مستقل هر ۱۴ فایل PHP را قبول کردند؛ `git diff --check` سبز. harness رفتاری با stubs و تبدیل warning/notice به exception خروجی `ALL TESTS PASSED` و `posts=10 pages=1 meta=2 links=3 multi_types=7` داد؛ همهٔ فیلترها، alias، fallback/Yoast/Rank Math و هر هفت نوع در یک `extract_multi` پوشش یافت. smoke-test بارگذاری واقعی `class-plugin.php` و auto-loader/getter نیز `ALL TESTS PASSED` داد و `error_log` تولیدشده در هر دو harness خالی بود. آرگومان‌های query با منبع رسمی WordPress 6.4 (`WP_Query`, `WP_User_Query`, `WP_Comment_Query`) تطبیق شد.
- **مرز گواه:** این‌ها آزمون stub/PHP-WASM هستند، نه integration test روی نصب واقعی وردپرس. فعال‌سازی واقعی، رفتار با داده و افزونه‌های واقعی و `error_log` واقعی سایت هنوز تأیید نشده‌اند و نباید از نتیجهٔ harness استنتاج شوند. استخراج «ده نوشته» نیز در fixture ده‌تایی stubs تأیید شد.
- **وضعیت گیت/تحویل:** مرحله ۱ در `ba2d761` پوش شده؛ مرحله ۲ **commit/push نشده** و مجوز تازه‌ای برای آن گرفته نشده است. کد کامل ده فایل در کدباکس‌های جدا + نمونهٔ PHP manager در پاسخ نهایی همین نوبت تحویل شد. قدم بعدی صرفاً انتظار تأیید صریح مالک است؛ مرحله ۳ شروع نشده و بدون دستور تازه انجام نمی‌شود.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `2/6` از نظر کد و QA محلی، با ۴ مرحلهٔ باقی‌مانده و integration واقعی وردپرس هنوز باز.

## ۲۰۲۶-۱۲-۲۰ | **ZIP مرحله ۱ WP Persian Extractor در گوگل درایو آمادهٔ دانلود است**

- [دانلود مستقیم ZIP](https://drive.google.com/uc?id=1z6WRXcanSXeTjy-KNz0ZTL3pLm0Neu7o&export=download) · [نمایش در Drive](https://drive.google.com/file/d/1z6WRXcanSXeTjy-KNz0ZTL3pLm0Neu7o/view?usp=drivesdk) — فایل `wp-persian-extractor-0.1.0.zip`، ۹ فایل، ۸٬۲۳۲ بایت.
- آپلود و خواندن نهایی Drive موفق بود؛ MD5 `add03df429c098eaee44c29d95a3b120` و حجم با بستهٔ محلی یکی است. SHA-256 `8c4f507328a4ff131d830485ae9959d4012ffff3103c9c8621a60b953d0900d4`. فایل خصوصی و متعلق به حساب متصل مالک است؛ دسترسی عمومی داده نشد.
- کامیت `ba2d761` قبلاً روی شاخهٔ جاری پوش شده است. مسیر گیتهاب پس از خطای `EOF` در آپلود asset و دستور مالک به Drive متوقف شد؛ draft خالی `490070075` باقی است، ریلیز عمومی/تگ ساخته نشد و هیچ workflow تازه‌ای ایجاد نشد.
- قدم بعدی: انتظار دستور مالک؛ مرحله ۲ شروع نشده و سایت زنده تغییر نکرده است.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۲۰ | مرحله ۱ «WP Persian Extractor» تحویل شد؛ اسکلت، منو و تنظیمات فارسی/RTL

- ۹ فایل در `wp-persian-extractor/` ساخته شد: هدر افزونه + ثابت‌ها + `ABSPATH` + فعال‌سازی `wp_pe_logs` با `dbDelta` + text domain در `init`؛ singleton با `admin_menu` (`manage_options`)؛ صفحهٔ «استخراج داده‌های سایت» با آیکون `dashicons-database` و ۷ تب با placeholder فارسی؛ ذخیرهٔ فقط تب فعال در `wp_pe_settings` با Settings API؛ `admin.css` فقط منطقی، `dir="rtl"` و کلاس `rtl` روی body؛ `uninstall.php`، `.po`، `readme.txt` و `admin.js`.
- امنیت: `ABSPATH` در همهٔ فایل‌ها، nonce با `settings_fields()`، escape/sanitize کامل؛ PHP 8.1 / وردپرس 6.4+؛ بدون استخراج داده (دامنهٔ مرحله ۱).
- بازبینی نهایی: `admin_body_class` با نوع رشته‌ای وردپرس و فقط روی صفحهٔ افزونه اصلاح شد؛ capability در render و فرمت `dbDelta` نیز بررسی شد. سینتکس هر ۵ فایل PHP با `php-parser` موفق بود؛ PHP CLI و تست runtime وردپرس در دسترس نبود.
- قدم بعدی: انتظار تأیید مالک، سپس مرحله ۲ فقط پس از ارسال پرامپت.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۲۰ | معرفی «WP Persian Extractor» دریافت شد؛ بدون کد، منتظر مرحله ۱

- مالک پرامپت معرفی افزونهٔ وردپرس فارسی/RTL «WP Persian Extractor» (استخراج داده، تحلیل آماری، خروجی CSV/JSON/XLSX/PDF، REST API، لاگ) را در ۶ مرحله ارسال کرد؛ طبق دستور، هیچ کد و هیچ سؤالی تا ارسال مرحله ۱ انجام نمی‌شود.
- اقدام: خوانش `SESSION-STATE.md`، `hot.md`، `roadmap.md` و `AGENTS.md` با رعایت ۱۰ تلهٔ ممنوعه و ممنوعیت `gh run watch`؛ به‌روزرسانی هم‌زمان حافظه انجام شد؛ بدون اسکن اضافه و بدون تولید مقاله.
- قدم بعدی: دریافت مرحله ۱ (اسکلت افزونه، منو، صفحهٔ تنظیمات فارسی و RTL) از مالک و اجرای فقط همان مرحله.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۲۰ | **هیروهای اصلی مینیمال (جز رتبه‌بندی) — مالک نصب زندهٔ `2.50.30` را گزارش کرد؛ QA مستقل ناتمام**

- **درخواست:** ظاهر هیروِ `/city/` مطابق تصویر مرجع برای بخش‌های اصلی، جز رتبه‌بندی؛ مینیمال با حدود ۷۰٪ سفید و خاکستری روشن، کهربایی و سرمه‌ای.
- **پیاده‌سازی:** پوستهٔ مشترک `.sa-3d-hero`/`.sa-guide-hero` برای آرشیو شهرستان/استان/دیدنی، جست‌وجو و هاب راهنما؛ نیز هیروی خانه (`assets/home.css`)، داشبورد نقشه و صفحهٔ «ترین‌ها» (`m3.css`). استثناها: `.sa-rank-page__head--hero` عمداً بدون تغییر؛ هیروهای تصویری شهرستان/استان/جاذبه حفظ شده‌اند. بازتولید `m3.min.css` و نگهبان `test-design-2026.php`.
- **وضعیت نصب:** مالک در ۲۰ دسامبر گزارش کرد به‌روزرسانی‌های قالب روی سایت زنده انجام شده و `2.50.30` مبنای فعلی است؛ در این نشست نسخهٔ زنده/ظاهر پس از نصب مستقلاً پروب نشد، پس QA فنی/بصری باز است. گزارش: `docs/live-site/theme-2.50.30-live-status-2026-12-20.md`.
- دلتا `2.50.29 → 2.50.30` در Drive تحویل شده؛ SHA-256 `a10186cebeaf935569a8fbd36162ea1d44971549ae05a33ec5c4958bb7e91633` (ZIP ID `1vTjiqkKG-X-RBsQbCleyUXwur4nA7nyw`, checksum ID `1eDdNzYzaRK4zwrHitvEU4t_NzDydCjfe`).
- **QA:** `python3 tools/dev/minify-css.py --check`, `git diff --check` موفق. PHP CLI و مرورگر در دسترس نبودند؛ تست runtime/visual انجام نشده.
- **قدم بعدی:** با دسترسی/اجازهٔ مالک، پروب فقط‌خواندنی نسخه و چند نمونهٔ هیرو روی سایت زنده + بررسی واکنش‌گرایی دسکتاپ/موبایل؛ در صورت مشکل، گزارش/patch جدا تهیه شود. چون مالک نصب را اعلام کرده، این نسخه دیگر صرفاً کد مخزن نیست؛ اما QA مستقل پس از نصب هنوز باز است.

## ۲۰۲۶-۱۲-۱۹ | **چیپ‌های کلمه‌ای شهرستان‌ها (به‌جای کارت‌های کادردار) و `2.50.28` با دلتا تحویل شد ✅ (منتظر نصب دستی مالک)**

- **درخواست مالک:** نام‌های شهرستان‌های هم‌استانی و لیست شهرستان‌های استان در کادر بزرگ → **مدل کلمه‌ای کوچک** مثل چیپ‌های صفحهٔ استان (v2.50.1، «فقط نام، بدون کاور و توضیح»).
- **تغییرها:** `single-city.php` (گرید کارت‌ها+stretched-link → ul چیپ، حذف پیشوند «شهرستان »)، `archive-city.php` (کارت‌های `sa-city-hub-chip` → چیپ نام‌محور با **حفظ کامل `data-sa-hub-*`** برای JS فیلتر/جست‌وجو/شمارنده؛ زیرنویس → `title`؛ `is-capital` برند+۸۰۰)، `child.css` (بلوک `.sa-city-hub-chip` حداقلی؛ رنگ از utility های sa-2026؛ حذف `__sub/__arrow/...`). نگهبان `test-design-2026` با دو assert تازه بازنویسی شد — **درس: assert باید متن منبع PHP (echo داخل attr) را عیناً بگیرد**.
- **دست‌نخورده:** فهرست «شهرهای هم‌استانی» بالای منابع، آکاردئون بخش‌های شهرستان، `archive-province`.
- **تحویل:** `2.50.28` (پنج نقطهٔ نگهبان + پچ؛ ۵۲ تست سبز/۴ محیطی؛ `baselines/2.50.28.json` ۵۹۹ فایل)؛ دلتا `2.50.27 → 2.50.28` = **۷ فایل** (`single-city.php`, `archive-city.php`, `child.css`, `child.min.css`, `CHANGELOG.md`, `functions.php`, `style.css`)، `328,834` B، SHA-256 `cfd00042e0fea9992fa9f011b3433d6570c28741465f0fd7b044d56dd8979999`، MD5 `e00777e42ef4cd246d79b87cb57642c8`، درایو `1a8rxaqRQ5T65jbVCD34NfmjVwuCZl2oT` (کنارش `.sha256`/`.md5`)؛ ZIP کامل `28,726,251` B، SHA-256 `a2dee40b66e606067ded00faab37c2a54f155915c928da97c95f26190d1c5df0`، درایو `18hYIlUzAv7NzzfE2PzL3-hb8dxWFO6ZI`.
- اگر دلتای 2.50.27 نصب نشده با هم لازم است (m3 + inc/toc.php)؛ PR `arena/e34f795e-s-a-1` ← `main`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب: پوستهٔ inline در PHP (مقاوم در برابر CSS کهنهٔ سرور) و `2.50.27` با دلتا تحویل شد ✅ (منتظر نصب دستی مالک)**

- **بازخورد مالک:** «فهرست فقط مونده... بقیه درست شدند» — کارت شناسنامه رفته (PHP نصب شد) ولی TOC هنوز قرمز/تیرهٔ قدیمی. **ریشه:** کد مخزن قرمز ندارد + enqueue با filemtime ⇒ **CSSِ سرور کهنه مانده** (یا CDN کوئری را نادیده می‌گیرد)؛ HTML تازه است.
- **درس مهم (نصب دستی مالک):** PHP‌ها اعمال می‌شوند ولی CSS‌ها نه/کهنه می‌مانند → اصلاحاتِ ظاهریِ حساس را **داخل خود PHP هم تزریق کن**: `sa_toc_head_skin()` در `inc/toc.php` روی `wp_head` با `<style id="sa-toc-skin">` و `!important` (قاب `2px #14161a`، سفید، طوسی `#d4d4d8`/`#f4f4f5`، تیتر بدون قرص، فوکوس مشکی) — با همان فرایند `single-province.php` می‌رسد. مسیر دوم: `m3.css`/`m3.min.css` تازه هم در دلتا هست.
- **نگهبان:** بند ۸ `test-toc` چهار assert تازه روی `inc/toc.php`؛ ۵۲ سبز / ۴ محیطیِ از پیش موجود؛ `2.50.27` در پنج نقطهٔ نگهبان + پچ؛ `baselines/2.50.27.json` (۵۹۹ فایل).
- **تحویل:** دلتا `2.50.26 → 2.50.27` = **۶ فایل** (`inc/toc.php`, `m3.css`, `m3.min.css`, `CHANGELOG.md`, `functions.php`, `style.css`)، `240,792` B، SHA-256 `286ab9192ef4ad63b8e6845d38944b148fea1d67a0d32a4cc9aaaae2795a024e`، MD5 `9584e525fa026d63eece6fef31ae9c70`، درایو `18WUSEJ8m6ILK248fQTZTo5upVAn4GRBT` (MD5-تأیید؛ `.sha256`/`.md5` کنارش)؛ ZIP کامل `28,725,426` B، SHA-256 `f026643f3856f3607a3abd70be86e9efa5becc75b8932efe59745d48e43a4f55`، درایو `1530IBeO8WbR90QGJKCM33LjTsx-ALacI`.
- سایت زنده تا نصب دستی مالک؛ بعد از نصب: refresh سخت + پاک‌سازی CDN در صورت وجود؛ PR `arena/aff94a9f-s-a-1` ← `main`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب با قاب مشکی/طوسی مینیمال + حذف کارت شناسنامهٔ ۳۱ استان و `2.50.26` با دلتا تحویل شد ✅ (منتظر نصب دستی مالک)**

- **TOC (بلوک «۱۹» m3):** سفید/مینیمال + قاب `2px` مشکی `#14161a` و جزئیات طوسی (`#d4d4d8` خط، `#f4f4f5` چیپ/هار)؛ متغیرهای `--sa-toc-amber*` بازتعریف شدند تا همهٔ کاربردها خودکار هم‌رنگ شوند؛ تیتر بدون قرص؛ فونت/۴8px/`overflow-wrap` دست‌نخورده؛ `m3.min.css` بازتولید.
- **حذف شناسنامهٔ استان:** کارت `lg:col-span-5` «شناسنامه و داده‌های کلیدی استان» از `single-province.php` حذف شد (هر ۳۱ استان) و ستون محتوا `lg:col-span-12` شد؛ یادداشت سرشماری زیر نوار رتبه جابه‌جا شد تا پین‌های `test-rankings`/`test-design-2026` پابرجا بمانند. **درس:** `theme.patch` در کپی موقتِ build اعمال می‌شود — دو هنک داخل کارتِ حذف‌شده از پچ حذف شدند (۱۷ خط) وگرنه build می‌شکست.
- **تحویل:** `2.50.26` (پنج نقطهٔ نگهبان + پچ؛ بند ۸ `test-toc` به‌روز)؛ دلتای `2.50.25 → 2.50.26` = **۶ فایل** (`m3.css`, `m3.min.css`, `single-province.php`, `CHANGELOG.md`, `functions.php`, `style.css`)، `239,255` B، SHA-256 `8b0f41f59b2ff9c0e4a391694b8a5a64e0574bcc24de748c5f25242f77d976b2`، MD5 `445372e17eb97f5608cd9f0ffdecd1c8`، درایو `1zYRpv5XhKT_O6AKh3aUgNb1UX1URjp2z` (MD5-تأیید؛ `.sha256`/`.md5` کنارش)؛ ZIP کامل `28,723,804` B، SHA-256 `1fbb8685a2672e94a5876809ca492e3649eb6533563b46c89fb4d64f4f170388`، درایو `1J-DsM3J6HHpIYTpcqUoPHh7g8PPRDyKc`. ۵۲ تست سبز / ۴ محیطیِ از پیش موجود؛ php-wasm سندباکس جدید با نصب مجدد `@php-wasm/node` راه افتاد.
- سایت زنده تا نصب دستی مالک (اسکرین‌شات‌ها ظاهر نسخهٔ قدیمی)؛ PR شاخه ← `main` برای CI.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب سفید/کهربایی (PR #506 مرور و ادغام شد) + «راهنمای برگزیده» و `2.50.25` با دلتا تحویل شد ✅ (منتظر نصب دستی مالک)**

- **مرور PR #506:** از قبل MERGED (`e0e1da3`) و کامل بود — پوستهٔ `#sa-toc` سفید/کهربایی (`#fff3d1`/`#704500`، حاشیه `#ead9ae`) در همهٔ قالب‌ها، فونت آکاردئون + ۴8px دست‌نخورده (بند ۸ `test-toc` نگهبان)، kicker «روایت تحریریه» ← «راهنمای برگزیده» (تنها محلش `single-province.php` بود). **اما main قرمز بود:** Build gates + Release child theme شکست خورده (احتمال محتمل: فایلِ تم بدون bump نسخه → baseline ناهمخوان → `test_v01_and_build`).
- **فایکس/ادغام:** `origin/main` ادغام شد (تعارض دُم `m3.css`: بلوک‌های ۱۶–۱۸ حفظ + پوستهٔ PR آخر فایل؛ `m3.min.css` بازتولید، source-sha `1dd3c5010a4c3fb9…`)؛ `2.50.25` در پنج نقطهٔ نگهبان + `theme.patch`؛ baseline تازه `2.50.25.json` (`599` فایل) = هم نسخهٔ جدید هم بستن قرمزی CI. بازبینی تداخل‌ها: رگه‌های `child.css` زیر m3 بازنده‌اند — دوباره‌کاری نشد.
- **تحویل:** دلتای `2.50.24 → 2.50.25` = **۶ فایل** (`m3.css`, `m3.min.css`, `single-province.php`, `CHANGELOG.md`, `functions.php`, `style.css`)، `238,838` B، SHA-256 `2656c62a7c58c31ef131d56ffa38291dbed39cd264f0545a4bc32e5d05aff808`، MD5 `589e2b009ba06ea713d77ea07652f15c`، درایو `1h4Z70p50KSprH7UXpR7_ISwM_uRut2AG` (MD5-تأیید؛ `.sha256`/`.md5` کنارش)؛ ZIP کامل `28,723,388` B، SHA-256 `0ff4b2ffce1eb3015538260f7a140a0c70ad7429a1780ce7786dd6b86cba48db`، درایو `1o596O-NBAZevPO-fz9PaBb6ljYbTnHqo`. ۵۲ تست سبز / ۴ محیطیِ از پیش موجود.
- سایت زنده تا نصب دستی مالک؛ PR شاخه ← `main` برای تأیید CI واقعی و بستن قرمزی main.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۱۹ | **رفع باگ همبرگری (پنل از داخل `<header backdrop-blur>` به سطح body منتقل شد) و `2.50.24` با دلتا تحویل شد ✅ (منتظر نصب دستی مالک)**

- **ریشه/فایکس:** `backdrop-filter` ≠ `none` برای فرزندان `position:fixed` بلاکِ containing می‌سازد → پنلِ داخل هدرِ 4rem با `top:4rem;bottom:0` صفر می‌شد و رسم نمی‌شد؛ فایکس = انتقال `#sa-mobile-nav` بلافاصله بعد از `</header>` (header.php ۲۰۰ خط، پنل :147→انتها، کامنت v2.50.24) + هدر `@@ -159` در `theme.patch` + fixture آینه‌ای. دکمه/`initNav()` سالم بودند؛ ظاهر شیشه‌ای هدر دست‌نخورده.
- **تحویل:** `2.50.24` (پنج نقطهٔ نگهبان + هر ۴ رشتهٔ پچ)؛ دلتای `2.50.23 → 2.50.24` = **۴ فایل** (`header.php`, `style.css`, `functions.php`, `CHANGELOG.md`)، `216,754` B، SHA-256 `ca7ec4095f20ac107421b985fcd716dad1096bcb9f8723cdaf4df277296fee3e`، MD5 `b01879160d760da7f83355f4319e4665`، درایو `1PR7gtRJs4HWGMzkvKUrDYsTjGiHMJOs3` (MD5-تأیید شد؛ `.sha256`/`.md5` کنارش)؛ ZIP کامل `28,721,944` B، SHA-256 `5fa218c70b7eaa782cafedc0f7690c65821d5d36281f99362e4ee969aa7da2cc`، درایو `1PGlTKAqpgz2OOJunWf4fxBm5C-isiaDd`. ۵۲ تست سبز / ۴ شکست محیطیِ از پیش موجود.
- سایت زنده تا نصب دستی مالک؛ `delta.py` پوزیشنال‌هایش PATH است (baseline/zip نه رشتهٔ نسخه).
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۱۹ | **بازطراحی سراسری مالک اجرا و `2.50.23` با دلتا تحویل شد ✅ (منتظر نصب دستی مالک)**

- **بازطراحی:** بوم/کارت سفید خالص (`--sa-canvas`/`--sa-surface` = `255 255 255`، `--sa-line: 201 209 224`)، خط آبی `4px` با تیتر `800` بجای کادرِ بژ در همهٔ عناوین مقالات/بخش‌ها (استثنا: شناسنامهٔ شهرستان و «داستان» دست‌نخورده)، تیترهای تک‌خطیِ بیضی‌دار، فهرست مطالب = کارت سفید اِلِواتِد با چیپ/حلقهٔ کهربایی، `.sa-2026-prose` `16px`، فرم‌های موبایل `≥16px`، هیروی سفیدِ گنجینهٔ دیدنی‌ها با چیپ فعال سرمه‌ای، و `front-page.php` با `get_header()`/`get_footer()` استاندارد + `#primary tabindex=-1` — همه در بلوک «۱۸» `m3.css` + `child.css`.
- **نسخه/تحویل:** `2.50.23` (شامل فوتر تیره/منوی همبرگری `9490ad5` هم)؛ `baselines/2.50.23.json` (`599` فایل)، `test_v01_and_build` سبز، دلتا `sa-delta-2.50.22-to-2.50.23.zip` (`14` فایل، `363,529` B، MD5 `ec279b7146615361956e02d19c234585`، SHA-256 `d3fa6b845a487a91de411e0a443f57ac87ec26b9f90f83a7062a4a1e0ca9f391`) در درایو `1ZhCPJ77e5bTDwsW018sxXakxwiles2Ku` (MD5-تأییدشد)؛ ۵۲ تست سبز / ۴ شکست محیطیِ از پیش موجود.
- سایت زنده تا نصب دستی مالک روی `2.50.22` می‌ماند.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۱۹ | **درخواست طراحی مالک در مخزن اجرا شد: فوتر آبی تیره + نقطهٔ کهربایی جلوی هر لینک + منوی همبرگریِ ستون سمت راست**

- تغییرات: `footer.php` (`sa-footer-dark` + لاک‌آپ سفید)، `footer-home.php` (لاک‌آپ سفید)، `assets/css/m3.css` (بلوک‌های ۱۶ و ۱۷: فوتر تیره + شیت ستون راست) + `m3.min.css` بازتولید، `assets/home.css` (فوتر تیرهٔ صفحهٔ نخست + ستون راستِ `sa-fp-nav`)، `assets/home.js` (کلیک بیرون)، `tests/test-brand-logo.php` (هم‌سان‌سازی لاک‌آپ سفید)، `docs/audit/responsive-fixture.html` (پیش‌نمایش دقیق + `m3.css`/`home.css`).
- وضعیت: ۵۱ تست سبز، `css-min` هم‌گام، بدون نسخه/دلتا/تغییر زنده. پیش‌نمایش محلی روی پورت `8093` (`/docs/audit/responsive-fixture.html`).
- قدم بعدی: بازبینی چشمی مالک ← در صورت تأیید، انتشار در بستهٔ بعدی طبق روال (بدون دلتای فوری مگر دستور مالک).
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته).

## ۲۰۲۶-۱۲-۱۹ | **فاز `11` با اسکیپ بسته شد ⏭ + PR #503/#504 در `main`**

- طبق دستور مالک، موارد دسترسی‌ناپذیر `11-b` (اقتصاد/جمعیت/IRIMO)، `11-c` (کشاورزی/طبیعت) و `11-d` (شاخص‌های حساس) اسکیپ شدند. هیچ شاخص یا عدد جدیدی منتشر نشده و `11-a` (`2.50.22`) زنده باقی مانده است.
- PR #503 merge commit `cffc5a7039dce295aa704420d17c0a27804d744f` و PR #504 merge commit `7bafee8c745fd82de367b712718d06f326a66f99` در `main` هستند.
- **۲ فاز باز:** فاز `10` منتظر دادهٔ رسمی و فاز `12` موارد خارجی/GSC. پیشرفت عملیاتی: `۱۱/۱۳` فاز بسته (`۱۰` کامل + فاز `11` با اسکیپ).

## ۲۰۲۶-۱۲-۱۹ | **ادغام PR #503 (`2.50.22`) ✅ → `cffc5a7039dce295aa704420d17c0a27804d744f`**

- با تأیید صریح مالک (`merge_squash`) و CI سبز، PR #503 با `--squash` ادغام شد. نسخهٔ زنده `sa-gp-child 2.50.22` و `43` شاخص تأیید شدند؛ ارتفاع `483/483`، خمام `−16`، فرخ‌شهر `2107`، اقلیم NASA، LFS تابستان ۱۴۰۴ درجهٔ `A` و قفل `SIS v1` تا `2027-03-18` سالم ماندند.
- **۳ فاز باز:** `10` منتظر دادهٔ رسمی، `11-ب`+ و موارد خارجی/GSC فاز `12`.

## ۲۰۲۶-۱۲-۱۸/۱۹ | **ادغام PR #502 (`2.50.21` زنده ✅ → `849c9ea`) + آمادهٔ نصب شدن `sa-gp-child 2.50.22` (فاز `11-الف`: ارتفاع `483/483` + ۶ شاخص اقلیمی)**

- **قانون دائمی مالک:** در پایان **هر گزارش** تعداد فازهای باقی‌مانده تا اتمام پروژه صریحاً ذکر شود.
- **ادغام PR `#502` (`2.50.21`):** پس از تأیید زندهٔ `8/8` `fetch_page` روی `sarzaminaryan.ir`، PR **#502** با `--squash` در `main` ادغام شد (**`849c9ea`**). LFS زنده با تأیید مالک (`keep_1404_q2`) روی تابستان ۱۴۰۴ درجهٔ `A` باقی ماند.
- **دلتای مستقیم `sa-delta-2.50.21-to-2.50.22.zip` (`6` فایل، بازشده `2,554,516` B، `0` مغایرت):** **`441,887` B**، MD5 **`8585f25f2c7d27f1993273abe0699b3f`**، SHA-256 **`da74364b1b72684e75fddba94b8ac1940ba4955f3fefdc73f5829e746aa8e491`**، درایو **`1JcFN_YwrNeLGKMtHhkUDqyFQxawP2lCq`**. ارتقای شاخص‌های زنده از `36` به **`43`** (`36` درجهٔ `A` + `7` درجهٔ `B`): `elevation_m` (`Copernicus DEM GLO-90`، درجهٔ `A`، `483/483` شهرستان شامل هر ۵۴ شهرستان جدید + ۳۱ مرکز استان) و ۶ شاخص اقلیمی ۲۵ساله (`2001–2025`، `NASA POWER v2.10.2` `MERRA-2`/`CERES SYN1deg`، درجهٔ `B`، ۳۱/۳۱ استان، گروه `climate`) با افشای شفاف تفکیک سلولی `~50 km` و اختلاف ارتفاع مدل سلول (به‌ویژه البرز `2,429 m` در برابر کرج `1,341 m`). `SIS v1.0` صفر تغییر.

## ۲۰۲۶-۱۲-۱۸ | **ادغام PR #501 (`2.50.20` زنده ✅ → `69004b4`) + آمادهٔ نصب شدن `sa-gp-child 2.50.21` (زیرساخت کامل فاز `10`)**

- **قانون دائمی مالک:** در پایان **هر گزارش** تعداد فازهای باقی‌مانده تا اتمام پروژه صریحاً ذکر شود.
- **ادغام PR `#501` (`2.50.20`):** با تأیید صریح مالک و سبز بودن CI (`5/5`)، PR **#501** با `--squash` در `main` ادغام شد (**`69004b4`**).
- **دلتای مستقیم `sa-delta-2.50.20-to-2.50.21.zip` (`9` فایل، بازشده `1,170,887` B، `0` مغایرت):** **`316,334` B**، MD5 **`2328b7ca97320acd776d8ffdfc02c8cb`**، SHA-256 **`cd9a0352756b4f3a3615d785a6948325586a4d90eea2539bf984af8e52ada06c`**، درایو **`1WTk_zmuAb0m5EXEJ_MuW83XC-1cJLRvH`**. شامل `ingest-lfs` + حذف کامل رشته‌های ثابت LFS از قالب (حفظ تابستان ۱۴۰۴ درجهٔ `A` تا دریافت PDF رسمی `6305050.pdf` از مالک)، گسترش `ingest-census-1405` به ۸ شاخص + مشتق‌ها + هم‌ترازی بدون حدس ۵۴ شهرستان جدید، نمایش `methodology_break`/`boundary_adjusted` و بخش `§8` (`#method-census-1405`) در روش‌شناسی، و پیش‌نویس/شبیه‌ساز آفلاین `SIS v2` (`06-SIS-V2-SENSITIVITY-REPORT.md`؛ `SIS v1` زنده تا `2027-03-18` قفل است).

## ۲۰۲۶-۱۲-۱۸ | **ادغام PR #500 (`2.50.19` زنده ✅ → `8231472`) + آمادهٔ نصب شدن `sa-gp-child 2.50.20` (تکمیل بخش‌های داخل قالب فاز `12`)**

- **قانون دائمی مالک:** در پایان **هر گزارش** تعداد فازهای باقی‌مانده تا اتمام پروژه صریحاً ذکر شود.
- **ادغام و تأیید زندهٔ `2.50.19`:** بررسی زنده روی `sarzaminaryan.ir` تأیید کرد `Version: 2.50.19` فعال است (سال‌های بدون ویرگول، فاصله تا تهران + `پایتخت` در یابنده، لینک مستقیم `/city/tehran/` و `/city/ahvaz/` و `/city/qom/` و `/city/isfahan-city/`، حذف `..` در `world_honors_total`، روش‌شناسی `۳۵ شاخص پایه` + منابع جدید، خلاصهٔ خودکار مقایسه و رادار SVG `SIS`). PR **#500** با `--squash` در `main` ادغام شد (**`8231472`**).
- **دلتای مستقیم `sa-delta-2.50.19-to-2.50.20.zip` (`9` فایل: `8` `MOD` + `1` `NEW`، بازشده `1,223,347` B، `0` مغایرت):** **`327,416` B**، MD5 **`23e1abf4310e6bb822a4de3048b75af4`**، SHA-256 **`8693eeeb1876b430a8d35a035936e9c9346b4aec8874e9edfe9f47f0e64fb786`**، درایو **`1mjezT_SZiFhchoLdZGdZXrqwq3lQjw6_`**. شامل ویجت تعاملی ۱سؤالی آزمونک ۲۴سؤالی `#sa-rank-quiz` (`build_phase12.py` + `rankings-quiz.php`)، هم‌ترازی جدول مقایسه با خلاصهٔ خودکار، و تبدیل `<aside class="sa-rank-notables">` به `<div role="note">`.

## ۲۰۲۶-۱۲-۱۸ | **ادغام PR #499 (`2.50.18` زنده ✅ → `9c94bb4`) + آمادهٔ نصب شدن `sa-gp-child 2.50.19` (پالایش فاز `9` + آماده‌سازی `10-الف` + فاز `12`)**

- **ادغام و تأیید زندهٔ `2.50.18`:** ممیزی زنده تأیید کرد `Version: 2.50.18` روی سایت فعال است (`/rankings/`، `/iran-map/` با عنوان واقعی برگه `page-2628`، ریدایرکت `/dashboard/ → /iran-map/`، `?indicator=latitude_deg` بدون ستاره با نشان `توصیفی`، `?indicator=world_honors_total`، فیلتر SSR `?f_season=sp&f_honor=wh` با `12/61` و `/rankings/methodology/`). PR **#499** با `--squash` روی `main` ادغام شد (**`9c94bb4`**).
- **دلتای مستقیم `sa-delta-2.50.18-to-2.50.19.zip` (`9` فایل `MOD`، بازشده `2,615,569` B، `0` مغایرت):** **`461,642` B**، MD5 **`2bbe06ff3af41c7292e5ba4385d0f109`**، SHA-256 **`5b8e1abb2e3149a8fbb98c95557828cdb9fd98b16c9231d1c46ca76ca2dec0db`**، درایو **`1OCkUzgDHJwnH_FgBZizf2UohZiCeHe2h`**. شامل رفع ۶ ریزنکتهٔ زندهٔ `2.50.18`، خط‌لولهٔ آمادهٔ `ingest_census_1405.py` + `05-CENSUS-1405-AND-SIS-V2-PLAN.md` (بدون عدد پیش‌دستانه)، نمودار رادار SVG خالص ۶ خوشهٔ `SIS`، خلاصهٔ خودکار مقایسه به سبک Numbeo، نوار چهره‌های نامدار `/tarin-ha/` و `tools/instagram/export_irangeo_slides.py`.

## ۲۰۲۶-۱۲-۱۸ | **ادغام PR #498 (`2.50.17` زنده ✅) + تغییر اسلاگ `iran-map` + تکمیل فنی فاز `9` نسل ۲ (`sa-gp-child 2.50.18` — آمادهٔ نصب روی `2.50.17`)**

- **ادغام و تأیید زندهٔ `2.50.17`:** پس از تأیید نصب و بررسی زندهٔ سایت (`Version: 2.50.17`)، PR **#498** با `--squash` روی `main` ادغام شد (**`cd1442a`**). مالک هم‌زمان اسلاگ برگهٔ داشبورد را در وردپرس از `dashboard` به **`iran-map`** تغییر داد (`/iran-map/` در `/wp-sitemap-posts-page-1.xml` زنده شد و `/dashboard/` قدیمی ۴۰۴/خطای واکشی داد).
- **دلتای مستقیم `sa-delta-2.50.17-to-2.50.18.zip` (فاز `9` + پاک‌سازی‌ها — مستقیم از `baselines/2.50.17.json`):** **`14` فایل** (`12` ویرایش + `2` جدید، بازشده `2,740,542` B، `0` مغایرت)، **`495,544` B**، MD5 **`6cecc02b49291b7d77c122eba46ce1e7`**، SHA-256 **`fe91f87de1e975f61129d0c63d4430b003bd4e95084f8c7d451ea2937ce3f4e8`**، آپلودشده در درایو (**`1lliGUvihLHS5Wd0XNyWgVUrGvBoq95it`**). زیپ کامل `sa-gp-child-2.50.18.zip` (`baselines/2.50.18.json` = `598` فایل): SHA-256 `ee1d88190c26e14ea69e011e615b5db8dcae7ab7949b5d861606eed7048826a2`.
- **تحویلی‌های فاز `9` (`sa-gp-child 2.50.18`):** (۱) `irangeo/scripts/build_phase9.py` قطعی (`--check` متصل به `validate.py`)، `tourism_phase9.json` و `data/rankings-tourism.php` (`167,792` B، `483` شهرستان یابنده)، ارتقای `global_top10` به `live_unesco_2026_48com`؛ (۲) **`4` شاخص جدید استانی** درجهٔ `A` در گروه «گردشگری و میراث جهانی» (`32 → 36` شاخص فعال؛ `rankings-irangeo.php` = `21` شاخص / `4,481` ردیف / `1,270,316` B): `unesco_wh_dossiers_count`، `unesco_wh_standalone_count` (جمع `22`)، `unesco_biosphere_count` (`14` ذخیره تا دالانکوه–قمیشلو ۲۰۲۶) و `world_honors_total`؛ (۳) بخش‌های جدید `/rankings/` بدون افزونه و بدون `innerHTML` جدید (`inc/rankings-tourism.php`): جایگاه جهانی یونسکو ۲۰۲۶ (`#sa-rank-global`: کل جهان `1,273` در `173` کشور، `Top-10` با رتبهٔ `10` ایران [`30` اثر = `28C/2N`، `1` خاورمیانه، جلوتر از ژاپن و آمریکا با `27`]، مقایسه با `7` همسایهٔ زمینی + عربستان، جدول `31` استان با تفکیک آثار سریالی [`54` کاروانسرا، `9` باغ، `11` قنات]، `3` ژئوپارک، `6` شهر خلاق شامل کاشان ۲۰۲۵، و `7` روستای شبکهٔ UN Tourism با **تفکیک رسمی `6` نشان رسمی [`قلعه‌بالا` ۲۰۲۶] + `1` برنامهٔ ارتقا [`موئیل` ۲۰۲۶]**)، یابندهٔ تعاملی مقصد «کجا و کِی برویم؟» (`#sa-rank-finder` با SSR اولیه + فیلتر آنی روی `483` شهرستان + پارامترهای `f_*` در `sa_rankings_is_filtered_request()` برای `noindex`)، و تقاضای فصلی سفر (`#sa-rank-seasonal`، درجهٔ `B` شفاف از `tools/season-priority/score.py` شامل `38` شهرستان و ۱۰ استان اول اقامت شبانهٔ مرکز آمار با یادداشت صریح سهم `52%`/`59%` دیدار اقوام).
- **پاک‌سازی‌های همراه:** (الف) حذف ستاره‌های ارزشی برای ۵ شاخص صرفاً توصیفی جغرافیایی و جایگزینی با نشان خنثی «توصیفی» (`.sa-rank__score--neutral`)؛ (ب) هم‌ترازی اسلاگ `iran-map` در `inc/{activation,dashboard,seo}.php`، پرهیز از ثبت rewrite `^iran-map/?$` با اولویت `top` وقتی برگهٔ منتشرشدهٔ `iran-map` وجود دارد، و ریدایرکت `301` از `/dashboard/` به `/iran-map/` فقط در حالت `404`؛ (ج) تکمیل نشان `کندوان` و `مرنجاب` در `data/attractions.php`؛ (د) اصلاح دقت نکتهٔ BTV 2026 (`موئیل` = برنامهٔ ارتقا) و `27` ICH در `docs/iran-city-ranking/04-V2-RESEARCH-AND-ROADMAP.md`.
- **آزمون‌ها:** `irangeo` **`37/37`** (شامل `test_phase9.py`)، `ruff check irangeo --config irangeo/pyproject.toml` تمیز، `validate --check-build` (`diff=0` روی `21` شاخص / `4,481` ردیف)، `report --strict` (`235,896 / 389,120` B، `153,224` B حاشیه)، `test-rankings.php` **`45,404`**، `test-rankings-lfs.php` **`141`**، `test-dashboard-home.php`، `test-dashboard-v242.php`، ۳/۳ `test-seo*` + ۱۰ تست PHP-WASM دیگر همگی سبز، `TOKEN_PARSE` ۱۰/۱۰ سبز، `node --check`، `test_no_array_cast.py`، `test_relation_html.py` و `test_v01_and_build.py` همگی سبز.

## ۲۰۲۶-۱۲-۱۸ | **ادغام PR #497 (`2.50.15` زنده ✅) + تکمیل فنی فاز `8` نسل ۲ (`sa-gp-child 2.50.17` — آمادهٔ نصب روی `2.50.15`)**

- **ادغام و تأیید زندهٔ `2.50.15`:** پس از تأیید نصب و رضایت ظاهری مالک، PR **#497** با `--squash` روی `main` ادغام شد (**`5d314b7`**). بررسی زنده (`fetch_page`) روی `/rankings/` و `/wp-content/themes/sa-gp-child/style.css` تأیید کرد سایت زنده همچنان روی **`2.50.15`** است (`2.50.16` نصب نشد).
- **دلتای ترکیبی `sa-delta-2.50.15-to-2.50.17.zip` (شامل کل فاز `8` + اصلاحیهٔ CI `2.50.17` — مستقیم از `baselines/2.50.15.json`؛ جایگزین `2.50.16`):** `11` فایل، **`455,793` B**، MD5 **`26944da15b9328b39f642b990d93c691`**، SHA-256 **`9242b1124cc78eab3406b610e5bed51a0575876ffe9bc8ef2c8b7fab770a6c8b`**، آپلودشده در درایو (**`1rjCoUx_s3M7nuiJhRmcIixyCmta4iAr_`**).
- **اصلاحیهٔ `2.50.17` (پس از خطای CI گام ۲۵ `render-contract-fixture` در PR `#498`):** (۱) تغییر نام استان در `.sa-rank-strip__loc` به متن سادهٔ `<strong>` (حذف لینک دوم `<a href="/province/...">` درون `<article>` هر شهرستان برای رعایت قرارداد لینک متقابل)؛ (۲) دقیق‌سازی یادداشت نقشهٔ ۴۷۸ شهرستان (`۴۲۷` کددار رنگی + `۵۱` خاکستری؛ `۶` غایب شامل پلدختر، مانه و `۴` شهرستان تازه‌تأسیس)؛ (۳) افزودن پشتیبانی `aliases` در `sa_dashboard_attractions_with_articles()` (`inc/dashboard.php`) برای اتصال `۱۴` جاذبهٔ دارای اسلاگ متفاوت به مقالات زنده.
- **۵ تحویلی پیاده‌شده در فاز `8` (`2.50.16` — `DEC-20261218-08`):** (۱) نقشهٔ تعاملی ۴۷۸ شهرستان ایران با بارگذاری تنبل در `/rankings/` (`sa_rankings_county_map_html()` + `initCountyMaps()` با `IntersectionObserver`، صفر `innerHTML`، `0` بایت اضافه در نمای استان، پالت یکسان ۵پله، زوم خودکار روی `viewBox` استان فیلترشده + دکمهٔ «نمای کل ایران»)؛ (۲) افزودن **`7` شاخص جدید با درجهٔ اطمینان `A`** در `irangeo` (`25 → 32` شاخص فعال، `build_phase8.py` قطعی): `distance_to_tehran_km`، `distance_to_capital_km`، `latitude_deg`، `longitude_deg`، `neighbor_provinces_count`، `household_count_1395` و `household_size_1395` (`SIS v1.0` صفر تغییر)؛ (۳) رفع `[BUG-20261218-02]` در `data/province-profiles.json` (`12` اصلاح: خانوار ۹ استان شامل تهران `4,748,863 → 4,288,563` با جمع دقیق `24,196,035` [`DIFF=0`]، جمعیت زنجان `1,057,611 → 1,057,461` با جمع `79,926,270`، شمار شهرستان آذربایجان شرقی `23 → 22` و خوزستان `30 → 29` با جمع `483`) + قفل دائمی CI در `irangeo/scripts/validate.py`؛ (۴) همگام‌سازی `data/attractions.php` با هر **۳۰ پروندهٔ میراث جهانی یونسکو ایران تا ۲۰۲۶** (`whc.unesco.org`؛ `80 → 87` آیتم، نشان یونسکو برای قلعه الموت ۲۰۲۶ و جنگل ابر + افزودن ۷ پروندهٔ جامانده + `aliases` مقاله‌های زنده) + شفاف‌سازی مغایرت `80 vs 94` با `attractions_published` در `inc/dashboard.php` و `dashboard.js`؛ (۵) کارت جمع‌وجور «رتبه و موقعیت» در بالای صفحات شهرستان و استان (`.sa-rank-strip__loc` شامل استان، فاصله تا تهران/مرکز استان، جمعیت ۱۳۹۵، پلاک از `county-plates.php` و یادداشت کوتاه به‌روزرسانی ۱۴۰۵، با حفظ دقیق `4` چیپ `.sa-rank-strip__chip`).
- **آزمون‌ها:** `test-rankings.php` **`44,889`**، `test-rankings-lfs.php` **`141`**، `test-seo-coord-archive-fixes.php` + `49` تست PHP-WASM دیگر سبز (`4` تست محیطی `STDERR`/خارج از `/t` فقط در CI)، `irangeo` **`30/30`** (شامل `test_phase8.py`)، `ruff` تمیز، `validate --check-build` (`diff=0` روی `17` شاخص / `4,357` ردیف)، `report --strict` (`221,617 / 389,120` B)، `node --check`، `test_no_array_cast.py`، `test_v01_and_build.py` (`baselines/2.50.16.json` = `596` فایل) همگی سبز.

## ۲۰۲۶-۱۲-۱۸ | **بستهٔ تثبیت پیش‌فاز نسل ۲ (`sa-gp-child 2.50.15` — آمادهٔ نصب روی `2.50.13`) + تأیید اصولی `فاز ۸ تا ۱۲`**

- **تأیید مالک:** مالک انجام هر ۵ فاز نسل ۲ (`8–12`) را تأیید کرد؛ **به شرط** اجرای یک بستهٔ تثبیت پیش‌فاز (`2.50.15`) پیش از شروع فاز `8`.
- **دلتای ترکیبی `sa-delta-2.50.13-to-2.50.15.zip` (شامل هر دو `2.50.14` و `2.50.15` — مستقیم از `baselines/2.50.13.json`):** `19` فایل، `354,105` B، MD5 `79358f695e6f58edf49a70a772f34401`، SHA-256 `649f2cfe3e5913102f8de72ea5ac07afa457ebad80a76926603bea33ebb0e46f`، آپلودشده در درایو (**`1G5hRk0UvRe0jPym_5cnUSrIuXA9xkRnA`**). مالک باید از نصب `2.50.14` صرف‌نظر کند و مستقیم `2.50.15` را نصب نماید.
- **موارد پیاده‌شده در `2.50.15`:** (۱) رفع ۳ علت ریشه‌ای بریدگی موبایل `/rankings/methodology/` (تبدیل `22` ارجاع خام RGB-triplet `var(--sa-*)` به `--sa-rank-*`، افزودن `min-w-0` در `page.php` و `grid-template-columns: minmax(0, 1fr)` / `.sa-page--methodology` تمام‌عرض، و بازنویسی `h2` قرمز `#f03f2b` و زیرخط‌های `.sa-2026-prose`)؛ (۲) سرتیترهای متحرک HTML/CSS (`sa_rankings_section_hub_html()` با ۶ کارت و `.sa-rank__head--anim` با احترام به `prefers-reduced-motion: reduce`)؛ (۳) بستن کامل ایندکس جست‌وجوها و فیلترها (`noindex, follow` + هدر HTTP `X-Robots-Tag: noindex, follow` برای `/rankings/`، `/rankings/methodology/` و `is_search()` + پوشش `?q=`/`?s=`/`?search=` خالی و `?sa_rank_pdf=1` + `rel="nofollow"` روی لینک‌های فیلتر/صفحه‌بندی/CSV/PDF/مقایسه؛ بدون `Disallow` مخرب در `robots.txt`)؛ (۴) بخش `#method-ownership` با تصریح مالکیت و مرجعیت انحصاری «سرزمین آریان» بر روش رتبه‌بندی (با تفکیک منابع خام مرکز آمار/OSM)، مجوز ظریف استفاده با ذکر نام و جعبهٔ استناد با کپی یک‌کلیک؛ (۵) دانلود PDF با واترمارک قطری و نام سایت در پایان جداول رتبه‌بندی و LFS (`?sa_rank_pdf=1`، بدون افزونه، فونت محلی `Vazirmatn-Variable.woff2`، تمام ردیف‌های فیلتر فعال، `X-Robots-Tag: noindex, nofollow`) + دکمهٔ چاپ/PDF صفحهٔ روش‌شناسی؛ (۶) تک‌دکمهٔ اشتراک‌گذاری با هایلایت زرد (`inc/share.php`، `assets/{css,js}/share.*`، نگهبان `static` برای دقیقاً ۱ دکمه در هر صفحه، حذف بلوک تکراری `.cc-share`، شیت `navigator.share` + ۱۱ شبکه شامل تلگرام/واتساپ/ایتا/بله/ایکس/لینکدین/فیس‌بوک/ردیت/پینترست/ایمیل/پیامک + کپی لینک).
- **آزمون‌ها:** `test-rankings.php` **`37,260`**، `test-rankings-lfs.php` **`141`**، ۱۵/۱۵ بررسی نحو PHP (`TOKEN_PARSE`)، ۱۴ تست دیگر PHP-WASM، `node --check`، `test_no_array_cast.py`، `irangeo` **`26/26`**، `report --strict` (`209,171 / 389,120` B)، `test_v01_and_build.py` (`baselines/2.50.15.json` = `596` فایل) همگی سبز. PR `#497` به‌روز شد (در انتظار نصب و تأیید مالک برای ادغام).

## ۲۰۲۶-۱۲-۱۸ | **کارهای تکمیلی فاز `7` (PR #496 ادغام ← `33ad40a` + دلتای `2.50.14`) و پژوهش/فازبندی نسل ۲ (`فاز ۸ تا ۱۲`)**

- **ادغام PR #496:** پس از سبز شدن هر ۳ چک، `gh pr merge 496 --squash` روی `main` ادغام شد (**`33ad40a`**). پروندهٔ بستن فازهای پایه (`8/8`) روی `main` تثبیت شد.
- **بستهٔ اصلاحات تکمیلی `sa-gp-child 2.50.14` (آمادهٔ نصب؛ سایت زنده فعلاً روی `2.50.13`):** رفع هر ۲ نکتهٔ بسیار کوچک ظاهری فاز `7` + پشتیبانی `peer` در CSV (`inc/rankings.php`): (۱) نوار KPI دقیق در نماهای فیلترشده (میانگین واقعی شهرستان‌ها `۶۱٫۷` برای `SIS` شهرستانی و «میانگین استان‌ها» برای استان؛ بیشینه/کمینه در محدودهٔ فعال با برچسب «بیشترین/کمترین در هم‌گروه» یا «در فهرست»)؛ (۲) انتقال `?peer=` در `sa_rankings_csv_url`/`sa_rankings_csv_rows`/`sa_rankings_maybe_csv` همراه با ستون «رتبه در هم‌گروه» و نام فایل `-peer-<band>.csv`؛ (۳) کمک‌کنندهٔ `sa_rankings_esc_ascii_tokens()` برای محافظت `UTF-8 (BOM)`، `UTF-8`، `SIS v1` و `log_minmax` داخل `<code class="sa-rank-code" dir="ltr">`. آزمون‌ها: `test-rankings.php` **`37,239`**، `test-rankings-lfs.php` **`141`**، `test-seo-coord-archive-fixes.php`، `test-guide-cpt.php`، `irangeo` **`26/26`**، `report --strict` و `test_v01_and_build.py` همگی سبز؛ صفر `(array)` cast جدید. دلتای `sa-delta-2.50.13-to-2.50.14.zip` (`4` فایل، `253,879` B، SHA-256 `dd313c6520996d67ce245dafe64f766cad34245db672edbd5ae701e1c4cff045`، MD5 `c3b776d36aa4d7cd78e08fd484ed7df1`) در درایو (**`1g-RBotBeykE-kacvzJelz_xlc54_lOk_`**) آپلود و هش‌چک شد.
- **پژوهش راهبردی و نقشهٔ راه پیشنهادی نسل ۲ (`docs/iran-city-ranking/04-V2-RESEARCH-AND-ROADMAP.md`):** ممیزی کامل دارایی‌های داخلی (`iran-counties-map.js` ۴۷۸ شهرستان، `region-facts.php` ۴۸۴ مختصات، `attractions.php` با ۲۶ یونسکو در برابر ۳۰ اثر واقعی، `season-priority/score.py`، `tarin-ha.php` ۱۳۶ چهره، `counties-insights.json` ۴۹ شهرستان، `iran_stats_bank.py` ۵۵ متریک [بیشتر خبری و ناقص — قرنطینه برای ورود مستقیم]، `gsc-2026-12-08.json` و Supabase `cm_posts=681`) + پژوهش وب دسامبر ۲۰۲۶ (اتمام میدان سرشماری ثبتی‌مبنای ۱۴۰۵ و انتشار اولیه در پایان بهمن/هفتهٔ اول اسفند ۱۴۰۵ هم‌زمان با بازنگری `SIS v1` در `2027-03-18`؛ ۳۰ اثر یونسکو ایران با قلعه الموت ژوئیه ۲۰۲۶ = رتبهٔ ۱۰ جهان و ۱ خاورمیانه؛ ۷ روستای برتر UN Tourism با موئیل و قلعه‌بالا ۱۱ دسامبر ۲۰۲۶). فازبندی پیشنهادی **`فاز ۸ تا ۱۲`** ثبت و در انتظار تأیید مالک است (هیچ فازی از نسل ۲ هنوز کدنویسی نشده).

## ۲۰۲۶-۱۲-۱۸ | **بستن فاز `7` (`2.50.13` زنده ✅) — تکمیل کامل پروژهٔ رتبه‌بندی شهرهای ایران (`۸/۸` فاز فعال)**

- **بستن فاز `7` (`sa-gp-child 2.50.13` ✅ — پایانی):** PR **#495** در `4a79ae8fc769ba12f6e1fca72d3dc17feb7279a9` ادغام شد (`Build gates` push **`50318723507`** و `Release child theme` **`50318723502`** سبز). مالک دلتای `1fnwMGSn0ntqzW6HQW8oj3pzggOBrynyI` را نصب کرد؛ اجرای `wp-agent.yml` **`50319323175`** → **`7793fe9`** سبز شد (`ok=true`، `theme="2.50.13"`، به‌روزرسانی `sa_seo_title`/`sa_seo_description` برگهٔ `8227` به ۲۵ شاخص با **`backup_id: 8242`**، `cache-purge: all`، **۱۵/۱۵ پروب HTTP `200`**، `Dataset` **منحصراً** روی `/rankings/`، `follow, noindex` روی ۶ فیلتر، هر دو CSV `sis` بدون کش `7,499` B / `107,598` B). بازبینی زنده (`fetch_page`) همگی `SIS v1` استان/شهرستان، بازتوزیع وزن `۲۲/۲۲/۲۲/۱۷/۱۷٪`، فیلتر `peer=small` (`113` شهرستان)، ستون `تغییر (۹۰←۹۵)` (هرمزگان/قم `▲ ۲`، بوشهر تراکم `▲ ۳`)، `/rankings/methodology/` (۲۵ شاخص، بخش ۷، تاریخ اسفند ۱۳۹۱ طبس، خوانش کشوری سهم جمعیت، محافظت `<code>` در `jalilian/iran2016census`/`GPL-3.0`/`ODbL`/`UTF-8`) و سایت‌مپ `2026-12-18T14:40:00+00:00` برای هر دو برگه را تأیید کرد. سند `docs/live-site/rankings-2.50.13-status.md` بسته شد (۲ نکتهٔ بسیار کوچک غیرمسدودکننده برای بازنگری بعدی ثبت شده است).
- **وضعیت کل نقشهٔ راه:** **`۸ از ۸` فاز فعال بسته** (`0-الف، 0، 1، 3، 4، 5، 6، 7`؛ فاز `2` منسوخ) — **۰ فاز باقی‌مانده**. موارد اختیاری/موکول: بازنگری ۹۰روزهٔ وزن‌های `SIS v1` در **`2027-03-18` (۲۷ اسفند ۱۴۰۵)**، موج‌های ۲/۳ داده (پس از تأیید منابع رسمی و `[BUG-20261218-02]`) و جدول جهانی Top-10 (`deferred_pending_verified_source`).

## ۲۰۲۶-۱۲-۱۸ | فاز `6` ✅ بسته (`2.50.12` زنده) و فاز `7` (پایانی) ⏳ آمادهٔ نصب (`sa-gp-child 2.50.13` — تکامل) · پیشرفت: **۷/۸ بسته، فقط ۱ فاز باقی‌مانده (`7` — آمادهٔ نصب)**

- **بستن فاز `6` (`sa-gp-child 2.50.12` ✅):** PR **#494** در `778efd92a47e6acf91c4fd0beff9822761815cd3` ادغام شد (`Build gates` `50311781608` و `Release child theme` `50311781514` سبز). مالک دلتای `1lgdsDXqXv_tD8RgZ5AWXHgLr-tQCkiZP` را نصب کرد؛ اجرای `wp-agent.yml` **`50312329896`** → **`a0309200`** سبز شد (`ok=true`، `id=8239`، `backup_id=8240`، انتشار `/rankings/methodology/` فرزند `8227`، `cache-purge: all`، **۱۳/۱۳ پروب HTTP `200`**). بازبینی زندهٔ ۸ نشانی (`fetch_page`) همگی را تأیید کرد و ۴ نکتهٔ ریز برای فاز `7` ثبت شد. سند `docs/live-site/rankings-2.50.12-status.md` بسته شد.
- **تکمیل فنی فاز `7` (`sa-gp-child 2.50.13` — `DEC-20261218-07`):**
  - `irangeo/`: افزودن `engine/composite.py`، `specs/sis.yaml` (`SIS v1`، درجهٔ `B`، ۶ خوشه `۲۰/۲۰/۲۰/۱۵/۱۵/۱۰` از ۱۵ شاخص هم‌سال ۱۳۹۵ در استان و ۱۲ در شهرستان با پوشش وزنی ۹۰٪، صفر شمارش مضاعف، بازتوزیع `Σ(wᵢ·cᵢ)/Σwᵢ`، موعد بازنگری ۹۰روزه `2027-03-18` / ۲۷ اسفند ۱۴۰۵)، `scripts/{build_evolution,monitor}.py`، CLIهای `build-evolution` و `report --strict`؛ یکدست‌سازی تاریخ طبس در `population_growth_1390_1395.yaml` به اسفند ۱۳۹۱؛ تولید `data/rankings-irangeo.php` (`807,806` B، `10` شاخص، `2,455` ردیف، **`diff = 0`**). نسخهٔ جهانی Top-10 تا تأیید منابع رسمی مستنداً موکول شد (`deferred_pending_verified_source`).
  - قالب (`inc/rankings.php`، `assets/js/rankings.js`، `assets/css/rankings.css`): `SA_RANKINGS_DATA_UPDATED = 2026-12-18T14:40:00+00:00`؛ اسلایدر وزن دلخواه SSR-امن (`initSisSliders` بدون `innerHTML`، `#w=...`)؛ فیلتر هم‌گروه `?peer=` (`small: 113` · `medium: 228` · `large: 88`، `noindex, follow`) و ستون «رتبه در هم‌گروه»؛ ستون و نشان تغییر رتبه ۱۳۹۰→۱۳۹۵ (`10` جابه‌جایی در `population`/`density`/`share`)؛ بخش ۷ در `/rankings/methodology/`؛ ارتقای `Dataset` به ۲۵ شاخص؛ و رفع هر ۴ نکتهٔ فاز `6` (محافظت `<code class="sa-rank-code" dir="ltr">`، تاریخ اسفند ۱۳۹۱ طبس، خوانش کشوری `population_share >= 99.9` و ترمیم `post_modified_gmt = 0000-00-00 00:00:00` در `sa_rankings_sitemap_lastmod()`). حجم بسته `190,319 B / 380 KB`.
  - آزمون‌ها: `irangeo` `26/26` سبز، `validate --check-build` (`diff=0`)، `report --strict` (`OK`)، `node --check rankings.js`، `test-rankings.php` (`37,233`)، `test-rankings-lfs.php` (`141`)، `test-seo-coord-archive-fixes.php`، `test_no_array_cast`، `test_memory_protocol` (`7/7`)، `test_live_write_policy` (`5/5`)، `check_banned` روی `outbox/8227.seo-v25013.meta.json` (`43`/`139` کاراکتر، فارسی خالص) و `test_v01_and_build.py` (`baselines/2.50.13.json`، `593` فایل) همگی سبز.
  - دلتا در درایو (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`): `sa-delta-2.50.12-to-2.50.13.zip` — ID **`1fnwMGSn0ntqzW6HQW8oj3pzggOBrynyI`** (`7` فایل، `364,417` B، SHA-256 `7aaaf25396179af36d4d6e728daec29cb91908162f3c2db69605ef54934b06b5`، MD5 `41047505367a2e3ef927d31eb6c71a8f`). کار تأیید زنده: `tools/wp-agent/jobs/20261218-p7-verify-2.50.13.json`. گزارش: `docs/live-site/rankings-2.50.13-status.md`.
- **قدم بعدی:** پس از «نصب شد» مالک ← ادغام PR (در صورت سبز بودن CI) ← اجرای `20261218-p7-verify-2.50.13.json` روی `main` ← بستن فاز `7` (**۸/۸ کامل**).

## ۲۰۲۶-۱۲-۱۸ | فاز `5` ✅ بسته (`2.50.11` زنده) و فاز `6` ⏳ آمادهٔ نصب (`sa-gp-child 2.50.12` — سئو و روش‌شناسی) · پیشرفت: **۶/۸ بسته، ۲ فاز باقی‌مانده (`6, 7`)**

- **بستن فاز `5` (`sa-gp-child 2.50.11` ✅):** PR **#493** در `3d6e1d4f8807c8558bb8f206872e2609a7cd47c2` ادغام شد (`Build gates` push **`50283682297`** و `Release child theme` **`50283682083`** سبز). مالک دلتای `1-BjImERCgU1orMqkevwsfUbMx8lWs27S` را نصب کرد؛ اجرای `wp-agent.yml` **`50308170456`** → **`56419c5`** سبز شد (`ok=true`، `theme="2.50.11"`، تغییر متای `8227` به «۲۴ شاخص رسمی» با **`backup_id: 8238`**، `cache-purge: all`، **۱۹/۱۹ پروب HTTP `200`**، `h1=1`، `Dataset` **فقط** روی `/rankings/`، `follow, noindex` روی ۹ فیلتر، ۳ CSV بدون کش و با BOM). بازبینی زندهٔ ۹ نشانی (`fetch_page`) همگی ارقام موج ۱ (از جمله مقایسهٔ تهران/اصفهان `14` در برابر `4` از `18` شاخص، رشد طبس‌هم‌تراز `۲٫۵۳٪` یزد تا `−۰٫۲۳٪` همدان، `/province/tehran/` با `24` شاخص و `/city/shiraz/` با `18` شاخص) را تأیید کرد. معیار خروج `≥ 20` شاخص با `24` شاخص محقق شد؛ سند `docs/live-site/rankings-2.50.11-status.md` بسته شد.
- **تکمیل فنی فاز `6` (`sa-gp-child 2.50.12` — `DEC-20261218-06`):**
  - `inc/rankings.php`: ثابت `SA_RANKINGS_DATA_UPDATED` (`2026-12-18T13:47:00+00:00`)؛ ارتقای کامل `sa_rankings_dataset_schema()` (`identifier`، `version`، `dateModified`، `keywords`، `measurementTechnique`، `spatialCoverage` با `Q794`/`IR` و **۲۴ `DataDownload` CSV** — منحصراً روی `/rankings/`، بدون `FAQPage`/`Table`)؛ صفحهٔ عمومی روش‌شناسی (`sa_rankings_methodology_page_html()`، فیلتر خودکار `sa_rankings_methodology_page_content()` روی `the_content`، `[sa_rankings_methodology]`، `sa_rankings_methodology_page_url()` بدون ۴۰۴، جدول دقیق امتیاز/ستاره مطابق `irangeo/engine/scoring.py`، ۵ روش نرمال‌سازی، `MAD > 3.5`، هم‌ترازی البرز/طبس `69,658`، `A/B/C`، ۵ پرسش متداول دیده‌شده، اصلاح متن گرد کردن در `sa_rankings_methodology_html()`، لینک‌های دوسویه در نوار کاوش و سطر منبع، بارگذاری صرفاً CSS روی صفحهٔ فرزند، ترجمهٔ `Rankings` در breadcrumb فرزند و `sa_rankings_sitemap_lastmod()`).
  - `inc/seo.php`: افزودن `twitter:description` و `twitter:image`؛ افزودن `/rankings/` و (در صورت انتشار) `/rankings/methodology/` به `sa_llms_txt_content()`.
  - `assets/css/rankings.css`: افزودن استایل‌های `.sa-rank-method__*` (`+4.9 KB`؛ کل بسته `176,819 B / 380 KB`).
  - آزمون‌ها: **۱۴/۱۴** تست PHP WASM (`test-rankings.php` `35,374`، `test-rankings-lfs.php` `141`، `test-ai-visibility`، `test-seo-*`، `test-trust-bundle`، `test-css-min`، `test-home-rails`، `test-agent-bridge`، `test-responsive-*`، `test-heading-levels`، `test-design-2026`)، کل تست‌های Python (`fa_lint` روی `outbox/rankings-methodology.*` با عنوان `51` و توضیح `153` کاراکتر، `live_write_policy`، `wp_agent_jobs`، `upsert_publish`، `ci_coverage`، `workflow_safety`، `build_gate`، `no_array_cast`) و `test_v01_and_build.py` (`baselines/2.50.12.json`، `593` فایل) همگی سبز.
  - پرونده‌های `wp-agent`: `tools/wp-agent/outbox/rankings-methodology.{content.html,meta.json}` و `tools/wp-agent/jobs/20261218-p6-verify-2.50.12.json` (`draft --upsert-slug` + `publish-draft` + `cache-purge` + `13` پروب).
- **بستهٔ دلتا در درایو (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`):** `sa-delta-2.50.11-to-2.50.12.zip` — ID **`1lgdsDXqXv_tD8RgZ5AWXHgLr-tQCkiZP`** (`6` فایل، `272,218` B، SHA-256 `9954c1d2b5d4f7da3c5193a9b3cc9a4a80b7184380b90db20b36e4c13d676ed1`، MD5 `3994bddd57755aa97682b74813a34a0b`). گزارش: `docs/live-site/rankings-2.50.12-status.md`.
- **قدم بعدی:** پس از «نصب شد» مالک ← اجرای `20261218-p6-verify-2.50.12.json` روی `main` ← بستن فاز `6` (**۷/۸**) ← ورود به **فاز `7` (تکامل — آخرین فاز فعال)**.

## ۲۰۲۶-۱۲-۱۸ | فاز `4` ✅ بسته (`2.50.10` زنده) و فاز `5` (موج ۱) ⏳ آمادهٔ نصب (`sa-gp-child 2.50.11` — `16 → 24` شاخص) · پیشرفت: **۵/۸ بسته، ۳ فاز باقی‌مانده (`5, 6, 7`)**

- **بستن فاز `4` (`sa-gp-child 2.50.10` ✅):** PR **#492** در `01218c2e6a6a164e28f290c8107ceaebaddf7163` ادغام شد (`Build gates` push **`50279067291`** و `Release child theme` **`50279067021`** سبز). مالک دلتای `1wJ7LY9xzTZbHzsyhhIVEjBL1YuiMWncX` را نصب کرد؛ اجرای `wp-agent.yml` **`50280353426`** → **`b9dd6ce`** سبز شد (`ok=true`، `theme="2.50.10"`، تغییر متای `8227` به «۱۶ شاخص رسمی» با **`backup_id: 8237`**، `cache-purge: all`، **۱۷/۱۷ پروب HTTP `200`**). بازبینی زندهٔ ۹ نشانی (`fetch_page`) نقشهٔ `sequential`/`semantic`، حذف تکرار LFS، CSV عمومی (`5,021` B و `69,989` B، `cache=''`)، `follow, noindex` روی هر ۷ فیلتر/پیش‌نمایش، مقایسهٔ سریع تهران/اصفهان (`۱۰` در برابر `۴`) و `/province/tehran/` (`16` شاخص، `۱۰۰★★★★★`) را تأیید کرد. سند `docs/live-site/rankings-2.50.10-status.md` بسته شد.
- **تکمیل فنی فاز `5` — موج ۱ (`sa-gp-child 2.50.11` — `DEC-20261218-05`):**
  - رد `data/province-profiles.json` (`+440,201` اختلاف خانوار در برابر `24,196,035` رسمی مرکز آمار، `county_count` `485` در برابر `483`، `[BUG-20261218-02]`) و `data/borders.php` (`verified: false`).
  - افزودن **۸ شاخص رسمی** با اطمینان `A` از سرشماری ۱۳۹۰/۱۳۹۵ (`jalilian/iran2016census`، `208d713f…`، `parse_table1`/`parse_table5` با `0` اختلاف مقابل `iran2016unemployment.csv`): ۴ استانی (`area_km2`، `county_count_1395`، `population_share`، `population_growth_1390_1395` با هم‌ترازی طبس `69,658` و رقم کشوری `1.240084%`) + ۴ استان+۴۲۹ شهرستان (`working_age_share`، `aging_index`، `graduate_unemployment_rate` با `asc`/`semantic`، `female_literacy_rate` با `desc`/`semantic`).
  - `irangeo/scripts/build_wave1.py`، ۱۲ CSV خام در `irangeo/raw/`، ۲۴ خروجی JSON/CSV در `irangeo/data/out/`، فیلدهای اختیاری `palette`/`national_value` در `specs/__init__.py`، و بازتولید `data/rankings-irangeo.php` (`452,228` B، **`9` شاخص**، **`1,995` ردیف**، **۰ اختلاف** در `irangeo diff`، **۰ عبارت قاعدهٔ ۱۴**).
  - به‌روزرسانی `inc/rankings.php` (خواندن `palette`، اعشار `0` در CSV، ۸ میان‌بُر `$featured_keys`، علامت منفی RTL، ۸ خوانش ساده، منبع تکمیلی استان با توضیح طبس، مقدمهٔ `۱۴+۱+۹`، اسکیمای `Dataset` با `2011/2025-09` و `DataDownload` پویا). بدون تغییر در CSS/JS/`data/rankings.php`/`inc/rankings-lfs.php`/`front-page.php`.
  - آزمون‌ها: `ruff` پاک، `validate --check-build` (`PyYAML`+stdlib)، `pytest`/`unittest` (`25/25`)، `test-rankings.php` (`35,292` بررسی)، `test-rankings-lfs.php` (`141` بررسی)، `test-seo-coord-archive-fixes.php`، `test_live_write_policy.py` (`5/5`)، `test_no_array_cast.py`، `test_wp_agent_jobs.py`، `test_ci_coverage.py`، `test_workflow_safety.py`، و `test_v01_and_build.py` (`baselines/2.50.11.json`، `593` فایل) همگی سبز.
  - سئو و راستی‌آزمایی آماده: `tools/wp-agent/outbox/8227.seo-v25011.meta.json` (`145` کاراکتر، «۲۴ شاخص رسمی») و `tools/wp-agent/jobs/20261218-p5-verify-2.50.11.json` (`19` پروب).
- **بستهٔ دلتا در درایو (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`):** `sa-delta-2.50.10-to-2.50.11.zip` — ID **`1-BjImERCgU1orMqkevwsfUbMx8lWs27S`** (`5` فایل، `273,289` B، SHA-256 `bc348c6ad6a30f32491f01232382a5eec3da8636045f74d33a434d0e448b9275`، MD5 `666cbbcbd493402130086e83c4ad7eb3`). گزارش: `docs/live-site/rankings-2.50.11-status.md`.
- **قدم بعدی:** پس از «نصب شد» مالک ← اجرای `20261218-p5-verify-2.50.11.json` روی `main` ← بستن فاز `5` (**۶/۸**) ← ورود به **فاز `6` (سئو و راه‌اندازی)** (**۲ فاز فعال باقی‌مانده پس از بستن فاز `5`: `6, 7`**).

## ۲۰۲۶-۱۲-۱۸ | فاز `3` ✅ بسته (`2.50.9` زنده) و فاز `4` ⏳ آمادهٔ نصب (`sa-gp-child 2.50.10` — لایهٔ نمایش) · پیشرفت: **۴/۸ بسته، ۴ فاز باقی‌مانده (`4, 5, 6, 7`)**

- **بستن فاز `3` (`sa-gp-child 2.50.9` ✅):** PR **#491** در `19d95ab` ادغام شد (`Build gates` push **`50274341863`** و `Release child theme` **`50274341570`** سبز). مالک دلتای `1akVA8mh00MGq-7eYN9JtkYTy6aKqjoEi` را نصب کرد؛ اجرای `wp-agent.yml` **`50275574721`** → **`e445726`** سبز شد (`ok=true`، `theme="2.50.9"`، `cache-purge: all`، **۱۴/۱۴ پروب HTTP `200`**، `h1=1`، `follow, noindex` روی هر ۵ نشانی فیلترشده/پیش‌نمایش). بازبینی زندهٔ ۸ صفحه (`fetch_page`) تراکم کشوری `۴۹٫۱`، تهران `#1` `۹۶۹٫۰` (`۱۳٬۶۹۲` کم²)، البرز `#2` `۵۲۹٫۶` (`۵٬۱۲۲` کم²)، یزد `#28` `۱۵٫۵` (`۷۳٬۴۷۷` کم²)، خراسان جنوبی `#31` `۵٫۱` (`۱۵۱٬۱۹۳` کم²)، هدایت خودکار `?indicator=population_density` به سطح استان و نبود `0` جعلی روی `/city/shiraz/` (`۱۴ شاخص`) را تأیید کرد. سند `docs/live-site/rankings-2.50.9-status.md` بسته شد.
- **تکمیل فنی فاز `4` (`sa-gp-child 2.50.10` — `DEC-20261218-04`):**
  - ۱۴ تابع کمکی `@since 2.50.10` و اتصال کامل در `inc/rankings.php`، `template-rankings.php`، `assets/js/rankings.js` و `assets/css/rankings.css` (بدون تغییر در `inc/rankings-lfs.php`، `front-page.php` و `data/*`).
  - ویژگی‌ها: نوار کاوش ۶ میان‌بُر + `<details>` ۱۶ شاخص؛ نقشهٔ عمومی ۳۱ استان با بازاستفاده از `data/rankings-map.php` (OSM ODbL، پالت `sequential` آبی برای توصیفی‌ها و `semantic` سبز تا قرمز برای هنجاری‌ها، خاکستری برای دادهٔ ناکافی) + `initMapTooltips()` (فقط `textContent`، بدون `http`، کیبورد و `prefers-reduced-motion`)؛ جایگزینی تکرار ۵۵ کیلوبایتی LFS زیر نماهای فیلترشده با کارت بازگشت فشرده؛ ستون امتیاز/ستاره/نشان `≈ تقریبی` فقط برای `C` از دادهٔ پیش‌محاسبه‌شدهٔ `irangeo`؛ نوار متادیتا و هشدار پوشش `<60%`؛ مرتب‌سازی SSR با `aria-sort`؛ درج همیشگی سطر منبع و منبع تکمیلی استان؛ دانلود CSV عمومی (`?sa_rank_csv=1` بدون کش و `noindex, nofollow`) و ۲ `DataDownload` جدید در `Dataset`؛ ۱۲ جفت مقایسهٔ سریع؛ کارت اشتراک‌گذاری خالص HTML+JSON (`layout="card"` ۳۲۰×۴۲۰) کنار OG موجود `inc/og-card.php`.
  - آزمون‌های محلی: `test-rankings.php` (`27,400` بررسی)، `test-rankings-lfs.php` (`141` بررسی)، `test-seo-coord-archive-fixes.php`، `test-agent-bridge.php`، `test-dashboard-home.php`، `test-seo-cleanup-v240.php`، `test-city-ctr-meta-v241.php`، `node --check`، `test_live_write_policy.py` (`5/5`) و `test_v01_and_build.py` (`baselines/2.50.10.json`، `593` فایل) همگی سبز؛ حجم بستهٔ آزمون `167.9 KB / 380 KB`.
  - سئو و راستی‌آزمایی آماده: `tools/wp-agent/outbox/8227.seo-v25010.meta.json` (اصلاح «۱۵ شاخص رسمی» به «۱۶ شاخص رسمی») و `tools/wp-agent/jobs/20261218-p4-verify-2.50.10.json` (پروب ۱۷ نشانی).
- **بستهٔ دلتا در درایو (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`):** `sa-delta-2.50.9-to-2.50.10.zip` — ID **`1wJ7LY9xzTZbHzsyhhIVEjBL1YuiMWncX`** (`7` فایل، `252,490` B، SHA-256 `6ed29b383738734a32d6bb87acbe817e45418916e0f6080f00b14a6f3c3f77c9`، MD5 `3e91fa8571ea271657330012c7a52d73`). گزارش: `docs/live-site/rankings-2.50.10-status.md`.
- **قدم بعدی:** پس از «نصب شد» مالک ← اجرای `20261218-p4-verify-2.50.10.json` روی `main` ← بستن فاز `4` (**۵/۸**) ← ورود به **فاز `5` (گسترش داده — موج ۱ داخلی)** (**۳ فاز فعال باقی‌مانده پس از بستن فاز `4`: `5, 6, 7`**).

## ۲۰۲۶-۱۲-۱۸ | فاز `3` ⏳ آمادهٔ نصب (`sa-gp-child 2.50.9` — پایلوت تراکم جمعیت ۳۱ استان) · پیشرفت: **۳/۸ بسته، فاز ۴ام (`3`) آمادهٔ نصب**

- **تأیید `main` پیشین:** PR #490 (فاز `1`) در `6e23541` ادغام و `Build gates` push **`50270963787`** سبز شد.
- **کشف و رفع `[BUG-20261218-01]`:** مجموع مساحت ۳۱ استان در `data/region-facts.php` برابر `1,638,053` کم² بود (`+9,282` خطا؛ تهران `18,814` شامل البرز). هر ۷ استان (تهران `13,692`، البرز `5,122`، یزد `73,477`، مرکزی `29,127`، خراسان رضوی `118,851`، ایلام `20,133`، چهارمحال و بختیاری `16,328`) با جدول رسمی مرکز آمار (`1,628,771` کم²) هم‌تراز، `masters.json` بازسازی و ثابت `NATIONAL_AREA_KM2_1395` در CI قفل شد.
- **تکمیل فنی فاز `3` (`DEC-20261218-03`):**
  - `irangeo/specs/population_density.yaml` + `irangeo/raw/population_density_1395_province.csv` + `irangeo/data/out/population_density_province.{json,csv}` (`log_minmax`, `desc`, 31/31 استان، `publishable=True`).
  - `irangeo/scripts/export_php.py` (`python3 -m irangeo export-php [--check]` و `diff`) متصل به `validate --check-build`؛ تولید لایهٔ قطعی `data/rankings-irangeo.php` (`0` اختلاف در ۳۱/۳۱ استان).
  - ارقام کلیدی: کشوری `79,926,270 / 1,628,771 =` **`49.1` نفر/کم²**؛ تهران `#1` `969.0` (`100.0`)، البرز `#2` `529.6` (`88.1`)، گیلان `#3` `180.2`، مازندران `#4` `137.7`، فارس `#23` `39.6`، سمنان `#30` `7.2`، خراسان جنوبی `#31` `5.1` (`0.0`). مساحت شهرستان‌ها `0` ← فقط `province`.
  - `inc/rankings.php`: بارگذاری `data/rankings-irangeo.php` (شامل `scores` پیش‌محاسبه‌شده)، `sa_rankings_score()`، `sa_rankings_is_preview_request()` (`?ranking_preview=1` فقط مدیر + `DONOTCACHEPAGE`/`litespeed_control_set_nocache`/`noindex, follow`)، خوانش ساده/منبع/کیکر/مقدمه (`14+1+1`)/برچسب دورهٔ استان و توضیح `Dataset`.
  - `24/24` آزمون پایتون سبز، `ruff` پاک؛ `baselines/2.50.9.json` (`593` فایل)؛ کار `tools/wp-agent/jobs/20261218-p3-verify-2.50.9.json` آماده.
- **بستهٔ دلتا در درایو (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`):** `sa-delta-2.50.8-to-2.50.9.zip` — ID **`1akVA8mh00MGq-7eYN9JtkYTy6aKqjoEi`** (`6` فایل، `236,730` B، SHA-256 `59540623f4776b3835ebd8584707e8f1a91cd921f9d5c6322727bf9557bcabbf`، MD5 `97c129a6a05aa8509ccd5e7216fe13da`). گزارش: `docs/live-site/rankings-2.50.9-status.md`.
- **قدم بعدی:** پس از «نصب شد» مالک ← اجرای `20261218-p3-verify-2.50.9.json` روی `main` ← بستن فاز `3` (**۴/۸**) ← ورود به **فاز `4` (لایهٔ نمایش)** (**۴ فاز فعال باقی‌مانده: `4, 5, 6, 7`**).

## ۲۰۲۶-۱۲-۱۸ | فاز `1` ✅ (`irangeo/engine/` — موتور رتبه‌بندی پایتون) · پیشرفت: **۳ از ۸ فاز فعال**

- **تأیید `main` پیشین:** اجرای `Build gates` push روی `345b9a6` (PR #489) با شناسهٔ **`50265819580`** سبز (`success`) شد.
- **تکمیل فاز `1` (`DEC-20261218-02` — بدون تغییر در قالب زنده):**
  - `irangeo/engine/scoring.py`: ۵ روش نرمال‌سازی `0..100` (`percentile`, `log_minmax`, `winsor_minmax`, `target`, `year_age`)، `linear_percentile`، `tier` (`top1`/`top5`/`top20`/`mid`/`low`)، ستاره و برچسب `band_label_fa` و هشدار پرت غیرمخرب MAD.
  - `irangeo/engine/ranking.py`: هر ۸ قانون سند ۱۲ (نسبی `per_capita`/`density`، حداقل جمعیت `low_population`، جهت صریح `asc`/`desc`، تساوی `method=min` هم‌ارز `sa_rankings_rank_rows`، تفکیک صفر از `no_data`، تجمیع استانی از مجموع خام `aggregate_provinces`، یکدستی سال، یادداشت مرز + MAD)، اعتبارسنجی سخت‌گیر stdlib، پوشش کمینه (`publishable`)، درجهٔ اطمینان `A/B/C` (`eligible_top10: false` برای `C`) و خروجی JSON/CSV بایت‌به‌بایت تکرارپذیر (`irangeo-rank/1`).
  - `irangeo/specs/__init__.py`: ۷ فیلد اختیاری سازگار با قبل (`normalization`, `target_value`, `reference_year`, `winsor_low`, `winsor_high`, `allow_negative`, `default_confidence`).
  - CLI یکپارچه: `irangeo/__main__.py` و `irangeo/scripts/rank.py` (`python3 -m irangeo rank|validate|build-registry`).
  - آرتیفکت‌های پایلوت: `irangeo/raw/{lfs_unemployment_1404_q2,population_1395_province}.csv` → `irangeo/data/out/{lfs_unemployment_province,population_province}.json`.
  - آزمون‌ها: `irangeo/tests/test_engine.py` (`23/23` کل بسته سبز؛ تطابق دقیق **۶٬۴۷۱/۶٬۴۷۱** ردیف رتبه با هر ۱۵ شاخص زندهٔ `data/rankings.php` و `data/rankings-lfs.php`).
- **دستور دائمی گزارش مالک:** در پایان هر فاز، کار/پیام بعدی مالک + تعداد کل فازها و باقی‌مانده + خلاصهٔ جزئیات موقعیت فعلی گفته شود.
- **قدم بعدی:** **فاز `3` — پایلوت تراکم جمعیت** (فاز `2` منسوخ است؛ **۵ فاز فعال دیگر باقی مانده: `3, 4, 5, 6, 7`**).

## ۲۰۲۶-۱۲-۱۸ | فاز `0-الف` ✅ (`2.50.8` زنده تأیید شد) و فاز `0` ✅ (`irangeo/` زیرساخت داده)

- **بستن پیش‌فاز `0-الف` (`sa-gp-child 2.50.8` ✅):** مالک دلتا را نصب کرد؛ اجرای `wp-agent.yml` **`50263437344`** (نتیجه در `a1146b3`) سبز شد (`ping` `theme: "2.50.8"`، `cache-purge: all`، پروب ۱۴/۱۴). هر ۳ فایل اضافی `2.50.7` (`ui-refresh.css` و ۲ الگو) به **`404`** رسیدند؛ `/rankings/` دارای جدول تکی ۳۱ استان و اسکیمای `Dataset`/`DataDownload` است؛ هر ۴ نشانی فیلترشده/مقایسه دارای `follow, noindex` خالص و بدون `Dataset`اند؛ `isfahan` به `isfahan-city` نگاشت می‌شود و تهران برندهٔ بیکاری (`#193`) است؛ `/province/fars/` سال `(۱۳۹۵)` بدون ویرگول و تفکیک `(سرشماری ۱۳۹۵)` در برابر `(تابستان ۱۴۰۴)` دارد؛ مقدمهٔ ۱۴+۱ تأیید شد. گزارش در `docs/live-site/rankings-2.50.8-status.md` بسته شد.
- **تکمیل فاز `0` (`irangeo/` ✅ — `DEC-20261218-01`):** پکیج Python 3.11+ بدون وابستگی اجباری (`registry/`, `specs/`, `engine/`, `scripts/`, `tests/`, `pyproject.toml`, `README.md`) ساخته شد:
  - `masters.json`: **۵۱۴ موجودیت** (۳۱ استان `IR-00`..`IR-30` + ۴۲۹ شهرستان سرشماری ۱۳۹۵ `IR-<4d>` + ۵۴ شهرستان جدیدتر `IR-<2d>-<slug>` با `official_code: null` و `is_new: true`)؛ ۴۸۲/۴۸۳ شهرستان و ۳۱/۳۱ استان دارای مختصات تأییدشده (`pol-e-dokhtar` در `region-facts.php` غایب است ← `null`)؛ جمع جمعیت استانی و شهرستانی هر دو دقیقاً `79,926,270`.
  - `aliases.json`: **۱۴۷ نگاشت دقیق** (بدون fuzzy) با استخراج AST از `build_rankings.py` + `region-facts.php` + نگاشت‌های رسمی.
  - `specs/`: الگوی `_template.yaml` + **۱۵ شاخص زندهٔ YAML** (۱۴ سرشماری + ۱ `lfs_unemployment`) با تطابق ۱:۱ با `data/rankings*.php` و پارسر دوگانه (`PyYAML` / stdlib).
  - CI: گام `IranGeo registry & metric-spec guard` (`ruff` + `validate --check-build` + `pytest`) به `.github/workflows/build-gates.yml` اضافه شد.
- **فاز `2` (`sz-rank` پلاگین):** رسماً در `03-ROADMAP.md` منسوخ/رد شد (`DEC-20261217-01`/`07` — ادامه بدون پلاگین روی `/rankings/`).
- **قدم بعدی:** **فاز `1` (`irangeo/engine/` — موتور رتبه‌بندی و نرمال‌سازی پایتون)**.

## ۲۰۲۶-۱۲-۱۷ | فاز ۰-الف رتبه‌بندی (`2.50.8`) — تصمیم‌های مستند `DEC-20261217-08` و ساخت `sa-gp-child 2.50.8` (منتظر نصب دستی مالک)

- **تست زندهٔ `wp-agent` (PR #487 → `f431787`):** اجرای `wp-agent.yml` (`50167410439` → `94c7308`) سبز شد (`ok: true`، قالب زنده همچنان `2.50.7`، `ui-refresh.css` فعال `9,234` B، برگهٔ `8227` منتشر).
- **تصمیم‌های خودکار مستند به گوگل و وردپرس (`DEC-20261217-08`):** (۱) بدون مسیر REST آپلود قالب روی Application Password (خطر RCE؛ استقرار قالب با `SA_GP_Delta` می‌ماند؛ مسیر خودکار آینده فقط SSH+`rsync` با کلید `ed25519`)؛ (۲) فیلترهای `/rankings/` قابل خزش اما `noindex, follow` (نه `robots.txt`) و `Dataset` JSON-LD فقط روی نشانی پاک `/rankings/`؛ (۳) ساخت `2.50.8` مستقیم روی `2.50.6` با **دو دلتای هم‌خروجی** (`2.50.7→2.50.8` با حذف ۳ فایل اضافی برای نصب یک‌ضرب بدون Restore، و `2.50.6→2.50.8` پشتیبان).
- **اصلاح‌های `sa-gp-child 2.50.8`:** (۱) `direction: 'asc'` پیش‌فرض برای ۳ شاخص بیکاری سرشماری + `sa_rankings_indicator_direction()` + `cdir='auto'` پیش‌فرض در مقایسه (با `(کمتر = بهتر)`؛ تهران `#193` برنده برابر اصفهان `#279`)؛ (۲) تفکیک دورهٔ `(سرشماری ۱۳۹۵)` و `(تابستان ۱۴۰۴)` روی دو ردیف «نرخ بیکاری» استان؛ (۳) حذف تکرار جدول ۳۱ استان در `/rankings/` پاک و آوردن جدول/مقایسهٔ درخواستی بالای صفحه در نماهای فیلترشده؛ (۴) اصلاح متن «۱۵ شاخص سرشماری ۱۳۹۵» به ۱۴+۱؛ (۵) نگاشت اسلاگ‌های بدون پسوند در `sa_rankings_find_county()` (`isfahan` ← `isfahan-city`)؛ (۶) حذف ویرگول سال در `single-province.php:164` (`(۱۳۹۵)`)؛ (۷) اسکیمای `Dataset` JSON-LD فقط در نشانی کانونیکال `/rankings/`.
- **بسته‌های تحویلی در درایو (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`):** یک‌ضرب `2.50.7→2.50.8` (`1_5fMlLSyq2LWVtOdik2U-8Wscheg9wVL`، SHA-256 `6016d82e8bffbe13a541fe23793849675b1433234fd191fffa805eeae599cccd`) و پشتیبان `2.50.6→2.50.8` (`1GmgWzP7rsdz6LTahoNX35ysTOn7Nla44`، SHA-256 `68e17c8fbaee40eb1536775d32d1ea5c041f547da545a9c877fdf3973c50da56`).
- **کار راستی‌آزمایی آماده:** `tools/wp-agent/jobs/20261217-r0-verify-2.50.8.json` (بررسی `require_theme=2.50.8`، پاک‌سازی کش LiteSpeed، و پروب ۱۴ نشانی شامل حذف ۳ فایل `2.50.7`).
- **قدم بعدی:** به‌محض «نصب شد» مالک ← اجرای `20261217-r0-verify-2.50.8.json` روی `main` ← بستن فاز `0-الف` ← شروع فاز `0` (`irangeo/`).

## ۲۰۲۶-۱۲-۱۷ | فاز ۰-الف رتبه‌بندی (شروع) — PR #486 بسته شد، منتظر بازگشت زندهٔ `2.50.7 → 2.50.6` (`DEC-20261217-07`)

- **گزارش سایت زنده (۲۶ آذر ۱۴۰۵):** دو اجرای فقط‌خواندنی `site-probe.yml` روی `main` سبز شدند (`50163730589` `standard` و `50163735639` `seo-evidence`). ناهماهنگی نسخه کشف شد: سایت زنده روی **`sa-gp-child 2.50.7`** است (از `sa-delta-2.50.6-to-2.50.7.zip` در درایو `1C311Ct5gj5lS-pLCfD4NdSEw0ym1lAdm`، `13,660` B، شامل `ui-refresh.css` با ۳۲ `!important` و بدون dark mode + دو الگوی بنر + `functions.php`/`style.css`)، در حالی که `main` روی `2.50.6` (`694b4b5`) مانده بود. همچنین ایرادهای رتبه‌بندی ثبت شدند: نبود `direction` در ۱۴ شاخص سرشماری (بیکاری بالاتر در مقایسه برنده نشان داده می‌شد)، دو «نرخ بیکاری» بی‌برچسب دوره در صفحهٔ استان، متن «۱۵ شاخص سرشماری ۱۳۹۵» به‌جای ۱۴+۱، تکرار جدول ۳۱ استان در `/rankings/`، و نبود اسکیمای `Dataset`.
- **اجرای دستور مالک (`DEC-20261217-07`):**
  - PR **#486** (تایپوگرافی موبایل) با یادداشت فارسی بسته شد (شاخهٔ `arena/b6b32164-s-a-1` محفوظ ماند).
  - مسیر معماری **بدون پلاگین** (روی `/rankings/` داخل `sa-gp-child`، بدون `sz-rank`) تثبیت شد.
  - کار آزمون فقط‌خواندنی `wp-agent` (`tools/wp-agent/jobs/20261217-r0-wp-agent-test.json`) و کار راستی‌آزمایی پس‌ازبازگشت (`tools/wp-agent/jobs/20261217-r0-verify-2.50.6.json`) اضافه شدند.
  - بازگشت `2.50.7 → 2.50.6` از راه `wp-agent` ممکن نیست (`POST /theme-update` ← `500 sa_agent_no_updater` و `SA_GP_Delta` فاقد مسیر REST است و ZIP نزولی را نیز با `version_compare(..., '>')` رد می‌کند)؛ مسیر درست، دکمهٔ یک‌کلیک **«بازگردانی فایل‌ها»** در `wp-admin/admin.php?page=sa-gp-delta` (از پشتیبان `sa_gp_last_delta_v1`) است.
- **قدم بعدی:** پس از بازگشت مالک به `2.50.6` ← اجرای `20261217-r0-verify-2.50.6.json` ← ساخت `2.50.8` (شمارهٔ `2.50.7` رها می‌شود) برای رفع `direction`، برچسب دورهٔ نرخ بیکاری و متن ۱۴+۱ ← ورود به فاز ۰ (`irangeo/`).

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — **بسته شد ✅ (۱۸ از ۱۸ · F0–F17)** — قالب زنده `sa-gp-child 2.50.6`

- **F17 ✅ (بستن پرونده):** PR #483 ادغام شد (`761acfc`، `Build gates` push سبز `50086718320`، ریلیز آرشیوی `50086718380`). مالک دلتای `2.50.5 → 2.50.6` را نصب کرد و کار نهایی `wp-agent` (`20261217-f17-rankings-2.50.6-close.json`، اجرا `50088271258`، `backup_id: 8235`) با موفقیت اجرا شد:
  - `theme=2.50.6` تأیید شد؛ `sa_seo_title` و `sa_seo_description` برگهٔ `8227` به تیتر و توضیح جامع به‌روز شدند؛ کش LiteSpeed کامل پاک شد (`purged: all`).
  - `/rankings/`: `200`، `index, follow`، `canonical` خودش، `<h1>` و `<title>` «رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران»، `desc` ۱۳۷ نویسه.
  - `/rankings/?lfs=fars` و `/rankings/?indicator=population`: هر دو **`follow, noindex` خالص** (بدون `index` متعارض).
  - `/rankings/?sa_lfs_csv=1`: `200`، `4,142` بایت، بدون کش و بدون هشدار PHP 8.4.
  - صفحهٔ نخست `/`: بنر و چیپ با تیتر جامع و همان طرح/رنگ/شکل تأییدشده فعال‌اند.
- **دستور مالک برای ادامه (`DEC-20261217-06`):** هیچ چیز جدیدی/خارج از برنامه ساخته نشود و از صفر بازنویسی نشود؛ صرفاً **طبق برنامه** (`docs/iran-city-ranking/03-ROADMAP.md`) و با دستور مالک از مرحلهٔ بعدی پیش برویم. فعلاً عملیات ۰.۱ کامل بسته و متوقف است.

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — F16 ✅ (`2.50.5` زنده تأیید شد)، F17 ⏳ (۱ گام پایانی: دلتای ۶فایلی `2.50.6`)

- **F16 ✅ (تأیید زندهٔ `2.50.5`):** PR #482 ادغام شد (`c2b38f6`، `Build gates` push سبز `50080034480`، ریلیز آرشیوی `50080034937`). مالک `2.50.5` را نصب کرد و طرح/رنگ/شکل بنر صفحهٔ نخست را تأیید کرد. پروب زندهٔ `wp-agent` (`50084656466`) تأیید کرد: `theme=2.50.5`، CSV پاک (`4,142` B، بدون هشدار PHP 8.4 و بدون کش)، `<h1>` فارسی، ODbL زیر نقشه، تهران `۲۱` با تک‌فاصله، `/rank/` با ۳۱۰ به `/rankings/`، بنر و چیپ فعال.
- **نکتهٔ فنیِ کشف‌شده در F16 + دستور مالک → `2.50.6` (F17 ⏳، آخرین گام از ۱۸ فاز):**
  1. `sa_seo_robots` (اولویت ۲۰ در `inc/seo.php`) پس از `sa_rankings_robots` (اولویت ۱۰) اجرا می‌شد و روی `?lfs=fars` و `?indicator=population` عبارت `noindex, follow, index` چاپ می‌کرد ← اولویت `sa_rankings_robots` به **۳۰** ارتقا یافت و کلیدهای `max-*` نیز حذف شدند.
  2. به دستور صریح مالک، تیتر محدود «نرخ بیکاری» برداشته شد و با حفظ ظاهر بنر، به **«رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران»** (با زیرمتن دقیق پوشش ۱۵ شاخص موجود) تغییر یافت؛ شاخص‌های تاریخی/گردشگری پس از ورود در عملیات اصلی اضافه می‌شوند.
  3. دلتای **`sa-delta-2.50.5-to-2.50.6.zip`** (۶ فایل، ۲۲۰٬۶۴۵ B، SHA-256 `84990b9d6279a3bc2ebd0a55150977c9c98c7ef7cfc7d389a98a4218d8e18dae`، MD5 `698dd1e501023bb1066db1840da1ddd0`) در درایو (`19HGE7BEIvgliT1Y5GOTlABtDUswpqTht`) بارگذاری و بایت‌به‌بایت تأیید شد. کار نهایی آماده است: `tools/wp-agent/jobs/20261217-f17-rankings-2.50.6-close.json` (به‌روزرسانی `sa_seo_title`/`sa_seo_description` برگهٔ `8227` + پاک‌سازی کش + پروب).
- **قدم بعدی:** به‌محض «نصب شد» مالک ← اجرای `20261217-f17-rankings-2.50.6-close.json` ← F17 ✅ (پایان ۱۸/۱۸ عملیات ۰.۱) ← ورود به عملیات اصلی (رتبه‌بندی کامل چندبعدی شهرهای ایران: اقتصادی، اجتماعی، تاریخی، تحصیلات، اقلیم و مقایسهٔ چند شهر؛ بر پایهٔ `docs/iran-city-ranking/03-ROADMAP.md` و هم‌تراز با موتور زندهٔ `inc/rankings.php`).

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — F12–F15 ✅، تحویل دلتای `2.50.5` (`F16 ⏳`، منتظر نصب دستی مالک)

- **F12 ✅ (تأیید نصب `2.50.4`):** مالک دلتای `2.50.3 → 2.50.4` را نصب کرد؛ تأیید زنده با `sa-gp-child/style.css` (`Version: 2.50.4`) و `wp-agent ping` (`require_theme=2.50.4`، PR #481، اجرای `50076331897`).
- **F13 و F14 ✅ (راستی‌آزمایی زنده و گزارش نهایی `2.50.4`):** پروب فقط‌خواندنی `20261217-f13-rankings-probe.json` (`50076331897`) و ممیزی کد، سلامت دادهٔ ۳۱ استان، جست‌وجوها، ریدایرکت ۳۰۱ `/rank/` و فایل‌های CSS/JS را تأیید کرد و **۷ ایراد واقعی** (`[BUG-20261217-01]`) را یافت: (۱) خرابی CSV با ۳۲ هشدار `Deprecated: fputcsv()` PHP 8.4 (`display_errors=On`) و کش شدن در LiteSpeed، (۲) نبود `.sa-rank-page` روی مسیر fallback `page.php` (کل ۱۰۱ قاعدهٔ CSS غیرفعال)، (۳) حذف `.sa-lfs__hero` با `outerHTML` در `lfsSelect()`، (۴) `<h1>` انگلیسی `Rankings`، (۵) نبود نسبت‌دهی ODbL در HTML رندرشده، (۶) `index, follow` ماندن `?lfs=` و `?indicator=population`، (۷) خطای شمارش `better` در تساوی‌ها (۲۳→۲۱؛ ۱۲→۱۱). گزارش کامل در `docs/live-site/rankings-2.50.4-status.md`.
- **F15 ✅ (`2.50.5`، PR #482):** پس از تکمیل F14، هر ۷ ایراد F13 رفع شد + بنر معرفی تک‌لنگرهٔ HTML+CSS خالص بالای `front-page.php` (`.sa-fp-rank-banner`، بدون `<img>`، نمودار ۶ستونهٔ متحرک هم‌رنگ نقشه، سازگار با `prefers-reduced-motion` و حالت تیره و ۳۶۰px) + چیپ «رتبه‌بندی نرخ بیکاری استان‌ها» در «چهار مسیر اصلی» + حذف hunk قدیمی `placeholder` چسبیدهٔ `template-dashboard.php` + اتصال `test-rankings-lfs.php` به `build-gates.yml`. CI سبز (`50078046548` و `50078046681`).
- **F16 ⏳ — دلتای `2.50.4 → 2.50.5` تحویل شد (منتظر نصب دستی مالک):** `sa-delta-2.50.4-to-2.50.5.zip` (۱۰ فایل، ۲۵۰٬۳۱۹ بایت، SHA-256 `98cd12b03bcd2bef1d0f0faf1fc9e6a55c0744fe5aa35a89ef9cd5da9e8504f4`، MD5 `0ef085b6fe03588d2937290b702a0505`) در پوشهٔ درایو `رتبه بندی شهرهای ایران` (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`) با شناسهٔ `1v7PFb2XO97dvOGA06NWEX4ciCh7g7xgN` بارگذاری و بایت‌به‌بایت تأیید شد. سند: `docs/live-site/rankings-2.50.5-status.md`. کار پروب پس‌از‌نصب آماده است: `tools/wp-agent/jobs/20261217-f16-rankings-2.50.5-probe.json`.
- **توصیهٔ امنیتی هاست (`V02`):** غیرفعال‌کردن `display_errors` / `WP_DEBUG_DISPLAY` روی PHP 8.4 توسط مالک (`docs/ops/V02-PHP-ERROR-DISPLAY-CHECKLIST.md`).
- **قدم بعدی:** به محض نصب دلتا و `Purge All` کش LiteSpeed توسط مالک، اجرای `wp-agent.yml` روی `20261217-f16-rankings-2.50.5-probe.json` ← بستن F16 و F17 (اتمام عملیات ۰.۱) ← شروع عملیات اصلی با دستور مالک.

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ رتبه‌بندی نرخ بیکاری — پیاده‌سازی کامل، PR #475 گیت‌ها سبز؛ پروتکل «ادامهٔ خودکار فازبه‌فاز تا اتمام»

- **F0–F8 ✅ بسته:** لایهٔ داده `data/rankings-lfs.php` (۳۱ مقدار تابستان ۱۴۰۴ — I-11)، نقشهٔ `data/rankings-map.php` (۳۱ گروه SVG، ODbL)، `inc/rankings-lfs.php` (جست‌وجوی نام استان/شهر، کارت رتبه، نقشه، فهرست ۳۱ سطری، CSV، بازخورد ناشناس)، اتصال قالب/JS/CSS، عنوان «رتبه‌بندی نرخ بیکاری استان‌های ایران»، نسخه **2.50.4** (سه پین: functions/style/test-seo-coord)، مستندات (I-11، رأی تک‌صفحه، چنجلاگ‌ها)، بازبازی گیت GP (`theme.patch` + `build.py` + `baselines/2.50.4.json` ۵۹۲ فایل). **PR #475** با همهٔ گیت‌های سبز (`36504a6`، `cfb3720`، `16ff865`). تست‌ها: `test-rankings-lfs` ۱۱۸ + `test-rankings` ۲۷٬۲۰۷ سبز؛ ۵۲/۵۶ کل قالب محلی (۴ فقط محدودیت STDERR/STDOUT در php-wasm).
- **پروتکل جدید مالک (۲۰۲۶-۱۲-۱۷، مجوز انتشار صریح):** پروژه **خودکار فازبه‌فاز تا اتمام** ادامه می‌یابد — هر نشست: خواندن `docs/iran-city-ranking/v0.1/PHASES.md` → اجرای اولین فازِ باز → تست سبز → تثبیت (PHASES + `.memory`) → **هر فاز قابل انتشار خودش منتشر می‌شود** (ادغام ← ریلیز ← نصب زنده با پشتیبان و rollback آماده) → گزارش کوتاه → فاز بعدی؛ بدون منتظر ماندن برای دستور جدید. ثبت کامل در `PHASES.md` (پروتکل + جدول) و `.memory/next-session.md`.
- **پیشرفت امروز (F9–F11 ✅، F12 ⏳):** **F9** ادغام #475 (`386d20a`) ← **F10** ریلیز سبز `50042662275` + تگ/Release `sarzaminaryan-child-v2.50.4` (Latest — آرشیو پوستهٔ قدیمی، روی GP نصب نشود) ← **F11** متای `sa_seo_title` روی صفحهٔ 8227 با job `20261217-f11` (run `50045309883`): `<title>` زنده حالا «رتبه‌بندی نرخ بیکاری استان‌های ایران»، robots `index,follow`، canonical خودش؛ H1 فارسی پس از نصب قالب در F13 بررسی می‌شود. PRهای #476 و #477 هم ادغام شدند (فایل‌های کار + تیک‌های PHASES).
- **F12 ⏳ — دلتا ساخته و تحویل شد (منتظر نصب دستی مالک):** علت شکست job `20261217-f12-theme-2.50.4` (run `50048085610`، `HTTP 500 sa_agent_no_updater`) بررسی و تأیید شد: در `sa-gp-child`، فایل `inc/github-updater.php` عمداً بار نمی‌شود و `gp-delta.php` هیچ مسیر REST ندارد (فقط پیشخوان مدیر). **تصحیح مهم نسخهٔ زنده:** پوستهٔ فعال زنده **`sa-gp-child 2.50.3`** است (تأیید سه‌گانه: پاسخ `theme-mods`، `sa-gp-child/style.css` زنده و اسکرین‌شات پیشخوان مالک — `TD-07` دقیق بود)؛ `2.46.1` مربوط به پوستهٔ قدیمیِ غیرفعال `sarzaminaryan-child` است. دلتای **`sa-delta-2.50.3-to-2.50.4.zip`** (۱۰ فایل، ۲۵۶٬۸۲۵ بایت، SHA-256 `ed58d9eafe045bd1d71ea5eab3f99982503977dd11aa86aeacfb36e9a33b7a1a`، MD5 `7e2275742ed3b37e9f1f336ef630651e`) ساخته، کامل راستی‌آزمایی و در گوگل‌درایو (پوشهٔ `رتبه بندی شهرهای ایران` `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`، شناسهٔ فایل `1WNL7gBjCd_EWRHh03_YkU1EK7hJClJpx`) بارگذاری و هش‌چک شد. سند: `docs/live-site/rankings-2.50.4-status.md`.
- **فازهای باقی‌مانده:** **F12** (نصب دستی مالک در «سرزمین آریان ← به‌روزرسانی پوسته» + پاک‌سازی کش) ← **F13** راستی‌آزمایی زنده ← **F14** گزارش ← **F15** بنر معرفی بالای صفحهٔ اصلی با انیمیشن HTML + فهرست لینک‌های اصلی (آخر عملیات) ← **F16** انتشار بنر (دلتای GP `2.50.4→2.50.5`) ← **F17** بستن پرونده.
- **قدم بعدی:** به محض اعلام مالک مبنی بر نصب دلتا، تأیید `sa-gp-child/style.css` = `2.50.4` ← بستن F12 ← اجرای **F13** (راستی‌آزمایی زندهٔ `/rankings/`، جست‌وجو/کارت/نقشه/فهرست/CSV، robots نمای پاک در برابر فیلترها، ODbL، H1 و عرض ۳۶۰px) ← ادامهٔ خودکار تا F17.

## ۲۰۲۶-۱۲-۱۶ | وضعیت کانونی پس از تکمیل برنامهٔ ۴فازی (بدون تغییر سایت زنده)

- **فاز ۱ ✅ (`PR #471` / `534dc854`):** رتبه‌بندی ملی `2.50.3` همگام، `sarzaminaryan-child-v2.50.3` منتشر (`49919385310`) و نصب زندهٔ **`sa-gp-child 2.50.3`** در ۲۰۲۶-۱۲-۱۶ روی `/rankings/` و `/city/bileh-savar/` تأیید شد (`TD-07` بسته).
- **فاز ۲ ✅ (`PR #472` / `8dde0fec`):** `scripts/collect.py` و `collect.yml` مقاوم‌سازی شدند (`Build gates` `49921675947` سبز). اجرای دستی فقط‌خواندنی `collect.yml` (`49921692965`) با انتشار `Step Summary` و Artifact (`1821` B) تأیید کرد فعلاً **۰/۵ Secret** تنظیم شده است (`docs/ops/ANALYTICS-COLLECT-SETUP.md`).
- **فاز ۳ ✅ (`V01`/`V02` و جلفا):** `V01` در `sa-gp-child` (`tools/gp-release/theme.patch`) از `2.46.3` رفع شده است؛ گارد و آزمون واقعی `tools/gp-release/test_v01_and_build.py` + `test-v01-telegram-bot.php` به `build-gates.yml` افزوده شد (upstream به قالب پایه در `TD-08`). چک‌لیست هاست `V02` در `docs/ops/V02-PHP-ERROR-DISPLAY-CHECKLIST.md` (`S80` خصوصی ماند). جلفا: نوشتهٔ `8086` در وضعیت `publish` است و هنوز HTML قدیمی را نشان می‌دهد؛ علت در `article-zip.php:189–190` و تلهٔ `visit-guide.php:8–10` در بالای `docs/live-site/attraction-tracker/NEXT.md` ثبت شد.
- **فاز ۴ ✅ (مستندات و تریاژ):** `docs/ops/TRIAGE-2026-12-16.md`، `docs/ops/TECH-DEBT.md` (`TD-01`–`TD-08`)، `PROJECT_STATUS.md`، `tools/gp-release/README.md` (`2.50.3`)، `docs/live-site/rankings-2.50.3-status.md`، `SESSION-STATE.md` و `.agent/STATUS.md` همگام شدند. (تذکر: `county-waves.json` روی اسنپ‌شات `2026-12-06` = `299/483` مانده، در حالی که صف تحویل نهایی ۱۳۵/۱۳۵ در `2026-12-13` بسته شده است.)
- **به‌روزرسانی پایانی ۲۰۲۶-۱۲-۱۶ (توقف تا دستور بعدی مالک):** PR #473 (`06cd3ee`) ادغام شد و تمام **۷ PR بازِ پیشین** (`#446/#423/#421/#389/#373/#304/#179`) و **۵ Issue باز** (`#426/#427/#429/#432/#433`) بسته شدند؛ با ادغام PR #474 صف PR و Issue خالی (**۰/۰**) است. تمام موارد باقی‌مانده در `docs/ops/TECH-DEBT.md` (`TD-01`–`TD-13`) ثبت شده‌اند (شاخه‌های بایگانی `arena/dfebbd05-s-a-1` و `arena/dd191150-s-a-1` محفوظ‌اند).

## ۲۰۲۶-۱۲-۱۶ | فاز ۱ — همگام‌سازی رتبه‌بندی ملی `2.50.3` با `main` و رفع ۴ مثبت کاذب CI (بدون تغییر سایت زنده)

- **منشأ و انتخاب فایل‌ها:** فایل‌های رتبه‌بندی `2.50.0–2.50.3` (قالب فرزند، تست‌ها، `tools/rankings/`، `tools/gp-release/` شامل `baselines/2.50.{0..3}.json` و اصلاح `placeholder` تکراری `theme.patch`، `tools/dev/php-wasm-runner.mjs`، اسناد `docs/live-site/rankings-2.50*.md` و `CHANGELOG.md`) از `arena/dfebbd05-s-a-1` (`dbd65c0`) به شاخهٔ `arena/ae176ff8-s-a-1` (بر پایهٔ `main` پس از PR #470، کامیت `01a33f2`) منتقل شدند. ۲۷ فایل متنی خامِ پژوهشیِ ریشه (`county-*.txt`، حدود ۲ مگابایت از موج `w28/w29` در ۱۰ دسامبر، پیش‌تر ذخیره‌شده در Google Docs) و تغییر تک‌خطیِ خودکار `tools/content-metadata/runs/ingest-last.log` عمداً روی `arena/dfebbd05-s-a-1` دست‌نخورده ماندند (نه حذف شدند و نه به ریشهٔ `main` ریخته شدند).
- **ریشه‌یابی ۴ خطای `Array to string` (run `49663288693`):** هر ۴ مورد در `inc/rankings.php` (خط‌های ۱۴۸۰، ۱۷۶۸، ۱۸۸۰، ۱۸۹۴) مثبت کاذب `tools/live-site/test_no_array_cast.py` بودند (ردیابی سراسری متغیر آرایه‌ای در کل فایل به‌جای حوزهٔ تابع برای `$typed` و `$list`، و تشخیص نادرست شرط سه‌تایی `$in_province ? ... : '—'`). با اصلاح `test_no_array_cast.py` (تفکیک حوزهٔ تابع با پوشاندن HTML/رشته/توضیح، حفظ پیش‌فرض پارامتر درون تابع، انتشار `global` و `use(...)` و تفکیک سه‌تایی امن از `?:` و `??`) و افزودن ۱۷ سنجه به `test_no_array_cast_selftest.py`، فایل `inc/rankings.php` بایت‌به‌بایت دست‌نخورده ماند تا بستهٔ `2.50.3` (`SHA-256 78424a9c9a08ec00624cdc40f7679c7da7c780768821a19992505f6a87057631`) و `baselines/2.50.3.json` و دلتای تحویل‌شدهٔ درایو (`sa-delta-2.50.2-to-2.50.3.zip`، `1gvbRlIzOxomoTBYz6qo6qPuLxVY2Zwd8`، `SHA-256 afba9de2cbcf8e5c7d0aae7e49b4f3ae17cbc038bfa72db5cae007b272b8e8f3`) ۱۰۰٪ منطبق بمانند.
- **وضعیت سایت زنده:** بدون تغییر (دلتای `2.50.2 → 2.50.3` تحویل شده؛ نصب/تأیید دیداری با مالک). پس از ادغام PR، `release-child-theme.yml` نسخهٔ `sarzaminaryan-child-v2.50.3` را می‌سازد.
- **گام بعد:** فاز ۲ (`scripts/collect.py` و `.github/workflows/collect.yml`) پس از تأیید فاز ۱؛ پالایش کامل اسناد وضعیت در فاز ۴.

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

## اولویت فعلی | پایان نشست ۲۰۲۶-۱۲-۱۵

**بازسازی بخش «آموزش و مهارت کمپینگ» روی سایت انجام شد (۲۰۲۶-۱۲-۱۵، job 02، run 49510096706):** قالب زنده sa-gp-child ۲.۴۶.۱۱، ۶۷ راهنما با پشتیبان همگام شد (همه فقط `post_content`)، راهنمای تازهٔ `backpack-packing-guide` با ID **8224** منتشر، کش پاک، ۴ پروب ۲۰۰. نتیجه: `tools/wp-agent/results/20261215-guides-rebuild-02.json`. گام بعدی پیشنهادی: بررسی چشمی چند راهنما و GSC پس از یک هفته. (متن قدیمی این بند، پیش از نصب دلتا:) نصب اصلاحیهٔ `sa-delta-2.46.10-to-2.46.11.zip` از پوشهٔ تحویل‌های درایو (سرزمین آریان ← به‌روزرسانی پوسته؛ SHA-256 `7fbc517441714b1f2038c85489a14915df79e4c372982409998d12130f5d8cdb`) و پاک‌سازی کش. سپس: `gh workflow run wp-agent.yml --ref main -f job=tools/wp-agent/jobs/20261215-guides-rebuild-02.json -f live_write_ack=owner-explicit-approval` (گام ping با `require_theme` نسخهٔ ۲.۴۶.۱۱ را لازم دارد؛ بدون آن هیچ نوشتنی انجام نمی‌شود). پس از اجرا: `tools/wp-agent/results/20261215-guides-rebuild-02.json`، ثبت ID مقالهٔ تازه در `content-catalog/04-camping-guides.md`، پروب `/travel-guide/backpack-packing-guide/`.

- انجام‌شده: ۶۸ مقالهٔ `docs/camping-education/articles/` بدون رد ماشینی (لینت ۰ هشدار)، مقالهٔ تازهٔ «چیدمان اصولی کوله‌پشتی کوهنوردی» + ۳ کارت WebP، `ready-guides.php` ۶۸، قالب قدیمی ۲.۴۶.۲ منتشر (PR #449/#450)، افزونهٔ ممیزی ۱.۲.۳، بستهٔ GP ۲.۴۶.۱۱ ساخته و دلتا به درایو رفت (PR #451).
- job ۰۱ (`results/20261215-guides-rebuild-01.json`) در گام `theme-update` ایستاد: قالب زندهٔ sa-gp-child به‌روزرسان گیت‌هاب ندارد (`sa_agent_no_updater`)؛ هیچ مقاله‌ای نوشته نشد. مسیر درست برای قالب GP فقط دلتای پیشخوان است.
- پروندهٔ جلفا (نمایش قدیمی و نبود عکس) همچنان باز و دست‌نخورده.

## اولویت قبلی | پایان نشست ۲۰۲۶-۱۲-۱۳

[از اینجا شروع کن: جاذبه‌ها و لحن جدید](../../docs/live-site/attraction-tracker/NEXT.md). فقط پروندهٔ جلفا باز است: قالب ۲.۴۶.۱۰ فعال، نمایش قدیمی و نبود عکس حل نشده. پیش از مقصد بعدی، بررسی همان صفحه و تأیید مالک. دستورهای تاریخی پایین اولویت فعلی نیستند.

## ۲۰۲۶-۱۲-۱۳ | وضعیت نهایی این مرحله

بازنویسی شهرستان‌ها پایان یافت؛ ۱۳۵/۱۳۵ در سه تطبیق تأیید شد. استخراج ۶۷۴ مقاله تمام، تحلیل سایت در جریان است. [مرجع مشترک](../../docs/live-site/audit-2026-12-13/)؛ ۳۹ ردیف باز، ابتدا V01 و V02. گزارش علائم است، نه دستور تغییر. داده خام و عکس پیشخوان عمومی نشود.

# پایان تحویل شهرستان‌ها — ۲۰۲۶-۱۲-۱۳

**پایان صف تحویل شهرستان‌ها: ۱۳۵/۱۳۵، باقی‌مانده صفر (۲۰۲۶-۱۲-۱۳).** با دستور مالک ترتیب حفظ و دو نوبت آخر ۹+۹ شد.

- نوبت ۱۰: [batch10-counties.zip](https://drive.google.com/file/d/1e9G_FhCgDHJ2wVkZshRJKwpInHdBGYvL/view) و ۹ تکی در import-ready؛ 12006 واژه بدنه، PHP ۹/۹، شنگل شش‌تایی و امضا درون دسته و مقابل 117 متن قبلی صفر. MD5 هر ده فایل مطابق نسخه محلی.
- نوبت ۱۱: [batch11-counties.zip](https://drive.google.com/file/d/16zBBhKMWqrpt3FXiR_i0lgWEVMzhTBsF/view) و ۹ تکی در import-ready؛ 12069 واژه بدنه، PHP ۹/۹، شنگل شش‌تایی و امضا درون دسته و مقابل 126 متن قبلی صفر. MD5 هر ده فایل مطابق نسخه محلی.

فقط بسته‌های درون‌ریزی تحویل شد؛ این دو نوبت روی سایت درون‌ریزی یا منتشر نشدند. شناسه‌ها و مبنای داده‌ها در `docs/live-site/county-import-delivery-process.md` §۶.۱۱ و §۶.۱۲.

---

# نوبت ۷ (۱۴ شهرستان) تحویل شد — شنگل صفر — ۲۰۲۶-۱۲-۱۲

- **دامنه:** rostam, avaj, arsanjan, dena, kuhrang, khonj, hamun, sarbisheh, zirkuh, mahneshan, nain, rumeshkan, meyami, sarvestan — نگارش پژوهش‌محور (برگهٔ دادهٔ مالک یافت نشد؛ مجوز مالک طبق استثنای «مبدأ داده»).
- **تحویل:** `batch7-counties.zip` (۱۴ زیپ) → پوشهٔ import-ready `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg` — شناسهٔ زیپ مادر `1SMU9t_ErNIk00WJAX4chtphMgzOz6qvD` + ۱۴ زیپ تکی (rostam `1D3LeGXnFEvNsoVN8rWtuEig7eMfWLLgq` · avaj `1Gu4fxKrlPqBDOFXFFy2engudN7BoJujY` · arsanjan `1a_r-ipaEaXSZSRdhM-FhCTQWK0Qy9gsz` · dena `16iFUveKhkxZSZvVqXU5_riuIYFG6OFKb` · kuhrang `1HCSHB_SyxvbfoenQG_UOBBAuESys7RT5` · khonj `1lUQUOFt7lmX_4Lafv2VGEMNyPWiZcxld` · hamun `1uiSpn22xTUB1ZZa-qlEEq7K33g8LNxOH` · sarbisheh `1tFUTi3Q_u3-E8RwynpjqrPuGSrUk0cyA` · zirkuh `1P1aNFrizmFRZXritc7GlQp7scSrS12I8` · mahneshan `1oM9XUVvMGjbfrcDvH6_4btia7oVGxx22` · nain `1z5xvSDyZ35Bn1Ayp96RsHY35FYVDzzIb` · rumeshkan `1jcPJzsR59eSwU8GGLF4cCZhIXnkXbENK` · meyami `1aXT7yAieLEUKJkbpgA-hl0ZBZDt0Rqfk` · sarvestan `1s28cO0n2YyahCAEBmbSmk-5gousnLXr6`)؛ محلی `deliverables/county-import/batch7/`.
- **کیفیت:** هر ۱۴ سبز (BAD: 0)، ۱٬۰۰۲–۱٬۰۱۴ واژه؛ منابع ۴تایی، FAQ ۵تایی، پیوند استان دقیقاً ۱؛ ساختار `batch7_data*.py` + `batch7_extra.py` + `build_batch7.py` (رفع گرام با replaceهای هدفمند در ۴ دور؛ `batch7_fix.py` بدون استفاده).
- **ضدتکرار (شنگل ۶تایی، حذف h2/h3 قالبی پیش از شمارش):** **B7×corpus (batch1–6) = 0 و B7×B7 = 0** — گزارش `tools/wp-agent/out/b7-shingle.txt`.
- **قیدها:** اختلاف جمعیت منابع↔رجیستری برای ۹ شهر (zirkuh, rumeshkan, arsanjan, rostam, avaj, dena, sarvestan, meyami, hamun)؛ فاصلهٔ تخمینی/میانه‌گزینی ۱۰ شهر؛ مختصات مدلی ۱۳ شهر — همه در filter-report هر زیپ.
- **درس‌های تکراری:** (۱) رشته‌های چندوقوعی در چند شهر باید با ترتیب وقوع (occurrence-order در ترتیب data→data5→extra) و واریانت متفاوت جایگزین شوند؛ (۲) رشتهٔ کوتاه زیرمجموعهٔ بلندتر را همیشه بعد از بلندترها replace کن؛ (۳) جایگزین‌های جدید خودشان گرام تازه می‌سازند — هر دور build+shingle تا صفر؛ (۴) `run_shingle7.py` باید `extract(strip_h(html))` باشد (بدون strip_h، HTML خام گرام می‌سازد).
- **بعدی:** نوبت ۸ (۱۱): khoshab, jajarm, ejrud, komijan, fereydunshahr, sarayan, khansar, khoda-afarin, bajestan, charoymaq, pasargad — طبق `county-import-sop-remaining-101.md`.

---

# نوبت ۶ (۱۴ شهرستان) تحویل شد — شنگل صفر — ۲۰۲۶-۱۲-۱۲ (شب)

- **دامنه:** mahallat, jovein, delijan, bileh-savar, kiar, eyvan, faruj, fanuj, ardal, nimruz, abdanan, tarom, kaleybar, sirik — نگارش پژوهش‌محور (برگهٔ دادهٔ مالک یافت نشد؛ مجوز مالک طبق استثنای «مبدأ داده»).
- **تحویل:** `batch6-counties.zip` (۱۴ زیپ) → پوشهٔ import-ready `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg` — شناسهٔ زیپ مادر `1X113w5FjAk_0TbgxE8k9_UZqPIjJeGfk` + ۱۴ زیپ تکی (mahallat `1vpXaeD2EeatYX6vTrFzDnRzjuNEf8ne2` · jovein `1qZN3I4rlgDWTIpTL46Uo_QjNAu8vo3lX` · delijan `1Zh9Zu1QHD2eeYe0_BNLBoUv-rao0Yf9S` · bileh-savar `1LpFlawgAbm9RfUdRCuHPaX99kVOSw72r` · kiar `1vs0oQK0KLrg5HbpPt9Ey-QPLJG2d5i6p` · eyvan `1PzZEOwYWz7r2JkpLhV3lYPCmGMX-elyo` · faruj `1GvKr89glD6eukt23lE-_Vq6U3Norf9hG` · fanuj `1t40KlOYki_YlVwnRBoTiGep4JFVewGPy` · ardal `1U0kp69R_KcWCVbYlve5HVqyFcbyjKzU7` · nimruz `197_tUGupLzS6_uV5xZWwednISe1IYMt7` · abdanan `1NrjBeqIPlobfnAM5GK-yh_WpXPw-teCY` · tarom `1jYCoM0ln7qkGFeEFKJuBYBMfVS48QDhu` · kaleybar `1zOYSOdHeGcRVUN7STSxmvoPmJXWB-Zqi` · sirik `1xA_J7tM2sxV9H0LZ4RgvAp6oCFzUs3W5`)؛ محلی `deliverables/county-import/batch6/`.
- **کیفیت:** هر ۱۴ سبز (BAD: 0)، ۱٬۰۰۰–۱٬۰۹۰ واژه؛ منابع ۴تایی، FAQ ۵تایی، پیوند استان دقیقاً ۱؛ ساختار `batch6_data*.py` + `batch6_extra.py` + `build_batch6.py` + `batch6_fix.py` (۹۳ رشته).
- **ضدتکرار (شنگل ۶تایی، حذف h2/h3 قالبی پیش از شمارش):** **B6×corpus (batch1–5) = 0 و B6×B6 = 0** — گزارش `tools/wp-agent/out/b6-shingle.txt`.
- **قیدها:** اختلاف جمعیت ویکی↔رجیستری برای ۶ شهر (kaleybar, fanuj, ardal, eyvan, jovein, tarom)؛ فاصلهٔ تخمینی/میانه‌گزینی ۱۱ شهر؛ مختصات مدلی ۹ شهر — همه در filter-report هر زیپ.
- **درس‌های تکراری:** (۱) پاراگراف‌های ادامه داخل dict مدرن باید با `\n\n` به مقدار کلید قبلی ادغام شوند نه رشتهٔ بدون کلید (`fix_b6_syntax.py` نوشته شد)؛ (۲) ویرایش‌های ضدتکرار خودشان گرام تازه می‌سازند — بعد از هر دور، شنگل دوباره؛ (۳) old string نباید از مرز پاراگراف/تگ بگذرد (`str.replace` روی HTML با تگ کار می‌کند نه متن استخراج‌شده).
- **بعدی:** نوبت ۷ (۱۴): rostam, avaj, arsanjan, dena, kuhrang, khonj, hamun, sarbisheh, zirkuh, mahneshan, nain, rumeshkan, meyami, sarvestan — طبق `county-import-sop-remaining-101.md`.

---

# نوبت ۲ (B6) تحویل شد — ۶ شهرستان خوزستان، شنگل صفر — ۲۲–۲۰۲۶-۱۲-۱۲ (شب)

- **دستور مالک:** «بسته بعدی رو آماده کن، ۱۶ تای قبلی منتشر شدند» + قانون «همهٔ زیپ‌ها در یک زیپ ترکیبی».
- **تحویل:** `batch2-counties.zip` (۶ زیپ کامل شهرستانی) → پوشهٔ import-ready `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg` — شناسه `16yq4GO0lkckAEHyGQ4g2fPHmBIeOFALg`.
- **کیفیت:** هر ۶ سبز (گتوند ۱٬۰۷۳ · رامشیر ۱٬۰۳۰ · اندیکا ۱٬۰۲۶ · هویزه ۱٬۰۲۲ · هندیجان ۱٬۰۳۲ · آغاجاری ۱٬۰۳۷ واژه)؛ ۴ H3 مو‌به‌مو، منابع ۳تایی، FAQ ۵تایی، پیوند استان دقیقاً ۱.
- **ضدتکرار (قانون شنگل ≤۴):** کنترل ۵-گرم بدنه (بدون تیترهای اجباری قالب) بین ۶ مقالهٔ جدید و ۱۶ مقالهٔ منتشرشده: **B×B=0 و B×A=0** پس از ۴ دور اصلاح (`FINAL_FIX..FINAL_FIX4` + `REPL/REPL_ECON/PARA_REPL/SENT_REPL(2)` در `tools/wp-agent/batch2_data.py`).
- **مکانیزم نوبت ۲ (درس بزرگ):** جمله‌های قالبی مشترک در ۶ شهرستان B در **سه جا** بودند: (۱) بدنهٔ `replace_src` (با `REPL/PARA_REPL/SENT_REPL` حل شد)، (۲) **متن‌های modern خودم در batch2_data** (پچ مستقیم)، (۳) هم‌پوشانی متن‌های خودم با هم (`FINAL_FIX..4`). موتور `build_batch2.py`: حذف جمله‌ای (نه پاراگرافی) تکرارها + `fixall` با seen درون‌بخشی + اعمال نوبتی واریانت‌ها.
- **پایان‌بندی‌های فرمولی («رضایت مردم در دست نیست»/«سه خواستهٔ دیگر بی‌پاسخ مانده‌اند») در نوبت ۱ و ۲ تکرار شده بودند — در B همه واریانت‌دار شدند؛ A منتشرشده دست‌نخورده ماند.
- **بعدی:** نوبت ۳ = ۱۲ شهرستان «بازسازی ساختاری نیمهٔ اول» (minudasht, jam, gomishan, dehloran, dehgolan, jolfa, maraveh-tappeh, chardavol, hamidiyeh, bafq, lali, khatam) — افزودن modern + حذف sa-cite + منابع + پیوند استان. الگوی موتور نوبت ۱/۲ قابل انتقال است.

---

# یتیم واقعی صفر — لینک قالبی اصلاح شد؛ ۲۸ شهر سالم‌اند — ۲۰۲۶-۱۲-۱۱

- **دستور مالک:** «ابزار اندازه‌گیری اطلاعات غلط می‌داد؛ از این به بعد نتیجه را با چک کردن یک مقاله تست کن، و پیشوند/پسوند لینک‌ها را قبلش از داده دربیاور. بعد ۲۸ شهر بدون لینک را انجام بده و ببین جزو کدام شهرها هستند — ما ۲۳۸ شهر بازسازی کردیم، شاید این‌ها از باقی‌مانده‌ها باشند.»
- **تست قرارداد لینک (قبل از شمارش، طبق دستور):** پیشوندها ۴ هاب — `/city/` ۲۲۷۲ · `/travel-guide/` ۵۹۶ · `/province/` ۵۸۶ · `/attraction/` ۴۸۴. پسوند `-city` فقط روی **۱** شهر از ۴۸۳: `isfahan-city`. پس هنجار سایت **نامک بدون پسوند** است.
- **ریشهٔ خطای سوم:** `seo_audit.py` فقط لینک بدنه را می‌شمرد؛ **سه لینک قالبی** را نمی‌دید:
  - `inc/design-2026.php:818` — کارت شهرستان در صفحهٔ استان
  - `single-city.php:46` — بلوک همسایه‌های هم‌استان
  - `template-parts/county/section-identity.php:466` — همان بلوک در شناسنامه
- **اعتبارسنجی زنده (سه تست مستقل، طبق دستور مالک):**
  - `/city/ramshir/` → `200`، ۲٬۲۸۰ واژه، `CTY-RAMSHIR`، تصویر شاخص `county-ramshir.webp`، شناسنامه کامل — **سالم**
  - `/province/khuzestan/` → کارت «شهرستان رامشیر» با لینک در فهرست ۲۹ شهرستان
  - `/province/kermanshah/` → هر ۴ شهر فهرست (کنگاور، ثلاث باباجانی، گیلانغرب، هرسین) کارت لینک‌دار
- **عدد نهایی: صفر یتیم واقعی.** ۴۰ شهر بدون لینک بدنه = **۳۲ کارت استان** + **۸ مرکز استان** (`tehran, ilam, semnan, zanjan, ardabil, bushehr, qazvin, qom` — صفحهٔ شهر ≡ استان).
- **پاسخ به سؤال مالک:** آن ۲۸ شهر **باقی‌مانده نیستند، همه بازسازی‌شده‌اند** — همه در `data/counties.php` با استان درست، `post_date` همه ۲۰۲۶-۱۰-۰۲ تا ۱۰-۰۷، توضیحات کارت‌ها «نقشه همسایگان» و «بهترین فصل سفر» دارند، ۱٬۲۶۶ تا ۲٬۲۸۰ واژه. **کاری رویشان لازم نیست.**
- **اجرا روی رجیستری ۶۲۲ رکوردی:** `body_orphan 154 → covered_by_template 140 → true_orphan 14`.
- **تحویل:** `seo_audit.py` (`load_counties()` + `template_inbound()` + تفکیک سه‌سطحی) · `test_seo_audit.py` **تازه** (۲۰ بررسی، ALL PASS) · `db-truth.json` `orphan_total: 0` · `docs/TOOLBOX.md` «تصحیح سوم — نهایی» · `build_toolbox.py` (SUPABASE ۲۵←۲۷).
- **PR #438** `ea30e8bf` ادغام شد · **GitHub #430 بسته شد** · **LAK-41 → Done**.
- **پنجمین اشتباه اندازه‌گیری — دیگر تکرار نشود:** orphans 154→42→28→**0**. درس: قبل از شمارش یتیم هر سه منبع لینک شمرده شود؛ آزمون رگرسیون جلوی تکرارش را می‌گیرد.

---

# تصحیح «۴۲ یتیم» ← ۲۸ — تفکیک لینک-هست-تارگت-خالی از بدون-لینک — ۲۰۲۶-۱۲-۱۱

- **دستور مالک:** «صندوق ابزار رو بساز» — و در پی آن تحلیل دقیق #430.
- **یافتهٔ اصلی:** عدد «۴۲ یتیم» دو پدیدهٔ متفاوت را جمع کرده بود. تفکیک قطعی ۴۸۳ شهر:
  - **۴۴۳** — `target_wp_id` پر است (سالم)
  - **۱۲** — لینک `/city/<slug>/` در بدنه هست ولی `target_wp_id` **خالی**؛ ۶۱ لینک:
    تهران ۲۰ · سمنان ۶ · زنجان ۶ · ایلام ۶ · کرمان ۵ · اردبیل ۵ · بوشهر ۴ · قزوین ۳ · یزد ۲ · قم ۲ · کرمانشاه ۱ · دلیجان ۱
  - **۲۸** — واقعاً در هیچ بدنه‌ای لینک ندارند ← کار واقعی
- **اثبات زنده:** `/city/tehran/` صفحهٔ درست «شهرستان تهران» را برمی‌گرداند (`CTY-TEHRAN`) و ۲۰ لینک به آن اشاره دارد؛ فقط `cm_links.target_wp_id` پر نشده. ⇒ **باگ ثبت داده، نه کمبود محتوا.**
- **دو ادعای قبلی رد شد:**
  1. «نامک‌ها `-city` دارند» — غلط. `data/counties.php` ۴۸۳ ردیف، **۴۷۳ نامک بدون `-city`**. `sa_province_profile_county_entries()` (`inc/province-profile.php` L296–317) همین حالا fallback `-city`/`-county` دارد. **هیچ تغییر کدی لازم نیست.**
  2. «۳۹ شهر در رجیستری نیستند» — غلط. فقط ۸ مورد نیستند و آن‌ها مرکز استان با صفحهٔ شهر خودشان‌اند.
- **۷ نامک شکستهٔ `/city/`:** `abarkuh, ahvaz, ashkezar, bushehr, mehriz, semnan, yazd` — هر هفت با پسوند غلط `-city`/`-county`؛ همان ۵ لینک شکستهٔ فاز ۳.
- **تصحیح در git:** `kpis.city.no_inbound` ۳۹←۲۸ · `kpis.orphan_total` ۴۲←۳۱ · `corrections.F1.affected` ۴۲←۳۱ · بلوک تازهٔ `orphan_audit`.
- **`db-truth.json` ردیابی شد:** در `.gitignore` بود و تصحیح اعداد در گیت گم می‌شد؛ مثل سه گزارش دیگر `runs/` با `!` استثنا شد.
- **`seo_audit.py` تغییری نخواست** — گراف را داینامیک از `--pages` می‌سازد (L83–97) و `unresolved` را جدا می‌شمارد.
- **PR #435** (`154c8156`): صندوق ابزار v1.0 + ۴ ردیف تشخیص (SUPABASE ۲۱←۲۵) · **PR #436** (`63abf48e`): تصحیح یتیم + ردیابی db-truth.
- **دام‌های تحلیل که دیگر تکرار نشوند:** (a) join روی `p.wp_id` ولی فیلتر `from_wp_id` ⇒ شمارش کاذب؛ (b) `post_name` تنها بین `post_type` مبهم است — همیشه `post_type` فیلتر شود؛ (c) «۳۹ شهر در رجیستری نیست» غلط بود.
- **گام بعد:** ۲۸ شهر بدون لینک (کار محتوایی) + ۱۲ شهر با `target_wp_id` خالی (رفع در `analyze_links.py`). تسک‌ها تصحیح شدند: GitHub #430، Linear LAK-41.

---

# فاز ۳ — ممیزی سئو کامل شد؛ چهار یافتهٔ اولیه غلط بود — ۲۰۲۶-۱۲-۱۱

- **دستور مالک:** «PR #428 را مرج کن → منبع سئو `sa_*` است نه Yoast/Rank Math → ممیزی کامل فاز ۳ (ساختار سئو، محتوای نازک، مقالات کم‌واژه، مقالات یتیم، H1/H2/H3) → نقشهٔ راه و رتبه‌بندی را خودت تعیین کن → گزارش کامل + تسک در Linear یا GitHub Issues.»
- **PR #428 مرج شد** (`a1dbb68`). رجیستری زنده + دامپ Supabase + بررسی HTTP زنده هر سه استفاده شدند.
- **مهم‌ترین نتیجه:** سایت در **متادیتای سئو بی‌عیب** است — ۶۷۴/۶۷۴ `sa_seo_title`، صفر عنوان/توضیح تکراری، صفر نوشتهٔ بدون `<h2>`، صفر پرش سطح. علتش هم ساختاری است: `inc/publish-gate.php:84` سه فیلد سئو را الزامی می‌کند.
- **چهار یافتهٔ اولیه با تأیید رد شدند** (ثبت‌شده در `db-truth.json` و roadmap):
  - «۱۵۴ یتیم» → **۴۲** (رجیستری لینک‌های قالب‌ساز را نمی‌بیند؛ سایت ۴ هاب کامل دارد)
  - «۱۲۲ H1 تکراری» → **۰** در HTML نهایی (`sa_single_h1_filter` اولویت ۱۱ روی `the_content`)
  - «۱۰۰ لینک شکسته» → **۵** (بقیه با HTTP زنده ۲۰۰)
  - «۵۸۹ بدون تصویر» → **۵۴**
- **دو مسئلهٔ واقعی:**
  1. **۱۰ جاذبهٔ شاخص، نازک‌ترین صفحه‌های سایت‌اند** — شاهچراغ ۴۴۵، سی‌وسه‌پل ۴۶۲، پل خواجو ۴۶۶، نقش رستم ۴۷۱، وانک ۴۸۶، باغ ارم ۴۹۴، بیشاپور ۴۹۹، مارگون ۵۱۱، وکیل ۵۲۶، پاسارگاد ۵۳۷ (میانهٔ سایت ۱٬۵۱۹).
  2. **۳۹ شهرستان بدون لینک ورودی** — ۱۱ تایشان مراکز استان با ۱٬۶۵۰–۲٬۸۵۰ واژه؛ علت: نامک `-city` در `sa_county_link_roster()` (`inc/county-profile.php:730`) با نامک واقعی مقاله نمی‌خواند.
- **تحویل‌ها:** `tools/content-metadata/seo_audit.py`، `runs/seo-audit.json`، `runs/db-truth.json`، `docs/live-site/seo-roadmap.md`، `docs/live-site/registry/page-paths.txt`؛ GitHub #429/#430/#432/#433 (#431 بسته شد)؛ Linear LAK-40/41/42؛ برگهٔ SEO داشبورد بازنویسی شد.
- **قاعدهٔ روش که باید حفظ شود:** هیچ یافته‌ای به گزارش نمی‌رسد مگر با **پاسخ HTTP زنده** یا **دامپ کامل دیتابیس** تأیید شود. گراف رجیستری فقط «مشکوک» علامت می‌زند.

---

# فاز ۲ — اسنپ‌شات دیتابیس در Supabase، اجرا و سنجش شد — ۲۰۲۶-۱۲-۱۱

- **دستور مالک:** «دیتابیس وردپرس رو به Supabase ببر، اسکریپت پایتون بنویس، تکرار محتوا و لینک شکسته رو تحلیل کن، داشبورد بساز، پلن فاز ۲ رو به‌روز کن.»
- **ورود داده:** `IR_posts.csv` (۱۳٬۳۰۱٬۷۲۱ بایت، md5 `2ded469a…`) در ۱۸ دستهٔ ۴۰تایی روی رانر خوانده و از RPC `cm_ingest_csv` عبور داده شد؛ **۶۸۱ مقاله، ۶۸۱ متا، ۴٬۳۳۰ لینک، ۹۲۵ مقصد**.
- **مدل امنیتی:** RLS روی همهٔ `cm_*` بدون policy + RPCهای `security definer` + «پنجرهٔ موقت» `cm_config.ingest_open`/`ingest_budget`؛ کلید عمومی در هدر `apikey`. پنجره در پایان بسته شد.
- **یافته‌های تحلیل:** فقط **۵ لینک شکستهٔ داخلی** (نامک `-city`/`hamadan` در برابر نامک کوتاه)؛ ۷۴ مورد ۴۰۳/۵۲۲/خطای شبکه = محدودیت ربات/جغرافیایی میزبان؛ **۰ تکرار ≥۷۰٪**، بالاترین ۴۶٪ بین شهرستان‌های هم‌استان (قالب مشترک).
- **اشتباه رایجی که رد شد:** `similarity()` تری‌گرامِ Postgres روی اسناد ۱۵۰۰ واژه‌ای از تایم‌اوت API می‌گذشت؛ جایگزین: `dup_check.py` با شی‌نگل ۴ واژه + جاکارد + آستانهٔ دقیق `t(|A|+|B|)/(1+t)`.
- **داشبورد:** Sheets `1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg` (OVERVIEW/BROKEN_LINKS/DUPLICATES/POST_TYPES/SEO/README).
- **گام بعد (فاز ۳):** اصلاح ۵ لینک نیازمند ویرایش `post_content` است و پل `sa-agent` عمداً این را رد می‌کند؛ باید یا `wp-cli` روی رانر سایت باشد یا مالک دستی اصلاح کند.

---

# معماری خط تولید لایه‌ای متادیتای محتوا — ۲۰۲۶-۱۲-۱۱

- **دستور مالک:** «می‌خوام افزونه بسازی که هر بار بخشی از اطلاعات سایت رو استخراج کنه… لایه‌لایه، کارهای کوچیک، اول استخراج بعد ویرایش بعد جایگزاری؛ قبلش تحقیق کن، بهترین روش رو توضیح بده.»
- **تحقیق کامل انجام شد:** گوگل (title link / snippet)، وردپرس رسمی (pagination, application passwords, register_post_meta, permission_callback)، و پنج پیاده‌سازی موفق GitHub (yoast-bulk-meta، bulk-seo-meta-editor-for-ai-agents، wordpress-seo-connector، wp-cli-post-meta-import، wp-seo-doctor) + Rank Math و techearl.
- **نتیجهٔ انتخاب ابزار:** Google Sheets میز کار؛ Notion لاگ یافته؛ Linear وظیفه‌ها؛ Supabase آینهٔ اختیاری؛ GitHub اسنپ‌شات/انتقال.
- **تحویل‌ها:** `docs/live-site/content-metadata-pipeline-plan.md`، افزونهٔ `sa-content-metadata` v0.1.0 (فقط `/status` و `/export`)، `tools/content-metadata/program-state.json`، Sheet `1qYfzP2KKvxnMQJ1tCyRTyy3siluvr64j6Pzsh2HXPEg` با نمونهٔ ۲۵ ردیفی، LAK-31…LAK-39، Notion `A-31`.
- **وضعیت:** هیچ نوشتن زنده‌ای انجام نشده؛ تا تأیید مالک + dry-run + پشتیبان + `base_hash` هیچ `apply` مجاز نیست.
- **گام بعد:** استقرار افزونه و استخراج تازهٔ L0 از سایت زنده در ۶ بچ ۱۰۰تایی.

---

# انتشار زندهٔ `semirom`/سمیرم (اصفهان) — شمارندهٔ ۳۴۶/۴۸۳ — ۲۰۲۶-۱۲-۱۰

- **دستور مالک:** «این شهرستان سمیرم اصفهتن رو طبق فرمول سایت منتشر کن» + الزام رعایت کامل `AGENTS.md` و ۱۰ تلهٔ ممنوعه و به‌روزرسانی هم‌زمان `.memory/` و `SESSION-STATE.md`. خواندن اجباری انجام شد: `SESSION-STATE.md` → `.memory/wiki/hot.md` → `.memory/wiki/roadmap.md` (+ `AGENTS.md`).
- **شهرستان:** `semirom` (اصفهان) · `wp_id 156` · backup `7828` · نامک زنده `semirom` · جمعیت ۱۳۹۵ نزدیک به `74,109` · مساحت `5,224` کیلومتر مربع · ارتفاع شهر حدود `2,460` متر · مختصات `31.4142, 51.5694`.
- **خروجی‌ها:** `tools/wp-agent/replace_src/data/semirom.json` (هفت بخش اجباری + `food`، ۲٬۲۶۳ واژه) · `docs/live-site/briefs/semirom.md` · `tools/wp-agent/outbox/20261117-replace-semirom/` (HTML + متا + summary) · `tools/wp-agent/jobs/20261210-w27-semirom.json`.
- **گیت‌ها (همه سبز):** `county_page.py` OK · `check_template.py` ۱/۱ `OK` (بدون ویکی‌پدیا، دو دامنهٔ مستقل) · `selected_template_filter.py --outbox` **PASS** (بدون FAIL، فقط NOTE نرم) و همان نتیجه با `--live docs/live-site/registry/live-articles.json` (پیکرهٔ ۶۲۲ رکوردی، بدون هم‌پوشانی ۸واژه‌ای) · `voice_strip --check --slug semirom` = `left_for_hands=0`.
- **رفع‌های حین گیت:** حذف «در گزارش‌های محلی» و «در گزارش‌های استانی» (استناد درون‌متنی)؛ حذف «لازم است» (جای‌نگهدار)؛ حذف «باید»؛ یکسان‌سازی پیوند `/city/shahreza/` (فقط یک بار در `map`)؛ حذف خط ویکی‌پدیا از `sa_sources` (دامنهٔ ممنوع در فیلتر) و افزودن پاراگراف به `food` + پوشش «سوخت» در `stay`.
- **انتشار:** PR #424 → merge (`06f54da`) → Build gates روی `main` `48608997021` **success** → `wp-agent` `48609854326` **success** → cache-purge `posts [156]` → probe `/city/semirom/` = **HTTP 200** (`index, follow`، کانونیکال درست). نتیجه: `tools/wp-agent/results/20261210-w27-semirom.json`.
- **تلهٔ تازه (در `SESSION-STATE.md` §۳ ثبت شد):** اجرای `wp-agent` پیش از سبز شدن گیت `push` روی `main` با شکست «Verify build gates for this exact commit» متوقف می‌شود؛ در آن حالت فایل `results/` ساخته نمی‌شود و همان نام جاب دوباره قابل اجراست.
- **شمارندهٔ زنده:** **۳۴۶ از ۴۸۳** (`w27` = ۱۱/۲۰؛ ۱۳۷ مانده). **گام بعد:** ۹ شهرستان باقی‌ماندهٔ `w27`، سپس `w28`؛ ارتقای `minudasht` پیش از انتشار.

# ادامهٔ تولید مقالات شهرستان — دستهٔ ۱ موج `w27` منتشر شد (۵/۲۰؛ زنده) — ۲۰۲۶-۱۲-۰۹

- **دستور مالک:** «ادامه نوشتن مقالات شهرستان» + تأیید انتشار («چرا منتشر نکردی...؟») → دستهٔ ۱ اجرا و منتشر شد. شمارندهٔ زنده اکنون **۳۴۰/۴۸۳** است.
- **۵ شهرستان منتشرشده (دستهٔ ۱ `w27`):** `khalkhal` (`145`/backup `7784`, اردبیل)، `khormoj`/دشتی (`204`/`7786`, بوشهر)، `ramian` (`445`/`7788`, گلستان؛ ارتقا از پیش‌نویس قدیمی)، `sib-va-suran` (`313`/`7790`, سیستان و بلوچستان)، `kavar` (`337`/`7792`, فارس).
- **خروجی‌ها:** `replace_src/data/<slug>.json` + `outbox/20261117-replace-<slug>/` + بریف `docs/live-site/briefs/<slug>.md` + جاب `tools/wp-agent/jobs/20261209-w27-batch-1.json`.
- **گیت‌ها (همه PASS):** `county_page.py` build 5/5؛ `check_template.py` 5/5؛ `voice_strip --check` = `left_for_hands=0` برای هر ۵؛ `selected_template_filter.py` بدون FAIL (فقط NOTE نرم)؛ هم‌پوشانی شینگل ۸واژه‌ای درون‌دسته = `0` جفت بالای ۴.
- **انتشار:** PR #416 → merge `main` → Build gates `48408957856` سبز → `wp-agent` run `48409743103` **success** → cache-purge + probe **۵/۵ HTTP 200**. نتیجه: `tools/wp-agent/results/20261209-w27-batch-1.json`.
- **نکات اعمال‌شده:** `ramian` از پیش‌نویس قدیمی به استاندارد فعلی ارتقا یافت (حذف `sources` درون پاراگراف/ارجاع درون‌متنی، افزودن `modern/food/food_list`، اصلاح متا/مختصات/جمعیت شهری). برای `khormoj` حرف عربی «ة» در منبع اصلاح شد؛ «انجام شود» در `kavar` حذف شد؛ هم‌پوشانی شینگل با بازنویسی یک جمله در `khormoj` و `kavar` به ۰ رسید.
- **گام بعد:** دستهٔ ۲ `w27` = `takab`, `divandarreh`* , `garmsar`, `germi`, `ahram` (۵تایی). `divandarreh` و `minudasht` پیش‌نویس قدیمی دارند و پیش از انتشار باید به استاندارد فعلی ارتقا یابند.

# یکپارچه‌سازی سه‌بعدی هاب‌های اصلی، منوی همبرگری شیشه‌ای مات و رفع اپرا روی `/iran-map/` در نسخهٔ `2.46.0` — ۲۰۲۶-۱۲-۰۸

- **قالب فرزند نسخهٔ `2.46.0` (فاز ۵ بازطراحی کلی سایت):**
  1. **رفع دائمی مشکل «نقشه تعاملی» در مرورگر اپرا (`/iran-map/` — `inc/dashboard.php`, `inc/guide-hub.php`, `inc/seo.php`, `template-dashboard.php`, `front-page.php`, `template-tarin-ha.php`):** افزودن مسیرهای بدون‌کش `/iran-map/` و `/interactive-map/` (`sa_iran_map=1`) با وضعیت `200`، کانونیکال استاندارد به `/dashboard/`، تابع ناوبری `sa_dashboard_nav_url()` و ترمیم خودکار آیتم‌های منوی دیتابیس (`wp_nav_menu_objects`) تا کش ۳۰۱ قدیمی مرورگر اپرا کاملاً دور زده شود.
  2. **منوی همبرگری شیشه‌ای مات و ناوبری کامل هدر/فوتر (`header.php`, `footer.php`, `inc/design-2026.php`, `assets/css/child.css`, `assets/js/sa-2026.js`):** پنل شیشه‌ای مات (`backdrop-filter: blur(22px) saturate(165%)`) با دکمهٔ سه‌خطی به ضربدر، جست‌وجوی درونی، همهٔ ۷ بخش اصلی سایت و صفحات اعتماد منتشرشده (`درباره ما`، `تماس با ما`، `سیاست تحریریه`، `حریم خصوصی` و `ثبت تجربه`).
  3. **ارتقای سه‌بعدی و یکپارچهٔ ۴ هاب مادر و تک‌صفحهٔ راهنما (`archive-province.php`, `archive-city.php`, `archive-attraction.php`, `inc/guide-hub.php`, `template-parts/2026/guide-hub.php`, `template-parts/content-single-post.php`, `inc/seo.php`):** اطلس ۳۱ استان با فیلتر ۵ پهنهٔ جغرافیایی و کارت‌های آماری؛ فهرست بدون‌تکرار شهرستان‌ها به تفکیک استان با جست‌وجو و فیلتر آنی و عنوان سئوی `شهرستان‌های ایران`؛ افزودن جست‌وجوی متنی (`sa_q`) و رفع تکرار `شهرستان شهرستان` در گنجینهٔ دیدنی‌ها؛ و هم‌راستاسازی عنوان و هدر سه‌بعدی `/travel-guide/` و صفحات تکی راهنما با مهارت‌های طبیعت‌گردی، کمپینگ و جاده.

# بازطراحی و ارتقای ۳ برگهٔ ویترینی در نسخهٔ `2.45.1` (`/`، `/dashboard/`، `/tarin-ha/`) + درگاه واحد `SESSION-STATE.md` — ۲۰۲۶-۱۲-۰۸

- **توقف موقت تولید مقاله به دستور مالک و تمرکز روی ویترین و تجربهٔ کاربری:** شمارندهٔ شهرستان‌های زنده بدون تغییر در **۳۳۵ از ۴۸۳** (`w01`–`w26` کاملاً تمام‌شده؛ ۱۴۸ مانده) و **۶۷/۶۷** راهنمای سفر در پست‌تایپ مستقل `guide` قرار دارد.
- **قالب فرزند نسخهٔ `2.45.1` (زنده روی سایت):**
  1. **صفحهٔ نخست (`/` — هاب سئو و تجربهٔ کاربری):** هیرو دوقلو با قاب منظرهٔ ایران (`fetchpriority="high"`) و جست‌وجوی آنی فراگیر (استان، شهر، جاذبه، راهنمای سفر)؛ تنوع ملی واقعی در ۶ گنجینهٔ میراث جهانی و ژئوپارک از ۶ استان متمایز با پشتیبانی `aliases` نامک‌های زندهٔ وردپرس (`تخت جمشید` [فارس]، `میدان نقش جهان` [اصفهان]، `کاخ گلستان` [تهران]، `سازه‌های آبی شوشتر` [خوزستان]، `شیخ صفی‌الدین اردبیلی` [اردبیل]، `دره ستارگان قشم` [هرمزگان])؛ کاوشگر ۵پهنه‌ای ۳۱ استان (`sa_home_province_regions()`) با لینک‌های مستقیم قابل‌خزش؛ ویترین ۴ راهنمای سفر (`sa_home_featured_guides()`) با کاور WebP؛ هدایت دکمهٔ مقالات اخیر به `/city/` همراه پیوندهای مکمل `/attraction/` و `/travel-guide/`؛ و اسکیمای `CollectionPage` (`hasPart`) در `inc/schema.php`.
  2. **نقشهٔ تعاملی قاب‌دار (`/dashboard/`):** یکپارچه‌سازی نوار ابزار بالای داشبورد در حالت `body.sa-dash--framed` (حذف تکرار لوگو و دکمهٔ بازگشت با حفظ کامل حالت مستقل `SA_DASHBOARD_STANDALONE`)، افزودن پیوند متقابل به `/tarin-ha/` و آرشیوهای استان/شهر، پالایش فارسی‌سازی تب‌ها و رفع نشت CSS در متا دیسکریپشن سئو.
  3. **مشاهیر و مفاخر (`/tarin-ha/`):** رفع کامل باگ فیلتر دورهٔ زمانی با `sa_tarin_ha_resolve_era()` (`pre + post === 136` در برابر `54` قبلی: `۲۶` پیش از انقلاب + `۱۱۰` پس از انقلاب)، ارتقای هدر ویترینی سرمه‌ای با ۴ شاخص کلیدی، پیوند مستقیم به `/dashboard/` و افزودن متا دیسکریپشن اختصاصی سئو.
  4. **درگاه واحد شروع نشست:** ارتقای `SESSION-STATE.md` و `AGENTS.md` برای پشتیبانی از یک پرامپت کوتاه، ثابت و خودکفا در آغاز تمام نشست‌های بعدی.

# تکمیل کامل فاز ۳: انتشار زندهٔ ۲۰/۲۰ شهرستان موج `w26` (۳۳۵/۴۸۳ زنده، ۱۴۸ مانده) — ۲۰۲۶-۱۲-۰۸

- **موج بیست‌وششم (`w26`) به‌طور کامل روی سایت زنده بسته شد (۲۰/۲۰ زنده، تداخل شینگل `0`، منبع ویکی‌پدیا `0`):**
  - ۵ شهرستان از کوهورت آماده از پیش زنده و `PASS` بودند: `tuyserkan` (`1929`), `asadabad` (`1930`), `kahnuj` (`1850`), `astara` (`463`), `rigan` (`503`).
  - **دستهٔ ۱ (`48289690781`، کامیت `e12eaae`):** `bagh-e-malek` (`276`/`7747`), `aran-bidgol` (`167`/`7749`), `ganaveh` (`203`/`7751`), `abadeh` (`333`/`7753`), `mahmudabad` (`537`/`7755`) — `cache-purge` + پروب ۵/۵ `200`.
  - **دستهٔ ۲ (`48290213646`، کامیت `0234c1b`):** `konarak` (`312`/`7757`), `bavi` (`277`/`7759`), `bostanabad` (`108`/`7761`), `damghan` (`298`/`7763`), `omidiyeh` (`272`/`7765`) — `cache-purge` + پروب ۵/۵ `200`.
  - **دستهٔ ۳ (`48291344762`، کامیت `1f3e70c`):** `eqlid` (`334`/`7767`), `shahin-dezh` (`136`/`7769`), `lamerd` (`335`/`7771`), `sepidan` (`336`/`7773`، با پیوند داخلی `/attraction/margoon-falls/`), `bijar` (`397`/`7775`) — `cache-purge` + پروب ۵/۵ `200`.
- **گیت‌های کیفیت و کاتالوگ:** PR #409 (`3929f48`) و `Build gates` روی `main` (`48288724953`) سبز؛ `selected_template_filter` ۲۰/۲۰ `PASS`؛ `check_template` ۲۰/۲۰ `OK`؛ `voice_strip --check` = `0`؛ `wave_overlap w26` = `0` جفت بالای ۴؛ `content-catalog/` با شمار جدید **۳۳۵ زنده / ۱۴۸ مانده** همگام شد؛ ایشوی Linear **`LAK-27`** بسته شد.

# تکمیل کامل فاز ۱ (قالب `2.44.0` + مهاجرت ۶۷ راهنمای کمپینگ) و فاز ۲ (بستن ۲۰/۲۰ موج `w25` + ارتقای CTR سرچ کنسول) — ۲۰۲۶-۱۲-۰۸ (۳۱۹/۴۸۳ زنده)

- **فاز ۱ بر روی سایت زنده به سرانجام رسید (`48222579920`، کامیت `5292031`):**
  - قالب فرزند `sarzaminaryan-child` به نسخهٔ **`2.44.0`** ارتقا یافت (`healthy: true`): بازنشستگی کامل اسکیمای `FAQPage` مطابق استاندارد می ۲۰۲۶ گوگل، حفظ آکاردئون‌های بصری پرسش‌های پرتکرار و یکپارچگی JSON-LD.
  - هر **۶۷ از ۶۷** مقالهٔ آموزش کمپینگ و بقا از `post` به پست‌تایپ مستقل `guide` مهاجرت داده شدند (`migrated_count: 67`, `pending_count: 0`, پشتیبان `guides-20261120-201223.json`)؛ سایت‌مپ قدیمی `wp-sitemap-posts-post-1.xml` از `/wp-sitemap.xml` حذف شد و سایت‌مپ `guide` فعال گردید (رفع ریشه‌ای هم‌خوری ایندکس دوگانه در سرچ کنسول).
- **فاز ۲ بر روی سایت زنده به سرانجام رسید (۳۱۹ از ۴۸۳ شهرستان زنده، ۱۶۴ مانده):**
  - **تکمیل موج `w25` (۲۰/۲۰ زنده، تداخل شینگل `0`):** هفت شهرستان دستهٔ ت (`firuzabad` `330`/`7709`, `esfarayen` `72`/`7711`, `sardasht` `134`/`7713`, `qayenat` `243`/`7715`, `malekan` `115`/`7717`, `azarshahr` `106`/`7719`, `astaneh-ye-ashrafiyeh` `460`/`7721` در run `48223050804`) به‌همراه پاک‌سازی نهایی ۵ صفحهٔ موج `w25` (`buin-zahra` `355`/`7723`, `naqadeh` `139`/`7725`, `sarab` `112`/`7727`, `ramhormoz` `285`/`7729`, `masjed-soleyman` `292`/`7731` در run `48224828504`) با پروب ۱۲/۱۲ `200` منتشر شدند.
  - **ارتقای CTR هفت شهرستان صفحهٔ اول سرچ کنسول (`48225487159`، کامیت `a158346`):** متای عنوان و توضیح سئوی `baharestan` `220`/`7733`, `andimeshk` `274`/`7735`, `shahreza` `164`/`7737`, `karun` `289`/`7739`, `roshtkhar` `1309`/`7741`, `raz-jargalan` `77`/`7743`, `miandoab` `138`/`7745` بر پایهٔ کوئری‌های واقعی سرچ کنسول بازنویسی و با پروب ۷/۷ `200` منتشر شد.
- **مقاوم‌سازی زیرساخت `wp-agent` (PRهای #405، #406، #407):** رفع قطع اتصال موقت کارگرهای LiteSpeed پس از `cache-purge` کامل در `theme-update`، ثبت رسید خطای سطح بالا، افزودن `acknowledge_reconciled_job`، و رفع ماندن `active['intent']` بین گام‌های `update` و خطای `TimeoutError` سوکت (`[BUG-20261208-06]`, `[BUG-20261208-07]`).
- **کاتالوگ جامع بازتولید شد:** `content-catalog/` با شمار جدید **۳۱۹ زنده / ۱۶۴ مانده** (`۶۰` پیش‌نویس آمادهٔ ضدتکرار، `۱۰۴` نیازمند نگارش) همگام گردید.

# ایجاد کاتالوگ جامع محتوا و سئو (`content-catalog/`)، ادغام سرچ کنسول و سبک‌سازی ۲۱ مگابایتی مخزن — ۲۰۲۶-۱۲-۰۸

- پژوهش استانداردهای ۲۰۲۶ گوگل (People-First E-E-A-T، GEO، هم‌خوانی ۱۰۰٪ اسکیما و بازنشستگی ریچ‌ریزالت `FAQPage` در می ۲۰۲۶) انجام و در [`content-catalog/SEO-DIAGNOSTICS-2026.md`](../../content-catalog/SEO-DIAGNOSTICS-2026.md) و قالب مرجع [`content-catalog/TEMPLATE-2026-ARTICLE.md`](../../content-catalog/TEMPLATE-2026-ARTICLE.md) پیاده شد.
- غربال‌گری کامل ۹ کانکتور فعال: `GitHub`, `Google Sheets` (شیت زندهٔ سرچ کنسول `1qoV_r3Z7IU-gtDc0YcrqTxrZG246Lc0eo0LSyNnKSvY`), `Supabase`, `Linear`, `Notion`, `Google Drive/Docs` تصویب شدند و `Gmail`, `Google Calendar`, `Google Slides` کنار گذاشته شدند.
- زیرساخت کاتالوگ بازتولیدپذیر (`tools/catalog/build_catalog.py` + `test_catalog.py`) ساخته شد که هر ۴ بخش سایت (**۴۸۳ شهرستان، ۳۱ استان، ۹۴ جاذبهٔ زنده + ۱۰۴ پیش‌نویس محلی، ۶۷ مقالهٔ کمپینگ**) را با پیوندهای مستقیم، آمار سرچ کنسول و برچسب‌های عیب‌یابی در `content-catalog/` یکپارچه می‌کند.
- سبک‌سازی ایمن مخزن (~۲۱ مگابایت): حذف پوشه‌های منسوخ و بی‌استفاده (`reports/cleanup/`, `backups/cleanup-20261018-180852/`, `piano_laxpartem/`, `attachments/`, `samples/` و ۱۸ فایل/پوشهٔ یتیم در `outbox/` و `results/`) با حفظ صددرصدی قفل `jobs↔results` و گیت‌های CI. شمارندهٔ زنده بدون تغییر: **۳۱۲/۴۸۳**.

# راه‌اندازی نقش هماهنگ‌کنندهٔ محتوا و ایجاد `SESSION-STATE.md` — ۲۰۲۶-۱۲-۰۸

- فایل `SESSION-STATE.md` در ریشهٔ فضای کاری برای تجمیع سریع وضعیت پروژه و ۱۰ تلهٔ ممنوعه ایجاد و با `.memory/` همگام شد؛ سلامت اتصال هر ۵ کانکتور (`Supabase` پروژهٔ `yesseutgyatmxsaswghb`، `Linear` تیم `LAK`، `Notion`، `Google Drive` و `Google Docs`) راستی‌آزمایی گردید (شمارندهٔ زنده بدون تغییر: **۳۱۲/۴۸۳**).
- آمادهٔ دریافت دستور تولید/بازنویسی دستهٔ بعدی (پیشنهاد: دستهٔ ت موج `w25` شامل فیروزآباد، اسفراین، سردشت، قائنات، آذرشهر، آستانه اشرفیه، ملکان در دسته‌های کوچک ۵تایی).

# انتشار پاک‌سازی صدا روی ۸ صفحهٔ زندهٔ موج ۲۵ — انجام شد (۲۰۲۶-۱۲-۰۸)

- Run `48004458163` روی main با `job=tools/wp-agent/jobs/20261208-w25-voice-clean.json` و `live_write_ack=owner-explicit-approval` → **موفق**.
- هشت صفحه به‌روزرسانی و پشتیبان‌گیری شد: آق‌قلا `487`/`7682`، نقده `139`/`7684`، گچساران `432`/`7686`، کلاله `446`/`7688`، سراب `112`/`7690`، بوئین‌زهرا `355`/`7692`، رامهرمز `285`/`7694`، مسجدسلیمان `292`/`7696`؛ `cache-purge` انجام و `probe` هر ۸ آدرس `200`.
- نتیجه در `tools/wp-agent/results/20261208-w25-voice-clean.json` (کامیت `ff7a6fd` روی main).
- نکتهٔ ورودی: مقدار `job` در `workflow_dispatch` باید **مسیر کامل** `tools/wp-agent/jobs/<name>.json` باشد، نه فقط نام.

# پاک‌سازی صدا در همهٔ پیش‌نویس‌ها (۲۰۲۶-۱۲-۰۸، ادامهٔ PR #400)

- `voice_strip.py` v3: بند گزارشی با فعل خبری، استناد میانی، «مطابق/طبق گزارش»، **نام رسانه‌ها** و پیمایش تودرتو (list→dict→list) را هم می‌گیرد. `--check` → `left_for_hands=0`، `legacy_pending=32` (۱۳ پیش‌نویس نسل قبل بدون `modern`؛ در `replace_src/voice_manual_fixes.json` ثبت شده‌اند).
- ۲۰۷ جمله خودکار + ۴۷ جمله دستی؛ ۱۱۰ صفحهٔ بازسازی‌شده `check_template` OK.
- گارد `check_voice()` قاعدهٔ «نام رسانه در بدنه» را هم دارد و «به معرفی برند» را استثنا می‌کند.
- **منتشرنشده:** `jobs/20261208-w25-voice-clean.json` (۸ صفحهٔ زندهٔ w25) منتظر تأیید صریح مالک.

# دستور مالک: استناد درون‌متنی ممنوع — پاک‌سازی صدای موج ۲۵ (۲۰۲۶-۱۲-۰۸)

- **قاعدهٔ تازه (`[BUG-20261208-05]`):** «به گفتهٔ/به گزارش/به معرفی/بر پایهٔ گزارش/همان منبع/نام خبرگزاری» در بدنهٔ متن ممنوع؛ راوی با صدای خودش می‌گوید و استناد فقط در `sa_sources` است. ثبت‌شده در `docs/live-site/county-selected-template.md` §۹٫۱ و `AGENTS.md` قانون ۱۴.
- **گارد:** `replace_src/check_template.py` حالا `check_voice()` دارد و چنین صفحه‌ای را FAIL می‌کند (تست در `test_county_template.py`)؛ ابزار پاک‌سازی `replace_src/voice_strip.py` (`--check`/`--apply`).
- **اجرا:** ۱۴۹ جمله به‌صورت خودکار و ۴۹ جملهٔ w25 با دست بازنویسی شد؛ **موج ۲۵ صفر موردِ باقی‌مانده** دارد. ۴۹ جمله در پیش‌نویس‌های موج‌های دیگر مانده که با گارد جدید هرگز منتشر نمی‌شوند.
- **انتشار پاک‌سازی:** `jobs/20261208-w25-voice-clean.json` برای ۸ صفحهٔ زندهٔ تغییرکرده (آق‌قلا، نقده، گچساران، کلاله، سراب، بوئین‌زهرا، رامهرمز، مسجدسلیمان) — همه PASS/۰/OK، هم‌پوشانی صفر.

# دستهٔ ب و پ موج ۲۵ منتشر شد (۹ صفحه) — ۲۰۲۶-۱۲-۰۸

- **دستهٔ پ هم منتشر شد** (run `47997374932`): دشت آزادگان `283`/`7674`، رودبار جنوب `1858`/`7676`، رامهرمز `285`/`7678`، مسجدسلیمان `292`/`7680`؛ `cache-purge [283,1858,285,292]`؛ `probe` ۴/۴ `200` + `index, follow` + `h1=1` + `og:image`. **شمار زنده: ۳۱۲ از ۴۸۳** (۱۷۱ مانده: ۶۷ با پیش‌نویس، ۱۰۴ بدون متن).
- **قدم بعد:** هفت شهرستان دستهٔ ت (فیروزآباد، اسفراین، سردشت، قائنات، آذرشهر، آستانه اشرفیه، ملکان) — سنگین‌ترین تداخل موج (تا ۸۸ شینگل) — تا موج ۲۵ تمام شود.

- **دستهٔ ب منتشر شد** (run `47996138343`، ۶۵ ثانیه): بناب `109`، کبودرآهنگ `1926`، دماوند `216`، سراب `112`، بوئین‌زهرا `355` — پشتیبان `7664`–`7672`، `cache-purge` ۵ شناسه، `probe` ۵/۵ `200` + `index, follow` + `h1=1` + `og:image`.
- **دستهٔ پ مسدود شد و علتش رفع شد (`BUG-20261208-04`):** کمیت نتیجهٔ انتشار با `GITHUB_TOKEN` گردش‌کار `push` نمی‌سازد، پس `HEAD` گیت سبز ندارد؛ `check_build_gate.py` اکنون جدِ سبز را فقط وقتی می‌پذیرد که فاصله تا `HEAD` صرفاً `results/`/`state/`/`backup/agent/` باشد.
- **قدم بعد:** ادغام PR دروازه (که خودش یک Build gates واقعی روی `main` می‌سازد) و سپس اجرای دستهٔ پ.

# موج `w25` ادامه یافت: دستهٔ ب (۵) و پ (۴) آمادهٔ انتشار + نقشهٔ موج‌به‌موج (۲۰۲۶-۱۲-۰۸)

- **نقشهٔ بقیهٔ کار:** `docs/live-site/wave-plan-w25-plus.md` — ۴۸۳ شهرستان در ۳۴ موج؛ ۳۰۳ زنده، ۱۸۰ مانده (۷۶ با پیش‌نویس، ۱۰۴ بدون متن). موج‌های `w26`–`w34` جدول تفصیلی دارند.
- **آمادهٔ انتشار (گیت‌ها سبز، هم‌پوشانی درون‌دسته صفر):** دستهٔ ب = بناب `109`، کبودرآهنگ `1926`، دماوند `216`، سراب `112`، بوئین‌زهرا `355` (کار: `jobs/20261208-w25-batch-b-tidy.json`)؛ دستهٔ پ = دشت آزادگان `283`، رودبار جنوب `1858`، رامهرمز `285`، مسجدسلیمان `292` (کار: `jobs/20261208-w25-batch-c-tidy.json`). پرچم `owner_approved_live_edit` **false** تا تأیید صریح مالک.
- **ابزار تازه:** `replace_src/wave_dup_worklist.py` — سنجهٔ تکرار را به سطح پاراگراف می‌شکند و می‌گوید کدام بند با کدام شهرستان مشترک است.
- **دستهٔ ت (در صف):** فیروزآباد، اسفراین، سردشت، قائنات، آذرشهر، آستانه اشرفیه، ملکان — هم‌پوشانی و جفت‌های سنگین تا ۸۸ شینگل (فیروزآباد↔اسفراین).

# انتشار نسخهٔ مرتب‌شدهٔ چهار شهرستان `w25` + قاعدهٔ سه‌دقیقه‌ای انتظار CI (۲۰۲۶-۱۲-۰۸)

- **انتشار انجام شد (اجرای `47988696385`, ۸۷ ثانیه):** کار `20261208-w25-batch-a-tidy.json` هر چهار صفحه را با پشتیبان‌های `7656`–`7662` به‌روز کرد (`aqqala `487`, `naqadeh `139`, `gachsaran `432`, `kalaleh `446`)؛ `cache-purge` چهار شناسه و `probe` **۴/۴ `200`** با `index, follow`, `h1=1`, `og:image=200`. نتیجه: `tools/wp-agent/results/20261208-w25-batch-a-tidy.json`.
- **دستور مالک (۱۴۰۵/۰۹/۱۷): «هر وقت بیشتر از سه دقیقه منتظر run موندی، مشکل رو پیدا و برطرف کن».** ابزار تازه `tools/wp-agent/wait_run.py` (سقف ۱۵۰ثانیه، چاپ گامِ در حال اجرا، کد خروج `2` = بودجه تمام شد) جای `gh run watch` را گرفت؛ قاعده در `AGENTS.md` §انتظار برای CI، §۱۸ رانبوک و `[BUG-20261208-01]` ثبت شد و تستش در `Build gates` است.
- **باگ دوم همان نشست (`BUG-20261208-02`):** نام گام بدون گیومه در `build-gates.yml` کل گردش‌کار را نامعتبر کرد (run با صفر job)؛ گیومه شد و گارد `check_workflows_yaml.py` در `protect.yml` + تستش در Build gates اضافه شد تا گیت هرگز خرابی خودش را پنهان نکند.
- **باگ سوم (`BUG-20261208-03`):** گام رندر قرارداد ۴۸۰ صفحه را سریال رندر می‌کرد (۲m۴۲s)؛ با `--jobs 4` موازی شد و تستش اضافه شد.
- **ادغام:** PR #394 → `main`=`79a843b`؛ `Build gates` روی مرج **success** (lint job ≈2m39s، build county pages 23s). هر سه باگ در `[BUG-20261208-01/02/03]`.
- **درس ریشه‌ای:** خودِ run سالم بود (۸۷ ثانیه)؛ `gh run watch` در نشست غیرتعاملی بی‌خروجی معلق ماند. پس «انتظار طولانی» نشانهٔ ابزار یا گام است، نه کندی معمول.

# پاس مرتب‌سازی دستهٔ الف موج ۲۵ — آق‌قلا، نقده، گچساران، کلاله (۲۰۲۶-۱۲-۰۸) — ۲۹۹/۴۸۳ زنده

- **وضعیت آغازین:** چهار شهرستان دستهٔ الف پیش‌تر در همان روز (اجرای `20261207-w25-batch-a-publish`, `02:21` UTC) روی سایت زنده منتشر شده بودند؛ `probe` ۴/۴ `200` + `index, follow`. پس «انتشار» انجام شده بود و کارِ مانده، **مرتب‌سازی متن و منابع** بود.
- **سه ایراد متن زنده که فیلتر رباتیک نمی‌گیرد:** (۱) پاراگراف روش‌نگارش در `intro` (نقده، گچساران، کلاله)، (۲) افشای شکاف پژوهشی («… را جست‌وجو کنید»، «به دست نیامد»، «در منابع بررسی‌شده نیامده است»)، (۳) خطای واقعی مطابق بریف مالک: مراوه‌تپه به‌عنوان بخش کلاله، مرکز گچساران = «شهر گچساران» به‌جای **دوگنبدان**.
- **اصلاح‌ها:** تقسیمات کلاله به **مرکزی و پیشکمر** و مراوه‌تپه همسایهٔ مستقل در همهٔ بخش‌ها؛ `history` گچساران از مشخصات هتل به پیشینهٔ ایل/چهارطاقی خیرآباد/شکل‌گیری با نفت؛ `history` کلاله بازچینی‌شده (خالدنبی، ابریشم‌بافی، سپس بیمارستان به‌عنوان تحول معاصر)؛ عنوان منبع دوراچی از نام سایت پاک؛ `sa_seo_description` هر چهار صفحه به ۱۴۰–۱۵۵ نویسه.
- **گیت‌ها:** `selected_template_filter` **۴/۴ PASS** · `check_template` **۴/۴ سازگار** (ویکی‌پدیا ۰) · `fa_lint` ۰ ایراد · `prose_guard` ۴/۴ `ok` · `wave_overlap w25`: هیچ جفتی **میان این چهار** بالای ۴ نیست.
- **انتشار:** `tools/wp-agent/jobs/20261208-w25-batch-a-tidy.json` (`ping` + ۴ `update` + `cache-purge` + `probe`).
- **قدم بعد:** شش شهرستان دیگر `w25` (بناب، کبودرآهنگ، دماوند، سراب، بوئین‌زهرا، فیروزآباد، اسفراین، سردشت، قائنات، رامهرمز، مسجدسلیمان، ملکان، آذرشهر، آستانه اشرفیه، دشت آزادگان، رودبار جنوب) پس از رفع هم‌پوشانی؛ بدترین جفت‌های فعلی: `kalaleh↔qayenat 37`, `firuzabad↔esfarayen 88`, `bonab↔malekan 62`.

# انتشار زندهٔ موج بیست‌وچهارم `w24` — ۲۹۵/۴۸۳ زنده (۲۰۲۶-۱۲-۰۶)

- **PR #382 ادغام** (`0eeafb6`)، `Build gates` روی `main` (`47666320589`) سبز، اجرای `47667260244` کار `20261206-w24-publish.json`: ۲۰/۲۰ `status: publish` (تنکابن `531` … شبستر `113`)، پشتیبان‌ها `7440`–`7478`، `cache-purge` ۲۰ شناسه، `probe` **۲۰/۲۰ `200`**.
- **تأیید جداگانه:** PR #383 (`eaa24ed`) کار `20261206-w24-verify.json` را آورد و اجرای `47668883516` دوباره **۲۰/۲۰ `200`** با `index, follow` و `h1=1` گرفت.
- **کیفیت متن:** `wave_overlap.py w24` از **۸۸ جفت بالای ۴** به **۰** رسید. سه لایه: `w24_unique.py` (۱۰۵ خط کلیددار `(slug, section, index)`)، بازنویسی متن‌های پنهان از سنجه (`modern`, `meta.sa_faq`, `meta.sa_cty_*`)، و صیقل جمله‌های کوتاه + چهار الگوی چرخشی جملهٔ جمعیت در `intro[1]`.
- **دو دام عملیاتی:** ورودی `job` در `wp-agent.yml` مسیر کامل می‌خواهد (`tools/wp-agent/jobs/<name>.json`)؛ و «Verify build gates» تا سبز شدن `build-gates.yml` روی SHA **مرج** انتشار را رد می‌کند.
- **شمار زنده:** **۲۹۵ از ۴۸۳** (`w01`–`w24`)؛ مانده **۱۸۸**؛ موج بعدی `w25` (ردیف‌های ۲۹۶–۳۱۵).

# انتشار زندهٔ موج بیست‌وسوم `w23` — ۲۷۵/۴۸۳ زنده (۲۰۲۶-۱۲-۰۶)

- **PR #376 ادغام** (`3bde7df`) پس از سبزشدن سه گیت؛ `Build gates` روی `main` (`47654115168`) سبز شد و کار `tools/wp-agent/jobs/20261206-w23-publish.json` در اجرای `47654628523` با موفقیت اجرا شد: ۲۰/۲۰ `status: publish`، پشتیبان‌های `7400`–`7438`.
- **گام‌های ۲۲ و ۲۳ جا افتاده بود:** پروندهٔ `w23` هنگام ساخت `cache-purge` و `probe` نداشت (قالب `w22` بود ولی دو گام آخر کپی نشده بود). PR #377 آن‌ها را افزود، اما اجرای دوباره با `Result already exists; do not rerun the job` رد شد — **نام کار باید یکتا باشد**. PR #378 کار جداگانهٔ `20261206-w23-verify.json` را ساخت و در اجرای `47657136883` اجرا شد: `cache-purge` ۲۰ شناسه + `probe` زنده **۲۰/۲۰ `200`** با `index, follow` و `h1=1`.
- **ریلیز:** `county-wave-release.yml -f wave=w23` (اجرای `47657323753`) تگ `county-wave-w23` را با **۲۲ دارایی** (۲۰ ZIP + `REPORT.md` + `manifest.json`) منتشر کرد.
- **شمار زنده:** **۲۷۵ از ۴۸۳** (`w01`–`w23`)؛ مانده **۲۰۸**؛ موج بعدی `w24`.

# موج بیست‌وسوم `w23` ساخته و ۲۰/۲۰ سبز — ۲۷۵/۴۸۳ (۲۰۲۶-۱۲-۰۶)

- **بستهٔ `w23` (ردیف‌های ۲۵۶–۲۷۵: `rask` تا `siahkal`) کامل و آفلاین سبز، منتشر نشده.** ۲۰ داده در `tools/wp-agent/replace_src/data/`, ۲۰ بستهٔ `outbox/20261117-replace-<slug>/`, پروندهٔ انتشار `tools/wp-agent/jobs/20261206-w23-publish.json`.
- **تکرار ۸واژه‌ای بین دو صفحه: از ۶۱۸ جمله در ۲۱۱ خوشه به صفر رسید؛ هیچ جفتی بالای ۴ نیست؛ جملهٔ دقیقاً تکراری بین صفحه‌ها صفر.** چهار پاس `w23u_a/b/c/d.py` روی هستهٔ `w23_uniq.py` + یکتاسازی `people_list/economy_list/stay_list/food_list`.
- **درس تازه (در RUNBOOK بخش ۱۷):** شینگل روی متن پاراگراف حساب می‌شود نه جمله؛ یک جمله را عوض کردن، شینگل‌های مرزی جملهٔ قبل/بعد را پاک نمی‌کند. پاراگراف را کامل بازنویسی کن. ابزار `replace_src/wave_overlap.py w23` همین سنجه را محلی اجرا می‌کند (CI هیچ‌وقت `--corpus` ندارد).
- **نگهبان‌ها:** `selected_template_filter.py` ۲۰/۲۰ PASS · `check_template.py` ۲۰/۲۰ · `fa_lint.py` ۲۰ فایل/۰ ایراد · `prose_guard` ۲۰/۲۰. واژه‌ها `1391`–`1778`.
- **قدم بعد:** PR → `Build gates` → `gh workflow run wp-agent.yml -f job=tools/wp-agent/jobs/20261206-w23-publish.json` → `county-wave-release.yml -f wave=w23`.

---

# انتشار زندهٔ موج بیست‌ودوم `w22` — ۲۵۵/۴۸۳ زنده (۲۰۲۶-۱۲-۰۶، اجرای `47647364300`)

- **PR #375 ادغام شد** (`add3097`) پس از سبزن‌شدن هر سه گیت CI (`Persian lint + county template + photo rules`، `Build county pages`، `check-protected-files`). سپس `Build gates` روی `main` برای همان commit سبز شد و کار `tools/wp-agent/jobs/20261206-w22-publish.json` در اجرای `47647364300` (مسیر A) با موفقیت اجرا شد.
- **نتیجه (`tools/wp-agent/results/20261206-w22-publish.json`):** ۲۰/۲۰ شهرستان `khorrambid` `344`, `bavanat` `345`, `mehdishahr` `300`, `farashband` `346`, `mirjaveh` `321`, `savadkuh` `543`, `taft` `1942`, `gologah` `544`, `bahmai` `434`, `saman` `231`, `firuzkuh` `217`, `boshruyeh` `248`, `savadkuh-shomali` `545`, `kelardasht` `546`, `landeh` `436`, `basht` `437`, `nir` `151`, `simorgh` `547`, `sarein` `142`, `abumusa` `641` با `status: publish`، پشتیبان‌های `7360`–`7398`، پاک‌سازی کش ۲۰ شناسه و `probe` زنده ۲۰/۲۰ `200` با `index, follow`.
- **شمار زنده:** **۲۵۵ از ۴۸۳** (`w01`–`w22`؛ مانده `228`، موج بعدی `w23`).

# وضعیت فوری — ۲۰۲۶-۱۲-۰۶ (نشست سوم) — موج بیست‌ودوم `w22` ساخته و ۲۰/۲۰ سبز؛ بازنویسی ضدتکرار کامل شد (۲۳۵/۴۸۳ زنده؛ ۲۰ شهرستان آمادهٔ انتشار)

- **بستهٔ موج `w22` (۲۰ شهرستان، ردیف‌های ۲۳۶–۲۵۵ از ۴۸۳) ساخته و از همهٔ نگهبان‌ها عبور کرد (۲۰/۲۰ PASS):** خرم‌بید (`khorrambid`, `344`)، بوانات (`bavanat`, `345`)، مهدی‌شهر (`mehdishahr`, `300`)، فراشبند (`farashband`, `346`)، میرجاوه (`mirjaveh`, `321`)، سوادکوه (`savadkuh`, `543`)، تفت (`taft`, `1942`)، گلوگاه (`gologah`, `544`)، بهمئی (`bahmai`, `434`)، سامان (`saman`, `231`)، فیروزکوه (`firuzkuh`, `217`)، بشرویه (`boshruyeh`, `248`)، سوادکوه شمالی (`savadkuh-shomali`, `545`)، کلاردشت (`kelardasht`, `546`)، لنده (`landeh`, `436`)، باشت (`basht`, `437`)، نیر (`nir`, `151`)، سیمرغ (`simorgh`, `547`)، سرعین (`sarein`, `142`)، ابوموسی (`abumusa`, `641`).
- **بازنویسی ضدتکرار:** هم‌پوشانی ۸واژه‌ای جفت‌به‌جفت از `207` (بهمئی/لنده) به حداکثر `6` رسید — کمتر از سقف عملی موج منتشرشدهٔ `w21` (`4` در بدترین جفت، بیشتر جفت‌ها صفر). حدود ۷۰ بند مشترک (اقلیم، تاریخ، موسیقی، کوچ، آبگرم، سفره، اقامت، فهرست غذا، جمعیت) اختصاصی شد. هیچ شناسهٔ تکراری بند در `data/*.json` نمانده است.
- **نگهبان‌ها:** `check_template.py` = **۲۰/۲۰ conform** (صفر منبع ویکی‌پدیا) · `fa_lint.py` = **۶۰ فایل، ۰ ایراد** · `prose_guard.py` = **۲۰/۲۰ `ok=True`** · `selected_template_filter.py` = **۲۰/۲۰ PASS**. واژه‌ها `1431`–`1690`.
- **آمادهٔ انتشار:** `tools/wp-agent/jobs/20261206-w22-publish.json` (`ping` + `20 update` + `cache-purge` + `probe`؛ `rollback_on_fail: true`, `retry_attempts: 5`). انتشار فقط پس از ادغام PR در `main`، سبزشدن `Build gates` و اجرای دستی `wp-agent.yml` از `main`.
- **درسی که باید بماند:** حذف خودکار بندهای تکراری باید به لیست‌های بخش‌ها محدود شود؛ اجرای بی‌قید آن روی کل فایل، خطوط `sources` را حذف می‌کند و `src()` را می‌شکند (این‌بار از `data/<slug>.json` ترمیم شد).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۴ — انتشار زندهٔ موج ۲۰عددی `w20` + ریلیز `county-wave-w20` (۲۱۵/۴۸۳ سبز؛ ۲۶۸ مانده)

- **انتشار زندهٔ موج `w20` تکمیل شد (۲۰/۲۰ سبز با مسیر A):** کار `tools/wp-agent/jobs/20261204-w20-publish.json` پس از PR #368 (`7637dcd`) و سبز شدن `Build gates` روی `main` (`47417869926`)، در اجرای `47418937325` (`wp-agent.yml`, `2m07s`, کمیت `cad54d1`) اجرا شد و هر ۲۰ شهرستان را با پشتیبان‌های `7275`–`7313` و `cache-purge` منتشر کرد:
  - `abhar` (`83`), `delfan` (`518`), `nik-shahr` (`311`), `nowshahr` (`532`), `aligudarz` (`519`), `babolsar` (`533`), `rudan` (`643`), `borujen` (`232`), `nur` (`534`), `neka` (`535`), `bahar` (`1927`), `mamasani` (`331`), `chalus` (`536`), `neyriz` (`332`), `khomeyn` (`568`), `kamyaran` (`403`), `meybod` (`1937`), `azadshahr` (`444`), `farsan` (`234`), `rudbar` (`461` شامل پیوند به `/attraction/damash-rudbar/` و `/attraction/vistan-lake-rudbar/`).
  - `probe` زنده روی هر ۲۰ نشانی وضعیت `200`, `index, follow`, `h1=1`, `FAQPage`, `og:image=200` و صفر منبع ویکی‌پدیا تأیید شد؛ ریلیز گیت‌هاب `county-wave-w20` نیز در اجرای `47418941022` با ۲۰ فایل ZIP + `REPORT.md` + `manifest.json` منتشر گردید.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01`–`w20` روی سایت زنده منتشر شدند (**۲۱۵ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۲۶۸** مانده؛ موج بعدی در صف ۲۰عددی: `w21` از `abyek` تا `parsian`).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۴ — بازچینی صف فاز ۲ به موج‌های بیست‌عددی (`w20`–`w34`؛ پایان `Discovered` در ۵ موج اول)

- **دستور مالک (۲۰۲۶-۱۲-۰۴):** موج‌های پیشِ رو به **۲۰ مقاله در هر موج** تغییر کردند و موارد `Discovered – currently not indexed` در **۵ موج اول** (`w20`–`w24`) جمع شدند:
  - **تاریخچهٔ تحویل‌شده (`w01`–`w19`):** **۱۹۵ از ۴۸۳** (`w01`–`w18` ده‌تایی = `۱۸۰` + `w19` پانزده‌تایی با ۵ شهر `noindex-13`: `mian-jolgeh`, `golbahar`, `haftkel`, `dargazin`, `margoun`).
  - **موج‌های ۲۰عددی پیشِ رو (`w20`–`w34` — ۲۸۸ مانده):** `w20`–`w23` (`۸۰` شهر) کل **۷۱ شهرستان باقی‌ماندهٔ GSC `Discovered`** (`۱۹` تا قبلاً در `w01`–`w19` انجام شده بود) + **۹ شهرستان باقی‌ماندهٔ `second-100`** را کامل می‌بندند؛ `w24` (`۲۰` شهر) ۲۰ شهر پرجمعیت بعدی (`tonekabon` تا `shabestar`) را می‌آورد؛ و `w25`–`w34` بقیه را (`w33` بیست‌تایی و `w34` هشت‌تایی) تکمیل می‌کنند.
  - **ابزار و مستندات همگام‌شده:** `tools/wp-agent/data/county-waves.json` (`sa-county-waves/1.2`, `wave_size: 20`)، `tools/wp-agent/county_waves.py`، `tools/wp-agent/wave_report.py`، `.github/workflows/county-wave-release.yml` و `docs/live-site/county-rewrite-waves.md`.

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۴ — قالب `2.43.1` و استقلال `/city/bushehr/` (`201`) + پیوند دوطرفه با `bushehr-county` (`211`)

- **بوشهر (`ID=201`) طبق تصمیم `#30` مستقل و زنده شد (`200`, `index, follow`):** در نسخهٔ `2.43.1` قالب فرزند (`data/redirects.php` + `tests/test-seo-cleanup-v240.php`) ریدایرکت ۳۰۱ `/city/bushehr/ → /city/bushehr-county/` که در `v2.40.0` افزوده شده بود برداشته شد و در `bushehr-county` (`ID=211`) نیز پیوند متقابل به `/city/bushehr/` افزوده شد. پس از PR #365 (`c53a4fd`)، `release-child-theme` (`47345513525`) و `Build gates` (`47345513553`), اجرای `wp-agent.yml` شمارهٔ `47346347032` (`tools/wp-agent/jobs/20261204-theme-2.43.1-bushehr.json`, نتیجه در `tools/wp-agent/results/20261204-theme-2.43.1-bushehr.json`, کمیت `fddf6db`) قالب را به `2.43.1` ارتقا داد، `bushehr-county` (`211`, پشتیبان `7269`) را به‌روز و کل کش را پاک کرد:
  - `/city/bushehr/`: وضعیت `200`, `index, follow`, `canonical = https://sarzaminaryan.ir/city/bushehr/`, `h1 = 1`.
  - `/city/bushehr-county/`: وضعیت `200`, `index, follow`, `canonical = https://sarzaminaryan.ir/city/bushehr-county/`, `h1 = 1`.
  - `index-gate` زنده (`theme: 2.43.1`): **`count: 0`**, `by_reason: {}` (صفر صفحهٔ `noindex` در کل سایت زنده؛ ۱۹۵ از ۴۸۳ صف موجی تکمیل‌شده، ۲۸۸ مانده).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۴ — فاز ۱ پاک‌سازی ۱۳ صفحه `noindex` تکمیل شد (`noindex = 0` در سایت زنده؛ ۱۹۵/۴۸۳ مسیر A)

- **انتشار زندهٔ هر ۱۳ صفحه `no_places` تکمیل شد (۱۳/۱۳ `update` سبز؛ `noindex = 0`):** کار `tools/wp-agent/jobs/20261204-noindex-13-publish.json` پس از PR #362 (`c21b349` / ادغام `2dade6b`) و سبز شدن `Build gates` روی `main` (`47338201407`)، در اجرای `47339037591` (`wp-agent.yml`, کمیت `b6a92cf`) اجرا شد و هر ۱۳ صفحه را با موفقیت به‌روز کرد:
  - **۷ شهرستان پایانی `w19` (۱۸۴–۱۹۰):** میرآباد (`140`, پشتیبان `7243`)، چهاربرج (`133`, `7245`)، اصلاندوز (`149`, `7247`)، انگوت (`152`, `7249`)، چهارباغ (`186`, `7251`)، عشق‌آباد (`251`, `7253`)، صالح‌آباد (`1313`, `7255`).
  - **۵ شهرستان نخست `w20` (۱۹۱–۱۹۵):** میان‌جلگه (`1317`, `7257`)، گلبهار (`1321`, `7259`)، هفتکل (`293`, `7261`)، درگزین (`1298`, `7263`)، مارگون (`485`, `7265`).
  - **بوشهر (`201`, پشتیبان `7267`):** محتوای v3، مختصات و ۳ جاذبه (`sa_cty_poi_*`) ثبت شد؛ در `probe` به‌دلیل ریدایرکت ۳۰۱ موجود در `wp-content/themes/sarzaminaryan-child/data/redirects.php` (نسخهٔ `v2.40.0`: `/city/bushehr/` → `/city/bushehr-county/`) با کد `301` متوقف شد.
- **تأیید زنده با `20261204-noindex-13-verify.json` (اجرای `47341623751`, `1m12s`, PR #363 `2d66b66` → کمیت `6918567`):**
  - `probe` زنده روی هر ۱۲ شهرستان + `/city/bushehr-county/`: **۱۳/۱۳ وضعیت `200`**, `index, follow`, `h1=1`, `og:image=200`.
  - **`index-gate` روی کل ۴۸۴ شهر زنده:** `count: 0`, `by_reason: {}`, `rows: []` — شمار صفحه‌های `noindex` شهرستان در سایت زنده به **صفر** رسید.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01`–`w19` کامل + ۵ شهرستان اول `w20` روی سایت زنده منتشر شدند (**۱۹۵ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۲۸۸** مانده؛ ادامهٔ صف فاز ۲: ۵ شهرستان باقی‌مانده از `w20` + موج `w21` و شهرستان‌های `Discovered – currently not indexed`).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۴ — انتشار زندهٔ موج‌های `w17`–`w18` و بخش اول `w19` تکمیل شد (۱۸۳/۴۸۳ مسیر A؛ شماره‌های ۱۶۱–۱۸۳)

- **انتشار زندهٔ موج‌های `w17`–`w18` و ۳ شهرستان اول `w19` تکمیل شد (۲۳/۲۳ سبز):** کار `tools/wp-agent/jobs/20261204-w17-w19-publish.json` پس از PR #360 (`fef0dba`) و سبز شدن `Build gates` (`event == push`) روی `main` (`47268116667`)، در اجرای `47268765724` (`wp-agent.yml`, `2m13s`, کمیت `21ad76f`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261204-w17-w19-publish.json` ثبت شد:
  - **`w17`:** خنداب (`571`, `7197`)، درمیان (`246`, `7199`)، ورزقان (`117`, `7201`)، خلیل‌آباد (`1304`, `7203`)، نهبندان (`244`, `7205`)، مه‌ولات (`1316`, `7207`)، فریدن (`170`, `7209`)، جغتای (`1302`, `7211`)، چایپاره (`132`, `7213`)، بندر گز (`452`, `7215`).
  - **`w18`:** چالدران (`125`, `7217`)، سروآباد (`400`, `7219`)، دره‌شهر (`194`, `7221`)، پلدشت (`130`, `7223`)، اشتهارد (`187`, `7225`)، فیروزه (`1315`, `7227`)، کلات (`1319`, `7229`)، ثلاث باباجانی (`483`, `7231`)، دیلم (`210`, `7233`)، مهران (`190`, `7235`).
  - **`w19` (۱۸۱–۱۸۳):** فراهان (`574`, `7237`)، ترکمانچای (`1299`, `7239`)، هوراند (`120`, `7241`).
  - `cache-purge` و `probe` زنده ۲۳/۲۳ وضعیت `200`، `index, follow`، یک `H1`، `map_iframe` با مختصات، `og:image` سالم (`200`) و `selected_template_filter.py` = ۲۳/۲۳ پاس (`dup_wave_dest=0`).
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01`–`w18` و ۳ شهرستان اول `w19` روی سایت زنده منتشر شدند (**۱۸۳ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۳۰۰** مانده؛ ادامهٔ صف: ۷ شهرستان باقی‌مانده از `w19` شامل میرآباد، چهاربرج، اصلاندوز، انگوت، چهارباغ، عشق‌آباد و صالح‌آباد).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۴ — انتشار زندهٔ موج‌های `w14`–`w16` تکمیل شد (۱۶۰/۴۸۳ مسیر A؛ موج‌های ۳ تا ۵ از ۱۰۰ اولویت‌دار دوم)

- **انتشار زندهٔ موج‌های `w14`–`w16` تکمیل شد (۳۰/۳۰ سبز):** کار `tools/wp-agent/jobs/20261204-w14-w16-publish.json` پس از PR #358 (`ccd45d8`) و سبز شدن `Build gates` (`event == push`) روی `main` (`47259735528`)، در اجرای `47260331153` (`wp-agent.yml`, `2m28s`, کمیت `ef1c5cd`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261204-w14-w16-publish.json` ثبت شد:
  - **`w14`:** علی‌آباد کتول (`1872`, `7137`)، صومعه‌سرا (`1832`, `7139`)، برخوار (`166`, `7141`)، شازند (`567`, `7143`)، تایباد (`1263`, `7145`)، کنگان (`205`, `7147`)، رزن (`1928`, `7149`)، کارون (`289`, `7151`)، سملقان (`76`, `7153`)، فریمان (`1314`, `7155`).
  - **`w15`:** اردکان (`1938`, `7157`)، سرخس (`1311`, `7159`)، ماکو (`126`, `7161`)، گناباد (`70`, `7163`)، پیشوا (`223`, `7165`)، بستک (`645`, `7167`)، ترکمن (`1877`, `7169`)، قلعه‌گنج (`500`, `7171`)، بردسکن (`1260`, `7173`)، اشنویه (`127`, `7175`).
  - **`w16`:** رضوانشهر (`464`, `7177`)، بینالود (`1322`, `7179`)، حاجی‌آباد (`1892`, `7181`)، هریس (`118`, `7183`)، زاوه (`1310`, `7185`)، رشتخوار (`1309`, `7187`)، راز و جرگلان (`77`, `7189`)، هشترود (`119`, `7191`)، گیلانغرب (`484`, `7193`)، باخرز (`1254`, `7195`).
  - `cache-purge` و `probe` زنده ۳۰/۳۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات، `og:image` سالم (`200`) و `selected_template_filter.py` = ۳۰/۳۰ پاس برای `w14`–`w16`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01`–`w16` روی سایت زنده منتشر شدند (**۱۶۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۳۲۳** مانده؛ موج بعدی: `w17` شامل خنداب، درمیان، ورزقان، خلیل‌آباد، نهبندان، مه‌ولات، فریدن، جغتای، چایپاره و بندر گز).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۴ — انتشار زندهٔ موج `w13` تکمیل شد (۱۳۰/۴۸۳ مسیر A؛ موج ۲ از ۱۰۰ اولویت‌دار دوم)

- **انتشار زندهٔ موج `w13` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261204-w13-publish.json` پس از PR #356 (`be33d84`) و سبز شدن `Build gates` (`event == push`) روی `main` (`47245969510`)، در اجرای `47246685899` (`wp-agent.yml`, `1m38s`, کمیت `8a3633c`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261204-w13-publish.json` ثبت شد:
  - نرماشیر (`505`, پشتیبان `7117`)، راور (`506`, `7119`)، اردستان (`171`, `7121`)، ارزوئیه (`507`, `7123`)، رابر (`509`, `7125`)، شهربابک (`495`, `7127`)، بافت (`497`, `7129`)، کنگاور (`425`, `7131`)، چناران (`1318`, `7133`) و نظرآباد (`185`, `7135`)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات، `og:image` سالم (`county-<slug>.webp`) و همپوشانی ۸واژه‌ای `<p>` = `0` برای `w13` در کل ۱۳۰ صفحهٔ `w01`–`w13`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01`–`w13` روی سایت زنده منتشر شدند (**۱۳۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۳۵۳** مانده؛ موج بعدی: `w14` شامل علی‌آباد کتول، صومعه‌سرا، برخوار، شازند، تایباد، کنگان، رزن، کارون، سملقان و فریمان).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۴ — انتشار زندهٔ موج `w12` تکمیل شد (۱۲۰/۴۸۳ مسیر A؛ موج ۱ از ۱۰۰ اولویت‌دار دوم)

- **برنامهٔ ۱۰۰ شهرستان دوم (`w12`–`w21`):** بر پایهٔ ممیزی زنده و سرچ‌کنسول (`docs/live-site/second-100-priority-waves.md` و `tools/wp-agent/data/county-waves.json`)، موج‌های `w12`–`w21` به ۱۰۰ شهرستان اولویت‌دار (`۸۵` `noindex`/کم‌واژه/`no_places`/دروازه + `۱۵` مرزی `۷۰۵–۷۴۹` واژه) بازچینی شدند.
- **انتشار زندهٔ موج `w12` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w12-publish.json` پس از PR #354 (`1014353`) و سبز شدن `Build gates` (`event == push`) روی `main` (`47237561255`)، در اجرای `47238936846` (`wp-agent.yml`, کمیت `60bcc2d`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261203-w12-publish.json` ثبت شد:
  - مانه (`74`, پشتیبان `7097`)، انار (`508`, `7099`)، بوئین و میاندشت (`178`, `7101`)، هرند (`180`, `7103`)، کهگیلویه (`431`, `7105`)، گلپایگان (`168`, `7107`)، عنبرآباد (`498`, `7109`)، بردسیر (`499`, `7111`)، تیران و کرون (`169`, `7113`) و منوجان (`502`, `7115`)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات، `og:image` سالم (`200`, `image/webp`) و همپوشانی ۸واژه‌ای `<p>` = `0` برای `w12` در کل ۱۲۰ صفحهٔ `w01`–`w12`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01`–`w12` روی سایت زنده منتشر شدند (**۱۲۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۳۶۳** مانده؛ موج بعدی: `w13` شامل نرماشیر، راور، اردستان، ارزوئیه، رابر، شهربابک، بافت، کنگاور، چناران و نظرآباد).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج `w11` تکمیل شد (۱۱۰/۴۸۳ مسیر A)

- **انتشار زندهٔ موج `w11` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w11-publish.json` پس از PR #346 (`dfe492c`) و سبز شدن `Build gates` (`event == push`) روی `main` (`47175228619`), در اجرای `47176275938` (`wp-agent.yml`, `1m30s`, کمیت `3e2b781`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261203-w11-publish.json` ثبت شد:
  - قوچان (`68`, پشتیبان `7076`)، خاش (`309`, `7078`)، تاکستان (`353`, `7080`)، اندیمشک (`274`, `7082`، پیوند به آبشار شوی `2377`)، خرمشهر (`281`, `7084`)، پردیس (`222`, `7086`)، بهشهر (`530`, `7088`)، کاشمر (`69`, `7090`)، لاهیجان (`455`, `7092`، ۳ جاذبهٔ زنده) و کوهدشت (`517`, `7094`)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات، `og:image` سالم (`200`, `image/webp`) و همپوشانی ۸واژه‌ای `<p>` = `0` برای `w11` در کل ۱۱۰ صفحهٔ `w01`–`w11`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01`–`w11` روی سایت زنده منتشر شدند (**۱۱۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۳۷۳** مانده؛ موج بعدی: `w12` شامل تنکابن، زابل، خدابنده، شهرضا، بندر لنگه، بانه، اسکو، چناران، اهر و نظرآباد).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج `w10` تکمیل شد (۱۰۰/۴۸۳ مسیر A)

- **انتشار زندهٔ موج `w10` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w10-publish.json` پس از PR #344 (`a9f0341`) و سبز شدن `Build gates` (`event == push`) روی `main` (`47154751834`), در اجرای `47155454081` (`wp-agent.yml`, کمیت `764aacb`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261203-w10-publish.json` ثبت شد:
  - سلماس (`135`, پشتیبان `7056`)، مریوان (`404`, `7058`)، شوشتر (`288`, `7060`)، سراوان (`307`, `7062`)، سرباز (`308`, `7064`)، میانه (`116`, `7066`)، بهبهان (`279`, `7068`)، نهاوند (`1925`, `7070`)، پارس‌آباد (`144`, `7072`) و دورود (`516`, `7074`، ۷ جاذبهٔ زنده و نیازمند تصویر شاخص سفارشی)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات، `og:image` سالم (`200`) و همپوشانی ۸واژه‌ای `<p>` = `0` برای `w10` در کل ۱۰۰ صفحهٔ `w01`–`w10`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01`–`w10` روی سایت زنده منتشر شدند (**۱۰۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۳۸۳** مانده؛ موج بعدی: `w11` شامل قوچان، خاش، تاکستان، اندیمشک، خرمشهر، پردیس، بهشهر، کاشمر، لاهیجان و کوهدشت).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج `w09` تکمیل شد (۹۰/۴۸۳ مسیر A)

- **انتشار زندهٔ موج `w09` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w09-publish.json` پس از PR #342 (`3d0b50a`) و سبز شدن `Build gates` (`event == push`) روی `main` (`47146882675`), در اجرای `47147927600` (`wp-agent.yml`, `1m26s`, کمیت `36add60`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261203-w09-publish.json` ثبت شد:
  - سقز (`401`, پشتیبان `7036`)، تربت حیدریه (`66`, `7038`)، شاهرود (`297`, `7040`)، لارستان (`327`, `7042`)، لردگان (`233`, `7044`)، شوش (`287`, `7046`)، فسا (`328`, `7048`)، داراب (`329`, `7050`)، تالش (`454`, `7052`) و ایذه (`275`, `7054`)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، دو `map_iframe` با مختصات، `og:image` سالم (`200`, `image/webp`) و همپوشانی ۸واژه‌ای `<p>` = `0` برای `w09` در کل ۹۰ صفحهٔ `w01`–`w09`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01`–`w09` روی سایت زنده منتشر شدند (**۹۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۳۹۳** مانده؛ موج بعدی: `w10` شامل سلماس، مریوان، شوشتر، سراوان، سرباز، میانه، بهبهان، نهاوند، پارس‌آباد و دورود).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج `w08` تکمیل شد (۸۰/۴۸۳ مسیر A)

- **انتشار زندهٔ موج `w08` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w08-publish.json` پس از PR #340 (`5f08b85`) و سبز شدن `Build gates` (`event == push`) روی `main` (`47133497222`), در اجرای `47134589589` (`wp-agent.yml`, `1m31s`, کمیت `3c8b78b`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261203-w08-publish.json` ثبت شد:
  - ایرانشهر (`306`, پشتیبان `7016`)، دشتستان (`212`, `7018`)، بوکان (`129`, `7020`)، فلاورجان (`162`, `7022`)، مرند (`102`, `7024`)، البرز قزوین (`354`, `7026`)، مهاباد (`123`, `7028`)، شاهین‌شهر و میمه (`163`, `7030`)، جهرم (`326`, `7032`) و بم (`493`, `7034`)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات، `og:image` سالم (`200`, `image/webp`) و همپوشانی ۸واژه‌ای `<p>` = `0` برای `w08` در کل ۸۰ صفحهٔ `w01`–`w08`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01` + `w02` + `w03` + `w04` + `w05` + `w06` + `w07` + `w08` روی سایت زنده منتشر شدند (**۸۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۴۰۳** مانده؛ موج بعدی: `w09` شامل سقز، تربت حیدریه، شاهرود، لارستان، لردگان، شوش، فسا، داراب، تالش و ایذه).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج `w07` تکمیل شد (۷۰/۴۸۳ مسیر A)

- **انتشار زندهٔ موج `w07` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w07-publish.json` پس از PR #338 (`baecb44`) و سبز شدن `Build gates` (`event == push`) روی `main` (`47116437357`), در اجرای `47117269819` (`wp-agent.yml`, `1m51s`, کمیت `9ff1d28`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261203-w07-publish.json` ثبت شد:
  - چابهار (`305`, پشتیبان `6996`)، میاندوآب (`138`, `6998`)، فردیس (`183`, `7000`)، قرچک (`227`, `7002`)، تربت جام (`67`, `7004`، پیوند به آرامگاه شاه قاسم انوار `2707`)، کازرون (`325`, `7006`، پیوند به شهر ساسانی بیشاپور `3122`)، لنجان (`161`, `7008`)، مراغه (`101`, `7010`)، ساوجبلاغ (`184`, `7012`) و میناب (`639`, `7014`)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات، `og:image` سالم (`200`, `image/webp`) و همپوشانی ۸واژه‌ای `<p>` = `0` در ۷۰ صفحهٔ `w01`–`w07`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01` + `w02` + `w03` + `w04` + `w05` + `w06` + `w07` روی سایت زنده منتشر شدند (**۷۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۴۱۳** مانده؛ موج بعدی: `w08` شامل ایرانشهر، دشتستان، بوکان، فلاورجان، مرند، البرز قزوین، مهاباد، شاهین‌شهر و میمه، جهرم و بم).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج `w06` تکمیل شد (۶۰/۴۸۳ مسیر A)

- **انتشار زندهٔ موج `w06` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w06-publish.json` پس از PR #335 (`e937805`) و سبز شدن `Build gates` (`event == push`) روی `main` (`47095863583`), در اجرای `47096680674` (`wp-agent.yml`, `1m44s`, کمیت `65b648e`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261203-w06-publish.json` ثبت شد:
  - قائم‌شهر (`529`, پشتیبان `6976`)، جیرفت (`492`, `6978`)، سبزوار (`65`, `6980`)، بویراحمد (`430`, `6982`)، آبادان (`269`, `6984`)، بندر ماهشهر (`278`, `6986`)، رباط‌کریم (`224`, `6988`)، ملایر (`1924`, `6990`)، ورامین (`218`, `6992`، با پیوند به جاذبهٔ زندهٔ مسجد جامع ورامین `5516`)، ساوه (`566`, `6994`)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات، `og:image` سالم (`200`, `image/webp`) و همپوشانی ۸واژه‌ای `<p>` = `0` در ۶۰ صفحهٔ `w01`–`w06`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01` + `w02` + `w03` + `w04` + `w05` + `w06` روی سایت زنده منتشر شدند (**۶۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۴۲۳** مانده؛ موج بعدی: `w07` شامل چابهار، میاندوآب، فردیس، قرچک، تربت جام، کازرون، لنجان، مراغه، ساوجبلاغ و میناب).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج `w05` تکمیل شد (۵۰/۴۸۳ مسیر A)

- **انتشار زندهٔ موج `w05` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w05-publish.json` پس از PR #333 و سبز شدن `Build gates` (`event == push`) روی `main` (`47087821935`), در اجرای `47088583767` (`wp-agent.yml`, `1m27s`, کمیت `8919081`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261203-w05-publish.json` ثبت شد:
  - ری (`214`, پشتیبان `6956`)، گنبد کاووس (`440`, `6958`)، خوی (`122`, `6960`)، بروجرد (`515`, `6962`)، سیرجان (`490`, `6964`)، مرودشت (`324`, `6966`، با پیوند به دو جاذبهٔ زندهٔ تخت جمشید و نقش رستم)، خمینی‌شهر (`159`, `6968`)، نجف‌آباد (`160`, `6970`)، قدس (`226`, `6972`)، رفسنجان (`491`, `6974`)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات، `og:image` سالم (`200`, `image/webp`) و همپوشانی ۸واژه‌ای `<p>` = `0` در ۵۰ صفحهٔ `w01`–`w05`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01` + `w02` + `w03` + `w04` + `w05` روی سایت زنده منتشر شدند (**۵۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۴۳۳** مانده؛ موج بعدی: `w06` شامل قائم‌شهر، جیرفت، سبزوار، بویراحمد، آبادان، ماهشهر، رباط‌کریم، ملایر، ورامین و ساوه).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج `w04` تکمیل شد (۴۰/۴۸۳ مسیر A)

- **انتشار زندهٔ موج `w04` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w04-publish.json` پس از PR #331 و سبز شدن `Build gates` (`event == push`) روی `main` (`47080107169` برای `1a28bed`)، در اجرای `47080663857` (`wp-agent.yml`, `1m43s`, `ad2d92d`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261203-w04-publish.json` ثبت شد:
  - شهریار (`225`, پشتیبان `6936`)، بهارستان تهران (`220`, `6938`)، نیشابور (`64`, `6940`)، دزفول (`282`, `6942`)، آمل (`528`, `6944`)، ملارد (`228`, `6946`)، کاشان (`154`, `6948`)، پاکدشت (`221`, `6950`)، کرمان (`489`, `6952`, مختصات اصلاح‌شده به مرکز شهر `30.2839, 57.0834`)، قزوین (`352`, `6954`)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe`، `og:image` سالم و همپوشانی ۸واژه‌ای = `0` در ۴۰ صفحهٔ `w01`–`w04`.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01` + `w02` + `w03` + `w04` روی سایت زنده منتشر شدند (**۴۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۴۴۳** مانده؛ موج بعدی: `w05` از گنبد کاووس تا رفسنجان + قائمشهر به‌جای `rey` منتشرشده در `w02`).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج `w03` تکمیل شد (۳۰/۴۸۳ مسیر A)

- **انتشار زندهٔ موج `w03` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w03-publish.json` پس از PR #329 و سبز شدن `Build gates` (`event == push`) روی `main` (`47071919936` برای `14b45d6`)، در اجرای `47072694706` (`wp-agent.yml`, `1m28s`) با موفقیت اجرا و نتیجه در `tools/wp-agent/results/20261203-w03-publish.json` ثبت شد:
  - خرم‌آباد (`514`, پشتیبان `6916`)، ساری (`526`, `6918`)، سنندج (`395`, `6920`)، گرگان (`439`, `6922`)، بجنورد (`71`, `6924`)، شهرکرد (`1899`, `6926`)، بوشهر (`211`, `6928`)، بیرجند (`241`, `6930`)، ایلام (`189`, `6932`)، سمنان (`296`, `6934`)؛ `cache-purge` و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و همپوشانی ۸واژه‌ای = `0` با ۲ موج پیشین (`w01`+`w02`).
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01` + `w02` + `w03` روی سایت زنده منتشر شدند (**۳۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۴۵۳** مانده؛ موج بعدی: `w04` شامل شهریار، بهارستان، نیشابور، دزفول، آمل، ملارد، کاشان، پاکدشت به‌علاوهٔ کرمان و قزوین از `w02` چون اسلامشهر و بابل در `w02` منتشر شده‌اند).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج‌های `w01` و `w02` تکمیل شد (۲۰/۲۰ مسیر A)

- **انتشار زندهٔ موج `w01` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w01-publish.json` پس از سبز شدن `Build gates` روی `main` (`47026981440`)، در اجرای `47027702894` با موفقیت اجرا و نتیجهٔ آن در `tools/wp-agent/results/20261203-w01-publish.json` ثبت شد:
  - تهران (`213`, پشتیبان `6896`), مشهد (`63`, `6898`), اصفهان (`3429`, `6900`), کرج (`182`, `6902`), شیراز (`323`, `6904`), تبریز (`100`, `6906`), اهواز (`271`, `6908`), قم (`358`, `6910`), کرمانشاه (`416`, `6912`), ارومیه (`121`, `6914`)؛ `cache-purge` برای ۱۰ شناسه و `probe` زنده (۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، نقشهٔ باز، بدون نیاز به بازآزمایی) سبز شد.
- **مجموع تحویل زنده تا این لحظه:** موج‌های `w01` و `w02` هر دو روی سایت زنده منتشر شدند (**۲۰ از ۴۸۳** شهرستان با «تمپلیت منتخب شهرستان»، **۴۶۳** مانده؛ موج بعدی: `w03` خرم‌آباد تا سمنان). با دستور مالک در همین نقطه متوقف شدیم تا گزارش کامل ارائه شود.

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — انتشار زندهٔ موج `w02` (۱۰/۱۰ مسیر A) و صفِ انتشار مستقیم `w01`

- **انتشار زندهٔ موج `w02` تکمیل شد (۱۰/۱۰ سبز):** کار `tools/wp-agent/jobs/20261203-w02-publish.json` (بدون `sync_ready_article`؛ چون `sync_ready_article: true` در اجرای قبلی `47024378804` با خطای ۴۰۴ `sa_agent_no_ready_article` روی پرونده‌های `ready-articles` قالب متوقف شد) در اجرای `47025938088` روی `main` با موفقیت اجرا و نتیجهٔ آن در `tools/wp-agent/results/20261203-w02-publish.json` ثبت شد:
  - رشت (`453`, پشتیبان `6876`), زاهدان (`304`, `6878`), همدان (`1923`, `6880`), یزد (`1936`, `6882`), اردبیل (`141`, `6884`), بندرعباس (`1885`, `6886`), اراک (`565`, `6888`), اسلامشهر (`219`, `6890`), بابل (`527`, `6892`), زنجان (`81`, `6894`)؛ `cache-purge` برای ۱۰ شناسه و `probe` زنده (۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، نقشهٔ باز، نسخهٔ قالب `2.39.0`) بدون خطا.
- **موج `w01` آمادهٔ انتشار مستقیم مسیر A:** به دستور مالک (پس از خطای دسترسی فایل‌سیستم پیشخوان وردپرس در درون‌ریزی ۱۰ ZIP موج `w01`)، پروندهٔ `tools/wp-agent/jobs/20261203-w01-publish.json` در PR #326 روی `main` ادغام شده است و پس از سبز شدن `Build gates` روی `HEAD` جدید `main` بلافاصله اجرا می‌شود.

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — سیاست دو-مسیره (۱۴۰۵/۰۹/۱۲) و آماده‌سازی کامل موج w02 برای انتشار مسیر A

- **درخواست مالک (دستور جامع ۱۴۰۰۵/۰۹/۱۲):** برقراری «سیاست انتشار دو-مسیره»: (۱) **مسیر A (پیش‌فرض):** انتشار مستقیم روی نامک دقیقِ موجود پس از عبور کامل از فیلترها و نگهبان‌ها، بدون نیاز به ZIP/WXR یا تأیید میانی؛ (۲) **مسیر B:** ساخت و تحویل ZIP/WXR صرفاً به درخواست صریح مالک؛ (۳) **بازآزمایی ۵ نوبته** (`5s → 10s → 20s → 40s`) با توقف گزارش‌شده در خطای نوبت پنجم؛ (۴) Merge PR #324 (`w01`) و اجرای پیوستهٔ موج `w02` (ده شهرستان رشت، زاهدان، همدان، یزد، اردبیل، بندرعباس، اراک، اسلامشهر، بابل، زنجان).
- **تحویل زیرساخت سیاست دو-مسیره و محافظ نامک/بازآزمایی:**
  - PR #324 در `main` ادغام (`672baf3`) و ریلیز `county-wave-w01` منتشر شد (۱۲ فایل).
  - سند سیاست فعال و بدون قفل `docs/live-site/publish-policy-2026-12-03.md` تدوین و جایگزین قفل قبلی شد؛ `.github/workflows/wp-agent.yml` روی پیش‌فرض `path-a-direct-publish` قرار گرفت؛ `tools/wp-agent/test_live_write_policy.py` (`TwoTrackPublishPolicyTest`) و `tools/wp-agent/wp_agent.py` (`--expected-slug` پیش/پس از POST + بازآزمایی ۵ نوبته `5→10→20→40` با بررسی `verify_intent`) و `tools/wp-agent/test_wp_agent_jobs.py` به‌روز و سبز شدند.
- **موج `w02` (۱۰/۱۰ PASS در همهٔ نگهبان‌ها، بدون تولید ZIP مسیر B):**
  - ۱۰ شهرستان بازنویسی/ساخته شدند (`tools/wp-agent/replace_src/data/*.json` + `tools/wp-agent/outbox/20261117-replace-*` + بریف‌های `docs/live-site/briefs/*.md`): **رشت** (`453`, 4 پیوند جاذبهٔ زنده)، **زاهدان** (`304`, اصلاح `sa_schema_sameas`)، **همدان** (`1923`)، **یزد** (`1936`)، **اردبیل** (`141`, ۱ پیوند جاذبهٔ زنده)، **بندرعباس** (`1885`)، **اراک** (`565`)، **اسلامشهر** (`219`, اصلاح `sa_schema_sameas`)، **بابل** (`527`, اصلاح `sa_schema_sameas`)، **زنجان** (`81`).
  - نتیجهٔ فیلتر و نگهبان‌ها: `county_page.py` ۱۰/۱۰، `check_template.py` ۱۰/۱۰، `selected_template_filter.py --meta --corpus google_drive/live-articles-20261202-220740.json` **۱۰/۱۰ PASS**، `fa_lint.py` روی ۱۰ HTML **۰ خطا**، همپوشانی ۸واژه‌ای بین ۱۰ صفحهٔ `w02` = **۰**.
  - پروندهٔ انتشار مسیر A: `tools/wp-agent/jobs/20261203-w02-updates.json` (`retry_attempts: 5`, `retry_delays: [5, 10, 20, 40]`, `rollback_on_fail: true`, `expected_slug` دقیق).
- **قدم بعد:** ادغام PR در `main`، سبز شدن `Build gates` روی SHA متناظر `main` و اجرای گردش‌کار `wp-agent.yml` برای تحویل واقعی ۱۰/۱۰ مسیر A در سایت زنده.

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — تحویل موج w01 (۱۰ شهرستان نخست: تهران تا ارومیه)

- **درخواست مالک:** بازنویسی و بسته‌بندی موج `w01` با «تمپلیت منتخب شهرستان» (بخش پژوهش ۱۴۰۴–۱۴۰۵، پیوند استان و جاذبه‌های زنده، ۲–۳ منبع غیرریشه و غیر‌ویکی، صفر تکرار ۸واژه‌ای) + اجرای رهاسازی ۱۰ ZIP روی گیت‌هاب.
- **حاصل (`w01` کامل شد — ۱۰/۱۰ PASS با و بدون `--corpus`):**
  - ۱۰ شهرستان بازنویسی و ساخته شد (`tools/wp-agent/replace_src/data/*.json` + `tools/wp-agent/outbox/20261117-replace-*` + بریف‌های `docs/live-site/briefs/*.md`): **تهران** (`tehran`, 3091)، **مشهد** (`mashhad`, 2859)، **اصفهان** (`isfahan-city`, 2560)، **کرج** (`karaj`, 2242)، **شیراز** (`shiraz`, 2449)، **تبریز** (`tabriz`, 2382)، **اهواز** (`ahvaz`, 2641)، **قم** (`qom`, 2553)، **کرمانشاه** (`kermanshah`, 2339)، **ارومیه** (`urmia`, 2291).
  - **اصلاح ابزارها و نگاشت اسلاگ زنده/رجیستری:** `county_waves.py`, `make_county_zip.py`, `wave_report.py` با نگاشت `live_slug` ↔ `registry_slug` (`tehran`/`tehran-city`, `ahvaz`/`ahvaz-city`, `qom`/`qom-city` و ...) و بررسی ۸ تغییر اسلاگ در رجیستری؛ رفع `--meta` در `.github/workflows/county-wave-release.yml`.
  - **فیلتر و یکتایی:** ۱۰/۱۰ `check_template.py` سبز + ۱۰/۱۰ `make_county_zip.py` PASS هم با `google_drive/live-articles-20261202-220740.json` (۴۸۴ شهرستان، ۹۳ جاذبه) و هم بدون `--corpus` + همپوشانی ۸واژه‌ای بین ۱۰ صفحهٔ `w01` = **۰**.
  - **شمارندهٔ صف موجی:** `wave_report.py --wave w01` و `county_waves.py` → **تحویل موج w01: ۱۰ از ۱۰ · کل: ۱۰ از ۴۸۳ انجام‌شده، ۴۷۳ مانده** (`tools/wp-agent/outbox/zips/w01/REPORT.md` + `county-waves.json` + `county-rewrite-waves.md`).
- **قدم بعد:** با ادغام/انتشار در `main` و اجرای گردش‌کار `County wave release` (`wave=w01`) ده لینک ZIP در `county-wave-w01` آمادهٔ تحویل‌اند؛ گام بعدی در صف «تمپلیت منتخب»: **موج `w02`** (رتبه‌های ۱۱–۲۰: رشت، زاهدان، همدان، یزد، اردبیل، بندرعباس، اراک، اسلامشهر، بابل، زنجان). هیچ نوشتن زنده‌ای به سایت انجام نشد.

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۳ — درخواست ۶ مالک: پیوند درونی در قوانین، روش «شروع کن/ادامه بده»، صف موجی ده‌تایی

- **درخواست مالک (۲ آذر ۱۴۰۵):** (۱) پیوند داخلی استان→شهرستان→جاذبه و برعکس باید باشد و **در قوانین**؛ (۲) توضیح بده با «شروع کن/ادامه بده» چطور ادامه می‌دهی و هر مقاله را چطور می‌فرستی؛ (۳) صف از شهر بزرگ/معروف به پایین، موج‌های **۱۰تایی**، لینک دانلود گیت‌هاب ده ZIP با هم، تیک مقالات تحویلی، هر گزارش انجام‌شده/مانده.
- **حاصل (همه روی PR #۳۲۳، نسخه ۲.۳۹.۰ بدون bump چون منتشرنشده):**
  - ممیزی پیوندها: شهرستان→استان ✔ (کارت استان)، شهرستان→هم‌استانی‌ها ✔، جاذبه→شهرستان/استان ✔ (والدِ رندرشده)، استان→شهرستان ✔ (`single-province.php`)؛ نگهبان CI `test-province-county-links`/`test-county-profile` سبز. روی سایت فقط ۳۹ جاذبه هست → بیشتر شهرستان‌ها هنوز جاذبه‌ای برای پیوند ندارند.
  - **قانون §۷٫۵** در `county-selected-template.md`: در متنِ شهرستان یک پیوند به `/province/<استان>/` (متن = نام استان، در intro/map) + پیوند به هر جاذبهٔ منتشرشده (notables/stay)؛ پیوند درونی عدد ریز نیست.
  - **فیلتر پایتون:** `URL_IN_TEXT` فقط بیرونیِ غیرهم‌میزبان؛ `INTERNAL_LINK`؛ `check_internal_links` (FAIL «پیوند درونی»: نبود پیوند استان / جاذبهٔ منتشرشدهٔ بی‌پیوند؛ NOTE: استان ناشناخته، >۳ پیوند شهرستان دیگر)؛ فهرست از `--live/--corpus` → رجیستری → `data/counties.php` (`province_of`, با پسوند `-city/-county`). خودآزمون ۲۴ ok.
  - **درون‌ریز PHP:** «پیوند درونی» سمت سرور (پیوند استان لازم)؛ لینک بیرونی فقط مطلقِ غیرهم‌میزبان (`sa_county_zip_host` vs `home_url`). `tests/test-county-import.php` سه مورد تازه، سبز (php-wasm).
  - **صف موجی:** `tools/wp-agent/county_waves.py` → `data/county-waves.json` + `docs/live-site/county-rewrite-waves.md`: **۴۸۳ شهرستان · ۴۹ موج · تحویل ۰ · مانده ۴۸۳**. ردهٔ A = ۳۱ مرکز استان به جمعیت ۱۳۹۵ (w01 تهران…ارومیه؛ w02 رشت…زنجان؛ w03 خرم‌آباد…سمنان)، ردهٔ B بقیه به جمعیت، ردهٔ C = ۵۷ شهرستان بی‌رقم (w49 خمام، زارچ، مروست). جمعیت از `data/county-population-1395.csv` (مرکز آمار، مخزن jalilian/iran2016census).
  - **تحویل:** `wave_report.py --wave wNN [--allow-partial]` → `outbox/zips/wNN/REPORT.md` + `manifest.json` (exit 1 اگر ناقص)؛ گردش‌کار `county-wave-release.yml` (workflow_dispatch: wave, allow_partial, tag_suffix) → Release `county-wave-wNN` با ZIPها + REPORT + manifest؛ لینک `…/releases/download/county-wave-wNN/<slug>.zip`. تیک = ZIP موجود + `filter.passed=true`؛ با دست تیک نزن.
  - پرامپت نشست بعد (`NEXT-SESSION-PROMPT.md`) §۴/§۵/§۷: قانون پیوند، مسیر ZIP در `outbox/zips/<wave>/`، «شروع کن/ادامه بده» = یک موج ده‌تایی، تحویل ده‌تایی.
- **قدم بعد (نشست بعد):** با «شروع کن» مالک → **موج w01** (تهران، مشهد، اصفهان، کرج، شیراز، تبریز، اهواز، قم، کرمانشاه، ارومیه) با مسیر §۱۱ تمپلیت؛ هر ده ZIP → Release → ده لینک با هم + گزارش «تحویل این موج: n از ۱۰ · کل: X از ۴۸۳ · مانده Y».
- **بازخورد مالک (۳ آذر ۱۴۰۵):** سایت **۹۳ جاذبه** دارد (نه ۳۹؛ رجیستری مخزن ۱۹ آبان کهنه است) → فیلتر وقتی به رجیستری برمی‌گردد NOTE «فهرست کهنه» می‌دهد؛ همیشه `--live/--corpus` با تازه‌ترین خروجی. **بررسی ۶ نام انجام شد:** فریدونشهر، باغملک، ماهنشان، فریدونکنار، قلعه‌گنج، شاهین‌شهر — فقط نیم‌فاصله/فاصله یا «و میمه»؛ `data/counties.php` عوض نشد (کلید لینک خودکار «ترین‌ها»); در مقاله نام = عنوانِ زنده. **مالک دستور داد PR #۳۲۳ کامل مرج شود** → در پایان همین نشست با `gh pr merge 323 --merge` ادغام شد (اگر `gh pr view 323` چیز دیگری گفت، از آن پیروی کن).

---

# وضعیت فوری — ۲۰۲۶-۱۲-۰۲ (شب، پیگیری) — «تمپلیت منتخب شهرستان» فقط یکی است؛ فیلتر رباتیک؛ ZIP‌ورود

- **درخواست مالک (دستور یک‌جا):** روش مقاله = اول پژوهش از منابع محلی/استانی، نظر مردم در گوگل‌مپ و شبکه‌های اجتماعی، تحولات شهری/رفاهی و کمبودهای سال‌های اخیر، هشدار به مسافر و خانواده، وجود هتل/اقامتگاه/بیمارستان/اورژانس، چالش‌های شهرستان؛ این بخش **آزاد در واژه** و قلب مقاله؛ راوی اول‌شخص مؤدبانه؛ برداشت‌های خودم با زبان خودم. همه در «تمپلیت منتخب شهرستان» ثبت شود. **فیلتر رباتیک** همهٔ منطق را پیش از انتشار بسنجد، محل خطا را بدهد و برای اصلاح برگرداند. **همهٔ تمپلیت‌های قبلی کامل حذف شوند؛ فقط یک تمپلیت هست.** بازنویسی همیشه روی همان اسلاگ؛ تصویر شاخص کار نمی‌شود؛ بدون عدد ریز؛ منابع ۲–۳ خط، **اسم صفحه نه سایت**؛ هدف: تکمیل ساختار همهٔ شهرستان‌ها؛ در پایان «کار انجام شد» + گزارش؛ پرامپت نشست بعد با تأکید قوی بر روش نوشتن و عبور از فیلتر؛ مسیر داشبورد برای گرفتن مقالات آماده به‌صورت ZIP با همهٔ جزئیات سئو و ورود مستقیم (انتشار/پیش‌نویس، تکی/گروهی)؛ ایجنت برای هر شهرستان یک ZIP آمادهٔ ورود تحویل می‌دهد.
- **تحویل:** `docs/live-site/county-selected-template.md` (**تنها تمپلیت**) · `tools/wp-agent/selected_template_filter.py` (فیلتر مستقل) · `template_census.py` (هم‌تراز با فیلتر) · `make_county_zip.py` + قالب فرزند ۲.۳۹.۰ (ورود ZIP در پیشخوان: `inc/county-import.php`) · پرامپت نشست بعد بازنویسی‌شده · سه سند تمپلیت قدیمی `git rm` شد · حافظه پاک‌سازی شد.
- **فیلتر روی ۴۸۴ صفحهٔ زنده:** PASS **۰** · نشانگر‌دارِ رد **۱۲۵** (۸۱ بدون `modern`) · بدون نشانگر **۳۵۹**. نزدیک‌ترین: اهواز (فقط منابع: نشانیِ «فقط دامنه»، ۱۲ خط). خطاهای پرتکرار: منابع ۲٬۶۲۹ · تیتر ۲٬۵۳۳ · زبان ۷۵۱ · تکرار ۶۵۳ · کف واژه ۴۸۳ · بخش پژوهش ۴۴۰ · ساختار ۳۶۵ · متا ۲۲۰ · جای‌نگهدار ۶۶.
- **هدف از این به بعد:** تکمیل ساختار همهٔ شهرستان‌ها تا آخر (هر نشست چند شهرستان کامل + فیلتر PASS + یک ZIP برای هر شهرستان).
- **ادغام main (۲.۳۸.۲) در شاخه انجام شد؛** درون‌ریز آزمایشی `inc/draft-zip-import.php` (ساختِ پیش‌نویسِ تازه، «در حال توسعه») با دستور مالک («بازنویسی روی همان اسلاگ؛ یک مسیر») از فهرست includes قالب بیرون گرفته شد (فایل و آزمون می‌مانند؛ یک خط برای بازگرداندن). Build gates سبز (اصلاح: برخورد نام → پیشوند `sa_county_zip_*`؛ closureهای تست؛ wrapper annotation در CI؛ `tools/dev/php-wasm-runner.mjs` برای اجرای محلی تست‌های PHP).
- **قدم بعد (نشست بعد):** `docs/live-site/county-selected-template.md` §۱۲ (صف) → شهرستان‌ها را به ترتیب با مسیر §۱۱: بریف → داده → ساخت → فیلتر PASS → ZIP؛ گزارش فارسی برای هر شهرستان؛ پایان نشست: «کار انجام شد».
# وضعیت فوری — ۲۰۲۶-۱۲-۰۲ (شب) — تطبیق صف نازک با خروجی زندهٔ سایت (Drive)

- **درخواست مالک:** «مقالات نازکِ بازنویسی‌نشده را لیست کن» و سپس «این اطلاعات تازهٔ سایت را مقایسه کن و دوباره لیست را بفرست» (پوشهٔ Drive با `live-articles-20261202-220740.{json,csv}` و `audit-report-*`; در `google_drive/` workspace، commit نشده).
- **حاصل:** صف ۱۱۷تایی = ۲۰ done (قبلاً) + **۴۸ done از ۲۸ نوامبر تا امشب** (۳۴ در ۱۲-۰۱ + ۱۴ موج A1/A2 امروز؛ گیت ۱٬۲۱۲–۱٬۶۲۰) + **۴۹ بازنویسی‌نشده** که از این ۴۹ فقط **۱۵ مورد زیر گیت ۷۰۰ (noindex)** است: گلپایگان، اردستان، بوئین و میاندشت، تیران و کرون، هرند، ارزوئیه، انار، بردسیر، رابر، راور، عنبرآباد، منوجان، نرماشیر، کهگیلویه، مانه. ۳۴ مورد دیگر ۷۰۰–۷۵۰ (مرزی، ایندکس‌شده) + ۸ مورد مرزی خارج از صف (اصلاندوز، مارگون، خوانسار، خورموج، آبدانان، فردیس، انگوت، باشت). ۹ مورد مرزی «جای دیدنی = ۰» دارند (فریدن، رضوانشهر، صومعه‌سرا، درگزین، رزن، قلعه‌گنج، ثلاث باباجانی، گیلانغرب، اردکان) ← no_places.
- **نکتهٔ کلیدیِ روش‌شمارش:** «واژه» در افزونهٔ ممیزی = توکن‌های فاصله‌مبنا (`preg_split('/\s+/u')`)؛ گیت قالب `sa_city_word_count` = `\p{L}+` (~۸–۱۰٪ بیشتر در فارسی). CSV ۵۰ «زیر ۷۰۰» نشان می‌دهد؛ گیت فقط ۱۵. برای «زیر ۷۰۰» همیشه با الگوریتم گیت بشمار (بازشاخت پایتونی در `/tmp/gate_words.json`؛ با `index-gate` ۲۴ نوامبر ±۴ هم‌خوان).
- **بدهیِ همگام‌سازی:** `thin_rewrite_queue.json` هنوز ۴۸ مورد را `todo` دارد (عمداً دست نخورد؛ نشست‌های موازی روی `main` فعال‌اند — PR #308–#322 امروز). سند کامل: `docs/live-site/thin-rewrite-todo-2026-12-02.md`.

# وضعیت فوری — ۲۰۲۶-۱۲-۰۲ (عصر) — قالب ۲.۳۸.۱: ریسپانسیوِ «چهار دیدنی دیگر»، شش گنجینه، کادر سفیدِ «ترین‌ها»

- **درخواست مالک (اسکرین‌شات فایرفاکس اندروید در حالت «سایت دسکتاپ»، صفحهٔ یک جاذبه در مشهد):** (۱) «مقاله‌های مرتبط ریسپانسیو نیستند» — بخش «چهار دیدنی دیگر برای دیدن» با چهار ستونِ تنگ و متنِ یک‌کلمه‌در‌خط؛ (۲) صفحهٔ اول: «گنجینه‌های محبوب» شش تا؛ (۳) لینک «ترین‌ها» مثل دکمهٔ بالایی داخل کادر: کادر سفید، فونت قرمز، سایهٔ عمیقِ سه‌بعدی.
- **قالب ۲.۳۸.۱ — merge شد (PR #307 → `main` `99ee959`)، ریلیز `sarzaminaryan-child-v2.38.1` منتشر شد** (ZIP+sha256؛ Build gates و workflow ریلیز سبز، هر سه تستِ تغییریافته در CI PASS): `child.css` — `.sa-rand__list` پایه `repeat(2, minmax(0,1fr))`، چهار ستون فقط `@media (min-width: 72rem)`، موبایل (`max-width: 40rem`) دست‌نخورده؛ `.sa-pop-grid` از `64rem` سه ستون (۳×۲)؛ قاعدهٔ جدید `.sa-dashcard__tarin` (سفید/قرمز/سایهٔ چندلایه با لبهٔ پایینی، `:hover`، `:active`، `prefers-reduced-motion`). `front-page.php` — لینک با کلاس‌های چیدمانِ همان دکمه (`flex … w-full px-4 py-3 rounded-xl bg-white text-ochre`)، `sa_home_popular_treasures( 6 )`، زیرتیتر «شش دیدنیِ شاخص…». `inc/home-sections.php` — پیش‌فرض `6` + docblock. تست‌ها: `test-random-attractions.php` (۶b)، `test-home-rails.php`، `test-tarin-ha.php` (۱۸j–۱۸l)، pin نسخه در `test-seo-coord-archive-fixes.php` → ۲.۳۸.۱. CHANGELOG 2.38.1.
- **علتِ ریشه‌ایِ (۱):** «حالت دسکتاپِ» مرورگر موبایل viewport ≈ ۹۸۰px می‌کند؛ `auto-fit` با کفِ 13rem در ۸۸۰–۱۱۵۰px چهار ستونِ ~۲۲۰px می‌ساخت (overhead داخلی کارت ≈ ۱۶۵px: تصویر ۵rem + نشان + gap + padding). هر گرید auto-fit با کفِ کم که کارتِ چندتکه دارد، در همین بازه می‌شکند — الگو: ستون‌های صریح با breakpoint.
- **قدم بعد:** مالک قالب ۲.۳۸.۱ را نصب کند؛ در فایرفاکس اندروید با «سایت دسکتاپ» روشن، صفحهٔ یک جاذبه و صفحهٔ اول را ببیند. اولویت‌های قبلی (افزونهٔ `sa-refs-tables-fix` هنوز روی سایت اجرا نشده؛ `NEXT-SESSION-PROMPT-2026-11-30.md`) بدون تغییر.
# درون‌ریز ZIP شهرستان — ۲۰۲۶-۱۲-۰۲

- نمونهٔ درون‌ریز در قالب `inc/draft-zip-import.php` ساخته شد: فقط مدیر، nonce، ZIP شهرستان‌های موجود، بدون استخراج، پیش‌نویس جدا و ارجاع به مقصد؛ نسخهٔ قالب ۲.۳۸.۲. هیچ تغییر یا انتشار سایت زنده‌ای انجام نشده است.
- آزمون محلی PHP/WASM با شبیه‌ساز توابع وردپرس و ZIP بازساختهٔ ۱۰تایی A3 موفق بود؛ بستهٔ Release قبلی واکشی نشده است. تست واقعی وردپرس، افزونه‌ها و هاست و CI هنوز انجام نشده؛ مسیر را آمادهٔ نصب یا قابل استفاده در سایت اعلام نکنید. مسیر و محدودیت‌ها: `docs/live-site/draft-zip-import-guide.md`.
- گام بعد: آزمون یکپارچهٔ وردپرس و ایمنی ثبت پیش‌نویس و متا، کنترل محدودیت‌های ZIP و تداخل افزونه‌ها، CI سبز و سپس بررسی/ادغام مجاز؛ نصب قالب به عهدهٔ مالک. سایر انواع مقاله و شهرستان جدید پشتیبانی نمی‌شوند. کار ۳۹ شهرستان همچنان باز است.

# وضعیت پروندهٔ ۳۹ شهرستان — ۲۰۲۶-۱۲-۰۲

- تطبیق نقشهٔ راه انجام شد: ۲۸ بازنویسی در A4/A5/A6 (۱۰/۱۰/۸) و موج چهارم شامل پنج ثبت جای دیدنی و شش درخواست ایندکس؛ جدول ۳۹ شناسه و وضعیت باز در `docs/live-site/thin-39-four-wave-plan-2026-12-02.md`.
- سنقر صرفاً متن آزمایشی قرنطینه است، **آمادهٔ درون‌ریزی نیست**: ادعاها و منابع نیازمند بررسی، بازدید اول‌شخص اثبات‌نشده، نویسهٔ چینی، ارجاع همسایهٔ نادرست و بررسی‌نشدن وضعیت زنده/سئو. گارد قالب پس از علامت قرنطینه عمداً رد می‌شود. هیچ مورد از ۳۹ مورد تکمیل یا بسته‌بندی نشده و هیچ نوشتن زنده‌ای انجام نشده است.
- گام بعد: تحقیق واقعی و تطبیق فقط‌خواندنی صفحهٔ موجود، بازنویسی سنقر و منابع دقیق، سپس همهٔ گاردها و کنترل دستی؛ اجرای ۳۸ مورد دیگر طبق برنامه. ثبت جای دیدنی و درخواست ایندکس را جدا از بازنویسی دنبال کن.

# وضعیت فوری — ۲۰۲۶-۱۲-۰۲ (شب) — ۱۰ پیش‌نویس موج A3 آماده شد (بدون نوشتن زنده)

- **دستور مالک:** «ده تا بعدی رو بنویس و لینک دانلود ده تا رو بعد از نوشتن بفرست». انجام شد: ده شهرستان باند ۴ نوشته و بسته‌بندی شد، **هیچ نوشتنی روی سایت انجام نشد**.
- شهرستان‌ها: اردکان (یزد)، خمام، رودسر، لنگرود، املش، سیاهکل (گیلان)، فامنین (همدان)، پاوه و دالاهو (کرمانشاه) و اشکذر (یزد). واژه: ۱۲۰۲ تا ۱۲۶۸ (جمع ۱۲٬۲۲۹).
- گاردها: `check_template.py` **۱۰/۱۰ conform**، `fa_lint` صفر، صفر منبع ویکی‌پدیا، ۲–۴ دامنهٔ مستقل برای هر صفحه، تاریخ دسترسی ۱۴۰۵/۰۹/۱۱.
- تحویل: Release `drafts-a3` → `https://github.com/sarzaminaryan-arch/S.A.1/releases/download/drafts-a3-v3/sarzaminaryan-drafts-a3.zip` (برچسب `drafts-a3-v3`، WXR ۱٫۲، ۱۰ `item` با وضعیت `draft`، ۳۴۸ متا، به‌همراه HTML و متا و JSON هر صفحه).
- **رفع باگ ابزار:** عنوان پیش‌نویس‌ها از H1 گرفته می‌شد که در بدنهٔ تولیدشده وجود ندارد؛ اکنون از فایل منبع «شهرستان <name>» ساخته می‌شود (`page_title` در `build_draft_bundle.py` + تست).
- **درس مهم (۱۹–۲۰:۳۰):** مخزن «immutable releases» دارد؛ پس از انتشار، نه حذف دوباره‌ساخت و نه بارگذاری دارایی ممکن نیست (`HTTP 422: Cannot upload assets to an immutable release` / `tag_name was used by an immutable release`). گردش‌کار `drafts-bundle.yml` اکنون: ساخت **پیش‌نویس** Release → `upload --clobber` → `release edit --draft=false`. برای هر تحویل تازه یک `release_tag` نو (نسخه‌دار) بدهید؛ برچسب سوخته قابل استفادهٔ مجدد نیست. خطاها با `::error::` در annotations ثبت می‌شوند (لاگ Actions از این سندباکس واکشی نمی‌شود).
- سیاست: هیچ `update`/`cache-purge`/probe نوشتنی؛ `wp-agent.yml` همچنان قفل است. شمارنده: **۱۴ منتشرشده (پیش از سیاست) + ۱۰ پیش‌نویس تازه = ۳۹ باقی‌ماندهٔ منتشرنشده**.

# وضعیت فوری — ۲۰۲۶-۱۲-۱۲ — افزونهٔ یکپارچهٔ درون‌ریزی + مکان تحویل درایو

- قانون کاهش سخت‌گیری نهایی: هر مقاله ۸۰۰–۱٬۰۰۰ واژه (بدون سهمیهٔ بخشی، بدون کف ۱٬۲۵۰)؛ بقیهٔ قواعد تمپلیت منتخب (۷ بخش + `sa:sec:*`، منابع ۲–۳تایی) برقرار.
- افزونهٔ ایمپورت یک‌پارچه ساخته شد: `wp-content/plugins/sa-county-import/sa-county-import.php` (تاکنون فردوس + نطنز از w30؛ ۲ از ۲۰). zip نصب: `deliverables/county-import/sa-county-import.zip`.
- **مکان تحویل درایو** (لینک‌های ثابت، با پایان هر موج به‌روز می‌شوند): پوشهٔ «افزونه درون‌ریزی شهرستان‌ها» `19Ya2y8a80JIHK4LfbSSoZCvOldGwnakN`؛ zip `1DDn10-NKUvcNR4dlPfm8104sY2mBH_g6`؛ php `1LJ9EOK8juh3Iz2SHaZOM1OHTrmGKpKbM`؛ راهنما (سند گوگل) `1YLTv0H14I2h1ztpJPau-DhAjIOehW-jLKfjqdssQd7I`.
- جزئیات: `docs/live-site/county-relaxed-rules-import-plan-2026-12-11.md` §۵. مانده: لینک ۴۰ پیش‌نویس از مالک (وعده‌داده‌شده، هنوز نرسیده)، ادامهٔ w30 (۱۸ شهرستان)، سپس w31–w34.
- **۲۰۲۶-۱۲-۱۲ (عصر): قانون تازهٔ «نسخهٔ ۱٬۵۰۰ واژه» (v4)** — مالک: طول مقاله **۱٬۰۰۰–۱٬۵۰۰ (هدف ۱٬۵۰۰)**، تمرکز بر زیرساخت‌های اخیر/وعده‌های ۱۰ سال گذشته (انجام‌شده؟ رضایت مردم؟)/مشکلات/نیازهای خواسته‌شده در برابر تأمین‌شده؛ تاریخ/فرهنگ/زبان/موقعیت = فرعی. داده‌ها را مالک تأمین می‌کند، من فقط ورودی افزونه را آماده می‌کنم. سند نگارش (خودکفا + بخش‌های اختیاری + برگهٔ داده + قالب خروجی + ضدتکرار): `docs/live-site/county-writing-spec-v4-1500.md` = گوگل‌داک `12og2sHKTY6nLP7J_NhbTKWpvQ8Clq0iV7prB-ePOQ50`. افزونه v1.2 (بازهٔ ۱٬۰۰۰–۱٬۵۰۰ در شمارشگر) parse-شده؛ لینک‌های تازه: zip `15kZ14B2HDUGaulN0h36gl7YlWgnkgYIi`، php `1M-w11il7bjovI8Y8VmorjnMu6Iy-P_lt` (نسخه‌های v1.1 به سطل رفتند). متاهای تازه در spec: `sa_cty_promises`/`sa_cty_problems`/`sa_cty_needs`. دو مقالهٔ نمونه (فردوس ۸۸۹/نطنز ۸۱۹) زیر کف تازه‌اند و با رسیدن دادهٔ مالک بازنویسی می‌شوند.

## 2026-12-12 (عصر) — تشخیص علت ردشدن فایل‌های درون‌ریز + قاعدهٔ کلی + افزونه v1.3
- **تشخیص قطعی (فایل‌های jolfa/jolfa-v2)**: قالب `sa-county-article/1.0` درست بود؛ تنها خطای سختِ درون‌ریز سایت = **۱۵ منبع** (قاعدهٔ سخت «۲ تا ۳ منبع» — خطای «مالک ۲ تا ۳ کافی می‌داند»). همهٔ چک‌های دیگر (تیترهای مو‌به‌مو، ترتیب بخش‌ها، بدون H1/sup/جدول/«باید»، ≥۱ پیوند /province/، کف واژه، FAQ≥3، مختصات) پاس بودند. صفحهٔ «تمپلیت منتخب (ZIP)» = قانون کلاسیک ۷بخشی (کف ۱٬۲۵۰) — نه قانون ۱٬۵۰۰.
- **سه اشکال افزونهٔ من (v1.2)**: article.json (بدون content/content_html) ناشناخته؛ content.html/filter-report.md به‌عنوان مقاله با اسلاگ‌های جعلی؛ اجرای درون‌ریزی همه (شامل مقالات پیش‌فرض فردوس/نطنز) با هر بار اجرا = «دو مقالهٔ بی‌ربط».
- **افزونه v1.3.0** (php معتبر با phply، ۲۶ statement): پارسر `sa-county-article/1.0` (article.json + content.html/content_html؛ sa_sources/sa_faq/seo→متا)؛ skip همیشگی filter-report/readme؛ نام‌های رزروشده (content/article/meta/…) هرگز اسلاگ نمی‌شوند؛ دکمه‌های جدا «فایل‌های بارگذاری‌شده»/«پیش‌فرض»؛ `sa_county_import_is_protected_meta` (_thumbnail_id, _edit_lock/_edit_last, sa_city_id, sa_province_id, sa_schema_contained_in + هر متای _-دار) هرگز بازنویسی نمی‌شوند؛ عکس شاخص دست نمی‌خورد؛ وضعیت انتشار حفظ.
- **«قاعدهٔ کلی ساخت فایل درون‌ریزی»**: `docs/live-site/county-import-rule-sa-county-article-1-0.md` = قالب zip (article.json + content.html + filter-report.md) + قانون ۱٬۵۰۰ + منابع ۲–۳ + قاعدهٔ جایگزینی (اسلاگ/عکس/وضعیت/متاهای هویتی) + مسیر یکتای درون‌ریزی + چک‌لیست. Google Doc: `1xYM2vq0dn_ZmMqgRqDcEACHwxnxzYYrOlcWl0Yu1_oE`.
- **درایو**: zip v1.3 `1YBDCL77JH8SC6F7YDigMaPiqnP47XEc-` + php v1.3 `1wRiuhjc4RwWUyrM0ucyLC-8hKmVL1TA-` (پوشهٔ تحویل `19Ya2y8a80JIHK4LfbSSoZCvOldGwnakN`)؛ v1.2ها به سطل رفتند؛ guide Doc `1YLTv0H14I2h1ztpJPau-DhAjIOehW-jLKfjqdssQd7I` همگام v1.3. در پوشهٔ تست کاربر `19bHGko7JvZHDGc5eCK4H76WM8qX9y5zU`: `jolfa-fixed-classic.zip` `1o6_KpUodLt3zkOJ311kj9kvatf1PPccA` (منابع ۱۵→۳؛ آمادهٔ درون‌ریز سایت با قانون کلاسیک).

## 2026-12-12 (شب) — بازبینی و نهایی‌سازی پکیج «درون‌ریزی شهرستان‌ها» v2.0.1 (کدِ سازندهٔ بیرونی)
- کدِ فرستاده‌شده (SA_County_Importer_Plugin v2.0.0) بازبینی شد؛ **۷ ایراد واقعی** اصلاح و به v2.0.1 رسانده شد: (۱) پارسر `.php` هیچ‌کار نمی‌کرد (همیشه []) → پارسر واقعی آرایه بدون eval پورت شد (php_unquote/block_end/parse_meta_block/entry_from_block)؛ (۲) `.md` خام وارد می‌شد → تبدیل به بلوک‌ها + مارکرهای sa:sec + استنتاج تیترها + منابع از «منبع:»؛ (۳) `wp_kses_post` نشانگرهای `<!-- wp: -->`/`sa:sec` را می‌بلعید → sanitize با شرط unfiltered_html؛ (۴) متن دقیق H3ها با spec نمی‌خواند → «وعده‌ها و پروژه‌های رفاهی: چه شد؟»/«مشکلات امروز شهرستان»/«مردم چه می‌خواهند؟» (spec سطر ۵۲–۶۰ = مرجع)؛ (۵) CSV array_combine روی ردیف‌های بلند → array_slice؛ (۶) نام‌های رزروشده + find_post_by_slug بدون trash؛ (۷) چک ترتیب بخش‌ها (modern آخر) + چک «حداکثر یک پیوند به هر مقصد» + فهرست کامل جای‌نگه‌دارها (همان فهرست inc/county-import.php).
- **نمونهٔ jolfa-sample.zip** اصلاح شد: ترتیب بخش‌ها intro→map→history→economy→stay→modern؛ H3های دقیق؛ یک پیوند استان (نه دو تا)؛ بدنه به ۱٬۰۰۷ واژه رسید (شمارش واقعی نسخهٔ سازنده ≈۹۰۰ بود نه ۱٬۱۸۰) → شبیه‌سازی اعتبارسنجی = GREEN. نشانی‌های منابع نمونه آموزشی‌اند (در filter-report تذکر داده شد).
- فایل‌ها در repo `deliverables/county-import/`: `sarzaminaryan-county-importer/` + `sarzaminaryan-county-importer.zip` (16,297 B) + `jolfa-sample/` + `jolfa-sample.zip` (6,730 B). درایو پوشهٔ تحویل `19Ya2y8a80JIHK4LfbSSoZCvOldGwnakN` آپلود شد.
- نکتهٔ بهره‌برداری: افزونهٔ قدیمی sa-county-import (v1.x) را هنگام استفاده از این یکی غیرفعال کنید (دو منوی هم‌نام). قاعدهٔ کلی فایل‌ها همچنان = `docs/live-site/county-import-rule-sa-county-article-1-0.md` + Doc `1xYM2vq0dn_ZmMqgRqDcEACHwxnxzYYrOlcWl0Yu1_oE`.

## 2026-12-12 (دیروقت) — قانونی‌شدن سازوکار تحویل + نوبت‌بندی ۱۳۵ شهرستان
- **سند سازوکار رسمی** ثبت شد: `docs/live-site/county-import-delivery-process.md` (Google Doc `10EHcAPkTsej9tLZDMr-6bkzx66pGQcBkfHCDmmTsi1Q` در پوشهٔ تحویل). قاعده: هر مقاله = یک `<slug>.zip` کامل (article.json با هر ۵ فیلد seo + ۲–۳ منبع + ≥۳ faq + متا / content.html / filter-report.md) → پوشهٔ «بسته‌های آمادهٔ درون‌ریزی» ← مالک دانلود + افزونه v2.0.1. بدون نسخه‌بندی فایل؛ جایگزینی همان نام.
- **پوشهٔ رسمی تحویل ZIPها در درایو ساخته شد:** «بسته‌های آمادهٔ درون‌ریزی (import-ready)» = `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg` (زیرپوشهٔ `19Ya2y8a80JIHK4LfbSSoZCvOldGwnakN`)؛ `jolfa-sample.zip` به‌عنوان نمونه داخل آن است.
- **نوبت‌بندی ۱۳۵ شهرستان باقی‌مانده (۱۳۷ − فردوس/نطنز) در ۱۱ نوبت** (در سند §۶): نوبت۱ = بسته‌بندی A(۱۶ آماده: sahneh…khomam)؛ نوبت۲ = وصلهٔ B(۶: gotvand,ramshir,andika,hoveyzeh,hendijan,aghajari)؛ نوبت۳–۴ = بازسازی C(۲۳: minudasht…zarach) با افزودن modern؛ نوبت۵ = باقی w27(۸: azna,zehak,asaluyeh,zarrin-dasht,tabas,dargaz,kordkuy,qir-va-karzin)+w28(۱۱)؛ نوبت۶ = w29(۱۴)؛ نوبت۷ = باقی w30(۱۴)؛ نوبت۸ = w31(۱۱)؛ نوبت۹ = w32(۱۴)؛ نوبت۱۰ = w33(۱۵)؛ نوبت۱۱ = w34(۳: zarghan,falard,marvast). w27-live=۱۱ (khalkhal,khormoj,ramian,sib-va-suran,kavar,takab,divandarreh,garmsar,germi,ahram,semirom) از فهرست کسر شدند؛ نام‌ها از رجیستری counties.php (۴۸۳) قطعی شد (dehgolan=دهگلان، zarach=زارچ).
- شروع اجرا: نوبت ۱ (بسته‌بندی ۱۶ تای A) با داده‌های موجود — در انتظار «مطالب ضروری» مالک برای نوبت‌های نگارشی.

## 2026-12-12 (شب-۲) — نوبت ۱ ساخته و تحویل شد (۱۶ بستهٔ ZIP)
- **نوبت ۱ (گروه A) کامل شد**: ۱۶ بستهٔ `<slug>.zip` در `deliverables/county-import/batch1/` — هر کدام article.json (sa-county-article/1.0، seo کامل، ۲–۳ منبع با تاریخ، ۵ faq، متای وعده/مشکل/نیاز با سطرهای جداشده با |) + content.html (ترتیب کامل، ۴ زیربخش h3 قانونی، ۱ پیوند استان) + filter-report.md (PASS). **همهٔ ۱۶ سبز (green)**: واژه ۱٬۰۱۵–۱٬۱۷۶.
- بدنه‌ها از `tools/wp-agent/replace_src/data/<slug>.json` (پیش‌نویس‌های ضدتکرار موج‌های قبلی) + بازنویسی دستی modern از همان فکت‌ها («باید» صفر). موتور ساخت: `tools/wp-agent/build_batch1.py` + `tools/wp-agent/batch1_data.py` (KEEP برای ۶ شهرستان کوتاه).
- **آپلود درایو — سقف ۵ فایل در هر نوبت گفتگو**: رفته‌ها (۵): sahneh `1Mskmyw83o46hgMf_-McG3Mmccbfbnljx`، masal `1uoOXV7I71lSbUlsfVfi-GX13k3JjZEBQ`، shemiranat `1TjUi4Rfby0VBtY7qNU2h_fQkr2D9_ZOK`، amlash `19VJ4A1UirReMiH3p9_cvI9lt5fML1Sm5`، famenin `1LvbcpDGKvvjW-VaacnoG2ffR1KuDeC9t` (در پوشهٔ `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg`).
- **مانده (۱۱، آماده، فقط آپلود)**: dalahu, dehaqan, faryab, ashkezar, chadegan, kuhbanan, kuhpayeh, karkheh, jazmurian, gonbaki, khomam — هر پیام ≈۵ تا آپلود شود؛ صبر بین پیام‌ها اثر نداشت (سقف per-turn است).
- **ارسال یک‌جا (درخواست کاربر)**: هر ۱۶ بسته در `batch1-counties.zip` (114,967 B) بسته‌بندی و در پوشهٔ import-ready آپلود شد: `1-Ua94sh0Ej7HhySMrzslog7uoAX4hYxO`. ۵ زیپ تکیِ آپلودشدهٔ قبلی در پوشه زائدند (داخل باندل هم هستند).

## ۲۰۲۶-۱۲-۱۲ — نوبت ۳ (۱۲ شهرستان بازسازی ساختاری) تحویل شد
- `batch3-counties.zip` (۱۲ زیپ کامل) → پوشهٔ import-ready `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg` — شناسهٔ `1dHScCTSSrRBpnDN8jPgZ4qvSjLWd2ryi`.
- شهرستان‌ها: minudasht, jam, gomishan, dehloran, dehgolan, jolfa, maraveh-tappeh, chardavol, hamidiyeh, bafq, lali, khatam — همه سبز ۱٬۲۷۱–۱٬۴۲۷ واژه؛ شنگل ۵تایی: صفر در همهٔ جهات (مقابل ۲۲ مقالهٔ نوبت ۱+۲ و درون نوبت ۳).
- ساختار: modern (۴ زیربخش H3) افزوده شد؛ sa-cite وجود نداشت؛ منابع ۳تایی از ریجستری متا (outbox `sa_sources` + dict منابع JSON، اول amar، ≥۲ دامنه)؛ پیوند استان دقیقاً ۱؛ faq ≤۵.
- ابزار: `batch3_data.py` + `batch3_fix.py` (FINAL3) + `build_batch3.py`. درس‌ها در SESSION-STATE.md §0.
- **نوبت بعدی: نوبت ۴ = ۱۱ شهرستان (bashagard, choram, qasr-e-shirin, behabad, badreh, sirvan, jarqavieh, meymeh-vazvan, chavar, farrokhshahr, zarach)** — همان بازسازی ساختاری.
- ۲۰۲۶-۱۲-۱۲ — «سند روش اجرایی تا آخرین شهر» ثبت شد: `docs/live-site/county-import-sop-remaining-101.md` (روش ۷ گام، ۱۰۱ شهر باقی‌مانده در نوبت ۴ تا ۱۱، قالب برگهٔ داده برای نوبت‌های از صفر، چک‌لیست بعد از هر نوبت). نوبت ۴ (۱۱ شهر، پیش‌نویس آماده) بی‌درنگ قابل اجراست.

## ۲۰۲۶-۱۲-۱۲ (شب-۳) — نوبت ۴ (۱۱ شهرستانِ نیمهٔ دوم) تحویل شد
- `batch4-counties.zip` (۱۱ زیپ کامل، ۸۱ KB) → پوشهٔ import-ready `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg` — شناسهٔ `1vXyqFWdyUBgYBlzQTuFvNg6CpLMBPWkM`.
- شهرستان‌ها: bashagard, choram, qasr-e-shirin, behabad, badreh, sirvan, jarqavieh, meymeh-vazvan, chavar, farrokhshahr, zarach — همه سبز ۱٬۳۲۳–۱٬۴۲۱ واژه؛ شنگل ۵تایی نهایی **۰/۰** (مقابل کورپوس نوبت ۱–۳ و درون نوبت ۴) در ۳ دور اصلاح (~۷۰ رشته).
- درس‌های نوبت ۴: (۱) نگاشت استان فقط از `meta.sa_schema_contained_in` (farrokhshahr→chaharmahal-bakhtiari نه isfahan)؛ (۲) رشتهٔ اصلاحی باید **درون یک پاراگراف/یک بلوک** باشد — گرام‌های شنگل از مرز `</p>` می‌گذرند ولی old-string نه؛ (۳) توکن‌ساز نشانه‌گذاری را نگه می‌دارد («کباب» ≠ «کباب،») — هم فرصت است هم دام؛ (۴) تغییر فقط در هر پنجرهٔ ۵ توکنی یک «خانواده» را می‌کشد — همهٔ واریانت‌های یک خانواده + نسخه‌های corpus را با هم طراحی کن؛ (۵) `batch4_data.py` (DATA مدرن + PROVINCE + K4) + `batch4_fix.py` (FINAL4) + `build_batch4.py`.
- **نوبت بعدی: نوبت ۵ (۱۹ شهر از صفر: azna…showt)** — طبق §7 سند تحویل، نوشتن فقط با «برگهٔ دادهٔ مالک»؛ ۹۰ شهر نوبت ۵–۱۱ درنگ مالکیتی دارند.

## ۲۰۲۶-۱۲-۲۳ — بچ ۵ ورزش کامل شد (مازندران/کرمان/یزد)
- ۱۱۱ باشگاه (۱۸ برتر/۱۶ آزادگان/۱ لیگ دو/۷۶ دیگر)، ۵۹۸ ردیف شهرستان-ورزش، ۹۵ شهرستان، ۱۶ کاندیدا؛ محافظ سبز. ۹ فایل عمیق جدید در `content-catalog/sports/provinces/`.
- مازندران قطب کشتی: یزدانی/قاسم‌پور (جویبار)، موحد (بابلسر)، حبیبی (بابل)، رضایی (آمل). کرمان: ابارقی (بم، پاراوزنه‌برداری)؛ یزد: صادقیان‌پور (پاراتکواندو).
- بعدی: بچ ۶ — سه استان بعدی (پیشنهاد: خوزستانِ تکمیل؟ یا استان‌های بدون باشگاه ملی — کردستان، چهارمحال و بختیاری، سمنان، خراسان جنوبی).

## ۲۰۲۶-۱۲-۲۳ — بچ ۷ ورزش کامل شد (اردبیل/همدان/آذربایجان غربی)
- ۱۱۴ باشگاه (۱۸ برتر/۱۶ آزادگان/۱ لیگ دو/۷۹ دیگر)، ۶۱۸ ردیف شهرستان-ورزش، ۹۹ شهرستان، ۱۳ کاندیدا؛ محافظ سبز. ۹ فایل عمیق جدید در `content-catalog/sports/provinces/`؛ بیلدر +۱ باشگاه (پادیاب خلخال؛ id ۱۱۴)، +۱۴ بذر ورزشی، واژهٔ تازهٔ «ووشو» (۳۷ رشته).
- اردبیل قطب وزنه‌برداری ایران: رضازاده (۲ طلای المپیک)، انوشیروانی، محمدپور، رئیسی، نعمتی مقدم. همدان قطب تاریخی کشتی: مصطفی جوکارها و صادق گودرزی (ملایر)، سعید ابراهیمی (نهاوند). آذربایجان غربی: علی عالی‌پور (شوط، برنز جهان ۲۰۲۶).
- بعدی: استان‌های بدون باشگاه ملیِ تأییدشده (کردستان، چهارمحال و بختیاری، سمنان، خراسان جنوبی) یا استان‌های باقی‌ماندهٔ فاز عمیق (قم، مرکزی، زنجان، ایلام، گلستان، هرمزگان، کرمانشاه، کهگیلویه، سیستان، خراسان شمالی).

## ۲۰۲۶-۱۲-۲۳ — بچ ۸ ورزش (پنج‌استانی: کردستان/چهارمحال و بختیاری/سمنان/خراسان جنوبی/زنجان)
- ۱۱۶ باشگاه (۱۸ برتر/۱۶ آزادگان/۱ لیگ دو/۸۱ دیگر)، ۶۲۸ ردیف شهرستان-ورزش، ۱۰۲ شهرستان، ۱۳ کاندیدا؛ محافظ سبز. ۱۵ فایل عمیق جدید؛ بیلدر +۲ باشگاه (بام شهرکرد، هف سمنان؛ id ۱۱۵–۱۱۶)، +۱۱ بذر، واژهٔ «کیک‌بوکسینگ» (۳۸ رشته).
- کردستان و خراسان جنوبی بدون باشگاه ملیِ تأییدشده‌اند. جهان: عظیمی (کشتی، سقز)، جمشیدی (بسکتبال، شهرکرد)، هلیا ابراهیمیان (تکواندو، شاهرود)، محمدی تنها (وزنه‌برداری جوانان جهان، زنجان).
- اسلاگ همدان در سایت دست نخورده ماند؛ فایل‌های عمیق همدان به `hamedan` همسو شدند.
- بعدی: استان‌های باقی‌ماندهٔ فاز عمیق (قم، مرکزی، زنجان؟ نه — زنجان شد؛ ایلام، گلستان، هرمزگان، کرمانشاه، کهگیلویه و بویراحمد، سیستان و بلوچستان، خراسان شمالی).

## ۲۰۲۶-۱۲-۲۳ — بچ پایانی ورزش (نه‌استانی: قم/مرکزی/ایلام/گلستان/هرمزگان/کرمانشاه/کهگیلویه و بویراحمد/سیستان و بلوچستان/خراسان شمالی)
- ۱۱۷ باشگاه (۱۸ برتر/۱۶ آزادگان/۱ لیگ دو/۸۲ دیگر)، ۶۴۳ ردیف شهرستان-ورزش، ۱۰۸ شهرستان با ادعا، ۱۲ کاندیدا؛ محافظ سبز. ۲۷ فایل عمیق جدید؛ بیلدر +۱ باشگاه (دنا یاسوج؛ id ۱۱۷) +۲۱ بذر. با این بچ، فاز عمیق هر ۳۱ استان کامل است. راهنمای Docs افزوده شد.
- جهان: پورشیب (کاراته تیمی، سیروان)، فروغی (طلای المپیک توکیو)، قائمی (والیبال زیر ۱۹ جهان)، کیانوش رستمی (اسلام‌آباد غرب)، آذرشب (برنز دانشجویان جهان). مهدی طارمی متولد بوشهر است نه هرمزگان (به متولدین بوشهر افزوده شد). کاوه رضایی و شهاب کرمی `needs-check` (شهرستان تولد در منابع متضاد). اسلاگ همدان در سایت دست نخورده ماند.
- بعدی: بازبینی راستی‌آزمایی کامل کاتالوگ ورزش و تهیهٔ فهرست نهایی (بدون انتشار در سایت).

## ۲۰۲۶-۱۲-۲۳ — بازبینی راستی‌آزمایی کامل + فهرست نهایی ورزش
- فایل نهایی: `docs/new-goals/sports-final-list.md`. ۱۱۷ باشگاه، ۶۴۱ ردیف شهرستان-ورزش (۱۱۰ شهرستان)، ۳۵۰ ردیف عمیق (۳۲۳ تأییدشده / ۲۲ needs-check / ۵ no)، ۱۲ کاندیدا؛ محافظ سبز.
- اصلاحات: ۵ اسلاگ نامعتبر، حذف تکراری صباباتری از تهران، افزودن کوثر/داماش لرستان، یکدست‌سازی طرح ۸ فایل ورزشی قدیمی، ارتقای ۱۳ ردیف needs-check به تأییدشده (فروغی دهلران، حاجی‌پور فاروج، صمیمی فارسان، دهنوی مسجدسلیمان، مک‌وندی هفتکل و …)، سنگی = سوم المپیک پیشکسوتان سیدنی ۲۰۰۹.
- انتشار در سایت انجام نشد. گام بعدی: فقط در صورت دستور مالک، انتشار.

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


# نشست جاری — ۲۰۲۶-۱۲-۳۰ (09:30 UTC)

**هدف:** ادامهٔ آنالیز سایت `sarzaminaryan.ir` (site-audit): بستن فاز ۱ (Mapping نهایی ۱-د و آمار بدون قضاوت ۱-ه)؛ فاز ۲/۳ فقط با دستور صریح مالک.
**شاخه:** `arena/e86954b2-s-a-1` (منشعب از `main` در `bdc4945` — HEAD فعلی همان؛ درخت پاک)

## وضعیت تصحیح‌شده (09:30 UTC)
- هدر `SESSION-STATE.md` و این پرونده از شاخهٔ پیشین `arena/721202b0-s-a-1` به شاخهٔ واقعی اصلاح شد.
- ۱-د و ۱-ه انجام شد (`build_final_mapping.py` → Mapping ۶۲۲ سطر + `STATS-UNJUDGED.md`)؛ فاز ۱ بسته.
- G-01 (خزش HTML) دیگر شکاف نیست: خزش کامل ‏۷۶۴/۷۶۴‏ همه ‏200‏ در `data/site-audit/live/` موجود است (`crawl_meta.json` با `complete=true`).

## وضعیت تحویل‌گیری (راستی‌آزمایی‌شده 02:22 UTC)
- پوشهٔ Drive `1kYkiOCKmh8ppyVLeP9qIFxNUnlsIhR5k` عمومی/فقط‌خواندنی، ۳ آیتم ✅؛ کار فاز ۰/۱ روی شاخهٔ خواهر `arena/5c9c7631-s-a-1` (‏۷ کامیت، بدون PR) و روی `main` نیست؛ با اجازهٔ کامل مالک در همین نشست به این شاخه ادغام شد ✅.
- دادهٔ خزش HTML (G-01) در پوشهٔ منبع مالک نرسیده است 🟡 — شرط HANDOFF §۷ برای استخراج + Mapping نهایی (۱-د) + آمار بدون قضاوت (۱-ه) هنوز برقرار نیست؛ فاز ۲ ⛔.
- جزئیات و اعداد: `SESSION-STATE.md` (رکورد ۲۰۲۶-۱۲-۳۰)، `.memory/wiki/hot.md`، `pitfalls.md` ‏PIT-12.

## نشست قبلی — شاخهٔ خواهر `arena/5c9c7631-s-a-1` (پس از ادغام در این شاخه)
**هدف:** آنالیز صفر تا صد سایت `sarzaminaryan.ir`؛ فقط فاز ۰ و شروع فاز ۱ (جمع‌آوری، بدون قضاوت).
**شاخه:** `arena/5c9c7631-s-a-1`

## انجام‌شده
- فاز ۰ کامل + فاز ۱-الف (legacy: ۸ فایل) + فاز ۱-ج (GSC/درایو/اسکرین‌شات: ۵۵ جدول) + **گزارش PDF مالک: ۱۷ جدول** + **نسخهٔ کلین‌شدهٔ گزارش: ۶ جدول + QC + diff**.
- ابزارها: `build_legacy_inventory.py`، `crawl_site.py`، `ingest_gsc_exports.py`، `build_live_batch2.py`، `ingest_pdf_report.py`، `ingest_pdf_report_v2.py`.
- اسناد: `ROADMAP-0-100`، `PHASE-0`، `PHASE-1-collection-plan`، `PHASE-1-LIVE-BATCH2`، `PHASE-1-REPORT-2026-12-30`، `PHASE-1-REPORT-2026-12-30-v2`، `DATA-DICTIONARY`، `DATA-GAPS`، `LEGACY-QUALITY`، `README`.

## تحویل
- پوشهٔ Drive: https://drive.google.com/drive/folders/1kYkiOCKmh8ppyVLeP9qIFxNUnlsIhR5k (HANDOFF + zip ۱۵۱ فایل + MANIFEST)
- سند ادامه در مخزن: `docs/site-analysis/HANDOFF-2026-12-30.md`

## منتظر مالک
- G-01 خزش HTML (تنها شکاف بزرگ) · G-13 تاریخچهٔ بلندمدت GA4 · G-14/G-11 دادهٔ GSC از API.

## قواعد فعال
- فاز ۱ = فقط جمع‌آوری؛ بدون نمره/تشخیص/پیشنهاد. فاز ۲ شروع نمی‌شود.
- legacy و live هرگز ادغام نمی‌شوند؛ فقط mapping.
- هیچ حذفی بدون log + خلاصه + تأیید مالک (soft delete).


# نشست جاری — ۲۰۲۶-۱۲-۲۳ | **پوستهٔ 2.51.1 روی سایت زنده نصب شد؛ پوشهٔ `qwe` در درایو ساخته شد**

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

## قبلی — نشست جاری — ۲۰۲۶-۱۲-۲۲ | **پایهٔ هدف‌های جدید: دسته‌های رتبه‌بندی، ورزش و فوتبال + دادهٔ ۳۱ استان (پوستهٔ 2.51.0)**

- **درخواست مالک:** پایهٔ هدف‌های جدید (داده، نقشهٔ راه، دسته‌ها) آماده شود؛ مقاله‌ها بعداً نوشته شوند. قاعدهٔ تاریخ: دوره‌ای که منبعش هر ۳۱ استان را دارد (`DEC-20261222-01`).
- **انجام‌شده:** ۲ دستهٔ مادر و ۹ زیردسته (مدل v1.4، `inc/topics.php`، `topic-hub.php`)؛ بیکاری تابستان ۱۴۰۵؛ `content-catalog/new-goals/` شامل دادهٔ ۳۱ استان، منابع، ۶۰ موضوع و ۶۵ باشگاه؛ نقشهٔ راه `docs/new-goals/ROADMAP.md`؛ پوستهٔ `2.51.0`.
- **آزمون محلی:** `validate`، ۶۷ آزمون `irangeo`، `check_new_goals.py`، بیلد پوسته و ۵۳ از ۵۷ آزمون PHP سبز. چهار آزمون (`font-loading`، `guide-hub`، `internal-links`، `og-card`) پیش از این تغییرها هم در این محیط (php-wasm) اجرا نمی‌شدند؛ نتیجهٔ آن‌ها با CI است.
- **روی سایت زنده چیزی نصب یا منتشر نشده است.** قدم بعدی: بازبینی و ادغام PR، نصب `2.51.0`، سپس فاز ۱ (به‌روزرسانی ۷ مقالهٔ آماده به‌صورت پیش‌نویس).
- **فازهای باقی‌مانده از هدف‌های جدید:** ۶ فاز (۱ تا ۶).

# نشست جاری — ۲۰۲۶-۱۲-۲۰ — **WP Persian Extractor Stage 1–4 مرج و ZIP به‌روزرسانی تحویل شد؛ منتظر پرامپت Stage 5**

- **Merge:** commit محصول `5c06a47916f73e05d429071a57e66173cc0a0ef3`؛ PR #515 مرج و merge commit `5c060f089f44471d60b1ba3a4c021cf0ece09f1c` است. شاخهٔ کاری به `origin/main` fast-forward شد و ۳۸ فایل محصول در `main` وجود دارد. اجرای CI `50818597339` و `50818706486` هر دو `success` هستند.
- **ZIP نصبی:** [wp-persian-extractor-1.0.0.zip](https://drive.google.com/file/d/1RK_3k78XqreuPXTcAVTaMDiGnqvdaNh5/view?usp=drivesdk)، ID `1RK_3k78XqreuPXTcAVTaMDiGnqvdaNh5`؛ ۹۳۴ فایل/`17,058,077` بایت، SHA-256 `75bae5a8c1351a71208e8cf15176143c3404ee01a594ba7ca262262ffb071950`، MD5 `b663d7cde27afe6868f77a2f996a9b11`. فایل و checksum خصوصی‌اند و size/MD5/checksum تطبیق شده است. checksum ID `1utJL48nPYe5tN8xda6tE-1gDyqGrQtfA`.
- **QA بسته:** CRC و byte-identity همهٔ ۹۳۴ ورودی سبز؛ package smoke از ZIP استخراج‌شده `package_smoke_rc=0` با ۷۱۵ PHP token-parse، XLSX دو شیت، PDF معتبر و Vazirmatn بدون fallback. suite قبلی `suite_rc=0` بود ولی runner موقت آن در sandbox تازه موجود نبود؛ اجرای مجدد ادعا نمی‌شود.
- **منبع کامل:** سند نهایی ۳۲/۳۲ بلاک exact، `234,687` بایت، SHA-256 `1fe04d91ba7260661466bd066acb20536adc01285fde5bbc24d6319078f44252`؛ Drive ID `1y1oZgvcPGQhe_J0FcchCQBl5abFnPPi3` و checksum `1pHpOANPBUlZ3RcxnICBCY4QvsB15dDHM`.
- **رفتار محصول:** چهار فرمت، دو action تحلیل، ۱۱ metric، required-field merge، fallback انتخاب خالی، nonce/capability و نبود raw rows در preview transient حفظ شده است. vendor در Git نیست ولی داخل ZIP و قابل‌بازسازی از `composer.lock` است.
- **مرز گواه:** WordPress واقعی، نصب/فعال‌سازی، browser download، Excel rendering، Persian PDF visual shaping و `error_log` سایت هنوز verify نشده‌اند.
- **فرآیند:** هم‌ترازسازی shallow با backup و تطبیق hash ۹۴۸ فایل انجام شد؛ استفاده از `git reset --mixed` غیرمخرب برخلاف ترجیح «بدون reset» صریحاً در SESSION-STATE/log ثبت شده است.
- **قدم بعدی:** مالک پشتیبان بگیرد، ZIP را با جایگزینی نصب کند و افزونهٔ قدیمی را اول حذف نکند. سپس پرامپت **Stage 5 (REST API/امنیت)** را ارسال کند. Stage 5/6 شروع نشده‌اند.
- **remaining phases: 2** — Phase `10` و Phase `12` در نقشهٔ کلان؛ WP Persian Extractor `4/6` مرج و تحویل‌شده و **۲ مرحله باقی‌مانده (5 و 6)**.
---

# نشست قبلی — ۲۰۲۶-۱۲-۲۰ — **هیروهای مینیمال، به‌جز رتبه‌بندی (`2.50.30` نصب‌شده طبق گزارش مالک؛ QA مستقل باز)**

## به‌روزرسانی سایت زنده — ۲۰۲۶-۱۲-۲۰
- مالک گزارش کرد به‌روزرسانی قالب روی سایت زنده انجام شده است؛ آخرین نسخهٔ بسته‌بندی‌شده `sa-gp-child 2.50.30` است (پایه `2.50.29`). مشخصات و وضعیت انتشار در `docs/live-site/theme-2.50.30-live-status-2026-12-20.md` ثبت شد.
- این گزارش بر مبنای گفتهٔ مالک است؛ نسخه و ظاهر پس از نصب از این نشست مستقلاً پروب نشده و QA فنی/بصری باز است. اقدام بعدی: پروب فقط‌خواندنی نسخه و چند هیرو پس از مجوز/دسترسی.

## گزارش وضعیت محتوای سایت — مستندات تکمیل شد
- گزارش فارسی مبتنی بر شواهد در `docs/content-status-report-2026-12-20-fa.md` تهیه شد؛ شامل GSC تا ۱۷ دسامبر، Coverage تا ۱۴ دسامبر، ممیزی‌های محلی/بیرونی، اولویت‌ها و مسیر سنجش GA4/Bing.
- کانکتورهای Analytics و Bing در این نشست قابل دسترسی نبودند؛ اعداد زنده از آن‌ها ادعا نشده. هیچ تغییر سایت/تنظیم جمع‌آوری/انتشار در جریان تهیهٔ گزارش محتوا انجام نشد.
- تناقض‌های شمارش ۶۷۴/۶۷۶/۷۰۳ و مهلت snapshotها در گزارش پرچم‌گذاری شده‌اند؛ سه یافتهٔ P0 گزارش بیرونی نیازمند راستی‌آزمایی زنده‌اند.


- آخرین درخواست: هیروی صفحهٔ شهرستان در تصویر مرجع برای بخش‌های اصلی یکدست شود؛ حدود ۷۰٪ سفید با خاکستری روشن، زرد کهربایی و سرمه‌ای؛ مینیمال؛ `/rankings/` دست‌نخورده.
- فایل‌های تغییرکرده برای این درخواست: `wp-content/themes/sarzaminaryan-child/assets/css/m3.css`, `assets/css/m3.min.css`, `assets/home.css`, `tests/test-design-2026.php`. اصلاح ریسپانسیو قبلی نیز در `assets/css/child.css`/`.min.css` و `tests/test-responsive-overflow.php` در همان شاخه باقی است.
- دامنهٔ هیرو: آرشیوهای شهرستان/استان/دیدنی، جست‌وجو، هاب/مقالهٔ راهنما، صفحهٔ نخست، داشبورد نقشه و هاب چهره‌ها. مستثنا: هیروی اختصاصی رتبه‌بندی؛ هیروهای عکس‌محور صفحات تکی نگه داشته شدند.
- آزمون‌های اجراشده: `python3 tools/dev/minify-css.py --check` و `git diff --check` موفق. PHP CLI نصب نیست؛ آزمون‌های PHP و مرورگر/visual انجام نشده‌اند.
- نسخهٔ `2.50.30` و دلتا از `2.50.29` ساخته و در Drive آپلود شد؛ SHA-256 دلتا `a10186cebeaf935569a8fbd36162ea1d44971549ae05a33ec5c4958bb7e91633`، ZIP ID `1vTjiqkKG-X-RBsQbCleyUXwur4nA7nyw` و checksum ID `1eDdNzYzaRK4zwrHitvEU4t_NzDydCjfe`. مالک نصب روی سایت زنده را گزارش کرده؛ پروب مستقل نسخه/ظاهر پس از نصب در صف است.

---

# نشست جاری — ۲۰۲۶-۱۲-۱۹ — **چیپ‌های کلمه‌ای به‌جای کارت‌های کادردار (هم‌استانی + هاب شهرستان‌ها) — نسخه `2.50.28` و دلتا تحویل‌شده ✅ (منتظر نصب دستی مالک)**

## ۲۰۲۶-۱۲-۱۹ | **درخواست مالک (۳ اسکرین‌شات): مدل‌های کادردار ستونیِ نام شهرستان‌ها → مدل کلمه‌ای کوچک (نمونهٔ چیپ‌های صفحهٔ استان) — دلتای `2.50.27 → 2.50.28`**

- **درخواست:** «بخش‌های نام شهرستان‌های هم‌استانی و لیست شهرستان‌ها که نام هر کدام در کادر قرار گرفته، به صورت کوچک و کلمه‌ای تغییر کند؛ نمونهٔ همین مدل در سایت هست؛ مدل‌های کادردار ستونی به مدل کلمه‌ای تبدیل شوند.» — اسکرین‌شات‌ها: (۱) کارت‌های بزرگ «شهرستان‌های هم‌استانی و مقصدهای پیشنهادی بعدی» در صفحهٔ شهرستان، (۲) کارت‌های «شهرستان‌های استان X» با زیرنویس/فلش در هاب شهرستان‌ها، (۳) **نمونهٔ مرجع** = چیپ‌های فیلتر شهرستان‌های صفحهٔ استان (v2.50.1).
- **`single-city.php`:** گرید `grid-cols-1..4` با `<article sa-card-linked sa-reveal>` + زیرنویس «...مقصدهای نزدیک را ببینید» + `sa-stretched-link` حذف → `<ul class="flex flex-wrap gap-2 list-none" aria-label="شهرستان‌های هم‌استانی">` با چیپ‌های `inline-flex items-center px-3 py-1.5 rounded-lg bg-surface border border-line text-sm font-bold text-ink hover:bg-petrolSoft hover:text-petrol hover:border-petrol transition-colors` (دقیقاً کلاس‌های چیپ‌های صفحهٔ استان). پیشوند «شهرستان » با `preg_replace('/^شهرستان\s+/u','',$label)` حذف (fallback = کل label)؛ توضیح هر کارت حذف (قاعدهٔ v2.50.1 «فقط نام، بدون کاور و توضیح»)؛ `data-sa-relation` و `#neighbor-counties-section` (لینک پرش) دست‌نخورده. (ویرایش اول edit_file خورد چون تورفتگی‌ها نمی‌خواند → با python روی марکر `foreach ( $sa_siblings ...` جایگزین شد؛ مارکر `grid-cols-4` در فایل یکتا نبود!)
- **`archive-city.php`:** کارت‌های `sa-city-hub-chip` (`__main/__title/__sub/__arrow`) → `<div class="flex flex-wrap gap-2">` با `<a class="sa-city-hub-chip inline-flex items-center px-3 py-1.5 ... text-sm font-bold ...">` فقط با **نام خام** (`$sa_citem['name']` بدون «شهرستان »). **همهٔ `data-sa-hub-item`/`data-sa-item-region`/`data-sa-item-province`/`data-sa-hub-keywords` حفظ** (JS فیلتر `sa-2026.js:452-486` با `textContent`+keywords جست‌وجو می‌کند، `.hidden` می‌زند، `[data-sa-group-count]` را می‌شمارد)؛ زیرنویس قدیمی («مرکز استان X»/«استان X») به `title` آنکر رفت؛ `is-capital` باقی ماند.
- **`child.css`:** بلوک `.sa-city-hub-chip` (11374) از کارتِ گرادیان/سایه/فلش → حداقل: `min-inline-size:0; overflow-wrap:anywhere; text-decoration:none` + `.is-capital { border-color: rgb(var(--sa-brand)/.45); color: rgb(var(--sa-brand)); font-weight:800 }` — رنگ/فاصله از utility های `sa-2026.css` (لایهٔ ۲۱ بعد از child.css) می‌آید؛ ردهای `__main/__title/__sub/__arrow` حذف؛ reduced-motion (11536) `.sa-city-hub-chip` را نگه داشت. `child.min.css` بازتولید.
- **تست:** `test-design-2026.php` — assert قدیمی کارتِ stretched-link با دو assert تازه جایگزین شد (چیپ‌های هم‌استانی با `aria-label="<?php echo esc_attr( 'شهرستان‌های هم‌استانی' ); ?>"` + `data-sa-relation class="inline-flex...` و نبودِ stretched-link؛ و چیپ‌های archive-city با `class="sa-city-hub-chip inline-flex items-center px-3 py-1.5` + نبودِ `sa-city-hub-chip__sub` + بودِ `data-sa-hub-keywords=`). **درس:** assert باید متنِ منبعِ PHP را عیناً بگیرد (echo داخل attr) — اولین اجرا FAIL شد. ۵۲ PHP-WASM سبز / ۴ محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build`، `git apply --check` سبز. ( php-wasm وسط نشست دوباره پاک شد → نصب مجدد. )
- **نکته‌های دست‌نخورده:** «شهرهای هم‌استانی» بالای منابع (`template-tags.php:654` / test-sources-last) و آکاردئون بخش‌های شهرستان (`county-sections` / test-county-sections) جدا هستند و دست نخوردند؛ `archive-province` فقط `data-sa-hub-item` دارد (کلاس چیپ ندارد) ✓.
- **نسخه/ساخت:** `2.50.28` در پنج نقطهٔ نگهبان + هر ۴ رشتهٔ `theme.patch`؛ CHANGELOG تم (`## 2.50.28`) و ریشه ثبت شد؛ `baselines/2.50.28.json` (`599` فایل).
- **تحویل:** دلتا `deliverables/sa-delta-2.50.27-to-2.50.28.zip` (**۷ فایل**: `CHANGELOG.md`, `archive-city.php`, `assets/css/child.css`, `assets/css/child.min.css`, `functions.php`, `single-city.php`, `style.css`؛ **`328,834` B**، MD5 **`e00777e42ef4cd246d79b87cb57642c8`**، SHA-256 **`cfd00042e0fea9992fa9f011b3433d6570c28741465f0fd7b044d56dd8979999`**) در درایو **`1a8rxaqRQ5T65jbVCD34NfmjVwuCZl2oT`** آپلود و MD5-تأیید شد (`.sha256` `1NtRNgVEhqLEBOq0La6Oyzm5esDhz32pi`، `.md5` `1u2YmVyxsPkOEst8PCw-sjfCZQWpn7M2k`)؛ ZIP کامل `sa-gp-child-2.50.28.zip` (`28,726,251` B، SHA-256 **`a2dee40b66e606067ded00faab37c2a54f155915c928da97c95f26190d1c5df0`**، MD5 `26ea6a45f8e2a1a49331ff84859d051e`) درایو `18hYIlUzAv7NzzfE2PzL3-hb8dxWFO6ZI`؛ پوشهٔ دلتاها `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`.
- **نکات ادامه:** اگر مالک دلتای 2.50.27 را نصب نکرده، هر دو دلتا لازم است (2.50.27 حاوی m3 + inc/toc.php بود)؛ PR از شاخهٔ `arena/e34f795e-s-a-1` (از `e50e574`) به `main`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

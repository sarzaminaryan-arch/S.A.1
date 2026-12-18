# وضعیت انتشار `sa-gp-child 2.50.13` — فاز `7` (تکامل — پایانی)

- **تاریخ:** ۲۷ آذر ۱۴۰۵ / ۱۸ دسامبر ۲۰۲۶
- **وضعیت:** **✅ بسته — زنده و تأییدشده (`2026-12-18`) — ۸ از ۸ فاز فعال تکمیل شد** — PR **#495** (`4a79ae8fc769ba12f6e1fca72d3dc17feb7279a9`، `Build gates` **`50318723507`** و `Release child theme` **`50318723502`** سبز)؛ مالک دلتای `1fnwMGSn0ntqzW6HQW8oj3pzggOBrynyI` را نصب کرد و اجرای `wp-agent.yml` **`50319323175`** (`7793fe9`، نتیجه: `tools/wp-agent/results/20261218-p7-verify-2.50.13.json`) با `ok: true` سبز شد (`theme="2.50.13"`، به‌روزرسانی `sa_seo_title`/`sa_seo_description` برگهٔ `8227` با **`backup_id: 8242`**، پاک‌سازی کش LiteSpeed و **۱۵/۱۵ پروب HTTP `200`**). بازبینی زندهٔ ۸ نشانی/بخش با `fetch_page` نیز همهٔ قابلیت‌های فاز `7` و رفع هر ۴ نکتهٔ فاز `6` را تأیید کرد.
- **مبنای نسخه:** `sa-gp-child 2.50.12` (`tools/gp-release/baselines/2.50.12.json`، ۵۹۳ فایل) ← هدف **`sa-gp-child 2.50.13`** (`tools/gp-release/baselines/2.50.13.json`، **۵۹۳ فایل**).
- **تصمیم معماری مرتبط:** `DEC-20261218-07` (ادامهٔ کامل در معماری بدون‌پلاگین `DEC-20261217-01`/`07`؛ تمام محاسبه‌های آماری در پایتون خالص `irangeo/`؛ صفر دادهٔ ساختگی یا میان‌روش‌شناسی).

---

## ۱. بستهٔ تحویلی در گوگل‌درایو

| فیلد | مقدار |
|---|---|
| پوشهٔ مقصد | `رتبه بندی شهرهای ایران` (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`) |
| نام فایل | **`sa-delta-2.50.12-to-2.50.13.zip`** |
| شناسهٔ فایل (Drive ID) | `1fnwMGSn0ntqzW6HQW8oj3pzggOBrynyI` |
| پیوند مشاهده | https://drive.google.com/file/d/1fnwMGSn0ntqzW6HQW8oj3pzggOBrynyI/view?usp=drivesdk |
| پیوند دانلود مستقیم | https://drive.google.com/uc?id=1fnwMGSn0ntqzW6HQW8oj3pzggOBrynyI&export=download |
| حجم دقیق | **`364,417` بایت** (حدود ۳۵۵٫۹ کیلوبایت) |
| **SHA-256** | `7aaaf25396179af36d4d6e728daec29cb91908162f3c2db69605ef54934b06b5` |
| **MD5** (تطبیق با گوگل‌درایو ✅) | `41047505367a2e3ef927d31eb6c71a8f` |
| SHA-256 بستهٔ کامل `sa-gp-child-2.50.13.zip` (`28,579,470` B) | `93bdee1a77a16387abdefa01356f671ea60424b726c89db7e97084e1f41a8e40` |

### محتوای `manifest.json` (`7` فایل، بدون حذف)

| # | مسیر داخل `sa-gp-child` | وضعیت | توضیح |
|---|---|---|---|
| ۱ | `CHANGELOG.md` | تغییر | ثبت گزارش تغییرات نسخهٔ `2.50.13` (فاز `7` — تکامل) |
| ۲ | `assets/css/rankings.css` | تغییر | استایل‌های `.sa-rank-code` (خنثی برای محافظت از ارقام لاتین)، `.sa-rank__delta*`، `.sa-rank__peer-tag` و `.sa-rank-sis*` (کل بسته `190,319 B / 380 KB` — حاشیهٔ امن `198,801` B) |
| ۳ | `assets/js/rankings.js` | تغییر | افزودن `toFa()` و `initSisSliders()` برای بازمحاسبهٔ زندهٔ وزن‌های `SIS v1` صرفاً از امتیاز خوشه‌های پیش‌محاسبه‌شده (`method=min`، بدون `innerHTML`، با بازنشانی و کپی پیوند `#w=...`) |
| ۴ | `data/rankings-irangeo.php` | تغییر | بازتولید قطعی (`807,806` B، **`10` شاخص**، **`2,455` ردیف**، `diff = 0`): افزودن `sis` (`31` استان + `429` شهرستان)، `sis_meta`، `sis_clusters`، `peer_groups` (`19 × 429`) و `rank_delta` (`3 × 31`) + اصلاح متن تاریخ طبس به اسفند ۱۳۹۱ |
| ۵ | `functions.php` | تغییر | افزایش `SA_CHILD_VERSION` به `2.50.13` |
| ۶ | `inc/rankings.php` | تغییر | `SA_RANKINGS_DATA_UPDATED = 2026-12-18T14:40:00+00:00`؛ ادغام `sis_meta`/`sis_clusters`/`peer_groups`/`rank_delta`؛ توابع کمکی هم‌گروهی، تغییر رتبه و `sa_rankings_sis_builder_html()`؛ فیلتر `?peer=small|medium|large` (`noindex, follow`) و ستون «رتبه در هم‌گروه»؛ ستون «تغییر (۹۰←۹۵)»؛ افزودن `sis` به `$featured_keys`؛ افزودن بخش ۷ (SIS، هم‌گروه‌ها، تغییر رتبه و بازنگری ۹۰روزه) به `/rankings/methodology/`؛ ارتقای `Dataset` به ۲۵ شاخص؛ و رفع ۳ نکتهٔ فاز `6` (محافظت `<code>`، خوانش کشوری `population_share` و ترمیم `post_modified_gmt = 0000-00-00 00:00:00` در `sa_rankings_sitemap_lastmod()`) |
| ۷ | `style.css` | تغییر | افزایش `Version: 2.50.13` |

---

## ۲. پوشش ۶ محور فاز `7` (`03-ROADMAP.md` و سند ۰۳ §۶)

1. **شاخص ترکیبی سرزمین (`SIS v1` — `irangeo/engine/composite.py`، `irangeo/specs/sis.yaml`):**
   - **۶ خوشه با وزن رسمی `۲۰/۲۰/۲۰/۱۵/۱۵/۱۰`**، صرفاً از شاخص‌های رسمی و هم‌سال سرشماری ۱۳۹۵ (**صفر شمارش مضاعف**؛ ۱۵ شاخص یکتا در استان و ۱۲ شاخص در شهرستان؛ درجهٔ اطمینان `B` — ترکیبی معتبر):
     - بازار کار و اشتغال (`۲۰٪`): `unemployment_rate` (`asc`)، `graduate_unemployment_rate` (`asc`)، `participation_rate` (`desc`)
     - سواد و آموزش (`۲۰٪`): `literacy_rate` (`desc`)، `higher_education_share` (`desc`)
     - ساختار سنی و سن کار (`۲۰٪`): `working_age_share` (`desc`)، `dependency_ratio` (`asc`)
     - مشارکت و فرصت زنان (`۱۵٪`): `female_participation_rate` (`desc`)، `female_unemployment_rate` (`asc`)، `female_literacy_rate` (`desc`)
     - مقیاس و شهرنشینی (`۱۵٪`): `population` (`log_minmax`, `desc`)، `urban_share` (`desc`)
     - گسترهٔ سرزمینی (`۱۰٪`): `area_km2` (`log_minmax`, `desc`)، `county_count_1395` (`desc`)، `population_density` (`log_minmax`, `desc`) — فقط استان؛ در شهرستان پوشش وزنی **`۹۰٪ ≥ ۶۰٪`** با `۱۲ ≥ ۵` شاخص است و وزن ۵ خوشهٔ موجود طبق `Σ(wᵢ·cᵢ) / Σwᵢ` بازتوزیع می‌شود.
   - **نتایج کلیدی استان‌ها:** میانگین وزنی کشوری **`56.86`**؛ تهران `#1` (`83.97`)، فارس `#2` (`71.75`)، سمنان `#3` (`71.21`)، البرز `#4` (`69.61`)، اصفهان `#5` (`69.15`) ... چهارمحال و بختیاری `#30` (`28.25`)، سیستان و بلوچستان `#31` (`27.95`).
   - **نتایج کلیدی شهرستان‌ها:** میانگین وزنی کشوری **`61.68`**؛ کنگان `#1` (`85.60`)، تهران `#2` (`84.80`)، ابوموسی `#3` (`84.18`)، سمنان `#4` (`81.56`)، شیراز `#5` (`80.83`). توضیح شفاف دربارهٔ اثر جمعیت کارگری شهرستان‌های صنعتی/جزیره‌ای کم‌جمعیت و استفاده از فیلتر هم‌گروه در `/rankings/methodology/` درج شده است.
   - **شفافیت خوشه‌های آتی:** خوشه‌های گردشگری و میزبانی، طبیعت و محیط‌زیست، کشاورزی و منابع و کیفیت زندگی تا زمان تأیید منابع رسمی وارد نسخهٔ ۱ نشده‌اند.
   - **اسلایدر کاربر:** SSR-امن بدون JS؛ با JS بازمحاسبهٔ زنده با `#w=...` (بدون تغییر URL کانونیکال و بدون تماس با سرور).
2. **گروه‌های همتای جمعیتی (`peer_groups`):** `small` (`< 50k`): **`113`** · `medium` (`50k–200k`): **`228`** · `large` (`> 200k`): **`88`** (`= 429`). پیش‌محاسبه برای همهٔ **`19`** شاخص شهرستانی با `method=min` + فیلتر `?peer=` (`noindex, follow`) + ستون «رتبه در هم‌گروه» + برچسب درون کارت شهرستان.
3. **تغییر رتبه نسبت به دورهٔ پیشین (`rank_delta` — ۱۳۹۰ → ۱۳۹۵، هم‌تراز طبس):** مقایسهٔ رسمی و هم‌روش پایهٔ `75,149,669` (۱۳۹۰) در برابر `79,926,270` (۱۳۹۵) برای `population` (`۱۰` جابه‌جایی: هرمزگان و قم `▲ +2`، البرز/مازندران/یزد `▲ +1`، گیلان/آ.غربی/زنجان `▼ -1`، اردبیل/همدان `▼ -2`)، `population_density` (`۱۰` جابه‌جایی: بوشهر `▲ +3`) و `population_share` (`۱۰` جابه‌جایی). از مقایسهٔ میان‌روش‌شناسیِ `lfs_unemployment` یا فایل تأییدنشدهٔ LFS ۱۴۰۳ (`v0.1/ISSUES.md:54`) خودداری شده است.
4. **نسخهٔ جهانی Top-10:** به دلیل قانون طلایی «بدون منبع رسمی و سال، هیچ عددی منتشر نمی‌شود» و نبود دیتاست جهانی تأییدشده در مخزن، **موقّتاً موکول به تأیید منبع رسمی بین‌المللی توسط مالک** است و این موضوع صریحاً در `/rankings/methodology/` و خروجی `python3 -m irangeo report` (`deferred_pending_verified_source`) مستند شده است.
5. **پایش سلامت آفلاین:** افزودن `python3 -m irangeo report [--json] [--strict]` (`irangeo/scripts/monitor.py`) برای گزارش پوشش ۲۵ شاخص، تراز جمع کل، ۵۴ شهرستان جدید، `SIS v1`، هم‌گروه‌ها، تغییر رتبه و بودجهٔ حجم (`190,319 / 389,120 B`).
6. **برنامهٔ بازنگری ۹۰روزه:** تاریخ پایلوت **`2026-12-18`** ← **موعد بازنگری عمومی وزن‌های `SIS v1`: `2027-03-18` (۲۷ اسفند ۱۴۰۵)** (ثبت‌شده در `SIS_REVIEW_DATE_ISO`، `evolution_meta.json`، `sis.yaml`، `monitor.py`، پنل اسلایدر و `/rankings/methodology/`).

---

## ۳. رفع ۴ نکتهٔ ریز فاز `6` (`2.50.12`)

1. **`sa_content_fa_digits` روی ارقام لاتین:** قراردادن `jalilian/iran2016census`، `GPL-3.0`، `ODbL`، `UTF-8` و `SIS v1` داخل `<code class="sa-rank-code" dir="ltr">` (مستثنی در `inc/customizer.php:203`).
2. **تاریخ مصوبهٔ انتقال طبس:** یکدست‌سازی `irangeo/specs/population_growth_1390_1395.yaml` از «بهمن ۱۳۹۱» به **«اسفند ۱۳۹۱»** (مطابق مصوبهٔ ۲۲ اسفند ۱۳۹۱ هیئت وزیران) و بازتولید خروجی‌ها و `data/rankings-irangeo.php`.
3. **خوانش کشوری `population_share = 100%`:** در `sa_rankings_plain()` برای مقدار `>= 99.9` چاپ «یعنی مجموع سهم همهٔ ۳۱ استان دقیقاً برابر ۱۰۰ درصد جمعیت کل کشور در سرشماری ۱۳۹۵ است.» به‌جای «در این استان».
4. **انحراف `<lastmod>` سایت‌مپ (`17:40:59+00:00` برای برگهٔ `8239`):** ترمیم در `sa_rankings_sitemap_lastmod()` وقتی `post_modified_gmt` خالی یا `'0000-00-00 00:00:00'` باشد (محاسبهٔ UTC با `get_gmt_from_date()` یا بازگشت به `SA_RANKINGS_DATA_UPDATED`).

---

## ۴. آزمون‌های محلی اجراشده و سبز

- **`irangeo` (پایتون):** `unittest` **`26/26` سبز**؛ `python3 -m irangeo validate --check-build` (`build-evolution --check` + `export-php --check` + `diff` **`0` اختلاف در `10` شاخص و `2,455` ردیف** + `25` spec زنده)؛ `python3 -m irangeo report --strict` (`OK`)؛ `0` خط بالای ۱۰۰ کاراکتر (`E501`).
- **JS و PHP 8.3 WASM:** `node --check assets/js/rankings.js` سبز؛ `tests/test-rankings.php` (**`37,233` بررسی سبز** — شامل گاردهای `v2.50.13`)؛ `tests/test-rankings-lfs.php` (**`141` بررسی سبز**)؛ `tests/test-seo-coord-archive-fixes.php`، `tests/test-ai-visibility.php`، `tests/test-design-2026.php`، `tests/test-css-min.php`، `tests/test-agent-bridge.php` و بیش از ۲۰ تست مرتبط دیگر همگی سبز *(تست‌های نیازمند parent theme بیرون `/t` در CI گیت‌هاب با PHP-CLI اجرا می‌شوند)*.
- **سیاست‌ها و بیلد:** `py_compile`، `test_fa_lint.py`، `wp_agent.check_banned` روی `outbox/8227.seo-v25013.meta.json` (عنوان `43`، توضیح `139` کاراکتر، فارسی خالص، `0` خطا)، `test_live_write_policy.py` (`5/5`)، `test_memory_protocol.py` (`7/7`)، `test_no_array_cast.py`، `test_wp_agent_jobs.py`، `test_ci_coverage.py`، `test_workflow_safety.py` و `tools/gp-release/test_v01_and_build.py` (`baselines/2.50.13.json`، `593` فایل).

---

## ۵. دستورالعمل نصب و برنامهٔ بازگشت (Rollback)

1. فایل **`sa-delta-2.50.12-to-2.50.13.zip`** را از گوگل‌درایو دانلود کنید.
2. در پیشخوان وردپرس بروید به **`سرزمین آریان ← به‌روزرسانی پوسته`** (`wp-admin/admin.php?page=sa-gp-delta`) و فایل ZIP را نصب کنید.
3. در همین گفتگو بنویسید: **«نصب شد»** تا PR ادغام (در صورت تأیید CI)، کار `tools/wp-agent/jobs/20261218-p7-verify-2.50.13.json` اجرا و ۱۵ نشانی زنده تأیید شوند و **فاز `7` (آخرین فاز — `8/8`)** رسمی بسته شود.
4. **بازگشت فوری (Rollback):** کلیک روی دکمهٔ **«بازگردانی فایل‌ها»** در همان صفحه برای بازگرداندن هر ۷ فایل به `2.50.12`.

---

## ۶. گواه تأیید زنده (`2026-12-18`) و یادداشت‌های ریز برای بازنگری بعدی

- **ادغام و CI روی `main`:** PR **#495** ← `4a79ae8fc769ba12f6e1fca72d3dc17feb7279a9` (`2026-12-18T14:45:19Z`) · `Build gates` **`50318723507`** (`success`) · `Release child theme` **`50318723502`** (`success`).
- **اجرای `wp-agent.yml`:** شناسه **`50319323175`** (`14:49:16Z → 14:49:56Z`، کامیت نتیجه `7793fe9` در `tools/wp-agent/results/20261218-p7-verify-2.50.13.json`) — **`ok: true`**:
  - `ping`: `theme="2.50.13"`
  - `update` برگهٔ `8227`: **`backup_id: 8242`** (`sa_seo_title` و `sa_seo_description` فارسی ۱۳۹ کاراکتری)
  - `cache-purge`: `all`
  - **`15/15` پروب HTTP `200`:** `Dataset` **منحصراً** روی `/rankings/`؛ هر ۶ نشانی فیلترشده (`sis` استان/شهرستان، `peer=small/large`، `population`، `population_density`) با `follow, noindex` و `canonical=/rankings/` و `ds=False`؛ هر دو CSV `sis` بدون کش (`province`: `7,499` B، `county`: `107,598` B)؛ `/rankings/methodology/`، `/province/tehran/`، `/city/shiraz/`، `/` و `style.css` (`1,983` B) همگی `200`.
- **بازبینی زنده (`fetch_page`):**
  - `/rankings/?level=province&indicator=sis`: ۳۱ استان، تهران `#1` (`۸۴٫۰`)، فارس `#2` (`۷۱٫۸`)، سمنان `#3` (`۷۱٫۲`)، سیستان و بلوچستان `#31` (`۲۸٫۰`)، ۶ خوشه `۲۰/۲۰/۲۰/۱۵/۱۵/۱۰` و موعد `۲۷ اسفند ۱۴۰۵`.
  - `/rankings/?level=county&indicator=sis&peer=small`: ۱۱۳ شهرستان، بازتوزیع وزن `۲۲/۲۲/۲۲/۱۷/۱۷٪` («گسترهٔ سرزمینی: موجود در استان»)، ستون «رتبه در هم‌گروه» (ابوموسی `#3` کل / `#1` هم‌گروه `۸۴٫۲`).
  - `/rankings/?level=province&indicator=population` و `population_density` و `population_share`: ستون `تغییر (۹۰←۹۵)` دقیق (هرمزگان/قم `▲ ۲`، بوشهر تراکم `▲ ۳`)، لینک `` `jalilian/iran2016census` `` و `` `GPL-3.0` `` با ارقام لاتین حفظ‌شده.
  - `/rankings/methodology/` (هر ۳ بخش): ۲۵ شاخص (`۱۴+۱+۱۰`)، نسخه `۲.۵۰.۱۳`، بخش ۶ (`GPL-3.0`/`ODbL`/`UTF-8`)، بخش ۷ کامل `SIS v1` + موعد `۲۷ اسفند ۱۴۰۵` (`2027-03-18`)، تاریخ **اسفند ۱۳۹۱** طبس (در §۴ و تعریف رشد جمعیت)، و خوانش کشوری صحیح `population_share = 100.00%`.
  - `/wp-sitemap-posts-page-1.xml`: هر دو `/rankings/` و `/rankings/methodology/` با **`2026-12-18T14:40:00+00:00`** (رفع کامل انحراف `17:40:59+00:00`).
- **یادداشت‌های بسیار کوچکِ غیرمسدودکننده (برای بستهٔ بعدی یا بازنگری `۲۷ اسفند ۱۴۰۵`، بدون نیاز به دلتای فوری):**
  1. در نمای فیلترشدهٔ شهرستان `SIS` (`?level=county&indicator=sis&peer=small`)، کارت خلاصهٔ بالا «رقم کشوری» را `۵۶٫۹` (میانگین وزنی استان‌ها از `national_value`) و بیشینه/کمینه را از کل ۴۲۹ شهرستان (`کنگان ۸۵٫۶` / `کوهرنگ ۱۲٫۵`) نشان می‌دهد (به‌جای میانگین وزنی شهرستان‌ها `۶۱٫۷` و بیشینه/کمینهٔ همان گروه `small`).
  2. در `/rankings/methodology/` دو نمونهٔ ظاهری بسیار جزئی بدون تاثیر روی لینک‌ها: در §۸ پرسش ۴ `UTF-۸` و در عنوان تعریف `SIS v۱` رقم توسط `sa_content_fa_digits` فارسی شده است (قابل پوشش با `<code class="sa-rank-code" dir="ltr">` در انتشار بعدی).


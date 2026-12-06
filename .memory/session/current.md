# انتشار زندهٔ موج بیست‌وسوم `w23` — ۲۷۵/۴۸۳ زنده (۲۰۲۶-۱۲-۰۶)

- **PR #376 ادغام** (`3bde7df`) پس از سبزشدن سه گیت؛ `Build gates` روی `main` (`47654115168`) سبز شد و کار `tools/wp-agent/jobs/20261206-w23-publish.json` در اجرای `47654628523` با موفقیت اجرا شد: ۲۰/۲۰ `status: publish`، پشتیبان‌های `7400`–`7438`.
- **گام‌های ۲۲ و ۲۳ جا افتاده بود:** پروندهٔ `w23` هنگام ساخت `cache-purge` و `probe` نداشت (قالب `w22` بود ولی دو گام آخر کپی نشده بود). PR #377 آن‌ها را افزود، اما اجرای دوباره با `Result already exists; do not rerun the job` رد شد — **نام کار باید یکتا باشد**. PR #378 کار جداگانهٔ `20261206-w23-verify.json` را ساخت و در اجرای `47657136883` اجرا شد: `cache-purge` ۲۰ شناسه + `probe` زنده **۲۰/۲۰ `200`** با `index, follow` و `h1=1`.
- **ریلیز:** `county-wave-release.yml -f wave=w23` (اجرای `47657323753`) تگ `county-wave-w23` را با **۲۲ دارایی** (۲۰ ZIP + `REPORT.md` + `manifest.json`) منتشر کرد.
- **شمار زنده:** **۲۷۵ از ۴۸۳** (`w01`–`w23`)؛ مانده **۲۰۸**؛ موج بعدی `w24`.

# وضعیت جاری نشست — موج بیست‌وسوم (`w23`) ساخته و ۲۰/۲۰ سبز؛ آمادهٔ انتشار

- **شاخهٔ کاری:** `arena/fd9d9d79-s-a-1`
- **تاریخ:** `2026-12-06` (`۱۴۰۵/۰۹/۱۶`)
- **وضعیت صف موجی:** `275/483` پس از انتشار `w23` (ردیف‌های `256`–`275`، `rask` تا `siahkal`)؛ مانده `208` (موج بعدی `w24`). در `county-waves.json` هر ۲۰ رکورد `delivered: true` و `w23.status = delivered` است؛ انتشار زنده هنوز اجرا نشده.
- **تکرار ۸واژه‌ای بین‌صفحه‌ای (دستاورد این موج):** از **۶۱۸ جمله در ۲۱۱ خوشه** به **۰ خوشه**؛ هیچ جفتی بالای `4` نیست و جملهٔ دقیقاً تکراری بین صفحه‌ها صفر است. چهار پاس ابزار `w23_uniq.py` (`w23u_a/b/c/d`) با `MISS`-sweep و یکتاسازی `*_list`ها لازم شد.
- **درس اصلی:** بازنویسی تک‌جمله‌ای کافی نیست؛ شینگل روی متن پاراگراف حساب می‌شود و گذرِ مرزی جمله‌ها هم شینگل می‌سازد — پاراگراف را کامل از نو بنویس و ابزار `replace_src/wave_overlap.py` را قبل از PR اجرا کن (CI `--corpus` ندارد).
- **نگهبان‌ها:** `selected_template_filter.py` ۲۰/۲۰ PASS · `check_template.py` ۲۰/۲۰ · `fa_lint.py` ۲۰ فایل/۰ ایراد · `prose_guard` ۲۰/۲۰ بی‌ایراد. واژه‌ها `1391`–`1778`.

## آمادگی موج `w24` (بررسی‌شده در همین نشست)

موج `w24` = ردیف‌های `276`–`295`: `tonekabon`, `zabol`, `khodabandeh`, `shahreza`, `bandar-lengeh`, `baneh`, `osku`, `ahar`, `mobarakeh`, `meshgin-shahr`, `qeshm`, `shirvan`, `eslamabad-e-gharb`, `ghorveh`, `bandar-e-anzali`, `khaf`, `piranshahr`, `shadegan`, `zarand`, `shabestar`.

- **۹ اسلاگ هیچ داده‌ای ندارند:** `tonekabon`, `zabol`, `khodabandeh`, `osku`, `shirvan`, `bandar-e-anzali`, `khaf`, `piranshahr`, `shabestar`.
- **۱۱ اسلاگ بستهٔ کهنهٔ نسل قدیم دارند و از قالب امروز رد می‌شوند** (۱۱ تا ۳۱ خطای FAIL هر یک: تیترهای H2 مو‌به‌مو، بخش `modern` غایب، کف واژه): `shahreza`, `bandar-lengeh`, `baneh`, `ahar`, `mobarakeh`, `meshgin-shahr`, `qeshm`, `eslamabad-e-gharb`, `ghorveh`, `shadegan`, `zarand`. → هیچ‌کدام قابل استفادهٔ مستقیم نیستند؛ هر ۲۰ باید مثل `w23` از صفر ساخته شوند.
- **نکتهٔ مهم:** `qeshm`, `bandar-lengeh`, `bandar-e-anzali` پرجستجو هستند؛ اولویت کیفیت پژوهش برایشان بالاتر است.

## روش تأییدشدهٔ ساخت یک موج (خلاصهٔ عملی `w23`)

۱) داده از صفر: `replace_src/w23_a.py` … `w23_d.py` سبک — هر بخش ۴–۵ پاراگراف ۳۵–۴۵ واژه‌ای، جمعاً ۱۵۰۰–۱۷۰۰ واژه (پیش از بیلد، تا پاس سوم لازم نشود).
۲) هر پاراگراف از **واقعیت همان شهرستان** (نام روستا، ساز، ماه، محصول، رقم) — نه از قالب استان.
۳) بیلد: `python3 replace_src/county_page.py <slug>`
۴) سنجهٔ بین‌صفحه‌ای: `python3 tools/wp-agent/replace_src/wave_overlap.py w24` + فهرست خوشه‌ها ← بازنویسی با `w23_uniq.py`/`w24u_*.py` (پاراگراف کامل، نه جمله).
۵) چهار گیت: فیلتر `--outbox`، `check_template.py`، `fa_lint.py`، `prose_guard.check`.
۶) کار انتشار با **نام یکتا** + `cache-purge` + `probe` از همان ابتدا (درسِ `w23`).

## خروجی‌های موج `w23` (۲۰/۲۰ PASS)

- ۲۰ داده: `tools/wp-agent/replace_src/data/<slug>.json` (ساخته‌شده با `w23_a.py` … `w23_d.py`؛ بازنویسی‌ها با `w23u_a/b/c/d.py`).
- ۲۰ بستهٔ کامپایل‌شده: `tools/wp-agent/outbox/20261117-replace-<slug>/<slug>-<id>.{html,json,meta.json}`.
- پروندهٔ انتشار: `tools/wp-agent/jobs/20261206-w23-publish.json` (`ping` + ۲۰ `update`).
- ابزار سنجش: `tools/wp-agent/replace_src/wave_overlap.py`.
- دفترچهٔ درس‌ها: `docs/live-site/RUNBOOK-w23-plus-2026-12-06.md` بخش ۱۷.

# وضعیت جاری نشست — موج بیست‌ودوم (`w22`) منتشر شد؛ `255/483` زنده (`w01`–`w22`)

- **شاخهٔ کاری:** `arena/fd9d9d79-s-a-1`
- **تاریخ:** `2026-12-06` (`۱۴۰۵/۰۹/۱۶`)
- **وضعیت صف موجی:** **`255/483` روی سایت زنده** — موج `w22` (ردیف‌های `236`–`255`، `khorrambid` تا `abumusa`) در اجرای `47647364300` با مسیر A منتشر شد (پشتیبان‌های `7360`–`7398`، `probe` ۲۰/۲۰ `200` با `index, follow`). مانده: `228` (موج بعدی `w23`).
- **بازنویسی ضدتکرار (نکتهٔ کلیدی این موج):** هم‌پوشانی ۸واژه‌ای صفحه‌به‌صفحه از حداکثر `207` (و میانگین بالا) به حداکثر `6` رسید؛ سقف موج منتشرشدهٔ `w21` برابر `4` بود. حدود ۷۰ جمله/بند مشترک (اقلیم، تاریخ صفوی-قاجار، موسیقی، کوچ ایل، آبگرم، سفره، اقامت، جمعیت، فهرست‌های غذا) به متن اختصاصی هر شهرستان بدل شد.
- **هشدار ابزار:** اسکریپت حذف بندهای تکراری اگر بدون محدودکردن به لیست‌های بخش‌ها اجرا شود، خطوط `sources` (عنوان/سازمان/نشانی) را هم حذف می‌کند و `src()` می‌شکند؛ در این نشست آسیب دید و با بازسازی از `data/<slug>.json` ترمیم شد. همیشه فقط داخل `intro/map/history/people/economy/stay/food/*_list/faq` حذف کن.

## خروجی‌های موج `w22` (۲۰/۲۰ PASS)

- ۲۰ بریف: `docs/live-site/briefs/<slug>.md` (۱۴ خط، همان قالب `abyek.md`).
- ۲۰ داده: `tools/wp-agent/replace_src/data/<slug>.json` (ساخته‌شده با `w22_a/b/c.py`).
- ۲۰ بستهٔ کامپایل‌شده: `tools/wp-agent/outbox/20261117-replace-<slug>/` — واژه‌ها `1431`–`1690`.
- پروندهٔ انتشار: `tools/wp-agent/jobs/20261206-w22-publish.json` (`23` گام: `ping` + `20 update` + `cache-purge` + `probe`).
- نگهبان‌ها: `check_template.py` **۲۰/۲۰ conform** (صفر منبع ویکی‌پدیا) · `fa_lint.py` **۶۰ فایل، ۰ ایراد** · `prose_guard.py` **۲۰/۲۰ `ok=True, score=0`** · `selected_template_filter.py` **۲۰/۲۰ PASS**.
- فهرست موج: `tools/wp-agent/data/county-waves.json` (`w22` → `delivered`, `delivered=255`, `remaining=228`) و `docs/live-site/county-rewrite-waves.md`.

## خلاصهٔ آماده‌سازی موج `w21` (۲۰/۲۰ PASS آفلاین)

- **۲۰ شهرستان `w21`:** `abyek` (`356`), `fuman` (`462`), `sarpol-e-zahab` (`421`), `joybar` (`538`), `selseleh` (`520`), `ramsar` (`539`), `pol-e-dokhtar` (`522`), `dalgan` (`316`), `fahraj` (`501`), `mehr` (`341`), `freydunkenar` (`540`), `jask` (`642`), `khamir` (`647`), `miandorud` (`541`), `kharameh` (`342`), `gerash` (`343`), `abbasabad` (`542`), `mehriz` (`1939`), `abarkuh` (`1940`), `parsian` (`646`).
- **گاردها و فیلترها:** `check_template.py` = ۲۰/۲۰ OK (صفر منبع ویکی‌پدیا)، `selected_template_filter.py` روی خروجی زندهٔ سایت = ۲۰/۲۰ PASS (`fails=0`, `warns=0`, صفر تکرار ۸واژه‌ای `<p>`) و `prose_guard.py` = ۲۰/۲۰ `ok=True`.
- **پروندهٔ انتشار مسیر A:** `tools/wp-agent/jobs/20261206-w21-publish.json` (آمادهٔ اجرا پس از ادغام در `main` و سبز شدن `Build gates`؛ هیچ نوشتن زنده‌ای در این نشست انجام نشده است).

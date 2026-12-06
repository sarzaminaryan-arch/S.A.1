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

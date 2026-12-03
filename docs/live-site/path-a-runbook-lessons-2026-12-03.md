# درس‌ها، تله‌ها و راهنمای رفع سریع خطای انتشار مستقیم (مسیر A — ۱۴۰۵/۰۹/۱۳)

این سند حاصل اجرای واقعی موج‌های `w01` و `w02` (۲۰ شهرستان) و خطاهای رخ‌داده در مسیر `Build gates` ← `wp-agent.yml` ← سایت زنده است تا هر نشست تازه در صورت تکرار خطا، بلافاصله علت و راه‌حل دقیق را پیدا کند.

---

## ۱. جدول تشخیص سریع خطاها (خطا ← علت ← راه‌حل فوری)

| علامت یا متن خطا | علت ریشه‌ای | راه‌حل قطعی |
|---|---|---|
| `HTTP 404` / `sa_agent_no_ready_article` در `wp-agent.yml` (مانند run `47024378804`) | گذاشتن `"sync_ready_article": true` در فایل job باعث می‌شود `sa_agent_resolve_ready_sync_args()` در `inc/agent-bridge.php` فقط پوشهٔ `ready-articles/` داخل قالب را بخواند و `content_file` / `meta_file` / `fields` ارسالی از `outbox` را نادیده بگیرد. | در کارهای مستقیم `outbox` هرگز `"sync_ready_article": true` نگذارید. فقط `content_file`، `meta_file`، `excerpt`، `expected_slug` و `owner_approved_live_edit: true` بدهید. |
| اجرای دوبارهٔ `wp-agent.yml` بدون اجرای گام‌ها رد می‌شود (skip) | وجود فایل نتیجه در `tools/wp-agent/results/<job-name>.json` باعث می‌شود runner کار را «قبلاً انجام‌شده» بشمارد و رد کند. | پس از هر خطای شکست‌خورده در یک job، فایل تازه با نام جدید بسازید (مثلاً `20261203-w02-publish.json` به‌جای `20261203-w02-updates.json`). |
| `Build gate waiting; production is blocked for <sha>` در `Verify build gates` با وجود سبز شدن `workflow_dispatch` (مانند run `47026728407`) | (۱) کمیت‌هایی که `wp-agent.yml` با `GITHUB_TOKEN` روی `main` می‌فرستد، گردش‌کار `push` را فعال نمی‌کنند. (۲) `tools/wp-agent/check_build_gate.py` صراحتاً شرط `event == 'push'` و `head_branch == 'main'` دارد و اجرای دستی `workflow_dispatch`ِ `build-gates.yml` را قبول نمی‌کند. | برای باز کردن قفل `main` پس از کمیت ربات، حتماً تغییر بعدی (مثل به‌روزرسانی `.memory/wiki/` یا `.agent/STATUS.md`) را از شاخهٔ کاری با **PR روی `main` ادغام کنید** تا یک `Build gates` واقعی با رویداد `push` روی `HEAD` جدید `main` سبز شود؛ سپس `wp-agent.yml` را اجرا کنید. |
| `HTTP 409` / `sa_agent_nothing` در `wp-agent.yml` | همهٔ فیلدهای ارسالی با وضعیت فعلی پست زنده یکسان بوده‌اند. | پیش از dispatch مطمئن شوید محتوا یا متای تازه واقعاً با صفحهٔ زنده تفاوت دارد. |
| رد شدن به دلیل عدم تطابق `expected_modified_gmt` | فیلد `date_modified` در `google_drive/live-articles-*.json` به‌وقت محلی ایران (`+03:30`) است، نه `modified_gmt` (UTC) وردپرس. | هرگز `date_modified` فایل Drive را مستقیماً در `expected_modified_gmt` نگذارید؛ `wp_agent.py update` خودش پیش از `POST` مقدار `modified_gmt` زنده را می‌خواند. |
| `FileNotFoundError: google_drive/live-articles-*.json` یا هشدار «فهرست جاذبه‌های کهنه» | پوشهٔ `google_drive/` در `.gitignore` است و با reset/snapshot سندباکس پاک می‌شود. | فایل `live-articles-20261202-220740.json` (ID: `1LOYEKTzcAwduQXcmweAZvdvbVAzZtj6R` در پوشهٔ `1QShm-cziEFK-8b2KsyhXx2NmIQYLgQ-x`) را با `google_drive:download_file` دوباره بگیرید. همیشه `--corpus` یا `--live` بدهید تا ۹۳ جاذبه خوانده شود (نه رجیستری ۳۹تایی ۱۹ آبان). |
| `[FAIL] عدد ریز` با `<sup class="sa-cite">` | قراردادن `"sources": [...]` داخل پاراگراف‌های `replace_src/data/*.json` تگ `<sup class="sa-cite">` تولید می‌کند. | همهٔ پاراگراف‌ها در `data/*.json` را **رشتهٔ ساده** بنویسید و ۲–۳ منبع را فقط در `"sources": {...}` بالای فایل قرار دهید. |
| خطای کاذب ASCII در `fa_lint.py` روی `data/*.json` | `replace_src/data/*.json` دارای نامک‌های لاتین همسایه‌ها (`saman - شمال`) و کلیدهای متاست. | `fa_lint.py` را فقط روی HTML تولیدشدهٔ `outbox/*/*.html` و `fa_lint.scan_meta` را روی `.meta.json` اجرا کنید. |
| `[FAIL] نگهبان متا` در `sa_cty_distance_center` یا `sa_city_latitude` یا `sa_schema_sameas` | متن توصیفی در `sa_cty_distance_center` (کارت هویت همه‌چیز جز رقم را پاک می‌کند و چند عدد را به هم می‌چسباند)، مختصات متنی به‌جای اعشاری (مثل خرم‌آباد)، یا `sa_schema_sameas` استان به‌جای شهرستان (مثل خرم‌آباد و ساری). | `sa_cty_distance_center` فقط رقم خالی یا تهی؛ `sa_city_latitude`/`longitude` فقط عدد اعشاری بازهٔ ایران؛ `sa_schema_sameas` فقط نشانی ویکی‌مدیا/ویکی‌پدیای **خود شهرستان**. |
| عدم تطابق اسلاگ زنده و رجیستری (مثل `ilam` در برابر `ilam-city`) | ۸ شهرستان بین `counties.php` و وردپرس زنده نامک متفاوت دارند (`tehran` / `tehran-city`، `ilam` / `ilam-city`، `semnan` / `semnan-city`، `ardabil` / `ardabil-city`، `zanjan` / `zanjan-city` و …). | در `replace_src/data/<slug>.json` و `expected_slug` فایل job همیشه **اسلاگ دقیقِ زنده** (از `live-articles-*.json`) را بگذارید، نه پسوند `-city` رجیستری را. |
| «باز کردن ZIP ممکن نشد؛ دسترسی به فایل‌سیستم امکان‌پذیر نیست» در پیشخوان | محدودیت فایل‌سیستم هاست اشتراکی هنگام استخراج ZIP توسط `county-import.php` (در موج `w01` برای هر ۱۰ فایل رخ داد). | از مسیر **A** (`wp-agent.yml` روی `main`) مستقیم منتشر کنید؛ مسیر پیش‌فرض و بدون نیاز به آپلود ZIP است. |

---

## ۲. واژگان و الگوهای ممنوعِ پرخطا (تله‌های `prose_guard` و `agent-bridge.php`)

- **واژگان ممنوعه در متن و متا:** «باید»، «نباید»، «انجام شود»، «لازم است»، «در حال ساخت»، «در حال تکمیل»، «نیازمند تکمیل»، «نیازمند بررسی»، «نامشخص»، «ثبت نشده»، «عددهای شهرستان این است: …».
- **نشانه‌گذاری و پانویس ممنوعه:** هر `<sup class="sa-cite">`، هر پیوند بیرونی داخل بدنه، جدول، و چسباندن `</a>` بلافاصله پیش از `،` یا `.` (بین لینک و ویرگول/نقطه فاصله یا جملهٔ کامل بگذارید).
- **بخش `sources`:** دقیقاً ۲ یا ۳ خط، عنوانِ کامل صفحه (نه اسم دامنه/رسانه، ≥۱۲ نویسه)، نشانی دقیق صفحه (فقط دامنه رد می‌شود)، حداقل ۲ دامنهٔ مستقل، حداکثر ۱ ویکی‌پدیا، بدون گوگل‌مپ.
- **قانون یکتایی بین مقالات (۸واژه‌ای):** حتی ۲ عبارت ۸واژه‌ای مشترک بین دو صفحه در `--corpus` باعث `FAIL تکرار` می‌شود (مراقب جمله‌های ثابت مثل «بهترین زمان سفر … است» و «دسترسی جاده‌ای است» باشید). همیشه هم با `--corpus` کامل و هم بین ۱۰ فایل همان موج آزمون شینگل ۸واژه‌ای بگیرید.

---

## ۳. تله‌های محیط سندباکس و ابزارهای خط فرمان

1. **خط فرمان `gh run list`:** پرچم `--event` ندارد؛ برای فیلتر از `--jq` استفاده کنید:
   `gh run list --workflow build-gates.yml --branch main --limit 5 --json databaseId,event,headSha -q '[.[] | select(.event=="push")][0].databaseId'`
2. **نبود باینری‌ها در سندباکس:** در سندباکس دسترسی شبکه به `sarzaminaryan.ir` بسته است و `bs4`، `pytest`، `fontTools`، `PIL` و `@php-wasm/universal` نصب نیستند. تست‌های پایتونِ `tools/wp-agent/test_*.py` و `tools/{live-site,ops,photos,question-bank}/test_*.py` را محلی و تست‌های PHP/pytest را در `Build gates` گیت‌هاب بررسی کنید.
3. **`changed_counties.py` بیرون از CI:** اجرای `tools/wp-agent/changed_counties.py --base origin/main` بدون متغیر `EVENT_NAME` گیت‌هاب خطای `KeyError` می‌دهد.
4. **لغو خودکار `Build gates` در push و PR سریع:** اگر هم‌زمان با push یک PR باز شود، concurrency گیت‌هاب اجرای قبلی را cancel می‌کند؛ همیشه اجرای نهایی روی `main` پس از merge را watch کنید.
5. **چک‌لیست پیش از ساخت و اجرای یک موج مسیر A:**
   1. دانلود یا بررسی وجود `google_drive/live-articles-*.json`.
   2. استخراج `wp_id`، `slug` زنده، `title` زنده، `sa_province_id`، اسلاگ استان، جاذبه‌های زندهٔ همان شهرستان، مختصات اعشاری و `sa_schema_sameas`.
   3. پژوهش تازه (سرشماری ۱۳۹۵ + تقسیمات + خبرها/تحولات ۱۴۰۴–۱۴۰۵ + کمبودها/هشدارها/بیمارستان/اقامت + نظر مسافران) و نگارش بریف + `data/<slug>.json`.
   4. ساخت با `county_page.py` و پاس کردن ۵ گارد: `check_template.py` + `selected_template_filter.py --meta --corpus` + `fa_lint.py` (HTML + `scan_meta`) + `wp_agent.check_banned`/`check_county_shape` + همپوشانی ۸واژه‌ای درون‌موجی (`0` جفت).
   5. ساخت `tools/wp-agent/jobs/YYYYMMDD-wNN-publish.json` **بدون** `sync_ready_article` و **با** `excerpt`، `expected_slug`، `owner_approved_live_edit: true`، `retry_attempts: 5`، `retry_delays: [5, 10, 20, 40]`، `rollback_on_fail: true`، `cache-purge`، `probe`.
   6. آزمون `test_*.py` + `git diff --check` ← PR به `main` ← ادغام ← watch `Build gates` (`event == 'push'`) ← `gh workflow run wp-agent.yml --ref main -f job=... -f live_write_ack=path-a-direct-publish`.
   7. `git fetch && git merge --ff-only origin/main` و بررسی `results/...json` (هر ۱۰ صفحه `200`، `index, follow`، `h1=1`، `map` باز، پشتیبان ثبت‌شده).

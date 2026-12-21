# راهنمای راه‌اندازی گزارش‌گیری خودکار آنالیتیکس (GSC، GA4 و Bing)

گردش‌کار `.github/workflows/collect.yml` و اسکریپت `scripts/collect.py` هر دوشنبه ساعت `04:30 UTC` (و با اجرای دستی `workflow_dispatch`) گزارش‌های ۲۸ روز اخیر (تا ۳ روز قبل، به وقت UTC) را به‌صورت **فقط‌خواندنی** جمع‌آوری و در Artifact با نام `site-reports-<run_id>` (نگهداری ۳۰ روزه) ذخیره می‌کنند.

---

## ۱. تنظیم Secrets در گیت‌هاب

مسیر: **Settings → Secrets and variables → Actions → New repository secret**

| نام Secret | منبع | مثال / توضیح |
|---|---|---|
| `GOOGLE_SERVICE_ACCOUNT_JSON` | GSC و GA4 | کل محتوای فایل JSON کلید سرویس‌اکانت گوگل (**توصیه:** یک‌خطی/minified یا کدگذاری‌شده با `base64` تا ماسک‌کنندهٔ لاگ گیت‌هاب روی خطوط جداگانه مثل `{` یا `}` دچار مشکل نشود). اسکریپت هر دو قالب JSON خام و `base64` را می‌پذیرد. |
| `GOOGLE_OAUTH_CLIENT_ID` + `GOOGLE_OAUTH_CLIENT_SECRET` + `GOOGLE_OAUTH_REFRESH_TOKEN` | GSC و GA4 (جایگزین) | اگر این سه Secret از قبل در مخزن دیگری (مثلاً `site-reporting`) تنظیم شده‌اند، عین مقادیرشان باید در **همین مخزن** هم ثبت شوند؛ اسکریپت اگر JSON سرویس‌اکانت خالی باشد ولی هر سه OAuth کامل باشند، از همان‌ها استفاده می‌کند. اگر هر دو روش کامل باشند، Service Account اولویت دارد. |
| `GSC_SITE_URL` | GSC | نشانی پراپرتی در Search Console؛ مثلاً `sc-domain:sarzaminaryan.ir` یا `https://sarzaminaryan.ir/`. |
| `GA4_PROPERTY_ID` | GA4 | شناسهٔ عددی پراپرتی GA4 (مثلاً `123456789`؛ پیشوند `properties/` هم در صورت وجود خودکار حذف می‌شود). |
| `BING_SITE_URL` | Bing | نشانی تأییدشده در Bing Webmaster Tools؛ مثلاً `https://sarzaminaryan.ir/`. |
| `BING_API_KEY` | Bing | کلید API ساخته‌شده از **Settings → API Access** در Bing Webmaster Tools. |

### دسترسی‌های حداقلی (فقط‌خواندنی)

- **Google Cloud:** فعال‌بودن `Google Search Console API` و `Google Analytics Data API` در پروژه؛ نیازی به نقش IAM در سطح کل پروژه نیست.
- **Search Console:** افزودن `client_email` سرویس‌اکانت به بخش Users and permissions با نقش **Restricted** یا **Full** (بسته به نیاز، فقط خواندنی استفاده می‌شود).
- **GA4:** افزودن `client_email` به Property Access Management با نقش **Viewer**.
- **روش OAuth جایگزین:** حساب کاربری‌ای که Refresh Token از آن ساخته شده باید خودش روی همان دو Property دسترسی داشته باشد (معمولاً مالک است). Refresh Token یک اعتبار حساب کاربر است، نه کلید محدودِ یک پروژه؛ فقط وقتی از آن استفاده کنید که از قبل ساخته و تست شده باشد و مقدارش را هرگز در چت یا مخزن نگذارید.
- **تبدیل امن به base64 (در دستگاه خودتان، هرگز داخل مخزن ذخیره نکنید):**
  ```bash
  base64 -w 0 service-account.json
  ```

---

## ۲. رفتار خطا، ایزوله‌سازی و کد خروج

- هر سه منبع (**GSC**، **GA4**، **Bing**) مستقل از هم اجرا می‌شوند؛ نبود یا خرابی `GOOGLE_SERVICE_ACCOUNT_JSON` مانع اجرای **Bing** نمی‌شود.
- کلید سرویس‌اکانت فقط یک‌بار خوانده و اعتبارسنجی می‌شود و **هیچ‌گاه** مقدار رازها یا نشانی حاوی `apikey=...` در stdout، حاشیه‌نویسی‌ها یا فایل‌های `reports/` چاپ نمی‌شود.
- در پایان هر اجرا (حتی در صورت خطا) فایل‌های `reports/summary.json` و `reports/summary.md` ساخته می‌شوند و جدول `summary.md` مستقیماً در **Step Summary** صفحهٔ اجرا در گیت‌هاب نمایش داده می‌شود. برای هر منبعِ ناکام یا بدون راز، فایل `reports/<source>-ERROR.txt` نیز نوشته می‌شود.
- **کد خروج:**
  - `0`: دست‌کم یک منبع موفق (`ok`) بوده و هیچ منبعی دچار خطای واقعی (`failed`) نشده است (منابعِ صرفاً بدون Secret با هشدار `warning` رد می‌شوند، مگر این‌که گزینهٔ `strict: true` فعال شود).
  - `1`: دست‌کم یک منبعِ پیکربندی‌شده دچار خطا (`failed`) شده، **یا** هیچ منبعی اصلاً پیکربندی نشده است (۰ منبع `ok`).

---

## ۳. تست دستی پس از تنظیم رازها

1. در گیت‌هاب به **Actions → Collect search and analytics reports → Run workflow** بروید.
2. اگر هنوز فقط یک یا دو منبع را تنظیم کرده‌اید، `strict` را روی `false` بگذارید.
3. پس از پایان اجرا، جدول **Analytics & Search Collection Summary** را در همان صفحه بخوانید (وضعیت هر منبع و صرفاً «Yes/No» برای وجود هر Secret) و Artifact را بررسی کنید.

---

## ۴. اسنپ‌شات داشبورد گزارش رشد (افزونهٔ وردپرس) — ۲۰۲۶-۱۲-۲۱

ورک‌فلوی `collect.yml` پس از اجرای `scripts/collect.py` یک قدم تازه دارد:

1. `snapshot.json` قبلی (در صورت وجود) از ریلیز `growth-data-latest` دانلود می‌شود (`reports/previous/`).
2. `tools/seo-analytics/snapshot_from_reports.py` خروجی خام را به اسنپ‌شات تجمیعی اسکیمای ۱ تبدیل می‌کند: KPIهای GSC، صفحات برتر، جمع GA4 + hostname (برای تأیید انتساب)، تجمیع‌های عددی بینگ، ترکیب sitemap از ممیزی عمومی، و `recommendations` قاعده‌مند با شاهد عددی. عبارت‌های جست‌وجوی کاربران و هر secret وارد snapshot نمی‌شوند؛ اعتبارسنجی نشت در تبدیل‌گر و در قدم جداگانهٔ ورک‌فلو هر دو اجرا می‌شوند.
3. `reports/snapshot.json` و `reports/report-fa.md` در ریلیز `growth-data-latest` منتشر می‌شوند (دارایی `--clobber`) و گزارش فارسی به Step Summary می‌رود.
4. در وردپرس، افزونهٔ «Sarzamin Aryan Growth Report» نسخهٔ ۱٫۱٫۰+ از مسیر **تنظیمات ← گزارش رشد آریان ← دریافت آخرین داده از گیت‌هاب** همان دارایی را می‌گیرد و اعتبارسنجی می‌کند. راهنمای مالک: `wp-content/plugins/sarzamin-growth-dashboard/README.md`.

نکته‌ها:

- مجوز ورک‌فلو `contents: write` فقط برای ساخت/به‌روزرسانی همین ریلیز داده است؛ کد یا شاخه‌ای تغییر نمی‌کند.
- اگر هیچ منبعی `ok` برنگرداند، تبدیل‌گر snapshot تشخیصی می‌نویسد ولی با کد خروج ۲ متوقف می‌شود و انتشار انجام نمی‌شود؛ Artifact خام (`reports/`) طبق روال همیشه آپلود می‌شود.
- پوشش فعلی عمدیِ ناقص: بُعد دستگاه/کشور در `collect.py` نیست، پس بخش مخاطب داشبورد در snapshot تازه خالی می‌ماند؛ جمع GA4 از ردیف‌های breakdown است نه کاربر یکتای دقیق.
- گزارش hostname در `collect_ga4` با فایل `ga4-hostnames.csv` اضافه شد (شکستش گزارش اصلی را خراب نمی‌کند) تا انتساب `GA4_PROPERTY_ID` با hostname واقعی دامنه سنجیده شود.

اجرای محلی بدون شبکه (فیکسچر):

```bash
python3 tools/seo-analytics/snapshot_from_reports.py \
  --reports reports --out reports/snapshot.json \
  --report-fa reports/report-fa.md --skip-public
python3 tools/seo-analytics/tests/test_snapshot_from_reports.py
```

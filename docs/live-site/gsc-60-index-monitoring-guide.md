# راهنمای گام‌به‌گام پایش ایندکس ۶۰ صفحهٔ اول شهرستان‌ها (`w01` تا `w06`) در Google Search Console

> **وضعیت دسترسی در محیط عامل:** دسترسی مستقیم به حساب Google Search Console یا شبکهٔ بیرونی گوگل در محیط سندباکس فعال نیست (کانکتور سرچ‌کنسول وجود ندارد و آخرین فایل‌های موجود در Google Drive مربوط به `۲۰۲۶-۱۱-۳۰` یعنی پیش از انتشار `w01`–`w06` در `۲۰۲۶-۱۲-۰۳` هستند). به همین دلیل، ابزار تحلیل و فهرست دقیق ۶۰ نشانی آماده شده و کافی است یکی از دو روش زیر را انجام دهید.

---

## روش ۱: مسیر سریع و بدون کد (۳ دقیقه در مرورگر + آپلود در Google Drive)

اگر می‌خواهید خیلی سریع نتیجهٔ هر ۶۰ صفحه را ببینید، دقیقاً همین ۵ گام را انجام دهید:

### گام ۱ — بررسی خروجی صفحات ایندکس‌شده و ایندکس‌نشده (`Indexing → Pages`)
1. وارد [Google Search Console](https://search.google.com/search-console) شوید و ملک **`https://sarzaminaryan.ir/`** (یا Domain Property `sarzaminaryan.ir`) را باز کنید.
2. از منوی سمت چپ وارد **`Indexing → Pages`** شوید.
3. در بالای صفحه، حالت را از `All known pages` روی **`All submitted pages`** (صفحه‌هایی که در نقشهٔ سایت هستند) بگذارید تا آمار واقعی شهرستان‌ها بدون شلوغی صفحه‌های فیلترشده دیده شود.
4. **برای صفحات ایندکس‌شده:** زیر نمودار سبز روی **`View data about indexed pages`** کلیک کنید → دکمهٔ **`Export`** (بالا سمت راست) → **`Download CSV`** (یک فایل `.zip` شامل `Table.csv` دانلود می‌شود).
5. **برای صفحات ایندکس‌نشده (`Why pages aren't indexed`):** اگر زیر یکی از ردیف‌های مهم عدد دارید، به ترتیب روی این ردیف‌ها کلیک کنید و از هر کدام **`Export → Download CSV`** بگیرید:
   - `Crawled - currently not indexed` (خزیده شده ولی فعلاً ایندکس نشده — مهم‌ترین نشانهٔ کیفیت/تکرار محتوا)
   - `Discovered - currently not indexed` (شناسایی شده ولی هنوز خزش نشده — نشانهٔ ظرفیت بودجهٔ خزش یا لینک داخلی)
   - `Duplicate without user-selected canonical` یا `Alternate page with proper canonical tag`
   - `Excluded by 'noindex' tag` (نباید هیچ‌کدام از ۶۰ شهرستان این‌جا باشند)

> **نکتهٔ مهم گوگل:** جدول خروجی هر دلیل در Search Console حداکثر **`۱٬۰۰۰` نشانی** را برمی‌گرداند. چون کل سایت حدود ۶۸۲ صفحهٔ منتشرشده دارد، عملاً تقریباً همهٔ صفحات زنده در این خروجی‌ها می‌گنجند؛ برای مطمئن شدن ۱۰۰٪ تک‌تک آدرس‌هایی که در جدول ۱٬۰۰۰تایی نبودند، یا بخش `Performance` (گام ۲) را هم بگیرید یا روش ۲ (API) را بزنید.

### گام ۲ — خروجی عملکرد (`Performance → Search results`)
1. از منوی سمت چپ وارد **`Performance → Search results`** شوید.
2. بازه را روی **`Last 7 days`** یا **`Last 28 days`** بگذارید، روی زبانهٔ **`PAGES`** در پایین نمودار کلیک کنید.
3. **`Export → Download CSV`** بزنید (فایل `Pages.csv` هر صفحه‌ای را که حداقل یک Impression در گوگل گرفته مشخص می‌کند — یعنی قطعی ایندکس شده است).

### گام ۳ — آپلود در Google Drive برای تحلیل خودکار ۶۰ صفحه
تمام فایل‌های `.zip` و `.csv` دانلودشده را (با تاریخ امروز) در همان Google Drive همیشگی آپلود کنید و در گفتگو بنویسید: **«فایل‌های جدید سرچ‌کنسول را در درایو گذاشتم، گزارش ۶۰ صفحه را بساز»**.

ابزار آمادهٔ مخزن (`tools/ops/gsc_wave_index_audit.py`) به محض خواندن فایل‌ها از درایو، با دستور زیر تک‌تک ۶۰ آدرس را تطبیق می‌دهد و گزارش موج‌به‌موج می‌سازد:

```bash
python3 tools/ops/gsc_wave_index_audit.py --analyze-export <مسیر_فایل‌ها_یا_پوشه>
```

### گام ۴ — تست زندهٔ ۳ نمونه از موج ۶ (همین الان در ۲ دقیقه)
چون ۶۰ صفحه تازه امروز (`۲۰۲۶-۱۲-۰۳`) منتشر شده‌اند، برای این‌که مطمئن شوید ربات گوگل نسخهٔ جدید را دیده و هیچ خطای `noindex` یا رندر ندارد، ۳ آدرس از موج ۶ را در کادر بالای Search Console (**`Inspect any URL`**) پیست کنید:
- `https://sarzaminaryan.ir/city/qaemshahr/`
- `https://sarzaminaryan.ir/city/sabzevar/`
- `https://sarzaminaryan.ir/city/saveh/`

برای هر کدام:
1. تاریخ **`Last crawl`** را نگاه کنید (اگر قبل از انتشار امروز است یعنی گوگل هنوز نسخهٔ بازنویسی‌شده را نخوانده).
2. روی **`TEST LIVE URL`** کلیک کنید و چک کنید:
   - `URL is available to Google` سبز باشد
   - `Indexing allowed?` برابر `Yes` باشد
   - `User-declared canonical` برابر همان نشانی با اسلش انتها باشد
   - در **`VIEW TESTED PAGE → HTML / Screenshot`** متن فارسی و نقشه درست رندر شده باشد.
3. فقط برای همین ۲–۳ صفحهٔ نمونه اگر `Last crawl` قدیمی بود، می‌توانید **`REQUEST INDEXING`** بزنید (سهمیهٔ دستی روزانه محدود حدود ۱۰ آدرس است؛ بقیه را از طریق sitemap و لینک‌های داخلی می‌سپاریم به خزش طبیعی گوگل).

---

## روش ۲: پایش کاملاً خودکار هر ۶۰ صفحه (و بعداً کل ۴۸۳ صفحه) با URL Inspection API

چون با **URL Inspection API** روزانه تا **`۲٬۰۰۰` استعلام رایگان** دارید، کل ۶۰ صفحهٔ فعلی تنها **۳٪** سهمیهٔ یک روز را مصرف می‌کند و کل پروژه در کمتر از ۳۰ ثانیه دقیق‌ترین پاسخ گوگل (`verdict`, `coverageState`, `lastCrawlTime`, `googleCanonical`) را برمی‌گرداند.

### مراحل راه‌اندازی یک‌باره (حدود ۵ دقیقه):
1. وارد [Google Cloud Console](https://console.cloud.google.com/) شوید و یک پروژهٔ ساده بسازید (مثلاً `sarzamin-gsc-audit`).
2. در منوی **`APIs & Services → Library`** عبارت **`Google Search Console API`** را جست‌وجو و **`Enable`** کنید.
3. از **`IAM & Admin → Service Accounts`** یک Service Account بسازید (مثلاً `gsc-readonly`)، واردش شوید → زبانهٔ **`Keys → Add Key → Create new key → JSON`** و فایل کلید را دانلود کنید (هرگز در Git کامیت نکنید!).
4. ایمیل آن Service Account (شبیه `gsc-readonly@sarzamin-gsc-audit.iam.gserviceaccount.com`) را کپی کنید.
5. در **Google Search Console** وارد **`Settings → Users and permissions → Add user`** شوید، ایمیل را وارد کنید و سطح دسترسی را روی **`Restricted`** (فقط خواندنی — کافی و امن برای URL Inspection API) بگذارید.
6. روی سیستم خودتان دستور زیر را اجرا کنید:

```bash
pip install google-auth
python3 tools/ops/gsc_wave_index_audit.py \
  --inspect-api \
  --service-account /path/to/gsc-readonly.json \
  --site-url https://sarzaminaryan.ir/
```

خروجی در دو فایل **`docs/live-site/gsc-wave-index-report.md`** و **`docs/live-site/gsc-wave-index-report.json`** ساخته می‌شود.

---

## راهنمای تفسیر نتیجه و اقدام بعدی

| وضعیت در Search Console | معنی واقعی چیست؟ | اقدام پیشنهادی ما |
|---|---|---|
| `Submitted and indexed` | عالی — نسخهٔ فعلی در ایندکس گوگل است | اگر `Last crawl` بعد از `۲۰۲۶-۱۲-۰۳` بود یعنی نسخهٔ بازنویسی‌شده ایندکس شده |
| `Crawled - currently not indexed` | گوگل صفحه را خوانده اما فعلاً در ایندکس نگذاشته | چک هم‌پوشانی نثر (`prose_guard`), عمق لینک داخلی از استان/همسایه‌ها، و غنی‌تر کردن بخش‌های محلی |
| `Discovered - currently not indexed` | گوگل URL را می‌شناسد ولی هنوز نخزیده | تقویت لینک ورودی از استان، همسایه‌ها و «جدیدترین‌ها» + صبر ۷–۱۴ روزه و بررسی `lastmod` نقشهٔ سایت |
| `Duplicate without user-selected canonical` | صفحهٔ تکراری/شبیه تشخیص داده شده | بررسی canonical، ۳۰۰/۳۰۱ و تطبیق عنوان/توضیح یکتا |
| `Page with redirect` | مسیر به آدرس دیگری ۳۰۱ می‌شود | بررسی `redirects.php` و اطمینان از این‌که لینک‌های داخلی به مقصد نهایی می‌روند |

---

## فهرست دقیق ۶۰ نشانی منتشرشده (`w01`–`w06`)

فهرست ماشینی همین ۶۰ نشانی در فایل **`docs/live-site/gsc-w01-w06-urls.txt`** نیز ذخیره شده است:

- **`w01`:** `tehran`, `mashhad`, `isfahan-city`, `karaj`, `shiraz`, `tabriz`, `ahvaz`, `qom`, `kermanshah`, `urmia`
- **`w02`:** `rasht`, `zahedan`, `hamedan`, `yazd`, `ardabil`, `bandar-e-abbas`, `arak`, `eslamshahr`, `babol`, `zanjan`
- **`w03`:** `khorramabad`, `sari`, `sanandaj`, `gorgan`, `bojnord`, `sharekurd`, `bushehr-county`, `birjand`, `ilam`, `semnan`
- **`w04`:** `shahriar`, `baharestan`, `neyshabur`, `dezful`, `amol`, `malard`, `kashan`, `pakdasht`, `kerman`, `qazvin`
- **`w05`:** `rey`, `gonbad-e-kavus`, `khoy`, `borujerd`, `sirjan`, `marvdasht`, `khomeyni-shahr`, `najafabad`, `qods`, `rafsanjan`
- **`w06`:** `qaemshahr`, `jiroft`, `sabzevar`, `boyer-ahmad`, `abadan`, `mahshahr`, `robat-karim`, `malayer`, `varamin`, `saveh`

# اتصال مستقیم Google Search Console به GitHub (بدون کانکتور، با Service Account)

> **خلاصه:** کانکتور آماده‌ای برای «Search Console» در Arena وجود ندارد، پس اتصال
> «مستقیم به GitHub» فقط از راه **کلید سرویس‌اکانت Google Cloud** ممکن است:
> مالک یک‌بار کلید را در GitHub Secret می‌گذارد و بعد از آن، گردش‌کار
> `.github/workflows/gsc-sync.yml` هر بار که اجرا شود دادهٔ Performance را
> مستقیم از `Search Analytics API` می‌گیرد و در مخزن ذخیره می‌کند. هیچ نوشتنی
> روی سایت یا Search Console انجام نمی‌شود (فقط scope `webmasters.readonly`).

ابزارهای این مسیر در مخزن آماده‌اند:

| ابزار | کار |
|---|---|
| `tools/ops/gsc_credentials.py` | اعتبارسنجی راز `GSC_SERVICE_ACCOUNT_JSON` و نوشتن کلید در `$RUNNER_TEMP` با مجوز 0600 — بدون چاپ راز |
| `tools/ops/gsc_search_analytics.py` | دریافت تمام صفحه‌ها/عبارت‌ها از Search Analytics و ساخت `content-catalog/data/gsc-<تاریخ>.json` با همان ساختار اسنپ‌شات فعلی |
| `tools/ops/gsc_wave_index_audit.py` | (از قبل) تحلیل خروجی ZIP/CSV و URL Inspection API برای ۶۰ شهرستان موج `w01`–`w06` |
| `.github/workflows/gsc-sync.yml` | اجرای دستی: کلید را می‌خواند، اسنپ‌شات می‌سازد، خلاصه را در Summary می‌گذارد و فایل تازه را کامیت می‌کند |
| `tools/ops/test_gsc_search_analytics.py` | گارد آفلاین CI (بدون شبکه/راز) — در `build-gates.yml` ثبت شد |

---

## گام‌های یک‌بارهٔ مالک (حدود ۵ دقیقه، فقط در مرورگر)

### ۱) پروژهٔ Google Cloud و فعال‌کردن API
1. وارد <https://console.cloud.google.com/> شوید و یک پروژه بسازید (مثلاً `sarzamin-gsc`).
2. مسیر **APIs & Services → Library** → عبارت **Google Search Console API** را جست‌وجو و **Enable** کنید.

### ۲) سرویس‌اکانت و کلید JSON
3. مسیر **IAM & Admin → Service Accounts → Create service account**؛ نام: `gsc-readonly`.
4. وارد سرویس‌اکانت شوید → **Keys → Add key → Create new key → JSON** → فایل کلید را دانلود کنید. **این فایل را هرگز در مخزن یا چت نگذارید.**
5. ایمیل سرویس‌اکانت را کپی کنید (شبیه `gsc-readonly@<project>.iam.gserviceaccount.com`).

### ۳) اضافه‌کردن سرویس‌اکانت به Search Console
6. وارد <https://search.google.com/search-console> شوید و ملک **`https://sarzaminaryan.ir/`** (یا `sc-domain:sarzaminaryan.ir`) را باز کنید.
7. مسیر **Settings → Users and permissions → Add user** → ایمیل سرویس‌اکانت را وارد کنید و سطح دسترسی را روی **Restricted** (فقط خواندن — کافی و امن) بگذارید.

### ۴) ثبت راز در GitHub (فقط Owner؛ ایجنت دسترسی Secrets ندارد)
8. در GitHub: **Settings → Secrets and variables → Actions → New repository secret**
   - نام: `GSC_SERVICE_ACCOUNT_JSON`
   - مقدار: **کل محتوای فایل JSON** (یا نسخهٔ base64 آن؛ هر دو پذیرفته می‌شود).
9. اگر ملک Search Console شما `Domain property` است، هنگام اجرای گردش‌کار مقدار `site_url` را `sc-domain:sarzaminaryan.ir` بگذارید (پیش‌فرض `https://sarzaminaryan.ir/`).

> **نکتهٔ مهم:** `workflow_dispatch` فقط برای گردش‌کارهایی کار می‌کند که روی شاخهٔ پیش‌فرض (`main`) باشند. تا پیش از ادغام این PR در `main`، پیام «Workflow does not have 'workflow_dispatch' trigger» یا نبودن دکمهٔ Run workflow طبیعی است.

---

## اجرا (بعد از گام‌های بالا)

از تب **Actions → GSC sync (Search Console API → content catalog, read-only) → Run workflow**:

- `days`: ۲۸ (پیش‌فرض)
- `site_url`: `https://sarzaminaryan.ir/`
- `dry_run`: برای دیدن گزارش بدون کامیت، تیک بزنید.

خروجی:
- خلاصهٔ خوانا در Job Summary (جمع کلیک/نمایش، ۱۰ صفحهٔ برتر، ۱۰ عبارت برتر، جفت‌های URL دوگانهٔ راهنما)
- اسنپ‌شات `content-catalog/data/gsc-<تاریخ پایان>.json` (همان کلیدهای `gsc-2026-12-08.json`) که در صورت نبود `dry_run` کامیت می‌شود.

اگر راز تنظیم نشده باشد، گردش‌کار **شکست نمی‌خورد**؛ با یک `::notice` رد می‌شود تا اجراهای بعدی بعد از ثبت راز کار کنند.

---

## حالت جایگزین بدون کلید (همان مسیر قبلی)

اگر نمی‌خواهید سرویس‌اکانت بسازید:
1. در Search Console: **Performance → Export → Download CSV** و برای پوشش صفحه‌ها، `Indexing → Pages → Export` هر دلیل.
2. فایل‌های `.zip/.csv` را در همان پوشهٔ همیشگی Google Drive بگذارید.
3. در گفتگو بگویید «فایل‌های جدید سرچ‌کنسول را در درایو گذاشتم» یا خودتان اجرا کنید:

```bash
python3 tools/ops/gsc_wave_index_audit.py --analyze-export <مسیر فایل‌ها یا پوشه>
```

> دادهٔ Performance که از طریق Google Sheets هم می‌رسید (`1qoV_r3Z7IU-gtDc0YcrqTxrZG246Lc0eo0LSyNnKSvY`) با همین خروجی API هم‌خانواده است؛ تفاوت در این است که API بدون واسطهٔ Sheets و با بازهٔ دلخواه کار می‌کند.

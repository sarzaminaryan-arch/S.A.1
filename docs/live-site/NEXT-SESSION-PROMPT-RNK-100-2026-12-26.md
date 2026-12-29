# پرامپت شروع نشست بعد — دستهٔ «۱۰۰ رنکینگ» (RNK-031 تا RNK-100)

> وضعیت: **فقط راهنما** — در این نشست هیچ دسته، مقاله یا انتشار زنده ساخته/منتشر نشد.
> استاندارد نگارش و گیت‌های کیفیت: `docs/ranking-articles/WRITING-AND-FILTER-STANDARD.md`
> فهرست موضوعات: `content-catalog/ranking-articles/topics-100.json` و `topics-100.csv`

---

## ۰) یافته‌های بررسی (۲۰۲۶-۱۲-۲۹)

- **Supabase** (`yesseutgyatmxsaswghb`، فقط خواندنی): جدول `public.ranking_article_topics` فقط **۳۰ ردیف** دارد (RNK-001 تا RNK-030)، همه `PACKED_READY_FOR_WP`. RNK-031 تا RNK-100 در این جدول **نیستند**.
- **فهرست ۱۰۰ موضوع** در مخزن: `topics-100.json` (۱۰۰ ردیف، همه `TITLE_SEO_READY`).
- **شیت اصلی** (`1KtqpGevo4Uiki8txRg7g3qrgwmB5OOcex-5VFsIWC7Y`): دسترسی Google Sheets API برای حساب متصل **رد شد**؛ محتوای آن خوانده نشد.
- **بسته‌ساز مقاله** (`sa-ranking-article/1`) در مخزن **موجود نیست**. ابزار موجود `tools/infographics/run_rnk_batch.py` فقط ZIP انیمیشن می‌سازد.
- **داده‌های شهرستانی بیکاری:** در `irangeo/data/out/` فقط نرخ بیکاری فارغ‌التحصیلان شهرستانی (`graduate_unemployment_rate_county.json`) هست؛ نرخ کل بیکاری شهرستانی یافت نشد. نرخ بیکاری کل فقط در سطح استان (`lfs_unemployment_province.json`) است. RNK-031 و RNK-032 نیاز به منبع تأییدشده دارند.
- **Drive:** ZIP انیمیشن برای RNK-031..040 وجود دارد؛ ZIP متن مقاله برای این بازه وجود ندارد.
- **وضعیت مخزن:** هیچ مقاله، دسته یا انتشاری در این نشست ساخته یا منتشر نشد.

## ۱) مأموریت نشست بعد

1. ساخت دستهٔ **100 رنکینگ** و قرار دادن مقاله‌ها در آن (فعلاً انجام نشده).
2. افزودن لینک دستهٔ **100 رنکینگ** به زیرمنوی «رتبه‌بندی» (فعلاً انجام نشده).
3. ادامهٔ نگارش از **RNK-031 تا RNK-040**، سپس بچ‌های ده‌تایی تا **RNK-100**.
4. هر بچ ده مقاله، یک فایل ZIP قابل ایمپورت، با متادیتای سئو و گزارش کنترل کیفیت.

## ۲) قواعد الزامی

- **استانداردهای تصویر موبایل (بازنگری‌شده):**
  - هر مقاله چهار نسخه دارد: `featured` ‏1200×675 (≤ 140 KB)، `instagram` ‏1080×1350 (≤ 160 KB)، `shorts` ‏1080×1920 (≤ 190 KB)، `serp_thumb` ‏600×450 (≤ 55 KB) — همه WebP.
  - در نسخهٔ موبایل نام شهرها و استان‌های در رقابت باید **Bold** و خوانا باشد؛ متن ریز و جدول بیش از حد فشرده مجاز نیست.
  - کنتراست متن و پس‌زمینه حداقل `4.5:1` (WCAG)؛ فونت `Vazirmatn` یا `Yekan`؛ لوگو و نام سایت در گوشهٔ هر ۴ سایز.
  - هر عدد روی تصویر باید با جدول مقاله یکی باشد.
- **فهرست مطالب (TOC):** فشرده، حداکثر ۶–۸ مورد، بدون جدول یا اسکرول افقی.
- **جدول‌های مقاله:** در موبایل بدون اسکرول افقی؛ اگر ستون زیاد است، ستون‌ها را کم یا جدول را به کارت‌های عمودی تبدیل کنید.
- **ساختار اسکیما:** فقط `Article` + `BreadcrumbList` (`FAQPage` ممنوع).
- **منابع:** منظم در انتهای مقاله، فقط در بخش «منابع و روش‌شناسی».
- **تکرار:** سی مقالهٔ اول (RNK-001 تا RNK-030) نباید دوباره نوشته شود.
- **انتشار:** پیش‌فرض انتشار نیست؛ هر انتشار زنده جداگانه و با تأیید صریح مالک.

## ۳) بچ‌های موجود در Google Drive

> این لینک‌ها فقط برای حسابی باز می‌شوند که به فایل دسترسی دارد. اگر لینک باز نشد، دسترسی فایل را بررسی کنید.

### مقاله‌های RNK-001 تا RNK-030 (نسخهٔ جدیدتر هر بازه)

| بازه | فایل | حجم | لینک مشاهده | لینک دانلود مستقیم | SHA-256 |
|---|---|---|---|---|---|
| ۰۰۱–۰۱۵ (نسخهٔ v2) | RNK-001-to-015-v2.zip | 1.2 MB | [باز کردن](https://drive.google.com/file/d/1L25g4z2E_uDdEGV7yuU7o4JF_scB-ZTQ/view?usp=drivesdk) | [دانلود](https://drive.google.com/uc?export=download&id=1L25g4z2E_uDdEGV7yuU7o4JF_scB-ZTQ) | [.sha256](https://drive.google.com/file/d/1iCkmfOTrgTNroXk1_mMLLXDufYzYgT16/view?usp=drivesdk) |
| ۰۱۶–۰۳۰ (نسخهٔ v3) | RNK-016-to-030-v3.zip | 1.3 MB | [باز کردن](https://drive.google.com/file/d/1QpeYAPpqNtOzohZWxhgRLLSRsiSGRU5-/view?usp=drivesdk) | [دانلود](https://drive.google.com/uc?export=download&id=1QpeYAPpqNtOzohZWxhgRLLSRsiSGRU5-) | [.sha256](https://drive.google.com/file/d/1NebI82EbsVGUujssBTlLJXyhCmoh9wLu/view?usp=drivesdk) |

> نسخه‌های قدیمی‌تر `RNK-016-to-030-v2.zip` (شناسهٔ `1pTpdTthvejynmgO81KbZkbubAfI5PjdX`) جایگزین شده‌اند و استفاده نشوند.

### بچ‌های پنج‌تایی (Batch)

| فایل | لینک مشاهده | لینک دانلود مستقیم | یادداشت |
|---|---|---|---|
| RNK-Batch01a-001-to-005.zip | [باز کردن](https://drive.google.com/file/d/1FQaKmRJasVjz6cz9Pa51hztN5mnsBEk4/view?usp=drivesdk) | [دانلود](https://drive.google.com/uc?export=download&id=1FQaKmRJasVjz6cz9Pa51hztN5mnsBEk4) | دو نسخهٔ هم‌حجم (۳۳۲٬۴۷۵ بایت)؛ دومی: [باز کردن](https://drive.google.com/file/d/1gRzMaaOe-NwpdqqtKP-uInaFYHhhDmmI/view?usp=drivesdk) |
| RNK-Batch01b-006-to-010.zip | [باز کردن](https://drive.google.com/file/d/1b3DB0gENTlvyt2obOu7cDWB6WLgeLJxQ/view?usp=drivesdk) | [دانلود](https://drive.google.com/uc?export=download&id=1b3DB0gENTlvyt2obOu7cDWB6WLgeLJxQ) | دو نسخهٔ هم‌حجم؛ دومی: [باز کردن](https://drive.google.com/file/d/1sF0H6HB9oRSF5genAlQKTL-SAxfmrW2_/view?usp=drivesdk) |
| RNK-Batch02a-011-to-015.zip | [باز کردن](https://drive.google.com/file/d/1jMVngzYeMMVUCSJ9nlaIYKUUelXxTiUR/view?usp=drivesdk) | [دانلود](https://drive.google.com/uc?export=download&id=1jMVngzYeMMVUCSJ9nlaIYKUUelXxTiUR) | — |
| RNK-Batch02b-016-to-020.zip | [باز کردن](https://drive.google.com/file/d/1kTSfQ-2ZtaDQZoYNhyIaiOOBbmxMd8US/view?usp=drivesdk) | [دانلود](https://drive.google.com/uc?export=download&id=1kTSfQ-2ZtaDQZoYNhyIaiOOBbmxMd8US) | — |
| RNK-Batch03a-021-to-025.zip | [باز کردن](https://drive.google.com/file/d/1YJpwkA2jWqRj2WWRJe-pSxzXVllcGOXF/view?usp=drivesdk) | [دانلود](https://drive.google.com/uc?export=download&id=1YJpwkA2jWqRj2WWRJe-pSxzXVllcGOXF) | — |
| RNK-Batch03b-026-to-030.zip | [باز کردن](https://drive.google.com/file/d/1PiU64YoWnMdMIbPYmzFOFH6bQYiYRvxC/view?usp=drivesdk) | [دانلود](https://drive.google.com/uc?export=download&id=1PiU64YoWnMdMIbPYmzFOFH6bQYiYRvxC) | — |

### فایل‌های مرجع

| فایل | لینک |
|---|---|
| شیت اصلی RNK-001..100 (Google Sheets) | [باز کردن](https://docs.google.com/spreadsheets/d/1KtqpGevo4Uiki8txRg7g3qrgwmB5OOcex-5VFsIWC7Y/edit?usp=drivesdk) |
| SEO-Schema-Clean (Sheets) | [باز کردن](https://docs.google.com/spreadsheets/d/1ZDfOwoSCL4vqVD3CQudtiFri-M7Wuts6MWFSwPKDXR8/edit?usp=drivesdk) |
| SEO-Schema-Clean.csv | [باز کردن](https://drive.google.com/file/d/1kTmz1WqH9TEL7Rox5_vwP9wIax57VP4W/view?usp=drivesdk) |
| SEO-Schema-Clean-v2-Batch2.csv | [باز کردن](https://drive.google.com/file/d/1gUGPCqQu8xsSNd4CAYDHi7mOH0SAMPP5/view?usp=drivesdk) |
| SEO-Schema-Clean-v3-Batch3.csv (جدیدترین) | [باز کردن](https://drive.google.com/file/d/1okWafJJNAD0UfoEC6-rfzbmBIdG9-ZKk/view?usp=drivesdk) |

### بچ‌های انیمیشن (جدا از بچ‌های مقاله)

| فایل | لینک |
|---|---|
| RNK-Anim-Batch01-RNK-001-RNK-010.zip | [باز کردن](https://drive.google.com/file/d/1j55KZILXOx-gDs-LIbtp0Gg3rJu2nuA4/view?usp=drivesdk) |
| RNK-Anim-Batch02-RNK-011-RNK-020.zip | [باز کردن](https://drive.google.com/file/d/1EYkmyUtObF488zuAeec9f0_CJQoA5yOX/view?usp=drivesdk) |
| RNK-Anim-Batch03-RNK-021-RNK-030.zip | [باز کردن](https://drive.google.com/file/d/1mnoOS6j-IaiEOnCYsQjDe67glYfuoIp1/view?usp=drivesdk) |
| RNK-Anim-Batch04-RNK-031-RNK-040.zip | [باز کردن](https://drive.google.com/file/d/1TkanIHbaqaKoIeM3DwO_3FbyyVU1J6Lq/view?usp=drivesdk) |
| RNK-Anim-Batch05-RNK-041-RNK-050.zip | [باز کردن](https://drive.google.com/file/d/1HJnkEPMbyfhRweUebYSj4uo_xnFs_VzZ/view?usp=drivesdk) |
| RNK-Anim-Batch06-RNK-051-RNK-060.zip | [باز کردن](https://drive.google.com/file/d/1jVbrIAx8kW1PiU7oY59RiE2rT1uMs78N/view?usp=drivesdk) |

> **توجه:** در Drive برای RNK-031 تا RNK-100 هنوز ZIP مقاله‌ای (ده‌تایی) پیدا نشد؛ فقط بچ‌های انیمیشن RNK-031 تا RNK-060 موجودند.

## ۴) نکات بازبینی برای نشست بعد

- بچ‌های `Batch01a/01b`، `02a/02b`، `03a/03b` پنج‌تایی‌اند؛ بچ ده‌تایی (`RNK-031..040`) باید طبق قرار تازه ساخته شود.
- برای فایل‌های دوتایی هم‌حجم، قبل از استفاده SHA-256 را مقایسه کنید.
- پیش از ایمپورت، دستهٔ مقصد و فهرست ۱۰ مقالهٔ هر ZIP را با `topics-100.json` تطبیق دهید.

## ۵) پایان نشست (اجباری)

- ثبت شمارهٔ بچ‌های ساخته‌شده، لینک‌های Drive و وضعیت گیت‌های کیفیت.
- به‌روزرسانی `docs/live-site/attraction-batch-log-2026-11.md` یا فایل لاگ معادل، و ثبت تصمیم‌ها در `.memory/wiki/decisions.md`.

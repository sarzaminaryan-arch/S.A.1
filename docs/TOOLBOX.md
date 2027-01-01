# صندوق ابزار سرزمین آریان — TOOLBOX

> **نسخه:** ۱.۰ · **آخرین به‌روزرسانی:** ۲۰۲۶-۱۲-۱۱
> **مالک:** سرزمین آریان (`sarzaminaryan.ir`)
> **مخزن:** [`sarzaminaryan-arch/S.A.1`](https://github.com/sarzaminaryan-arch/S.A.1)
> **نسخهٔ شیت (قابل ویرایش و آپدیت):** «صندوق ابزار — سرزمین آریان»
> [`1VgdnSoflpzhtMs8RRHkjN7kB6jvl6FD7KplmowjmJCo`](https://docs.google.com/spreadsheets/d/1VgdnSoflpzhtMs8RRHkjN7kB6jvl6FD7KplmowjmJCo/edit)
> — ۷ برگه: README · TOOLS · DRIVE · SHEETS · SUPABASE · LINEAR · NOTION
>
> **این سند چیست:** فهرست یگانهٔ همهٔ ابزارها، ربات‌ها، افزونه‌ها، اسکریپت‌ها و
> داده‌هایی که در این پروژه ساخته شده — با آدرس دقیق، قابلیت‌ها و نحوهٔ استفاده.
> این فایل نسخهٔ **کامل و توضیحی** است؛ شیت نسخهٔ **جدول‌بندی‌شده و قابل‌ویرایش**.
> اگر بین این دو اختلاف بود، **این فایل** معتبر است.
>
> **منبع دادهٔ ماشین‌خوان:** [`tools/toolbox/build_toolbox.py`](../tools/toolbox/build_toolbox.py)
> ⇒ ۶ فایل CSV در [`docs/toolbox/`](toolbox/) با ۲۰۹ ردیف (۱۱۱ ابزار + ۴۵ درایو + ۱۱ شیت + ۲۵ Supabase + ۱۵ Linear + ۲ ردیف Notion). برای آپدیت:
> ردیف را به همان فایل اضافه کنید، `python3 tools/toolbox/build_toolbox.py`
> را اجرا کنید، CSV تازه را در شیت بچسبانید، و ستون تاریخ را عوض کنید.
>
> **نسخهٔ Google Docs در Drive:** پوشهٔ `اطلاعات اولیه شهرستان‌ها`
> (`1U3UdLclKTwZHGKTyiL1ma_NVi-fgnzU9`) ⇒ سند
> [`1tG2WP1TjFDZ-8_2jfXaF0FEPA1GNfIjgCjwIxIQMivM`](https://docs.google.com/document/d/1tG2WP1TjFDZ-8_2jfXaF0FEPA1GNfIjgCjwIxIQMivM/edit)
> · شیت و سند هر دو در همان پوشه‌اند.
> **قاعدهٔ نگهداری:** هر ابزار تازه اینجا ثبت می‌شود. اگر ابزاری حذف شد، سطرش
> حذف نمی‌شود؛ به جدول «بازنشسته» در انتهای سند منتقل می‌شود.

---

## پوشهٔ مستقل آنالیز سایت — فعلاً متوقف

ابزارهای تحلیل Google/Bing و شواهد عملکرد/ایندکس در [`tools/seo-analytics/`](../tools/seo-analytics/) مستقل از سایت هستند.
گزارش‌ها و دادهٔ حساب در پوشهٔ خصوصی تاریخ‌دار و Drive/Sheets تحویل‌شده نگهداری می‌شوند، نه Git عمومی.
[نقشهٔ دقیق اطلاعات و وضعیت توقف](site-analytics.md). تا دستور بعدی مالک، نصب، trigger یا اجرای تازه آغاز نشود.

## ۰. از کجا شروع کنم؟

| اگر می‌خواهی… | برو به |
|---|---|
| بدانم چه چیزی کجا ذخیره است | [§۱ نقشهٔ داده](#۱-نقشهٔ-داده--کجا-چه-چیزی-هست) |
| ابزارهای پایتون را ببینم | [§۲ ربات‌های پایتون](#۲-رباتهای-پایتون) |
| افزونه‌های وردپرس را ببینم | [§۳ افزونههای وردپرس](#۳-افزونههای-وردپرس) |
| بدانم گوگل شیت چه دارد | [§۴ گوگل شیت](#۴-گوگل-شیت-وضعیت-و-تاریخچه) |
| بدانم درایو چه دارد | [§۵ گوگل درایو](#۵-گوگل-درایو--فهرست-داراییها) |
| پایگاه داده را ببینم | [§۶ Supabase](#۶-supabase--پایگاه-دادهٔ-آینه) |
| کارهای لینیر را ببینم | [§۷ Linear](#۷-linear--مدیریت-کار) |
| اسناد نوشن را ببینم | [§۸ Notion](#۸-notion--پایگاهدادهٔ-دانش) |
| بدانم کدام ابزار را چطور اجرا کنم | [§۹ دستورهای پرکاربرد](#۹-دستورهای-پرکاربرد) |
| **تصحیح نهایی اعداد یتیم** | [§۱۰ تفکیک یتیم](#تفکیک-دقیق-یتیم--۴۸۳-شهر-سه-دسته) — **صفر یتیم واقعی** |
| چیزی خراب شد | [§۱۰ عیبیابی](#۱۰-عیبیابی--تلههای-شناختهشده) |

---

## ۱. نقشهٔ داده — کجا چه چیزی هست

سه لایهٔ داده داریم. **قاعدهٔ طلایی:** هر داده یک «خانهٔ اصلی» دارد؛
بقیه کپی یا مشتق‌اند و نباید منبع حقیقت شوند.

```
┌─────────────────────────────────────────────────────────────┐
│  لایهٔ ۱ — سایت زنده (منبع حقیقت نهایی)                     │
│  sarzaminaryan.ir · WordPress · قالب فرزند sarzaminaryan-child │
│  متای sa_* — هیچ افزونهٔ سئویی وجود ندارد                   │
└─────────────────────────────────────────────────────────────┘
              │ استخراج (فقط‌خواندنی)
              ▼
┌─────────────────────────────────────────────────────────────┐
│  لایهٔ ۲ — آینه و تحلیل                                     │
│  Supabase (cm_*) · Google Sheets (داشبورد) · رجیستری JSON   │
└─────────────────────────────────────────────────────────────┘
              │ ثبت ارتباط
              ▼
┌─────────────────────────────────────────────────────────────┐
│  لایهٔ ۳ — مستندات و کار                                   │
│  GitHub (docs/) · Linear (تسک) · Notion (دانش) · Drive      │
└─────────────────────────────────────────────────────────────┘
```

| داده | خانهٔ اصلی | آینه / مشتق | یادداشت |
|---|---|---|---|
| محتوای مقالات | **سایت زنده** (wp_posts) | `cm_posts` در Supabase | ۶۷۴ مقاله |
| متای سئو `sa_*` | **سایت زنده** (wp_postmeta) | `registry/live-articles.json` | ۶۲۲ رکورد، اسنپ‌شات ۱۱-۱۱ |
| لینک‌های درونی | **سایت زنده** | `cm_links` + `runs/links-report.json` | ۴٬۳۳۰ لینک |
| محتوای تکراری | مشتق | `cm_dups` + `runs/dups-report.json` | ۰ جفت ≥۰.۷۰ |
| داشبورد مدیریتی | مشتق | Google Sheet `1Rq2yTaGz…` | ۶ برگه |
| میز کار ویرایش متا | مشتق | Google Sheet `1qYfzP2KK…` | ۲۵ ردیف نمونه |
| دامپ خام دیتابیس | **Drive `اسنپشات`** | — | ۲۴ فایل |
| تسک‌ها | **Linear** | GitHub Issues | LAK-31…LAK-42 |
| دانش و تصمیم‌ها | **GitHub `docs/`** | Notion `A-31` | — |

---

## ۲. ربات‌های پایتون

همه در `tools/`. اجرا با `python3`. تست‌ها کنار همان فایل‌اند (`test_*.py`).

### ۲.۱ خط تولید متادیتا — `tools/content-metadata/`

| ابزار | کار | اجرا |
|---|---|---|
| **`import_csv.py`** | دریافت `IR_posts.csv` از Drive و ارسال به Supabase از راه RPC. بدون هیچ رمزی در مخزن. | `python3 tools/content-metadata/import_csv.py --batch 40` |
| **`analyze_links.py`** | استخراج لینک‌های داخلی از CSV و بررسی HTTP هر مقصد؛ ثبت در Supabase. | `python3 … --check --all-links --workers 8` |
| **`dup_check.py`** | تشخیص محتوای تکراری با شی‌نگل ۴ واژه‌ای + جاکارد. جایگزین `similarity()` که تایم‌اوت می‌خورد. | `python3 … --push` |
| **`arm_ingest.py`** | باز/بسته کردن «پنجرهٔ نوشتن» Supabase (`ingest_open`). | `python3 … --open` / `--close` |
| **`extract.py`** | استخراج فقط‌خواندنی یک لایه از افزونهٔ `sa-content-metadata`. | `python3 … --layer seo` |
| **`seo_audit.py`** | ممیزی فاز ۳: یتیم، نازک، H1، OG، لینک شکسته، طول متا — با امتیاز اولویت. | `python3 … --out runs/seo-audit.json` |

> **نکتهٔ حیاتی دربارهٔ `seo_audit.py`:** اعداد KPI از `runs/db-truth.json`
> خوانده می‌شود، نه از رجیستری. اگر آن فایل نباشد، اعداد رجیستری (بیش‌برآورد)
> چاپ می‌شوند. جزئیات در [§۱۰](#۱۰-عیبیابی--تلههای-شناختهشده).

### ۲.۲ پل وردپرس — `tools/wp-agent/`

| ابزار | کار |
|---|---|
| **`wp_agent.py`** | خط مستقیم ایجنت به وردپرس از راه `/wp-json/sa-agent/v1`. خواندن، پیش‌نویس، انتشار، بازگردانی. **تنها راه تغییر `post_content`.** |
| **`prose_guard.py`** | هشت سنجهٔ کیفیت نثر. پیش از هر نوشتن اجرا می‌شود. |
| **`content_audit.py`** | ممیزی محتوا با قواعد تحریریه. |
| **`content_fix.py`** | موتور مرجع ترمیم یادداشت‌های ویرایشی (افزونهٔ `sa-editorial-fix` همین را اجرا می‌کند). |
| **`county_run.py`** | پروتکل الزام‌آور اجرای شهرستان: یک استان در هر نوبت، ۱۲ گام ثابت. |
| **`county_ledger.py`** | دفتر هر ۱۱۷ شهرستان — با `build` ساخته می‌شود. |
| **`check_build_gate.py`** | گیت ساخت: هیچ بسته‌ای بدون عبور از این منتشر نمی‌شود. |
| **`write_verification.py`** | تأیید دوطرفهٔ نوشتن (قبل/بعد). |
| **`wait_run.py`** | انتظار برای پایان یک اجرای GitHub Actions. |
| **`job_state.py`** | وضعیت پایدار کارها با بازیابی از خطا. |
| **`build_link_graph.py`** | ساخت گراف لینک درونی از دیتابیس. |
| **`build_manifest.py`** | مالنیفست دارایی‌ها و هش‌ها. |
| **`check_workflows_yaml.py`** | اعتبارسنجی ۲۱ گردش‌کار پیش از merge. |
| **`cluster_ops.py`** | عملیات خوشه‌ای روی گروه‌های مقاله. |
| **`template_census.py`** / **`template_worklist.py`** | سرشماری قالب و فهرست کار. |
| **`selected_template_filter.py`** | فیلتر قالب‌های انتخاب‌شده. |
| **`semantic_value.py`** | سنجش ارزش معنایی. |
| **`thin_queue.py`** | صف مقاله‌های نازک. |
| **`county_waves.py`** / **`county_workshop.py`** | برنامه‌ریزی موج شهرستان و کارگاه تولید. |
| **`wave_report.py`** | گزارش هر موج. |
| **`changed_counties.py`** | شهرستان‌های تغییرکرده نسبت به مبنای قبلی. |
| **`make_county_zip.py`** | بستهٔ ZIP دادهٔ شهرستان. |
| **`build_*_batch.py`** / **`build_*_attractions.py`** / **`build_tehran_counties.py`** | سازندهٔ بسته‌های محتوایی هر دسته. |
| **`sections_bulk.py`** | تولید انبوه بخش‌های مقاله. |
| **`w25_authored.py`** / **`w25_upgrade.py`** | محتوای دست‌نویس و ارتقای موج ۲۵. |
| `test_*.py` (۲۵ فایل) | تست هر ماژول. |

> `tools/wp-agent/replace_src/` شامل حدود ۹۰ اسکریپت تک‌موجودی است — هر کدام
> یک جایگزینی مشخص متن را در یک یا چند مقاله انجام می‌دهد. این‌ها تاریخ مصرف
> دارند و **در فهرست اصلی نمی‌آیند**؛ فقط باید بدانید که اجرا شده‌اند.

### ۲.۳ عملیات سایت — `tools/ops/`

| ابزار | کار |
|---|---|
| **`site_health.py`** | سنجش سلامت دامنه و وب‌سرور، بدون وابستگی بیرونی. |
| **`probe_urls.py`** | کاوش فقط‌خواندنی آدرس‌ها با کد وضعیت واقعی. |
| **`read_link_report.py`** | خواندن گزارش Broken Link Checker و بیرون‌کشیدن یافته‌های قابل اقدام. |
| **`site_structure.py`** | سنجش ساختار دامپ SQL وردپرس (sqlite3 استاندارد). |
| **`sync_county_status.py`** | همگام‌سازی وضعیت واقعی شهرستان‌ها با سایت زنده. |
| **`gsc_wave_index_audit.py`** | پایش ایندکس موج‌های منتشرشده در Google Search Console. |
| **`domain_typo_fix.py`** | سازندهٔ SQL اصلاح تایپوی دامنه در پایگاه‌داده. |

### ۲.۴ تصاویر — `tools/photos/` و `tools/images/`

| ابزار | کار |
|---|---|
| **`import_photos.py`** | واردکردن تصاویر «مجاز» مکان‌ها از راه پل ایجنت (قالب ۲.۲۲.۹۸+). |
| **`review_originals.py`** | ساخت اثبات بصری موقت و برچسب‌دار پیش از تأیید ویراستار. |
| **`make_featured_cards.py`** | ساخت کارت تصویر شاخص دو‌نیمه (۱۲۰۰×۶۰۰) برای دیدنی‌ها. |
| **`make_topic_cards.py`** | کارت موضوعی برای راهنماها. |
| **`featured_card_art.py`** · **`featured_card_scenes.py`** · **`featured_card_watercolor.py`** | سه سبک تولید کارت. |

### ۲.۵ محتوای تخصصی

| ابزار | کار |
|---|---|
| **`tools/attraction-pipeline/chain.py`** | زنجیرهٔ خودکار «پیش‌نویس ← انتشار» برای مقاله‌های جاذبه. |
| **`…/md_to_attraction_html.py`** | تبدیل مارک‌داون به HTML ساختارمند جاذبه. |
| **`…/readability_fa.py`** | سنجهٔ خوانایی فارسی. |
| **`…/gsc_watch.py`** | پایش GSC برای جاذبه‌ها. |
| **`tools/content-lint/content_lint.py`** | فیلتر محتوای «آموزش کمپینگ و بقا» — جایگزین بازبینی انسانی. |
| **`…/ai_patterns.py`** | الگوهای شناسایی متن هوش مصنوعی. |
| **`…/article_model.py`** | مدل دادهٔ مقاله و اعتبارسنجی. |
| **`…/schema_build.py`** | ساخت schema دادهٔ قالب. |
| **`…/gdoc_convert.py`** · **`…/gdoc_normalize.py`** | تبدیل و نرمال‌سازی از Google Docs. |
| **`…/build_theme_data.py`** · **`…/prepare_26.py`** | آماده‌سازی دادهٔ قالب و بستهٔ ۲۶. |
| **`tools/catalog/build_catalog.py`** | سازندهٔ کاتالوگ یکپارچهٔ محتوا و سئو. |
| **`tools/county-insights/county_insights.py`** | اعتبارسنجی و ادغام «از تجربهٔ مسافرها». |
| **`tools/county-sync/sync_county_meta.py`** | نوشتن کلیدهای شناسنامهٔ شهرستان روی وردپرس. |
| **`tools/season-priority/score.py`** | رتبه‌بندی شهرستان‌ها برای بخش «فصل‌های سفر». |
| **`tools/live-site/update_live_registry.py`** | به‌روزرسانی «شبیه‌سازی سایت زنده» از خروجی افزونهٔ ممیزی. |

### ۲.۶ اینستاگرام — `tools/instagram/`

| ابزار | کار |
|---|---|
| **`render_posts.py`** | رندر کاروسل ۱۰۸۰×۱۳۵۰ با PIL. |
| **`render_story.py`** · **`render_v2.py`** | رندر استوری و نسخهٔ دوم کاروسل. |
| **`build.py`** · **`build_v2.py`** · **`build_wave2/3/4.py`** | پنج نسل سازندهٔ پست (از پایه تا موج ۴). |
| **`captions.py`** | تولید کپشن. |
| **`posts_data.py`** · **`posts_stats_v2.py`** · **`posts_wave2/3/4.py`** | بانک محتوای هر نسل/موج. |
| **`cities.py`** · **`people.py`** · **`databank.py`** · **`iran_stats_bank.py`** · **`records_iran.py`** | بانک دادهٔ شهر، افراد، رکوردها و آمار ایران. |
| **`fetch_places.py`** · **`parse_places.py`** | دریافت و تجزیهٔ دادهٔ مکان. |
| **`post_faces_cities.py`** · **`pilot.py`** | پست چهره‌های شهرها و اجرای آزمایشی. |
| `test_*.py` (۷ فایل) | تست هر ماژول. |

### ۲.۷ پاک‌کننده — `ai_cleaner/` (پکیج مستقل)

| ماژول | کار |
|---|---|
| `cli.py` | خط فرمان: `scan` \| `next` \| `status` \| `revert` |
| `cleaner.py` | موتور اصلی — تطبیق الگو و حذف **کل جمله** (نه بخشی از آن). |
| `patterns.py` | بارگذاری `patterns.yaml` بدون وابستگی بیرونی. |
| `protection.py` | نواحی محافظت‌شده (تیتر، جدول، منبع، لینک). |
| `report.py` | `report.csv` + `report.html` راست‌به‌چپ با diff رنگی. |
| `sources.py` | پاک‌سازی `utm_source=chatgpt.com` و مرتب‌سازی منابع. |
| `github_ops.py` | branch + commit + PR + Release — **هرگز merge، هرگز force**. |

**اجرا:** `python3 -m ai_cleaner scan` — راهنمای کامل در `ai_cleaner/README.md`.

### ۲.۸ ساخت بستهٔ افزونه

| ابزار | خروجی |
|---|---|
| `tools/build-ai-cleaner-plugin.py` | ZIP افزونهٔ `sa-ai-sentence-cleaner` |
| `tools/build-content-metadata-plugin.py` | ZIP افزونهٔ `sa-content-metadata` |
| `tools/build-faq-restore-plugin.py` | ZIP افزونهٔ `sa-faq-restore` |
| `tools/build-link-desk-plugin.py` | ZIP افزونهٔ `sa-link-desk` |
| `tools/build-live-article-audit-plugin.py` | ZIP افزونهٔ `sa-live-article-audit` |
| `tools/build-refs-tables-fix-plugin.py` | ZIP افزونهٔ `sa-refs-tables-fix` |
| `tools/build-seo-meta-fix-plugin.py` | ZIP افزونهٔ `sa-seo-meta-fix` |

> `sa-editorial-fix` اسکریپت ساخت ندارد — ZIP آن با دست بسته شده و در درایو
> (`sa-editorial-fix-1.0.0.zip`) هست. **افزودن `build-editorial-fix-plugin.py`
> یک کار باز است.**

---

### ۲.۹ تحلیل بازار — `tools/btc-intraday/`

نمودار و تحلیل کمی بیت‌کوین (BTCUSDT) برای **هر برش زمانی** در تایم‌فریم‌های
۱/۳/۵/۱۵/۳۰ دقیقه، ۱/۲/۴/۶/۱۲ ساعت و روزانه. دادهٔ خام ۱-دقیقه از آینهٔ گیت‌هابی
Binance خوانده می‌شود (API صرافی در دسترس نیست) و در `data/market/` **خارج از Git**
می‌نشیند. تازگی داده تا ۲۰۲۶-۱۲-۲۷ UTC است و همین در هر گزارش هشدار داده می‌شود.

| ابزار | کار | اجرا |
|---|---|---|
| **`server.py`** | سرور محلی نمودار + API (`/api/slice`, `/api/report`, `/api/meta`) روی `0.0.0.0:8787` | `python3 tools/btc-intraday/server.py --port 8787` |
| **`analysis.py`** | گزارش فارسی یک برش: روند، مومنتوم، نوسان، حجم و خریدار تیکر، سطوح، سشن‌ها، امتیاز جهت‌دار شفاف | `python3 …/analysis.py --tf 15m --last 3d` |
| **`fetch_btc_1m.py`** | دانلود/کش ماهانهٔ ۱-دقیقه + بررسی شکاف و شمارش کندل گمشده | `python3 …/fetch_btc_1m.py --from 2026-01 --to 2026-12` |
| **`btclib.py`** | بازنمونه‌گیری و اندیکاتورها، فقط کتابخانهٔ استاندارد پایتون | کتابخانه‌ای |
| **`chart_image.py`** | رندر PNG هر برش: کندل، EMA، سطوح، POC، پنل RSI/MACD، سرنویس کلیدی (matplotlib) | `python3 …/chart_image.py --tf 1d --last 365d --out year.png` |
| **`trend_stats.py`** | آمار روند: عمق برگشت، احتمال ادامه، بقا، اعتبار شکست ساختار، فیک‌اوت، حساسیت | `python3 …/trend_stats.py --struct 3 --micro 0.8 --md report.md` |
| **`trend_stats_charts.py`** | شش پنل نمودار برای `trend_stats.py` | `python3 …/trend_stats.py --charts-dir samples/` |
| **`hedge_sim.py`** | شبیه‌سازی لانگ+شورت هم‌زمان با کارمزد/اسلیپیج در چهار حالت + نقطهٔ سربه‌سر | `python3 …/hedge_sim.py --days 90 --notional 100 --md report.md` |
| **`hedge_sim_charts.py`** | سه پنل نمودار برای `hedge_sim.py` | `python3 …/hedge_sim.py --charts-dir samples/` |
| **`test_btc_intraday.py`** | آزمون آفلاین بازنمونه‌گیری/اندیکاتور/تحلیل با دادهٔ ساختگی | `python3 tools/btc-intraday/test_btc_intraday.py` |

راهنمای کامل: [tools/btc-intraday/README.md](../tools/btc-intraday/README.md).

## ۳. افزونه‌های وردپرس

همه در `wp-content/plugins/`. **هیچ‌کدام از این‌ها سئو را انجام نمی‌دهد** —
سئو کاملاً در قالب فرزند کدنویسی شده است.

| افزونه | نسخه | وضعیت | کار |
|---|---|---|---|
| **`sa-live-article-audit`** | ۱.۲.۱ | فعال | استخراج کامل مقاله‌های زنده و تطبیق فیلدبه‌فیلد با مخزن. **کاملاً فقط‌خواندنی** — دانلود JSON/CSV + گزارش «یکسان/اختلاف/فقط سایت/فقط مخزن». خروجی‌اش رجیستری `live-articles.json` را می‌سازد. |
| **`sa-content-metadata`** | ۰.۱.۰ | **نصب‌نشده** | نسخهٔ ۰٫۱ فقط‌خواندنی: `/status` و `/export`. بدون مسیر عمومی بی‌نام‌ونشان. |
| **`sa-ai-sentence-cleaner`** | ۱.۱.۰ | فعال | اسکن مقاله‌ها، پیدا کردن جمله‌های پیش‌نویس/هوش مصنوعی/تکراری و حذف **فقط جمله** با پشتیبان. |
| **`sa-editorial-fix`** | ۱.۰.۰ | یک‌بارمصرف | حذف یادداشت‌های تولیدی از متن منتشرشده. قواعدش همان `content_fix.py`. بیش از ۸٪ افت حجم ⇒ دست نمی‌زند. |
| **`sa-faq-restore`** | ۱.۰.۲ | یک‌بارمصرف | بازگرداندن متای `sa_faq` هشت راهنما. فقط وقتی خالی باشد می‌نویسد. |
| **`sa-refs-tables-fix`** | ۱.۰.۰ | یک‌بارمصرف | حذف نشانگر پانویس درون‌متن + تبدیل جدول به فهرست گلوله‌ای. پشتیبان + بازگردانی. |
| **`sa-seo-meta-fix`** | ۱.۰.۰ | یک‌بارمصرف | همگام‌سازی `sa_seo_title`/`sa_seo_description` شش راهنما با نگهبان «مقدار مورد انتظار». |
| **`sa-link-desk`** | ۱.۰.۰ | فعال | صفحهٔ «آمار پیوندها» در پیشخوان: فهرست لینک‌های هر صفحه با شمارش داخلی/بیرونی. |

### چرا هیچ افزونهٔ سئویی نیست

این تصمیم آگاهانه است. همهٔ سئو در `wp-content/themes/sarzaminaryan-child/inc/` است:

| فایل | نقش |
|---|---|
| `seo.php` | ساخت title/description/OG/canonical از `sa_*` |
| `meta-fields.php` | فیلدهای ویرایش با `maxlength` (عنوان ۶۰، توضیح ۱۵۵) |
| `publish-gate.php` | **گیت انتشار** — سه فیلد سئو الزامی است |
| `schema.php` | JSON-LD |
| `citations.php` | `sa_single_h1_filter` — تنزل H1 بدنه به H2 در زمان نمایش |

> **نتیجهٔ عملی:** پوشش `sa_seo_title` برابر **۶۷۴/۶۷۴** است و صفر عنوان
> تکراری وجود دارد — نه به‌خاطر دقت نویسنده، بلکه چون گیت انتشار اجازه نمی‌دهد.

---

## ۴. گوگل شیت: وضعیت و تاریخچه

### ۴.۱ داشبورد اصلی

**`1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg`**
[باز کردن](https://docs.google.com/spreadsheets/d/1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg/edit)
· زبان `en_US` · منطقهٔ زمانی `Asia/Tehran`

| برگه | `sheetId` | چه دارد | تاریخ داده |
|---|---|---|---|
| **OVERVIEW** | `1980908397` | ۱۸ سنجهٔ کلیدی `A4:C21`، زیرعنوان `A2`، جدول میزبان `A23:E30`، مهر زمان `A33` | ۲۰۲۶-۱۲-۱۱ |
| **BROKEN_LINKS** | `1017895802` | خلاصهٔ ۷ ردیفی `A3:D9` (۵+۳۰+۲۸+۳۳+۱۴=۱۱۰) · جدول `A12:G17` · یادداشت‌ها `A20`,`A22` | ۲۰۲۶-۱۲-۱۱ |
| **DUPLICATES** | `1628666796` | خلاصه `A2:B8` · جدول جفت‌ها `A12:I21` | ۲۰۲۶-۱۲-۱۱ |
| **POST_TYPES** | `438266515` | ۴۸۳ شهر / ۹۳ دیدنی / ۶۷ راهنما / ۳۱ استان / ۷ صفحه | ۲۰۲۶-۱۲-۱۱ |
| **SEO** | `397786020` | **بازنویسی‌شده در فاز ۳** — ۱۹ سنجهٔ تأییدشده `A1:C19` · جدول اولویت `A21:C28` · چهار ادعای ردشده `A30:C35` · قاعدهٔ روش `A37` · منابع `A39` | ۲۰۲۶-۱۲-۱۱ |
| **README** | `813819178` | راهنمای برگه‌ها `A3:C14` | ۲۰۲۶-۱۲-۱۱ |

**قاعدهٔ خواندن:** هیچ بازه‌ای بیش از ۱۲۰ ردیف نگیرید — خواندن شیت بزرگ‌تر
بریده می‌شود. برای دادهٔ بیشتر، بازه را تکه کنید.

### ۴.۲ میز کار ویرایش متا (فاز ۱)

**`1qYfzP2KKvxnMQJ1tCyRTyy3siluvr64j6Pzsh2HXPEg`**
[باز کردن](https://docs.google.com/spreadsheets/d/1qYfzP2KKvxnMQJ1tCyRTyy3siluvr64j6Pzsh2HXPEg/edit)

الگوی ۲۵ ردیفی برای «استخراج ← ویرایش ← جایگزاری امن»:

| ستون | معنا |
|---|---|
| `A` `row_id` | شناسهٔ یکتا |
| `B` `wp_id` | شناسهٔ نوشته در وردپرس |
| `C` `post_type` | city / attraction / post / province |
| `D` `slug` | نامک |
| `E` `permalink` | آدرس زنده |
| `F` `base_hash` | هش پایه — اگر عوض شده باشد، نوشتن رد می‌شود |
| `G` `old_value` | مقدار فعلی |
| `H` `metric` | کدام سنجه |
| `I` `issue_code` | کد ایراد |
| `J` `new_value` | مقدار پیشنهادی |
| `K` `status` | pending / approved / applied / rejected |
| `L` `approved_by` | تأییدکننده |

### ۴.۳ شیت اطلاعات اولیه شهرستان‌ها

**`1b16j6X4QikfsBCjy0tFzqt8h5Dna_MbUwlue5gCCx9I`**
[باز کردن](https://docs.google.com/spreadsheets/d/1b16j6X4QikfsBCjy0tFzqt8h5Dna_MbUwlue5gCCx9I/edit)
· ۱۷٬۹۲۸ بایت · آخرین تغییر ۲۰۲۶-۱۲-۱۰

### ۴.۴ شیت تحلیل محتوا (در پوشهٔ اسنپشات)

**`177Ln18f9yZ_IZ95djuhieFKq_EgNPcJtyZwinMzx4wQ`** — «فهرست تحلیلی محتوای سایت — اسنپ‌شات ۲۰۲۶-۱۲-۱۰»
**`1O1NisQDD5f0d33BBCOKGR_8Q0DNprJOoEYZIXeK0oLE`** — «فهرست اسنپ‌شات و وضعیت بررسی — ۲۰۲۶-۱۲-۰۸»

> **محدودیت شناخته‌شده:** ابزار `create_spreadsheet` زبان `fa` و `fa_IR.UTF-8` را
> رد می‌کند. `en_US` کار می‌کند. همچنین `update_sheet_properties` می‌تواند
> `tab_color` بدهد ولی **`right_to_left` را نمی‌تواند** — RTL از راه ابزار
> ممکن نیست و باید دستی تنظیم شود.

---

## ۵. گوگل درایو — فهرست دارایی‌ها

### ۵.۱ پوشهٔ `اسنپشات` — `1WD3X2ZwSxZdkAYdMbLSAUDgRtrpOP99j`

۲۴ فایل. **لب دادهٔ خام اینجاست.**

| فایل | حجم/نوع | چه هست |
|---|---|---|
| `IR_posts.csv` `1D1UTNKWjhi__qJkG-QMXSxcSTkQfM7Ll` | ۱۳٬۳۰۱٬۷۲۱ B · md5 `2ded469a…` | **دامپ کامل ۶۸۱ مقاله** — ورودی کل خط تولید. ستون‌ها: `ID, post_type, post_title, post_name, post_content, post_date, yoast_title, yoast_desc, rank_title, rank_desc, thumbnail_id` |
| `iran.sql` `1TCcj-NVibAB0rRtWVMVacNxMwtq0yW9v` | SQL | دامپ پایگاه داده |
| `haftpair_SA.sql` `1ndAeJmXy_0hBBLkJ3QnsKaUmUyONFg5T` | SQL | دامپ دوم |
| `haftpair_SA.sql.gz` `1wuyIvz8pQoXSrxIR6Vlw4UAYy0tDDxzA` | gzip | همان، فشرده |
| `information_schema.sql` `1Y933fgUBP2T8w02A-Oog0J0HxNvo4kuJ` | SQL | ساختار جداول |
| `information_schema (1).sql` `1fLHPQPg3rFNJUrOBouCmG2NWVT4_FgsL` | SQL | نسخهٔ دوم |
| `localhost.sql.zip` `1YZ8yC8c-da_J8ns1vLrUBa9eTC9eeAkb` | zip | دامپ محیط محلی |
| `iran.json` `1La4plHRDgEm-3nLOSg2URJx7K8iY_WDq` | JSON | دادهٔ استان/شهرستان |
| `places.json` (۲ نسخه) `1sqUJTjeXiH0ipk…` · `19ovbAtPwOtgZyN…` | JSON | دادهٔ مکان‌ها |
| `backup-sarzaminaryan.ir-12-10-2026.tar.gz` `18uye4Rg5tsuaVh5SWY7dR6e2rhtSi4s_` | tar.gz | **پشتیبان کامل سایت** |
| `site-analysis-sanitized-20261210.zip` `1Mdr0Kq3Kj5m6ydo8wGlUIlwosk_LeNLn` | zip | تحلیل پاک‌سازی‌شده |
| `audit-report-20261209-181719.json` `1KnFse7qjqwVbMDCoKebyIeaRXAjDEeci` | JSON | گزارش ممیزی ۰۹-۱۲ |
| `audit-report-…csv` `1LTy96WcWAMYVuIHWXgDKZIcKOY0scyQ-` | CSV | همان، جدولی |
| `live-articles-20261209-181737.json` `1NFj5o3KLDu0WHCLT_g-0_bGOe9zlmWfw` | JSON | رجیستری ۰۹-۱۲ |
| `live-articles-…csv` `1nrJS5FnZ8AqDOOdKnWStmv6YHn3wv5Hp` | CSV | همان، جدولی |
| `audit-report-20261207-130729.json` `11nVs3TlNhsVot2QX2vOOxV81xPtijU-Z` | JSON | ممیزی ۰۷-۱۲ |
| `audit-report-…csv` `1m6krUIo_59dlwFhe-_dcrFkHtwAbCPbo` | CSV | همان |
| `live-articles-20261207-130753.json` `15g3-EvIQkITO8E08af1ORMy7X1PGfito` | JSON | رجیستری ۰۷-۱۲ |
| `live-articles-…csv` `1dc3fObr7K83ycvpHABLGiIRLZASuQqVf` | CSV | همان |
| `Screenshot_…jpg` `16O377Q3GYW8DvgXy6JTLyt97Fmrko0Ew` | JPG | اسکرین‌شات |

> **هشدار:** پوشهٔ `اسنپشات` در یک مقطع `anyone/reader` شد و سپس با
> `make_private` به حالت خصوصی برگشت. اگر لازم شد دوباره به اشتراک بگذارید،
> پس از کار **حتماً خصوصی کنید**.

### ۵.۲ بسته‌های ZIP افزونه‌ها — ریشهٔ درایو

| فایل | نسخه |
|---|---|
| `sa-editorial-fix-1.0.0.zip` `11Qm8IlNIq9AROesEQPs3k1mIQKA0Kadt` | ۱.۰.۰ |
| `sa-live-article-audit-1.2.1.zip` `1AwW8RGoDtc4J_iSybF5oiAbssOtKsZo6` | ۱.۲.۱ |
| `sa-live-article-audit-1.2.0.zip` `1VJTjB7lJq6qDFkpzqSj0mL__6b9MkzZu` | ۱.۲.۰ |
| `sa-province-covers-1.0.0.zip` `1ey5dF-UuesLw7A2F87in-CW6vNucHqat` | ۱.۰.۰ |
| `sa-link-desk-1.0.0.zip` `14DFvm4QgNGS2cY9Zs6dyeL6sy7vxMb7_` | ۱.۰.۰ |

### ۵.۳ پوشه‌های مرتبط دیگر

| پوشه | `id` | چه دارد |
|---|---|---|
| `اطلاعات اولیه شهرستان‌ها` | `1U3UdLclKTwZHGKTyiL1ma_NVi-fgnzU9` | ~۲۰۰ زیرپوشه به تفکیک «استان - شهرستان» + سند واحد هر شهرستان |
| `Site Structure` | `1byXCAvARSYfcMXzKGHEYdIuZ_KBrnug1` | نقشهٔ ساختار سایت |
| `S.A.1 — پشتیبانی` | `1OFhZs1yJ9ZSM3m-_fgakFuJOojKIkjjJ` | (خالی در آخرین بررسی) |
| `S.A.1-transfer-2.18.12` | `1O3amP0kVpcPDbnhveGwowEmixexCHc-k` | بستهٔ انتقال نسخه |
| `S.A.1-batches-6-7-images-and-recovery` | `1UuLp1M5Co1nSVvsEw5XdKfPRBBw6i2GY` | دسته‌های ۶–۷ + بازیابی |
| `UpdraftPlus` (۲ نسخه) | `11P-cJ_Pt1u0TwAM0HyVA5NBdfmz1p4ct` · `1-oMZzvIWLXpOIk8kSljnl5DK8GcFYaKS` | پشتیبان‌های افزونهٔ وردپرس |
| `Noindex` | `1pF3aIPnXSN40quoO-7hX_fb78mLsJwnf` | فهرست صفحات noindex |
| `Index console google` | `1h4e9RUllsYLwGOkYkK21MAbz6_HvEQIw` | دادهٔ GSC |
| `S.A.1 — پشتیبانی` | — | فایل‌های بازیابی |

**فایل‌های GSC در ریشه (ZIP):**
`https___sarzaminaryan.ir_-Performance-on-Search-2026-12-04.zip` `1Ep_LV66llcTxIBfLw49jwPJ2LwuP_6UG`
`https___sarzaminaryan.ir_-Breadcrumbs-Valid-2026-12-04.zip` `1RmN3Oa2M5O9u0DgvtuvWwxy1I5FguFGl`

### ۵.۴ آنچه در درایو **نیست** یا نامرتبط است

درایو این حساب پوشه‌های شخصی هم دارد که به پروژه ربطی ندارند
(`Haircut`, `piano_laxpartem`, `En-apk`, `LearnEn …`, `Subtitle interstellar`,
`women-haircut-app…`, `english-learning-flashcard-app…`, `interstellar-2014-All.zip`).
**این‌ها در این سند ثبت نمی‌شوند.**

---

## ۶. Supabase — پایگاه دادهٔ آینه

**پروژه:** `yesseutgyatmxsaswghb` · PostgreSQL ۱۷.۱۱
**URL:** `https://yesseutgyatmxsaswghb.supabase.co`
**کلید عمومی (publishable):** `sb_publishable_1pzbVrxMNXuSUgk03qRqyg_bRr73Om4`

> **مهم:** کلید فقط در هدر `apikey` کار می‌کند. اگر در
> `Authorization: Bearer` بگذارید، **۴۰۱** می‌گیرید.

### ۶.۱ جداول

| جدول | ردیف | چه دارد |
|---|---|---|
| `cm_posts` | ۶۸۱ | `wp_id, post_type, post_title, post_name, post_date, thumbnail_id, content_html, content_text, word_count, content_hash, import_id, imported_at` |
| `cm_post_meta` | ۶۸۱ | `wp_id, yoast_title, yoast_desc, rank_title, rank_desc, import_id, imported_at` — **ستون‌های `sa_*` اینجا نیست** |
| `cm_links` | ۴٬۳۳۰ | `id, from_wp_id, href, url, link_type, target_wp_id, occurrences` |
| `cm_dups` | ۰ | جفت‌های تکراری (روش `trgm`) |
| `cm_imports` | ۱ | لاگ ورود داده |
| `cm_config` | — | `ingest_open` / `ingest_budget` |

### ۶.۲ ویوها

| ویو | چه می‌دهد |
|---|---|
| `cm_overview` | خلاصهٔ کلی |
| `cm_dup_report` | گزارش جفت‌های تکراری |
| `cm_slug_map` | **ساخته‌شده در فاز ۳** — `post_name, wp_id=min, n, types`. برای پرکردن `target_wp_id` |

### ۶.۳ RPCها

| تابع | امضا | کار |
|---|---|---|
| `cm_ingest_csv` | — | ورود دسته‌ای CSV |
| `cm_ingest_links` | — | ثبت لینک‌ها |
| `cm_ingest_dups` | `(p_pairs jsonb, p_key text, p_clear bool)` | ثبت جفت‌های تکراری. نگهبان پنجره + بودجه (`42501`). `p_clear` فقط `method='trgm'` را پاک می‌کند. برمی‌گرداند `{ok, pairs, budget_left}` |
| `cm_close_ingest` | `()` | بستن پنجرهٔ نوشتن |
| `cm_compute_dups` / `_trgm` | — | **متروک** — تایم‌اوت می‌خورد |

### ۶.۴ مدل امنیتی

- RLS روی همهٔ `cm_*` **بدون هیچ policy**
- نوشتن فقط از راه RPCهای `security definer`
- پنجرهٔ نوشتن: `cm_config.ingest_open = 'on'` + سقف `ingest_budget`
- بودجه = `sum(rows_seen)` ≤ `ingest_budget`

**باز و بسته کردن پنجره:**
```sql
update public.cm_config set value='on' where key='ingest_open';   -- باز
select public.cm_close_ingest();                                   -- بسته
```

### ۶.۵ وضعیت فعلی داده

| سنجه | مقدار |
|---|---|
| کل مقالات | ۶۷۴ (+ ۷ صفحه) |
| city / attraction / guide / province | ۴۸۳ / ۹۳ / ۶۷ / ۳۱ |
| میانهٔ واژه | ۱٬۵۱۹ |
| لینک ثبت‌شده | ۴٬۳۳۰ (۴٬۰۲۵ داخلی / ۳۰۵ بیرونی) |
| `target_wp_id` حل‌شده | ۳٬۸۳۵ از ۴٬۳۳۰ |
| جفت تکراری ≥۰.۷۰ | **۰** |

> **تلهٔ شناخته‌شده:** پرس‌وجوی چنددستوری (`;`) در `execute_query` فقط
> **نتیجهٔ آخرین دستور** را برمی‌گرداند. هر بررسی را جداگانه بفرستید.

---

## ۷. Linear — مدیریت کار

**تیم:** `Lakanz-arena-sa` · کلید `LAK`
**URL:** `https://linear.app/lakanz-arena-sa`

| شماره | موضوع | فاز |
|---|---|---|
| `LAK-29` | تسک فاز ۱ | ۱ |
| `LAK-30` | تسک فاز ۱ | ۱ |
| `LAK-31` … `LAK-39` | «متادیتا» — ۹ تسک زیرمجموعهٔ خط تولید | ۱ |
| **`LAK-40`** | فاز ۳ / P1 — **بازنویسی ۱۰ جاذبهٔ شاخص** (زیر ۶۰۰ واژه) | ۳ |
| **`LAK-41`** | فاز ۳ / P1 — **۳۹ شهرستان بدون لینک ورودی** (ناسازگاری نامک `-city`) | ۳ |
| **`LAK-42`** | فاز ۳ / P2 — ۵ لینک درونی شکسته در ۲ مقاله | ۳ |

**همتای GitHub:** LAK-40↔#429 · LAK-41↔#430 · LAK-42↔#433
(#432 همتای لینیر ندارد — فقط GitHub)

> هر تسک لینیر در شرحش مسیر فایل مرجع و سنجهٔ پذیرش دارد. اگر تسکی را
> ببندید، شماره‌اش را از این جدول حذف **نکنید** — وضعیت را به‌روز کنید.

---

## ۸. Notion — پایگاه دادهٔ دانش

**صفحه:** `A-31` · `id: 43331fb0…`
**Data source:** `4a707cb7…`

چه چیزی اینجاست: خلاصهٔ یافته‌های فاز ۱ و برنامهٔ خط تولید متادیتا.
تسک‌ها در Linear می‌مانند؛ نوشن برای **دانش پایدار** است نه پیگیری کار.

> **محدودیت:** نوشن حدود ۳ درخواست در ثانیه تحمل می‌کند. برای نوشتن دسته‌ای
> فاصله بگذارید. نوشتن در Projects-v2 **ممنوع** است.

---

## ۹. دستورهای پرکاربرد

### ممیزی و تحلیل
```bash
python3 tools/content-metadata/seo_audit.py --out tools/content-metadata/runs/seo-audit.json
python3 tools/content-metadata/analyze_links.py --check --all-links --workers 8
python3 tools/content-metadata/dup_check.py --push
python3 tools/ops/probe_urls.py --from-db
python3 tools/ops/site_health.py
```

### پایگاه داده
```bash
python3 tools/content-metadata/import_csv.py --batch 40
python3 tools/content-metadata/arm_ingest.py --open
python3 tools/content-metadata/arm_ingest.py --close
```

### وردپرس (تنها راه تغییر متن)
```bash
python3 tools/wp-agent/wp_agent.py probe
python3 tools/wp-agent/wp_agent.py update --id 1298 --content-file draft.html
python3 tools/wp-agent/wp_agent.py restore --id 1298
```

### تست
```bash
python3 -m pytest -q
python3 tools/wp-agent/test_build_gate.py
python3 tools/wp-agent/test_workflow_safety.py
```

### گیت
```bash
git push origin arena/0624e46b-s-a-1     # هرگز force-push نکنید
```

---

## ۱۰. عیب‌یابی — تله‌های شناخته‌شده

| نشانه | علت | راه‌حل |
|---|---|---|
| `SSL_ERROR_SYSCALL` در curl | سندباکس شبکهٔ عمومی ندارد؛ فقط `gh` و کانکتورها بیرون می‌روند | از `gh` یا کانکتور استفاده کنید |
| `401` از Supabase | کلید در هدر اشتباه | `apikey:` نه `Authorization: Bearer` |
| `42501` از `cm_ingest_dups` | پنجرهٔ نوشتن بسته است | `arm_ingest.py --open` |
| `cm_compute_dups` تایم‌اوت | تری‌گرام روی ۶۷۹ سند سنگین است | از `dup_check.py` استفاده کنید |
| `execute_query` فقط آخرین نتیجه را می‌دهد | محدودیت ابزار | هر بررسی را جدا بفرستید |
| `create_spreadsheet` زبان `fa` را رد می‌کند | محدودیت ابزار | `en_US` بدهید |
| `batch_update_values` خطای بازه | طول داده با بازه نمی‌خواند | بازه را دقیق به اندازهٔ داده بدهید |
| نقشهٔ «سایت» اعداد بزرگ‌تر از دیتابیس می‌دهد | رجیستری کهنه است (۵۵ جاذبهٔ تازه ندارد) | `db-truth.json` و [§۰ سند نقشهٔ راه] |
| `post_content` با پل رد می‌شود | عمدی است | `wp_agent.py update --content-file` |
| `gh secret list` ۴۰۳ | دسترسی ندارد | از راه دیگری بررسی کنید |
| خواندن شیت بریده می‌شود | بازه > ۱۲۰ ردیف | تکه کنید |

### تلهٔ ویژهٔ این پروژه: رجیستری کهنه

`docs/live-site/registry/live-articles.json` اسنپ‌شات **۲۰۲۶-۱۱-۱۱** با ۶۲۲
رکورد است، ولی دیتابیس ۶۷۴ مقاله دارد. **۵۵ جاذبه پس از آن تاریخ منتشر شده‌اند.**

هر تحلیلی که فقط روی رجیستری بنا شود، این چهار عدد را غلط می‌دهد:

| ادعای رجیستری | واقعیت دیتابیس |
|---|---|
| ۱۵۴ یتیم | **۲۸** یتیم واقعی (پایین را بخوان) |
| ۱۲۲ H1 تکراری | **۰** در HTML نهایی |
| ۱۰۰ لینک شکسته | **۵** |
| ۵۸۹ بدون تصویر | **۵۴** |

#### تفکیک دقیق «یتیم» — ۴۸۳ شهر، سه دسته

معیار «بدون لینک ورودی» را باید دو چیز جدا دید، چون `cm_links.target_wp_id`
همیشه حل نمی‌شود:

| دسته | تعداد | معنا | اقدام |
|---|---|---|---|
| لینک حل‌شده | **۴۴۳** | لینک ورودی دارند و `target_wp_id` پر است | — |
| لینک هست، حل نشده | **۱۲** | ۶۱ لینک `/city/<slug>/` در بدنه هست (تهران ۲۰، سمنان ۶، زنجان ۶، ایلام ۶، کرمان ۵، اردبیل ۵، بوشهر ۴، قزوین ۳، یزد ۲، قم ۲، کرمانشاه ۱، دلیجان ۱) ولی `target_wp_id` خالی است | **مشکل ثبت، نه محتوا** — رفع در `analyze_links.py` |
| هیچ لینکی ندارد | **۲۸** | واقعاً در بدنهٔ هیچ صفحه‌ای لینک ندارند | **کار واقعی** |

> **تصحیح سوم — نهایی:** هر دو عدد قبلی (۴۲ و ۲۸) هنوز **بیش‌برآورد** بودند،
> چون ابزار **لینک‌های قالبی** را نمی‌دید. با احتساب آن‌ها:

| منبع لینک | فایل | در `cm_links`؟ |
|---|---|---|
| لینک داخل متن مقاله‌ها | بدنهٔ نوشته‌ها | ✅ بله |
| **کارت شهرستان در صفحهٔ استان** | `design-2026.php:818` | ❌ نه |
| **بلوک همسایه‌های هم‌استان** | `single-city.php:46` | ❌ نه |
| **همان بلوک در شناسنامه** | `section-identity.php:466` | ❌ نه |

> ### عدد نهایی: صفر یتیم واقعی
>
> ۴۰ شهر «بدون لینک بدنه» در دیتابیس زنده:
> **۳۲ کارت استان دارند** و **۸ مرکز استان‌اند** (صفحهٔ شهر و استانشان یکسان است).
> هیچ شهرستانی بدون لینک ورودی نیست.

**اعتبارسنجی زندهٔ ۲۰۲۶-۱۲-۱۱ — سه تست مستقل:**

| تست | نتیجه |
|---|---|
| `/city/ramshir/` | صفحه سالم: ۲٬۲۸۰ واژه، `CTY-RAMSHIR`، تصویر شاخص، شناسنامه کامل |
| `/province/khuzestan/` | کارت **«شهرستان رامشیر»** با لینک در فهرست ۲۹ شهرستان |
| `/province/kermanshah/` | هر ۴ شهر فهرست — کنگاور، ثلاث باباجانی، گیلانغرب، هرسین — کارت لینک‌دار دارند |

**پس آن ۲۸ شهر، باقیمانده‌های بازنویسی‌نشده نیستند.** محتوایشان تازه است
(توضیحات کارت‌ها «نقشه همسایگان» و «بهترین فصل سفر» را ذکر می‌کنند) و
همه در رجیستری `data/counties.php` با استان درست ثبت شده‌اند.

> **درس روش:** قبل از هر عدد «یتیم»، باید **هر سه منبع لینک** شمرده شود.
> `seo_audit.py` حالا این کار را می‌کند (`template_inbound()`) و
> تفکیک `body_orphan` / `covered_by_template` / `true_orphan` می‌دهد.
> آزمون رگرسیون: `tools/content-metadata/test_seo_audit.py`

### دسته‌بندی ۴۴ صفحهٔ نازک (زیر ۱٬۰۰۰ واژه) — ۲۰۲۶-۱۲-۱۱

**مبنای عدد:** `word_count` در `cm_posts` برابر تعداد فاصله‌های متن است و
دقیقاً قابل اعتماد است. ۴۴ = ۳۲ شهرستان + ۱۲ جاذبه. آن ۷ «صفحه»
(تماس/درباره/حریم) محتوای تحریریه نیستند و در دسته‌بندی نمی‌آیند.

#### دستهٔ A — ۱۰ جاذبهٔ شاخص «گنجینه دیدنی‌های ایران»

میانه **۴۹۰ واژه**. همه `inbound` بین ۵ تا ۹ دارند — یعنی **لینک دارند
ولی محتوا کم است**. اینها معروف‌ترین جاذبه‌های ایران‌اند و کم‌محتوایی‌شان
بیشترین آسیب سئویی را دارد.

| # | جاذبه | واژه | ورودی | استان / شهرستان |
|---|---|---|---|---|
| ۱ | حرم شاهچراغ | ۴۴۵ | ۵ | فارس / شیراز |
| ۲ | سی‌وسه‌پل | ۴۶۲ | ۷ | اصفهان / اصفهان |
| ۳ | پل خواجو | ۴۶۶ | ۵ | اصفهان / اصفهان |
| ۴ | نقش رستم | ۴۷۱ | ۸ | فارس / مرودشت |
| ۵ | کلیسای وانک | ۴۸۶ | ۹ | اصفهان / اصفهان |
| ۶ | باغ ارم | ۴۹۴ | ۸ | فارس / شیراز |
| ۷ | شهر ساسانی بیشاپور | ۴۹۹ | ۵ | فارس / کازرون |
| ۸ | آبشار مارگون | ۵۱۱ | ۶ | کهگیلویه و بویراحمد / بویراحمد |
| ۹ | مجموعه وکیل | ۵۲۶ | ۶ | فارس / شیراز |
| ۱۰ | پاسارگاد | ۵۳۷ | ۷ | فارس / پاسارگاد |

> **اینها موج A نقشهٔ راه‌اند.** هدف: ۴۹۰ ← ۱٬۵۰۰ واژه.

#### دستهٔ B — ۲ پیست اسکی

| جاذبه | واژه | ورودی | استان / شهرستان |
|---|---|---|---|
| پیست اسکی آبعلی | ۸۸۶ | ۵ | تهران / دماوند |
| پیست اسکی شمشک | ۹۲۵ | ۵ | تهران / شمیرانات |

نزدیک آستانه — با ۱۰۰ تا ۳۰۰ واژه اضافه از فهرست نازک خارج می‌شوند.

#### دستهٔ C — ۳۲ شهرستان زیر ۱٬۰۰۰ واژه

میانه **۷۵۱ واژه** · دامنه ۷۱۵–۹۹۱ · **۱۴ استان** · هر ۳۲ در
`data/counties.php` با استان درست.

| استان | تعداد | شهرستان‌ها (واژه) |
|---|---|---|
| **مرکزی** | ۶ | کمیجان ۷۴۰ · آشتیان ۷۴۸ · زرندیه ۷۴۹ · دلیجان ۷۵۴ · تفرش ۷۵۵ · محلات ۷۶۸ |
| **چهارمحال و بختیاری** | ۵ | کوهرنگ ۷۲۰ · کیار ۷۲۴ · اردل ۷۲۶ · بن ۷۳۲ · فلارد ۷۳۹ |
| **ایلام** | ۴ | ایوان ۷۶۴ · آبدانان ۷۶۷ · هلیلان ۷۶۹ · ملکشاهی ۷۷۳ |
| **اردبیل** | ۳ | کوثر (گیوی) ۷۵۱ · بیله‌سوار ۸۸۵ · نمین ۹۹۱ |
| **اصفهان** | ۳ | فریدونشهر ۷۴۳ · ورزنه ۷۵۱ · خوانسار ۷۹۴ |
| **بوشهر** | ۲ | دیر ۷۸۵ · عسلویه ۸۸۰ |
| **گلستان** | ۲ | کردکوی ۷۱۹ · گالیکش ۷۲۷ |
| **یزد** | ۱ | مروست ۷۱۵ |
| **هرمزگان** | ۱ | سیریک ۷۲۳ |
| **خراسان شمالی** | ۱ | بام و صفی‌آباد ۷۴۰ |
| **خراسان جنوبی** | ۱ | فردوس ۷۴۱ |
| **کهگیلویه و بویراحمد** | ۱ | دنا ۸۷۵ |
| **البرز** | ۱ | طالقان ۹۷۰ |
| **آذربایجان غربی** | ۱ | شوط ۹۸۴ |

**۴ شهرستان بدون لینک بدنه:** بن، بام و صفی‌آباد، دلیجان، دنا
(بقیه ۲۸ کارت استان دارند — طبق اصلاح لینک قالبی).

#### اولویت پیشنهادی بازنویسی

| اولویت | گروه | چرا |
|---|---|---|
| **P1** | A — ۱۰ جاذبه | معروف‌ترین صفحه‌های سایت، کمترین محتوا، بیشترین رقابت |
| **P2** | مرکزی + چهارمحال + ایلام (۱۵ شهر) | سه خوشهٔ بزرگ استانی — بازنویسی موجی |
| **P3** | B — ۲ پیست + اردبیل ۹۹۱/۸۸۵ | اختلاف کم با آستانه، اصلاح سریع |
| **P4** | ۱۲ شهرستان تک‌استانی | پس از خوشه‌ها |

#### نکتهٔ فنی مهم برای تصمیم‌گیری

صفحه‌های زنده **غنی‌تر** از متن ذخیره‌شده‌اند: شناسنامهٔ ۹ فیلدی،
جاذبه‌های شهرستان، ۵ پرسش متداول، همسایه‌ها و فهرست شهرستان‌های هم‌استان
همه از داده/قالب رندر می‌شوند و در `word_count` نیستند.

**اما** هیچ‌کدام از این‌ها متن تحریریه نیستند — و همان چیزی است که رتبه
می‌گیرد. دوستان: جاذبه‌های رندرشده در صفحهٔ مروست توضیح یک‌خطی
«از جاذبه‌های شناخته‌شده و قابل بازدید این شهرستان» دارند، نه راهنمای واقعی.
پس کم‌محتوایی **واقعی** است، اما شدتش کمتر از آن است که ۷۱۵ واژه نشان می‌دهد.

**۷ نامک شکسته در `/city/`** (همان ۵ لینک شکستهٔ فاز ۳):
`/city/{abarkuh, ahvaz, ashkezar, mehriz, semnan, yazd}-city/` و
`/city/bushehr-county/` — هیچ‌کدام نامک واقعی نیستند.
نامک درست: `abarkuh`, `ahvaz`, `ashkezar`, `mehriz`, `semnan`, `yazd`, `bushehr`.

> **قاعده:** هیچ یافته‌ای به گزارش نمی‌رسد مگر با **پاسخ HTTP زنده** یا
> **دامپ کامل دیتابیس** تأیید شود. گراف رجیستری فقط «مشکوک» علامت می‌زند.

---

## ۱۱. بازنشسته

هیچ ابزاری هنوز بازنشسته نشده.

<!--
الگو برای آینده:
| ابزار | تاریخ بازنشستگی | دلیل | جانشین |
|---|---|---|---|
-->

---

### تشخیص اسنپ‌شات سرچ‌کنسول ۲۰۲۶-۱۲-۱۱ — «بعضیا درست نشدند»؟

**پاسخ:** هیچ‌کدام «درست نشده» نیست. **۳۲۸ از ۳۳۰ ردیف امروز زنده و سالم‌اند؛
صفر خرابی واقعی.** مشکل کهنه‌بودن گزارش GSC است، نه سایت.

| دسته GSC | ردیف | امروز سالم | خراب | حکم |
|---|---:|---:|---:|---|
| Excluded by noindex | ۱۵۰ | ۱۵۰ | ۰ | ۱۴۸ در نقشهٔ سایت ⇒ دروازه اجازه می‌دهد |
| Discovered – not indexed | ۱۱۳ | ۱۱۳ | ۰ | همه در نقشهٔ سایت؛ منتظر خزش |
| Page with redirect | ۴۷ | ۴۷ | ۰ | **۴۷ عمدی و درست** |
| Crawled – not indexed | ۱۶ | ۱۶ | ۰ | همه در نقشهٔ سایت |
| Not found (404) | ۳ | ۳ | ۰ | هر سه زنده ۲۰۰ (GSC کهنه) |
| Duplicate canonical | ۱ | ۱ | ۰ | canonical خود-ارجاع است |
| **جمع** | **۳۳۰** | **۳۳۰** | **۰** | |

#### پیشرفت واقعی (تأیید داده)

| سنجه | ۲۰۲۶-۱۱-۲۸ | ۲۰۲۶-۱۲-۱۱ | تغییر |
|---|---:|---:|---|
| شهرستان noindex | ۸۲ | ۲ | **−۸۰** |
| شهرستان `no_places` | ۶۳ | ۰ | **−۶۳** |
| شهرستان زیر ۷۰۰ واژه | ۱۲ | ۰ (کمینه ۷۱۵) | **−۱۲** |
| ۴۰۴ واقعی | ۳ | ۰ | **−۳** |
| شهر در نقشهٔ سایت | ۳۶۰ | **۴۸۳** | **+۱۲۳** |

#### ۳ اقدام باقی‌مانده (هیچ‌کدام خرابی سایت نیست)

| # | مورد | اقدام | صاحب |
|---:|---|---|---|
| ۱ | ۱۴۸ شهر تازه‌برگشته | Request Indexing، ۱۰–۱۵ در روز | مالک |
| ۲ | `/city/borazjan/` | Request Removal (ریدایرکتش درست است) | مالک |
| ۳ | `/city/isfahan-city/` | Validate Fix (canonical خود-ارجاع است) | مالک |

#### درس فنی — **دو تله که هر آمارگیری را می‌شکند**

1. **نامک پسوندی باگ نیست.** ۱۰ شهرستان (`ardabil-city`، `tehran-city`، …) در
   رجیستری پسوند دارند، ولی صفحهٔ زنده بدون پسوند است. کد این را در سه لایه
   مدیریت می‌کند (`sa_county_of_post`، `sa_tarin_ha_link`، `sa_county_profile_slug_candidates`).
   **تغییر رجیستری، سه فایل داده و دو تست را می‌شکند.** مرجع: `docs/county-slug-convention.md`.
2. **نبود در نقشهٔ سایت یعنی ۳۰۱ یا noindex، نه «منتشرنشده».** دو فیلتر مستقل
   صفحه‌ها را از نقشه بیرون می‌گذارند: `sa_seo_sitemap_exclude_thin_city`
   (`inc/seo.php:1205`) و `sa_redirect_sitemap_exclusion` (`inc/redirects.php:383`).

**سند کامل:** `docs/live-site/gsc-snapshot-2026-12-11-diagnosis.md`

## ۱۲. تاریخچهٔ این سند

| تاریخ | تغییر |
|---|---|
| ۲۰۲۶-۱۲-۱۱ | **نسخهٔ ۱٫۰** — ساخت اولیه پس از فاز ۳: ۱۰۸ ابزار (۸ افزونه + ۱۰۰ ربات/ماژول/اسکریپت)، ۴۵ فایل و پوشهٔ Drive، ۱۱ شیت، ۲۱ شیء Supabase، ۱۵ تسک Linear، ۲ صفحهٔ Notion. شیت «صندوق ابزار» با شناسهٔ `1VgdnSoflpzhtMs8RRHkjN7kB6jvl6FD7KplmowjmJCo` و ۷ برگه ساخته شد. منبع دادهٔ ماشین‌خوان `tools/toolbox/build_toolbox.py` + ۶ CSV اضافه شد. |

# کاتالوگ جامع محتوا، سئو و عیب‌یابی سرزمین آریان (`sarzaminaryan.ir`)

> **آخرین بازتولید خودکار:** `2026-12-08` (`۱۴۰۵/۰۹/۱۷`) | **ابزار بازتولید:** `python3 tools/catalog/build_catalog.py`
> این پوشه مرجع واحد، طبقه‌بندی‌شده و قابل‌ردیابی تمام بخش‌های کاری سایت است و داده‌های **رجیستری سایت زنده**، **جدول ۳۴ موج شهرستان‌ها**، **خوشه‌های ۱۰۰گانه**، **پیش‌نویس‌های محلی/سوپابیس** و **گزارش سرچ کنسول گوگل (`2026-12-08`)** را در یک نما یکپارچه می‌کند.

---

## ۱. پیوندهای مستقیم و نمایان همهٔ بخش‌های کاری (سایت زنده + مخزن + ابزارهای متصل)

| بخش کاری | پیوند زنده روی سایت | کاتالوگ تحلیلی و عیب‌یابی در مخزن | پوشهٔ پیش‌نویس / منبع داده در مخزن | وضعیت کلان |
|---|---|---|---|---|
| **صفحهٔ اصلی و هاب‌ها** | [sarzaminaryan.ir](https://sarzaminaryan.ir/) | [گزارش فرصت‌های سئو و عیب‌یابی](./SEO-DIAGNOSTICS-2026.md) | [`docs/live-site/site-link-graph.md`](../docs/live-site/site-link-graph.md) | فعال |
| **۱. شهرستان‌ها (`city` CPT)** | [آرشیو شهرستان‌ها](https://sarzaminaryan.ir/city/) | [**کاتالوگ ۴۸۳ شهرستان (موج ۱ تا ۳۴)**](./01-counties.md) | [`tools/wp-agent/replace_src/data/`](../tools/wp-agent/replace_src/data/) · [`docs/live-site/county-articles/`](../docs/live-site/county-articles/INDEX.md) · [`docs/live-site/briefs/`](../docs/live-site/briefs/) | **308** نسخهٔ v3 زنده / **175** باقی‌مانده |
| **۲. استان‌ها (`province` CPT)** | [آرشیو استان‌ها](https://sarzaminaryan.ir/province/) | [**کاتالوگ ۳۱ استان ایران**](./02-provinces.md) | [`docs/live-site/province-articles/`](../docs/live-site/province-articles/INDEX.md) | **31/۳۱** استان منتشرشده |
| **۳. جاذبه‌های گردشگری (`attraction` CPT)** | [آرشیو جاذبه‌ها](https://sarzaminaryan.ir/attraction/) | [**کاتالوگ جاذبه‌های زنده و پیش‌نویس‌های خوشه‌ای**](./03-attractions.md) | [`docs/live-site/attraction-drafts/`](../docs/live-site/attraction-drafts/) · [`topic_clusters_100.json`](../tools/wp-agent/topic_clusters_100.json) | **94** جاذبهٔ زنده + **61** پیش‌نویس محلی آماده |
| **۴. آموزش‌های کمپینگ و سفر (`post` / `guide`)** | [هاب راهنماهای سفر](https://sarzaminaryan.ir/travel-guide/) | [**کاتالوگ ۶۷ مقالهٔ کمپینگ و بقا**](./04-camping-guides.md) | [`docs/camping-education/articles/`](../docs/camping-education/articles/) · [`ARTICLE-STANDARD.md`](../docs/camping-education/ARTICLE-STANDARD.md) | **67/۶۷** زنده (4 جفت URL دوگانه در GSC) |
| **۵. قالب مرجع مارک‌داون ۲۰۲۶** | — | [**قالب استاندارد YAML + Markdown مقالات**](./TEMPLATE-2026-ARTICLE.md) | [`docs/live-site/county-selected-template.md`](../docs/live-site/county-selected-template.md) | هم‌تراز با استاندارد ۲۰۲۶ گوگل |

### پیوندهای سامانه‌های بیرونی متصل (High-Value Connectors)
- **Google Sheets (سرچ کنسول ۲۰۲۶-۱۲-۰۸):** [گزارش عملکرد سرچ کنسول گوگل (`1qoV_r3Z7IU...`)](https://docs.google.com/spreadsheets/d/1qoV_r3Z7IU-gtDc0YcrqTxrZG246Lc0eo0LSyNnKSvY/edit) — ذخیرهٔ ساختاریافته در [`content-catalog/data/gsc-2026-12-08.json`](./data/gsc-2026-12-08.json)
- **Linear (مدیریت دسته‌های ۵تایی):** تیم `LAK` — پروژه‌های `Sarzamin Aryan — SEO Audit & Content Roadmap` و `S.A.1 — رفع ۱۱ ایراد بازبینی v1`
- **Notion (ثبت یافته‌های سئو و متدولوژی ممیزی):** دیتابیس `SEO Findings Register — Sarzamin Aryan` (`fd266d34-d94c-441f-b354-aab492dac51a`) و سند `SEO audit — workstreams & benchmark method`
- **Supabase (بانک پیش‌نویس و ۲۰۴ منبع مستند):** پروژهٔ `yesseutgyatmxsaswghb` (`public.articles`: ۱۹ ردیف، `public.sources`: ۲۰۴ منبع و URL رسمی)

---

## ۲. خلاصهٔ وضعیت عددی کل محتوای سایت

| شاخص | مقدار | توضیح عملیاتی |
|---|---:|---|
| کل شهرستان‌های هدف (`county-waves.json`) | **483** | در قالب ۳۴ موج استاندارد |
| شهرستان‌های بازنویسی‌شده و زنده (نسخهٔ منتخب v3) | **308** | موج‌های `w01` تا `w24` کامل + ۱۳ شهر موج `w25` (دسته‌های الف، ب، پ) |
| شهرستان‌های در صف فوری (`w25` دستهٔ ت) | **7** | `firuzabad`, `esfarayen`, `sardasht`, `qayenat`, `azarshahr`, `astaneh-ashrafiyeh`, `malekan` |
| شهرستان‌های دارای پیش‌نویس خام در `replace_src` (`w26`–`w34`) | **57** | نیازمند ضدتکرار، بومی‌سازی و عبور از گیت‌ها |
| شهرستان‌های نیازمند نگارش از صفر (`w26`–`w34`) | **111** | دسته‌های ۵تایی در Linear |
| استان‌های زنده | **31** | هر ۳۱ استان دارای نسخهٔ مارک‌داون در `docs/live-site/province-articles/` |
| جاذبه‌های زندهٔ شناسایی‌شده | **94** | ۳۹ مورد در اسنپ‌شات پایه + ۵۵+ مورد منتشرشده در موج‌های تهران، گیلان، مشهد و اصفهان |
| پیش‌نویس‌های محلی منتشرنشدهٔ جاذبه | **61** | تفکیک‌شده بر پایهٔ استان در `docs/live-site/attraction-drafts/` |
| مقالات کمپینگ و بقا در طبیعت | **67** | ۶۷ فایل مارک‌داون هم‌نام با اسلاگ در `docs/camping-education/articles/` |

---

## ۳. گردش‌کار اجرایی هر دستهٔ ۵تایی مقالات (استاندارد عملیاتی)

1. **گام ۱ — تعریف تسک دسته در Linear:** ایجاد/به‌روزرسانی ایشو برای ۵ شهرستان یا شاخهٔ خوشه در پروژهٔ `Sarzamin Aryan — SEO Audit & Content Roadmap` (جلوگیری از سرریز توکن).
2. **گام ۲ — استخراج داده و پیش‌نویس خام:** خواندن دادهٔ محلی از `docs/live-site/briefs/<slug>.md`، `replace_src/data/`، منابع تاییدشدهٔ `Supabase` (`public.sources`) و کوئری‌های واقعی سرچ کنسول در `gsc-2026-12-08.json`.
3. **گام ۳ — بازنویسی طبق استاندارد ۲۰۲۶ گوگل و قواعد سرزمین آریان:**
   - پاسخ مستقیم در پاراگراف اول به قصد جست‌وجوی کاربر («کجاست»، «جمعیت بر پایهٔ سرشماری ۱۳۹۵»، «زبان مردم»، «مسیر رسیدن»).
   - حذف کامل واژگان هوش مصنوعی/فرایندی، حذف ارجاع درون‌متنی به رسانه‌ها (انتقال منابع به `sa_sources`)، پرهیز از پروژه‌های افتتاح‌نشده و رعایت سقف **یک بار** برای هر لینک داخلی.
   - هم‌خوانی ۱۰۰٪ متن دیدنی صفحه با JSON-LD (با توجه به بازنشستگی ریچ‌ریزالت `FAQPage` در می ۲۰۲۶ گوگل، پرسش‌های متداول برای کاربر و موتورهای پاسخ‌گو در متن حفظ می‌شوند اما تکیهٔ اصلی سئو بر ساختار تیترها، `AdministrativeArea`/`TouristDestination`/`TouristAttraction`، `BreadcrumbList` و متادیتای دقیق است).
4. **گام ۴ — اجرای گیت‌های آفلاین و ضدتکرار:** اجرای `fa_lint.py`، `prose_guard.py`، `county_template_gate.py`، `selected_template_filter.py`، `wave_dup_worklist.py` و `build_link_graph.py`.
5. **گام ۵ — ثبت نسخهٔ مارک‌داون + انتشار امن مسیر A:** ذخیرهٔ فایل استاندارد با YAML Frontmatter، به‌روزرسانی کاتالوگ با `python3 tools/catalog/build_catalog.py` و انتشار روی اسلاگ موجود پس از سبز شدن تمام گیت‌ها.

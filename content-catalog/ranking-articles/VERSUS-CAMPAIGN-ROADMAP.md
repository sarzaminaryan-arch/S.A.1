# هدف جدید سرزمین آریان: کمپین دوئل‌های استانی (`DEBT-23` / `VS-01`..`VS-16+`)

**تاریخ ثبت:** ۲۰۲۶-۱۲-۲۷ (۱۴۰۵/۱۰/۰۶)
**وضعیت:** **ACTIVE** — از `VS-07` به بعد با قالب استاندارد **Game of Thrones Battle-Torn Banners v3** اجرا می‌شود.

## ۷ شاخص ثابت و دائمی کمپین (به‌روزرسانی‌شده به دستور مالک — ۲۰۲۶-۱۲-۲۷)
از بچ ۴ (`VS-10`) به بعد به دستور مستقیم مالک (**«اصالت و دیرینگی رو حتما وارد لیست کن… جای تنوع رشته‌های ورزشی»**)، **اصالت و دیرینگی** جایگزین **تنوع رشته‌های ورزشی** شد و این ۷ شاخص ثابت و دائمی کمپین هستند:

| # | عنوان شاخص در اینفوگرافی | واحد (فقط در برچسب وسط) | منبع مرجع |
|---|---|---|---|
| ۱ | **اصالت و دیرینگی (امتیاز)** | امتیاز `۰` تا `۱۰۰` (ایران‌ژئو) | `irangeo/data/out/antiquity_province.json` *(جایگزین تنوع رشته‌های ورزشی — ۲۱ استان دارای مقدار، ۱۰ استان `None`)* |
| ۲ | **میراث و آثار جهانی** | تعداد آثار و ثبت‌ها | `irangeo/data/out/world_honors_total_province.json` |
| ۳ | **آزادراه و بزرگراه (کیلومتر)** | کیلومتر (`آزادراه + بزرگراه`) | راستی‌آزمایی دومنبعی (RMTO / جداول رسمی) |
| ۴ | **نرخ سواد (درصد)** | درصد (`۱۰ تا ۴۹ سال`) | `content-catalog/new-goals/province-data.csv` |
| ۵ | **پزشک (در ۱۰ هزار نفر)** | سرانه در ۱۰ هزار نفر | `content-catalog/new-goals/province-data.csv` |
| ۶ | **کتابخانه عمومی (ثابت)** | باب (`نهادی + مشارکتی + مستقل`) | راستی‌آزمایی دومنبعی (نهاد کتابخانه‌های عمومی) |
| ۷ | **شاخص توسعه انسانی** | امتیاز `۰` تا `۱` (`HDI 2023`) | `content-catalog/new-goals/province-data.csv` |

> **هشدار شفافیت داده:** در فایل `irangeo/data/out/antiquity_province.json` (و `antiquity_province_detail.json`) دقیقاً **۱۰ استان مقدار `None` دارند** (جعل یا تخمین ممنوع است): `اردبیل، چهارمحال و بختیاری، کرمانشاه، کهگیلویه و بویراحمد، کردستان، مازندران، خراسان شمالی، قزوین، قم، خراسان جنوبی`. از این ۱۰ استان، ۳ استان (`مازندران، اردبیل، کرمانشاه`) قبلاً در بچ‌های ۲ و ۳ بازی شده‌اند؛ **۷ استان باقی‌ماندهٔ بازی‌نشده همگی مقدار `antiquity = None` دارند.**

## استاندارد ثابت طراحی (تأییدشده توسط مالک)
- **تصویر ۱ (`poster`):** پرچم‌های نبرد مستطیلی با حاشیهٔ ضخیم مشکی، میلهٔ آهنی فوقانی و پرچ/سوراخ فلزی، **لبهٔ پایینی شعله‌ای/سوخته و ارگانیک مشکی** (منطبق بر مرجع خاندان‌های Stark / Targaryen / Lannister / Baratheon / Tyrell / Arryn / Greyjoy / Tully / Martell)، نشان خطی بومی هر استان، **دو شمشیر متقاطع فولادی**، نشان شش‌ضلعی `VS`.
- **تایپوگرافی پرچم:** نام استان به **فارسی بولد (`Vazirmatn-Bold`)** و **انگلیسی سنگین و جنگی (`Cinzel-Black 900`)** با کنتراست بالا و اندازهٔ متوازن.
- **تصویر ۲ (`stats`):** دقیقاً **۷ شاخص** با **عدد خالص بولد** (بدون نوشتن واحدهای شمارش مثل `کم`، `باب`، `اثر`، `رشته` کنار اعداد؛ واحد فقط داخل برچسب وسط)، برجسته‌سازی سمت بهتر هر ردیف با **سبز زمردی (`#34d399`) + تیک + نوار سبز + لبهٔ عمودی سبز**، برچسب خنثی `تساوی` در ردیف‌های برابر، **بدون جمع امتیاز کل، بدون تاج/نشان برنده روی استان، بدون CTA در تصویر**.
- **ساختار هر بسته:** ۳ دوئل استانی × ۲ تصویر × ۴ سایز (`featured 1200×675`, `instagram 1080×1350`, `shorts 1080×1920`, `serp_thumb 600×450`) = **۲۴ فایل WebP** + آپلود مستقیم PNG و ZIP در Google Drive.
- **قانون منابع داده:** داده‌های بیرونی (طول جاده، تعداد کتابخانه ثابت) حداقل در ۲ منبع مستقل معتبر تأیید شوند و فایل حسابرسی در `content-catalog/external-verified/` ذخیره گردد.

## وضعیت و نقشهٔ راه کامل ۳۱ استان ایران

| بچ | کد | دوئل | وضعیت | سبک / رنگ خاندان | خروجی Drive |
|---|---|---|---|---|---|
| ۱ | `VS-01` | تهران vs اصفهان | تحویل (`d40f5cc`) | v1 (۴–۳) | `1H_zrCASfotgmGXN7OvHgFsXGCQ1TaIfl` |
| ۱ | `VS-02` | فارس vs خراسان رضوی | تحویل (`d40f5cc`) | v1 (۵–۲) | `1H_zrCASfotgmGXN7OvHgFsXGCQ1TaIfl` |
| ۱ | `VS-03` | یزد vs کرمان | تحویل (`d40f5cc`) | v1 (۳–۴) | `1H_zrCASfotgmGXN7OvHgFsXGCQ1TaIfl` |
| ۲ | `VS-04` | لرستان vs کرمانشاه | تحویل (`6222cf4`) + نمونه GoT | v2 + v3 نمونه | `1Ub32bKYzj3U7rIuseG5Qn2GoW8NXWaQX` / نمونه `1Ew4gFCXWtjrPobrJBoiSD2eE8Qi8Uigd` |
| ۲ | `VS-05` | آذربایجان شرقی vs آذربایجان غربی | تحویل (`6222cf4`) | v2 بی‌طرف | `1Ub32bKYzj3U7rIuseG5Qn2GoW8NXWaQX` |
| ۲ | `VS-06` | گیلان vs گلستان | تحویل (`6222cf4`) | v2 بی‌طرف | `1Ub32bKYzj3U7rIuseG5Qn2GoW8NXWaQX` |
| **۳** | **`VS-07`** | **مازندران vs خوزستان** | **تحویل (بچ ۳)** | **v3: Tyrell سبز vs Martell نارنجی (۳–۳–۱)** | پوشه `1cwOtkdy7XxQfh9cWLxt4V3Rkn5rHQswM` / ZIP `1VrDpjuJ-RTMhChGrV-l5ZxKz_4JwID6Q` |
| **۳** | **`VS-08`** | **بوشهر vs هرمزگان** | **تحویل (بچ ۳ · همگن ۷ شاخص ثابت)** | **v3: Baratheon طلایی vs Arryn آبی (۳–۴)** | پوشه `1cwOtkdy7XxQfh9cWLxt4V3Rkn5rHQswM` / ZIP `1VrDpjuJ-RTMhChGrV-l5ZxKz_4JwID6Q` |
| **۳** | **`VS-09`** | **همدان vs اردبیل** | **تحویل (بچ ۳)** | **v3: Lannister زرشکی vs Stark سفید (۴–۲–۱)** | پوشه `1cwOtkdy7XxQfh9cWLxt4V3Rkn5rHQswM` / ZIP `1VrDpjuJ-RTMhChGrV-l5ZxKz_4JwID6Q` |
| **۴** | **`VS-10`** | **سمنان vs البرز** | **تحویل (بچ ۴ · ۷ شاخص جدید با اصالت و دیرینگی)** | **v3: Targaryen ذغالی/سرخ vs Arryn آبی (۵–۲)** | پوشه `13ii6ZruNi8VM3g-moAlKEQZ692bYOCXz` / ZIP `1oc5XGaalRnkTmnUUANgePwLCyAKPTUow` |
| **۴** | **`VS-11`** | **مرکزی vs زنجان** | **تحویل (بچ ۴ · ۷ شاخص جدید با اصالت و دیرینگی)** | **v3: Lannister زرشکی/طلایی vs Baratheon طلایی (۵–۲)** | پوشه `13ii6ZruNi8VM3g-moAlKEQZ692bYOCXz` / ZIP `1oc5XGaalRnkTmnUUANgePwLCyAKPTUow` |
| **۴** | **`VS-12`** | **سیستان و بلوچستان vs ایلام** | **تحویل (بچ ۴ · ۷ شاخص جدید با اصالت و دیرینگی)** | **v3: Martell نارنجی/زرشکی vs Tyrell سبز (۴–۳)** | پوشه `13ii6ZruNi8VM3g-moAlKEQZ692bYOCXz` / ZIP `1oc5XGaalRnkTmnUUANgePwLCyAKPTUow` |
| **۵** | **`VS-13`** | **تهران vs اصفهان** *(دربی تمام‌ستاره v3)* | **تحویل (بچ ۵ · ۷ شاخص ثابت جدید)** | **v3: Targaryen ذغالی/سرخ vs Arryn آبی (۴–۳)** | پوشه `1oP7WhDmHjVfTpUFIgvh3-eSqeQ_4tGVN` / ZIP `13XLeXeHBIkls7Y8qxz1pctsPbj6w-hOD` |
| **۵** | **`VS-14`** | **فارس vs یزد** *(دربی تمام‌ستاره v3)* | **تحویل (بچ ۵ · ۷ شاخص ثابت جدید)** | **v3: Lannister زرشکی/طلایی vs Baratheon طلایی (۴–۳)** | پوشه `1oP7WhDmHjVfTpUFIgvh3-eSqeQ_4tGVN` / ZIP `13XLeXeHBIkls7Y8qxz1pctsPbj6w-hOD` |
| **۵** | **`VS-15`** | **خراسان رضوی vs کرمان** *(دربی تمام‌ستاره v3)* | **تحویل (بچ ۵ · ۷ شاخص ثابت جدید)** | **v3: Tyrell سبز/طلایی vs Martell نارنجی (۴–۳)** | پوشه `1oP7WhDmHjVfTpUFIgvh3-eSqeQ_4tGVN` / ZIP `13XLeXeHBIkls7Y8qxz1pctsPbj6w-hOD` |
| **۶** | **`VS-16`** | **آذربایجان شرقی vs گیلان** *(تکمیل GoT v3)* | **تحویل (بچ ۶ · ۷ شاخص ثابت جدید)** | **v3: Targaryen ذغالی/سرخ vs Tyrell سبز (۴–۳)** | پوشه `1ZQDID-sn-a6SCWxS-bkdhgKUf2knXKty` / ZIP `1GPXj8M01ipUmc64NvY6APchYhETf5ShA` |
| **۶** | **`VS-17`** | **لرستان vs آذربایجان غربی** *(تکمیل GoT v3)* | **تحویل (بچ ۶ · ۷ شاخص ثابت جدید)** | **v3: Lannister زرشکی/طلایی vs Arryn آبی (۴–۳)** | پوشه `1ZQDID-sn-a6SCWxS-bkdhgKUf2knXKty` / ZIP `1GPXj8M01ipUmc64NvY6APchYhETf5ShA` |
| **۶** | **`VS-18`** | **گلستان vs هرمزگان** *(تکمیل GoT v3)* | **تحویل (بچ ۶ · ۷ شاخص با اصالت)** | **v3: Baratheon طلایی/مشکی vs Martell نارنجی (۴–۳)** | پوشه `1ZQDID-sn-a6SCWxS-bkdhgKUf2knXKty` / ZIP `1GPXj8M01ipUmc64NvY6APchYhETf5ShA` |
| **۷** | **`VS-19`** | **خراسان جنوبی vs قزوین** *(فینال ۳۱/۳۱)* | **تحویل (بچ ۷ · ۷ شاخص با ورزش)** | **v3: Martell نارنجی vs Arryn آبی (۴–۳)** | پوشه `148M7IfF4VcxNMcHtO3AMCk_y6dp0raHh` / ZIP `1vjxuMc-hJxCET0P58o894GQv_4AkdfJn` |
| **۷** | **`VS-20`** | **چهارمحال و بختیاری vs کهگیلویه و بویراحمد** *(فینال ۳۱/۳۱)* | **تحویل (بچ ۷ · ۷ شاخص با ورزش)** | **v3: Tyrell سبز vs Lannister زرشکی (۴–۳)** | پوشه `148M7IfF4VcxNMcHtO3AMCk_y6dp0raHh` / ZIP `1vjxuMc-hJxCET0P58o894GQv_4AkdfJn` |
| **۷** | **`VS-21`** | **قم vs ایلام** *(فینال ۳۱/۳۱)* | **تحویل (بچ ۷ · ۷ شاخص با ورزش)** | **v3: Baratheon طلایی vs Tyrell سبز (۴–۳)** | پوشه `148M7IfF4VcxNMcHtO3AMCk_y6dp0raHh` / ZIP `1vjxuMc-hJxCET0P58o894GQv_4AkdfJn` |
| **۷** | **`VS-22`** | **خراسان شمالی vs زنجان** *(فینال ۳۱/۳۱)* | **تحویل (بچ ۷ · ۷ شاخص با ورزش)** | **v3: Targaryen ذغالی vs Baratheon طلایی (۴–۳)** | پوشه `148M7IfF4VcxNMcHtO3AMCk_y6dp0raHh` / ZIP `1vjxuMc-hJxCET0P58o894GQv_4AkdfJn` |
| **۷** | **`VS-23`** | **کردستان vs البرز** *(فینال ۳۱/۳۱)* | **تحویل (بچ ۷ · ۷ شاخص با ورزش)** | **v3: Lannister زرشکی vs Arryn آبی (۳–۴)** | پوشه `148M7IfF4VcxNMcHtO3AMCk_y6dp0raHh` / ZIP `1vjxuMc-hJxCET0P58o894GQv_4AkdfJn` |
| **۸** | **`VS-24`** | **خوزستان vs کرمان** *(اَبَردربی فصل ۱)* | **تحویل (بچ ۸ · ۷ شاخص با ورزش)** | **v3: Martell نارنجی vs Baratheon طلایی (۴–۳)** | پوشه `17Qw5rTfauFtoLFKgvo8QT6tN7HAuz5S3` / ZIP `1Z3zKZ77w-FAr7YeEHAXROUzUXbikYodb` |
| **۸** | **`VS-25`** | **آذربایجان شرقی vs خراسان رضوی** *(اَبَردربی فصل ۱)* | **تحویل (بچ ۸ · ۷ شاخص با ورزش)** | **v3: Targaryen ذغالی vs Tyrell سبز (۳–۴)** | پوشه `17Qw5rTfauFtoLFKgvo8QT6tN7HAuz5S3` / ZIP `1Z3zKZ77w-FAr7YeEHAXROUzUXbikYodb` |
| **۸** | **`VS-26`** | **تهران vs فارس** *(ال‌کلاسیکوی ایران!)* | **تحویل (بچ ۸ · ۷ شاخص با ورزش)** | **v3: Arryn آبی vs Lannister زرشکی (۵–۲)** | پوشه `17Qw5rTfauFtoLFKgvo8QT6tN7HAuz5S3` / ZIP `1Z3zKZ77w-FAr7YeEHAXROUzUXbikYodb` |
| **۹** | **`VS-27`** | **خراسان رضوی vs یزد** *(اَبَردربی فصل ۲)* | **تحویل (بچ ۹ · ۷ شاخص با ورزش)** | **v3: Arryn آبی vs Baratheon طلایی (۳–۴)** | پوشه `11WVezm6z0_F7yPXJDcx8hSS_RCuW-N3j` / ZIP `19_mm9tx10fttH7eHxCL8U_GDZySvVUnA` |
| **۹** | **`VS-28`** | **خوزستان vs آذربایجان شرقی** *(اَبَردربی فصل ۲)* | **تحویل (بچ ۹ · ۷ شاخص با ورزش)** | **v3: Martell نارنجی vs Targaryen ذغالی (۴–۳)** | پوشه `11WVezm6z0_F7yPXJDcx8hSS_RCuW-N3j` / ZIP `19_mm9tx10fttH7eHxCL8U_GDZySvVUnA` |
| **۹** | **`VS-29`** | **اصفهان vs فارس** *(ال‌کلاسیکوی میراث ایران!)* | **تحویل (بچ ۹ · ۷ شاخص با ورزش)** | **v3: Tyrell سبز vs Lannister زرشکی (۵–۲)** | پوشه `11WVezm6z0_F7yPXJDcx8hSS_RCuW-N3j` / ZIP `19_mm9tx10fttH7eHxCL8U_GDZySvVUnA` |
| **۱۰** | **`VS-30`** | **مازندران vs یزد** *(اَبَردربی فصل ۳)* | **تحویل (بچ ۱۰ · ۷ شاخص با ورزش)** | **v3: Tyrell سبز vs Baratheon طلایی (۴–۳)** | پوشه `1nGrtkW7vsoPGzcys1g3PWRZ54G9fkBYl` / ZIP `1iHNCUIBCe0_BF-kuz77IeOFCi5f4J2As` |
| **۱۰** | **`VS-31`** | **کرمانشاه vs خراسان جنوبی** *(۳۱/۳۱ در GoT v3!)* | **تحویل (بچ ۱۰ · ۷ شاخص با ورزش)** | **v3: Lannister زرشکی vs Martell نارنجی (۴–۳)** | پوشه `1nGrtkW7vsoPGzcys1g3PWRZ54G9fkBYl` / ZIP `1iHNCUIBCe0_BF-kuz77IeOFCi5f4J2As` |
| **۱۰** | **`VS-32`** | **گیلان vs سمنان** *(اَبَردربی فصل ۳)* | **تحویل (بچ ۱۰ · ۷ شاخص با ورزش)** | **v3: Arryn آبی vs Targaryen ذغالی (۴–۳)** | پوشه `1nGrtkW7vsoPGzcys1g3PWRZ54G9fkBYl` / ZIP `1iHNCUIBCe0_BF-kuz77IeOFCi5f4J2As` |
| **۱۱** | **`VS-33`** | **تهران vs مازندران** *(پایتخت vs شمال — فصل ۴)* | **تحویل (بچ ۱۱ · ۷ شاخص با ورزش)** | **v3: Targaryen ذغالی vs Tyrell سبز (۴–۳)** | پوشه `1gUtM4BGqah_GQvVK-vAGw05kQnNRVQhp` / ZIP `1jlF65NCxrNqCkwreueGORceyqwhx5HTj` |
| **۱۱** | **`VS-34`** | **هرمزگان vs آذربایجان غربی** *(خلیج فارس vs ارومیه — فصل ۴)* | **تحویل (بچ ۱۱ · ۷ شاخص با ورزش)** | **v3: Martell نارنجی vs Arryn آبی (۴–۳)** | پوشه `1gUtM4BGqah_GQvVK-vAGw05kQnNRVQhp` / ZIP `1jlF65NCxrNqCkwreueGORceyqwhx5HTj` |
| **۱۱** | **`VS-35`** | **کرمان vs سمنان** *(کویر لوت vs دروازه جاده ابریشم — فصل ۴)* | **تحویل (بچ ۱۱ · ۷ شاخص با ورزش)** | **v3: Baratheon طلایی vs Lannister زرشکی (۴–۳)** | پوشه `1gUtM4BGqah_GQvVK-vAGw05kQnNRVQhp` / ZIP `1jlF65NCxrNqCkwreueGORceyqwhx5HTj` |

## آمار پوشش
- **انجام‌شده:** **۳۵ دوئل (`۳۱` از `۳۱` استان ایران همگی ۱۰۰٪ در قالب GoT v3 با نشان هِرالدیک اختصاصی ✅ + `۱۲` اَبَردربی در ۴ فصل — `۲۶۸` WebP)**!
- **تصمیم مالک (`2026-12-27`):** بازگشت شاخص **`تنوع رشته‌های ورزشی` (`sports_diversity`)** از `county-sports.csv` برای پوشش ۱۰۰٪ واقعی تمام ۷ استان فاقد امتیاز قدمت (`خراسان جنوبی، قزوین، چهارمحال و بختیاری، کهگیلویه و بویراحمد، قم، خراسان شمالی، کردستان`).
- **باقی‌مانده از ۳۱ استان:** **صفر (`۰`!)** — کمپین اصلی ۳۱ استانی با موفقیت **۱۰۰٪ کامل** شد! (اَبَردربی‌های اختیاری فصلی برای فاز بعدی آماده‌اند.)

## اسناد مرجع و بستهٔ انتشار
- **راهنمای کامل اجرا و ابزارها (`Playbook`):** `docs/VERSUS-DUEL-PLAYBOOK.md` (Drive: `19KITNPTzB96Ih9mkcxglnxVAASi2uZxj`)
- **بستهٔ کامل تقویم ۱۲ هفته‌ای و کپشن‌های انتشار (`VS-01..VS-35`):** `content-catalog/ranking-articles/VERSUS-PUBLISH-CALENDAR-AND-CAPTIONS.md` (Drive: `1iWT59VJdct0SnPu13MfVsvZEVsaiioIJ`)

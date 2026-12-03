# گزارش گراف آفلاین پیوندهای داخلی و بیرونی سایت

- **زمان تولید (UTC):** `2026-12-03T15:09:12Z`
- **منبع پایه:** `google_drive/live-articles-20261202-220740.json` (`explicit`)
- **حالت هم‌پوشانی خروجی‌ها (`outbox_mode`):** `published`

## ۱. خلاصهٔ کل سایت

| شاخص | مقدار |
|---|---:|
| کل گره‌های منتشرشده (+ صفحه اصلی) | 682 |
| یال‌های پیوند درون‌متنی (`body`) | 6231 |
| یال‌های ساختاری قالب (`province/neighbor/recent`) | 2914 |
| صفحات بدون پیوند ورودی درون‌متنی (`orphan_body`) | 132 |
| صفحات بدون پیوند ورودی در کل سایت (`orphan_site`) | 72 |
| صفحات بدون پیوند خروجی درون‌متنی (`dead_end_body`) | 153 |
| پیوندهای داخلی شکسته در متن | 529 |
| پیوند به مسیرهای ریدایرکت ۳۰۱ | 10 |
| تکرار مقصد در یک متن موج | 0 |
| اسلاگ همسایهٔ نامعتبر (`sa_cty_neighbors`) | 72 |
| شهرستان موج بدون پیوند به استان در متن | 0 |
| شهرستان موج بدون پیوند به جاذبهٔ زنده در متن | 0 |

### تفکیک نوع محتوا

- `archive`: **6**
- `attraction`: **93**
- `city`: **484**
- `guide`: **67**
- `province`: **31**

## ۲. وضعیت موج‌های منتشرشده (و پیش‌نمایش موج جاری)

| موج | شهرستان‌ها | منتشرشده | خروجی بازنویسی‌شده | میانگین ورودی متنی | میانگین خروجی متنی | میانگین منبع بیرونی |
|---|---:|---:|---:|---:|---:|---:|
| `w01` | 10 | 10 | 10 | 12.9 | 3.2 | 3.0 |
| `w02` | 10 | 10 | 10 | 5.0 | 1.6 | 3.0 |
| `w03` | 10 | 10 | 10 | 7.0 | 1.3 | 3.0 |
| `w04` | 10 | 10 | 10 | 8.6 | 1.7 | 3.0 |
| `w05` | 10 | 10 | 10 | 8.7 | 3.2 | 3.0 |
| `w06` | 10 | 10 | 10 | 5.7 | 3.1 | 3.0 |
| `w07` | 10 | 10 | 10 | 9.3 | 2.3 | 3.0 |
| `w08` | 10 | 10 | 10 | 9.6 | 2.6 | 3.5 |

## ۳. ریل ۱۰ مطلب «جدیدترین‌ها» در صفحهٔ اصلی (مدل آفلاین از `modified_gmt`)

| # | نوع | مسیر | تاریخ ویرایش |
|---:|---|---|---|
| 1 | `city` | `/city/bam/` | `2026-12-03 15:07:45` |
| 2 | `city` | `/city/jahrom/` | `2026-12-03 15:07:43` |
| 3 | `city` | `/city/shahin-shahr-meymeh/` | `2026-12-03 15:07:41` |
| 4 | `city` | `/city/mahabad/` | `2026-12-03 15:07:39` |
| 5 | `city` | `/city/alborz-qazvin/` | `2026-12-03 15:07:36` |
| 6 | `city` | `/city/marand/` | `2026-12-03 15:07:34` |
| 7 | `city` | `/city/falavarjan/` | `2026-12-03 15:07:32` |
| 8 | `city` | `/city/bukan/` | `2026-12-03 15:07:29` |
| 9 | `city` | `/city/dashtestan/` | `2026-12-03 15:07:27` |
| 10 | `city` | `/city/iranshahr/` | `2026-12-03 15:07:24` |

## ۴. برترین صفحات از نظر پیوند ورودی درون‌متنی

| مسیر | نوع | ورودی متنی | ورودی کل | PageRank متنی |
|---|---|---:|---:|---:|
| `/province/razavi-khorasan/` | `province` | 45 | 46 | 0.01692 |
| `/province/fars/` | `province` | 44 | 46 | 0.00587 |
| `/city/shiraz/` | `city` | 41 | 42 | 0.00410 |
| `/city/kazerun/` | `city` | 36 | 38 | 0.00240 |
| `/city/sepidan/` | `city` | 35 | 39 | 0.00240 |
| `/city/marvdasht/` | `city` | 35 | 36 | 0.00239 |
| `/province/tehran/` | `province` | 35 | 36 | 0.01632 |
| `/province/gilan/` | `province` | 33 | 39 | 0.01239 |
| `/city/pasargad/` | `city` | 33 | 35 | 0.00213 |
| `/city/mamasani/` | `city` | 32 | 36 | 0.00194 |
| `/city/larestan/` | `city` | 32 | 35 | 0.00172 |
| `/city/eqlid/` | `city` | 32 | 34 | 0.00208 |
| `/city/jahrom/` | `city` | 32 | 34 | 0.00172 |
| `/city/zarghan/` | `city` | 32 | 34 | 0.00208 |
| `/city/fasa/` | `city` | 32 | 33 | 0.00216 |

## ۵. دامنه‌های بیرونی پرتکرار در خروجی‌ها

- `fa.wikipedia.org`: 790
- `maps.google.com`: 560
- `mehrnews.com`: 176
- `visitiran.ir`: 131
- `iranicaonline.org`: 108
- `whc.unesco.org`: 101
- `britannica.com`: 68
- `cgie.org.ir`: 66
- `amar.org.ir`: 65
- `citypopulation.de`: 61
- `tabnak.ir`: 39
- `commons.wikimedia.org`: 39

## ۶. فهرست خطاهای نیازمند رسیدگی

### پیوندهای داخلی شکسته (529)
- `{"source": "/city/tabriz/", "target": "/attraction/tabriz-historic-bazaar/", "anchor": "بازار تاریخی تبریز", "post_type": "city", "wave_id": "w01"}`
- `{"source": "/city/tabriz/", "target": "/attraction/el-goli-tabriz/", "anchor": "ائل‌گلی تبریز", "post_type": "city", "wave_id": "w01"}`
- `{"source": "/city/nazarabad/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w12"}`
- `{"source": "/city/nazarabad/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w12"}`
- `{"source": "/city/nazarabad/", "target": "/city/talqan/", "anchor": "طالقان", "post_type": "city", "wave_id": "w12"}`
- `{"source": "/city/chaharbagh/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w45"}`
- `{"source": "/city/chaharbagh/", "target": "/city/talqan/", "anchor": "طالقان", "post_type": "city", "wave_id": "w45"}`
- `{"source": "/city/eshtehard/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w37"}`
- `{"source": "/city/eshtehard/", "target": "/city/talqan/", "anchor": "طالقان", "post_type": "city", "wave_id": "w37"}`
- `{"source": "/city/taleghan/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w43"}`
- `{"source": "/city/taleghan/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w43"}`
- `{"source": "/city/dorud/", "target": "/camping-essential-checklist/", "anchor": "پیش‌بینی هواشناسی در طبیعت", "post_type": "city", "wave_id": "w10"}`
- `{"source": "/city/dorud/", "target": "/gps-navigation-tools/", "anchor": "نقشه آفلاین و ابزار مسیریابی", "post_type": "city", "wave_id": "w10"}`
- `{"source": "/city/dorud/", "target": "/ankle-sprain-first-aid/", "anchor": "کفش کوه‌پیمایی مناسب", "post_type": "city", "wave_id": "w10"}`
- `{"source": "/city/dorud/", "target": "/night-wildlife-defense/", "anchor": "پرهیز از پیمایش انفرادی در مسیرهای ناشناخته", "post_type": "city", "wave_id": "w10"}`
- `{"source": "/city/dorud/", "target": "/choosing-campsite/", "anchor": "اصول طبیعت‌گردی بدون ردپا", "post_type": "city", "wave_id": "w10"}`
- `{"source": "/attraction/bisheh-waterfall-dorud/", "target": "/ankle-sprain-first-aid/", "anchor": "کفش مناسب پیاده‌روی", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/bisheh-waterfall-dorud/", "target": "/children-outdoor-safety/", "anchor": "کمپینگ و طبیعت‌گردی با کودکان", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/bisheh-waterfall-dorud/", "target": "/water-safety-children/", "anchor": "ایمنی کودکان در کنار آب", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/bisheh-waterfall-dorud/", "target": "/choosing-campsite/", "anchor": "اخلاق طبیعت‌گردی (Leave No Trace)", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/ankle-sprain-first-aid/", "anchor": "کفش کوه‌پیمایی مناسب", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/essential-camping-equipment/", "anchor": "کوله‌پشتی استاندارد و تنظیم‌شده", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/camping-essential-checklist/", "anchor": "اصول چیدمان صحیح کوله‌پشتی", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/camping-water-planning/", "anchor": "برنامه‌ریزی آب آشامیدنی", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/emergency-water-purification/", "anchor": "تصفیه آب در طبیعت", "post_type": "attraction", "wave_id": null}`

### همسایه‌های نامعتبر (72)
- `{"source": "/city/esfarayen/", "neighbor_slug": "bam-safiabad", "wave_id": "w16", "has_outbox_overlay": false}`
- `{"source": "/city/maneh/", "neighbor_slug": "maneh-samalqan", "wave_id": "w19", "has_outbox_overlay": false}`
- `{"source": "/city/jajarm/", "neighbor_slug": "maneh-samalqan", "wave_id": "w38", "has_outbox_overlay": false}`
- `{"source": "/city/faruj/", "neighbor_slug": "bam-safiabad", "wave_id": "w32", "has_outbox_overlay": false}`
- `{"source": "/city/garmeh/", "neighbor_slug": "galikesh", "wave_id": "w41", "has_outbox_overlay": false}`
- `{"source": "/city/nain/", "neighbor_slug": "ardakan-city", "wave_id": "w37", "has_outbox_overlay": false}`
- `{"source": "/city/nain/", "neighbor_slug": "meybod-city", "wave_id": "w37", "has_outbox_overlay": false}`
- `{"source": "/city/mobarakeh/", "neighbor_slug": "isfahan", "wave_id": "w13", "has_outbox_overlay": false}`
- `{"source": "/city/jarqavieh/", "neighbor_slug": "isfahan", "wave_id": "w44", "has_outbox_overlay": false}`
- `{"source": "/city/varzaneh/", "neighbor_slug": "ashkezar-city", "wave_id": "w44", "has_outbox_overlay": false}`
- `{"source": "/city/eyvan/", "neighbor_slug": "gilangharb", "wave_id": "w32", "has_outbox_overlay": false}`
- `{"source": "/city/ahram/", "neighbor_slug": "bushehr-city", "wave_id": "w24", "has_outbox_overlay": false}`
- `{"source": "/city/ahram/", "neighbor_slug": "borazjan", "wave_id": "w24", "has_outbox_overlay": false}`
- `{"source": "/city/farsan/", "neighbor_slug": "shahrekord", "wave_id": "w20", "has_outbox_overlay": false}`
- `{"source": "/city/kiar/", "neighbor_slug": "shahrekord", "wave_id": "w32", "has_outbox_overlay": false}`
- `{"source": "/city/ben/", "neighbor_slug": "shahrekord", "wave_id": "w41", "has_outbox_overlay": false}`
- `{"source": "/city/bijar/", "neighbor_slug": "qorveh", "wave_id": "w22", "has_outbox_overlay": false}`
- `{"source": "/city/bijar/", "neighbor_slug": "kabudarahang-city", "wave_id": "w22", "has_outbox_overlay": false}`
- `{"source": "/city/paveh/", "neighbor_slug": "salasa-babajani", "wave_id": "w29", "has_outbox_overlay": false}`
- `{"source": "/city/javanrud/", "neighbor_slug": "salasa-babajani", "wave_id": "w24", "has_outbox_overlay": false}`
- `{"source": "/city/sarpol-e-zahab/", "neighbor_slug": "salasa-babajani", "wave_id": "w22", "has_outbox_overlay": false}`
- `{"source": "/city/sarpol-e-zahab/", "neighbor_slug": "gilangharb", "wave_id": "w22", "has_outbox_overlay": false}`
- `{"source": "/city/sonqor/", "neighbor_slug": "qorveh", "wave_id": "w23", "has_outbox_overlay": false}`
- `{"source": "/city/sonqor/", "neighbor_slug": "asadabad-city", "wave_id": "w23", "has_outbox_overlay": false}`
- `{"source": "/city/kangavar/", "neighbor_slug": "nahavand-city", "wave_id": "w24", "has_outbox_overlay": false}`

### شهرستان موج بدون پیوند به استان (0)
- موردی یافت نشد.

### شهرستان موج بدون پیوند به جاذبه (0)
- موردی یافت نشد.

### تکرار مقصد در متن موج (0)
- موردی یافت نشد.

### پیوند به مسیر ریدایرکت ۳۰۱ (10)
- `{"source": "/province/south-khorasan/", "target": "/attraction/tabas-attractions/", "redirect_to": "/city/tabas/", "anchor": "جاهای دیدنی طبس", "wave_id": null}`
- `{"source": "/city/fereydunshahr/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "اصفهان", "wave_id": "w38"}`
- `{"source": "/city/khansar/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "اصفهان", "wave_id": "w40"}`
- `{"source": "/city/varzaneh/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "اصفهان", "wave_id": "w44"}`
- `{"source": "/city/buin-miandasht/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "اصفهان", "wave_id": "w44"}`
- `{"source": "/city/harand/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "اصفهان", "wave_id": "w44"}`
- `{"source": "/city/chaharbagh/", "target": "/city/savojbolagh/", "redirect_to": "/city/savojablogh/", "anchor": "ساوجبلاغ", "wave_id": "w45"}`
- `{"source": "/attraction/naqsh-e-jahan-square-isfahan/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "راهنمای شهرستان اصفهان", "wave_id": null}`
- `{"source": "/attraction/ali-qapu-palace-isfahan/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "راهنمای شهرستان اصفهان", "wave_id": null}`
- `{"source": "/attraction/chehel-sotoon-palace-isfahan/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "راهنمای شهرستان اصفهان", "wave_id": null}`

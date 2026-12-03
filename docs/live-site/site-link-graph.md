# گزارش گراف آفلاین پیوندهای داخلی و بیرونی سایت

- **زمان تولید (UTC):** `2026-12-03T18:28:47Z`
- **منبع پایه:** `google_drive/live-articles-20261202-220740.json` (`google_drive`)
- **حالت هم‌پوشانی خروجی‌ها (`outbox_mode`):** `published`

## ۱. خلاصهٔ کل سایت

| شاخص | مقدار |
|---|---:|
| کل گره‌های منتشرشده (+ صفحه اصلی) | 682 |
| یال‌های پیوند درون‌متنی (`body`) | 5965 |
| یال‌های ساختاری قالب (`province/neighbor/recent`) | 2973 |
| صفحات بدون پیوند ورودی درون‌متنی (`orphan_body`) | 124 |
| صفحات بدون پیوند ورودی در کل سایت (`orphan_site`) | 72 |
| صفحات بدون پیوند خروجی درون‌متنی (`dead_end_body`) | 147 |
| پیوندهای داخلی شکسته در متن | 524 |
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
| `w01` | 10 | 10 | 10 | 12.4 | 3.2 | 3.0 |
| `w02` | 10 | 10 | 10 | 5.0 | 1.6 | 3.0 |
| `w03` | 10 | 10 | 10 | 7.0 | 1.3 | 3.0 |
| `w04` | 10 | 10 | 10 | 7.9 | 1.7 | 3.0 |
| `w05` | 10 | 10 | 10 | 8.2 | 3.2 | 3.0 |
| `w06` | 10 | 10 | 10 | 5.2 | 3.1 | 3.0 |
| `w07` | 10 | 10 | 10 | 8.5 | 2.3 | 3.0 |
| `w08` | 10 | 10 | 10 | 9.3 | 2.6 | 3.5 |
| `w09` | 10 | 10 | 10 | 12.2 | 2.6 | 3.4 |
| `w10` | 10 | 10 | 10 | 9.4 | 5.7 | 3.2 |
| `w11` | 10 | 0 | 10 | 7.4 | 7.0 | 3.0 |

## ۳. ریل ۱۰ مطلب «جدیدترین‌ها» در صفحهٔ اصلی (مدل آفلاین از `modified_gmt`)

| # | نوع | مسیر | تاریخ ویرایش |
|---:|---|---|---|
| 1 | `city` | `/city/dorud/` | `2026-12-03 16:51:48` |
| 2 | `city` | `/city/parsabad/` | `2026-12-03 16:51:46` |
| 3 | `city` | `/city/nahavand/` | `2026-12-03 16:51:43` |
| 4 | `city` | `/city/behbahan/` | `2026-12-03 16:51:41` |
| 5 | `city` | `/city/mianeh/` | `2026-12-03 16:51:38` |
| 6 | `city` | `/city/sarbaz/` | `2026-12-03 16:51:36` |
| 7 | `city` | `/city/saravan/` | `2026-12-03 16:51:33` |
| 8 | `city` | `/city/shushtar/` | `2026-12-03 16:51:31` |
| 9 | `city` | `/city/marivan/` | `2026-12-03 16:51:28` |
| 10 | `city` | `/city/salmas/` | `2026-12-03 16:51:26` |

## ۴. برترین صفحات از نظر پیوند ورودی درون‌متنی

| مسیر | نوع | ورودی متنی | ورودی کل | PageRank متنی |
|---|---|---:|---:|---:|
| `/province/fars/` | `province` | 45 | 46 | 0.00834 |
| `/province/razavi-khorasan/` | `province` | 45 | 46 | 0.01668 |
| `/city/shiraz/` | `city` | 39 | 40 | 0.00415 |
| `/province/gilan/` | `province` | 35 | 39 | 0.01403 |
| `/province/tehran/` | `province` | 35 | 36 | 0.01602 |
| `/city/kazerun/` | `city` | 34 | 36 | 0.00234 |
| `/city/sepidan/` | `city` | 33 | 37 | 0.00234 |
| `/city/marvdasht/` | `city` | 33 | 34 | 0.00232 |
| `/city/fasa/` | `city` | 32 | 33 | 0.00267 |
| `/city/pasargad/` | `city` | 31 | 33 | 0.00204 |
| `/attraction/` | `archive` | 31 | 32 | 0.02386 |
| `/city/` | `archive` | 31 | 32 | 0.02386 |
| `/province/` | `archive` | 31 | 32 | 0.02386 |
| `/city/darab/` | `city` | 30 | 34 | 0.00156 |
| `/city/larestan/` | `city` | 30 | 34 | 0.00156 |

## ۵. دامنه‌های بیرونی پرتکرار در خروجی‌ها

- `fa.wikipedia.org`: 739
- `maps.google.com`: 534
- `mehrnews.com`: 196
- `visitiran.ir`: 126
- `iranicaonline.org`: 108
- `whc.unesco.org`: 101
- `britannica.com`: 68
- `cgie.org.ir`: 66
- `citypopulation.de`: 61
- `amar.org.ir`: 58
- `tabnak.ir`: 42
- `commons.wikimedia.org`: 39

## ۶. فهرست خطاهای نیازمند رسیدگی

### پیوندهای داخلی شکسته (524)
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
- `{"source": "/attraction/bisheh-waterfall-dorud/", "target": "/ankle-sprain-first-aid/", "anchor": "کفش مناسب پیاده‌روی", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/bisheh-waterfall-dorud/", "target": "/children-outdoor-safety/", "anchor": "کمپینگ و طبیعت‌گردی با کودکان", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/bisheh-waterfall-dorud/", "target": "/water-safety-children/", "anchor": "ایمنی کودکان در کنار آب", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/bisheh-waterfall-dorud/", "target": "/choosing-campsite/", "anchor": "اخلاق طبیعت‌گردی (Leave No Trace)", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/ankle-sprain-first-aid/", "anchor": "کفش کوه‌پیمایی مناسب", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/essential-camping-equipment/", "anchor": "کوله‌پشتی استاندارد و تنظیم‌شده", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/camping-essential-checklist/", "anchor": "اصول چیدمان صحیح کوله‌پشتی", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/camping-water-planning/", "anchor": "برنامه‌ریزی آب آشامیدنی", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/emergency-water-purification/", "anchor": "تصفیه آب در طبیعت", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/safe-food-storage-outdoor/", "anchor": "نگهداری ایمن مواد غذایی در کمپ", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/how-to-choose-camping-tent/", "anchor": "چادر کوهستان", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/sleeping-bag-guide/", "anchor": "کیسه‌خواب", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/ground-insulation-sleeping/", "anchor": "زیرانداز مناسب فصل", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/outdoor-clothing-guide/", "anchor": "لایه‌بندی لباس در طبیعت", "post_type": "attraction", "wave_id": null}`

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

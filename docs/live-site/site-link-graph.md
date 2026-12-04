# گزارش گراف آفلاین پیوندهای داخلی و بیرونی سایت

- **زمان تولید (UTC):** `2026-12-04T01:38:18Z`
- **منبع پایه:** `google_drive/live-articles-20261202-220740.json` (`google_drive`)
- **حالت هم‌پوشانی خروجی‌ها (`outbox_mode`):** `published`

## ۱. خلاصهٔ کل سایت

| شاخص | مقدار |
|---|---:|
| کل گره‌های منتشرشده (+ صفحه اصلی) | 682 |
| یال‌های پیوند درون‌متنی (`body`) | 5913 |
| یال‌های ساختاری قالب (`province/neighbor/recent`) | 3007 |
| صفحات بدون پیوند ورودی درون‌متنی (`orphan_body`) | 111 |
| صفحات بدون پیوند ورودی در کل سایت (`orphan_site`) | 72 |
| صفحات بدون پیوند خروجی درون‌متنی (`dead_end_body`) | 147 |
| پیوندهای داخلی شکسته در متن | 521 |
| پیوند به مسیرهای ریدایرکت ۳۰۱ | 8 |
| تکرار مقصد در یک متن موج | 0 |
| اسلاگ همسایهٔ نامعتبر (`sa_cty_neighbors`) | 60 |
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
| `w02` | 10 | 10 | 10 | 5.4 | 1.6 | 3.0 |
| `w03` | 10 | 10 | 10 | 7.1 | 1.3 | 3.0 |
| `w04` | 10 | 10 | 10 | 7.7 | 1.7 | 3.0 |
| `w05` | 10 | 10 | 10 | 8.7 | 3.2 | 3.0 |
| `w06` | 10 | 10 | 10 | 5.4 | 3.1 | 3.0 |
| `w07` | 10 | 10 | 10 | 8.6 | 2.3 | 3.0 |
| `w08` | 10 | 10 | 10 | 9.6 | 2.6 | 3.5 |
| `w09` | 10 | 10 | 10 | 12.2 | 2.6 | 3.4 |
| `w10` | 10 | 10 | 10 | 9.6 | 5.7 | 3.2 |
| `w11` | 10 | 10 | 10 | 7.4 | 7.0 | 3.0 |
| `w12` | 10 | 10 | 10 | 2.5 | 5.7 | 4.2 |
| `w13` | 10 | 0 | 10 | 2.2 | 6.6 | 4.1 |

## ۳. ریل ۱۰ مطلب «جدیدترین‌ها» در صفحهٔ اصلی (مدل آفلاین از `modified_gmt`)

| # | نوع | مسیر | تاریخ ویرایش |
|---:|---|---|---|
| 1 | `city` | `/city/manujan/` | `2026-12-04 00:51:16` |
| 2 | `city` | `/city/tiran-karvan/` | `2026-12-04 00:51:13` |
| 3 | `city` | `/city/bardsir/` | `2026-12-04 00:51:11` |
| 4 | `city` | `/city/anbarabad/` | `2026-12-04 00:51:08` |
| 5 | `city` | `/city/golpayegan/` | `2026-12-04 00:51:06` |
| 6 | `city` | `/city/kohgiluyeh/` | `2026-12-04 00:51:03` |
| 7 | `city` | `/city/harand/` | `2026-12-04 00:51:00` |
| 8 | `city` | `/city/buin-miandasht/` | `2026-12-04 00:50:57` |
| 9 | `city` | `/city/anar/` | `2026-12-04 00:50:52` |
| 10 | `city` | `/city/maneh/` | `2026-12-04 00:50:49` |

## ۴. برترین صفحات از نظر پیوند ورودی درون‌متنی

| مسیر | نوع | ورودی متنی | ورودی کل | PageRank متنی |
|---|---|---:|---:|---:|
| `/province/fars/` | `province` | 45 | 46 | 0.00835 |
| `/province/razavi-khorasan/` | `province` | 45 | 46 | 0.01656 |
| `/city/shiraz/` | `city` | 39 | 40 | 0.00416 |
| `/province/gilan/` | `province` | 35 | 39 | 0.01404 |
| `/province/tehran/` | `province` | 35 | 36 | 0.01603 |
| `/city/kazerun/` | `city` | 34 | 36 | 0.00234 |
| `/city/sepidan/` | `city` | 33 | 37 | 0.00235 |
| `/city/marvdasht/` | `city` | 33 | 34 | 0.00233 |
| `/city/fasa/` | `city` | 32 | 33 | 0.00268 |
| `/city/pasargad/` | `city` | 31 | 33 | 0.00204 |
| `/attraction/` | `archive` | 31 | 32 | 0.02354 |
| `/city/` | `archive` | 31 | 32 | 0.02354 |
| `/province/` | `archive` | 31 | 32 | 0.02354 |
| `/city/darab/` | `city` | 30 | 34 | 0.00157 |
| `/city/larestan/` | `city` | 30 | 34 | 0.00157 |

## ۵. دامنه‌های بیرونی پرتکرار در خروجی‌ها

- `fa.wikipedia.org`: 682
- `maps.google.com`: 495
- `mehrnews.com`: 251
- `visitiran.ir`: 125
- `iranicaonline.org`: 107
- `whc.unesco.org`: 99
- `britannica.com`: 67
- `cgie.org.ir`: 66
- `citypopulation.de`: 61
- `amar.org.ir`: 58
- `tabnak.ir`: 42
- `commons.wikimedia.org`: 39

## ۶. فهرست خطاهای نیازمند رسیدگی

### پیوندهای داخلی شکسته (521)
- `{"source": "/city/tabriz/", "target": "/attraction/tabriz-historic-bazaar/", "anchor": "بازار تاریخی تبریز", "post_type": "city", "wave_id": "w01"}`
- `{"source": "/city/tabriz/", "target": "/attraction/el-goli-tabriz/", "anchor": "ائل‌گلی تبریز", "post_type": "city", "wave_id": "w01"}`
- `{"source": "/city/chaharbagh/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w19"}`
- `{"source": "/city/chaharbagh/", "target": "/city/talqan/", "anchor": "طالقان", "post_type": "city", "wave_id": "w19"}`
- `{"source": "/city/eshtehard/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w18"}`
- `{"source": "/city/eshtehard/", "target": "/city/talqan/", "anchor": "طالقان", "post_type": "city", "wave_id": "w18"}`
- `{"source": "/city/taleghan/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w44"}`
- `{"source": "/city/taleghan/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w44"}`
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
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/hypothermia-first-aid/", "anchor": "پیشگیری از هیپوترمی", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/gps-navigation-tools/", "anchor": "ابزارهای مسیریابی و نقشه آفلاین", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/lost-in-nature-guide/", "anchor": "واکنش صحیح در زمان گم‌شدن", "post_type": "attraction", "wave_id": null}`

### همسایه‌های نامعتبر (60)
- `{"source": "/city/esfarayen/", "neighbor_slug": "bam-safiabad", "wave_id": "w25", "has_outbox_overlay": false}`
- `{"source": "/city/jajarm/", "neighbor_slug": "maneh-samalqan", "wave_id": "w40", "has_outbox_overlay": false}`
- `{"source": "/city/faruj/", "neighbor_slug": "bam-safiabad", "wave_id": "w36", "has_outbox_overlay": false}`
- `{"source": "/city/garmeh/", "neighbor_slug": "galikesh", "wave_id": "w43", "has_outbox_overlay": false}`
- `{"source": "/city/nain/", "neighbor_slug": "ardakan-city", "wave_id": "w39", "has_outbox_overlay": false}`
- `{"source": "/city/nain/", "neighbor_slug": "meybod-city", "wave_id": "w39", "has_outbox_overlay": false}`
- `{"source": "/city/mobarakeh/", "neighbor_slug": "isfahan", "wave_id": "w22", "has_outbox_overlay": false}`
- `{"source": "/city/jarqavieh/", "neighbor_slug": "isfahan", "wave_id": "w45", "has_outbox_overlay": false}`
- `{"source": "/city/varzaneh/", "neighbor_slug": "ashkezar-city", "wave_id": "w45", "has_outbox_overlay": false}`
- `{"source": "/city/eyvan/", "neighbor_slug": "gilangharb", "wave_id": "w36", "has_outbox_overlay": false}`
- `{"source": "/city/ahram/", "neighbor_slug": "bushehr-city", "wave_id": "w30", "has_outbox_overlay": false}`
- `{"source": "/city/ahram/", "neighbor_slug": "borazjan", "wave_id": "w30", "has_outbox_overlay": false}`
- `{"source": "/city/farsan/", "neighbor_slug": "shahrekord", "wave_id": "w28", "has_outbox_overlay": false}`
- `{"source": "/city/kiar/", "neighbor_slug": "shahrekord", "wave_id": "w36", "has_outbox_overlay": false}`
- `{"source": "/city/ben/", "neighbor_slug": "shahrekord", "wave_id": "w42", "has_outbox_overlay": false}`
- `{"source": "/city/bijar/", "neighbor_slug": "qorveh", "wave_id": "w29", "has_outbox_overlay": false}`
- `{"source": "/city/bijar/", "neighbor_slug": "kabudarahang-city", "wave_id": "w29", "has_outbox_overlay": false}`
- `{"source": "/city/paveh/", "neighbor_slug": "salasa-babajani", "wave_id": "w20", "has_outbox_overlay": false}`
- `{"source": "/city/javanrud/", "neighbor_slug": "salasa-babajani", "wave_id": "w20", "has_outbox_overlay": false}`
- `{"source": "/city/sarpol-e-zahab/", "neighbor_slug": "salasa-babajani", "wave_id": "w21", "has_outbox_overlay": false}`
- `{"source": "/city/sarpol-e-zahab/", "neighbor_slug": "gilangharb", "wave_id": "w21", "has_outbox_overlay": false}`
- `{"source": "/city/sonqor/", "neighbor_slug": "qorveh", "wave_id": "w21", "has_outbox_overlay": false}`
- `{"source": "/city/sonqor/", "neighbor_slug": "asadabad-city", "wave_id": "w21", "has_outbox_overlay": false}`
- `{"source": "/city/dalahu/", "neighbor_slug": "gilangharb", "wave_id": "w41", "has_outbox_overlay": false}`
- `{"source": "/city/kordkuy/", "neighbor_slug": "bandar-e-torkaman", "wave_id": "w32", "has_outbox_overlay": false}`

### شهرستان موج بدون پیوند به استان (0)
- موردی یافت نشد.

### شهرستان موج بدون پیوند به جاذبه (0)
- موردی یافت نشد.

### تکرار مقصد در متن موج (0)
- موردی یافت نشد.

### پیوند به مسیر ریدایرکت ۳۰۱ (8)
- `{"source": "/province/south-khorasan/", "target": "/attraction/tabas-attractions/", "redirect_to": "/city/tabas/", "anchor": "جاهای دیدنی طبس", "wave_id": null}`
- `{"source": "/city/fereydunshahr/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "اصفهان", "wave_id": "w41"}`
- `{"source": "/city/khansar/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "اصفهان", "wave_id": "w41"}`
- `{"source": "/city/varzaneh/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "اصفهان", "wave_id": "w45"}`
- `{"source": "/city/chaharbagh/", "target": "/city/savojbolagh/", "redirect_to": "/city/savojablogh/", "anchor": "ساوجبلاغ", "wave_id": "w19"}`
- `{"source": "/attraction/naqsh-e-jahan-square-isfahan/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "راهنمای شهرستان اصفهان", "wave_id": null}`
- `{"source": "/attraction/ali-qapu-palace-isfahan/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "راهنمای شهرستان اصفهان", "wave_id": null}`
- `{"source": "/attraction/chehel-sotoon-palace-isfahan/", "target": "/city/isfahan/", "redirect_to": "/city/isfahan-city/", "anchor": "راهنمای شهرستان اصفهان", "wave_id": null}`

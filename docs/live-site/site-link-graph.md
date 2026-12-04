# گزارش گراف آفلاین پیوندهای داخلی و بیرونی سایت

- **زمان تولید (UTC):** `2026-12-04T04:32:34Z`
- **منبع پایه:** `google_drive/live-articles-20261202-220740.json` (`explicit`)
- **حالت هم‌پوشانی خروجی‌ها (`outbox_mode`):** `all`

## ۱. خلاصهٔ کل سایت

| شاخص | مقدار |
|---|---:|
| کل گره‌های منتشرشده (+ صفحه اصلی) | 682 |
| یال‌های پیوند درون‌متنی (`body`) | 5586 |
| یال‌های ساختاری قالب (`province/neighbor/recent`) | 3096 |
| صفحات بدون پیوند ورودی درون‌متنی (`orphan_body`) | 106 |
| صفحات بدون پیوند ورودی در کل سایت (`orphan_site`) | 72 |
| صفحات بدون پیوند خروجی درون‌متنی (`dead_end_body`) | 165 |
| پیوندهای داخلی شکسته در متن | 519 |
| پیوند به مسیرهای ریدایرکت ۳۰۱ | 8 |
| تکرار مقصد در یک متن موج | 0 |
| اسلاگ همسایهٔ نامعتبر (`sa_cty_neighbors`) | 52 |
| شهرستان موج بدون پیوند به استان در متن | 86 |
| شهرستان موج بدون پیوند به جاذبهٔ زنده در متن | 9 |

### تفکیک نوع محتوا

- `archive`: **6**
- `attraction`: **93**
- `city`: **484**
- `guide`: **67**
- `province`: **31**

## ۲. وضعیت موج‌های منتشرشده (و پیش‌نمایش موج جاری)

| موج | شهرستان‌ها | منتشرشده | خروجی بازنویسی‌شده | میانگین ورودی متنی | میانگین خروجی متنی | میانگین منبع بیرونی |
|---|---:|---:|---:|---:|---:|---:|
| `w01` | 10 | 10 | 10 | 11.2 | 3.2 | 3.0 |
| `w02` | 10 | 10 | 10 | 6.1 | 1.6 | 3.0 |
| `w03` | 10 | 10 | 10 | 7.4 | 1.3 | 3.0 |
| `w04` | 10 | 10 | 10 | 6.7 | 1.7 | 3.0 |
| `w05` | 10 | 10 | 10 | 8.9 | 3.2 | 3.0 |
| `w06` | 10 | 10 | 10 | 4.6 | 3.1 | 3.0 |
| `w07` | 10 | 10 | 10 | 8.4 | 2.3 | 3.0 |
| `w08` | 10 | 10 | 10 | 9.0 | 2.6 | 3.5 |
| `w09` | 10 | 10 | 10 | 12.2 | 2.6 | 3.4 |
| `w10` | 10 | 10 | 10 | 8.9 | 5.7 | 3.2 |
| `w11` | 10 | 10 | 10 | 7.1 | 7.0 | 3.0 |
| `w12` | 10 | 10 | 10 | 2.6 | 5.7 | 4.2 |
| `w13` | 10 | 0 | 10 | 2.1 | 6.6 | 4.1 |
| `w14` | 10 | 0 | 10 | 2.6 | 6.2 | 4.0 |
| `w15` | 10 | 0 | 10 | 2.5 | 5.9 | 4.0 |
| `w16` | 10 | 0 | 10 | 4.0 | 6.1 | 4.0 |
| `w17` | 10 | 0 | 10 | 4.4 | 5.9 | 3.9 |
| `w18` | 10 | 0 | 10 | 3.9 | 5.4 | 3.8 |
| `w19` | 10 | 0 | 3 | 4.3 | 8.0 | 5.0 |
| `w20` | 10 | 0 | 4 | 2.6 | 4.9 | 13.5 |
| `w21` | 10 | 0 | 1 | 2.4 | 1.8 | 8.3 |
| `w22` | 10 | 0 | 5 | 6.5 | 6.2 | 8.7 |
| `w23` | 10 | 0 | 4 | 7.3 | 7.5 | 12.4 |
| `w24` | 10 | 0 | 4 | 5.9 | 7.8 | 12.7 |
| `w25` | 10 | 0 | 3 | 9.1 | 10.0 | 7.4 |
| `w26` | 10 | 0 | 4 | 10.2 | 13.5 | 12.2 |
| `w27` | 10 | 0 | 7 | 2.4 | 2.4 | 16.3 |
| `w28` | 10 | 0 | 5 | 7.8 | 8.5 | 11.4 |
| `w29` | 10 | 0 | 3 | 11.7 | 14.8 | 7.1 |
| `w30` | 10 | 0 | 2 | 9.2 | 13.5 | 10.1 |
| `w31` | 10 | 0 | 2 | 12.2 | 13.2 | 8.6 |
| `w32` | 10 | 0 | 3 | 10.8 | 12.5 | 13.1 |
| `w33` | 10 | 0 | 5 | 8.7 | 9.3 | 15.4 |
| `w34` | 10 | 0 | 2 | 6.3 | 8.6 | 11.0 |
| `w35` | 10 | 0 | 4 | 9.7 | 12.9 | 10.2 |
| `w36` | 10 | 0 | 1 | 10.0 | 13.4 | 7.6 |
| `w37` | 10 | 0 | 2 | 9.4 | 11.4 | 8.2 |
| `w38` | 10 | 0 | 1 | 10.8 | 15.1 | 7.8 |
| `w39` | 10 | 0 | 2 | 10.8 | 14.0 | 11.4 |
| `w40` | 10 | 0 | 4 | 6.5 | 6.8 | 12.6 |
| `w41` | 10 | 0 | 7 | 3.8 | 3.7 | 19.9 |
| `w42` | 10 | 0 | 2 | 7.5 | 10.3 | 10.8 |
| `w43` | 10 | 0 | 2 | 5.5 | 9.0 | 9.8 |
| `w44` | 10 | 0 | 4 | 4.9 | 6.0 | 11.5 |
| `w45` | 10 | 0 | 5 | 3.9 | 4.4 | 15.9 |
| `w46` | 10 | 0 | 1 | 9.3 | 12.8 | 6.0 |
| `w48` | 10 | 0 | 3 | 5.0 | 6.5 | 10.2 |
| `w49` | 3 | 0 | 2 | 1.0 | 0.67 | 20.0 |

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
| `/province/fars/` | `province` | 45 | 46 | 0.00873 |
| `/province/razavi-khorasan/` | `province` | 45 | 46 | 0.01538 |
| `/city/shiraz/` | `city` | 39 | 40 | 0.00432 |
| `/province/tehran/` | `province` | 35 | 36 | 0.01659 |
| `/city/kazerun/` | `city` | 34 | 36 | 0.00244 |
| `/city/sepidan/` | `city` | 33 | 37 | 0.00244 |
| `/city/marvdasht/` | `city` | 33 | 34 | 0.00242 |
| `/city/larestan/` | `city` | 32 | 35 | 0.00175 |
| `/city/fasa/` | `city` | 32 | 33 | 0.00278 |
| `/city/pasargad/` | `city` | 31 | 33 | 0.00213 |
| `/attraction/` | `archive` | 31 | 32 | 0.02278 |
| `/city/` | `archive` | 31 | 32 | 0.02278 |
| `/province/` | `archive` | 31 | 32 | 0.02278 |
| `/province/gilan/` | `province` | 30 | 39 | 0.01127 |
| `/city/darab/` | `city` | 30 | 34 | 0.00163 |

## ۵. دامنه‌های بیرونی پرتکرار در خروجی‌ها

- `mehrnews.com`: 510
- `fa.wikipedia.org`: 487
- `maps.google.com`: 410
- `amar.org.ir`: 285
- `tabnak.ir`: 225
- `visitiran.ir`: 158
- `irna.ir`: 132
- `iranicaonline.org`: 103
- `cgie.org.ir`: 103
- `chtn.ir`: 96
- `whc.unesco.org`: 95
- `britannica.com`: 66

## ۶. فهرست خطاهای نیازمند رسیدگی

### پیوندهای داخلی شکسته (519)
- `{"source": "/city/tabriz/", "target": "/attraction/tabriz-historic-bazaar/", "anchor": "بازار تاریخی تبریز", "post_type": "city", "wave_id": "w01"}`
- `{"source": "/city/tabriz/", "target": "/attraction/el-goli-tabriz/", "anchor": "ائل‌گلی تبریز", "post_type": "city", "wave_id": "w01"}`
- `{"source": "/city/chaharbagh/", "target": "/city/sojablogh/", "anchor": "ساوجبلاغ", "post_type": "city", "wave_id": "w19"}`
- `{"source": "/city/chaharbagh/", "target": "/city/talqan/", "anchor": "طالقان", "post_type": "city", "wave_id": "w19"}`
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
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/heatstroke-first-aid/", "anchor": "کمک‌های اولیه گرمازدگی", "post_type": "attraction", "wave_id": null}`
- `{"source": "/attraction/gahar-lake-dorud/", "target": "/first-aid-kit-checklist/", "anchor": "جعبه کمک‌های اولیه کمپینگ", "post_type": "attraction", "wave_id": null}`

### همسایه‌های نامعتبر (52)
- `{"source": "/city/esfarayen/", "neighbor_slug": "bam-safiabad", "wave_id": "w25", "has_outbox_overlay": false}`
- `{"source": "/city/jajarm/", "neighbor_slug": "maneh-samalqan", "wave_id": "w40", "has_outbox_overlay": false}`
- `{"source": "/city/faruj/", "neighbor_slug": "bam-safiabad", "wave_id": "w36", "has_outbox_overlay": false}`
- `{"source": "/city/garmeh/", "neighbor_slug": "galikesh", "wave_id": "w43", "has_outbox_overlay": false}`
- `{"source": "/city/nain/", "neighbor_slug": "ardakan-city", "wave_id": "w39", "has_outbox_overlay": false}`
- `{"source": "/city/nain/", "neighbor_slug": "meybod-city", "wave_id": "w39", "has_outbox_overlay": false}`
- `{"source": "/city/mobarakeh/", "neighbor_slug": "isfahan", "wave_id": "w22", "has_outbox_overlay": true}`
- `{"source": "/city/jarqavieh/", "neighbor_slug": "isfahan", "wave_id": "w45", "has_outbox_overlay": true}`
- `{"source": "/city/varzaneh/", "neighbor_slug": "ashkezar-city", "wave_id": "w45", "has_outbox_overlay": false}`
- `{"source": "/city/eyvan/", "neighbor_slug": "gilangharb", "wave_id": "w36", "has_outbox_overlay": false}`
- `{"source": "/city/bushehr/", "neighbor_slug": "borazjan", "wave_id": null, "has_outbox_overlay": false}`
- `{"source": "/city/ahram/", "neighbor_slug": "bushehr-city", "wave_id": "w30", "has_outbox_overlay": false}`
- `{"source": "/city/ahram/", "neighbor_slug": "borazjan", "wave_id": "w30", "has_outbox_overlay": false}`
- `{"source": "/city/farsan/", "neighbor_slug": "shahrekord", "wave_id": "w28", "has_outbox_overlay": false}`
- `{"source": "/city/kiar/", "neighbor_slug": "shahrekord", "wave_id": "w36", "has_outbox_overlay": false}`
- `{"source": "/city/ben/", "neighbor_slug": "shahrekord", "wave_id": "w42", "has_outbox_overlay": false}`
- `{"source": "/city/hendijan/", "neighbor_slug": "bandar-mahshahr", "wave_id": "w40", "has_outbox_overlay": true}`
- `{"source": "/city/hendijan/", "neighbor_slug": "omidieh", "wave_id": "w40", "has_outbox_overlay": true}`
- `{"source": "/city/hendijan/", "neighbor_slug": "bandar-deylam", "wave_id": "w40", "has_outbox_overlay": true}`
- `{"source": "/city/hoveyzeh/", "neighbor_slug": "dasht-e-azadegan", "wave_id": "w39", "has_outbox_overlay": true}`
- `{"source": "/city/bijar/", "neighbor_slug": "qorveh", "wave_id": "w29", "has_outbox_overlay": false}`
- `{"source": "/city/bijar/", "neighbor_slug": "kabudarahang-city", "wave_id": "w29", "has_outbox_overlay": false}`
- `{"source": "/city/javanrud/", "neighbor_slug": "salasa-babajani", "wave_id": "w20", "has_outbox_overlay": false}`
- `{"source": "/city/sarpol-e-zahab/", "neighbor_slug": "salasa-babajani", "wave_id": "w21", "has_outbox_overlay": false}`
- `{"source": "/city/sarpol-e-zahab/", "neighbor_slug": "gilangharb", "wave_id": "w21", "has_outbox_overlay": false}`

### شهرستان موج بدون پیوند به استان (86)
- `{"source": "/city/jolfa/", "expected_province": "/province/east-azerbaijan/", "wave_id": "w33"}`
- `{"source": "/city/ahar/", "expected_province": "/province/east-azerbaijan/", "wave_id": "w22"}`
- `{"source": "/city/sarein/", "expected_province": "/province/ardabil/", "wave_id": "w44"}`
- `{"source": "/city/meshgin-shahr/", "expected_province": "/province/ardabil/", "wave_id": "w23"}`
- `{"source": "/city/shahreza/", "expected_province": "/province/isfahan/", "wave_id": "w22"}`
- `{"source": "/city/mobarakeh/", "expected_province": "/province/isfahan/", "wave_id": "w22"}`
- `{"source": "/city/jarqavieh/", "expected_province": "/province/isfahan/", "wave_id": "w45"}`
- `{"source": "/city/dehaqan/", "expected_province": "/province/isfahan/", "wave_id": "w41"}`
- `{"source": "/city/chadegan/", "expected_province": "/province/isfahan/", "wave_id": "w42"}`
- `{"source": "/city/kuhpayeh/", "expected_province": "/province/isfahan/", "wave_id": "w45"}`
- `{"source": "/city/meymeh-vazvan/", "expected_province": "/province/isfahan/", "wave_id": "w45"}`
- `{"source": "/city/dehloran/", "expected_province": "/province/ilam/", "wave_id": "w33"}`
- `{"source": "/city/chardavol/", "expected_province": "/province/ilam/", "wave_id": "w34"}`
- `{"source": "/city/badreh/", "expected_province": "/province/ilam/", "wave_id": "w44"}`
- `{"source": "/city/chavar/", "expected_province": "/province/ilam/", "wave_id": "w45"}`
- `{"source": "/city/sirvan/", "expected_province": "/province/ilam/", "wave_id": "w45"}`
- `{"source": "/city/ganaveh/", "expected_province": "/province/bushehr/", "wave_id": "w27"}`
- `{"source": "/city/jam/", "expected_province": "/province/bushehr/", "wave_id": "w32"}`
- `{"source": "/city/saman/", "expected_province": "/province/chaharmahal-bakhtiari/", "wave_id": "w41"}`
- `{"source": "/city/farrokhshahr/", "expected_province": "/province/chaharmahal-bakhtiari/", "wave_id": "w48"}`
- `{"source": "/city/aghajari/", "expected_province": "/province/khuzestan/", "wave_id": "w44"}`
- `{"source": "/city/andika/", "expected_province": "/province/khuzestan/", "wave_id": "w37"}`
- `{"source": "/city/bagh-e-malek/", "expected_province": "/province/khuzestan/", "wave_id": "w27"}`
- `{"source": "/city/hamidiyeh/", "expected_province": "/province/khuzestan/", "wave_id": "w35"}`
- `{"source": "/city/dasht-azadegan/", "expected_province": "/province/khuzestan/", "wave_id": "w27"}`

### شهرستان موج بدون پیوند به جاذبه (9)
- `{"source": "/city/sarein/", "expected_attraction": "/attraction/alvarez-ski-resort-sareyn/", "wave_id": "w44"}`
- `{"source": "/city/astara/", "expected_attraction": "/attraction/heyran-pass-astara/", "wave_id": "w29"}`
- `{"source": "/city/astara/", "expected_attraction": "/attraction/laton-waterfall-astara/", "wave_id": "w29"}`
- `{"source": "/city/masal/", "expected_attraction": "/attraction/olsablangah-masal/", "wave_id": "w35"}`
- `{"source": "/city/masal/", "expected_attraction": "/attraction/avishu-cave-masal/", "wave_id": "w35"}`
- `{"source": "/city/qeshm/", "expected_attraction": "/attraction/qeshm-stars-valley-geopark/", "wave_id": "w23"}`
- `{"source": "/city/qeshm/", "expected_attraction": "/attraction/hara-forest-qeshm/", "wave_id": "w23"}`
- `{"source": "/city/qeshm/", "expected_attraction": "/attraction/portuguese-castle-qeshm/", "wave_id": "w23"}`
- `{"source": "/city/kabutarahang/", "expected_attraction": "/attraction/ali-sadr-cave-hamedan-guide/", "wave_id": "w24"}`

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

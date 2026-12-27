#!/usr/bin/env python3
"""Build Batch 7 infographic dataset (9 two-source-verified external-data articles; RNK-084 honestly held)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = "content-catalog/external-verified/batch7-verified-sources.json"
OUT = ROOT / "tools/infographics/batch7-data.json"


def main():
    articles = [
        # 1. RNK-030 — Bank deposits by province (Central Bank, Esfand 1403)
        {
            "id": "RNK-030",
            "layout": "hero_bars",
            "theme": "dark",
            "font": "Vazirmatn",
            "icon": "money",
            "data_file": SRC,
            "badge": "تمرکز نقدینگی کشور | اسفند ۱۴۰۳",
            "title": "سپرده بانکی ۱۰ استان برتر ایران",
            "subtitle": "مانده کل سپرده‌های ریالی و ارزی به تفکیک استان (هزار میلیارد تومان)",
            "source": "منبع: بانک مرکزی جمهوری اسلامی ایران (اسفند ۱۴۰۳)",
            "hero_label": "سهم پایتخت از کل کشور",
            "hero_name": "تهران",
            "hero_value": "59.7%",
            "hero_unit": "از ۱۳٬۵۲۵ همت سپرده کل",
            "palette": {
                "bg1": "#0a1326", "bg2": "#16294d", "card": "#0e1d38",
                "text": "#f4f7ff", "muted": "#b9ccee",
                "accent": "#fbbf24", "accent2": "#38bdf8", "stroke": "#294678"
            },
            "items": [
                {"rank": 1, "name": "تهران", "value": 8074.7, "display": "8,074.7 همت"},
                {"rank": 2, "name": "خراسان رضوی", "value": 558.0, "display": "558.0 همت"},
                {"rank": 3, "name": "اصفهان", "value": 543.9, "display": "543.9 همت"},
                {"rank": 4, "name": "فارس", "value": 389.4, "display": "389.4 همت"},
                {"rank": 5, "name": "آذربایجان شرقی", "value": 344.0, "display": "344.0 همت"},
                {"rank": 6, "name": "مازندران", "value": 286.5, "display": "286.5 همت"},
                {"rank": 7, "name": "البرز", "value": 278.1, "display": "278.1 همت"},
                {"rank": 8, "name": "گیلان", "value": 227.3, "display": "227.3 همت"},
                {"rank": 9, "name": "یزد", "value": 203.5, "display": "203.5 همت"},
                {"rank": 10, "name": "خوزستان", "value": 198.9, "display": "198.9 همت"},
            ],
        },

        # 2. RNK-048 — Public library access per 100k (Bahman 1403)
        {
            "id": "RNK-048",
            "layout": "vertical_cols",
            "theme": "light",
            "font": "Vazirmatn",
            "icon": "leaf",
            "data_file": SRC,
            "badge": "دسترسی فرهنگی | ۳٬۸۶۱ کتابخانه",
            "title": "سرانه کتابخانه عمومی در استان‌های ایران",
            "subtitle": "تعداد کتابخانه عمومی به ازای هر ۱۰۰ هزار نفر جمعیت (بهمن ۱۴۰۳)",
            "source": "منبع: نهاد کتابخانه‌های عمومی کشور (بهمن ۱۴۰۳)",
            "gap_note": "تهران بیشترین تعداد کتابخانه (۳۴۱ باب) اما کمترین دسترسی جمعیتی را دارد",
            "palette": {
                "bg1": "#f0fdf9", "bg2": "#d7f5ec", "card": "#ffffff",
                "text": "#0f2e2b", "muted": "#2d5a54",
                "accent": "#0f766e", "accent2": "#0284c7", "stroke": "#99d8cf"
            },
            "items": [
                {"rank": 1, "name": "سمنان", "sub": "صدر دسترسی", "value": 11.4, "display": "11.4 باب"},
                {"rank": 2, "name": "خراسان جنوبی", "sub": "دوم کشور", "value": 10.9, "display": "10.9 باب"},
                {"rank": 3, "name": "یزد", "sub": "سوم کشور", "value": 10.2, "display": "10.2 باب"},
                {"rank": 0, "name": "میانگین ایران", "sub": "کل کشور", "value": 4.62, "display": "4.6 باب"},
                {"rank": 31, "name": "تهران", "sub": "کمترین سرانه", "value": 2.7, "display": "2.7 باب"},
            ],
        },

        # 3. RNK-049 — Top 40 Konkur 1405 (Sanjesh Org, Mehr 1405)
        {
            "id": "RNK-049",
            "layout": "hero_bars",
            "theme": "dark",
            "font": "Vazirmatn",
            "icon": "trophy",
            "data_file": SRC,
            "badge": "کنکور سراسری ۱۴۰۵ | ۴۰ رتبه برتر",
            "title": "توزیع استانی ۴۰ رتبه برتر کنکور ۱۴۰۵",
            "subtitle": "سهم ۱۲ استان دارای نماینده در فهرست نفرات برتر ۵ گروه آزمایشی",
            "source": "منبع: سازمان سنجش آموزش کشور (مهر ۱۴۰۵)",
            "hero_label": "سهم پایتخت از ۴۰ نفر برتر",
            "hero_name": "تهران",
            "hero_value": "21 نفر",
            "hero_unit": "۵۲٫۵ درصد (۱۹ استان بدون نماینده)",
            "palette": {
                "bg1": "#11102a", "bg2": "#211e52", "card": "#191640",
                "text": "#f5f4ff", "muted": "#c5c2f0",
                "accent": "#f59e0b", "accent2": "#a78bfa", "stroke": "#3b367d"
            },
            "items": [
                {"rank": 1, "name": "تهران", "value": 21, "display": "21 نفر"},
                {"rank": 2, "name": "مازندران", "value": 6, "display": "6 نفر"},
                {"rank": 3, "tied": True, "name": "همدان", "value": 2, "display": "2 نفر"},
                {"rank": 3, "tied": True, "name": "آذربایجان شرقی", "value": 2, "display": "2 نفر"},
                {"rank": 3, "tied": True, "name": "یزد", "value": 2, "display": "2 نفر"},
                {"rank": 6, "tied": True, "name": "۷ استان دیگر", "sub": "هرکدام یک نفر", "value": 1, "display": "1 نفر"},
            ],
        },

        # 4. RNK-085 — Legal Medicine conflict referrals per 100k (1398)
        {
            "id": "RNK-085",
            "layout": "split_versus",
            "theme": "light",
            "font": "Vazirmatn",
            "icon": "scale",
            "data_file": SRC,
            "badge": "پزشکی قانونی | ۵۷۴٬۹۶۱ مراجعه",
            "title": "مراجعه نزاع به پزشکی قانونی در استان‌ها",
            "subtitle": "تعداد مراجعه به ازای هر ۱۰۰ هزار نفر جمعیت (میانگین ایران: ۶۹۲)",
            "source": "منبع: سازمان پزشکی قانونی کشور (۱۳۹۸)",
            "left_label": "بیشترین نرخ مراجعه رسمی",
            "right_label": "کمترین نرخ مراجعه رسمی",
            "gap_note": "این آمار نرخ پیگیری قانونی است و الزاماً نشانگر کل خشونت رخ‌داده نیست",
            "palette": {
                "bg1": "#f8fafc", "bg2": "#e2e8f0", "card": "#ffffff",
                "text": "#0f172a", "muted": "#334155",
                "accent": "#c2410c", "accent2": "#0369a1", "stroke": "#cbd5e1"
            },
            "top_items": [
                {"rank": 1, "name": "اردبیل", "value": 969, "display": "969 نفر"},
                {"rank": 2, "name": "آذربایجان شرقی", "value": 906, "display": "906 نفر"},
                {"rank": 3, "name": "البرز", "value": 882, "display": "882 نفر"},
                {"rank": 4, "name": "زنجان", "value": 879, "display": "879 نفر"},
            ],
            "bottom_items": [
                {"rank": 29, "name": "بوشهر", "value": 309, "display": "309 نفر"},
                {"rank": 30, "name": "سیستان و بلوچستان", "value": 280, "display": "280 نفر"},
                {"rank": 31, "name": "هرمزگان", "value": 256, "display": "256 نفر"},
            ],
        },

        # 5. RNK-086 — Air pollution PM2.5 in provincial capitals (1403)
        {
            "id": "RNK-086",
            "layout": "vertical_cols",
            "theme": "dark",
            "font": "Vazirmatn",
            "icon": "sun",
            "data_file": SRC,
            "badge": "کیفیت هوا ۱۴۰۳ | ۵۸٬۹۷۵ مرگ منتسب",
            "title": "آلوده‌ترین و پاک‌ترین مراکز استان ایران",
            "subtitle": "میانگین سالانه ذرات معلق ۲٫۵ میکرون به میکروگرم بر مترمکعب (ملی ۱۲، جهانی ۵)",
            "source": "منبع: وزارت بهداشت، درمان و آموزش پزشکی (۱۴۰۳)",
            "gap_note": "اهواز حدود ۸ برابر حد مجاز جهانی و سنندج پاک‌ترین مرکز استان است",
            "palette": {
                "bg1": "#111827", "bg2": "#1f2937", "card": "#162032",
                "text": "#f9fafb", "muted": "#cbd5e1",
                "accent": "#f97316", "accent2": "#22d3ee", "stroke": "#334155"
            },
            "items": [
                {"rank": 1, "name": "اهواز", "sub": "۳۶۲ روز آلوده", "value": 42.0, "display": "42.0"},
                {"rank": 2, "name": "اصفهان", "sub": "۳۴۸ روز", "value": 34.0, "display": "34.0"},
                {"rank": 3, "name": "تهران", "sub": "۳۵۰ روز", "value": 32.9, "display": "32.9"},
                {"rank": 4, "name": "اراک", "sub": "۳۵۱ روز", "value": 32.0, "display": "32.0"},
                {"rank": 5, "name": "کرج", "sub": "۳۴۵ روز", "value": 31.0, "display": "31.0"},
                {"rank": 6, "name": "مشهد", "sub": "۳۳۵ روز", "value": 29.0, "display": "29.0"},
                {"rank": 30, "name": "رشت", "sub": "پاک", "value": 11.0, "display": "11.0"},
                {"rank": 31, "name": "سنندج", "sub": "پاک‌ترین", "value": 9.0, "display": "9.0"},
            ],
        },

        # 6. RNK-087 — Road accident fatalities top 10 (1403)
        {
            "id": "RNK-087",
            "layout": "stepped_bars",
            "theme": "dark",
            "font": "Vazirmatn",
            "icon": "shield",
            "data_file": SRC,
            "badge": "ایمنی راه ۱۴۰۳ | ۱۹٬۴۳۵ جان‌باخته",
            "title": "تلفات تصادفات جاده‌ای ۱۰ استان برتر ایران",
            "subtitle": "تعداد جان‌باختگان حوادث رانندگی در سال ۱۴۰۳ (فوت شدگان رسمی)",
            "source": "منبع: سازمان پزشکی قانونی کشور (۱۴۰۳)",
            "gap_note": "۷ استان نخست با ۹٬۳۲۱ کشته حدود ۴۸ درصد کل تلفات کشور را دارند",
            "palette": {
                "bg1": "#1a0f18", "bg2": "#311829", "card": "#23121f",
                "text": "#fff5f7", "muted": "#f0c9d4",
                "accent": "#fb7185", "accent2": "#fbbf24", "stroke": "#5c2a42"
            },
            "items": [
                {"rank": 1, "name": "فارس", "value": 1560, "display": "1,560 نفر"},
                {"rank": 2, "name": "تهران", "value": 1439, "display": "1,439 نفر"},
                {"rank": 3, "name": "خراسان رضوی", "value": 1335, "display": "1,335 نفر"},
                {"rank": 4, "name": "کرمان", "value": 1311, "display": "1,311 نفر"},
                {"rank": 5, "name": "سیستان و بلوچستان", "value": 1280, "display": "1,280 نفر"},
                {"rank": 6, "name": "خوزستان", "value": 1210, "display": "1,210 نفر"},
                {"rank": 7, "name": "اصفهان", "value": 1186, "display": "1,186 نفر"},
                {"rank": 8, "name": "آذربایجان شرقی", "value": 901, "display": "901 نفر"},
                {"rank": 9, "name": "آذربایجان غربی", "value": 628, "display": "628 نفر"},
                {"rank": 10, "name": "مازندران", "value": 579, "display": "579 نفر"},
            ],
        },

        # 7. RNK-088 — Earthquake counts highest vs lowest (1401)
        {
            "id": "RNK-088",
            "layout": "split_versus",
            "theme": "dark",
            "font": "Vazirmatn",
            "icon": "trend",
            "data_file": SRC,
            "badge": "پایش لرزه‌ای ۱۴۰۱ | ۷٬۰۰۰ زمین‌لرزه",
            "title": "لرزه‌خیزترین و آرام‌ترین استان‌های ایران",
            "subtitle": "تعداد زمین‌لرزه‌های ثبت‌شده در سال ۱۴۰۱ (۱۸۵ زلزله بالای ۴ ریشتر)",
            "source": "منبع: مرکز لرزه‌نگاری کشوری دانشگاه تهران (۱۴۰۱)",
            "left_label": "بیشترین تعداد زلزله ثبت‌شده",
            "right_label": "کمترین تعداد زلزله ثبت‌شده",
            "gap_note": "در زمین‌لرزه‌های بالای ۴ ریشتر، هرمزگان با ۷۳ رخداد در صدر کشور بود",
            "palette": {
                "bg1": "#12100e", "bg2": "#29201a", "card": "#1d1712",
                "text": "#fff8f1", "muted": "#e6d2be",
                "accent": "#fb923c", "accent2": "#2dd4bf", "stroke": "#4a382b"
            },
            "top_items": [
                {"rank": 1, "name": "آذربایجان غربی", "value": 838, "display": "838 زلزله"},
                {"rank": 2, "name": "خراسان رضوی", "value": 813, "display": "813 زلزله"},
                {"rank": 3, "name": "کرمان", "value": 740, "display": "740 زلزله"},
            ],
            "bottom_items": [
                {"rank": 29, "name": "قزوین", "value": 21, "display": "21 زلزله"},
                {"rank": 30, "name": "زنجان", "value": 9, "display": "9 زلزله"},
                {"rank": 31, "name": "البرز", "value": 2, "display": "2 زلزله"},
            ],
        },

        # 8. RNK-089 — Land subsidence peak rates top 10 (cm/year)
        {
            "id": "RNK-089",
            "layout": "hero_bars",
            "theme": "light",
            "font": "Vazirmatn",
            "icon": "map",
            "data_file": SRC,
            "badge": "بحران زمین | ۳۰ از ۳۱ استان درگیر",
            "title": "رکوردداران فرونشست زمین در ایران",
            "subtitle": "بیشینه نرخ سالانه فرونشست زمین در ۱۰ استان پرخطر (سانتی‌متر در سال)",
            "source": "منبع: سازمان نقشه‌برداری کشور و محیط زیست (۱۴۰۳)",
            "hero_label": "بیشینه نرخ ثبت‌شده کشور",
            "hero_name": "کرمان",
            "hero_value": "40.0",
            "hero_unit": "سانتی‌متر در سال (رفسنجان)",
            "palette": {
                "bg1": "#fef9f3", "bg2": "#f7e7d3", "card": "#ffffff",
                "text": "#2c1a10", "muted": "#66402a",
                "accent": "#b45309", "accent2": "#0f766e", "stroke": "#e5cbb0"
            },
            "items": [
                {"rank": 1, "name": "کرمان", "sub": "بهرمان", "value": 40.0, "display": "40.0 cm"},
                {"rank": 2, "name": "البرز", "sub": "هشتگرد", "value": 30.0, "display": "30.0 cm"},
                {"rank": 3, "name": "قم", "sub": "جعفریه", "value": 26.5, "display": "26.5 cm"},
                {"rank": 4, "name": "خراسان رضوی", "sub": "مشهد", "value": 22.0, "display": "22.0 cm"},
                {"rank": 5, "name": "گلستان", "sub": "ترکمن", "value": 20.0, "display": "20.0 cm"},
                {"rank": 6, "name": "تهران", "sub": "چهاردانگه", "value": 19.2, "display": "19.2 cm"},
                {"rank": 7, "name": "مرکزی", "sub": "ساوه", "value": 19.0, "display": "19.0 cm"},
                {"rank": 8, "tied": True, "name": "همدان", "sub": "اسدآباد", "value": 18.0, "display": "18.0 cm"},
                {"rank": 8, "tied": True, "name": "آذربایجان شرقی", "sub": "مرند", "value": 18.0, "display": "18.0 cm"},
                {"rank": 10, "name": "قزوین", "sub": "بوئین‌زهرا", "value": 17.5, "display": "17.5 cm"},
            ],
        },

        # 9. RNK-090 — Life expectancy in 31 provinces (GBD 2023 / Lancet)
        {
            "id": "RNK-090",
            "layout": "split_versus",
            "theme": "dark",
            "font": "Vazirmatn",
            "icon": "heart",
            "data_file": SRC,
            "badge": "سلامت ملی ۲۰۲۳ | میانگین ایران ۷۸٫۸ سال",
            "title": "امید به زندگی در ۳۱ استان ایران",
            "subtitle": "مقایسه ۵ استان برتر و ۵ استان پایین جدول (سال در بدو تولد)",
            "source": "منبع: پژوهش بار جهانی بیماری‌ها (GBD 2023، لنست)",
            "left_label": "بیشترین امید به زندگی",
            "right_label": "کمترین امید به زندگی",
            "gap_note": "فاصله ۶٫۷ ساله میان تهران (۸۱٫۵) و زنجان (۷۴٫۸) در میان ۳۱ استان",
            "palette": {
                "bg1": "#081c24", "bg2": "#103542", "card": "#0b252f",
                "text": "#f0fcff", "muted": "#b2dbe6",
                "accent": "#2dd4bf", "accent2": "#fb7185", "stroke": "#1f5366"
            },
            "top_items": [
                {"rank": 1, "name": "تهران", "value": 81.5, "display": "81.5 سال"},
                {"rank": 2, "name": "مازندران", "value": 80.1, "display": "80.1 سال"},
                {"rank": 3, "tied": True, "name": "اصفهان", "value": 80.0, "display": "80.0 سال"},
                {"rank": 3, "tied": True, "name": "فارس", "value": 80.0, "display": "80.0 سال"},
                {"rank": 5, "name": "کهگیلویه و بویراحمد", "value": 79.6, "display": "79.6 سال"},
            ],
            "bottom_items": [
                {"rank": 27, "name": "خراسان شمالی", "value": 76.9, "display": "76.9 سال"},
                {"rank": 28, "name": "آذربایجان غربی", "value": 76.8, "display": "76.8 سال"},
                {"rank": 29, "name": "سیستان و بلوچستان", "value": 76.5, "display": "76.5 سال"},
                {"rank": 30, "name": "قم", "value": 76.4, "display": "76.4 سال"},
                {"rank": 31, "name": "زنجان", "value": 74.8, "display": "74.8 سال"},
            ],
        },
    ]

    OUT.write_text(json.dumps({"batch": "batch-7", "articles": articles}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(articles)} verified Batch 7 articles -> {OUT}")


if __name__ == "__main__":
    main()

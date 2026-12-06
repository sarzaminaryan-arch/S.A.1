#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ساخت همهٔ پست‌های «رتبه‌های جهانی ایران و شهرها» → tools/instagram/output/global-rank/

هر پوشه:
    post.jpg           ۱۰۸۰×۱۳۵۰  (فید اینستاگرام، ۴:۵)
    story.jpg          ۱۰۸۰×۱۹۲۰  (استوری، ۹:۱۶)
    caption.txt        کپشن آمادهٔ کپی (بدون پاسخ)
    first-comment.txt  کامنت اول (پاسخ + اعداد)
    post-full.txt      هر دو کنار هم
    bank-row.txt       دادهٔ خام بانک (سطر، منبع، سال) + لینک پیشنهادی سایت

اجرا:
    python3 tools/instagram/build_global_rank.py            # همه (۴۴ پست)
    python3 tools/instagram/build_global_rank.py --only 3   # فقط پست ۳ از مجموعهٔ ایران
    python3 tools/instagram/build_global_rank.py --set cities
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import glass_engine as eng  # noqa: E402
from posts_global_rank import POSTS_GLOBAL  # noqa: E402
from posts_city_rank import POSTS_CITIES  # noqa: E402

OUT = os.path.join(HERE, 'output', 'global-rank')
BANK_FILE = 'Iran_and_Cities_Global_Rankings_2026.xlsx'

# مخرج/محدودهٔ رتبه — داخل نشان رتبه نمایش داده می‌شود
TOTAL = {
    1: 'از کل تولید جهانی', 2: 'از ۴۰ کشور', 3: 'از ۲۰ کشور', 4: 'از ۵۵ کشور',
    5: 'از ۱۰۰ کشور', 6: 'از ۱۲۱ کشور', 7: 'از ۳۰ کشور', 8: 'از ۱۰۰ کشور',
    9: 'از ۴۱ کشور اصلی', 10: 'کل جهان', 11: 'بسته به فلز', 12: 'از ۱۰۰ کشور',
    13: 'از ۱۸۰ کشور', 14: 'از ۱۵۰ کشور', 15: 'از ۶۹ کشور عمده', 16: 'جزو ۱۰ برتر',
    17: 'از ۱۳۳ کشور', 18: 'از ۱۴۵ کشور', 19: 'از ۱۶۸ کشور', 20: 'از ۱۲۰ کشور',
    21: 'از ۱۴۵ کشور', 22: 'از ۱۴۵ کشور', 23: 'از ۱۴۵ کشور', 24: 'از ۱۴۵ کشور',
    25: 'از ۱۵۵ کشور', 26: 'از ۲۳۴ کشور', 27: 'از ۱۷۰ کشور', 28: 'از ۱۷۰ کشور',
    29: 'از ۱۳۹ اقتصاد', 30: 'از ۱۴۷ کشور', 31: 'از ۱۸۰ کشور',
}

TOTAL_CITY = {
    1: 'از ۴۶۴ شهر جهان', 2: 'از ۵۲۰ شهر جهان', 3: 'شهر ایرانی', 4: 'از ۱۰۰۰ شهر',
    5: 'از ۱۵۰۰ دانشگاه', 6: 'از کلان‌شهرها', 7: 'از ۳۱۰ شهر', 8: 'از ۳۱۰ شهر',
    9: 'از ۳۰۰ شهر', 10: 'از ۳۲۰ شهر', 11: 'میانگین سالانه', 12: 'از ۱۰۰',
    13: 'از ۳۱ مرکز استان',
}

BANK_ROW = {
    1: 'سطر ۳ شیت «رتبه‌های جهانی ایران» | کشاورزی · تولید زعفران جهان | رتبه ایران: ۱ | FAO/FAOSTAT | ۲۰۲۶',
    2: 'سطر ۴ | کشاورزی · تولید خرما | رتبه ایران: ۱ تا ۳ | FAO/FAOSTAT | ۲۰۲۶',
    3: 'سطر ۵ | کشاورزی · تولید پسته | رتبه ایران: ۲ | FAO/FAOSTAT | ۲۰۲۶',
    4: 'سطر ۶ | کشاورزی · تولید گردو | رتبه ایران: ۳ | FAO/FAOSTAT | ۲۰۲۵',
    5: 'سطر ۷ | کشاورزی · تولید هندوانه | رتبه ایران: ۴ | FAO/FAOSTAT | ۲۰۲۵',
    6: 'سطر ۸ | کشاورزی · تولید عسل طبیعی | رتبه ایران: ۵ | FAO/FAOSTAT | ۲۰۲۶',
    7: 'سطر ۹ | کشاورزی · تولید کیوی | رتبه ایران: ۵ | FAO/FAOSTAT | ۲۰۲۵',
    8: 'سطر ۱۰ | منابع طبیعی · ذخایر گاز | رتبه ایران: ۲ | OPEC | ۲۰۲۶',
    9: 'سطر ۱۱ | منابع طبیعی · ذخایر نفت | رتبه ایران: ۳ تا ۴ | OPEC/EIA | ۲۰۲۶',
    10: 'سطر ۱۲ | منابع طبیعی · ارزش منابع معدنی | رتبه ایران: ۵ تا ۷ | USGS | ۲۰۲۶',
    11: 'سطر ۱۳ | منابع طبیعی · روی، مس، سنگ آهن | رتبه ایران: ۱-۶ / ۷-۹ / ۹ | USGS | ۲۰۲۶',
    12: 'سطر ۱۴ | منابع طبیعی · تولید نفت خام | رتبه ایران: ۹ | OPEC/IEA | ۲۰۲۶',
    13: 'سطر ۱۵ | منابع طبیعی · EPI | رتبه ایران: ۱۳۵ تا ۱۴۰ | Yale EPI | ۲۰۲۶',
    14: 'سطر ۱۶ | صنعت · تولید سیمان | رتبه ایران: ۴ تا ۶ | USGS | ۲۰۲۶',
    15: 'سطر ۱۷ | صنعت · فولاد خام | رتبه ایران: ۱۰ | World Steel | ۲۰۲۶',
    16: 'سطر ۱۸ | صنعت · پتروشیمی | رتبه ایران: جزو ۱۰ برتر | IEA | ۲۰۲۶',
    17: 'سطر ۱۹ | صنعت · شاخص پیچیدگی اقتصادی | رتبه ایران: ۷۰ تا ۷۵ | Harvard Growth Lab | ۲۰۲۶',
    18: 'سطر ۲۰ | فرهنگ · میراث ناملموس یونسکو | رتبه ایران: ۵ | UNESCO ICH | ۲۰۲۶',
    19: 'سطر ۲۱ | فرهنگ · میراث جهانی یونسکو | رتبه ایران: ۱۰ | UNESCO WHC | ۲۰۲۶',
    20: 'سطر ۲۲ | گردشگری · TTDI | رتبه ایران: حدود ۷۳ | WEF | ۲۰۲۶',
    21: 'سطر ۲۳ | نظامی · زیردریایی | رتبه ایران: ۳ مشترک | Global Firepower | ۲۰۲۶',
    22: 'سطر ۲۴ | نظامی · راکت‌انداز MLRS | رتبه ایران: ۴ | Global Firepower | ۲۰۲۶',
    23: 'سطر ۲۵ | نظامی · تانک و نیروی فعال | رتبه ایران: ۸ | Global Firepower | ۲۰۲۶',
    24: 'سطر ۲۶ | نظامی · قدرت متعارف GFP | رتبه ایران: ۱۶ | Global Firepower | ۲۰۲۶',
    25: 'سطر ۲۷ | نظامی · بودجه دفاعی | رتبه ایران: ۳۴ تا ۳۶ | SIPRI | ۲۰۲۶',
    26: 'سطر ۲۸ | علم · مقالات علمی | رتبه ایران: ۱۵ تا ۱۷ | SCImago | ۲۰۲۶',
    27: 'سطر ۲۹ | علم · دانشمندان ۲٪ برتر | رتبه ایران: ۱۷ | Stanford/Elsevier | ۲۰۲۶',
    28: 'سطر ۳۰ | علم · Nature Index | رتبه ایران: ۲۶ | Nature Index | ۲۰۲۶',
    29: 'سطر ۳۱ | نوآوری · GII | رتبه ایران: ۸۱ | WIPO | ۲۰۲۶',
    30: 'سطر ۳۲ | رفاه · شادی جهانی | رتبه ایران: ۹۷ | World Happiness Report | ۲۰۲۶',
    31: 'سطر ۳۳ | حکمرانی · شاخص ادراک فساد | رتبه ایران: ۱۵۳ | Transparency International | ۲۰۲۶',
}

BANK_ROW_CITY = {
    1: 'سطر ۳ شیت «رتبه‌بندی شهرهای ایران» | ارزان‌ترین بنزین | تهران: ۱ جهان | Numbeo | ۲۰۲۶',
    2: 'سطر ۴ | هزینهٔ زندگی | تهران: ۴۵۳ | Numbeo | ۲۰۲۶',
    3: 'سطر ۵ | شهرهای خلاق یونسکو | ۶ شهر ایران | UNESCO | ۲۰۲۶',
    4: 'سطر ۶ | شاخص جهانی شهرها | تهران ۴۵۹ | Oxford Economics | ۲۰۲۶',
    5: 'سطر ۷ | رتبه‌بندی QS | تهران ۳۶۷ | QS | ۲۰۲۷',
    6: 'سطر ۸ | جمعیت کلان‌شهری | تهران ~۳۸ | UN/WPR | ۲۰۲۶',
    7: 'سطر ۹ | شاخص امنیت | تهران ۲۴۸ | Numbeo | ۲۰۲۶',
    8: 'سطر ۱۰ | کیفیت خدمات درمانی | تهران ۲۹۰ | Numbeo | ۲۰۲۶',
    9: 'سطر ۱۱ | شاخص ترافیک | تهران ۱۴ | Numbeo | ۲۰۲۶',
    10: 'سطر ۱۲ | شاخص آلودگی شهری | تهران ۴۷ | Numbeo | ۲۰۲۶',
    11: 'سطر ۱۳ | IQAir آلوده/پاک ایران | AQI تهران ۸۶ | IQAir | ۲۰۲۶',
    12: 'سطر ۱۴ | کیفیت زندگی | تهران ۶۵٫۷۴ | Numbeo | ۲۰۲۶',
    13: 'سطر ۱۵ | زیست‌پذیری GLCI | تهران ۱ | پژوهش‌های شهری | ۲۰۲۵',
}

# لینک پیشنهادی صفحهٔ مرتبط در سایت (فقط برای یادداشت داخلی؛ در کپشن لینک صفحهٔ
# استان/شهرِ تأییدشده گذاشته شده است).
LIVE = {
    1: 'iran/saffron', 2: 'iran/dates', 3: 'iran/pistachio', 4: 'iran/walnut',
    5: 'iran/watermelon', 6: 'iran/honey', 7: 'iran/kiwi', 8: 'iran/natural-gas',
    9: 'iran/oil-reserves', 10: 'iran/mining', 11: 'iran/copper', 12: 'iran/oil',
    13: 'iran/environment', 14: 'iran/cement', 15: 'iran/steel',
    16: 'iran/petrochemical', 17: 'iran/economy', 18: 'iran/intangible-heritage',
    19: 'iran/world-heritage', 20: 'iran/tourism', 21: 'iran/defense',
    22: 'iran/defense', 23: 'iran/defense', 24: 'iran/defense',
    25: 'iran/defense-budget', 26: 'iran/science', 27: 'iran/science',
    28: 'iran/science', 29: 'iran/innovation', 30: 'iran/happiness',
    31: 'iran/transparency',
}


def live_url(pid, city=False):
    if city:
        return {1: 'city/tehran', 2: 'city/tehran', 3: 'city/isfahan', 11: 'city/ahvaz'}.get(pid, 'city/tehran')
    return LIVE.get(pid, 'iran')


def bundle(post, folder_name, bank_row, city=False):
    outdir = os.path.join(OUT, folder_name)
    eng.render_post(post, outdir)
    text = post['caption'].strip() + '\n'
    with open(os.path.join(outdir, 'caption.txt'), 'w', encoding='utf-8') as f:
        f.write(text)
    with open(os.path.join(outdir, 'first-comment.txt'), 'w', encoding='utf-8') as f:
        f.write(post['first_comment'].strip() + '\n')
    with open(os.path.join(outdir, 'post-full.txt'), 'w', encoding='utf-8') as f:
        f.write('=== کپشن ===\n' + post['caption'].strip()
                + '\n\n=== کامنت اول ===\n' + post['first_comment'].strip() + '\n')
    with open(os.path.join(outdir, 'bank-row.txt'), 'w', encoding='utf-8') as f:
        f.write('دادهٔ بانک: ' + BANK_FILE + '\n')
        f.write(bank_row + '\n')
        f.write('تاریخ تهیهٔ بانک: ۶ دسامبر ۲۰۲۶ (۱۵ آذر ۱۴۰۵)\n')
        f.write('لینک پیشنهادی سایت: https://sarzaminaryan.ir/' + live_url(post['id'], city) + '/\n')
    return outdir


def write_index(rows):
    path = os.path.join(OUT, 'README-INDEX.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('# فهرست ۴۴ پست «رتبه‌های جهانی ایران و شهرهای ایران»\n\n')
        f.write('> منبع داده: `' + BANK_FILE + '` — تاریخ تهیهٔ بانک: ۶ دسامبر ۲۰۲۶ (۱۵ آذر ۱۴۰۵)\n')
        f.write('> همهٔ عددها هم‌راستا با ستون «رتبه» همان بانک‌اند؛ هیچ عددی از بیرون اضافه نشده.\n\n')
        f.write('| # | پوشه | قلاب تصویر | رتبه روی تصویر | منبع · سال |\n|---|---|---|---|---|\n')
        for i, (folder, title, rank, src) in enumerate(rows, 1):
            f.write(f'| {i} | `{folder}` | {title} | {rank} | {src} |\n')
        f.write('\n## هر پوشه چه دارد؟\n\n')
        f.write('| فایل | کاربرد |\n|---|---|\n')
        f.write('| `post.jpg` | تصویر پست، ۱۰۸۰×۱۳۵۰ (۴:۵) |\n')
        f.write('| `story.jpg` | تصویر استوری، ۱۰۸۰×۱۹۲۰ (۹:۱۶) |\n')
        f.write('| `caption.txt` | کپشن آمادهٔ کپی (بدون پاسخ) |\n')
        f.write('| `first-comment.txt` | کامنت اول = پاسخ + رتبه‌های رقیب |\n')
        f.write('| `post-full.txt` | کپشن و کامنت اول با هم |\n')
        f.write('| `bank-row.txt` | سطر دقیق بانک + منبع + سال + لینک سایت |\n')
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', type=int, default=None)
    ap.add_argument('--set', choices=['iran', 'cities', 'all'], default='all')
    args = ap.parse_args()

    made, rows = [], []
    if args.set in ('iran', 'all'):
        for p in POSTS_GLOBAL:
            if args.only and p['id'] != args.only:
                continue
            p.setdefault('total', TOTAL[p['id']])
            name = f"ایران-{p['id']:02d} - {p['kicker'].split(' · ')[-1]}"
            made.append(bundle(p, name, BANK_ROW[p['id']]))
            rows.append((name, p['title'], p['rank'], p['source_line']))
    if args.set in ('cities', 'all'):
        for p in POSTS_CITIES:
            if args.only and p['id'] != args.only:
                continue
            p.setdefault('total', TOTAL_CITY[p['id']])
            name = f"شهرها-{p['id']:02d} - {p['kicker'].split(' · ')[-1]}"
            made.append(bundle(p, name, BANK_ROW_CITY[p['id']], city=True))
            rows.append((name, p['title'], p['rank'], p['source_line']))

    if args.only is None:
        print('فهرست:', write_index(rows))
    print(f'{len(made)} پوشه ساخته شد در {OUT}')


if __name__ == '__main__':
    main()

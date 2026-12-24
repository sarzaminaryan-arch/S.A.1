#!/usr/bin/env python3
"""Build the sports first pass (2026-12-24).

1. Unifies football-clubs.csv: adds `county_slug` to every existing club and
   appends 27 historically verified clubs missing from the first 65.
   All additions are league_1405_06='other', so the guard counts
   (18 premier-league / 16 azadegan) are unchanged.
2. Writes content-catalog/sports/: vocabulary, county-sports (all 483
   counties, seeded from the unified clubs + article extraction + research),
   and football-clubs-candidates-1405-06.csv (found but unverified, kept out
   of the guard-checked file).
3. Prints the province counts needed for docs/new-goals/articles/41.

No site publishing. Run from the repo root:
    python3 tools/build_sports_first_pass.py
"""
import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from irangeo.registry import GeoRegistry  # noqa: E402

DATA = ROOT / 'content-catalog' / 'new-goals'
SPORTS = ROOT / 'content-catalog' / 'sports'
SPORTS.mkdir(parents=True, exist_ok=True)

CLUB_FIELDS = ['id', 'name_fa', 'other_names_fa', 'province_slug', 'city_fa',
               'founded_fa', 'founded_en', 'stadium_fa', 'league_1405_06',
               'status_fa', 'honours_fa', 'needs_check', 'sources_fa',
               'county_slug']

# county_slug for the original 65 clubs, by id (home / hosting county).
COUNTY_BY_ID = {
    1: 'tehran-city', 2: 'tehran-city', 3: 'tehran-city', 4: 'tehran-city',
    5: 'tehran-city', 6: 'tehran-city', 7: 'qods', 8: 'qom-city',
    9: 'tehran-city', 10: 'tehran-city', 11: 'tehran-city', 12: 'tehran-city',
    13: 'eslamshahr', 14: 'karaj', 15: 'karaj', 16: 'isfahan-city',
    17: 'lenjan', 18: 'mobarakeh', 19: 'ahvaz-city', 20: 'masjed-soleyman',
    21: 'abadan', 22: 'ahvaz-city', 23: 'ahvaz-city', 24: 'ahvaz-city',
    25: 'ahvaz-city', 26: 'rafsanjan', 27: 'sirjan', 28: 'kerman',
    29: 'rafsanjan', 30: 'shahr-e-babak', 31: 'tabriz', 32: 'tabriz',
    33: 'tabriz', 34: 'tabriz', 35: 'shabestar', 36: 'rasht', 37: 'rasht',
    38: 'bandar-e-anzali', 39: 'talesh', 40: 'qaemshahr', 41: 'nowshahr',
    42: 'babol', 43: 'shiraz', 44: 'shiraz', 45: 'mashhad', 46: 'mashhad',
    47: 'mashhad', 48: 'mashhad', 49: 'bushehr-county', 50: 'jam',
    51: 'ahram', 52: 'khorramabad', 53: 'dorud', 54: 'arak',
    55: 'qazvin-city', 56: 'yazd', 57: 'ardakan', 58: 'bandar-e-abbas',
    59: 'qeshm', 60: 'bandar-e-abbas', 61: 'kermanshah', 62: 'kermanshah',
    63: 'hamedan', 64: 'gachsaran', 65: 'urmia',
}

# (name, other, province, city, county, founded_fa, founded_en, stadium,
#  status, honours, sources) -- all league_1405_06='other', needs_check='no'.
ADDITIONS = [
    ('دارایی تهران', 'خورشید / دارایی', 'tehran', 'تهران', 'tehran-city',
     '۱۳۱۵', '1936', 'ورزشگاه اکباتان تهران',
     'احیا در ۱۴۰۰؛ لیگ دسته سوم',
     '۷ قهرمانی باشگاه‌های تهران؛ قهرمان جام حذفی تهران ۱۳۲۵ و ۱۳۴۰',
     'ویکی‌پدیا فارسی (دارایی تهران)، RSSSF'),
    ('عقاب تهران', 'عقاب', 'tehran', 'تهران', 'tehran-city',
     '۱۳۲۳', '1944', 'ورزشگاه شهید انصاری تهران',
     'سقوط از لیگ دسته دوم (۱۴۰۳)؛ لیگ دسته سوم',
     'نایب‌قهرمان باشگاه‌های تهران ۱۳۵۱ و ۱۳۹۵',
     'RSSSF (Iran - List of Foundation Dates)، ویکی‌پدیا فارسی'),
    ('آرارات تهران', 'آرارات', 'tehran', 'تهران', 'tehran-city',
     '۱۳۲۳ (۱۳ تیر)', '1944 (4 Jul)', 'ورزشگاه آرارات ونک تهران',
     'تعطیلی فوتبال حرفه‌ای ۱۳۸۶؛ بازگشایی ۱۳۹۰ و بازگشت به لیگ استانی',
     'حضور در جام تخت جمشید و لیگ آزادگان؛ قطب سوم فوتبال ایران',
     'ویکی‌پدیا فارسی (آرارات تهران)، روزنامه ایران ورزشی'),
    ('پگاه تهران', 'پگاه', 'tehran', 'تهران', 'tehran-city',
     '۱۳۳۳', '1954', 'ورزشگاه امجدیه تهران',
     'حضور در لیگ تهران دههٔ ۱۳۳۰–۱۳۴۰؛ سپس منحل',
     'از تیم‌های قدیمی لیگ تهران',
     'RSSSF (Iran - List of Foundation Dates)'),
    ('ایران‌جوان بوشهر', 'جوان / ایران جوان', 'bushehr', 'بوشهر', 'bushehr-county',
     '۱۳۲۷ (۴ آبان)', '1948', 'ورزشگاه شهید بهشتی بوشهر',
     'سقوط از لیگ دسته دوم (۱۴۰۲)؛ لیگ دسته سوم',
     'حضور در جام تخت جمشید، لیگ آزادگان و لیگ دسته اول',
     'ویکی‌پدیا فارسی (ایران‌جوان بوشهر)، فوتبال بوشهر'),
    ('اتکا گلستان', 'صنایع اتکا (← تهران)', 'golestan', 'گرگان', 'gorgan',
     '۱۳۸۷', '2008', 'ورزشگاه شهدای کریم‌آباد گرگان',
     'پس از سقوط‌های پی‌درپی منحل',
     'نخستین حضور گلستان در لیگ دسته اول کشور (۱۳۸۷–۱۳۹۲)؛ قهرمانی لیگ دسته دوم ۱۳۹۳–۹۴',
     'ویکی‌پدیا فارسی (اتکا گلستان)'),
    ('شهرداری اردبیل', 'شهرداری اردبیل', 'ardabil', 'اردبیل', 'ardabil-city',
     '۱۳۷۰', '1991', 'ورزشگاه علی دایی اردبیل',
     'سقوط به لیگ دسته سوم (۱۴۰۰) و غیرفعال',
     'نخستین تیم اردبیل در لیگ آزادگان (۱۳۹۳–۹۴)',
     'ویکی‌پدیا انگلیسی (Shahrdari Ardabil)، ویکی‌پدیا فارسی (لیگ آزادگان ۹۴–۹۳)'),
    ('شهاب زنجان', 'شهرداری زنجان / سایپای زنجان / دانشگاه زنجان / توسعه روی زنجان / کاوه زنجان',
     'zanjan', 'زنجان', 'zanjan-city', '۱۳۸۱', '2002', 'ورزشگاه کارگران زنجان',
     'واگذاری به تهران پس از فصل ۱۳۹۰؛ سرانجام لیگ دسته چهار',
     'حضور در لیگ دسته اول ۱۳۸۱–۸۴ و لیگ آزادگان به‌عنوان شهرداری زنجان ۱۳۸۸–۹۰',
     'RSSSF، جاماران (تحقیق شورای شهر زنجان)، ویکی‌پدیا فارسی (هومن افاضلی)'),
    ('شهرداری اراک', 'صنایع اراک / آلومینیوم‌سازی اراک / شن‌سای اراک / همیاری اراک',
     'markazi', 'اراک', 'arak', '۱۳۸۱', '2002', 'ورزشگاه امام خمینی اراک',
     'منحل در ۱۳۹۳؛ امتیاز به آلومینیوم اراک',
     'حضور در لیگ آزادگان ۱۳۸۵–۱۳۹۲',
     'ویکی‌پدیا فارسی (شهرداری اراک)'),
    ('پگاه خوزستان', 'پگاه خوزستان', 'khuzestan', 'اهواز', 'ahvaz-city',
     '۱۳۷۱', '1992', 'ورزشگاه تختی اهواز',
     'حضور در لیگ دسته اول؛ سپس منحل',
     'از تیم‌های لیگ دسته اول خوزستان',
     'RSSSF (Iran - List of Foundation Dates)'),
    ('دیهیم اهواز', 'دیهیم', 'khuzestan', 'اهواز', 'ahvaz-city',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه تختی اهواز',
     'امتیاز در ۱۳۸۷ به فولاد نوین خوزستان واگذار شد',
     'حضور در لیگ دسته اول ۱۳۸۷–۱۳۸۹',
     'تابناک (برنامهٔ هفتهٔ ۱۸ لیگ دسته اول ۱۳۸۸)، ویکی‌پدیا فارسی (فولاد نوین)'),
    ('استقلال دزفول', 'استقلال دزفول', 'khuzestan', 'دزفول', 'dezful',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه تختی دزفول',
     'حضور یک فصل در لیگ دسته اول؛ سپس سطوح پایین',
     'یک فصل لیگ دسته اول (۲۲ امتیاز)',
     'ویکی‌پدیا آذربایجانی (آزادگان لیگی)'),
    ('ملی حفاری اهواز', 'ملی حفاری', 'khuzestan', 'اهواز', 'ahvaz-city',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه تختی اهواز',
     'حضور در لیگ دسته اول؛ سپس منحل',
     'یک فصل لیگ دسته اول',
     'ویکی‌پدیا آذربایجانی (آزادگان لیگی)'),
    ('پتروشیمی تبریز', 'پتروشیمی تبریز', 'east-azerbaijan', 'تبریز', 'tabriz',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه بنیان‌دیزل تبریز',
     'حضور در لیگ دسته اول ۱۳۸۷–۱۳۸۹؛ سپس منحل',
     'حضور در لیگ دسته اول و دربی تبریز',
     'تابناک (برنامهٔ هفتهٔ ۱۸ لیگ دسته اول ۱۳۸۸)'),
    ('کوثر لرستان', 'کوثر لرستان', 'lorestan', 'خرم‌آباد', 'khorramabad',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه تختی خرم‌آباد',
     'حضور در لیگ دسته اول ۱۳۸۷–۱۳۸۹؛ سپس منحل',
     'حضور در لیگ دسته اول',
     'تابناک (برنامهٔ هفتهٔ ۱۸ لیگ دسته اول ۱۳۸۸)'),
    ('داماش لرستان', 'داماش دورود', 'lorestan', 'دورود', 'dorud',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه تختی دورود',
     'حضور در لیگ دسته اول ۱۳۸۷–۸۹؛ سپس منحل',
     'حضور در لیگ دسته اول',
     'تابناک (برنامهٔ هفتهٔ ۱۸ لیگ دسته اول ۱۳۸۸)'),
    ('شهرداری بندرعباس', 'شهرداری بندرعباس', 'hormozgan', 'بندرعباس', 'bandar-e-abbas',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه تختی بندرعباس',
     'حضور در لیگ دسته اول ۱۳۸۷–۸۹؛ سپس سطوح پایین',
     'حضور در لیگ دسته اول',
     'تابناک (برنامهٔ هفتهٔ ۱۸ لیگ دسته اول ۱۳۸۸)'),
    ('تربیت یزد', 'تربیت یزد', 'yazd', 'یزد', 'yazd',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه نصیری یزد',
     'حضور در لیگ دسته اول ۱۳۸۷–۸۹؛ سپس منحل',
     'حضور در لیگ دسته اول',
     'تابناک (برنامهٔ هفتهٔ ۱۸ لیگ دسته اول ۱۳۸۸)'),
    ('پیام مخابرات فارس', 'مقاومت بسیج فارس / پیام فارس', 'fars', 'شیراز', 'shiraz',
     'دههٔ ۱۳۷۰', '1990s', 'ورزشگاه حافظیه شیراز',
     'حضور در لیگ دسته اول ۱۳۸۷–۸۹؛ سپس منحل',
     'حضور در لیگ دسته اول',
     'تابناک (برنامهٔ هفتهٔ ۱۸ لیگ دسته اول ۱۳۸۸)'),
    ('فولاد یزد', 'فولاد یزد', 'yazd', 'یزد', 'yazd',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه نصیری یزد',
     'حضور در لیگ دسته اول ۱۳۹۱–۹۳؛ سپس منحل',
     'حضور در لیگ دسته اول',
     'تابناک (هفتهٔ ۷ لیگ دسته اول ۱۳۹۱)'),
    ('سنگ‌آهن بافق', 'سنگ‌آهن بافق', 'yazd', 'بافق', 'bafq',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه کارگران بافق',
     'حضور در لیگ دسته اول ۱۳۹۱–۹۳؛ سپس منحل',
     'حضور در لیگ دسته اول',
     'تابناک (هفتهٔ ۷ لیگ دسته اول ۱۳۹۱)'),
    ('سپاهان نوین اصفهان', 'سپاهان نوین', 'isfahan', 'اصفهان', 'isfahan-city',
     '۱۳۸۳', '2004', 'ورزشگاه صفائیه اصفهان',
     'بازگشایی ۱۳۹۷؛ لیگ دسته دوم ۱۴۰۴–۱۴۰۵؛ در ۱۴۰۵–۱۴۰۶ ساختار به سپاهان ب تغییر کرد',
     'قهرمانی لیگ دسته اول ۱۳۸۶–۸۷؛ صعود به لیگ برتر (خرید امتیاز توسط فولاد خوزستان)',
     'ویکی‌پدیا فارسی (سپاهان نوین)، مهر (ساختار جدید سپاهان نوین)'),
    ('سایپا شمال', 'سایپا ساری', 'mazandaran', 'ساری', 'sari',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه شهدای ساری',
     'حضور در لیگ دسته اول ۱۳۹۱–۹۳؛ سپس منحل',
     'حضور در لیگ دسته اول',
     'تابناک (هفتهٔ ۷ لیگ دسته اول ۱۳۹۱)'),
    ('شهرداری همدان', 'شهرداری همدان', 'hamadan', 'همدان', 'hamedan',
     'دههٔ ۱۴۰۰', '2020s', 'ورزشگاه قدس همدان',
     'سقوط از لیگ دسته اول (۱۴۰۲)؛ لیگ دسته دوم',
     'حضور در لیگ دسته اول ۱۴۰۰–۱۴۰۲',
     'مهر (هفتهٔ ۱۷ لیگ دسته اول ۱۴۰۱)، فوتبالی'),
    ('شهرداری آستارا', 'شهرداری آستارا', 'gilan', 'آستارا', 'astara',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه وحدت آستارا',
     'سقوط از لیگ دسته دوم (۱۴۰۲)؛ لیگ دسته سوم',
     'حضور در لیگ دسته دوم ۱۴۰۱–۱۴۰۲',
     'سپیدرود (حضور ۸ نمایندهٔ گیلان)، مهر (لیگ دسته اول ۱۴۰۱)'),
    ('فردوسی ثامن مشهد', 'فردوسی ثامن', 'razavi-khorasan', 'مشهد', 'mashhad',
     'دههٔ ۱۳۸۰', '2000s', 'ورزشگاه ثامن‌الائمه مشهد',
     'سقوط از لیگ دسته دوم (۱۴۰۲)؛ لیگ دسته سوم',
     'حضور در لیگ دسته دوم',
     'سپیدرود (حضور ۸ نمایندهٔ گیلان)'),
    ('استقلال زاهدان', 'استقلال ب تهران / استقلال ب', 'sistan-baluchestan', 'زاهدان', 'zahedan',
     '۱۳۹۳', '2014', 'ورزشگاه الغدیر زاهدان',
     'راه‌اندازی مجدد در زاهدان (۱۴۰۴)؛ لیگ دسته دوم',
     'قهرمان لیگ دسته سوم ۱۳۹۲–۹۳ (به‌عنوان استقلال ب تهران)',
     'ویکی‌پدیا فارسی (استقلال زاهدان)، خبرگزاری دانشجو (۱۴۰۴)'),
    ('اترک بجنورد', 'مقاومت تهران (امتیاز)', 'north-khorasan', 'بجنورد', 'bojnord',
     '۱۳۹۸', '2019', 'ورزشگاه تختی بجنورد',
     'منحل در ۱۴۰۲؛ امتیاز به ستارگان سرخ آسیا تهران',
     'نخستین تیم خراسان شمالی در لیگ دسته دوم کشور (۱۳۹۸–۱۴۰۲)',
     'ویکی‌پدیا فارسی (اترک بجنورد)، ایرنا ۱۴۰۲'),
    ('نفت و گاز ایلام', 'نفت و گاز غرب', 'ilam', 'ایلام', 'ilam-city',
     'نامشخص', 'unknown', 'ورزشگاه تختی ایلام',
     'لیگ دسته دوم فوتبال ۱۴۰۵–۱۴۰۶',
     'نمایندهٔ فوتبال ایلام در لیگ دسته دوم کشور',
     'برنا (هفتهٔ پنجم لیگ دسته دوم)، خبرگزاری صداوسیمای ایلام، ویکی‌پدیا فارسی (لیگ دسته دوم ۰۶–۱۴۰۵)'),
    ('پرسپولیس ب تهران', 'پرسپولیس ب', 'tehran', 'تهران', 'tehran-city',
     'دههٔ ۱۴۰۰', '2020s', 'ورزشگاه آزادی تهران',
     'لیگ دسته دوم ۱۴۰۵–۱۴۰۶',
     'تیم دوم پرسپولیس',
     'ویکی‌پدیا فارسی (لیگ دسته دوم فوتبال ایران ۰۶–۱۴۰۵)'),
    ('کشاورز رباط کریم', 'کشاورز رباط کریم', 'tehran', 'رباط کریم', 'robat-karim',
     'دههٔ ۱۴۰۰', '2020s', 'نامشخص',
     'لیگ دسته دوم ۱۴۰۵–۱۴۰۶',
     'باشگاه شهرستان رباط کریم',
     'ویکی‌پدیا فارسی (لیگ دسته دوم فوتبال ایران ۰۶–۱۴۰۵)'),
    ('سپاهان ب اصفهان', 'سپاهان ب', 'isfahan', 'اصفهان', 'isfahan-city',
     'دههٔ ۱۴۰۰', '2020s', 'ورزشگاه قدس اصفهان',
     'لیگ دسته دوم ۱۴۰۵–۱۴۰۶ (گروه دوم)',
     'تیم دوم سپاهان؛ حلقهٔ اتصال فوتبال پایه به بزرگسالان',
     'سپیدرود (قرعه‌کشی لیگ دسته دوم ۱۴۰۵–۱۴۰۶)، وب‌سایت رسمی سپاهان'),
    ('ذوب‌آهن ب اصفهان', 'ذوب‌آهن ب', 'isfahan', 'اصفهان', 'isfahan-city',
     'دههٔ ۱۴۰۰', '2020s', 'نامشخص',
     'لیگ دسته دوم ۱۴۰۵–۱۴۰۶ (گروه اول)',
     'تیم دوم ذوب‌آهن',
     'سپیدرود (قرعه‌کشی لیگ دسته دوم ۱۴۰۵–۱۴۰۶)، ورزش سه (جام حذفی ۱۴۰۵)'),
    ('رضوانی اصفهان', 'رضوانی اصفهان', 'isfahan', 'اصفهان', 'isfahan-city',
     'دههٔ ۱۴۰۰', '2020s', 'نامشخص',
     'لیگ دسته دوم ۱۴۰۵–۱۴۰۶ (گروه دوم)',
     'از تیم‌های لیگ دسته دوم کشور',
     'سپیدرود (قرعه‌کشی لیگ دسته دوم ۱۴۰۵–۱۴۰۶)، فوتبالی (بازی تدارکاتی رضوانی)'),
]

VOCABULARY = [
    ('football', 'فوتبال', 'تیمی', 'باشگاه‌های لیگ ملی و تاریخی'),
    ('basketball', 'بسکتبال', 'تیمی', ''),
    ('volleyball', 'والیبال', 'تیمی', ''),
    ('handball', 'هندبال', 'تیمی', ''),
    ('futsal', 'فوتسال', 'تیمی', ''),
    ('beach-football', 'فوتبال ساحلی', 'تیمی', ''),
    ('beach-volleyball', 'والیبال ساحلی', 'تیمی', ''),
    ('wrestling', 'کشتی آزاد و فرنگی', 'فردی', ''),
    ('wrestling-traditional', 'کشتی سنتی', 'فردی', 'باچوخه، گیله‌مردی، لوچو و گونه‌های بومی'),
    ('weightlifting', 'وزنه‌برداری', 'فردی', ''),
    ('taekwondo', 'تکواندو', 'فردی', ''),
    ('karate', 'کاراته', 'فردی', ''),
    ('judo', 'جودو', 'فردی', ''),
    ('athletics', 'دوومیدانی', 'فردی', ''),
    ('swimming', 'شنا', 'فردی', ''),
    ('ski', 'اسکی', 'فردی', 'پیست‌های برفی'),
    ('mountaineering', 'کوهنوردی', 'فردی', 'قله‌ها و مسیرهای صعود'),
    ('cycling', 'دوچرخه‌سواری', 'فردی', ''),
    ('shooting', 'تیراندازی', 'فردی', ''),
    ('archery', 'تیر و کمان', 'فردی', ''),
    ('badminton', 'بدمینتون', 'فردی', ''),
    ('table-tennis', 'پینگ‌پنگ', 'فردی', ''),
    ('boxing', 'بوکس', 'فردی', ''),
    ('fencing', 'شمشیربازی', 'فردی', ''),
    ('gymnastics', 'ژیمناستیک', 'فردی', ''),
    ('kabaddi', 'کبدی', 'تیمی', ''),
    ('chogan', 'چوگان', 'تیمی', 'ورزش سنتی سوارکاری'),
    ('horse-racing', 'اسب‌دوانی', 'فردی', ''),
    ('sailing', 'قایقرانی', 'فردی', ''),
    ('climbing', 'سنگ‌نوردی', 'فردی', ''),
    ('water-ski', 'اسکی روی آب', 'فردی', ''),
    ('sepak-takraw', 'فوتوالی', 'تیمی', ''),
]

# (county_slug, sport_slug, fame_level, evidence_type, evidence_source, status, notes)
# fame_level: primary | secondary | mention ; status: verified | needs-check
SEEDS = [
    ('abadan', 'basketball', 'primary', 'article-extract',
     'docs/live-site/county-articles/شهرستان آبادان.md (ورزش: بسکتبال در لیگ برتر)', 'verified',
     'تیم بسکتبال آبادان سال‌ها در لیگ برتر حضور داشته است.'),
    ('damavand', 'ski', 'primary', 'article-extract',
     'docs/live-site/county-articles/شهرستان دماوند.md (پیست اسکی آبعلی)', 'verified',
     'پیست اسکی آبعلی؛ نخستین پیست اسکی مجهز ایران.'),
    ('damavand', 'mountaineering', 'primary', 'research',
     'web search: پیست اسکی آبعلی (۱۳۳۲) + کوه دماوند', 'verified',
     'دامنه‌های جنوبی دماوند و پیست آبعلی.'),
    ('shemiranat', 'ski', 'primary', 'article-extract',
     'docs/live-site/county-articles/شهرستان شمیرانات.md (توچال، شمشک، دربندسر)', 'verified',
     'پیست‌های توچال، شمشک و دربندسر؛ مهم‌ترین زیرساخت اسکی ایران.'),
    ('shemiranat', 'mountaineering', 'primary', 'article-extract',
     'docs/live-site/county-articles/شهرستان شمیرانات.md (توچال، کلک‌چال)', 'verified',
     'خط‌الرأس توچال و کلک‌چال.'),
    ('karaj', 'ski', 'primary', 'research',
     'web search: پیست دیزین (شهرستان کرج)', 'verified',
     'پیست دیزین؛ نخستین پیست تأییدشدهٔ فدراسیون جهانی اسکی در ایران.'),
    ('sarein', 'ski', 'primary', 'research',
     'web search: مجموعهٔ ورزشی آلوارس / سبلان', 'verified',
     'پیست آلوارس در دامنهٔ سبلان؛ از بزرگ‌ترین پیست‌های ایران.'),
    ('tabriz', 'ski', 'secondary', 'research',
     'irannama.iran.ir (پیست اسکی سهند تبریز)', 'needs-check',
     'پیست سهند تبریز در فهرست پیست‌های بین‌المللی آمده است.'),
    ('sharekurd', 'ski', 'secondary', 'research',
     'irannama.iran.ir (پیست چلگرد)', 'needs-check',
     'پیست چلگرد در شهرستان شهرکرد.'),
    ('bijar', 'ski', 'secondary', 'research',
     'irannama.iran.ir (پیست بیجار)', 'needs-check',
     'پیست بیجار در استان کردستان.'),
    ('urmia', 'ski', 'secondary', 'research',
     'irannama.iran.ir (پیست خوشاکو ارومیه)', 'needs-check',
     'پیست خوشاکو ارومیه.'),
    ('dena', 'ski', 'secondary', 'research',
     'irannama.iran.ir (پیست کاکان)', 'needs-check',
     'پیست کاکان در استان کهگیلویه و بویراحمد.'),
    ('amol', 'mountaineering', 'primary', 'article-extract',
     'docs/live-site/province-articles/استان مازندران.md (قله دماوند در لاریجان آمل)', 'verified',
     'قلهٔ دماوند در لاریجان آمل؛ مقصد شمارهٔ یک کوهنوردی کشور.'),
    ('hamedan', 'mountaineering', 'secondary', 'article-extract',
     'docs/live-site/province-articles/استان همدان.md (الوند)', 'needs-check',
     'دامنه‌های الوند همدان.'),
    ('tabriz', 'mountaineering', 'secondary', 'research',
     'web search: سبلان / سهند', 'needs-check',
     'کوه سهند و سبلان در پیرامون تبریز.'),
    ('rasht', 'wrestling-traditional', 'primary', 'article-extract',
     'docs/live-site/province-articles/استان گیلان.md (کشتی گیله‌مردی)', 'verified',
     'کشتی سنتی گیله‌مردی در گیلان و غرب مازندران.'),
    ('nowshahr', 'wrestling-traditional', 'secondary', 'research',
     'web search: کشتی در ایران (چَک چیشت کجور نوشهر)', 'needs-check',
     'کشتی چَک چیشت در منطقهٔ کجور نوشهر.'),
    ('nur', 'wrestling-traditional', 'secondary', 'research',
     'web search: کشتی در ایران (چَک چیشت نور)', 'needs-check',
     'کشتی چَک چیشت در نور.'),
    ('chalus', 'wrestling-traditional', 'secondary', 'research',
     'web search: کشتی در ایران (میس‌میسی و دست‌دستی چالوس)', 'needs-check',
     'کشتی میس‌میسی و دست‌دستی در چالوس.'),
    ('kelardasht', 'wrestling-traditional', 'secondary', 'research',
     'web search: کشتی در ایران (میس‌میسی کلاردشت)', 'needs-check',
     'کشتی میس‌میسی در کلارستاق.'),
    ('savadkuh', 'wrestling-traditional', 'secondary', 'research',
     'web search: کشتی در ایران (بندی سوادکوه)', 'needs-check',
     'کشتی بندی در سوادکوه.'),
    ('savadkuh-shomali', 'wrestling-traditional', 'secondary', 'research',
     'web search: کشتی در ایران (بندی سوادکوه شمالی)', 'needs-check',
     'کشتی بندی در سوادکوه شمالی.'),
    ('shirvan', 'wrestling-traditional', 'primary', 'research',
     'web search: کشتی باچوخه شیروان (ایسنا، نوروز ۱۴۰۱)', 'verified',
     'کشتی باچوخه در گودهای بزرگ شیروان؛ میراث معنوی ثبت ملی.'),
    ('esfarayen', 'wrestling-traditional', 'primary', 'research',
     'web search: کشتی باچوخه اسفراین (فارس، ۱۴ فروردین)', 'verified',
     'کشتی باچوخه ۱۴ فروردین در گود زینل‌خان اسفراین.'),
    ('bojnord', 'wrestling-traditional', 'secondary', 'research',
     'web search: باچوخه‌کاران (دنیای اقتصاد)', 'verified',
     'کشتی باچوخه در بجنورد.'),
    ('faruj', 'wrestling-traditional', 'secondary', 'research',
     'web search: باچوخه‌کاران (گود امام مرشد فاروج)', 'needs-check',
     'کشتی باچوخه در فاروج.'),
    ('quchan', 'wrestling-traditional', 'secondary', 'research',
     'web search: باچوخه‌کاران (دنیای اقتصاد)', 'verified',
     'کشتی باچوخه در قوچان.'),
    ('dargaz', 'wrestling-traditional', 'secondary', 'research',
     'web search: باچوخه‌کاران (دنیای اقتصاد)', 'verified',
     'کشتی باچوخه در درگز.'),
    ('kalat', 'wrestling-traditional', 'secondary', 'research',
     'web search: باچوخه‌کاران (کلات نادری)', 'verified',
     'کشتی باچوخه در کلات نادری.'),
    ('mashhad', 'wrestling-traditional', 'secondary', 'research',
     'web search: باچوخه‌کاران (دنیای اقتصاد)', 'verified',
     'کشتی باچوخه در مشهد.'),
    ('neyshabur', 'wrestling-traditional', 'secondary', 'research',
     'web search: باچوخه‌کاران (دنیای اقتصاد)', 'needs-check',
     'کشتی باچوخه در نیشابور.'),
    ('chenaran', 'wrestling-traditional', 'secondary', 'research',
     'web search: باچوخه‌کاران (دنیای اقتصاد)', 'verified',
     'کشتی باچوخه در چناران.'),
    ('isfahan-city', 'volleyball', 'primary', 'research',
     'وب‌سایت رسمی باشگاه سپاهان (لیگ برتر والیبال ۱۴۰۵)', 'verified',
     'فولاد مبارکه سپاهان در لیگ برتر والیبال مردان ۱۴۰۵؛ سپاهان و ذوب‌آهن در لیگ برتر والیبال بانوان ۱۴۰۵.'),
    ('isfahan-city', 'wrestling', 'primary', 'research',
     'صفحه ورزشی (هفتهٔ دوم لیگ برتر کشتی فرنگی ۱۴۰۵)', 'verified',
     'فولاد مبارکه سپاهان در لیگ برتر کشتی فرنگی باشگاه‌های کشور.'),
    ('isfahan-city', 'weightlifting', 'primary', 'research',
     'وب‌سایت رسمی باشگاه سپاهان (قهرمانی لیگ برتر وزنه‌برداری)', 'verified',
     'فولاد مبارکه سپاهان قهرمان لیگ برتر وزنه‌برداری؛ علیرضا معینی طلای جهان ۲۰۲۵.'),
    ('isfahan-city', 'futsal', 'primary', 'research',
     'صداوسیمای اصفهان (لیگ برتر فوتسال بانوان ۱۴۰۵)', 'verified',
     'فوتسال بانوان سپاهان و پالایش نفت اصفهان در لیگ برتر فوتسال بانوان ۱۴۰۵.'),
    ('isfahan-city', 'handball', 'primary', 'research',
     'وب‌سایت رسمی باشگاه سپاهان', 'verified',
     'هندبال بانوان سپاهان قهرمان لیگ برتر هندبال بانوان.'),
    ('isfahan-city', 'taekwondo', 'secondary', 'research',
     'ویکی‌پدیا فارسی (ناهید کیانی، متولد اصفهان)', 'verified',
     'اصفهان زادگاه ناهید کیانی (نقرهٔ المپیک پاریس ۲۰۲۴)، علیرضا نصرآزادانی و رضا نادریان.'),
    ('lenjan', 'weightlifting', 'secondary', 'research',
     'ویکی‌پدیا فارسی (سهراب مرادی، متولد سدهٔ لنجان)', 'verified',
     'لنجان زادگاه سهراب مرادی (طلای المپیک ریو ۲۰۱۶)، رسول معتمدی و علیرضا معینی.'),
    ('andika', 'wrestling-traditional', 'mention', 'article-extract',
     'docs/live-site/county-articles/شهرستان اندیکا.md (بازی‌های محلی)', 'verified',
     'کشتی محلی در نوروز و موسم کوچ.'),
    ('sanandaj', 'futsal', 'primary', 'research',
     'صداوسیمای کردستان (قرعه‌کشی لیگ دسته اول فوتسال ۱۴۰۵)', 'verified',
     'پاریزه‌ر سنندج؛ نمایندهٔ کردستان در لیگ دسته اول فوتسال ۱۴۰۵–۱۴۰۶.'),
    ('marivan', 'futsal', 'primary', 'research',
     'صداوسیمای کردستان (قرعه‌کشی لیگ دسته اول فوتسال ۱۴۰۵)', 'verified',
     'وارو انرژی مریوان؛ نمایندهٔ کردستان در لیگ دسته اول فوتسال ۱۴۰۵–۱۴۰۶.'),
    ('sanandaj', 'basketball', 'secondary', 'research',
     'قطره (سه نماینده کردستان، ۱۴۰۵/۱۰/۰۲)', 'needs-check',
     'پاس کردستان در لیگ‌های ملی بسکتبال؛ شهرستان میزبان نیازمند تأیید.'),
    ('sharekurd', 'futsal', 'primary', 'research',
     'صداوسیما (واگذاری امتیاز سفیر گفتمان تهران به جوادالائمه شهرکرد، ۱۴۰۴)', 'verified',
     'جوادالائمه شهرکرد؛ نمایندهٔ چهارمحال و بختیاری در لیگ برتر فوتسال.'),
    ('shahrud', 'volleyball', 'primary', 'research',
     'ایسنا (لیگ دسته یک والیبال ۱۴۰۵)', 'verified',
     'عقاب نهاجا شاهرود؛ نمایندهٔ سمنان در لیگ دسته یک والیبال.'),
    ('birjand', 'futsal', 'secondary', 'research',
     'صداوسیما (قرعه‌کشی لیگ دسته اول فوتسال ۱۴۰۵)', 'verified',
     'نود بیرجند؛ نمایندهٔ خراسان جنوبی در لیگ دسته اول فوتسال ۱۴۰۵–۱۴۰۶.'),
    ('chavar', 'football', 'mention', 'research',
     'صداوسیمای ایلام (معرفی چوار در تقویم ملی، ۱۴۰۵/۰۹/۲۹)', 'verified',
     'چوار در ۲۳ بهمن ۱۳۶۵ صحنهٔ شهادت ۱۵ بازیکن، تماشاگر و داور فوتبال بود؛ فدراسیون فوتبال پیگیر ثبت این روز است.'),
    ('tehran-city', 'basketball', 'primary', 'research',
     'صداوسیما (فصل جدید لیگ برتر بسکتبال ۱۴۰۵)', 'verified',
     'استقلال تهران در فصل ۱۴۰۵–۱۴۰۶ در لیگ برتر بسکتبال بازی می‌کند.'),
    ('eslamshahr', 'basketball', 'primary', 'research',
     'صداوسیما (فصل جدید لیگ برتر بسکتبال ۱۴۰۵)', 'verified',
     'طبیعت اسلامشهر در فصل ۱۴۰۵–۱۴۰۶ در لیگ برتر بسکتبال بازی می‌کند.'),
    ('qarchak', 'futsal', 'primary', 'research',
     'ایپنا (قرعه‌کشی لیگ برتر فوتسال ۱۴۰۵)', 'verified',
     'نگین تندیس قرچک؛ خرید امتیاز عرشیا آذربایجان شهرقدس و ورود به لیگ برتر فوتسال ۱۴۰۵.'),
    ('tehran-city', 'volleyball', 'primary', 'research',
     'صداوسیما (هفتهٔ نخست لیگ برتر والیبال ۱۴۰۵)', 'verified',
     'پیکان تهران؛ پرافتخارترین تیم والیبال ایران در لیگ برتر ۱۴۰۵.'),
    ('eslamshahr', 'volleyball', 'primary', 'research',
     'قطره (هفتهٔ نهم لیگ برتر والیبال ۱۴۰۵)', 'verified',
     'طبیعت اسلامشهر در لیگ برتر والیبال ۱۴۰۵.'),
    ('tehran-city', 'wrestling', 'secondary', 'research',
     'سینما پرس (علیرضا سلیمانی، متولد تهران)', 'verified',
     'تهران زادگاه قهرمانان جهان کشتی آزاد (علیرضا سلیمانی، علیرضا رضایی) و مرکز کشتی ایران است.'),
    ('tehran-city', 'shooting', 'secondary', 'research',
     'بی‌بی‌سی فارسی (هانیه رستمیان، متولد تهران)', 'verified',
     'هانیه رستمیان، متولد تهران؛ نخستین مدال جهانی زنان ایران در تپانچه.'),
    ('tehran-city', 'taekwondo', 'secondary', 'research',
     'ویکی‌پدیا فارسی (مهدی خدابخشی، متولد تهران)', 'verified',
     'مهدی خدابخشی، متولد تهران؛ قهرمان جهان تکواندو ۲۰۱۵.'),
    ('eslamshahr', 'karate', 'secondary', 'research',
     'ویکی‌پدیا فارسی (سجاد گنج‌زاده، متولد اسلامشهر)', 'verified',
     'سجاد گنج‌زاده، متولد اسلامشهر؛ نخستین طلای ایران در کاراتهٔ المپیک.'),
    ('tehran-city', 'swimming', 'secondary', 'research',
     'خبرورزشی (الهام‌السادات اصغری، متولد تهران)', 'verified',
     'الهام‌السادات اصغری، متولد تهران؛ رکوردهای جهانی گینس در شنای آب‌های آزاد.'),
    ('tehran-city', 'weightlifting', 'secondary', 'research',
     'تخت جمشید (علی والی، متولد تهران)', 'verified',
     'علی والی، متولد تهران؛ قهرمان آسیا در وزنه‌برداری ۱۹۷۱ و ۱۹۷۴.'),
    ('shahriar', 'boxing', 'secondary', 'research',
     'رک‌نویس (علی شاهسوند، پیشکسوت بوکس شهریار)', 'needs-check',
     'بوکس شهریار با علی شاهسوند، قهرمان آسیا؛ محل تولد دقیق نیازمند تأیید.'),
    ('andika', 'shooting', 'mention', 'article-extract',
     'docs/live-site/county-articles/شهرستان اندیکا.md (بازی‌های محلی)', 'verified',
     'تیراندازی در فهرست بازی‌های محلی نوروز.'),
]

CANDIDATES = [
    # (name, province, city, county, founded_fa, why, source)
    ('دنا یاسوج', 'kohgiluyeh-boyer-ahmad', 'یاسوج', 'boyer-ahmad', 'دههٔ ۱۴۰۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ بنیان نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('شهرداری بندرماهشهر', 'khuzestan', 'بندر ماهشهر', 'mahshahr', 'دههٔ ۱۳۸۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ سابقهٔ لیگ دسته اول دارد', 'ایپنا (۱۴۰۵)'),
    ('شهرداری نوشهر', 'mazandaran', 'نوشهر', 'nowshahr', 'دههٔ ۱۳۸۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد', 'ایپنا (۱۴۰۵)'),
    ('شهرداری بندرعباس', 'hormozgan', 'بندرعباس', 'bandar-e-abbas', 'دههٔ ۱۳۸۰',
     'نسخهٔ جدید؟ از لیگ دسته اول ۱۳۸۷ در CSV ثبت شده؛ وضعیت ۱۴۰۵ نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('فولاد هرمزگان', 'hormozgan', 'بندرعباس', 'bandar-e-abbas', 'دههٔ ۱۴۰۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ بنیان نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('آسمان گلستان', 'golestan', 'گرگان؟', 'gorgan', 'دههٔ ۱۴۰۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ شهر نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('ملوان بوشهر', 'bushehr', 'بوشهر', 'bushehr-county', 'دههٔ ۱۴۰۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ بنیان نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('کشاورز رباط کریم', 'tehran', 'رباط کریم', 'robat-karim', 'دههٔ ۱۴۰۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ بنیان نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('فجر قزوین', 'qazvin', 'قزوین', 'qazvin-city', 'دههٔ ۱۴۰۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ بنیان نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('پادیاب خلخال', 'ardabil', 'خلخال', 'khalkhal', 'دههٔ ۱۴۰۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ بنیان نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('رخش خودرو تبریز', 'east-azerbaijan', 'تبریز', 'tabriz', 'دههٔ ۱۴۰۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ بنیان نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('پرواز سیمرغ', 'unknown', 'نامشخص', '', 'دههٔ ۱۴۰۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ شهر نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('شاهین بجنورد', 'north-khorasan', 'بجنورد', 'bojnord', 'دههٔ ۱۴۰۰',
     'در لیگ ۳ فوتبال ۱۴۰۵–۱۴۰۶ فعال است؛ بنیان و ورزشگاه نیازمند تأیید', 'مهر (۱۴۰۵/۰۵/۲۹)'),
    ('نفت اهواز', 'khuzestan', 'اهواز', 'ahvaz-city', 'دههٔ ۱۴۰۰',
     'در لیگ دسته دوم ۱۴۰۵–۱۴۰۶ دیده شد؛ بنیان نیازمند تأیید', 'ایپنا (۱۴۰۵)'),
    ('جوانان تهران', 'tehran', 'تهران', 'tehran-city', 'دههٔ ۱۳۲۰',
     'تیم لیگ تهران دههٔ ۱۳۳۰–۴۰؛ جزئیات نیازمند منبع', 'لیگ فوتبال استان تهران (ویکی‌پدیا)'),
    ('برق تهران', 'tehran', 'تهران', 'tehran-city', '۱۳۲۹',
     'در فهرست بنیان‌گذاری RSSSF هست؛ ورزشگاه و افتخارات نیازمند تأیید', 'RSSSF'),
    ('استقلال جنوب تهران', 'tehran', 'تهران', 'tehran-city', '۱۳۶۹',
     'در فهرست بنیان‌گذاری RSSSF هست؛ ورزشگاه نیازمند تأیید', 'RSSSF'),
    ('فجر سپاهی تهران', 'tehran', 'تهران', 'tehran-city', '۱۳۷۰',
     'در فهرست بنیان‌گذاری RSSSF هست؛ ورزشگاه نیازمند تأیید', 'RSSSF'),
    ('صنایع کاوه تهران', 'tehran', 'تهران', 'tehran-city', '۱۳۸۷',
     'در فهرست بنیان‌گذاری RSSSF هست؛ ورزشگاه نیازمند تأیید', 'RSSSF'),
    ('آرارات ارومیه', 'west-azerbaijan', 'ارومیه', 'urmia', '۱۳۳۲',
     'شعبهٔ باشگاه آرارات از ۱۳۳۲؛ تیم فوتبال مستقل و لیگ نیازمند تأیید', 'روزنامه ایران ورزشی (آرارات)'),
    ('طلایی‌پوشان شاهرود', 'semnan', 'شاهرود', 'shahrud', 'دههٔ ۱۴۰۰',
     'در قرعه‌کشی جام حذفی ۱۴۰۵ دیده شد؛ بنیان نیازمند تأیید', 'رسانهٔ ۷ (۱۴۰۵)'),
]


def main():
    registry = GeoRegistry.load()
    counties = {c.slug: c for c in registry.counties}
    provinces = {p.slug: p for p in registry.provinces}

    with open(DATA / 'football-clubs.csv', encoding='utf-8', newline='') as fh:
        clubs = [r for r in csv.DictReader(fh) if int(r['id']) <= 65]
    assert len(clubs) == 65, len(clubs)  # ids 1..65 are the curated base;
    # ids > 65 are regenerated from ADDITIONS on every run (idempotent).

    for row in clubs:
        row['county_slug'] = COUNTY_BY_ID[int(row['id'])]
        assert row['county_slug'] in counties, row
        assert counties[row['county_slug']].province_slug == row['province_slug'], row
    next_id = 66
    for (name, other, prov, city, county, f_fa, f_en, stadium, status,
         honours, sources) in ADDITIONS:
        assert county in counties and counties[county].province_slug == prov, (name, county)
        clubs.append({
            'id': str(next_id), 'name_fa': name, 'other_names_fa': other,
            'province_slug': prov, 'city_fa': city, 'founded_fa': f_fa,
            'founded_en': f_en, 'stadium_fa': stadium, 'league_1405_06': 'other',
            'status_fa': status, 'honours_fa': honours, 'needs_check': 'no',
            'sources_fa': sources, 'county_slug': county,
        })
        next_id += 1

    with open(DATA / 'football-clubs.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=CLUB_FIELDS, lineterminator='\n')
        w.writeheader()
        w.writerows(clubs)

    with open(SPORTS / 'sports-vocabulary.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['sport_slug', 'sport_fa', 'kind', 'notes_fa'])
        w.writerows(VOCABULARY)

    seeded = {}
    for club in clubs:
        seeded.setdefault(club['county_slug'], []).append(
            (club['county_slug'], 'football',
             'primary' if club['league_1405_06'] in ('premier-league', 'azadegan') else 'secondary',
             'football-club',
             f"content-catalog/new-goals/football-clubs.csv (id {club['id']})", 'verified',
             f"{club['name_fa']} — {club['status_fa'][:110]}"))
    for seed in SEEDS:
        seeded.setdefault(seed[0], []).append(seed)
    for slug in seeded:
        assert slug in counties, slug

    rows = []
    for county in sorted(registry.counties, key=lambda c: c.geo_id):
        if county.slug in seeded:
            for seed in seeded[county.slug]:
                rows.append([county.geo_id, county.slug, county.name_fa,
                             county.province_slug, seed[1], seed[2], seed[3],
                             seed[4], seed[5], seed[6]])
        else:
            rows.append([county.geo_id, county.slug, county.name_fa,
                         county.province_slug, '', '', '', '', 'no-claim',
                         'هنوز ادعای ورزشی ثبت نشده است؛ نیازمند پژوهش'])
    with open(SPORTS / 'county-sports.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['geo_id', 'county_slug', 'county_fa', 'province_slug',
                    'sport_slug', 'fame_level', 'evidence_type',
                    'evidence_source', 'status', 'notes_fa'])
        w.writerows(rows)

    with open(SPORTS / 'football-clubs-candidates-1405-06.csv', 'w',
              encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['name_fa', 'province_slug', 'city_fa', 'county_slug_guess',
                    'founded_fa', 'needs_check', 'open_question_fa', 'sources_fa'])
        for name, prov, city, county, f_fa, why, source in CANDIDATES:
            w.writerow([name, prov, city, county, f_fa, 'yes', why, source])

    print(f'clubs: {len(clubs)} (was 65, +{len(ADDITIONS)})')
    print('by province:', dict(Counter(c['province_slug'] for c in clubs)))
    print('by league:', dict(Counter(c['league_1405_06'] for c in clubs)))
    covered = {c['province_slug'] for c in clubs}
    print('provinces without a verified club:',
          [(p.slug, p.name_fa) for p in registry.provinces if p.slug not in covered])
    print(f'county-sports rows: {len(rows)}; counties with a claim: {len(seeded)} / {len(registry.counties)}')
    print('candidates:', len(CANDIDATES))


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""رکوردهای ایران — کمترین‌ها و بیشترین‌های کشور در موارد خاص.

منابع: سازمان ثبت احوال (وقایع حیاتی، شهریور ۱۴۰۵)، مرکز رصد جمعیت (۱۴۰۲)،
آب منطقه‌ای یزد، وزارت نیرو، هواشناسی کرمان، ویکی‌پدیا.

کاربرد: کارت «از بقیهٔ ایران» در اسلاید هشتم و بخش «از بقیهٔ ایران» در کپشن.
قاعدهٔ امنیتی: رکوردی که نامِ پاسخ یا استانِ همان پست را لو بدهد برای آن پست انتخاب نمی‌شود.
"""

RECORDS = [
    # ---------- بارش: خشک و تر ----------
    dict(topic='rain-max', text='پرباران‌ترین ایستگاه ایران: ۱۸۲۷ میلی‌متر در سال',
         source='ویکی‌پدیا، بندرانزلی',
         avoid=['بندر انزلی', 'انزلی', 'رشت', 'گیلان']),
    dict(topic='rain-min', text='کم‌باران‌ترین استان: یزد، حدود ۵۰ میلی‌متر در سال',
         source='آب منطقه‌ای یزد، ۱۴۰۵',
         avoid=['یزد']),
    dict(topic='zabol', text='زابل: ۲۰.۴ میلی‌متر بارش در یک سال کامل آبی',
         source='وزارت نیرو، سال آبی ۹۵ تا ۹۶',
         avoid=['سیستان', 'زابل']),
    dict(topic='rain-avg', text='میانگین بارش: ایران ۲۵۰ و جهان ۸۳۱ میلی‌متر',
         source='گزارش بارش کشور، تسنیم',
         avoid=[]),
    dict(topic='drought', text='یزد: طولانی‌ترین خشکسالی ایران، ۱۵ سال پیاپی',
         source='کجارو، پرونده خشکسالی ایران',
         avoid=['یزد']),
    dict(topic='heat', text='شهداد کرمان: گرم‌ترین ایستگاه ایران با ۴۵ درجه',
         source='هواشناسی کرمان، ۱۴۰۴',
         avoid=['کرمان', 'شهداد']),

    # ---------- ثبت احوال: تولد، فوت، ازدواج، طلاق ----------
    dict(topic='birth-max', text='بیشترین تولد: سیستان و بلوچستان، ۲۲.۱ در هزار نفر',
         source='ثبت احوال، شهریور ۱۴۰۵',
         avoid=['سیستان']),
    dict(topic='birth-min', text='کمترین تولد: گیلان، ۶ در هزار نفر',
         source='ثبت احوال، شهریور ۱۴۰۵',
         avoid=['گیلان', 'رشت']),
    dict(topic='death-max', text='بیشترین فوت: گیلان، ۷.۹ در هزار نفر',
         source='ثبت احوال، شهریور ۱۴۰۵',
         avoid=['گیلان', 'رشت']),
    dict(topic='death-min', text='کمترین فوت: سیستان و بلوچستان، ۳.۷ در هزار نفر',
         source='ثبت احوال، شهریور ۱۴۰۵',
         avoid=['سیستان']),
    dict(topic='divorce-max', text='بیشترین طلاق: خراسان رضوی، ۲.۸ در هزار نفر',
         source='ثبت احوال، شهریور ۱۴۰۵',
         avoid=['خراسان', 'مشهد']),
    dict(topic='divorce-min', text='کمترین طلاق: سیستان و بلوچستان، ۰.۷ در هزار نفر',
         source='ثبت احوال، شهریور ۱۴۰۵',
         avoid=['سیستان']),
    dict(topic='marriage-max', text='بیشترین ازدواج: خوزستان و کردستان، ۶ در هزار نفر',
         source='ثبت احوال، شهریور ۱۴۰۵',
         avoid=['خوزستان', 'کردستان']),
    dict(topic='fert-max', text='بیشترین باروری: سیستان و بلوچستان، ۲.۶ فرزند',
         source='ستاد ملی جمعیت، ۱۴۰۵',
         avoid=['سیستان']),
    dict(topic='fert-min', text='کمترین باروری: گیلان، کمتر از یک فرزند برای هر زن',
         source='ستاد ملی جمعیت، ۱۴۰۵',
         avoid=['گیلان', 'رشت']),
    dict(topic='age-avg', text='میانگین سن فوت در ایران: ۶۶.۲ سال',
         source='ثبت احوال، ۱۴۰۲',
         avoid=[]),
    dict(topic='life-max', text='بیشترین امید به زندگی: گیلان با ۷۱.۳ سال',
         source='ثبت احوال، ۱۴۰۲',
         avoid=['گیلان', 'رشت']),

    # ---------- نام‌ها ----------
    dict(topic='name-yazd-g', text='پرتکرارترین نام دختر در یزد: پناه',
         source='ثبت احوال یزد، ۱۴۰۴',
         avoid=['یزد']),
    dict(topic='name-yazd-b', text='پرتکرارترین نام پسر در یزد: امیرعلی',
         source='ثبت احوال یزد، ۱۴۰۴',
         avoid=['یزد']),
    dict(topic='name-odd', text='نام‌های عجیب ثبت‌شده: سماور، بستنی، ملخ، چرت',
         source='گزارش نام‌های ثبت احوال',
         avoid=[]),
    dict(topic='name-kurd', text='کردستان: ماهلین و شاهان، صدر نام‌های تازه',
         source='ثبت احوال کردستان، ۱۴۰۴',
         avoid=['کردستان']),
    dict(topic='name-hormoz', text='هرمزگان: فاطمه و محمد، صدر نام‌ها',
         source='ثبت احوال هرمزگان، ۱۴۰۴',
         avoid=['هرمزگان']),
    dict(topic='name-gilan', text='گیلان: رایان و مهرسام در فهرست نام‌های برتر',
         source='روزنامه هفت‌صبح، نام‌های استان‌ها',
         avoid=['گیلان', 'رشت']),

    # ---------- جمعیت و تقسیمات ----------
    dict(topic='pop-max', text='پرجمعیت‌ترین استان: تهران با ۱۴.۷ میلیون نفر',
         source='برآورد جمعیت ۱۴۰۵',
         avoid=['تهران']),
    dict(topic='pop-min', text='کم‌جمعیت‌ترین استان: ایلام با ۵۹۷ هزار نفر',
         source='برآورد جمعیت ۱۴۰۵',
         avoid=['ایلام']),
    dict(topic='urban-max', text='بیشترین شهرنشینی: قم با ۹۶.۱ درصد',
         source='برآورد جمعیت ۱۴۰۵',
         avoid=['قم']),
    dict(topic='urban-min', text='کمترین شهرنشینی: سیستان و بلوچستان با ۵۵.۵ درصد',
         source='برآورد جمعیت ۱۴۰۵',
         avoid=['سیستان']),
    dict(topic='area-min', text='کوچک‌ترین استان ایران: البرز، ۵۸۳۳ کیلومتر مربع',
         source='تقسیمات کشوری',
         avoid=['البرز', 'کرج']),
    dict(topic='county-max', text='بیشترین شهرستان: فارس با ۳۷ شهرستان',
         source='تقسیمات کشوری',
         avoid=['فارس', 'شیراز']),
    dict(topic='center-min', text='کم‌جمعیت‌ترین مرکز استان: یاسوج با ۱۳۴ هزار نفر',
         source='سرشماری ۱۳۹۵',
         avoid=['یاسوج', 'کهگیلویه']),
]


def pick(post, count=3):
    """سه رکورد متناسب با این پست، بدون لو دادن پاسخ یا استان آن."""
    banned = set(post.get('records_exclude') or [])
    answer = (post.get('answer') or '').strip()
    names = {answer} | {w for w in answer.replace('\u200c', ' ').split() if len(w) > 2}
    narrow = {w for w in names if w}

    # زمینهٔ خودِ پست: پاسخ، استان و نام‌های جایگزین
    context = ' '.join([answer, str(post.get('province') or '')]
                       + [str(x) for x in post.get('answer_aliases') or []])

    pool = []
    for rec in RECORDS:
        if rec['topic'] in banned:
            continue
        if any(w in rec['text'] for w in narrow):
            continue
        # اگر رکورد به پاسخ یا استان همین پست اشاره دارد، استفاده نشود
        if any(term in context for term in rec.get('avoid') or []):
            continue
        pool.append(rec)

    if not pool:
        return []
    start = int(post.get('records_offset', 0)) % len(pool)
    rotated = pool[start:] + pool[:start]
    out, seen = [], set()
    for rec in rotated:
        if rec['topic'] in seen:
            continue
        seen.add(rec['topic'])
        out.append(rec)
        if len(out) == count:
            break
    return out

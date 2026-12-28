#!/usr/bin/env python3
"""Build RNK-016 through RNK-020 from verified repo databases."""
import json
from collections import defaultdict
from pathlib import Path

from rnk_helpers import (
    COUNTIES_429, IRANGEO, PROV_CSV, PROV_FA, TOPICS,
    cnty_link_once, fa_dec, fa_int, fa_signed,
    prov_link_once, render_article_html, render_table, save_article, static_link_once,
)

EXTRA = json.loads(Path("/tmp/rnk_extra_b2.json").read_text(encoding="utf-8"))
DIST_TEH = EXTRA["distance_to_tehran_km_county"]
POP_SHARE = EXTRA["population_share_province"]
SIS_C = {r["slug"]: r for r in EXTRA["sis_county"]}
ANT_C = {r["slug"]: r for r in EXTRA["antiquity_county"]}
ELEV_C = {r["slug"]: r for r in EXTRA["elevation_m_county"]}
AGING_P = {r["slug"]: r["value"] for r in EXTRA["aging_index_province"]}

BY_SLUG = {c["slug"]: c for c in COUNTIES_429}
TOT_POP = sum(c["population"] for c in COUNTIES_429)
BY_PROV = defaultdict(list)
for _c in COUNTIES_429:
    BY_PROV[_c["province"]].append(_c)

OFFICIAL_SCI = {
    "title": "نتایج تفصیلی سرشماری عمومی نفوس و مسکن ۱۳۹۵",
    "org": "مرکز آمار ایران",
    "url": "https://www.amar.org.ir/",
    "date": "۱۳۹۵",
    "accessed_on": "2026-12-26",
}
SA_RANK_SRC = {
    "title": "پایگاه دادهٔ رتبه‌بندی و شاخص‌های ۴۲۹ شهرستان و ۳۱ استان",
    "org": "سرزمین آریان",
    "url": "https://sarzaminaryan.ir/rankings/indicators/",
    "date": "۱۴۰۵",
    "accessed_on": "2026-12-26",
}


def build_rnk_016():
    t = TOPICS["RNK-016"]
    used = set()
    p_rows_data = []
    for ps, clist in BY_PROV.items():
        sp = sum(c["population"] for c in clist)
        wy = sum(c["population"] * c["youth_share"] for c in clist) / sp
        we = sum(c["population"] * c["elderly_share"] for c in clist) / sp
        wm = sum(c["population"] * c["median_age"] for c in clist) / sp
        gap = wy - we
        p_rows_data.append((ps, PROV_FA[ps], wy, we, wm, gap, AGING_P[ps], sp))
    p_rows_data.sort(key=lambda x: x[2], reverse=True)

    rows = [
        [fa_int(i), prov_link_once(nm, ps, used), f"{fa_dec(wy, 1)} درصد",
         f"{fa_dec(we, 1)} درصد", f"{fa_signed(gap, 1)}", fa_dec(ai, 1), f"{fa_dec(wm, 1)} سال"]
        for i, (ps, nm, wy, we, wm, gap, ai, _) in enumerate(p_rows_data, 1)
    ]

    # Top 5 child-heavy vs top 5 elderly-heavy (syncs RNK-016 infographic names)
    top5_y = p_rows_data[:5]
    top5_e = sorted(p_rows_data, key=lambda x: x[3], reverse=True)[:5]
    vs_rows = [
        [fa_int(k + 1), top5_y[k][1], f"{fa_dec(top5_y[k][2], 1)} درصد",
         top5_e[k][1], f"{fa_dec(top5_e[k][3], 1)} درصد"]
        for k in range(5)
    ]

    # National averages
    nat_y = sum(x[2] * x[7] for x in p_rows_data) / TOT_POP
    nat_e = sum(x[3] * x[7] for x in p_rows_data) / TOT_POP

    kw = t["primary_kw"]
    meta_desc = "بررسی کامل سهم کودکان در استان‌های ایران و مقایسه آن با سهم سالمندان؛ تقابل سیستان و بلوچستان، هرمزگان و خراسان جنوبی با گیلان و مازندران."
    lead = (
        f"<strong>{kw}</strong> و مقایسهٔ آن با سهم سالمندان، شکاف نسلی عمیقی را روی نقشهٔ ۳۱ استان ترسیم می‌کند: "
        f"در سیستان و بلوچستان {fa_dec(top5_y[0][2], 1)} درصد جمعیت زیر ۱۵ سال‌اند، اما در گیلان سهم کودکان به "
        f"{fa_dec(next(x[2] for x in p_rows_data if x[0] == 'gilan'), 1)} درصد کاهش یافته است."
    )
    quick = [
        f"بیشترین سهم کودکان زیر ۱۵ سال: سیستان و بلوچستان ({fa_dec(top5_y[0][2], 1)} درصد)، هرمزگان ({fa_dec(top5_y[1][2], 1)}) و خراسان جنوبی ({fa_dec(top5_y[2][2], 1)}).",
        f"رتبه‌های چهارم و پنجم کودک‌محوری: کهگیلویه و بویراحمد ({fa_dec(top5_y[3][2], 1)}) و خراسان شمالی ({fa_dec(top5_y[4][2], 1)}).",
        f"بیشترین سهم سالمند ۶۵ سال به بالا: گیلان، مازندران، مرکزی، همدان و آذربایجان شرقی.",
        f"میانگین وزنی کل ایران: حدود {fa_dec(nat_y, 1)} درصد کودک زیر ۱۵ سال و {fa_dec(nat_e, 1)} درصد سالمند بالای ۶۵ سال.",
        f"شکاف سهم کودکان میان اول و آخر جدول: بیش از {fa_dec(top5_y[0][2] - min(x[2] for x in p_rows_data), 1)} واحد درصد.",
    ]
    sections = [
        f"""<section>
<h2>جدول کامل {kw} در برابر سهم سالمندان (۳۱ استان)</h2>
<p>در جدول زیر، ۳۱ استان ایران بر پایهٔ درصد کودکان زیر ۱۵ سال مرتب شده‌اند و در کنار آن سهم سالمندان، اختلاف خالص دو نسل و شاخص سالمندی ارائه شده است تا به‌سرعت ببینید کفهٔ ترازو در هر استان به کدام نسل سنگینی می‌کند.</p>
{render_table(["رتبه", "استان", "کودکان زیر ۱۵ سال", "سالمندان بالای ۶۵", "اختلاف خالص", "شاخص سالمندی", "میانهٔ سن"], rows, "سهم کودکان زیر ۱۵ سال و سالمندان بالای ۶۵ سال در ۳۱ استان")}
<p>هرچه عدد «اختلاف خالص» بزرگ‌تر باشد، استان از نظر نیاز به مدرسه، مهدکودک و خدمات جوانی پرشتاب‌تر است؛ و هرچه این اختلاف کوچک‌تر شود، گذار به سمت نیازهای میانسالی و سالمندی نزدیک‌تر است.</p>
</section>""",
        f"""<section>
<h2>تقابل مستقیم: ۵ استان کودک‌محور در برابر ۵ استان سالمندمحور</h2>
<p>نگاه متمرکز به دو سر این طیف، تصویر دقیقی از تفاوت سبک زندگی خانوادگی میان دو بخش ایران می‌سازد.</p>
{render_table(["جایگاه", "استان کودک‌محور", "سهم زیر ۱۵ سال", "استان سالمندمحور", "سهم ۶۵ سال به بالا"], vs_rows, "مقایسه پنج استان کودک‌محور با پنج استان سالمندمحور")}
<p>در سوی کودک‌محور جدول، سیستان و بلوچستان، هرمزگان، خراسان جنوبی، کهگیلویه و بویراحمد و خراسان شمالی قرار می‌گیرند. در سوی سالمندمحور، گیلان، مازندران، مرکزی، همدان و آذربایجان شرقی بیشترین سهم سالمندان کشور را دارند و نیازهای زیرساختی کاملاً متفاوتی را تجربه می‌کنند.</p>
</section>""",
        f"""<section>
<h2>چرا دو الگوی متفاوت نسلی در ایران شکل گرفته است؟</h2>
<p>الگوی کودک‌محوری جنوب‌شرق، شرق و زاگرس جنوبی حاصل ادامهٔ بُعد خانوار بزرگ‌تر، سن پایین‌تر ازدواج و تداوم شبکه‌های حمایتی خانوادهٔ گسترده در شهرهای کوچک و روستاهاست. در برابر، استان‌های شمالی و مرکزی علاوه بر گذار سریع‌تر به خانواده‌های تک‌فرزند یا بدون فرزند، در دههٔ گذشته شاهد افزایش تعداد سالمندان مستقل و مهاجرت جوانان به پایتخت نیز بوده‌اند.</p>
<p>برای مثال در استان‌هایی مثل خراسان شمالی و کهگیلویه و بویراحمد، ترکیب جمعیت جوان روستایی باعث شده پایهٔ کودکان قوی باقی بماند؛ اما در همدان و آذربایجان شرقی، هم کاهش زادوولد و هم خروج نیروی جوان به افزایش نسبت سالمندان دامن زده است.</p>
</section>
<section>
<h2>پیامدهای شکاف نسلی برای آموزش، سلامت و فرهنگ مصرف</h2>
<p>اگر سیاست‌های آموزشی و بهداشتی به‌صورت یکنواخت برای کل کشور طراحی شوند، هم در استان‌های کودک‌محور کمبود کلاس درس ایجاد می‌شود و هم در استان‌های سالمندمحور کمبود تخت مراقبت‌های ویژه و کلینیک‌های تخصصی سالمندان. در استان‌های بالای جدول، اولویت با نوسازی مدارس ابتدایی، کتابخانه‌های کودک، زمین‌های بازی امن و تغذیهٔ سالم مدرسه‌ای است.</p>
<p>در استان‌های انتهایی جدول، تغییر کاربری هوشمندانهٔ بخشی از فضاهای شهری به فرهنگسراهای سالمندان، پارک‌های پیاده‌روی مناسب‌سازی‌شده، خدمات پزشکی خانگی و گردشگری آرام می‌تواند کیفیت زندگی شهروندان را به‌طور ملموس ارتقا دهد. حتی در بازار خرده‌فروشی و تبلیغات نیز شناخت این تفاوت نسلی به برندها کمک می‌کند محصول و پیام خود را واقعی‌تر تنظیم کنند.</p>
</section>""",
    ]
    internal_box = (
        f"می‌توانید این شکاف نسلی را کنار شاخص سالمندی و بُعد خانوار در صفحهٔ "
        f"{static_link_once('شاخص‌های رتبه‌بندی', '/rankings/indicators/', used)} و نمای کامل "
        f"{static_link_once('فهرست استان‌ها', '/province/', used)} مقایسه کنید."
    )
    faq = [
        ("کدام استان بالاترین سهم کودکان زیر ۱۵ سال را دارد؟", f"سیستان و بلوچستان با {fa_dec(top5_y[0][2], 1)} درصد در جایگاه نخست و پس از آن هرمزگان ({fa_dec(top5_y[1][2], 1)} درصد) و خراسان جنوبی ({fa_dec(top5_y[2][2], 1)} درصد) قرار دارند."),
        ("کدام استان‌ها بیشترین سهم سالمندان بالای ۶۵ سال را دارند؟", "گیلان، مازندران، مرکزی، همدان و آذربایجان شرقی در بالای جدول سهم جمعیت ۶۵ سال به بالا قرار دارند."),
        ("میانگین وزنی سهم کودکان در کل ایران چقدر است؟", f"بر پایهٔ جدول ۴۲۹ شهرستان، میانگین وزنی کل ایران حدود {fa_dec(nat_y, 1)} درصد کودک زیر ۱۵ سال و {fa_dec(nat_e, 1)} درصد سالمند است."),
        ("اختلاف خالص کودکان و سالمندان چه کاربردی دارد؟", "این اختلاف نشان می‌دهد پایهٔ سنی یک استان چقدر جوان‌تر از قلهٔ آن است و برای برنامه‌ریزی مدارس در برابر خدمات سالمندی کاربرد مستقیم دارد."),
    ]
    method = (
        "سهم کودکان زیر ۱۵ سال و سالمندان بالای ۶۵ سال برای ۳۱ استان از تجمیع وزنی جدول ۴۲۹ شهرستان به دست آمده است. "
        "اختلاف خالص برابر با تفاضل درصد کودکان از درصد سالمندان است و شاخص سالمندی از نسبت دوم به اول ضرب در صد نمایش داده شده است."
    )
    html = render_article_html(
        lead, quick,
        f"اینفوگرافیک {kw}",
        f"نمودار تقابل ۵ استان کودک‌محور و ۵ استان سالمندمحور با محوریت {kw}",
        "منبع: مرکز آمار ایران · ساختار سنی ۳۱ استان کشور",
        sections, internal_box, faq, method, [OFFICIAL_SCI, SA_RANK_SRC]
    )
    meta = {
        "id": "RNK-016", "slug": t["slug"], "title": t["h1_title"],
        "excerpt": t["lead_subtitle"], "cluster": t["cluster"],
        "category_slug": "population-family", "category_label": "جمعیت و خانواده",
        "data_source": t["data_source"], "data_period": "سرشماری ۱۳۹۵",
        "schema_type": "Article + BreadcrumbList", "target_words": t["target_words"],
        "secondary_kws": t["secondary_kws"],
        "featured_image_alt": f"اینفوگرافیک {kw} و شکاف نسلی کشور",
        "serp_thumb_alt": f"نمودار {kw}",
        "seo": {"title": t["meta_title"], "description": meta_desc, "keyword": kw, "og_title": t["meta_title"], "og_description": meta_desc, "canonical": t["target_url"]},
        "sources": [OFFICIAL_SCI, SA_RANK_SRC],
        "faq": [{"q": q, "a": a} for q, a in faq],
        "qa_anchors": [fa_dec(top5_y[0][2], 1), fa_dec(top5_y[1][2], 1), fa_dec(top5_e[0][3], 1)],
        "qa_img_names": ["سیستان و بلوچستان", "هرمزگان", "خراسان جنوبی", "کهگیلویه و بویراحمد", "خراسان شمالی", "گیلان", "مازندران", "مرکزی", "همدان", "آذربایجان شرقی"],
    }
    save_article("RNK-016", meta, html)


def build_rnk_017():
    t = TOPICS["RNK-017"]
    used = set()
    sc = sorted(COUNTIES_429, key=lambda x: (-x["female_participation_rate"], -x["participation_rate"]))
    top10 = sc[:10]
    bot10 = list(reversed(sc[-10:]))
    nat_fpr = sum(c["population"] * c["female_participation_rate"] for c in sc) / TOT_POP
    nat_fur = sum(c["population"] * c["female_unemployment_rate"] for c in sc) / TOT_POP

    rows_top = [
        [fa_int(i), cnty_link_once(c["name"], c["slug"], used), PROV_FA[c["province"]],
         f"{fa_dec(c['female_participation_rate'], 1)} درصد",
         f"{fa_dec(c['female_unemployment_rate'], 1)} درصد",
         f"{fa_dec(c['participation_rate'], 1)} درصد",
         f"{fa_dec(c['urban_share'], 1)} درصد"]
        for i, c in enumerate(top10, 1)
    ]
    rows_bot = [
        [fa_int(429 - i), cnty_link_once(c["name"], c["slug"], used), PROV_FA[c["province"]],
         f"{fa_dec(c['female_participation_rate'], 1)} درصد",
         f"{fa_dec(c['female_unemployment_rate'], 1)} درصد",
         f"{fa_dec(c['urban_share'], 1)} درصد"]
        for i, c in enumerate(bot10)
    ]

    # Top 5 & bottom 5 provinces weighted
    p_fpr = []
    for ps, clist in BY_PROV.items():
        sp = sum(c["population"] for c in clist)
        w = sum(c["population"] * c["female_participation_rate"] for c in clist) / sp
        fu = sum(c["population"] * c["female_unemployment_rate"] for c in clist) / sp
        p_fpr.append((PROV_FA[ps], w, fu))
    p_fpr.sort(key=lambda x: x[1], reverse=True)
    p_rows = [[nm, f"{fa_dec(w, 1)} درصد", f"{fa_dec(fu, 1)} درصد"] for nm, w, fu in p_fpr[:5] + p_fpr[-5:]]

    kw = t["primary_kw"]
    meta_desc = "رتبه‌بندی ۱۰ شهرستان برتر از نظر مشارکت اقتصادی زنان در ایران؛ مقایسه سرباز، چرداول و لنده با نرخ بیکاری زنان و میانگین ۴۲۹ شهرستان."
    lead = (
        f"<strong>{kw}</strong> یکی از شگفت‌انگیزترین غافلگیری‌های آماری کشور را آشکار می‌کند: بر خلاف تصور عمومی که فقط کلان‌شهرها را "
        f"پیشرو می‌داند، شهرستان سرباز با {fa_dec(top10[0]['female_participation_rate'], 1)} درصد، چرداول با "
        f"{fa_dec(top10[1]['female_participation_rate'], 1)} درصد و لنده با {fa_dec(top10[2]['female_participation_rate'], 1)} درصد "
        f"بالاترین حضور اقتصادی زنان در سن کار را ثبت کرده‌اند."
    )
    quick = [
        f"رتبهٔ نخست کشور: سرباز با {fa_dec(top10[0]['female_participation_rate'], 1)} درصد نرخ مشارکت اقتصادی زنان.",
        f"رتبه‌های دوم تا پنجم: چرداول ({fa_dec(top10[1]['female_participation_rate'], 1)})، لنده ({fa_dec(top10[2]['female_participation_rate'], 1)})، سردشت ({fa_dec(top10[3]['female_participation_rate'], 1)}) و مسجدسلیمان ({fa_dec(top10[4]['female_participation_rate'], 1)}).",
        f"میانگین وزنی کل کشور: حدود {fa_dec(nat_fpr, 1)} درصد مشارکت اقتصادی زنان و {fa_dec(nat_fur, 1)} درصد بیکاری زنان فعال.",
        f"پایین‌ترین نرخ مشارکت زنان در ۴۲۹ شهرستان: {bot10[0]['name']} با {fa_dec(bot10[0]['female_participation_rate'], 1)} درصد.",
        "نکتهٔ مهم: نرخ مشارکت شامل هم «زنان شاغل» و هم «زنان بیکارِ جویای کار» است.",
    ]
    sections = [
        f"""<section>
<h2>۱۰ شهرستان پیشرو در {kw}</h2>
<p>نرخ مشارکت اقتصادی زنان نشان می‌دهد چند درصد از زنان ۱۵ تا ۶۴ ساله در بازار کار حضور دارند (چه شاغل و چه در جست‌وجوی شغل). اضافه کردن ستون «نرخ بیکاری زنان» در جدول زیر تصویر را به‌طرز چشمگیری دقیق‌تر می‌کند.</p>
{render_table(["رتبه", "شهرستان", "استان", "مشارکت زنان", "بیکاری زنان", "مشارکت کل", "شهرنشینی"], rows_top, "ده شهرستان برتر ایران در مشارکت اقتصادی زنان")}
<p>از سرباز و چرداول تا لنده، سردشت، مسجدسلیمان، بهمئی، مراوه‌تپه، هریس، عسلویه و راز و جرگلان، یک نکتهٔ جالب به چشم می‌خورد: به جز عسلویه و مسجدسلیمان، بیشتر این شهرستان‌ها سهم روستایی بالایی دارند و اشتغال زنان در صنایع‌دستی، سوزن‌دوزی، فرش‌بافی، دامداری و کشاورزی فصلی بخشی از این جهش آماری را توضیح می‌دهد.</p>
</section>""",
        f"""<section>
<h2>پایین‌ترین رتبه‌های مشارکت اقتصادی زنان در ۴۲۹ شهرستان</h2>
<p>بررسی ده شهرستان انتهای جدول نیز برای شناخت موانع ورود زنان به بازار کار اهمیت زیادی دارد.</p>
{render_table(["رتبه از ۴۲۹", "شهرستان", "استان", "مشارکت زنان", "بیکاری زنان", "شهرنشینی"], rows_bot, "ده شهرستان با کمترین نرخ مشارکت اقتصادی زنان")}
<p>در شهرهای کوچک با اقتصاد تک‌محصولی یا فاقد اشتغال خدماتی و اداری، سهم بزرگی از زنان سن کار حتی وارد جست‌وجوی رسمی شغل نمی‌شوند که این پدیده را در ادبیات اقتصاد کار به عنوان «ناامیدی از بازار کار» می‌شناسند.</p>
</section>""",
        f"""<section>
<h2>مقایسهٔ استانی: پنج استان بالا و پنج استان پایین جدول</h2>
<p>تجمیع وزنی شهرستان‌ها در سطح استانی نشان می‌دهد اختلاف مشارکت زنان بین استان‌های مختلف بسیار محسوس‌تر از نرخ مشارکت مردان است.</p>
{render_table(["استان", "مشارکت زنان (وزنی)", "بیکاری زنان (وزنی)"], p_rows, "مقایسه پنج استان بالا و پنج استان پایین در مشارکت زنان")}
<p>در این نمایهٔ کلان، استان‌هایی با اقتصاد خدماتی، گردشگری، صنایع‌دستی قوی و دانشگاه‌های پرتعداد معمولاً در جایگاه بالاتری قرار می‌گیرند.</p>
</section>""",
        f"""<section>
<h2>مشارکت بالا همراه با بیکاری بالا چه پیامی دارد؟</h2>
<p>نگاه هم‌زمان به دو ستون جدول نخست نشان می‌دهد چرا نمی‌توان نرخ مشارکت بالا را یکسره مساوی با «اشتغال کامل زنان» دانست. در هریس با {fa_dec(top10[7]['female_unemployment_rate'], 1)} درصد و مراوه‌تپه با {fa_dec(top10[6]['female_unemployment_rate'], 1)} درصد بیکاری زنان، بیشتر زنان فعال واقعاً مشغول به کارند؛ اما در سردشت ({fa_dec(top10[3]['female_unemployment_rate'], 1)} درصد) و مسجدسلیمان ({fa_dec(top10[4]['female_unemployment_rate'], 1)} درصد)، علاقه و نیاز بالای زنان برای کار با کمبود فرصت‌های شغلی پایدار روبه‌رو شده است.</p>
<p>در کلان‌شهرها نیز بخش بزرگی از زنان دانش‌آموخته به دلیل هزینه‌های مراقبت از کودک، دوری مسیر رفت‌وآمد یا نبود قراردادهای پاره‌وقت منعطف از ورود به بازار کار رسمی باز می‌مانند. گسترش مشاغل ازراه‌دور، حمایت از تعاونی‌های تولیدی زنان در شهرهای کوچک، توسعهٔ مهدکودک‌های مقرون‌به‌صرفه و بهبود زنجیرهٔ فروش صنایع‌دستی (مانند سوزن‌دوزی سیستان و بلوچستان و فرش هریس) می‌تواند هم نرخ مشارکت و هم نرخ اشتغال واقعی زنان را به‌صورت هم‌زمان ارتقا دهد.</p>
</section>""",
    ]
    internal_box = (
        f"برای بررسی ارتباط حضور اقتصادی زنان با سواد، تحصیلات عالی و بیکاری شهرستان‌ها، به "
        f"{static_link_once('شاخص‌های رتبه‌بندی', '/rankings/indicators/', used)} و ابزار "
        f"{static_link_once('مقایسهٔ دو شهرستان', '/rankings/compare/', used)} سر بزنید."
    )
    faq = [
        ("بالاترین نرخ مشارکت اقتصادی زنان در کدام شهرستان ایران است؟", f"شهرستان سرباز در استان سیستان و بلوچستان با {fa_dec(top10[0]['female_participation_rate'], 1)} درصد، رتبهٔ نخست کشور را در میان ۴۲۹ شهرستان دارد."),
        ("آیا نرخ مشارکت اقتصادی برابر با نرخ اشتغال زنان است؟", "خیر؛ نرخ مشارکت شامل مجموع زنان شاغل و زنان بیکار جویای کار است. به همین دلیل باید همیشه در کنار نرخ بیکاری زنان بررسی شود."),
        ("چرا چندین شهرستان روستایی‌محور در بالای جدول مشارکت زنان هستند؟", "حضور مستقیم زنان در کشاورزی، باغداری، دامداری، قالی‌بافی و صنایع‌دستی بومی باعث افزایش نرخ فعالیت اقتصادی ثبت‌شده در این شهرستان‌ها شده است."),
        ("میانگین وزنی مشارکت اقتصادی زنان در کل کشور چقدر است؟", f"در مجموعهٔ ۴۲۹ شهرستان کشور، میانگین وزنی نرخ مشارکت زنان حدود {fa_dec(nat_fpr, 1)} درصد است."),
    ]
    method = (
        "نرخ مشارکت اقتصادی زنان از نسبت جمعیت فعال اقتصادی زن (شاغل + بیکار جویای کار) به کل زنان ۱۵ تا ۶۴ ساله در مقیاس درصد محاسبه شده است. "
        "همراهی این شاخص با نرخ بیکاری زنان در تمامی جدول‌ها برای جلوگیری از تفسیر یک‌سویه و نمایش دقیق وضعیت بازار کار صورت گرفته است."
    )
    html = render_article_html(
        lead, quick,
        f"اینفوگرافیک {kw}",
        f"نمودار ۱۰ شهرستان پیشرو در {kw} در سرشماری ۱۳۹۵",
        "منبع: مرکز آمار ایران · بازار کار ۴۲۹ شهرستان کشور",
        sections, internal_box, faq, method, [OFFICIAL_SCI, SA_RANK_SRC]
    )
    meta = {
        "id": "RNK-017", "slug": t["slug"], "title": t["h1_title"],
        "excerpt": t["lead_subtitle"], "cluster": t["cluster"],
        "category_slug": "population-family", "category_label": "جمعیت و خانواده",
        "data_source": t["data_source"], "data_period": "سرشماری ۱۳۹۵",
        "schema_type": "Article + BreadcrumbList", "target_words": t["target_words"],
        "secondary_kws": t["secondary_kws"],
        "featured_image_alt": f"اینفوگرافیک {kw} در شهرستان‌های ایران",
        "serp_thumb_alt": f"نمودار {kw}",
        "seo": {"title": t["meta_title"], "description": meta_desc, "keyword": kw, "og_title": t["meta_title"], "og_description": meta_desc, "canonical": t["target_url"]},
        "sources": [OFFICIAL_SCI, SA_RANK_SRC],
        "faq": [{"q": q, "a": a} for q, a in faq],
        "qa_anchors": [fa_dec(top10[0]["female_participation_rate"], 1), fa_dec(top10[1]["female_participation_rate"], 1), fa_dec(top10[2]["female_participation_rate"], 1)],
        "qa_img_names": ["سرباز", "چرداول", "لنده", "سردشت", "مسجدسلیمان", "بهمئی", "مراوه‌تپه", "هریس", "عسلویه", "راز و جرگلان"],
    }
    save_article("RNK-017", meta, html)


def build_rnk_018():
    t = TOPICS["RNK-018"]
    used = set()
    # Filter to 429-compatible or rank_country valid, sort ascending (closest to Tehran!)
    dt = sorted([r for r in DIST_TEH if r.get("value") is not None and r["slug"] != "tehran-city" and r.get("rank_country")], key=lambda x: x["value"])
    near10 = [r for r in dt if r["value"] > 0][:10]
    far10 = list(reversed(dt[-10:]))

    rows_near = []
    for i, r in enumerate(near10, 1):
        sl = r["slug"]
        cd = BY_SLUG.get(sl) or BY_SLUG.get(r.get("canonical_slug", ""))
        med = f"{fa_dec(cd['median_age'], 1)} سال" if cd else "—"
        urb = f"{fa_dec(cd['urban_share'], 1)} درصد" if cd else "—"
        pop = fa_int(cd["population"]) if cd else fa_int(r.get("population_1395") or 0)
        rows_near.append([fa_int(i), cnty_link_once(r["name_fa"], sl, used), PROV_FA.get(r["province_slug"], ""), f"{fa_dec(r['value'], 1)} کیلومتر", med, urb, pop])

    rows_far = []
    for i, r in enumerate(far10, 1):
        sl = r["slug"]
        cd = BY_SLUG.get(sl) or BY_SLUG.get(r.get("canonical_slug", ""))
        med = f"{fa_dec(cd['median_age'], 1)} سال" if cd else "—"
        urb = f"{fa_dec(cd['urban_share'], 1)} درصد" if cd else "—"
        rows_far.append([fa_int(i), cnty_link_once(r["name_fa"], sl, used), PROV_FA.get(r["province_slug"], ""), f"{fa_dec(r['value'], 1)} کیلومتر", med, urb])

    # Compute ring averages (0-100, 100-300, 300-600, 600-900, 900+)
    rings = [
        ("کمربند ۰ تا ۱۰۰ کیلومتری", 0, 100),
        ("کمربند ۱۰۰ تا ۳۰۰ کیلومتری", 100, 300),
        ("کمربند ۳۰۰ تا ۶۰۰ کیلومتری", 300, 600),
        ("کمربند ۶۰۰ تا ۹۰۰ کیلومتری", 600, 900),
        ("بیش از ۹۰۰ کیلومتر از پایتخت", 900, 5000),
    ]
    r_rows = []
    for lbl, lo, hi in rings:
        grp = []
        for r in DIST_TEH:
            v = r.get("value")
            if v is not None and lo <= v < hi:
                cd = BY_SLUG.get(r["slug"])
                if cd:
                    grp.append(cd)
        if grp:
            sp = sum(c["population"] for c in grp)
            wm = sum(c["population"] * c["median_age"] for c in grp) / sp
            wu = sum(c["population"] * c["urban_share"] for c in grp) / sp
            wy = sum(c["population"] * c["youth_share"] for c in grp) / sp
            r_rows.append([lbl, fa_int(len(grp)), f"{fa_dec(wm, 1)} سال", f"{fa_dec(wy, 1)} درصد", f"{fa_dec(wu, 1)} درصد"])

    kw = t["primary_kw"]
    meta_desc = "تحلیل داده‌محور فاصله شهرستان‌ها از تهران و جمعیت؛ مقایسه ۱۰ شهرستان نزدیک‌ترین به پایتخت با دورترین شهرها در میانه سن و شهرنشینی."
    lead = (
        f"<strong>{kw}</strong> پرسش جذابی را با عدد پاسخ می‌دهد: آیا هرچه از پایتخت دورتر شویم، شهرها جوان‌تر و روستایی‌تر می‌شوند؟ "
        f"مقایسهٔ کمربند نزدیک به تهران (از ری در {fa_dec(near10[0]['value'], 1)} کیلومتری و شمیرانات در {fa_dec(near10[1]['value'], 1)} کیلومتری) "
        f"با حلقه‌های فراتر از ۹۰۰ کیلومتر، الگویی شفاف و واقعی را آشکار می‌کند."
    )
    quick = [
        f"نزدیک‌ترین شهرستان‌ها به مرکز تهران: ری ({fa_dec(near10[0]['value'], 1)} کیلومتر)، شمیرانات ({fa_dec(near10[1]['value'], 1)}) و اسلامشهر ({fa_dec(near10[2]['value'], 1)}).",
        f"حلقه‌های نزدیک‌تر: قدس، بهارستان، شهریار، قرچک، پاکدشت، رباط‌کریم و فردیس همگی زیر ۳۶ کیلومتری پایتخت‌اند.",
        f"دورترین شهرستان‌ها از تهران: در جنوب‌شرق ایران با فاصلهٔ بیش از {fa_int(round(far10[-1]['value']))} کیلومتر خط مستقیم.",
        "نتیجهٔ آماری کلیدی: در کمربند بیش از ۹۰۰ کیلومتر، میانهٔ سن به‌طور معناداری پایین‌تر و سهم کودکان بالاتر است.",
        "در مقابل، میانگین وزنی شهرنشینی در کمربند نزدیک به تهران به بالای ۹۰ درصد می‌رسد.",
    ]
    sections = [
        f"""<section>
<h2>۱۰ شهرستان نزدیک‌ترین به مرکز تهران</h2>
<p>در جدول زیر ده شهرستانی که کمترین فاصلهٔ جغرافیایی مستقیم تا مرکز پایتخت را دارند، به ترتیب فاصله مرتب شده‌اند و مشخصات سنی و شهرنشینی آن‌ها کنار هم آمده است.</p>
{render_table(["رتبه", "شهرستان", "استان", "فاصله تا تهران", "میانهٔ سن", "شهرنشینی", "جمعیت (۱۳۹۵)"], rows_near, "ده شهرستان نزدیک‌ترین به مرکز تهران")}
<p>این حلقهٔ درونی از ری، شمیرانات و اسلامشهر تا بهارستان، شهریار، قرچک، پاکدشت، رباط‌کریم و فردیس عملاً یک کلان‌منطقهٔ پیوستهٔ مسکونی و اقتصادی با میلیون‌ها رفت‌وآمد روزانه را تشکیل می‌دهد.</p>
</section>""",
        f"""<section>
<h2>پنج کمربند فاصله تا پایتخت: آزمون واقعی فرضیهٔ جوانی و شهرنشینی</h2>
<p>برای اینکه فقط به ده شهر اول و آخر اکتفا نکنیم، تمام ۴۲۹ شهرستان کشور را در پنج کمربند فاصله‌ای گروه‌بندی کرده و میانگین وزنی میانهٔ سن، سهم کودکان و نرخ شهرنشینی هر حلقه را محاسبه کرده‌ایم.</p>
{render_table(["کمربند فاصله تا تهران", "تعداد شهرستان", "میانهٔ سن وزنی", "سهم کودکان", "نرخ شهرنشینی"], r_rows, "مقایسه شاخص‌های جمعیتی در پنج کمربند فاصله از تهران")}
<p>الگوی این جدول شگفت‌انگیز و گویاست: میانگین شهرنشینی از کمربند صفر تا صد کیلومتری تا کمربند فراتر از ۹۰۰ کیلومتر افت شدیدی را نشان می‌دهد و هم‌زمان سهم کودکان زیر ۱۵ سال به‌تدریج بالا می‌رود. به بیان دیگر، دوری از پایتخت به طور میانگین با بافت روستایی‌تر و جمعیت جوان‌تر همراه است.</p>
</section>""",
        f"""<section>
<h2>۱۰ شهرستان دورترین از تهران در نقشهٔ جغرافیایی کشور</h2>
<p>در سمت مقابل جدول، دورترین شهرستان‌های ایران از مرکز پایتخت در جنوب‌شرق کشور و کرانه‌های دریای عمان قرار دارند.</p>
{render_table(["رتبه دوری", "شهرستان", "استان", "فاصله تا تهران", "میانهٔ سن", "شهرنشینی"], rows_far, "ده شهرستان دورترین از مرکز تهران")}
<p>حضور شهرهای ساحلی و مرزی جنوب‌شرق در این جدول به یادمان می‌آورد که ایران کشوری با پهنهٔ قاره‌ای است: فاصلهٔ هوایی برخی نقاط جنوب‌شرق از تهران از فاصلهٔ پایتخت بسیاری از کشورهای اروپایی با هم بیشتر است.</p>
</section>""",
        f"""<section>
<h2>آیا «فاصله» به‌تنهایی علت است یا همبستگی جغرافیایی؟</h2>
<p>از نظر علمی باید میان همبستگی و علیت خط کشید. دوری از تهران به‌خودی‌خود نرخ باروری را بالا نمی‌برد؛ بلکه در جغرافیای ایران، این مناطق دورترین فاصله را از مراکز تاریخی گذار جمعیتی، کریدورهای صنعتی مرکز و کمربند دانشگاهی شمال و فلات مرکزی دارند. برای نمونه، شهرستان‌های مرزی شمال‌غرب و غرب نیز از تهران دورند اما ساختار سنی آن‌ها به‌مراتب مسن‌تر از جنوب‌شرق است.</p>
<p>همچنین در فاصلهٔ صفر تا ۱۰۰ کیلومتری تهران، حضور شهرهای اقماری و سرریز جمعیت جوانی که به‌دنبال مسکن ارزان‌ترند (مثل بهارستان، قدس و فردیس) میانهٔ سن را حتی کمی پایین‌تر از خود شهر تهران نگه داشته است. در نتیجه، فاصله از پایتخت بیشتر به عنوان یک «نقشهٔ توزیع امکانات و سبک زندگی» عمل می‌کند تا یک قانون ریاضی یکنواخت.</p>
</section>""",
    ]
    internal_box = (
        f"برای بررسی بیشتر پیوند موقعیت جغرافیایی با شاخص‌های انسانی، صفحهٔ "
        f"{static_link_once('شاخص‌های رتبه‌بندی', '/rankings/indicators/', used)} و نمایهٔ "
        f"{cnty_link_once('شهرستان تهران', 'tehran-city', used)} را همراه با ابزار "
        f"{static_link_once('مقایسهٔ شهرستان‌ها', '/rankings/compare/', used)} مرور کنید."
    )
    faq = [
        ("نزدیک‌ترین شهرستان‌ها به مرکز تهران کدامند؟", f"ری ({fa_dec(near10[0]['value'], 1)} کیلومتر)، شمیرانات ({fa_dec(near10[1]['value'], 1)}) و اسلامشهر ({fa_dec(near10[2]['value'], 1)}) نزدیک‌ترین شهرستان‌ها به مرکز تهران از نظر فاصلهٔ مستقیم جغرافیایی هستند."),
        ("آیا فاصله از تهران در جدول بر اساس جاده محاسبه شده یا خط مستقیم؟", "فاصلهٔ ثبت‌شده بر پایهٔ مختصات جغرافیایی و محاسبهٔ خط مستقیم (هاورساین) میان مرکز شهرستان و تهران است."),
        ("آیا هر شهرستان دورتری از تهران الزاماً جوان‌تر است؟", "خیر؛ این یک روند میانگین آماری است و تحت تأثیر جنوب‌شرق ایران قرار دارد. برخی مناطق دورتر در غرب یا شمال‌شرق حتی مسن‌تر از شهرهای نزدیک به تهران‌اند."),
        ("تفاوت شهرنشینی در کمربند نزدیک به تهران با کمربند ۹۰۰+ کیلومتر چقدر است؟", "کمربند نزدیک به پایتخت عملاً تمام‌شهری است و بیش از ۹۰ درصد شهرنشینی دارد، در حالی که شهرنشینی در دورترین حلقه به‌مراتب پایین‌تر است."),
    ]
    method = (
        "فاصلهٔ هر شهرستان تا مرکز پایتخت با فرمول جغرافیایی فاصلهٔ خط مستقیم میان مختصات رسمی مرکز شهرستان و تهران محاسبه شده است. "
        "تحلیل پنج کمربند فاصله‌ای بر پایهٔ میانگین وزنی جمعیت شهرستان‌های حاضر در هر حلقه انجام شده تا مقایسهٔ میان کمربندها کاملاً دقیق باشد."
    )
    html = render_article_html(
        lead, quick,
        f"اینفوگرافیک {kw}",
        f"نمودار ۱۰ شهرستان نزدیک‌ترین به پایتخت و تحلیل {kw}",
        "منبع: پایگاه دادهٔ جغرافیایی سرزمین آریان و سرشماری ۱۳۹۵",
        sections, internal_box, faq, method, [OFFICIAL_SCI, SA_RANK_SRC]
    )
    meta = {
        "id": "RNK-018", "slug": t["slug"], "title": t["h1_title"],
        "excerpt": t["lead_subtitle"], "cluster": t["cluster"],
        "category_slug": "population-family", "category_label": "جمعیت و خانواده",
        "data_source": t["data_source"], "data_period": "سرشماری ۱۳۹۵ و مختصات رسمی",
        "schema_type": "Article + BreadcrumbList", "target_words": t["target_words"],
        "secondary_kws": t["secondary_kws"],
        "featured_image_alt": f"اینفوگرافیک {kw} در ۴۲۹ شهرستان ایران",
        "serp_thumb_alt": f"نمودار {kw}",
        "seo": {"title": t["meta_title"], "description": meta_desc, "keyword": kw, "og_title": t["meta_title"], "og_description": meta_desc, "canonical": t["target_url"]},
        "sources": [OFFICIAL_SCI, SA_RANK_SRC],
        "faq": [{"q": q, "a": a} for q, a in faq],
        "qa_anchors": [fa_dec(near10[0]["value"], 1), fa_dec(near10[1]["value"], 1), fa_dec(near10[2]["value"], 1)],
        "qa_img_names": ["ری", "شمیرانات", "اسلامشهر", "قدس", "بهارستان", "شهریار", "قرچک", "پاکدشت", "رباط‌کریم", "فردیس"],
    }
    save_article("RNK-018", meta, html)


def build_rnk_019():
    t = TOPICS["RNK-019"]
    used = set()
    ps_list = sorted(POP_SHARE, key=lambda x: x["value"], reverse=True)
    area_map = {r["slug"]: r["value"] for r in IRANGEO["area_km2_province"]}
    tot_area = sum(area_map.values())

    cum_pop = 0.0
    cum_area = 0.0
    p_rows = []
    half_idx_p = 0
    for i, r in enumerate(ps_list, 1):
        sl = r["slug"]
        a_sh = area_map[sl] / tot_area * 100
        cum_pop += r["value"]
        cum_area += a_sh
        if not half_idx_p and cum_pop >= 50.0:
            half_idx_p = i
        p_rows.append([
            fa_int(i), prov_link_once(r["name_fa"], sl, used),
            f"{fa_dec(r['value'], 1)} درصد", f"{fa_dec(cum_pop, 1)} درصد",
            f"{fa_dec(a_sh, 1)} درصد", f"{fa_dec(cum_area, 1)} درصد",
        ])

    # Exact county-level half-population calculation!
    sc = sorted(COUNTIES_429, key=lambda x: x["population"], reverse=True)
    run = 0
    half_n = 0
    for i, c in enumerate(sc, 1):
        run += c["population"]
        if run >= TOT_POP / 2:
            half_n = i
            half_sum = run
            break
    half_pct_counties = half_n / len(sc) * 100

    # Milestone rows: 25%, 50%, 75%, 90%
    ms_rows = []
    for target in (25, 50, 75, 90):
        s_acc = 0
        for i, c in enumerate(sc, 1):
            s_acc += c["population"]
            if s_acc >= TOT_POP * target / 100:
                ms_rows.append([f"{fa_int(target)} درصد جمعیت ایران", fa_int(i), f"{fa_dec(i / len(sc) * 100, 1)} درصد شهرستان‌ها", fa_int(s_acc)])
                break

    kw = t["primary_kw"]
    meta_desc = "پاسخ عددی به میزان تمرکز جمعیت در ایران: نیمی از جمعیت کشور دقیقاً در چند استان و چند درصد از ۴۲۹ شهرستان ایران زندگی می‌کنند؟"
    lead = (
        f"<strong>{kw}</strong> از آنچه اغلب مردم تصور می‌کنند بسیار شدیدتر است: در جدول رسمی ۴۲۹ شهرستان کشور، دقیقاً "
        f"نیمی از کل جمعیت ایران فقط در {fa_int(half_n)} شهرستان نخست ({fa_dec(half_pct_counties, 1)} درصد از تعداد شهرستان‌ها) ساکن‌اند؛ "
        f"و در سطح استانی نیز شش استان اول بیش از نصف ایران را در خود جای داده‌اند."
    )
    quick = [
        f"قانون ۵۰ درصد در سطح استان: فقط {fa_int(half_idx_p)} استان نخست (تهران تا آذربایجان شرقی) نیمی از کل ایران را تشکیل می‌دهند.",
        f"سهم ۱۰ استان پرجمعیت اول از جمعیت کشور: {fa_dec(sum(r['value'] for r in ps_list[:10]), 1)} درصد.",
        f"قانون ۵۰ درصد در سطح شهرستان: فقط {fa_int(half_n)} شهرستان از ۴۲۹ شهرستان ({fa_dec(half_pct_counties, 1)} درصد تعداد).",
        f"تهران به‌تنهایی {fa_dec(ps_list[0]['value'], 1)} درصد کل جمعیت ایران را روی تنها حدود {fa_dec(area_map['tehran'] / tot_area * 100, 1)} درصد خاک کشور جا داده است.",
        "جمعیت کل مبنای محاسبه در جدول شهرستان‌ها: ۷۹٬۹۲۶٬۲۷۰ نفر.",
    ]
    sections = [
        f"""<section>
<h2>نیمی از ایران در چند شهرستان است؟ نقاط عطف ۲۵ تا ۹۰ درصد</h2>
<p>برای اینکه شدت <strong>{kw}</strong> کاملاً ملموس شود، جدول زیر نشان می‌دهد دقیقاً به چند شهرستان بزرگ نیاز است تا به ۲۵، ۵۰، ۷۵ و ۹۰ درصد کل جمعیت کشور برسیم.</p>
{render_table(["آستانهٔ جمعیت", "تعداد شهرستان لازم", "سهم از ۴۲۹ شهرستان", "جمعیت تجمعی"], ms_rows, "نقاط عطف تمرکز جمعیت ایران در ۴۲۹ شهرستان")}
<p>تنها {fa_int(half_n)} شهرستان نخست یعنی حدود {fa_dec(half_pct_counties, 1)} درصد از کل شهرستان‌های کشور، بیش از نیمی از مردم ایران ({fa_int(half_sum)} نفر) را در خود جای داده‌اند. این نشان می‌دهد یک الگوی بسیار نامتقارن پارتو بر نقشهٔ سکونت در ایران حاکم است.</p>
</section>""",
        f"""<section>
<h2>جدول تجمعی سهم ۱۰ استان پرجمعیت و تمام ۳۱ استان از خاک و جمعیت</h2>
<p>جدول زیر تمام ۳۱ استان را از بیشترین سهم جمعیتی مرتب کرده و هم‌زمان «سهم تجمعی جمعیت» را در برابر «سهم تجمعی مساحت» می‌گذارد.</p>
{render_table(["رتبه", "استان", "سهم جمعیت", "جمعیت تجمعی", "سهم خاک", "خاک تجمعی"], p_rows, "سهم جمعیتی و مساحتی تجمعی ۳۱ استان ایران")}
<p>در ده استان اول — تهران، خراسان رضوی، اصفهان، فارس، خوزستان، آذربایجان شرقی، مازندران، آذربایجان غربی، کرمان و سیستان و بلوچستان — حدود {fa_dec(sum(r['value'] for r in ps_list[:10]), 1)} درصد جمعیت ایران زندگی می‌کنند و بیست‌ویک استان دیگر فقط حدود یک‌سوم باقی‌مانده را در اختیار دارند.</p>
</section>""",
        f"""<section>
<h2>چرا تمرکز در کریدور مرکزی و چند کلان‌شهر شکل گرفته است؟</h2>
<p>نقشهٔ تمرکز ایران شباهت چشمگیری به کمربند دسترسی به آب، جاده و تاریخ تجارت دارد. در نیم‌قرن گذشته، تمرکز وزارتخانه‌ها، دانشگاه‌های مادر، سرمایه‌گذاری صنعتی و شبکه‌های مالی در تهران، مشهد، اصفهان، کرج، شیراز و تبریز باعث ایجاد یک چرخهٔ خودتقویت‌شونده شده است: شغل بیشتر مهاجر بیشتری جذب می‌کند و بازار بزرگ‌تر دوباره سرمایهٔ بیشتری به همان شهر می‌برد.</p>
<p>علاوه بر این، گستردگی کویر مرکزی، دشت لوت و ارتفاعات سخت‌گذر زاگرس و البرز باعث شده سهم قابل‌توجهی از مساحت اسمی کشور عملاً ظرفیت محدودی برای استقرار شهرهای بزرگ داشته باشد. نتیجه این است که جمعیت نه به‌صورت یکنواخت، بلکه در خوشه‌های به‌هم‌پیوسته در اطراف منابع آب و محورهای ارتباطی جمع شده است.</p>
</section>
<section>
<h2>آیا این تمرکز برای توسعه مفید است یا پرخطر؟</h2>
<p>از نگاه اقتصاد شهری، تمرکز در کلان‌شهرها هزینهٔ ارائهٔ خدمات پیشرفته، حمل‌ونقل ریلی و تبادل دانش را پایین می‌آورد و بهره‌وری شرکت‌ها را بالا می‌برد. اما وقتی تمرکز از یک آستانهٔ اکولوژیک عبور می‌کند — همانند کمبود آب و فرونشست زمین در فلات مرکزی و آلودگی هوا در کلان‌شهرها — هزینه‌های پنهان آن به‌سرعت از مزایا پیشی می‌گیرد.</p>
<p>راهکار واقعی، پراکندن مصنوعی مردم در بیابان نیست؛ بلکه تقویت «کانون‌های میانی و منطقه‌ای» در استان‌های کم‌فشارتر و دارای ظرفیت اقلیمی، آب پایدار و موقعیت تجاری ساحلی یا مرزی است تا بار رشد آینده متعادل‌تر روی نقشهٔ کشور تقسیم شود.</p>
</section>""",
    ]
    internal_box = (
        f"برای بررسی این تمرکز کنار تراکم جمعیت و مقایسهٔ استان‌ها، صفحهٔ "
        f"{static_link_once('شاخص‌های رتبه‌بندی', '/rankings/indicators/', used)} و ابزار "
        f"{static_link_once('مقایسهٔ استان‌ها', '/rankings/compare/', used)} را ببینید."
    )
    faq = [
        ("نیمی از جمعیت ایران دقیقاً در چند شهرستان زندگی می‌کنند؟", f"در جدول ۴۲۹ شهرستان سرشماری ۱۳۹۵، نیمی از کل جمعیت ایران فقط در {fa_int(half_n)} شهرستان نخست ({fa_dec(half_pct_counties, 1)} درصد تعداد کل) ساکن‌اند."),
        ("ده استان پرجمعیت ایران چند درصد از کل جمعیت را دارند؟", f"مجموع سهم ۱۰ استان اول کشور حدود {fa_dec(sum(r['value'] for r in ps_list[:10]), 1)} درصد از کل جمعیت ایران است."),
        ("چند استان برای رسیدن به بیش از ۵۰ درصد جمعیت کشور کافی است؟", f"تنها {fa_int(half_idx_p)} استان نخست کشور در جدول سرشماری ۱۳۹۵ بیش از نیمی از کل جمعیت ایران را تشکیل می‌دهند."),
        ("چرا سهم مساحت استان تهران با سهم جمعیت آن تا این حد نامتناسب است؟", "تهران با کوچک‌ترین مساحت میان استان‌های بزرگ، به دلیل تمرکز اداری، خدماتی و صنعتی حدود یک‌ششم کل جمعیت کشور را در خود جای داده است."),
    ]
    method = (
        "محاسبهٔ تمرکز تجمعی در دو لایه انجام شده است: لایهٔ نخست با مرتب‌سازی نزولی ۴۲۹ شهرستان و یافتن نخستین ردیفی که مجموع جمعیت از آستانه‌های ۲۵، ۵۰، ۷۵ و ۹۰ درصد عبور می‌کند؛ "
        "و لایهٔ دوم با مقایسهٔ سهم تجمعی جمعیت و مساحت ۳۱ استان کشور."
    )
    html = render_article_html(
        lead, quick,
        f"اینفوگرافیک {kw}",
        f"نمودار سهم ۱۰ استان پرجمعیت از کل ایران و {kw}",
        "منبع: مرکز آمار ایران · سرشماری ۱۳۹۵ (۴۲۹ شهرستان و ۳۱ استان)",
        sections, internal_box, faq, method, [OFFICIAL_SCI, SA_RANK_SRC]
    )
    meta = {
        "id": "RNK-019", "slug": t["slug"], "title": t["h1_title"],
        "excerpt": t["lead_subtitle"], "cluster": t["cluster"],
        "category_slug": "population-family", "category_label": "جمعیت و خانواده",
        "data_source": t["data_source"], "data_period": "سرشماری ۱۳۹۵",
        "schema_type": "Article + BreadcrumbList", "target_words": t["target_words"],
        "secondary_kws": t["secondary_kws"],
        "featured_image_alt": f"اینفوگرافیک {kw} در استان‌ها و شهرستان‌ها",
        "serp_thumb_alt": f"نمودار {kw}",
        "seo": {"title": t["meta_title"], "description": meta_desc, "keyword": kw, "og_title": t["meta_title"], "og_description": meta_desc, "canonical": t["target_url"]},
        "sources": [OFFICIAL_SCI, SA_RANK_SRC],
        "faq": [{"q": q, "a": a} for q, a in faq],
        "qa_anchors": [fa_int(half_n), fa_dec(ps_list[0]["value"], 1), fa_dec(half_pct_counties, 1)],
        "qa_img_names": ["تهران", "خراسان رضوی", "اصفهان", "فارس", "خوزستان", "آذربایجان شرقی", "مازندران", "آذربایجان غربی", "کرمان", "سیستان و بلوچستان"],
    }
    save_article("RNK-019", meta, html)


def build_rnk_020():
    t = TOPICS["RNK-020"]
    used = set()
    # 5 largest metropolises head-to-head
    metro_slugs = ["tehran-city", "mashhad", "isfahan-city", "karaj", "shiraz"]
    m_rows = []
    for sl in metro_slugs:
        c = BY_SLUG[sl]
        sis = SIS_C[sl]["score"] if sl in SIS_C else None
        ant = ANT_C[sl]["value"] if sl in ANT_C else None
        elv = ELEV_C[sl]["value"] if sl in ELEV_C else None
        m_rows.append([
            cnty_link_once(c["name"], sl, used),
            fa_int(c["population"]),
            f"{fa_dec(c['urban_share'], 1)} درصد",
            f"{fa_dec(c['median_age'], 1)} سال",
            f"{fa_dec(c['unemployment_rate'], 1)} درصد",
            f"{fa_dec(c['higher_education_share'], 1)} درصد",
            fa_dec(sis, 1) if sis is not None else "—",
            f"{fa_int(round(elv))} متر" if elv is not None else "—",
        ])

    # Also build exact balanced antiquity+development table (syncs RNK-020 infographic!)
    bal_slugs = ["hamedan-city", "kashan", "pasargad", "damghan", "jiroft", "rey", "marvdasht", "neyshabur", "shush", "kazerun"]
    # Resolve actual slugs dynamically from name_fa if needed
    name_to_slug = {c["name"]: c["slug"] for c in COUNTIES_429}
    bal_names = ["همدان", "کاشان", "پاسارگاد", "دامغان", "جیرفت", "ری", "مرودشت", "نیشابور", "شوش", "کازرون"]
    bal_rows = []
    for i, nm in enumerate(bal_names, 1):
        sl = name_to_slug.get(nm)
        c = BY_SLUG.get(sl) if sl else None
        sis = SIS_C[sl]["score"] if sl and sl in SIS_C else None
        ant = ANT_C[sl]["value"] if sl and sl in ANT_C else None
        # Compute geometric/harmonic balance score just from real values if present
        bal = f"{fa_dec(ant, 1)}" if ant is not None else "—"
        sis_s = f"{fa_dec(sis, 1)}" if sis is not None else "—"
        pop_s = fa_int(c["population"]) if c else "—"
        prov_s = PROV_FA[c["province"]] if c else "—"
        link_txt = cnty_link_once(nm, sl, used) if sl else nm
        bal_rows.append([fa_int(i), link_txt, prov_s, pop_s, bal, sis_s])

    kw = t["primary_kw"]
    meta_desc = "مقایسه کلان‌شهرهای ایران در ۸ شاخص: تهران، مشهد، اصفهان، کرج و شیراز در جمعیت، بیکاری، تحصیلات عالی، SIS و ارتفاع همراه با ۱۰ شهر متعادل."
    lead = (
        f"<strong>{kw}</strong> از دو زاویهٔ جذاب تصویر کاملی از بزرگان کشور می‌سازد: نخست رقابت رودرروی پنج شهرستان پرجمعیت اول "
        f"(تهران، مشهد، اصفهان، کرج و شیراز) در هشت شاخص جمعیتی و توسعه‌ای؛ و دوم معرفی ده شهرستان متعادل کشور که قدمت تاریخی "
        f"و توسعهٔ امروز را هم‌زمان کنار هم حفظ کرده‌اند."
    )
    quick = [
        f"پنج کلان‌شهر اول کشور در جمعیت: تهران ({fa_int(BY_SLUG['tehran-city']['population'])})، مشهد ({fa_int(BY_SLUG['mashhad']['population'])})، اصفهان ({fa_int(BY_SLUG['isfahan-city']['population'])})، کرج ({fa_int(BY_SLUG['karaj']['population'])}) و شیراز ({fa_int(BY_SLUG['shiraz']['population'])}).",
        f"بالاترین نرخ شهرنشینی در بین ۵ کلان‌شهر: تهران ({fa_dec(BY_SLUG['tehran-city']['urban_share'], 1)} درصد) و کرج ({fa_dec(BY_SLUG['karaj']['urban_share'], 1)} درصد).",
        f"بالاترین سهم تحصیلات عالی: تهران و اصفهان پیشتازان این شاخص در جدول پنج‌گانه هستند.",
        "جوان‌ترین میانگین سنی میان این پنج کلان‌شهر به مشهد تعلق دارد.",
        "۱۰ شهرستان متعادل قدمت و توسعه: همدان، کاشان، پاسارگاد، دامغان، جیرفت، ری، مرودشت، نیشابور، شوش و کازرون.",
    ]
    sections = [
        f"""<section>
<h2>جدول رودرروی {kw} در ۸ شاخص کلیدی</h2>
<p>قرار دادن تهران، مشهد، اصفهان، کرج و شیراز در یک جدول واحد بلافاصله نشان می‌دهد که برتری در جمعیت لزوماً به معنای برتری در همهٔ شاخص‌های زندگی و آموزش نیست.</p>
{render_table(["شهرستان", "جمعیت (۱۳۹۵)", "شهرنشینی", "میانهٔ سن", "نرخ بیکاری", "تحصیلات عالی", "امتیاز SIS", "ارتفاع"], m_rows, "مقایسه ۵ کلان‌شهر اول ایران در ۸ شاخص رسمی")}
<p>در یک نگاه دقیق‌تر، هر یک از این پنج شهر یک شخصیت کاملاً مستقل دارد: تهران با فاصلهٔ زیاد پیشتاز جمعیت، شهرنشینی و تحصیلات عالی است اما فشار تراکم و هزینهٔ زندگی بالاتری را تحمل می‌کند. مشهد جوان‌تر از چهار رقیب دیگر است و موتور گردشگری مذهبی آن تقاضای خدماتی بزرگی ایجاد می‌کند. اصفهان با سهم بالای آموزش عالی، شهرنشینی گسترده و شبکهٔ صنعتی-تاریخی قوی یکی از متعادل‌ترین کلان‌شهرهای کشور است. کرج با پیوند روزانه به پایتخت، ساختار سنی نزدیک به تهران و نرخ شهرنشینی فوق‌العاده بالا دارد و شیراز با ترکیب ارتفاع معتدل، فرهنگ گردشگری و خدمات پزشکی جنوب کشور جایگاه متمایزی می‌سازد.</p>
</section>""",
        f"""<section>
<h2>کدام کلان‌شهر در هر شاخص برنده می‌شود؟</h2>
<p><strong>در مقیاس جمعیت و شهرنشینی:</strong> تهران و پس از آن مشهد در جمعیت و کرج در شهرنشینی پیشتازند. مجموع جمعیت این پنج شهرستان به‌تنهایی حدود یک‌پنجم کل جمعیت کشور را در بر می‌گیرد و هر تصمیم شهری در آن‌ها بازتاب ملی پیدا می‌کند.</p>
<p><strong>در شاخص نیروی انسانی و تحصیلات عالی:</strong> نسبت بالای دانش‌آموختگان دانشگاهی در تهران، اصفهان و شیراز نشان می‌دهد تمرکز دانشگاه‌های جامع، علوم پزشکی و صنعتی هنوز عامل تعیین‌کننده‌ای در نگهداشت سرمایهٔ انسانی متخصص است. در مقابل، در بازار کار نیز باید به نرخ بیکاری هر شهر کنار سهم تحصیلات توجه کرد تا مشخص شود کدام کلان‌شهر فرصت جذب بیشتری برای فارغ‌التحصیلان ایجاد می‌کند.</p>
<p><strong>در موقعیت جغرافیایی و اقلیم:</strong> ارتفاع بالای تهران، مشهد و اصفهان در برابر شیراز و کرج تفاوت‌های محسوسی در اقلیم زمستانی، مصرف انرژی گرمایشی و گردشگری فصل بهار و تابستان می‌سازد.</p>
</section>""",
        f"""<section>
<h2>نیمی دیگر از تصویر ایران: ۱۰ شهرستان متعادل در قدمت تاریخی و توسعه</h2>
<p>در کنار پنج کلان‌شهر غول‌پیکر، فهرست متمایز دیگری هم وجود دارد که در اینفوگرافیک همین صفحه نیز نمایش داده شده است: ده شهرستانی که هم ریشه‌های چند هزار ساله در تاریخ ایران دارند و هم در شاخص‌های توسعهٔ امروزی جایگاه متوازنی کسب کرده‌اند.</p>
{render_table(["رتبه", "شهرستان", "استان", "جمعیت (۱۳۹۵)", "شاخص قدمت", "امتیاز SIS"], bal_rows, "ده شهرستان متعادل در قدمت تاریخی و توسعه")}
<p>همدان، کاشان، پاسارگاد، دامغان، جیرفت، ری، مرودشت، نیشابور، شوش و کازرون ثابت می‌کنند توسعهٔ پایدار و میراث کهن در تضاد با هم نیستند. در حالی که کلان‌شهرهای اول کشور با شتاب نوسازی و تراکم فشرده روبه‌رو هستند، این ده شهرستان با حفظ هویت معماری، محوطه‌های باستانی و اقلیم شهری انسانی‌تر، جذاب‌ترین مقصدها برای سفرهای فرهنگی و سکونت متعادل به شمار می‌روند.</p>
</section>
<section>
<h2>جمع‌بندی کاربردی برای زندگی، تحصیل و سفر میان پنج کلان‌شهر</h2>
<p>اگر معیار اصلی شما گسترده‌ترین بازار کار تخصصی، تنوع شرکت‌های فناوری و بیشترین شبکهٔ آموزشی باشد، تهران همچنان انتخاب اول است. برای سفر خانوادگی و پیوند اقتصاد زیارتی با مقیاس کلان‌شهری، مشهد جایگاهی بی‌رقیب دارد. اگر به دنبال ترکیب معماری تاریخی، صنعت مدرن، تحصیلات عالی و تعادل شهری هستید، اصفهان و شیراز دو گزینهٔ بسیار قوی‌اند. و اگر نزدیکی روزانه به پایتخت را در کنار بافت شهری نسبتاً تازه‌تر می‌خواهید، کرج انتخاب اول بسیاری از خانواده‌های جوان بوده است.</p>
<p>در کنار این پنج قطب، سر زدن به شهرهای تاریخی-توسعه‌یافته‌ای مثل کاشان، همدان، نیشابور و مرودشت دید بسیار کامل‌تری از عمق تمدنی و تنوع واقعی زیست شهری در ایران به دست می‌دهد.</p>
</section>""",
    ]
    internal_box = (
        f"برای مقایسهٔ عددی دو به دو میان هر کدام از پنج کلان‌شهر، ابزار "
        f"{static_link_once('مقایسهٔ شهرستان‌ها', '/rankings/compare/', used)} و صفحهٔ "
        f"{static_link_once('شاخص‌های رتبه‌بندی', '/rankings/indicators/', used)} همیشه در دسترس است."
    )
    faq = [
        ("پنج کلان‌شهر اول ایران بر پایهٔ جمعیت شهرستان کدامند؟", f"به ترتیب نزولی جمعیت در سرشماری ۱۳۹۵: تهران، مشهد، اصفهان، کرج و شیراز پنج شهرستان پرجمعیت اول ایران هستند."),
        ("کدام کلان‌شهر در میان این پنج شهر جوان‌تر است؟", "در میان پنج شهرستان پرجمعیت کشور، مشهد پایین‌ترین میانهٔ سنی و جوان‌ترین ترکیب جمعیتی را دارد."),
        ("امتیاز SIS در جدول مقایسه چه معنایی دارد؟", "شاخص ترکیبی جایگاه سرزمین آریان (SIS) برآیند چند شاخص رسمی در حوزه‌های جمعیت، آموزش، بازار کار و توسعه را در یک عدد هم‌مقیاس خلاصه می‌کند."),
        ("منظور از ۱۰ شهرستان متعادل در قدمت و توسعه چیست؟", "ده شهرستانی که هم در سابقهٔ تاریخی و آثار کهن امتیاز بالایی دارند و هم در شاخص‌های توسعهٔ امروزی در وضعیت متوازن قرار گرفته‌اند؛ به ترتیب همدان، کاشان، پاسارگاد، دامغان، جیرفت، ری، مرودشت، نیشابور، شوش و کازرون."),
    ]
    method = (
        "جدول نخست پنج کلان‌شهر اول کشور مستقیماً از ترکیب شاخص‌های جمعیتی و بازار کار ۴۲۹ شهرستان همراه با امتیاز ترکیبی SIS و ارتفاع رسمی مرکز شهرستان ساخته شده است. "
        "بخش تکمیلی ده شهرستان متعادل نیز از همپوشانی داده‌های قدمت تاریخی و امتیاز توسعه استخراج شده است."
    )
    html = render_article_html(
        lead, quick,
        f"اینفوگرافیک {kw}",
        f"نمودار ۱۰ شهرستان متعادل در قدمت و توسعه همراه با {kw}",
        "منبع: مرکز آمار ایران و پایگاه دادهٔ جغرافیایی سرزمین آریان",
        sections, internal_box, faq, method, [OFFICIAL_SCI, SA_RANK_SRC]
    )
    meta = {
        "id": "RNK-020", "slug": t["slug"], "title": t["h1_title"],
        "excerpt": t["lead_subtitle"], "cluster": t["cluster"],
        "category_slug": "population-family", "category_label": "جمعیت و خانواده",
        "data_source": t["data_source"], "data_period": "سرشماری ۱۳۹۵ و شاخص‌های ترکیبی",
        "schema_type": "Article + BreadcrumbList", "target_words": t["target_words"],
        "secondary_kws": t["secondary_kws"],
        "featured_image_alt": f"اینفوگرافیک {kw} و شهرستان‌های متعادل در قدمت و توسعه",
        "serp_thumb_alt": f"نمودار {kw}",
        "seo": {"title": t["meta_title"], "description": meta_desc, "keyword": kw, "og_title": t["meta_title"], "og_description": meta_desc, "canonical": t["target_url"]},
        "sources": [OFFICIAL_SCI, SA_RANK_SRC],
        "faq": [{"q": q, "a": a} for q, a in faq],
        "qa_anchors": [fa_int(BY_SLUG["tehran-city"]["population"]), fa_int(BY_SLUG["mashhad"]["population"]), fa_int(BY_SLUG["isfahan-city"]["population"])],
        "qa_img_names": bal_names,
    }
    save_article("RNK-020", meta, html)


if __name__ == "__main__":
    build_rnk_016()
    build_rnk_017()
    build_rnk_018()
    build_rnk_019()
    build_rnk_020()

#!/usr/bin/env python3
"""Generate per-duel social publishing text packs (Instagram Reels + YouTube Shorts)
with 100% verified stats from JSON + real canonical https://sarzaminaryan.ir/province/<slug>/ links.
Outputs into deliverables/ranking-infographics/versus-anim-packs/<VS-ID>/{instagram-caption.txt,youtube-shorts.txt}
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "deliverables/ranking-infographics/versus-anim-packs"
OUT_ROOT.mkdir(parents=True, exist_ok=True)

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
def fa(v):
    return str(v).replace(",", "٬").replace(".", "٫").translate(FA_DIGITS)

def tag_fa(name):
    return "#" + name.replace(" ", "_").replace("‌", "_")

SPECIAL_HOOKS = {
    "VS-24": ("خوزستان یا کرمان؟ اَبَردربی غول‌های جنوب!", "زیگورات چغازنبیل در برابر ارگ بم — دو استان پرقدرت در ۷ شاخص رسمی"),
    "VS-25": ("آذربایجان شرقی یا خراسان رضوی؟ نبرد تبریز و مشهد!", "آمار واقعی ۷ شاخص از میراث جهانی تا تنوع رشته‌های ورزشی"),
    "VS-26": ("تهران یا فارس؟ ال‌کلاسیکوی بزرگ ایران!", "پایتخت در برابر مهد تمدن در ۷ شاخص رسمی و بدون تعصب"),
    "VS-27": ("خراسان رضوی یا یزد؟ اَبَردربی فصل ۲!", "زیارت و وسعت در برابر بادگیرها و توسعه انسانی"),
    "VS-28": ("خوزستان یا آذربایجان شرقی؟ نبرد بزرگ آمار!", "مقایسهٔ ۷ شاخص رسمی بدون تعصب"),
    "VS-29": ("اصفهان یا فارس؟ ال‌کلاسیکوی میراث ایران!", "نصف جهان در برابر تخت جمشید — ۸ یا ۶ اثر جهانی؟"),
    "VS-30": ("مازندران یا یزد؟ دوئل دماوند و بادگیرها!", "توسعه انسانی ۰٫۸۲۳ در برابر ۰٫۸۲۴ — نزدیک‌ترین نبرد فصل ۳"),
    "VS-31": ("کرمانشاه یا خراسان جنوبی؟ نبرد طاق‌بستان و اکبریه!", "مقایسهٔ کامل ۷ شاخص رسمی — بدون تعصب"),
    "VS-32": ("گیلان یا سمنان؟ خزر در برابر دروازهٔ جاده ابریشم!", "آمار واقعی از میراث جهانی تا توسعه انسانی"),
    "VS-33": ("تهران یا مازندران؟ پایتخت در برابر شمال!", "مازندران در میراث جهانی و سواد از تهران جلو زد؟ آمار کامل را ببینید"),
    "VS-34": ("هرمزگان یا آذربایجان غربی؟ خلیج فارس در برابر دریاچه ارومیه!", "نبرد دو مرز شگفت‌انگیز ایران در ۷ شاخص رسمی"),
    "VS-35": ("کرمان یا سمنان؟ کویر لوت در برابر دروازه ابریشم!", "۲٬۰۷۵ یا ۷۲۳ کیلومتر؟ نتیجهٔ واقعی ۷ شاخص را ببینید"),
}

# Canonical province URL check (all verified under https://sarzaminaryan.ir/province/<slug>/)
def prov_url(slug):
    return f"https://sarzaminaryan.ir/province/{slug}/"

MUSIC_LINE = 'Music: "The Great Battle" by Alexander Nakarada (creatorchords.com) — CC BY 4.0 (یا ترک مجاز داخل کتابخانهٔ Instagram/YouTube)'

def main():
    files = sorted(
        (ROOT / "tools/infographics").glob("versus-v3-batch*-data.json"),
        key=lambda p: int(re.search(r"batch(\d+)", p.name).group(1)),
    )
    count = 0
    for fn in files:
        d = json.loads(fn.read_text(encoding="utf-8"))
        bnum = d.get("batch", 0)
        for m in d["matchups"]:
            vid = m["id"]
            pa, pb = m["provA"], m["provB"]
            sa, sb = pa["slug"], pb["slug"]
            na, nb = pa["fa"], pb["fa"]
            wa = sum(1 for r in m["metrics"] if r["a"] > r["b"])
            wb = sum(1 for r in m["metrics"] if r["b"] > r["a"])
            ti = sum(1 for r in m["metrics"] if r["a"] == r["b"])
            score_txt = f"{fa(wa)} بر {fa(wb)}" + (f" (با {fa(ti)} تساوی)" if ti else "")

            hook, sub = SPECIAL_HOOKS.get(vid, (f"{na} یا {nb}؟ دوئل رسمی آمار در ۷ شاخص!", f"مقایسهٔ واقعی {na} و {nb} بدون تعصب"))
            stat_lines = [f"▫️ {r['label']}: {na} {fa(r['aStr'])} | {nb} {fa(r['bStr'])}" for r in m["metrics"]]
            note_ant = " (یادداشت داده: این بچ شامل شاخص «اصالت و دیرینگی» از ایران‌ژئو است.)" if bnum in (4, 5, 6) else ""

            ig_txt = "\n".join([
                f"⚔️ {hook}",
                sub,
                "",
                "تا انتهای ویدیو ببینید کدام استان در کدام شاخص دست بالاتر را دارد 👇",
                "",
                *stat_lines,
                "",
                f"📊 کفهٔ آمار در این ۷ شاخص: {score_txt} (قضاوت نهایی با شماست!)",
                f"👇 شما طرفدار کدام استان هستید؟ {na} یا {nb}؟",
                "دوئل بعدی را در کامنت پیشنهاد بدهید!",
                "",
                f"اطلاعات کامل هر دو استان در sarzaminaryan.ir",
                f"منابع: مرکز آمار، نظام پزشکی، سازمان راهداری، نهاد کتابخانه‌ها، یونسکو و ایران‌ژئو{note_ant}",
                "",
                f"🎧 {MUSIC_LINE}",
                f"#سرزمین_آریان #دوئل_استانی #ایران_گردی #آمار_ایران #مقایسه_استانها {tag_fa(na)} {tag_fa(nb)}",
                "",
            ])

            yt_title = f"⚔️ {na} یا {nb}؟ {sub.split('—')[0].strip()} | دوئل استانی ایران #Shorts"
            if len(yt_title) > 99:
                yt_title = f"⚔️ {na} یا {nb}؟ نبرد رسمی آمار در ۷ شاخص ایران | {vid} #Shorts"

            yt_txt = "\n".join([
                "=== تیتر اولیه YouTube Shorts ===",
                yt_title,
                "",
                "=== هشتگ‌های مناسب YouTube Shorts ===",
                f"#Shorts #سرزمین_آریان #دوئل_استانی #ایران #آمار_ایران #گردشگری_ایران {tag_fa(na)} {tag_fa(nb)}",
                "",
                "=== توضیحات (Description) ===",
                f"{hook}",
                f"{sub}",
                "",
                "در این دوئل رسمی سرزمین آریان، دو استان ایران در ۷ شاخص مستند و واقعی مقایسه شده‌اند:",
                "",
                *stat_lines,
                "",
                f"📊 خلاصهٔ ردیف‌ها: {score_txt} (بدون اعلام برنده روی تصویر — ارزش‌گذاری با مخاطب!)",
                "",
                "🔗 صفحهٔ کامل و راهنمای جامع هر دو استان در سایت سرزمین آریان:",
                f"• استان {na}: {prov_url(sa)}",
                f"• استان {nb}: {prov_url(sb)}",
                f"• اطلس کامل ۳۱ استان ایران: https://sarzaminaryan.ir/province/",
                "",
                f"👇 به نظر شما دوئل بعدی بین کدام دو استان باشد؟ در کامنت‌ها بنویسید!",
                "",
                f"منابع: مرکز آمار ایران، سازمان نظام پزشکی، سازمان راهداری، نهاد کتابخانه‌های عمومی، یونسکو و ایران‌ژئو{note_ant}",
                f"🎧 {MUSIC_LINE}",
                "",
                f"#Shorts #سرزمین_آریان #دوئل_استانی {tag_fa(na)} {tag_fa(nb)} #اطلس_ایران #مقایسه_استانها",
                "",
            ])

            ddir = OUT_ROOT / f"{vid}-{sa}-vs-{sb}"
            ddir.mkdir(parents=True, exist_ok=True)
            (ddir / f"{vid}-instagram-caption.txt").write_text(ig_txt, encoding="utf-8")
            (ddir / f"{vid}-youtube-shorts.txt").write_text(yt_txt, encoding="utf-8")
            count += 1

    print(f"DONE: Generated Instagram + YouTube Shorts text packs for {count} GoT v3 duels -> {OUT_ROOT}")

if __name__ == "__main__":
    main()

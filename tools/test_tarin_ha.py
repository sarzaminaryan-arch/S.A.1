#!/usr/bin/env python3
"""
شبیه‌ساز اجرای قالب «ترین‌های سرزمین آریان» بدون وردپرس.

sandbox به sarzaminaryan.ir دسترسی شبکه ندارد و PHP هم نصب نیست. پس اینجا
منطق PHP را در پایتون بازتولید می‌کنیم و شرایط سخت را می‌سنجیم:

  ۱. کارت زنده (بیرانوند) نباید هیچ سطر فوت داشته باشد.
  ۲. کارت درگذشته (تختی) باید «۱۳۰۹ – ۱۳۴۶» نشان دهد.
  ۳. لینک شهر باید به اسلاگ واقعی `/city/khorramabad/` برود.
  ۴. اسلاگ ناموجود نباید لینک بسازد — یعنی قالب باید متن ساده بدهد.
  ۵. هیچ کارتی نباید «—» یا «نامعلوم» داشته باشد.
  ۶. هر کارت باید منبع با باکس لینک داشته باشد.

اجرا: python3 tools/test_tarin_ha.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "wp-content/themes/sarzaminaryan-child"

# ---------- استخراج دادهٔ واقعی از PHP ----------


def php_array_rows(path: Path, var_names: tuple[str, ...] = ()) -> list[dict]:
    """رکوردهای `array( 'slug' => 'x', 'name' => 'y', ... )` را از فایل داده می‌خواند."""
    text = path.read_text(encoding="utf-8")
    rows = []
    for m in re.finditer(r"array\(([^)]*)\)", text):
        body = m.group(1)
        row = dict(re.findall(r"'(\w+)'\s*=>\s*'([^']*)'", body))
        if row:
            rows.append(row)
    return rows


def load_people_from_php() -> list[dict]:
    """آرایهٔ چهره‌ها را از inc/tarin-ha.php بیرون می‌کشد."""
    text = (THEME / "inc/tarin-ha.php").read_text(encoding="utf-8")
    start = text.index("$people = array(")
    end = text.index("\n\t);", start)
    block = text[start:end]
    people = []
    for m in re.finditer(r"array\(([^;]*?)\n\t\t\),", block, re.S):
        body = m.group(1)
        row = {}
        for k, v in re.findall(r"'(\w+)'\s*=>\s*'((?:[^'\\]|\\.)*)'", body):
            row[k] = v
        if row:
            people.append(row)
    return people


# ---------- بازتولید منطق قالب ----------

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa_num(s: str) -> str:
    return str(s).translate(FA_DIGITS)


def host_of(url: str) -> str:
    m = re.match(r"https?://([^/]+)(/[^?]*)?", url)
    if not m:
        return ""
    return re.sub(r"^www\.", "", m.group(1)) + (m.group(2) or "").rstrip("/")


def resolve_slug(slug: str, published: set[str]) -> str:
    """بازتولید `sa_tarin_ha_link`: چند صورت نامک را امتحان می‌کند."""
    if not slug:
        return ""
    cands = [slug]
    if slug.endswith("-city"):
        cands.append(slug[:-5])
    cands.append(slug + "-city")
    for c in cands:
        if c in published:
            return c
    return ""


def render_card(person: dict, city_slug: str | None, prov_slug: str | None,
                city_published: bool, prov_published: bool,
                published_cities: set[str] | None = None,
                published_provs: set[str] | None = None) -> dict:
    """همان چیزی که قالب PHP تولید می‌کند، به‌صورت ساختاری."""
    if published_cities is not None:
        city_slug = resolve_slug(city_slug or "", published_cities)
    elif not city_published:
        city_slug = ""
    if published_provs is not None:
        prov_slug = resolve_slug(prov_slug or "", published_provs)
    elif not prov_published:
        prov_slug = ""

    city_url = f"/city/{city_slug}/" if city_slug else ""
    prov_url = f"/province/{prov_slug}/" if prov_slug else ""

    card = {
        "name": person["name"],
        "field": person["field"],
        "theme": person["theme"],
        "city": person["city"],
        "province": person["province"],
        "city_url": city_url,
        "prov_url": prov_url,
        "born": person.get("born", ""),
        "died": person.get("died", ""),
        "honor": person.get("honor", ""),
        "source": person.get("source", ""),
        "source_url": person.get("source_url", ""),
        "certainty": person.get("certainty", ""),
    }

    # سال‌ها: فقط اگر born هست
    if card["born"]:
        if card["died"]:
            card["years_label"] = "تولد و فوت"
            card["years_value"] = f'{card["born"]} – {card["died"]}'
        else:
            card["years_label"] = "تولد"
            card["years_value"] = card["born"]
    else:
        card["years_label"] = ""
        card["years_value"] = ""

    # منبع: باکس لینک
    card["src_host"] = host_of(card["source_url"]) if card["source_url"] else ""
    return card


PLACEHOLDER_PAT = re.compile(r"th-years[^>]*>\s*(?:[—–-]|نامعلوم|\?)\s*<|>\s*نامعلوم\s*<")


def has_placeholder(html: str) -> bool:
    """آیا فیلد سال جای‌نگهدار دارد؟ («—» تنها، «نامعلوم»، «؟»)

    خط تیرهٔ داخل جملهٔ «ترین» اشکالی ندارد؛ ملاک، ردیف سال است.
    """
    return bool(PLACEHOLDER_PAT.search(html))


def card_to_html(card: dict) -> str:
    """HTML تقریبی کارت — برای بررسی رشته‌ای."""
    out = [f'<article class="th-card th-card--{card["theme"]}">']
    out.append(f'<h4 class="th-name">{card["name"]}</h4>')
    out.append(f'<span class="th-field">{card["field"]}</span>')
    if card["honor"]:
        out.append(f'<p class="th-honor">{card["honor"]}</p>')
    if card["city_url"]:
        out.append(f'<a class="th-birth" href="{card["city_url"]}">{card["city"]}</a>')
    else:
        out.append(f'<span class="th-birth th-birth--plain">{card["city"]}</span>')
    if card["prov_url"]:
        out.append(f'<a class="th-prov-link" href="{card["prov_url"]}">{card["province"]}</a>')
    else:
        out.append(f'<span class="th-prov-link th-prov-link--plain">{card["province"]}</span>')
    if card["years_value"]:
        out.append(f'<span class="th-row__k">{card["years_label"]}</span>')
        out.append(f'<span class="th-years">{card["years_value"]}</span>')
    if card["source"] or card["src_host"]:
        out.append('<p class="th-src">')
        if card["certainty"]:
            out.append(f'<span class="th-src__k">{card["certainty"]}</span>')
        if card["source"]:
            out.append(f'<span class="th-src__name">{card["source"]}</span>')
        if card["src_host"]:
            out.append(f'<span class="th-src__box"><a href="#">{card["src_host"]}</a></span>')
        out.append("</p>")
    out.append("</article>")
    return "\n".join(out)


# ---------- آزمون‌ها ----------


def main() -> int:
    failures: list[str] = []

    def check(cond: bool, label: str, detail: str = "") -> None:
        if cond:
            print(f"  ok    {label}")
        else:
            print(f"  FAIL  {label}  {detail}")
            failures.append(label)

    counties = {r["name"]: r["slug"] for r in php_array_rows(THEME / "data/counties.php") if "name" in r}
    provinces = {r["name"]: r["slug"] for r in php_array_rows(THEME / "data/provinces.php") if "name" in r}

    print("\n== دادهٔ مرجع ==")
    check(len(counties) >= 400, f"شهرستان‌ها بارگذاری شد ({len(counties)})")
    check(len(provinces) == 31, f"استان‌ها بارگذاری شد ({len(provinces)})")

    people = load_people_from_php()
    print(f"\n== چهره‌ها ==")
    # 2.35.0: صفحه از ۲ کارت نمونه به یک بانک واقعی رسید. این آزمون دیگر
    # عدد «۲» را نمی‌سنجد؛ نمونه‌های بنیان‌گذار را می‌سنجد و کفِ اندازهٔ بانک را.
    check(len(people) >= 85, f"بانک چهره‌ها پر است ({len(people)})")

    names = [p["name"] for p in people]
    check("علیرضا بیرانوند" in names, "چهرهٔ بنیان‌گذار: بیرانوند")
    check("غلامرضا تختی" in names, "چهرهٔ بنیان‌گذار: تختی")

    by_name = {p["name"]: p for p in people}

    print("\n== اسلاگ‌ها از فهرست رسمی ==")
    # از 2.35.0 هر رکورد دو میدان دارد: `city` زادگاهِ واقعی است (ممکن است
    # روستا یا محله باشد) و `county` شهرستانِ رسمی. اسلاگ از `county` می‌آید.
    for p in people:
        city = p.get("county") or p["city"]
        prov = p["province"]
        check(city in counties, f"{p['name']} → شهرستان «{city}» در فهرست رسمی", counties.get(city, "نیست"))
        check(prov in provinces, f"{p['name']} → استان «{prov}» در فهرست رسمی", provinces.get(prov, "نیست"))

    print("\n== کارت ۱: بیرانوند (زنده) ==")
    bn = by_name["علیرضا بیرانوند"]
    LIVE_CITIES = {"khorramabad", "tehran"}
    LIVE_PROVS = {"lorestan", "tehran"}
    c1 = render_card(bn, counties.get(bn["city"]), provinces.get(bn["province"]),
                     True, True, LIVE_CITIES, LIVE_PROVS)
    h1 = card_to_html(c1)
    check(c1["born"] == "۱۳۷۱", "سال تولد ۱۳۷۱")
    check(c1["died"] == "", "سال فوت خالی است")
    check(c1["years_label"] == "تولد", "برچسب «تولد» نه «تولد و فوت»")
    check(c1["years_value"] == "۱۳۷۱", "مقدار فقط ۱۳۷۱، بدون خط تیره")
    check("تولد و فوت" not in h1, "هیچ سطر فوت در HTML نیست")
    check(not has_placeholder(h1), "بدون جای‌نگهدار «—»/«نامعلوم» در فیلد سال")
    check(c1["city_url"] == "/city/khorramabad/", "لینک شهر درست", c1["city_url"])
    check(c1["prov_url"] == "/province/lorestan/", "لینک استان درست", c1["prov_url"])
    check('<a class="th-birth"' in h1, "زادگاه لینک دارد")
    check('class="th-src__box"' in h1, "منبع در باکس لینک")
    check(c1["src_host"] == "varzesh3.ir", "دامنهٔ منبع خوانا", c1["src_host"])

    print("\n== کارت ۲: تختی (درگذشته) ==")
    tk = by_name["غلامرضا تختی"]
    c2 = render_card(tk, counties.get(tk["city"]), provinces.get(tk["province"]),
                     True, True, LIVE_CITIES, LIVE_PROVS)
    h2 = card_to_html(c2)
    check(c2["born"] == "۱۳۰۹", "سال تولد ۱۳۰۹")
    check(c2["died"] == "۱۳۴۶", "سال فوت ۱۳۴۶")
    check(c2["years_label"] == "تولد و فوت", "برچسب «تولد و فوت»")
    check(c2["years_value"] == "۱۳۰۹ – ۱۳۴۶", "مقدار ۱۳۰۹ – ۱۳۴۶", c2["years_value"])
    check(c2["city_url"] == "/city/tehran/", "لینک شهر تهران (پسوند city حذف شد)", c2["city_url"])
    check(c2["prov_url"] == "/province/tehran/", "لینک استان تهران", c2["prov_url"])

    print("\n== قاعدهٔ نبود ترم (صفحهٔ منتشرنشده) ==")
    c3 = render_card(bn, counties.get(bn["city"]), provinces.get(bn["province"]), False, False)
    h3 = card_to_html(c3)
    check(c3["city_url"] == "", "شهر لینک نمی‌سازد")
    check(c3["prov_url"] == "", "استان لینک نمی‌سازد")
    check('href="/city/' not in h3, "هیچ لینک شکسته‌ای در HTML نیست")
    check("th-birth--plain" in h3, "متن ساده به‌جای لینک")
    check('<a class="th-birth"' not in h3, "تگ a برای زادگاه ساخته نشد")

    print("\n== قاعدهٔ نبود سال فوت (کارت بدون died) ==")
    no_death = dict(bn)
    no_death["died"] = ""
    c4 = render_card(no_death, "khorramabad", "lorestan", True, True)
    h4 = card_to_html(c4)
    check(c4["years_value"] == "۱۳۷۱", "فقط ۱۳۷۱")
    check("تولد و فوت" not in h4, "برچسب فوت وجود ندارد")

    print("\n== قاعدهٔ نبود سال تولد (حدس نزن) ==")
    no_birth = dict(tk)
    no_birth["born"] = ""
    no_birth["died"] = ""
    c5 = render_card(no_birth, "tehran", "tehran", True, True)
    h5 = card_to_html(c5)
    check(c5["years_value"] == "", "سطر سال حذف می‌شود")
    check("th-years" not in h5, "هیچ span سالی در HTML نیست")
    check(not has_placeholder(h5), "بدون جای‌نگهدار «—»/«نامعلوم»")

    print("\n== CSS: ریسپانسیو کل کارت ==")
    css = (THEME / "assets/css/tarin-ha.css").read_text(encoding="utf-8")
    check("container-type: inline-size" in css, "container-type روی کارت")
    check("@container (max-width: 250px)" in css, "برِیک‌پوینت ۲۵۰px")
    check("@container (max-width: 200px)" in css, "برِیک‌پوینت ۲۰۰px")
    check(".th-row__k { display: none; }" in css, "برچسب در ۲۰۰px حذف می‌شود")
    check("overflow-x: hidden" in css, "بدون سرریز افقی")
    check("min-width: 0" in css, "min-width صفر")
    check("overflow-wrap: anywhere" in css, "شکستن متن بلند")
    check("word-break: break-all" in css, "شکستن لینک بلند")
    check(".th-src__box {" in css, "باکس لینک منبع")
    check("prefers-reduced-motion" in css, "احترام به کاهش حرکت")
    check("gap: 10px" in css, "فاصلهٔ کم گرید")

    print("\n== CSS: رنگ پاستیل هر حوزه ==")
    for theme, ink in (("football", "3f6b39"), ("wrestling", "7a5530")):
        check(f".th-card--{theme}" in css, f"تم {theme} تعریف شد")
    check(css.count("--c-a:") >= 2, "متغیرهای پاستیل")

    print("\n== قالب: نصب و اتصال ==")
    tpl = (THEME / "template-tarin-ha.php").read_text(encoding="utf-8")
    act = (THEME / "inc/activation.php").read_text(encoding="utf-8")
    fn = (THEME / "functions.php").read_text(encoding="utf-8")
    check("Template Name: ترین‌های سرزمین آریان" in tpl, "سرآیند Template Name")
    check("Template Post Type: page" in tpl, "برای برگه‌ها")
    check("sa_tarin_ha_enabled" in tpl, "کلید خاموشی در قالب")
    check("SA_TARIN_HA" in (THEME / "inc/tarin-ha.php").read_text(encoding="utf-8"), "define SA_TARIN_HA")
    check("'tarin-ha'" in act, "برگه در seed")
    check("template-tarin-ha.php" in act, "قالب وصل شد")
    check("sa_tarin_ha_repair()" in act, "تعمیر خودکار در upgrade")
    check("inc/tarin-ha.php" in fn, "ماژول ثبت شد در functions.php")

    print("\n== SEO ==")
    check('name="description"' in tpl, "توضیح متا")
    check('rel="canonical"' in tpl, "canonical")

    print("\n" + "=" * 52)
    if failures:
        print(f"❌ {len(failures)} آزمون شکست خورد:")
        for f in failures:
            print(f"   - {f}")
        return 1
    print("✅ همهٔ آزمون‌ها گذشت.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

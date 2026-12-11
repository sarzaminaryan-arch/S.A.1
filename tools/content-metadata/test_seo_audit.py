#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""آزمون آفلاین seo_audit.py — مخصوص شمارش «یتیم» و لینک قالبی.

این فایل از یک باگ واقعی محافظت می‌کند: نسخهٔ قبلی ابزار فقط لینک‌های
بدنهٔ مقاله (cm_links / رجیستری) را می‌شمرد و لینک‌های **قالبی** را
نمی‌دید. نتیجهٔ آن، عدد «۴۲ یتیم» بود که غلط از آب درآمد.

لینک قالبی یعنی:
  • کارت هر شهرستان در صفحهٔ استان   → design-2026.php:818
  • بلوک همسایه‌های هم‌استان          → single-city.php:46
                                       section-identity.php:466

اعتبارسنجی زندهٔ ۲۰۲۶-۱۲-۱۱ که پایهٔ این آزمون است:
  • /city/ramshir/       → صفحه سالم، ۲٬۲۸۰ واژه، تصویر شاخص
  • /province/khuzestan/ → کارت «شهرستان رامشیر» با لینک
  • /province/kermanshah/→ هر ۴ شهر فهرست (کنگاور، ثلاث باباجانی،
                            گیلانغرب، هرسین) کارت لینک‌دار دارند

اجرا:
    python3 tools/content-metadata/test_seo_audit.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import seo_audit as sa  # noqa: E402

FAILS: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    if cond:
        print(f"  ✓ {name}")
    else:
        FAILS.append(f"{name} — {detail}")
        print(f"  ✗ {name} — {detail}")


def test_load_counties() -> None:
    """data/counties.php باید کامل و درست پارس شود."""
    print("\n[۱] پارس رجیستری شهرستان‌ها (data/counties.php)")
    c = sa.load_counties()
    check("۴۸۳ شهرستان پارس شد", len(c) == 483, f"شد {len(c)}")

    # نمونه‌های واقعی از فهرست ۲۸تایی
    known = {
        "ramshir": "khuzestan",
        "khomam": "gilan",
        "saveh": "markazi",
        "kangavar": "kermanshah",
        "salas-e-babajani": "kermanshah",
        "gilan-e-gharb": "kermanshah",
        "harsin": "kermanshah",
        "bam-and-safiabad": "north-khorasan",
        "dena": "kohgiluyeh-boyer-ahmad",
        "oshnavieh": "west-azerbaijan",
        "farsan": "chaharmahal-bakhtiari",
    }
    bad = [(k, c.get(k), v) for k, v in known.items() if c.get(k) != v]
    check("استان ۱۱ نمونهٔ شناخته‌شده درست است", not bad, str(bad))

    # مراکز استان اصلاً در رجیستری شهرستان نیستند (صفحهٔ آنها با استان یکسان است)
    capitals = ["tehran", "ilam", "semnan", "zanjan", "ardabil",
                "bushehr", "qazvin", "qom"]
    wrong = [s for s in capitals if s in c]
    check("مراکز استان در رجیستری شهرستان نیستند", not wrong, str(wrong))


def test_template_inbound() -> None:
    """شهرستان با کارت استان باید در template_inbound بیاید."""
    print("\n[۲] محاسبهٔ لینک قالبی (template_inbound)")
    counties = {
        "ramshir": "khuzestan",
        "kangavar": "kermanshah",
        "harsin": "kermanshah",
        "atlantis": "nowhere",          # استان منتشرنشده
    }
    records = [
        {"wp_id": 284, "slug": "ramshir", "post_type": "city"},
        {"wp_id": 425, "slug": "kangavar", "post_type": "city"},
        {"wp_id": 427, "slug": "harsin", "post_type": "city"},
        {"wp_id": 999, "slug": "nowhere-city", "post_type": "city"},
    ]

    t = sa.template_inbound(records, counties, published_provinces={"khuzestan", "kermanshah"})
    check("رامشیر پوشش قالبی دارد", t.get(284) == "khuzestan", str(t.get(284)))
    check("کنگاور پوشش قالبی دارد", t.get(425) == "kermanshah", str(t.get(425)))
    check("هرسین پوشش قالبی دارد", t.get(427) == "kermanshah", str(t.get(427)))

    # استان منتشرنشده نباید پوشش بدهد
    t2 = sa.template_inbound(records, counties, published_provinces={"khuzestan"})
    check("استان منتشرنشده پوشش نمی‌دهد", 425 not in t2, str(t2))

    # بدون فیلتر استان، همه شمرده می‌شوند
    t3 = sa.template_inbound(records, counties)
    check("بدون فیلتر، هر سه شهر می‌آیند", len(t3) == 3, str(len(t3)))

    # slug ناشناخته نباید خطا بدهد
    t4 = sa.template_inbound([{"wp_id": 1, "slug": "zzz", "post_type": "city"}], counties)
    check("slug ناشناخته بی‌اثر است", t4 == {}, str(t4))


def test_orphan_definition() -> None:
    """شهری که فقط کارت استان دارد، «یتیم واقعی» نیست."""
    print("\n[۳] تعریف یتیم — کارت استان کافی است")
    counties = {"ramshir": "khuzestan"}

    # رکورد بدون هیچ لینکی
    seo_ok = {"sa_seo_title": "شهرستان رامشیر — راهنمای سفر",
              "sa_seo_description": "راهنمای کامل شهرستان رامشیر در خوزستان: "
                                    "جغرافیا، مسیر دسترسی و جاذبه‌های شاخص.",
              "sa_focus_keyword": "رامشیر",
              "sa_og_title": "شهرستان رامشیر", "sa_og_description": "راهنما"}
    rec_city = {"wp_id": 284, "slug": "ramshir", "post_type": "city",
                "permalink": "/city/ramshir/", "internal_links": [],
                "word_count": 2280, "seo": dict(seo_ok), "title": "شهرستان رامشیر",
                "h1_in_body": False, "thumbnail_id": 1}
    rec_orphan = {"wp_id": 999, "slug": "atlantis", "post_type": "city",
                  "permalink": "/city/atlantis/", "internal_links": [],
                  "word_count": 800, "seo": dict(seo_ok), "title": "شهرستان آتلانتیس",
                  "h1_in_body": False, "thumbnail_id": 1}

    res = sa.audit([rec_city, rec_orphan], set(), counties)

    f1 = [f for f in res["findings"] if f["id"] == "F1"][0]
    b = f1.get("breakdown", {})

    check("breakdown ساخته شد", bool(b), str(list(f1.keys())))
    if b:
        check("body_orphan = ۲", b["body_orphan"] == 2, str(b["body_orphan"]))
        check("covered_by_template = ۱", b["covered_by_template"] == 1,
              str(b["covered_by_template"]))
        check("true_orphan = ۱", b["true_orphan"] == 1, str(b["true_orphan"]))
        check("رامشیر در فهرست پوشش‌داده‌شده است",
              "ramshir" in b["template_covered_cities"],
              str(b["template_covered_cities"]))
    check("F1 فقط ۱ مورد را یتیم می‌داند", f1["affected"] == 1, str(f1["affected"]))

    k = res["kpis"]
    check("kpis.orphans = ۱", k["orphans"] == 1, str(k["orphans"]))
    check("kpis.body_orphans = ۲", k["body_orphans"] == 2, str(k["body_orphans"]))
    check("kpis.template_covered = ۱", k["template_covered"] == 1,
          str(k["template_covered"]))


def test_template_sources_documented() -> None:
    """مسیرهای سه منبع لینک قالبی باید مستند و موجود باشند."""
    print("\n[۴] مستندبودن منابع لینک قالبی")
    check("TEMPLATE_SOURCES تعریف شده", hasattr(sa, "TEMPLATE_SOURCES"))
    check("۳ منبع ثبت شده", len(sa.TEMPLATE_SOURCES) == 3,
          str(len(getattr(sa, "TEMPLATE_SOURCES", ()))))
    for src in sa.TEMPLATE_SOURCES:
        path = src.split(":")[0]
        check(f"فایل موجود است: {Path(path).name}", Path(path).exists(), path)


def main() -> int:
    print("آزمون seo_audit.py — شمارش یتیم با احتساب لینک قالبی")
    print("=" * 62)
    test_load_counties()
    test_template_inbound()
    test_orphan_definition()
    test_template_sources_documented()
    print("\n" + "=" * 62)
    if FAILS:
        print(f"FAILED — {len(FAILS)} مورد:")
        for f in FAILS:
            print("  •", f)
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

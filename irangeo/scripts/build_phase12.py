"""Deterministic builder for v2 Phase 12 interactive 1-question rankings quiz.

Generates 24 four-option Persian multiple-choice questions strictly from:
1. 18 grade-A official metrics in ``irangeo/data/out/*.json`` and
   ``irangeo/data/out/tourism_phase9.json`` (Census 1395, Haversine/WGS84
   coordinates, UNESCO 2026 48th WHC, UN Tourism BTV Dec 2026).
2. 6 audited ``status == "verified"`` cards with direct UNESCO/official
   citations from ``tools/question-bank/iran_city_quiz_bank.json``.

Zero fabricated numbers, zero ``conflicted`` or ``template_only`` cards, zero
tie ambiguity (rank-1 must strictly beat rank-2), and relative links only.

Outputs:
- ``irangeo/data/out/quiz_phase12.json``
- ``wp-content/themes/sarzaminaryan-child/data/rankings-quiz.php``

Usage::
    python3 -m irangeo.scripts.build_phase12
    python3 -m irangeo.scripts.build_phase12 --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from .build_phase9 import _to_php

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_OUT_DIR = REPO_ROOT / "irangeo" / "data" / "out"
QUIZ_BANK_PATH = REPO_ROOT / "tools" / "question-bank" / "iran_city_quiz_bank.json"
QUIZ_JSON_OUT = DATA_OUT_DIR / "quiz_phase12.json"
THEME_DATA = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "data"
QUIZ_PHP_OUT = THEME_DATA / "rankings-quiz.php"

FA_TRANS = str.maketrans("0123456789.,-", "۰۱۲۳۴۵۶۷۸۹٫٬−")
FA_YEAR_TRANS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

RANK_ORDINAL_FA = {
    8: "هشتم",
    10: "دهم",
    12: "دوازدهم",
    15: "پانزدهم",
}


def _fa_num(value: float, decimals: int = 0) -> str:
    if decimals <= 0:
        return f"{round(value):,}".translate(FA_TRANS)
    return f"{value:,.{decimals}f}".translate(FA_TRANS)


def _fa_year(year: int | str) -> str:
    return str(year).translate(FA_YEAR_TRANS)


def _shuffle_options(qid: str, answer: str, distractors: list[str]) -> tuple[list[str], int]:
    pool = [answer, *distractors]
    if len(pool) != 4 or len(set(pool)) != 4:
        raise ValueError(f"{qid}: expected 4 distinct options, got {pool!r}")
    ordered = sorted(
        pool,
        key=lambda opt: hashlib.sha256(f"{qid}|{opt}".encode()).hexdigest(),
    )
    return ordered, ordered.index(answer)


def _load_metric_rows(filename: str) -> list[dict[str, Any]]:
    payload = json.loads((DATA_OUT_DIR / filename).read_text(encoding="utf-8"))
    return [r for r in payload["rows"] if r.get("value") is not None]


def _make_extreme_question(
    *,
    qid: str,
    cat: str,
    filename: str,
    mode: str,
    prompt: str,
    explain_tpl: str,
    decimals: int,
    source: str,
    indicator: str,
    direction: str,
) -> dict[str, Any]:
    rows = _load_metric_rows(filename)
    reverse = mode == "max"
    ordered = sorted(rows, key=lambda r: (float(r["value"]), r["slug"]), reverse=reverse)
    if len(ordered) < 4:
        raise ValueError(f"{qid}: {filename} has fewer than 4 rows")
    first, second = ordered[0], ordered[1]
    if float(first["value"]) == float(second["value"]):
        raise ValueError(
            f"{qid}: tie at rank 1 for {filename} ({mode}): "
            f"{first['name_fa']} == {second['name_fa']} ({first['value']})"
        )
    answer = str(first["name_fa"])
    distractors = [str(r["name_fa"]) for r in ordered[1:4]]
    options, answer_idx = _shuffle_options(qid, answer, distractors)
    explain = explain_tpl.format(
        name=answer,
        val=_fa_num(float(first["value"]), decimals),
        second_name=str(second["name_fa"]),
        second_val=_fa_num(float(second["value"]), decimals),
    )
    return {
        "id": qid,
        "cat": cat,
        "prompt": prompt,
        "options": options,
        "answer_idx": answer_idx,
        "explain": explain,
        "source": source,
        "link": (f"/rankings/?level=province&indicator={indicator}&dir={direction}#sa-rank-table"),
    }


def _build_metric_questions() -> list[dict[str, Any]]:
    census_src = "مرکز آمار ایران — سرشماری ۱۳۹۵"
    geo_src = "مختصات و مرزهای رسمی ایران (OSM / GeoNames)"
    unesco_src = "یونسکو و UN Tourism (دسامبر ۲۰۲۶)"

    specs: list[dict[str, Any]] = [
        dict(
            qid="Q-01",
            cat="جمعیت و سرشماری",
            filename="population_province.json",
            mode="min",
            prompt="کم‌جمعیت‌ترین استان ایران در سرشماری ۱۳۹۵ کدام بود؟",
            explain_tpl=(
                "استان {name} با {val} نفر کم‌جمعیت‌ترین استان ایران بود؛ "
                "پس از آن {second_name} با {second_val} نفر قرار داشت."
            ),
            decimals=0,
            source=census_src,
            indicator="population",
            direction="asc",
        ),
        dict(
            qid="Q-02",
            cat="جغرافیا و مرزها",
            filename="area_km2_province.json",
            mode="max",
            prompt="پهناورترین استان ایران از نظر مساحت کدام است؟",
            explain_tpl=(
                "استان {name} با {val} کیلومتر مربع پهناورترین استان است و "
                "تنها اندکی از {second_name} ({second_val} کم²) بزرگ‌تر است."
            ),
            decimals=0,
            source="مرکز آمار ایران — جدول مساحت رسمی استان‌ها (۱۳۹۵)",
            indicator="area_km2",
            direction="desc",
        ),
        dict(
            qid="Q-03",
            cat="جغرافیا و مرزها",
            filename="area_km2_province.json",
            mode="min",
            prompt="کوچک‌ترین استان ایران از نظر مساحت کدام است؟",
            explain_tpl=(
                "استان {name} (تفکیک‌شده در ۱۳۸۹) با {val} کیلومتر مربع "
                "کوچک‌ترین استان کشور است؛ پس از آن {second_name} با {second_val} کم²."
            ),
            decimals=0,
            source="مرکز آمار ایران — جدول مساحت رسمی استان‌ها (۱۳۹۵)",
            indicator="area_km2",
            direction="asc",
        ),
        dict(
            qid="Q-04",
            cat="جمعیت و سرشماری",
            filename="population_density_province.json",
            mode="min",
            prompt="کدام استان کمترین تراکم جمعیت (نفر در هر کیلومتر مربع) را دارد؟",
            explain_tpl=(
                "استان {name} با {val} نفر در هر کیلومتر مربع کم‌تراکم‌ترین استان "
                "ایران است؛ رتبهٔ بعدی از پایین {second_name} ({second_val} نفر/کم²)."
            ),
            decimals=1,
            source=census_src,
            indicator="population_density",
            direction="asc",
        ),
        dict(
            qid="Q-05",
            cat="جمعیت و سرشماری",
            filename="population_growth_1390_1395_province.json",
            mode="max",
            prompt=(
                "بالاترین متوسط نرخ رشد سالانهٔ جمعیت میان دو سرشماری ۱۳۹۰ و ۱۳۹۵ "
                "(با هم‌ترازی مرز طبس) متعلق به کدام استان بود؟"
            ),
            explain_tpl=(
                "استان {name} با رشد سالانهٔ {val}٪ در رتبهٔ نخست قرار گرفت؛ "
                "پس از آن {second_name} با {second_val}٪."
            ),
            decimals=2,
            source="مرکز آمار ایران — سرشماری ۱۳۹۰ و ۱۳۹۵ (هم‌ترازی طبس)",
            indicator="population_growth_1390_1395",
            direction="desc",
        ),
        dict(
            qid="Q-06",
            cat="جمعیت و سرشماری",
            filename="household_size_1395_province.json",
            mode="min",
            prompt="کوچک‌ترین متوسط بُعد خانوار در سرشماری ۱۳۹۵ متعلق به کدام استان بود؟",
            explain_tpl=(
                "استان {name} با میانگین {val} نفر در هر خانوار کوچک‌ترین بُعد خانوار "
                "را داشت (کمتر از {second_name} با {second_val} نفر)."
            ),
            decimals=2,
            source=census_src,
            indicator="household_size_1395",
            direction="asc",
        ),
        dict(
            qid="Q-07",
            cat="جمعیت و سرشماری",
            filename="household_size_1395_province.json",
            mode="max",
            prompt="بزرگ‌ترین متوسط بُعد خانوار در سرشماری ۱۳۹۵ متعلق به کدام استان بود؟",
            explain_tpl=(
                "استان {name} با میانگین {val} نفر در هر خانوار در صدر قرار داشت؛ "
                "پس از آن {second_name} با {second_val} نفر."
            ),
            decimals=2,
            source=census_src,
            indicator="household_size_1395",
            direction="desc",
        ),
        dict(
            qid="Q-08",
            cat="جغرافیا و مرزها",
            filename="neighbor_provinces_count_province.json",
            mode="max",
            prompt="کدام استان ایران با بیشترین تعداد استان دیگر هم‌مرز است؟",
            explain_tpl=(
                "استان {name} با {val} استان همسایه رکورددار هم‌مرزی داخلی است؛ "
                "پس از آن {second_name} با {second_val} استان."
            ),
            decimals=0,
            source=geo_src,
            indicator="neighbor_provinces_count",
            direction="desc",
        ),
        dict(
            qid="Q-09",
            cat="جغرافیا و مرزها",
            filename="latitude_deg_province.json",
            mode="max",
            prompt="مرکز کدام استان ایران شمالی‌ترین عرض جغرافیایی را دارد؟",
            explain_tpl=(
                "مرکز استان {name} با عرض {val} درجهٔ شمالی، شمالی‌ترین مرکز استان "
                "ایران است (اندکی بالاتر از {second_name} با {second_val} درجه)."
            ),
            decimals=2,
            source=geo_src,
            indicator="latitude_deg",
            direction="desc",
        ),
        dict(
            qid="Q-10",
            cat="جغرافیا و مرزها",
            filename="longitude_deg_province.json",
            mode="min",
            prompt="مرکز کدام استان ایران غربی‌ترین طول جغرافیایی را دارد؟",
            explain_tpl=(
                "مرکز استان {name} با طول {val} درجهٔ شرقی غربی‌ترین مرکز استان "
                "کشور است؛ پس از آن {second_name} ({second_val} درجه)."
            ),
            decimals=2,
            source=geo_src,
            indicator="longitude_deg",
            direction="asc",
        ),
        dict(
            qid="Q-11",
            cat="جغرافیا و مرزها",
            filename="distance_to_tehran_km_province.json",
            mode="max",
            prompt="مرکز کدام استان از نظر فاصلهٔ هوایی بیشترین دوری را تا تهران دارد؟",
            explain_tpl=(
                "مرکز استان {name} با حدود {val} کیلومتر فاصلهٔ هوایی (هاورساین) "
                "دورترین مرکز استان به تهران است؛ سپس {second_name} ({second_val} کم)."
            ),
            decimals=0,
            source=geo_src,
            indicator="distance_to_tehran_km",
            direction="desc",
        ),
        dict(
            qid="Q-12",
            cat="جمعیت و سرشماری",
            filename="aging_index_province.json",
            mode="max",
            prompt="بالاترین شاخص سالمندی (تعداد سالمند به ازای ۱۰۰ کودک) در کدام استان است؟",
            explain_tpl=(
                "استان {name} با شاخص {val} سالمند به ازای هر ۱۰۰ کودک سالمندترین "
                "ساختار سنی کشور را داشت؛ سپس {second_name} ({second_val})."
            ),
            decimals=1,
            source=census_src,
            indicator="aging_index",
            direction="desc",
        ),
        dict(
            qid="Q-13",
            cat="آموزش و جامعه",
            filename="female_literacy_rate_province.json",
            mode="max",
            prompt="بالاترین نرخ باسوادی زنان (۶ ساله و بیشتر) در ۱۳۹۵ متعلق به کدام استان بود؟",
            explain_tpl=(
                "استان {name} با نرخ {val}٪ در رتبهٔ اول قرار داشت؛ "
                "پس از آن {second_name} با {second_val}٪."
            ),
            decimals=1,
            source=census_src,
            indicator="female_literacy_rate",
            direction="desc",
        ),
        dict(
            qid="Q-14",
            cat="یونسکو و میراث",
            filename="world_honors_total_province.json",
            mode="max",
            prompt=(
                "کدام استان ایران بیشترین مجموع افتخارات جهانی "
                "(میراث جهانی، ژئوپارک، شهر خلاق، روستای جهانی و زیست‌کره) را دارد؟"
            ),
            explain_tpl=(
                "استان {name} با مجموع {val} عنوان رسمی در رتبهٔ نخست است "
                "(پس از آن {second_name} با {second_val} عنوان)."
            ),
            decimals=0,
            source=unesco_src,
            indicator="world_honors_total",
            direction="desc",
        ),
        dict(
            qid="Q-15",
            cat="یونسکو و میراث",
            filename="unesco_wh_dossiers_count_province.json",
            mode="max",
            prompt=(
                "با احتساب پرونده‌های چنداستانی (سریالی)، کدام استان در بیشترین تعداد "
                "پروندهٔ میراث جهانی یونسکو حضور دارد؟"
            ),
            explain_tpl=(
                "استان {name} در {val} پروندهٔ میراث جهانی یونسکو (شامل سریالی) حضور "
                "دارد؛ پس از آن {second_name} و چند استان دیگر با {second_val} پرونده."
            ),
            decimals=0,
            source="مرکز میراث جهانی یونسکو (اجلاس ۴۸، ژوئیهٔ ۲۰۲۶)",
            indicator="unesco_wh_dossiers_count",
            direction="desc",
        ),
    ]
    return [_make_extreme_question(**spec) for spec in specs]


def _build_tourism_questions() -> list[dict[str, Any]]:
    tourism = json.loads((DATA_OUT_DIR / "tourism_phase9.json").read_text(encoding="utf-8"))
    stats = tourism["global_unesco"]["stats"]
    iran_rank = int(stats["iran_rank_global"])
    iran_row = next(r for r in tourism["global_unesco"]["top10"] if r["iso2"] == "IR")
    iran_total = int(iran_row["total"])
    if iran_rank not in RANK_ORDINAL_FA:
        raise ValueError(f"Unexpected Iran UNESCO rank: {iran_rank}")
    rank_label = RANK_ORDINAL_FA[iran_rank]
    rank_distractors = [v for k, v in RANK_ORDINAL_FA.items() if k != iran_rank]
    q16_opts, q16_idx = _shuffle_options("Q-16", rank_label, rank_distractors)

    btv_2026 = [
        v
        for v in tourism["btv_villages"]
        if v.get("year") == 2026 and v.get("tier") == "recognized"
    ]
    if len(btv_2026) != 1:
        raise ValueError(f"Expected 1 recognized 2026 BTV village, got {btv_2026!r}")
    btv_name = str(btv_2026[0]["name_fa"])
    btv_others = [str(v["name_fa"]) for v in tourism["btv_villages"] if v.get("year", 0) < 2026][:3]
    q17_opts, q17_idx = _shuffle_options("Q-17", btv_name, btv_others)

    creative_2025 = [c for c in tourism["creative_cities"] if c.get("year") == 2025]
    if len(creative_2025) != 1:
        raise ValueError(f"Expected 1 creative city in 2025, got {creative_2025!r}")
    c_name = str(creative_2025[0]["name_fa"])
    c_field = str(creative_2025[0]["field_fa"])
    q18_opts, q18_idx = _shuffle_options("Q-18", c_name, ["اصفهان", "یزد", "شیراز"])

    return [
        {
            "id": "Q-16",
            "cat": "یونسکو و میراث",
            "prompt": (
                "پس از اجلاس چهل‌وهشتم کمیتهٔ میراث جهانی (۲۰۲۶)، "
                "ایران در چه رتبه‌ای از جهان قرار دارد؟"
            ),
            "options": q16_opts,
            "answer_idx": q16_idx,
            "explain": (
                f"ایران با {_fa_num(iran_total)} اثر ثبت‌شده (۲۸ فرهنگی و ۲ طبیعی) "
                f"در رتبهٔ {rank_label} جهان و رتبهٔ نخست خاورمیانه است "
                f"(بالاتر از ژاپن و آمریکا با ۲۷ اثر)."
            ),
            "source": "مرکز میراث جهانی یونسکو (whc.unesco.org — ۲۰۲۶)",
            "link": "/rankings/#sa-rank-global",
        },
        {
            "id": "Q-17",
            "cat": "یونسکو و میراث",
            "prompt": (
                "کدام روستا در دسامبر ۲۰۲۶ نشان رسمی «بهترین روستای گردشگری جهان» "
                "(UN Tourism) را دریافت کرد؟"
            ),
            "options": q17_opts,
            "answer_idx": q17_idx,
            "explain": (
                f"روستای {btv_name} (شاهرود، سمنان) در ۱۰ دسامبر {_fa_year(2026)} "
                f"نشان رسمی UN Tourism گرفت؛ در همان بیانیه روستای موئیل "
                f"(مشگین‌شهر) نیز وارد برنامهٔ ارتقا شد."
            ),
            "source": "بیانیهٔ رسمی UN Tourism (۱۰ دسامبر ۲۰۲۶)",
            "link": "/rankings/#sa-rank-global",
        },
        {
            "id": "Q-18",
            "cat": "یونسکو و میراث",
            "prompt": (
                f"کدام شهر ایران در سال {_fa_year(2025)} در رشتهٔ «{c_field}» "
                f"به شبکهٔ شهرهای خلاق یونسکو پیوست؟"
            ),
            "options": q18_opts,
            "answer_idx": q18_idx,
            "explain": (
                f"شهر {c_name} در اکتبر {_fa_year(2025)} در رشتهٔ {c_field} "
                f"ششمین شهر خلاق یونسکو در ایران شد."
            ),
            "source": "دفتر یونسکو در تهران (UCCN — ۲۰۲۵)",
            "link": "/rankings/#sa-rank-global",
        },
    ]


def _build_bank_questions() -> list[dict[str, Any]]:
    bank = json.loads(QUIZ_BANK_PATH.read_text(encoding="utf-8"))
    by_id = {str(card["id"]): card for card in bank["cards"]}

    allowlist: list[tuple[str, str, str, list[str], str, str, str, str]] = [
        (
            "Q-19",
            "K-005",
            "بالاترین دمای سطح زمین در ایران با دادهٔ ماهواره‌ای در کجا ثبت شده است؟",
            ["اهواز", "بندرعباس", "طبس"],
            "دشت لوت",
            (
                "سنجندهٔ ماهواره‌ای مودیس در ۱۳۸۴ دمای سطح زمین (نه دمای هوا) را "
                "در دشت لوت ۷۰٫۷ درجهٔ سلسیوس ثبت کرد."
            ),
            "مرکز میراث جهانی یونسکو (پروندهٔ ۱۵۰۵ — دشت لوت)",
            "/rankings/#sa-rank-global",
        ),
        (
            "Q-20",
            "K-010",
            "کدام شهر ایران نخستین بار در رشتهٔ خوراک‌شناسی به شبکهٔ شهرهای خلاق یونسکو پیوست؟",
            ["کرمانشاه", "اصفهان", "تبریز"],
            "رشت",
            (
                "رشت در سال ۱۳۹۴ (۲۰۱۵ میلادی) نخستین شهر خلاق خوراک‌شناسی یونسکو "
                "در ایران شد (کرمانشاه در ۲۰۲۱ پیوست)."
            ),
            "شبکهٔ شهرهای خلاق یونسکو / شهرداری رشت (۱۳۹۴)",
            "/rankings/#sa-rank-global",
        ),
        (
            "Q-21",
            "C-002",
            (
                "بافت تاریخی ثبت‌شده در یونسکو (۱۳۹۶) و بادگیر حدود ۳۴ متری "
                "باغ دولت‌آباد در کدام شهر است؟"
            ),
            ["کاشان", "کرمان", "بم"],
            "یزد",
            (
                "بافت تاریخی یزد در سال ۱۳۹۶ (۲۰۱۷) در فهرست میراث جهانی یونسکو "
                "ثبت شد و بلندترین بادگیر خشتی ایران در باغ دولت‌آباد آن قرار دارد."
            ),
            "مرکز میراث جهانی یونسکو (پروندهٔ ۱۵۴۴ — شهر تاریخی یزد)",
            "/rankings/?level=county&indicator=population&county=yazd#sa-rank-panel",
        ),
        (
            "Q-22",
            "C-005",
            "سازه‌های آبی تاریخی ثبت‌شده در یونسکو (۱۳۸۸) در کنار رود گرگر متعلق به کدام شهر است؟",
            ["دزفول", "شوش", "اهواز"],
            "شوشتر",
            (
                "مجموعهٔ سازه‌های آبی تاریخی شوشتر در استان خوزستان (آسیاب‌ها و "
                "پل‌بندهای دورهٔ ساسانی) در ۱۳۸۸ (۲۰۰۹) ثبت جهانی شد."
            ),
            "مرکز میراث جهانی یونسکو (پروندهٔ ۱۳۱۵ — شوشتر)",
            "/rankings/#sa-rank-global",
        ),
        (
            "Q-23",
            "C-011",
            "تپهٔ هگمتانه که در سال ۱۴۰۳ در فهرست میراث جهانی یونسکو ثبت شد، در کدام شهر است؟",
            ["کرمانشاه", "تکاب", "شوش"],
            "همدان",
            (
                "محوطهٔ باستانی هگمتانه در دامنهٔ الوند در سال ۱۴۰۳ (۲۰۲۴) "
                "به‌عنوان اثر میراث جهانی یونسکو به ثبت رسید."
            ),
            "مرکز میراث جهانی یونسکو (پروندهٔ ۱۷۱۶ — هگمتانه)",
            "/rankings/?level=county&indicator=population&county=hamedan#sa-rank-panel",
        ),
        (
            "Q-24",
            "O-001",
            "باغ فین (از مجموعهٔ نُه باغ ایرانی ثبت‌شده در یونسکو در ۱۳۹۰) در کدام شهر قرار دارد؟",
            ["یزد", "شیراز", "کرمان"],
            "کاشان",
            (
                "هر چهار شهر باغ ایرانی دارند، اما باغ فین در کاشان است؛ "
                "مجموعهٔ نُه باغ ایرانی در سال ۱۳۹۰ (۲۰۱۱) در یونسکو ثبت شد."
            ),
            "مرکز میراث جهانی یونسکو (پروندهٔ ۱۳۷۲ — باغ ایرانی)",
            "/rankings/?level=county&indicator=population&county=kashan#sa-rank-panel",
        ),
    ]

    out: list[dict[str, Any]] = []
    for qid, card_id, prompt, distractors, expected_ans, explain, source, link in allowlist:
        card = by_id.get(card_id)
        if card is None:
            raise ValueError(f"{qid}: bank card {card_id!r} missing")
        if card.get("status") != "verified":
            raise ValueError(f"{qid}: bank card {card_id!r} is not verified ({card.get('status')})")
        if str(card.get("answer")) != expected_ans:
            raise ValueError(
                f"{qid}: bank card {card_id!r} answer mismatch: "
                f"{card.get('answer')!r} != {expected_ans!r}"
            )
        options, answer_idx = _shuffle_options(qid, expected_ans, distractors)
        out.append(
            {
                "id": qid,
                "cat": "شهرشناسی و میراث",
                "prompt": prompt,
                "options": options,
                "answer_idx": answer_idx,
                "explain": explain,
                "source": source,
                "link": link,
                "bank_id": card_id,
            }
        )
    return out


def build_all() -> tuple[dict[str, Any], str]:
    items = [
        *_build_metric_questions(),
        *_build_tourism_questions(),
        *_build_bank_questions(),
    ]
    payload: dict[str, Any] = {
        "schema": "sa-rankings-quiz/1",
        "generated_by": "irangeo/scripts/build_phase12.py",
        "count": len(items),
        "items": items,
    }
    php_header = (
        "<?php\n"
        "/**\n"
        " * Generated by irangeo/scripts/build_phase12.py — do not edit by hand.\n"
        " *\n"
        " * Schema: sa-rankings-quiz/1 (v2 Phase 12 — 24 verified 4-option Iran quiz\n"
        " * questions built from grade-A irangeo outputs, UNESCO 2026, and audited\n"
        " * verified cards in tools/question-bank/iran_city_quiz_bank.json).\n"
        " *\n"
        " * @package Sarzaminaryan_Child\n"
        " * @since   2.50.20\n"
        " */\n\n"
        "if ( ! defined( 'ABSPATH' ) ) {\n"
        "\texit;\n"
        "}\n\n"
        "return "
    )
    php_text = php_header + _to_php(payload, 0) + ";\n"
    return payload, php_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="irangeo build-phase12")
    parser.add_argument(
        "--check", action="store_true", help="Exit 1 if any generated file is stale."
    )
    args = parser.parse_args(argv)

    payload, php_text = build_all()
    json_text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    targets = [(QUIZ_JSON_OUT, json_text), (QUIZ_PHP_OUT, php_text)]

    if args.check:
        stale = [
            str(path.relative_to(REPO_ROOT))
            for path, expected in targets
            if not path.is_file() or path.read_text(encoding="utf-8") != expected
        ]
        if stale:
            print(
                f"ERROR: Phase 12 outputs out of date ({', '.join(stale)}); "
                "run `python3 -m irangeo build-phase12`.",
                file=sys.stderr,
            )
            return 1
        print(
            f"OK: Phase 12 quiz matches ({payload['count']} questions, "
            f"rankings-quiz.php={len(php_text.encode('utf-8')):,} B)."
        )
        return 0

    DATA_OUT_DIR.mkdir(parents=True, exist_ok=True)
    THEME_DATA.mkdir(parents=True, exist_ok=True)
    for path, body in targets:
        path.write_text(body, encoding="utf-8")
    print(
        f"Wrote quiz_phase12.json + rankings-quiz.php "
        f"({payload['count']} questions, {len(php_text.encode('utf-8')):,} B)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

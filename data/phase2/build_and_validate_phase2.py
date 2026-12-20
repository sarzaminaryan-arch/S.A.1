#!/usr/bin/env python3
"""فاز ۲ — محاسبه تاریخ میلادی، تولید CSV و اعتبارسنجی خروجی."""

import csv
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
JSON_PATH = BASE / "modern_cities_phase2.json"
CSV_PATH = BASE / "modern_cities_phase2.csv"
REPORT_PATH = BASE / "phase2_validation_report.json"

VALID_CONFIDENCE = {"low", "medium", "high"}
VALID_TYPES = {"شهر", "شهرداری", "شهر جدید", "تفکیک شهرستانی"}
SHAMSI_MIN, SHAMSI_MAX = 1280, 1404  # بازه مجاز سال شمسی دوره معاصر

CSV_COLUMNS = [
    "city",
    "province",
    "county",
    "establishment_year_shamsi",
    "establishment_year_gregorian",
    "establishment_type",
    "separated_from",
    "date_confidence",
    "source",
    "notes",
]


def to_fa(n: int) -> str:
    digits = str(n)
    table = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
    return digits.translate(table)


def gregorian_range(shamsi: int) -> str:
    """سال شمسی s تقریباً با بازه [s+621، s+622] میلادی هم‌پوشانی دارد."""
    return f"~{shamsi + 621}-{shamsi + 622} میلادی"


def main() -> int:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    records = data["records"]

    # --- محاسبه و درج تاریخ میلادی + مرتب‌سازی ---
    for r in records:
        ys = r.get("establishment_year_shamsi")
        r["establishment_year_gregorian"] = gregorian_range(ys) if isinstance(ys, int) else None
    records.sort(
        key=lambda r: (
            r["establishment_year_shamsi"] is None,
            r["establishment_year_shamsi"] or 0,
            r["city"],
        )
    )
    data["records"] = records
    JSON_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # --- تولید CSV ---
    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for r in records:
            ys = r.get("establishment_year_shamsi")
            writer.writerow(
                {
                    "city": r["city"],
                    "province": r["province"],
                    "county": r.get("county") or "",
                    "establishment_year_shamsi": "" if ys is None else to_fa(ys),
                    "establishment_year_gregorian": r.get("establishment_year_gregorian") or "",
                    "establishment_type": r["establishment_type"],
                    "separated_from": r.get("separated_from") or "",
                    "date_confidence": r["date_confidence"],
                    "source": r["source"],
                    "notes": r.get("notes") or "",
                }
            )

    # --- اعتبارسنجی ---
    total = len(records)
    errors = []
    warnings = []

    with_source = [r for r in records if r.get("source") and str(r["source"]).strip()]
    source_ratio = len(with_source) / total if total else 0.0
    if source_ratio < 0.80:
        errors.append(f"پوشش منبع {source_ratio:.0%} است و کمتر از حداقل ۸۰٪ است.")

    two_src = [r for r in records if len(r.get("sources") or []) >= 2]
    two_src_ratio = len(two_src) / total if total else 0.0

    no_date = [r for r in records if r.get("establishment_year_shamsi") is None]
    with_date = [r for r in records if isinstance(r.get("establishment_year_shamsi"), int)]

    seen = set()
    for r in records:
        cid = f"{r['city']} ({r.get('county') or '-'})"
        if not r.get("sources") or not r["sources"]:
            errors.append(f"{cid}: فاقد منبع است.")
        ys = r.get("establishment_year_shamsi")
        if ys is not None:
            if not isinstance(ys, int) or not (SHAMSI_MIN <= ys <= SHAMSI_MAX):
                errors.append(f"{cid}: سال شمسی نامعتبر: {ys!r}")
            if r.get("establishment_year_gregorian") != gregorian_range(ys):
                errors.append(f"{cid}: تاریخ میلادی با شمسی نمی‌خواند")
        if r["establishment_type"] not in VALID_TYPES:
            errors.append(f"{cid}: establishment_type نامعتبر: {r['establishment_type']!r}")
        if r["date_confidence"] not in VALID_CONFIDENCE:
            errors.append(f"{cid}: date_confidence نامعتبر: {r['date_confidence']!r}")
        key = (r["city"], r.get("county"))
        if key in seen:
            errors.append(f"{cid}: رکورد تکراری")
        seen.add(key)
        if r["establishment_type"] == "تفکیک شهرستانی" and not r.get("separated_from"):
            warnings.append(f"{cid}: تفکیک شهرستانی بدون شهر مادر (separated_from خالی)")
        if ys is None and r["date_confidence"] != "low":
            warnings.append(f"{cid}: بدون تاریخ دقیق اما date_confidence غیر از low")

    sep_records = [r for r in records if r["establishment_type"] == "تفکیک شهرستانی"]
    sep_with_from = [r for r in sep_records if r.get("separated_from")]
    new_towns = [r for r in records if r["establishment_type"] == "شهر جدید"]

    report = {
        "phase": "2",
        "checked_at": "2026-12-20",
        "total_records": total,
        "checks": {
            "source_coverage": {
                "ratio": round(source_ratio, 4),
                "threshold": 0.80,
                "passed": source_ratio >= 0.80,
                "detail": f"{len(with_source)}/{total} رکورد منبع مشخص دارند",
            },
            "shamsi_year_range": {
                "passed": not any("سال شمسی نامعتبر" in e for e in errors),
                "detail": f"{len(with_date)}/{total} رکورد دارای سال شمسی در بازه {SHAMSI_MIN}-{SHAMSI_MAX}",
            },
            "gregorian_consistency": {
                "passed": not any("میلادی" in e for e in errors),
                "detail": "سال میلادی به‌صورت خودکار = بازه [شمسی+۶۲۱، شمسی+۶۲۲]",
            },
            "establishment_type_values": {
                "passed": not any("establishment_type" in e for e in errors),
                "detail": "مقادیر مجاز: شهر | شهرداری | شهر جدید | تفکیک شهرستانی",
            },
            "no_duplicate_records": {
                "passed": not any("تکراری" in e for e in errors),
                "detail": "یکتایی بر پایه (شهر، شهرستان)",
            },
        },
        "metrics": {
            "source_coverage_pct": round(source_ratio * 100, 1),
            "two_sources_pct": round(two_src_ratio * 100, 1),
            "records_with_exact_date": len(with_date),
            "records_without_exact_date": len(no_date),
            "cities_without_exact_date": [
                {"city": r["city"], "province": r["province"], "source": r["source"]}
                for r in no_date
            ],
            "separation_records": len(sep_records),
            "separation_records_with_separated_from": len(sep_with_from),
            "new_town_records": len(new_towns),
            "by_type": {
                t: sum(1 for r in records if r["establishment_type"] == t)
                for t in sorted(VALID_TYPES)
            },
            "by_confidence": {
                c: sum(1 for r in records if r["date_confidence"] == c)
                for c in ["high", "medium", "low"]
            },
        },
        "source_notes": [
            "mpob.ir و imo.org.ir از این محیط قابل دسترسی نبودند (خطای fetch)؛ ردیف‌های ارائه‌شده توسط کاربر از این منابع با برچسب منبع ثبت شدند.",
            "اختلاف‌های شناسایی‌شده: بندر دیلم (۱۳۳۶/۱۳۳۷)، آستانه (۱۳۵۵/۱۳۵۹)، پاکدشت (۱۳۷۶/۱۳۷۹)، پردیس (۱۳۶۸/۱۳۸۴)، تبریز (۱۲۸۶/۱۲۹۶).",
            "در جدول ویکی‌پدیای استان ایلام ستون سال شهر شدن برای همه ۲۷ شهر خالی است؛ در جدول لرستان دست‌کم ۷ شهر (از جمله بروجرد و معمولان) بدون تاریخ‌اند.",
        ],
        "errors": errors,
        "warnings": warnings,
        "result": "PASS" if not errors else "FAIL",
    }
    REPORT_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # --- خلاصه ---
    print(f"records: {total}")
    print(f"csv: {CSV_PATH.name} ({CSV_PATH.stat().st_size} bytes)")
    print(f"source coverage: {source_ratio:.0%} (threshold 80%) -> {'OK' if source_ratio >= 0.80 else 'FAIL'}")
    print(f"two-source:      {two_src_ratio:.0%}")
    print(f"exact date:      {len(with_date)}/{total} | without date: {len(no_date)} -> "
          + ", ".join(r['city'] for r in no_date))
    print(f"types: {report['metrics']['by_type']}")
    print(f"confidence: {report['metrics']['by_confidence']}")
    for e in errors:
        print(f"ERROR: {e}")
    for w in warnings:
        print(f"WARN:  {w}")
    print(f"result: {report['result']}")
    return 0 if report["result"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

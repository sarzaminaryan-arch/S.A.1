#!/usr/bin/env python3
"""فاز ۱ — تبدیل JSON به CSV و اعتبارسنجی خروجی."""

import csv
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
JSON_PATH = BASE / "ancient_cities_phase1.json"
CSV_PATH = BASE / "ancient_cities_phase1.csv"
REPORT_PATH = BASE / "phase1_validation_report.json"

VALID_CONFIDENCE = {"low", "medium", "high"}
# الگوی معتبر برای تاریخ تقریبی/تاریخی
DATE_PATTERN = re.compile(
    r"(پیش از میلاد|میلادی|قرن|سده|هزاره|دوره|[۰-۹]{4}\s*پیش از میلاد)"
)
SHAMSI_YEAR = re.compile(r"^(12[0-9]{2}|13[0-9]{2}|14[0-2][0-9])$")
SHAMSI_YEAR_FA = re.compile(r"^[۱۲۳][۰-۹]{3}$")

CSV_COLUMNS = [
    "city",
    "province",
    "founding_date_approx",
    "founding_year_shamsi",
    "founding_year_numeric",
    "date_confidence",
    "source",
    "sources",
    "alternative_dates",
    "notes",
]


def main() -> int:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    records = data["records"]

    # --- تولید CSV ---
    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for r in records:
            writer.writerow(
                {
                    "city": r["city"],
                    "province": r["province"],
                    "founding_date_approx": r["founding_date_approx"],
                    "founding_year_shamsi": "" if r["founding_year_shamsi"] is None else r["founding_year_shamsi"],
                    "founding_year_numeric": "" if r["founding_year_numeric"] is None else r["founding_year_numeric"],
                    "date_confidence": r["date_confidence"],
                    "source": r["source"],
                    "sources": " | ".join(r["sources"]),
                    "alternative_dates": " | ".join(r["alternative_dates"]),
                    "notes": r["notes"],
                }
            )

    # --- اعتبارسنجی ---
    total = len(records)
    errors = []
    warnings = []

    with_source = [r for r in records if r.get("source") and r["source"].strip()]
    source_ratio = len(with_source) / total if total else 0.0

    if source_ratio < 0.80:
        errors.append(
            f"پوشش منبع {source_ratio:.0%} است و کمتر از حداقل ۸۰٪ است."
        )

    date_ok = 0
    for r in records:
        cid = r["city"]
        if not r.get("sources") or len(r["sources"]) < 2:
            errors.append(f"{cid}: کمتر از دو منبع مستقل ثبت شده (قاعده تکمیل).")
        if r["date_confidence"] not in VALID_CONFIDENCE:
            errors.append(f"{cid}: date_confidence نامعتبر: {r['date_confidence']!r}")
        approx = r.get("founding_date_approx") or ""
        if DATE_PATTERN.search(approx):
            date_ok += 1
        else:
            errors.append(f"{cid}: فرمت تاریخ تقریبی نامعتبر: {approx!r}")
        # سال شمسی: یا null است یا باید در بازه معتبر باشد
        ys = r.get("founding_year_shamsi")
        if ys is not None and not (
            (isinstance(ys, int) and SHAMSI_YEAR.match(str(ys)))
            or (isinstance(ys, str) and SHAMSI_YEAR_FA.match(ys))
        ):
            errors.append(f"{cid}: founding_year_shamsi نامعتبر: {ys!r}")
        # اختلاف منابع باید ثبت شده باشد اگر confidence پایین است
        if r["date_confidence"] == "low" and not r.get("alternative_dates"):
            warnings.append(f"{cid}: تاریخ با confidence=low ولی بدون alternative_dates")

    date_ratio = date_ok / total if total else 0.0

    report = {
        "phase": "1",
        "checked_at": "2026-12-20",
        "total_records": total,
        "checks": {
            "source_coverage": {
                "ratio": round(source_ratio, 4),
                "threshold": 0.80,
                "passed": source_ratio >= 0.80,
                "detail": f"{len(with_source)}/{total} رکورد منبع مشخص دارند",
            },
            "date_format": {
                "ratio": round(date_ratio, 4),
                "threshold": 0.80,
                "passed": date_ratio >= 0.80,
                "detail": f"{date_ok}/{total} تاریخ در فرمت تقریبی/تاریخی معتبر ثبت شده",
            },
            "confidence_values": {
                "passed": not any("date_confidence" in e for e in errors),
                "detail": "مقادیر مجاز: low | medium | high",
            },
            "two_sources_per_record": {
                "passed": not any("دو منبع" in e for e in errors),
                "detail": "قاعده تکمیل: حداقل دو منبع مستقل برای هر شهر",
            },
            "shamsi_year_policy": {
                "passed": not any("founding_year_shamsi" in e for e in errors),
                "detail": "همه رکوردها پیش از تقویم جلالی‌اند؛ founding_year_shamsi=null",
            },
        },
        "errors": errors,
        "warnings": warnings,
        "result": "PASS" if not errors else "FAIL",
    }
    REPORT_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # --- خلاصه در stdout ---
    print(f"records: {total}")
    print(f"csv: {CSV_PATH.name} ({CSV_PATH.stat().st_size} bytes)")
    print(f"source coverage: {source_ratio:.0%} (threshold 80%) -> {'OK' if source_ratio >= 0.80 else 'FAIL'}")
    print(f"date format:     {date_ratio:.0%} (threshold 80%) -> {'OK' if date_ratio >= 0.80 else 'FAIL'}")
    for e in errors:
        print(f"ERROR: {e}")
    for w in warnings:
        print(f"WARN:  {w}")
    print(f"result: {report['result']}")
    return 0 if report["result"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""ساخت و اعتبارسنجی داده‌های فاز ۳ — شهرهای جدید و تازه‌تأسیس.

ورودی : new_cities_phase3.json (پوشه کناری این اسکریپت)
خروجی : new_cities_phase3.csv
        phase3_validation_report.json
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "new_cities_phase3.json"
CSV_OUT = HERE / "new_cities_phase3.csv"
REPORT_OUT = HERE / "phase3_validation_report.json"

MIN_COVERAGE = 80.0
YEAR_MIN, YEAR_MAX = 1370, 1404  # دامنه فاز ۳: از ۱۳۷۰ تا امروز
TYPE_VALUES = {"شهر جدید", "شهر جدید مرزی", "شهر جدید ساحلی", "شهر"}
STATUS_VALUES = {"تأسیس‌شده", "در حال ایجاد"}
CONF_VALUES = {"high", "medium", "low"}
REQUIRED_FIELDS = (
    "city", "province", "county", "establishment_year_shamsi",
    "establishment_type", "status", "date_confidence", "source", "notes",
)
SHIRAZ_DIGITS = "۰۱۲۳۴۵۶۷۸۹"


def to_shamsi(n: int) -> str:
    return "".join(SHIRAZ_DIGITS[int(d)] for d in str(n))


def to_ascii(s: str) -> str:
    return "".join(
        str(SHIRAZ_DIGITS.index(ch)) if ch in SHIRAZ_DIGITS else ch for ch in s
    )


def gregorian(year: int) -> str:
    return f"~{year + 621}-{year + 622} میلادی"


def main() -> int:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    records = data["records"]
    n = len(records)
    warnings: list[str] = []

    # ---------- 1) پوشش منبع ----------
    sourced = [r for r in records if r.get("source")]
    coverage = 100.0 * len(sourced) / n if n else 0.0

    # ---------- 2) قواعد صحت رکورد ----------
    rule_errors: list[str] = []
    for i, r in enumerate(records, 1):
        tag = f"[{i}] {r.get('city', '?')}"
        for f in REQUIRED_FIELDS:
            if f not in r:
                rule_errors.append(f"{tag}: فیلد الزامی «{f}» غایب است")
        y = r.get("establishment_year_shamsi")
        conf = r.get("date_confidence")
        # قانون کاربر: بدون تاریخ دقیق ⇒ حتماً low
        if y is None and conf != "low":
            rule_errors.append(
                f"{tag}: سال null است اما date_confidence={conf!r} (باید 'low' باشد)"
            )
        # قانون دامنه فاز ۳: فقط سال‌های ۱۳۷۰ به بعد
        if y is not None:
            if not isinstance(y, int) or not (YEAR_MIN <= y <= YEAR_MAX):
                rule_errors.append(
                    f"{tag}: سال {y!r} خارج از دامنه {YEAR_MIN}-{YEAR_MAX} است"
                )
        if conf not in CONF_VALUES:
            rule_errors.append(f"{tag}: date_confidence نامعتبر: {conf!r}")
        if r.get("establishment_type") not in TYPE_VALUES:
            rule_errors.append(
                f"{tag}: establishment_type نامعتبر: {r.get('establishment_type')!r}"
            )
        if r.get("status") not in STATUS_VALUES:
            rule_errors.append(f"{tag}: status نامعتبر: {r.get('status')!r}")
        # وضعیت «در حال ایجاد» معمولاً سال ندارد — اگر داشت هشدار بده
        if r.get("status") == "در حال ایجاد" and y is not None:
            warnings.append(f"{tag}: شهر در حال ایجاد است اما سال تأسیس دارد ({y})")

    # ---------- 3) سرایت خودکار میلادی سپس ناهمخوانی رقوم ----------
    for r in records:
        y = r.get("establishment_year_shamsi")
        r["establishment_year_gregorian"] = gregorian(y) if y is not None else None

    greg_errors: list[str] = []
    for i, r in enumerate(records, 1):
        y = r.get("establishment_year_shamsi")
        g = r.get("establishment_year_gregorian")
        if y is None:
            if g is not None:
                greg_errors.append(f"[{i}] {r['city']}: شمسی null ولی میلادی '{g}'")
            continue
        expected = gregorian(y)
        if g != expected:
            greg_errors.append(
                f"[{i}] {r['city']}: میلادی '{g}' باید '{expected}' می‌بود"
            )

    # ---------- 4) تکراری و خالی ----------
    dup_errors: list[str] = []
    seen: set[tuple] = set()
    for r in records:
        key = (r["city"], r.get("county"))
        if key in seen:
            dup_errors.append(f"رکورد تکراری: {r['city']} / {r.get('county')}")
        seen.add(key)

    empty_errors: list[str] = []
    for i, r in enumerate(records, 1):
        if not r.get("city") or not r.get("province"):
            empty_errors.append(f"[{i}] نام شهر یا استان خالی است")
        if not r.get("sources"):
            empty_errors.append(f"[{i}] {r.get('city')}: فهرست sources خالی است")

    # ---------- 5) آمار ----------
    null_year = [r["city"] for r in records if r.get("establishment_year_shamsi") is None]
    by_status = Counter(r["status"] for r in records)
    by_type = Counter(r["establishment_type"] for r in records)
    by_conf = Counter(r["date_confidence"] for r in records)
    multi_source = sum(1 for r in records if len(r.get("sources", [])) >= 2)
    years = [
        r["establishment_year_shamsi"]
        for r in records
        if r.get("establishment_year_shamsi") is not None
    ]

    # ---------- 7) CSV ----------
    fields = [
        "city", "province", "county", "establishment_year_shamsi",
        "establishment_year_gregorian", "establishment_type", "status",
        "date_confidence", "source", "notes",
    ]
    with CSV_OUT.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in records:
            row = {k: r.get(k) for k in fields}
            y = row["establishment_year_shamsi"]
            if y is not None:
                row["establishment_year_shamsi"] = to_shamsi(y)
            w.writerow(row)

    # ---------- 8) گزارش ----------
    passed = (
        coverage >= MIN_COVERAGE
        and not rule_errors
        and not greg_errors
        and not dup_errors
        and not empty_errors
    )
    report = {
        "phase": 3,
        "result": "PASS" if passed else "FAIL",
        "records_total": n,
        "source_coverage_percent": round(coverage, 1),
        "source_coverage_required": MIN_COVERAGE,
        "records_without_exact_date": len(null_year),
        "records_without_exact_date_list": null_year,
        "year_range_shamsi": [min(years), max(years)] if years else None,
        "by_status": dict(by_status),
        "by_establishment_type": dict(by_type),
        "by_date_confidence": dict(by_conf),
        "two_source_records": multi_source,
        "two_source_percent": round(100.0 * multi_source / n, 1) if n else 0.0,
        "rule_errors": rule_errors,
        "gregorian_errors": greg_errors,
        "duplicate_errors": dup_errors,
        "empty_errors": empty_errors,
        "warnings": warnings,
        "csv": CSV_OUT.name,
    }
    REPORT_OUT.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # ---------- خروجی کنسول ----------
    print(f"records={n}  coverage={coverage:.1f}%  "
          f"status={dict(by_status)}")
    print(f"without_exact_date={len(null_year)}: {null_year}")
    print(f"year_range={report['year_range_shamsi']}  "
          f"two_source={multi_source} ({report['two_source_percent']}%)")
    print(f"csv={CSV_OUT.name}  report={REPORT_OUT.name}")
    for label, errs in (
        ("RULE", rule_errors), ("GREG", greg_errors),
        ("DUP", dup_errors), ("EMPTY", empty_errors), ("WARN", warnings),
    ):
        for e in errs:
            print(f"  [{label}] {e}")
    print(f"RESULT: {report['result']}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

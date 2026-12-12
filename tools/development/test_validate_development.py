#!/usr/bin/env python3
"""Regression tests for the development-run validator.

Run: python3 tools/development/test_validate_development.py
No WordPress, no network, no third-party packages.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from validate_development import validate_run  # noqa: E402

ROOT = HERE.parents[1]
SKELETON = ROOT / "docs" / "development" / "tehran" / "dry-run-tehran.json"

PASS = 0
FAIL = 0


def check(name: str, condition: bool, detail: str = "") -> None:
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"PASS  {name}")
    else:
        FAIL += 1
        print(f"FAIL  {name}  {detail}")


def base() -> dict:
    return json.loads(SKELETON.read_text(encoding="utf-8"))


def add_source(data: dict, sid: str = "src-1", outlet: str = "ostandari", stype: str = "primary") -> None:
    data["sources"].append(
        {
            "id": sid,
            "publisher": "نمونهٔ ناشر",
            "title": "نمونهٔ سند",
            "type": stype,
            "outlet": outlet,
            "url": "https://example.invalid/doc",
        }
    )


def add_sources(data: dict) -> None:
    """One official source and one provincial news agency: the minimum for the coverage gate."""
    add_source(data, "src-1", outlet="ostandari", stype="primary")
    add_source(data, "src-2", outlet="irna", stype="news")


def gate_evidence() -> dict:
    return {
        "approval": {
            "documented": True,
            "doc_type": "budget_attachment",
            "evidence": [{"source": "src-1", "quote_span": "ردیف اعتباری پروژه در پیوست بودجهٔ ۱۴۰۳ آمده است.", "year": 1403}],
        },
        "execution": {
            "documented": True,
            "signals": ["contractor_awarded"],
            "contractor": "شرکت نمونه",
            "evidence": [{"source": "src-1", "quote_span": "پیمانکار پروژه در بهمن ۱۴۰۳ انتخاب و کارگاه تجهیز شد.", "year": 1403}],
        },
        "coverage": {
            "documented": True,
            "report_count": 2,
            "last_report_year": 1405,
            "evidence": [
                {"source": "src-1", "quote_span": "استاندار در بازدید میدانی از پیشرفت پروژه بازدید کرد.", "year": 1405},
                {"source": "src-2", "quote_span": "خبرگزاری استان گزارش پیشرفت پروژه را منتشر کرد.", "year": 1405},
            ],
        },
    }


def use_block(**over) -> dict:
    block = {
        "state": "under_construction",
        "as_of": "2026-11-20",
        "why": "کارگاه فعال است و پروژه هنوز به بهره‌برداری نرسیده است.",
        "source": "src-1",
        "last_report_year": 1405,
    }
    block.update(over)
    return block


def indicator(**over) -> dict:
    item = {
        "kind": "indicator",
        "id": "ind-1",
        "domain": "health",
        "value": 2.1,
        "unit": "تخت",
        "year": 1402,
        "jurisdiction": "province",
        "sources": ["src-1"],
        "verification": "primary_document",
        "confidence": "A",
        "quote_span": "شمار تخت‌های بیمارستانی استان در سال ۱۴۰۲ برابر ۲٫۱ در هر ۱۰۰ هزار نفر بود.",
    }
    item.update(over)
    return item


def project(**over) -> dict:
    item = {
        "kind": "project",
        "id": "prj-1",
        "title": "نمونهٔ پروژه",
        "category": "health",
        "status": "in_progress",
        "county": "tehran-city",
        "place": "تهران، محور نمونه، کیلومتر ۳",
        "start_year": 1400,
        "initial_end_year": 1404,
        "progress_percent": 40,
        "progress_as_of": "1404-06-31",
        "sources": ["src-1"],
        "verification": "official_statement",
        "confidence": "B",
        "quote_span": "مدیر اجرایی در بهمن ۱۴۰۴ پیشرفت پروژه را ۴۰ درصد اعلام کرد.",
        "gates": gate_evidence(),
        "use": use_block(),
    }
    item.update(over)
    return item


def codes(report) -> set[str]:
    return {e["code"] for e in report.errors} | {b["code"] for b in report.blockers}


def main() -> int:
    clean = base()
    report = validate_run(clean)
    check("dry-run skeleton is clean", not report.errors, str(report.errors))
    check("dry-run skeleton has no blockers", not report.blockers, str(report.blockers))
    check("dry-run exit code 0", report.exit_code == 0, str(report.exit_code))

    data = base()
    data["scope"]["counties"].append("karaj")
    report = validate_run(data)
    check("Karaj is out of Tehran scope", "COUNTY_OUT_OF_SCOPE" in codes(report))

    data = base()
    add_source(data)
    data["steps"]["1"]["items"].append(indicator())
    report = validate_run(data)
    check("valid indicator passes", not report.errors, str(report.errors))
    check("valid indicator is publishable", not report.blockers, str(report.blockers))

    data = base()
    add_source(data)
    broken = indicator(sources=[], quote_span="")
    data["steps"]["1"]["items"].append(broken)
    report = validate_run(data)
    check("indicator without source fails", "ITEM_SOURCES_MISSING" in codes(report))
    check("number without quote fails", "QUOTE_MISSING" in codes(report))

    data = base()
    add_source(data)
    data["steps"]["1"]["items"].append(indicator(sources=["src-404"]))
    report = validate_run(data)
    check("unknown source ref fails", "SOURCE_REF_UNKNOWN" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project())
    report = validate_run(data)
    check("valid in-progress project passes", not report.errors, str(report.errors))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(status="stopped"))
    report = validate_run(data)
    check("stopped without stop block fails", "STOP_MISSING" in codes(report))

    data = base()
    add_sources(data)
    stopped = project(
        status="stopped",
        stop={"state": "stopped", "since": 1403, "reason": "funding", "source": "src-1"},
    )
    data["steps"]["3"]["items"].append(stopped)
    report = validate_run(data)
    check("stopped with stop block passes", not report.errors, str(report.errors))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(progress_percent=120, progress_as_of=""))
    report = validate_run(data)
    check("progress above 100 fails", "PROGRESS_RANGE" in codes(report))
    check("progress without date fails", "PROGRESS_DATE_MISSING" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(status="completed", actual_end_year=None))
    report = validate_run(data)
    check("completed without end year fails", "COMPLETED_WITHOUT_DATE" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(county="karaj"))
    report = validate_run(data)
    check("project in Karaj is rejected", "COUNTY_OUT_OF_SCOPE" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(
        project(budget={"approved": {"amount_rial": 120000000000, "year": 1200, "unit_as_published": "همت"}})
    )
    report = validate_run(data)
    check("budget year out of range fails", "BUDGET_YEAR_INVALID" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(title="پروژهٔ نامشخص"))
    report = validate_run(data)
    check("forbidden public wording fails", "FORBIDDEN_TEXT" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project())
    data["steps"]["3"]["items"].append(project())
    report = validate_run(data)
    check("duplicate item id fails", "ITEM_ID_DUPLICATE" in codes(report))

    data = base()
    data["conflicts"].append(
        {
            "field": "health.beds",
            "a": {"value": 2.1, "source": "src-1"},
            "b": {"value": 2.8, "source": "src-2"},
            "resolution": "unresolved",
        }
    )
    report = validate_run(data)
    check("unresolved conflict is a blocker", "CONFLICT_UNRESOLVED" in codes(report))
    check("unresolved conflict exit code 2", report.exit_code == 2, str(report.exit_code))
    check("unresolved conflict is not publishable", report.as_dict()["publish_ready"] is False)

    data = base()
    add_source(data)
    data["steps"]["1"]["items"].append(indicator(verification="estimate", confidence="C"))
    report = validate_run(data)
    check("estimate-only row is a blocker", "NOT_PUBLISHABLE_VERIFICATION" in codes(report))
    check("estimate-only exit code 2", report.exit_code == 2, str(report.exit_code))

    data = base()
    data["steps"]["1"]["coverage"]["requested"] = 1
    report = validate_run(data)
    check("coverage mismatch is a warning", "COVERAGE_MISMATCH" in {w["code"] for w in report.warnings})

    data = base()
    data["as_of"] = "1405/09/21"
    report = validate_run(data)
    check("bad as_of fails", "AS_OF_INVALID" in codes(report))

    # --- owner's triple lock: approval ∩ execution ∩ provincial coverage ---
    data = base()
    add_sources(data)
    no_gates = project()
    no_gates.pop("gates")
    data["steps"]["3"]["items"].append(no_gates)
    report = validate_run(data)
    check("project without the three signs is rejected", "GATES_MISSING" in codes(report))

    gates = gate_evidence()
    gates["approval"]["documented"] = False
    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(gates=gates))
    report = validate_run(data)
    check("approval sign missing is rejected", "GATE_APPROVAL_MISSING" in codes(report))

    gates = gate_evidence()
    gates["execution"]["signals"] = ["progress_reported"]
    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(gates=gates, progress_percent=1))
    report = validate_run(data)
    check("1% progress alone is not execution", "EXECUTION_PROGRESS_TOO_LOW" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(gates=dict(gate_evidence(), execution=dict(gate_evidence()["execution"], signals=["progress_reported"])), progress_percent=12))
    report = validate_run(data)
    check("12% progress counts as execution", "EXECUTION_PROGRESS_TOO_LOW" not in codes(report))
    check("executed project with all signs is clean", not report.errors, str(report.errors))

    gates = gate_evidence()
    gates["coverage"]["evidence"] = gates["coverage"]["evidence"][:1]
    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(gates=gates))
    report = validate_run(data)
    check("one report is not coverage", "COVERAGE_TOO_THIN" in codes(report))

    gates = gate_evidence()
    gates["coverage"]["evidence"] = [
        {"source": "src-2", "quote_span": "خبرگزاری استان گزارش پیشرفت پروژه را منتشر کرد.", "year": 1405},
        {"source": "src-3", "quote_span": "خبرگزاری دوم هم گزارش پیشرفت پروژه را منتشر کرد.", "year": 1405},
    ]
    data = base()
    add_sources(data)
    add_source(data, "src-3", outlet="mehr", stype="news")
    data["steps"]["3"]["items"].append(project(gates=gates))
    report = validate_run(data)
    check("news-only coverage fails", "COVERAGE_NEEDS_OFFICIAL" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(use=use_block(state="active_use")))
    report = validate_run(data)
    check("active use while in progress is a mismatch", "USE_STATUS_MISMATCH" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(
        project(status="completed", actual_end_year=1404, use=use_block(state="inaugurated_not_operational"))
    )
    report = validate_run(data)
    check("ribbon-cut without a blocker fails", "USE_BLOCKERS_MISSING" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(
        project(
            status="completed",
            actual_end_year=1404,
            use=use_block(
                state="inaugurated_not_operational",
                blockers=["equipment", "staff"],
                why="ساختمان افتتاح شد اما تجهیزات و کادر تخصصی نصب نشده و بخش‌ها بسته است.",
            ),
        )
    )
    report = validate_run(data)
    check("inaugurated-but-unused project is valid", not report.errors, str(report.errors))
    check("inaugurated-but-unused is publishable", not report.blockers, str(report.blockers))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(status="planned_idea"))
    report = validate_run(data)
    check("paper-only idea is rejected", "PROJECT_PAPER_ONLY" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(place=""))
    report = validate_run(data)
    check("project without exact place fails", "PLACE_MISSING" in codes(report))

    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(use=use_block(as_of="2027-02-01")))
    report = validate_run(data)
    check("use observed after the run date fails", "USE_AFTER_RUN" in codes(report))

    gates = gate_evidence()
    gates["execution"]["evidence"][0]["source"] = "src-404"
    data = base()
    add_sources(data)
    data["steps"]["3"]["items"].append(project(gates=gates))
    report = validate_run(data)
    check("gate evidence from unknown source fails", "GATE_EVIDENCE_SOURCE_UNKNOWN" in codes(report))

    print(f"\n{PASS} PASS / {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

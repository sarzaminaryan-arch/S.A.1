#!/usr/bin/env python3
"""Validate one province development *run* file (multi-step pipeline) before it can be published.

The run file is the machine source of truth; the readable report is generated from it. This
validator enforces the rules in `docs/development/pipeline-multistep-agent.md`:

- closed province/county scope from the theme registry (no Karaj in Tehran),
- one source per numeric claim, with a quote span,
- budget split (approved / allocated / estimated) with a year and a unit,
- **project gate**: a project is only allowed in if it carries all three signs
  (approval document, execution signal, provincial coverage); paper ideas are rejected,
- **operational check**: every project says whether people actually use it
  (active use / inaugurated but not operational / still under construction),
- stopped projects carry a stop date, a reason and a source,
- confidence A/B/C; only A/B can be published,
- no "نامشخص"/"TODO"/"در حال تکمیل" strings in public fields,
- unresolved statistical conflicts block publication.

Exit codes:
    0  clean
    1  hard errors (file cannot be used)
    2  valid but blocked from publishing (e.g. unresolved conflict, estimate-only rows)

Usage:
    python3 tools/development/validate_development.py --file docs/development/tehran/dry-run-tehran.json
    python3 tools/development/validate_development.py --file … --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_scope import DOMAINS, load_counties, load_provinces  # noqa: E402

SCHEMA_PREFIX = "sa-development-run/"
YEAR_MIN, YEAR_MAX = 1300, 1410
VERIFICATIONS = {"primary_document", "official_statement", "news_quote", "estimate", "not_published"}
CONFIDENCE = {"A", "B", "C"}
PROJECT_STATUS = {"completed", "in_progress", "paused", "stopped", "cancelled", "planned_idea"}
STOP_STATES = {"paused", "stopped", "cancelled"}
STOP_REASONS = {"funding", "land", "priority", "technical", "legal", "unknown"}
BUDGET_KINDS = {"approved", "allocated", "estimated"}
BUDGET_UNITS = {"ریال", "تومان", "میلیارد تومان", "هزار میلیارد تومان", "همت"}
CATEGORIES = {
    "transport", "utilities", "health", "culture", "welfare", "urban_upgrade",
    "industry", "education", "digital", "other",
}
ASSET_TYPES = {"industry", "mine", "power", "corridor", "port", "tourism", "agriculture", "university"}
GAP_AXES = {"province_vs_national", "center_vs_cities", "urban_vs_rural"}
BENCHMARK_TYPES = {"mean", "median", "national_share", "policy_target"}
# The three signs the owner locks the agent on. A project without all three is not in the run.
APPROVAL_DOC_TYPES = {
    "budget_attachment",       # پیوست بودجه / ردیف اعتباری
    "planning_council",       # مصوبهٔ شورای برنامه‌ریزی و توسعهٔ استان
    "city_budget",            # بودجهٔ عمرانی مصوب شورای شهر
    "provincial_trip",        # مصوبهٔ سفر استانی / موافقت‌نامهٔ سازمان مدیریت
    "development_plan",       # برنامهٔ توسعهٔ استان
}
EXEC_SIGNALS = {
    "groundbreaking",         # کلنگ‌زنی
    "site_equipment",         # تجهیز کارگاه
    "contractor_awarded",     # انتخاب/قرارداد پیمانکار
    "progress_reported",      # درصد پیشرفت فیزیکی ثبت‌شده (باید > ۱٪ باشد)
}
OUTLETS = {
    "ostandari", "farmandari", "planning_org", "roads_housing", "regional_water",
    "gas_company", "school_renovation", "medical_university", "municipality",
    "irna", "isna", "mehr", "tasnim", "fars", "other_official", "other_news",
}
OFFICIAL_OUTLETS = {
    "ostandari", "farmandari", "planning_org", "roads_housing", "regional_water",
    "gas_company", "school_renovation", "medical_university", "municipality",
    "other_official",
}
NEWS_OUTLETS = {"irna", "isna", "mehr", "tasnim", "fars", "other_news"}
USE_STATES = {"active_use", "inaugurated_not_operational", "under_construction"}
USE_BLOCKERS = {
    "equipment", "staff", "utility_connection", "missing_segment", "funding",
    "legal_permit", "access_road",
}
MIN_PROGRESS_FOR_EXECUTION = 1.0
STEP_KINDS = {"1": {"indicator", "asset"}, "2": {"gap", "policy"}, "3": {"project"}, "4": {"info_gap"}}
FORBIDDEN_PUBLIC = ("نامشخص", "TODO", "بررسی شود", "در حال تکمیل", "نیازمند بررسی")
INTERNAL_KEYS = {"note_internal", "internal_note", "review_note", "note"}
YEAR_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_num(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_year(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and YEAR_MIN <= value <= YEAR_MAX


def walk_strings(node, path=""):
    """Yield (path, key, string) for every string leaf, so we can scan public text."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield from walk_strings(value, f"{path}.{key}" if path else key)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from walk_strings(value, f"{path}[{i}]")
    elif isinstance(node, str):
        yield path, path.rsplit(".", 1)[-1], node


class Report:
    def __init__(self) -> None:
        self.errors: list[dict] = []
        self.blockers: list[dict] = []
        self.warnings: list[dict] = []

    def error(self, code: str, path: str, message: str) -> None:
        self.errors.append({"code": code, "path": path, "message": message})

    def blocker(self, code: str, path: str, message: str) -> None:
        self.blockers.append({"code": code, "path": path, "message": message})

    def warn(self, code: str, path: str, message: str) -> None:
        self.warnings.append({"code": code, "path": path, "message": message})

    @property
    def exit_code(self) -> int:
        if self.errors:
            return 1
        if self.blockers:
            return 2
        return 0

    def as_dict(self) -> dict:
        return {
            "ok": not self.errors,
            "publish_ready": not self.errors and not self.blockers,
            "errors": self.errors,
            "blockers": self.blockers,
            "warnings": self.warnings,
        }


def check_sources(data: dict, report: Report) -> dict[str, dict]:
    by_id: dict[str, dict] = {}
    sources = data.get("sources")
    if not isinstance(sources, list):
        report.error("SOURCES_NOT_LIST", "sources", "sources باید آرایه باشد.")
        return by_id
    for i, src in enumerate(sources):
        path = f"sources[{i}]"
        if not isinstance(src, dict):
            report.error("SOURCE_NOT_OBJECT", path, "منبع باید شیء باشد.")
            continue
        sid = src.get("id")
        if not sid or not isinstance(sid, str):
            report.error("SOURCE_ID_MISSING", path, "id منبع الزامی است.")
            continue
        if sid in by_id:
            report.error("SOURCE_DUPLICATE", path, f"id تکراری: {sid}")
        by_id[sid] = src
        if not src.get("publisher"):
            report.error("SOURCE_PUBLISHER_MISSING", path, "نام ناشر/سازمان الزامی است.")
        if not src.get("title"):
            report.error("SOURCE_TITLE_MISSING", path, "عنوان سند الزامی است.")
        if src.get("type") not in {"primary", "secondary", "news"}:
            report.error("SOURCE_TYPE_INVALID", path, "type باید primary/secondary/news باشد.")
        url = src.get("url")
        if url is not None and not str(url).startswith(("http://", "https://")):
            report.warn("SOURCE_URL_SUSPECT", path, "URL با http(s) شروع نمی‌شود.")
        outlet = src.get("outlet")
        if outlet is not None and outlet not in OUTLETS:
            report.error("OUTLET_UNKNOWN", f"{path}.outlet", f"خروجی/نهاد ناشناخته: {outlet!r}")
    return by_id


def check_envelope(data: dict, report: Report, provinces: dict, counties: list[dict]) -> tuple[str, set[str]]:
    if not isinstance(data, dict):
        report.error("ROOT_NOT_OBJECT", "$", "ریشه باید شیء باشد.")
        return "", set()
    schema = str(data.get("schema", ""))
    if not schema.startswith(SCHEMA_PREFIX):
        report.error("SCHEMA_MISMATCH", "schema", f"schema باید با {SCHEMA_PREFIX} شروع شود.")
    if not data.get("run_id"):
        report.error("RUN_ID_MISSING", "run_id", "run_id الزامی است.")
    province = data.get("province")
    if province not in provinces:
        report.error("PROVINCE_UNKNOWN", "province", f"استان ناشناخته: {province!r}")
        province = ""
    if not YEAR_RE.match(str(data.get("as_of", ""))):
        report.error("AS_OF_INVALID", "as_of", "as_of باید YYYY-MM-DD باشد.")
    if data.get("run_status") not in {"not_run", "partial", "complete"}:
        report.error("RUN_STATUS_INVALID", "run_status", "run_status باید not_run/partial/complete باشد.")

    scope = data.get("scope") or {}
    scope_counties = scope.get("counties") or []
    if not isinstance(scope_counties, list) or not scope_counties:
        report.error("SCOPE_EMPTY", "scope.counties", "فهرست شهرستان‌های دامنه خالی است.")
        scope_counties = []
    province_counties = {c["slug"] for c in counties if c["province"] == province}
    seen = set()
    for i, slug in enumerate(scope_counties):
        path = f"scope.counties[{i}]"
        if slug not in province_counties:
            report.error("COUNTY_OUT_OF_SCOPE", path, f"شهرستان {slug!r} در استان {province} نیست.")
        if slug in seen:
            report.error("COUNTY_DUPLICATE", path, f"شهرستان تکراری: {slug}")
        seen.add(slug)

    domains = scope.get("domains") or []
    valid_domains = {key for key, _ in DOMAINS}
    if not isinstance(domains, list) or not domains:
        report.error("DOMAINS_EMPTY", "scope.domains", "فهرست حوزه‌ها خالی است.")
        domains = []
    for i, key in enumerate(domains):
        if key not in valid_domains:
            report.error("DOMAIN_UNKNOWN", f"scope.domains[{i}]", f"حوزهٔ ناشناخته: {key!r}")
    return province, seen


def check_forbidden_text(data: dict, report: Report) -> None:
    for path, key, text in walk_strings(data):
        if key in INTERNAL_KEYS or path.startswith("_meta"):
            continue
        for bad in FORBIDDEN_PUBLIC:
            if bad in text:
                report.error("FORBIDDEN_TEXT", path, f"عبارت ممنوع در فیلد عمومی: «{bad}»")


def check_budget(budget, path: str, report: Report, sources: dict[str, dict]) -> None:
    if budget is None:
        return
    if not isinstance(budget, dict):
        report.error("BUDGET_NOT_OBJECT", path, "budget باید شیء باشد.")
        return
    for kind, row in budget.items():
        if kind not in BUDGET_KINDS:
            report.error("BUDGET_KIND_UNKNOWN", f"{path}.{kind}", "نوع بودجه باید approved/allocated/estimated باشد.")
            continue
        if row is None:
            continue
        if not isinstance(row, dict):
            report.error("BUDGET_ROW_NOT_OBJECT", f"{path}.{kind}", "هر نوع بودجه باید شیء باشد.")
            continue
        amount = row.get("amount_rial")
        if amount is not None:
            if not is_num(amount) or amount < 0:
                report.error("BUDGET_AMOUNT_INVALID", f"{path}.{kind}.amount_rial", "مبلغ باید عدد نامنفی (ریال) باشد.")
        if not is_year(row.get("year")):
            report.error("BUDGET_YEAR_INVALID", f"{path}.{kind}.year", "سال بودجه الزامی و در بازهٔ ۱۳۰۰–۱۴۱۰ است.")
        if row.get("unit_as_published") not in BUDGET_UNITS:
            report.error("BUDGET_UNIT_INVALID", f"{path}.{kind}.unit_as_published", "واحد منتشرشده نامعتبر است.")
        if amount is None and not row.get("note"):
            report.warn("BUDGET_AMOUNT_EMPTY", f"{path}.{kind}", "مبلغ خالی است و توضیح ندارد.")


def check_item(item: dict, step: str, path: str, report: Report, sources: dict[str, dict], scope: set[str], domains: set[str], run_as_of: str = "") -> None:
    if not isinstance(item, dict):
        report.error("ITEM_NOT_OBJECT", path, "ردیف باید شیء باشد.")
        return
    kind = item.get("kind")
    if kind not in STEP_KINDS.get(step, set()):
        report.error("ITEM_KIND_INVALID", path, f"kind برای گام {step} نامعتبر است: {kind!r}")
        return

    if not item.get("id"):
        report.error("ITEM_ID_MISSING", path, "id ردیف الزامی است.")
    verification = item.get("verification")
    if verification not in VERIFICATIONS:
        report.error("VERIFICATION_INVALID", f"{path}.verification", "verification نامعتبر است.")
    confidence = item.get("confidence")
    if confidence not in CONFIDENCE:
        report.error("CONFIDENCE_INVALID", f"{path}.confidence", "confidence باید A/B/C باشد.")
    if verification in {"estimate", "not_published"}:
        report.blocker("NOT_PUBLISHABLE_VERIFICATION", f"{path}.verification", "این ردیف با اطمینان فعلی قابل انتشار نیست.")
    if confidence == "C" and verification not in {"estimate", "not_published"}:
        report.blocker("CONFIDENCE_C", f"{path}.confidence", "سطح C فقط با برچسب برآورد منتشر می‌شود.")

    refs = item.get("sources")
    if not isinstance(refs, list) or not refs:
        report.error("ITEM_SOURCES_MISSING", f"{path}.sources", "حداقل یک منبع الزامی است.")
    else:
        for ref in refs:
            if ref not in sources:
                report.error("SOURCE_REF_UNKNOWN", f"{path}.sources", f"منبع تعریف‌نشده: {ref!r}")

    quote = item.get("quote_span")
    has_number = any(is_num(item.get(k)) for k in ("value", "benchmark_value", "progress_percent"))
    if has_number and (not isinstance(quote, str) or len(quote.strip()) < 10):
        report.error("QUOTE_MISSING", f"{path}.quote_span", "برای هر عدد، نقل‌قول سند (حداقل ۱۰ نویسه) الزامی است.")

    domain = item.get("domain")
    if domain is not None and domain not in domains:
        report.error("DOMAIN_UNKNOWN", f"{path}.domain", f"حوزهٔ ناشناخته: {domain!r}")

    if kind in {"indicator", "gap"}:
        value = item.get("value")
        if value is not None and not is_num(value):
            report.error("VALUE_INVALID", f"{path}.value", "value باید عدد یا null باشد.")
        if not item.get("unit"):
            report.error("UNIT_MISSING", f"{path}.unit", "واحد شاخص الزامی است.")
        if not is_year(item.get("year")):
            report.error("YEAR_INVALID", f"{path}.year", "سال داده الزامی و در بازهٔ ۱۳۰۰–۱۴۱۰ است.")
        if value is None:
            report.blocker("VALUE_NOT_PUBLISHED", f"{path}.value", "مقدار در منابع منتشر نشده؛ ردیف قابل انتشار نیست.")

    if kind in {"indicator", "policy"}:
        jurisdiction = item.get("jurisdiction")
        if jurisdiction not in {"province", None} and jurisdiction not in scope:
            report.error("JURISDICTION_OUT_OF_SCOPE", f"{path}.jurisdiction", f"دامنهٔ نامعتبر: {jurisdiction!r}")

    if kind == "gap":
        if item.get("axis") not in GAP_AXES:
            report.error("GAP_AXIS_INVALID", f"{path}.axis", "axis نامعتبر است.")
        if item.get("benchmark_type") not in BENCHMARK_TYPES:
            report.error("BENCHMARK_TYPE_INVALID", f"{path}.benchmark_type", "مبنای مقایسه نامعتبر است.")
        if not is_num(item.get("benchmark_value")):
            report.blocker("BENCHMARK_MISSING", f"{path}.benchmark_value", "مقدار مبنا موجود نیست؛ ردیف قابل انتشار نیست.")

    if kind == "asset":
        if item.get("asset_type") not in ASSET_TYPES:
            report.error("ASSET_TYPE_INVALID", f"{path}.asset_type", "asset_type نامعتبر است.")
        if not item.get("title"):
            report.error("TITLE_MISSING", f"{path}.title", "عنوان دارایی الزامی است.")

    if kind == "project":
        check_project(item, path, report, scope, sources, run_as_of)
        check_budget(item.get("budget"), f"{path}.budget", report, sources)

    if kind == "policy":
        if not item.get("title") or not item.get("goal"):
            report.error("POLICY_FIELDS_MISSING", path, "title و goal برای سیاست الزامی است.")
        if not is_year(item.get("year")):
            report.error("YEAR_INVALID", f"{path}.year", "سال سیاست الزامی است.")


def _evidence_rows(gate: dict, path: str, report: Report, sources: dict[str, dict]) -> list[dict]:
    """Validate one gate's evidence list; return normalized rows (source meta + outlet)."""
    rows = []
    evidence = gate.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        report.error("GATE_EVIDENCE_MISSING", f"{path}.evidence", "هر نشانه باید حداقل یک شاهد با نقل‌قول داشته باشد.")
        return rows
    for i, ev in enumerate(evidence):
        epath = f"{path}.evidence[{i}]"
        if not isinstance(ev, dict):
            report.error("GATE_EVIDENCE_NOT_OBJECT", epath, "شاهد باید شیء باشد.")
            continue
        sid = ev.get("source")
        src = sources.get(sid) if isinstance(sid, str) else None
        if src is None:
            report.error("GATE_EVIDENCE_SOURCE_UNKNOWN", epath, f"منبع شاهد تعریف نشده: {sid!r}")
            continue
        quote = ev.get("quote_span")
        if not isinstance(quote, str) or len(quote.strip()) < 10:
            report.error("GATE_EVIDENCE_QUOTE", f"{epath}.quote_span", "نقل‌قول شاهد (حداقل ۱۰ نویسه) الزامی است.")
        outlet = ev.get("outlet") or src.get("outlet")
        if outlet is not None and outlet not in OUTLETS:
            report.error("OUTLET_UNKNOWN", epath, f"خروجی/نهاد ناشناخته: {outlet!r}")
        rows.append({"source": sid, "src": src, "outlet": outlet, "year": ev.get("year")})
    return rows


def check_gates(item: dict, path: str, report: Report, sources: dict[str, dict]) -> None:
    """The owner's triple lock: approval + execution + provincial coverage, all three at once."""
    gates = item.get("gates")
    gpath = f"{path}.gates"
    if not isinstance(gates, dict):
        report.error(
            "GATES_MISSING",
            gpath,
            "هر پروژه باید سه نشانهٔ «تصویب، ورود به اجرا، بازتاب استانی» را با شاهد داشته باشد.",
        )
        return

    # --- sign 1: approval ---
    approval = gates.get("approval")
    apath = f"{gpath}.approval"
    if not isinstance(approval, dict) or not approval.get("documented"):
        report.error("GATE_APPROVAL_MISSING", apath, "نشانهٔ تصویب مستند نشده؛ ردیف باید حذف شود.")
    else:
        if approval.get("doc_type") not in APPROVAL_DOC_TYPES:
            report.error("APPROVAL_DOC_TYPE_INVALID", f"{apath}.doc_type", "نوع سند تصویب از فهرست بسته نیست.")
        _evidence_rows(approval, apath, report, sources)

    # --- sign 2: execution ---
    execution = gates.get("execution")
    epath = f"{gpath}.execution"
    if not isinstance(execution, dict) or not execution.get("documented"):
        report.error("GATE_EXECUTION_MISSING", epath, "نشانهٔ ورود به فاز اجرا مستند نشده؛ ردیف باید حذف شود.")
    else:
        signals = execution.get("signals")
        if not isinstance(signals, list) or not signals:
            report.error("EXEC_SIGNAL_MISSING", f"{epath}.signals", "حداقل یک نشانهٔ میدانی اجرا لازم است.")
        else:
            for sig in signals:
                if sig not in EXEC_SIGNALS:
                    report.error("EXEC_SIGNAL_INVALID", f"{epath}.signals", f"نشانهٔ اجرای ناشناخته: {sig!r}")
            if set(signals) == {"progress_reported"}:
                percent = item.get("progress_percent")
                if not is_num(percent) or percent <= MIN_PROGRESS_FOR_EXECUTION:
                    report.error(
                        "EXECUTION_PROGRESS_TOO_LOW",
                        f"{epath}.signals",
                        f"اگر تنها نشانهٔ اجرا درصد پیشرفت است، باید بالای {MIN_PROGRESS_FOR_EXECUTION:g}٪ باشد.",
                    )
            if execution.get("contractor") is not None and not isinstance(execution.get("contractor"), str):
                report.error("CONTRACTOR_INVALID", f"{epath}.contractor", "نام پیمانکار باید متن باشد.")
        rows = _evidence_rows(execution, epath, report, sources)
        if rows and not is_year(execution.get("start_year", item.get("start_year"))):
            report.warn("EXEC_START_YEAR_MISSING", f"{epath}.start_year", "سال شروع عملیات اجرایی ثبت نشده است.")

    # --- sign 3: provincial coverage ---
    coverage = gates.get("coverage")
    cpath = f"{gpath}.coverage"
    if not isinstance(coverage, dict) or not coverage.get("documented"):
        report.error("GATE_COVERAGE_MISSING", cpath, "بازتاب استانی مستند نشده؛ ردیف باید حذف شود.")
    else:
        rows = _evidence_rows(coverage, cpath, report, sources)
        outlets = {r["outlet"] for r in rows if r["outlet"]}
        if len({r["source"] for r in rows}) < 2:
            report.error("COVERAGE_TOO_THIN", cpath, "حداقل دو گزارش مستقل استانی لازم است.")
        if not outlets & OFFICIAL_OUTLETS:
            report.error("COVERAGE_NEEDS_OFFICIAL", cpath, "دست‌کم یک منبع رسمی (استانداری/اداره کل/شهرداری/سازمان) لازم است.")
        if rows and not outlets & NEWS_OUTLETS:
            report.warn("COVERAGE_NEEDS_NEWS", cpath, "هیچ خبرگزاری استانی در شاهدان نیست؛ بازتاب خبری تأیید نشده.")
        if not is_year(coverage.get("last_report_year")):
            report.error("LAST_REPORT_YEAR_INVALID", f"{cpath}.last_report_year", "سال آخرین گزارش استانی الزامی است.")
        elif rows:
            years = [r["year"] for r in rows if is_year(r["year"])]
            if years and coverage.get("last_report_year") < max(years):
                report.warn(
                    "LAST_REPORT_YEAR_STALE",
                    f"{cpath}.last_report_year",
                    f"سال آخرین گزارش {coverage.get('last_report_year')} است ولی شاهدی با سال {max(years)} وجود دارد.",
                )
        declared = coverage.get("report_count")
        if declared is not None and declared != len({r["source"] for r in rows}):
            report.warn("REPORT_COUNT_MISMATCH", f"{cpath}.report_count", "report_count با شمارش شاهدان هم‌خوان نیست.")


def check_use(item: dict, path: str, report: Report, sources: dict[str, dict], run_as_of: str) -> None:
    """Operational check: does the public actually use it, or does it only look finished?"""
    use = item.get("use")
    upath = f"{path}.use"
    if not isinstance(use, dict):
        report.error("USE_MISSING", upath, "وضعیت کاربری واقعی برای هر پروژه الزامی است.")
        return
    state = use.get("state")
    if state not in USE_STATES:
        report.error("USE_STATE_INVALID", f"{upath}.state", "state باید active_use/inaugurated_not_operational/under_construction باشد.")
        state = None
    if not YEAR_RE.match(str(use.get("as_of", ""))):
        report.error("USE_AS_OF_INVALID", f"{upath}.as_of", "تاریخ سنجش کاربری باید YYYY-MM-DD میلادی باشد.")
    elif not 2015 <= int(str(use["as_of"])[:4]) <= 2045:
        report.error(
            "USE_AS_OF_NOT_GREGORIAN",
            f"{upath}.as_of",
            "تاریخ سنجش کاربری میلادی است (مثل 2026-11-20)؛ سال جلالی اینجا پذیرفته نیست.",
        )
    elif run_as_of and str(use["as_of"]) > run_as_of:
        report.error("USE_AFTER_RUN", f"{upath}.as_of", f"تاریخ سنجش کاربری پس از as_of اجراست ({run_as_of}).")
    if not is_year(use.get("last_report_year")):
        report.error("USE_LAST_REPORT_YEAR", f"{upath}.last_report_year", "سال آخرین گزارش وضعیت الزامی است.")
    why = use.get("why")
    if not isinstance(why, str) or len(why.strip()) < 15:
        report.error("USE_WHY_SHORT", f"{upath}.why", "توضیح کاربری (حداقل ۱۵ نویسه) الزامی است.")
    if use.get("source") not in sources:
        report.error("USE_SOURCE_UNKNOWN", f"{upath}.source", f"منبع وضعیت کاربری تعریف نشده: {use.get('source')!r}")

    blockers = use.get("blockers")
    if blockers is not None:
        if not isinstance(blockers, list):
            report.error("USE_BLOCKERS_NOT_LIST", f"{upath}.blockers", "blockers باید آرایه باشد.")
            blockers = []
        for b in blockers:
            if b not in USE_BLOCKERS:
                report.error("USE_BLOCKER_UNKNOWN", f"{upath}.blockers", f"مانع کاربری ناشناخته: {b!r}")

    status = item.get("status")
    if state == "active_use":
        if status != "completed":
            report.error("USE_STATUS_MISMATCH", upath, "کاربری کامل فقط با وضعیت completed سازگار است.")
        if blockers:
            report.error("USE_ACTIVE_WITH_BLOCKERS", f"{upath}.blockers", "کاربری کامل با مانع باقی‌مانده جمع نمی‌شود.")
        if not is_year(item.get("actual_end_year")):
            report.error("USE_ACTIVE_WITHOUT_DATE", f"{upath}.state", "کاربری کامل باید سال بهره‌برداری داشته باشد.")
    elif state == "inaugurated_not_operational":
        if status not in {"completed", "paused", "stopped"}:
            report.error("USE_STATUS_MISMATCH", upath, "افتتاح ناقص فقط با completed/paused/stopped سازگار است.")
        if not blockers:
            report.error("USE_BLOCKERS_MISSING", f"{upath}.blockers", "افتتاح ناقص باید مانع مشخص داشته باشد (تجهیزات، نیرو، انشعاب…).")
    elif state == "under_construction":
        if status not in {"in_progress", "paused", "stopped"}:
            report.error("USE_STATUS_MISMATCH", upath, "در حال اجرا فقط با in_progress/paused/stopped سازگار است.")
        if status == "completed":
            report.error("USE_STATUS_MISMATCH", upath, "پروژهٔ تکمیل‌شده نمی‌تواند «در حال اجرا» باشد.")


def check_project(item: dict, path: str, report: Report, scope: set[str], sources: dict[str, dict], run_as_of: str = "") -> None:
    if not item.get("title"):
        report.error("TITLE_MISSING", f"{path}.title", "عنوان پروژه الزامی است.")
    place = item.get("place") or item.get("location_text")
    if not isinstance(place, str) or len(place.strip()) < 3:
        report.error("PLACE_MISSING", f"{path}.place", "مکان دقیق پروژه (شهر/محله/محور/کیلومتر) الزامی است.")
    elif not item.get("place"):
        report.warn("PLACE_ALIAS", f"{path}.location_text", "کلید قدیمی location_text است؛ place جای آن را می‌گیرد.")
    if item.get("category") not in CATEGORIES:
        report.error("CATEGORY_INVALID", f"{path}.category", "دستهٔ پروژه نامعتبر است.")

    check_gates(item, path, report, sources)
    check_use(item, path, report, sources, run_as_of)

    status = item.get("status")
    if status == "planned_idea":
        report.error("PROJECT_PAPER_ONLY", f"{path}.status", "پروژهٔ روی کاغذ یا در حد ایده در خروجی نمی‌آید؛ حذف شود.")
        return
    if status not in PROJECT_STATUS:
        report.error("STATUS_INVALID", f"{path}.status", "وضعیت پروژه نامعتبر است.")
        return
    county = item.get("county")
    if county is not None and county not in scope:
        report.error("COUNTY_OUT_OF_SCOPE", f"{path}.county", f"شهرستان {county!r} در دامنه نیست.")

    for key in ("start_year", "initial_end_year", "revised_end_year", "actual_end_year", "stop_since"):
        value = item.get(key)
        if value is not None and not is_year(value):
            report.error("YEAR_INVALID", f"{path}.{key}", f"{key} باید سال جلالی باشد.")

    start = item.get("start_year")
    end = item.get("initial_end_year")
    if is_year(start) and is_year(end) and start > end:
        report.error("YEAR_ORDER", path, "start_year بزرگ‌تر از initial_end_year است.")
    actual = item.get("actual_end_year")
    if is_year(start) and is_year(actual) and actual < start:
        report.error("YEAR_ORDER", path, "actual_end_year پیش از start_year است.")

    percent = item.get("progress_percent")
    if percent is not None:
        if not is_num(percent) or not 0 <= percent <= 100:
            report.error("PROGRESS_RANGE", f"{path}.progress_percent", "درصد پیشرفت باید ۰–۱۰۰ باشد.")
        if not YEAR_RE.match(str(item.get("progress_as_of", ""))):
            report.error("PROGRESS_DATE_MISSING", f"{path}.progress_as_of", "درصد بدون تاریخ معتبر پذیرفته نیست.")

    if status == "completed" and not is_year(actual):
        report.error("COMPLETED_WITHOUT_DATE", f"{path}.actual_end_year", "پروژهٔ تکمیل‌شده باید سال بهره‌برداری داشته باشد.")

    if status in STOP_STATES:
        stop = item.get("stop")
        if not isinstance(stop, dict):
            report.error("STOP_MISSING", f"{path}.stop", "پروژهٔ متوقف باید stop داشته باشد.")
            return
        if stop.get("state") != status:
            report.error("STOP_STATE_MISMATCH", f"{path}.stop.state", "stop.state با status هم‌خوان نیست.")
        if stop.get("reason") not in STOP_REASONS:
            report.error("STOP_REASON_INVALID", f"{path}.stop.reason", "دلیل توقف از فهرست بسته نیست.")
        if not is_year(stop.get("since")):
            report.error("STOP_SINCE_INVALID", f"{path}.stop.since", "سال/تاریخ توقف الزامی است.")
        if not stop.get("source"):
            report.error("STOP_SOURCE_MISSING", f"{path}.stop.source", "منبع توقف الزامی است.")
        if stop.get("reason") == "unknown" and not stop.get("note"):
            report.warn("STOP_REASON_UNKNOWN", f"{path}.stop", "دلیل نامشخص است و توضیح ندارد.")


def validate_run(data: dict) -> Report:
    report = Report()
    provinces = load_provinces()
    counties = load_counties()
    province, scope = check_envelope(data, report, provinces, counties)
    check_forbidden_text(data, report)
    sources = check_sources(data, report)
    run_as_of = str(data.get("as_of", ""))
    domains = {d for d in ((data.get("scope") or {}).get("domains") or [])}

    steps = data.get("steps")
    if not isinstance(steps, dict):
        report.error("STEPS_MISSING", "steps", "steps باید شیء با کلیدهای ۱ تا ۴ باشد.")
        return report

    seen_ids: set[str] = set()
    for step_key in ("1", "2", "3", "4"):
        step = steps.get(step_key)
        path = f"steps.{step_key}"
        if not isinstance(step, dict):
            report.error("STEP_MISSING", path, "گام تعریف نشده است.")
            continue
        if step.get("status") not in {"not_run", "partial", "complete"}:
            report.error("STEP_STATUS_INVALID", f"{path}.status", "status گام نامعتبر است.")
        items = step.get("items")
        if not isinstance(items, list):
            report.error("STEP_ITEMS_INVALID", f"{path}.items", "items باید آرایه باشد.")
            continue
        for i, item in enumerate(items):
            item_path = f"{path}.items[{i}]"
            check_item(item, step_key, item_path, report, sources, scope, domains, run_as_of)
            if isinstance(item, dict) and item.get("id"):
                iid = str(item["id"])
                if iid in seen_ids:
                    report.error("ITEM_ID_DUPLICATE", item_path, f"id تکراری: {iid}")
                seen_ids.add(iid)

    conflicts = data.get("conflicts") or []
    if not isinstance(conflicts, list):
        report.error("CONFLICTS_NOT_LIST", "conflicts", "conflicts باید آرایه باشد.")
    else:
        for i, conflict in enumerate(conflicts):
            path = f"conflicts[{i}]"
            if not isinstance(conflict, dict) or not conflict.get("field"):
                report.error("CONFLICT_INVALID", path, "تضاد باید field داشته باشد.")
                continue
            resolution = conflict.get("resolution")
            if resolution not in {"prefer_primary", "prefer_newer", "unresolved"}:
                report.error("CONFLICT_RESOLUTION_INVALID", path, "resolution نامعتبر است.")
            if resolution == "unresolved":
                report.blocker("CONFLICT_UNRESOLVED", path, "تضاد حل‌نشده؛ انتشار ممنوع.")

    step3 = steps.get("3") or {}
    step3_items = [i for i in (step3.get("items") or []) if isinstance(i, dict)]
    if step3.get("status") == "complete":
        states = {
            str(i["use"].get("state"))
            for i in step3_items
            if isinstance(i.get("use"), dict)
        }
        for missing in sorted(USE_STATES - states):
            report.warn(
                "PROJECT_STATE_MISSING",
                "steps.3.items",
                f"گام ۳ کامل اعلام شده ولی هیچ پروژه‌ای در وضعیت {missing} نیست.",
            )

    # Coverage is derived, never trusted from the file.
    step1 = steps.get("1") or {}
    coverage = step1.get("coverage") or {}
    requested = len(domains) * (1 + len(scope))
    filled = len([i for i in (step1.get("items") or []) if isinstance(i, dict) and i.get("value") is not None])
    if coverage.get("requested") is not None and coverage.get("requested") != requested:
        report.warn(
            "COVERAGE_MISMATCH",
            "steps.1.coverage.requested",
            f"requested در فایل {coverage.get('requested')} است؛ محاسبهٔ ماشین {requested}.",
        )
    if coverage.get("filled") is not None and coverage.get("filled") != filled:
        report.warn("COVERAGE_FILLED_MISMATCH", "steps.1.coverage.filled", "filled با شمارش واقعی هم‌خوان نیست.")
    return report


def print_human(report: Report, path: Path) -> None:
    result = report.as_dict()
    print(f"file: {path}")
    print(f"ok: {result['ok']} · publish_ready: {result['publish_ready']}")
    for label, rows in (("ERROR", report.errors), ("BLOCKER", report.blockers), ("WARN", report.warnings)):
        if not rows:
            continue
        print(f"\n{label} ({len(rows)}):")
        for row in rows:
            print(f"  [{row['code']}] {row['path']}: {row['message']}")
    if not report.errors and not report.blockers and not report.warnings:
        print("بدون خطا، بدون هشدار.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--file", required=True)
    ap.add_argument("--json", action="store_true", help="print machine-readable result")
    args = ap.parse_args()

    path = Path(args.file)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        return 1

    report = validate_run(data)
    if args.json:
        print(json.dumps(report.as_dict(), ensure_ascii=False, indent=2))
    else:
        print_human(report, path)
    return report.exit_code


if __name__ == "__main__":
    sys.exit(main())

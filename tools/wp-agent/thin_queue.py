#!/usr/bin/env python3
"""صف بازنویسی شهرستان‌های زیر ۷۰۰ واژه — «نوبتِ» اجراشدنی.

قانون مالک (۲۰۲۶-۱۱-۲۴): صفحهٔ شهرستانی که متن اصلی‌اش زیر ۷۰۰ واژه است
`noindex, follow` می‌شود و از سایت‌مپ بیرون می‌رود؛ با عبور از ۷۰۰ واژه خودکار
برمی‌گردد. قانون دوم مالک (۲۰۲۶-۱۱-۲۸): «شهرهای زیر ۷۰۰ که مهم هستند را ثبت کن
و بذار توی نوبت که طبق تمپلیت شهرستان‌ها بازنویسی کنیم».

این ابزار آن نوبت را از دادهٔ موجود می‌سازد، نه از حافظه:

  • منبع واژگان و اهمیت: `tools/wp-agent/template_worklist.json`
    (هر ردیف `words` و `rank` دارد؛ `rank` همان اهمیتِ مصوبِ مالک است).
  • منبع وضعیت: `tools/wp-agent/county_run_state.json`.
  • خروجی: `tools/wp-agent/thin_rewrite_queue.json` — ترتیب اجرا = `rank`.

اجرا:

    python3 tools/wp-agent/thin_queue.py build     # بازسازی فایل صف
    python3 tools/wp-agent/thin_queue.py list      # چاپ صف
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKLIST = HERE / "template_worklist.json"
STATE = HERE / "county_run_state.json"
QUEUE = HERE / "thin_rewrite_queue.json"

# آستانهٔ مصوب مالک (همان ثابت قالب: SA_COUNTY_MIN_INDEX_WORDS).
MIN_WORDS = 700

# وضعیت هر ردیف در همین صف (مستقل از `county_run_state.json` که نوبت استانی
# خوشه‌ای را نگه می‌دارد). `todo` یعنی دست‌نخورده؛ `draft` یعنی بستهٔ ساخت در
# outbox آماده است و منتظر تأیید انتشار؛ `done` یعنی منتشر شده.
STATUS = {
    "hamedan": "done",
    "yazd": "done",
    "lahijan": "done",
    "astara": "done",
    "baneh": "done",
    "malayer": "done",
    "nahavand": "done",
    "shahreza": "done",
    "boyer-ahmad": "done",
    "talesh": "done",
    "masal": "done",
    "sarein": "done",
    "sirjan": "done",
    "rafsanjan": "done",
    "jiroft": "done",
    "bam": "done",
    "tuyserkan": "done",
    "asadabad": "done",
    "kabutarahang": "done",
    "bahar": "done",
}

# یادداشت‌هایی که دادهٔ worklist نمی‌داند و باید با چشمِ انسان ثبت شود.
NOTES = {
    "boyer-ahmad": "سند صف پژوهش می‌گوید ۱۴۰۵/۰۸/۲۷ به ۹۵۷ واژه بازنویسی شد "
    "(قالب تمپلیت مستر)؛ واژهٔ ۶۷۴ در worklist از اسنپ‌شات ۱۱-۱۱ است. "
    "پیش از اجرا با `county_run.py check boyer-ahmad` راستی‌آزمایی شود.",
    "hamedan": "مرکز استان؛ data JSON ندارد — دادهٔ شناسنامه از پیش در سایت "
    "(قالب 2.22.62) وارد شده، فقط بدنه بازنویسی می‌شود.",
    "yazd": "مرکز استان؛ GSC آن را در سطل noindex دیده (خزش ۱۱-۲۱ تا ۱۱-۲۴).",
    "jiroft": "GSC: noindex تأییدشده — کم‌عمق‌ترین صفحهٔ مهم استان کرمان.",
    "baneh": "GSC: noindex تأییدشده؛ قطب بازار مرزی.",
}


def load_worklist() -> list[dict]:
    """Worklist کامل، مرتب بر پایهٔ اهمیت (rank)."""
    rows = json.loads(WORKLIST.read_text(encoding="utf-8"))
    return sorted(rows, key=lambda r: r.get("rank") or 10**9)


def load_state() -> dict:
    """وضعیت اجرا؛ نبودِ فایل یعنی همه `todo`."""
    if STATE.is_file():
        data = json.loads(STATE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data
    return {}


def state_status(state: dict, slug: str) -> str:
    """وضعیت یک شهرستان در فایل اجرا (پیش‌فرض todo)."""
    counties = state.get("counties") or {}
    row = counties.get(slug) or {}
    return str(row.get("status") or "todo")


def thin_rows(worklist: list[dict], state: dict | None = None) -> list[dict]:
    """شهرستان‌های زیر ۷۰۰ واژه، به ترتیب اهمیت.

    فیلتر روی `words` است، نه روی تخمین؛ ردیفی که `words` ندارد (یعنی هیچ‌وقت
    سنجیده نشده) در صف نمی‌آید تا آستانه با حدس دور زده نشود.
    """
    state = state or {}
    out = []
    for row in worklist:
        words = row.get("words")
        if not isinstance(words, int) or words >= MIN_WORDS:
            continue
        slug = str(row["slug"])
        out.append(
            {
                "rank": row.get("rank"),
                "queue": row.get("queue"),
                "slug": slug,
                "name": row.get("name", ""),
                "province": row.get("province", ""),
                "words": words,
                "gap": MIN_WORDS - words,
                "capital": bool(row.get("capital")),
                "status": STATUS.get(slug) or state_status(state, slug),
                "note": NOTES.get(slug, ""),
            }
        )
    return out


def build() -> dict:
    """صف را از داده می‌سازد (برای نوشتن فایل یا مقایسه)."""
    rows = thin_rows(load_worklist(), load_state())
    return {
        "generated": "2026-11-28",
        "rule": f"words < {MIN_WORDS} در template_worklist.json؛ ترتیب = rank (اهمیت مصوب مالک)",
        "source": "tools/wp-agent/template_worklist.json + county_run_state.json",
        "count": len(rows),
        "rows": rows,
    }


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else "list"
    data = build()
    if cmd == "build":
        QUEUE.write_text(
            json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )
        print(f"{QUEUE.relative_to(HERE.parent.parent)}: {data['count']} شهرستان زیر {MIN_WORDS} واژه")
        return 0
    if cmd == "list":
        for i, row in enumerate(data["rows"], 1):
            cap = " ← مرکز استان" if row["capital"] else ""
            state = "" if row["status"] == "todo" else f" [{row['status']}]"
            print(
                f"{i:>2}. {row['name']} ({row['slug']}) — {row['words']} واژه، "
                f"کمبود {row['gap']} — {row['province']}{cap}{state}"
            )
        print(f"جمع: {data['count']}")
        return 0
    print("استفاده: thin_queue.py [build|list]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

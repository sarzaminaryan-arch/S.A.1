"""تست منبع دادهٔ صندوق ابزار — یکتایی، مسیرها و لینک‌ها."""
from __future__ import annotations

import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from tools.toolbox import build_toolbox as tb  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def test_no_duplicate_tool_names():
    names = [r[1] for r in tb.TOOLS]
    dupes = {n for n in names if names.count(n) > 1}
    assert not dupes, f"نام تکراری: {dupes}"


def test_tool_paths_exist():
    missing = []
    for row in tb.TOOLS:
        path = row[2]
        # مسیرهای الگودار (build_*_batch.py و مانند آن) را رد کن
        if "*" in path or path.endswith("/"):
            continue
        if not os.path.exists(os.path.join(ROOT, path)):
            missing.append(path)
    assert not missing, f"مسیر ناموجود: {missing}"


def test_all_eight_plugins_listed():
    expected = {
        "sa-ai-sentence-cleaner",
        "sa-content-metadata",
        "sa-editorial-fix",
        "sa-faq-restore",
        "sa-link-desk",
        "sa-live-article-audit",
        "sa-refs-tables-fix",
        "sa-seo-meta-fix",
    }
    listed = {r[1] for r in tb.TOOLS if r[0] == "افزونه"}
    assert listed == expected, f"اختلاف: {listed ^ expected}"


def test_drive_ids_are_unique():
    ids = [r[2] for r in tb.DRIVE]
    dupes = {i for i in ids if ids.count(i) > 1}
    assert not dupes, f"شناسهٔ تکراری: {dupes}"


def test_supabase_stats_match_known_truth():
    stats = {r[1]: r[3] for r in tb.SUPABASE if r[0] == "آمار"}
    assert stats["کل مقالات"] == "674"
    assert stats["میانهٔ واژه"] == "1519"


def test_generator_writes_all_tables(tmp_path):
    tb.main(str(tmp_path))
    for table in ("tools", "drive", "sheets", "supabase", "linear", "notion"):
        p = tmp_path / f"{table}.csv"
        assert p.exists(), f"{table}.csv ساخته نشد"
        with open(p, encoding="utf-8") as fh:
            rows = list(csv.reader(fh))
        assert len(rows) >= 2, f"{table}.csv خالی است"
        # سرصفحه نباید با خودش تکرار شود
        assert rows[0] == tb._HEADERS[table]


def test_no_retired_rows_removed_silently():
    """قاعدهٔ سند: هیچ ردیفی حذف نمی‌شود؛ ردیف بی‌مصرف status=بازنشسته می‌گیرد."""
    allowed = {"فعال", "یک‌بارمصرف", "نصب‌نشده", "تاریخ‌مصرف", "بازنشسته"}
    bad = {r[4] for r in tb.TOOLS} - allowed
    assert not bad, f"وضعیت نامعتبر: {bad}"

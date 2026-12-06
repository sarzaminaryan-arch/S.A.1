#!/usr/bin/env python3
"""w23 · هستهٔ یکتاسازی متن: هر جملهٔ مشترک ۸واژه‌ای با صفحهٔ دیگر، بازنویسی می‌شود.

فایل‌های `w23u_*.py` هر یک فهرست `(slug, old, new)` می‌دهند و `apply` را صدا
می‌زنند. هر `old` که در JSON پیدا نشود، MISS چاپ می‌شود تا جایگزینیِ خاموش
تکرار نشود (درسِ w22). فایل فقط اگر JSON سالم بمانَد نوشته می‌شود.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
SKIP = {"باید", "لازم است", "راستش"}

_stat: dict[str, int] = {"ok": 0, "miss": 0}
_missing: list[str] = []
_cache: dict[str, str] = {}


def _load(slug: str) -> str:
    if slug not in _cache:
        _cache[slug] = (DATA / f"{slug}.json").read_text(encoding="utf-8")
    return _cache[slug]


def apply(repl: list[tuple[str, str, str]]) -> None:
    for slug, old, new in repl:
        for bad in SKIP:
            if bad in new:
                raise SystemExit(f"banned wording in new text ({slug}): {new[:70]}")
        raw = _load(slug)
        if old not in raw:
            _stat["miss"] += 1
            _missing.append(f"{slug}: {old[:70]}")
            continue
        raw = raw.replace(old, new)
        _cache[slug] = raw
        _stat["ok"] += 1


def flush() -> int:
    bad = 0
    for slug, raw in _cache.items():
        if slug not in {s for s, _, _ in []}:  # keep simple
            pass
        try:
            json.loads(raw)
        except json.JSONDecodeError as exc:  # never write a broken file
            print(f"BROKEN JSON {slug}: {exc}")
            bad += 1
            continue
        (DATA / f"{slug}.json").write_text(raw, encoding="utf-8")
    print(f"applied {_stat['ok']} · missed {_stat['miss']} · broken {bad}")
    for line in _missing:
        print("  MISS", line)
    return 1 if (_stat["miss"] or bad) else 0


def report() -> Counter:
    return Counter(_stat)

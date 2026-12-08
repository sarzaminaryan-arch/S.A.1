#!/usr/bin/env python3
"""ادغام متن بازنگری نسخهٔ ۳ در فایل داده‌ی شهرستان (data/<slug>.json).

هر شهرستان یک فایل متن در `v3_text/<slug>.json` دارد. این ابزار فقط کلیدهای
بدنه (intro/map/history/people/economy/stay/modern/food)، فهرست‌های نکته‌ها،
منابع (sources) و در صورت نیاز متای سئو را جایگزین می‌کند؛ بقیهٔ داده (شناسنامه،
مختصات، پیوندها، پرسش‌ها) دست‌نخورده می‌ماند. هیچ جملهٔ قدیمی به‌صورت خودکار
نگه داشته نمی‌شود: هر بخش از متن نو ساخته می‌شود.

Usage: python3 v3_apply.py <slug> [<slug> ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
TEXT = HERE / "v3_text"
SECTION_KEYS = ("intro", "map", "history", "people", "economy", "stay", "food")
LIST_KEYS = ("people_list", "economy_list", "stay_list", "food_list")


def apply(slug: str) -> None:
    src = json.loads((TEXT / f"{slug}.json").read_text(encoding="utf-8"))
    path = DATA / f"{slug}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if src.get("slug") and src["slug"] != data.get("slug"):
        raise SystemExit(f"{slug}: slug mismatch ({src['slug']} != {data.get('slug')})")
    for key in SECTION_KEYS:
        if key in src:
            data[key] = src[key]
    if "modern" in src:
        data["modern"] = src["modern"]
    for key in LIST_KEYS:
        if key in src:
            data[key] = src[key]
    if "sources" in src:
        if len(src["sources"]) > 3:
            raise SystemExit(f"{slug}: more than 3 sources")
        data["sources"] = src["sources"]
    for k, v in (src.get("meta") or {}).items():
        data.setdefault("meta", {})[k] = v
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ok {slug}")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        apply(s)

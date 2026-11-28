#!/usr/bin/env python3
"""آزمونِ خودِ نگهبانِ «آرایه به رشته».

نگهبان فقط وقتی ارزش دارد که واقعاً باگ را بگیرد. این آزمون:
  ۱) مطمئن می‌شود نگهبان روی نمونهٔ بد، خطا می‌دهد؛
  ۲) مطمئن می‌شود روی نسخهٔ درست (implode)، خطا نمی‌دهد؛
  ۳) مطمئن می‌شود خودِ قالبِ واقعی پاک است.

کاربرد:  python3 tools/live-site/test_no_array_cast_selftest.py
"""
from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUARD = HERE / "test_no_array_cast.py"

BAD = """<?php
$divisions = array( 'بخش' => '۳' );
echo esc_html( $divisions );
"""

GOOD = """<?php
$divisions = array( 'بخش' => '۳' );
echo esc_html( implode( ' · ', $divisions ) );
"""


def load_guard():
    spec = importlib.util.spec_from_file_location("array_guard", GUARD)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def check(guard, source: str, filename: str) -> list[tuple]:
    scratch = Path(tempfile.mkdtemp())
    (scratch / filename).write_text(source, encoding="utf-8")
    os.environ["SA_THEME_DIR"] = str(scratch)
    try:
        return [h for h in guard.findings() if filename in h[0]]
    finally:
        os.environ.pop("SA_THEME_DIR", None)


def main() -> int:
    guard = load_guard()
    failures = 0

    hits = check(guard, BAD, "_bad_fixture.php")
    if len(hits) == 1:
        print("ok - نمونهٔ بد (esc_html روی آرایه) گرفته شد")
    else:
        print(f"FAIL: نگهبان باید ۱ مورد در نمونهٔ بد پیدا کند، {len(hits)} پیدا کرد")
        failures += 1

    hits = check(guard, GOOD, "_good_fixture.php")
    if not hits:
        print("ok - نمونهٔ درست (implode) گرفته نشد")
    else:
        print(f"FAIL: نمونهٔ درست نباید گرفته شود، شد: {hits}")
        failures += 1

    # خودِ قالب: همان بخشی که باگ داشت.
    os.environ.pop("SA_THEME_DIR", None)
    real = [h for h in guard.findings() if "single-city" in h[0] or "/county/" in h[0]]
    if real:
        print(f"FAIL: قالب هنوز مورد دارد: {real}")
        failures += 1
    else:
        print("ok - قالبِ واقعی پاک است")

    if failures:
        if os.environ.get("GITHUB_ACTIONS"):
            print(f"::error title=array guard::نگهبان آرایه {failures} سنجه را رد کرد")
        return 1

    print("\nهمهٔ سنجه‌های نگهبان آرایه قبول شدند.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

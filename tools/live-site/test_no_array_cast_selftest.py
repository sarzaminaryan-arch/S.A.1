#!/usr/bin/env python3
"""آزمونِ خودِ نگهبانِ «آرایه به رشته».

نگهبان فقط وقتی ارزش دارد که واقعاً باگ را بگیرد و روی کد سالم مثبت کاذب ندهد.
این آزمون بررسی می‌کند:
  ۱) نمونه‌های بد (سطح بالا، درون تابع، `global`، کلوژر `use`، Elvis/null-coalescing،
     شاخهٔ سه‌تاییِ برگردانندهٔ آرایه، مقدار پیش‌فرض پارامتر، توضیحِ گول‌زننده) گرفته شوند؛
  ۲) نمونه‌های درست (`implode`، اندیس آرایه، هم‌نامی در دو تابع جدا، شرط سه‌تاییِ امن،
     آکولاد درون رشته/توضیح، فراخوانی داخل رشته/HTML، کلوژر بدون `use`) خطا ندهند؛
  ۳) خودِ قالبِ واقعی پاک باشد.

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

CASES: list[tuple[str, str, int]] = [
    ("نمونهٔ بد (esc_html روی آرایه)", BAD, 1),
    ("نمونهٔ درست (implode)", GOOD, 0),
    (
        "هم‌نامی در دو تابع جدا نباید نشت کند (الگوی inc/rankings.php)",
        """<?php
function sa_a() {
    $typed = array( 'a', 'b' );
    $list  = array();
    return array( $typed, $list );
}
function sa_b( $typed ) {
    $list = 'sa-rank-cmp-list-1';
    return esc_html( $typed ) . esc_attr( $list );
}
""",
        0,
    ),
    (
        "آرایه در همان تابع باید گرفته شود",
        """<?php
function sa_bad_local() {
    $list = array( 'x' );
    return esc_attr( $list );
}
""",
        1,
    ),
    (
        "پیش‌فرض پارامتر آرایه‌ای به حوزهٔ بیرونی نشت نکند و در خود تابع گرفته شود",
        """<?php
function sa_has_default( $items = array() ) {
    return esc_html( $items );
}
$items = 'رشتهٔ ساده';
echo esc_html( $items );
""",
        1,
    ),
    (
        "شرط سه‌تایی امن ($arr ? scalar : scalar) نباید خطای کاذب بدهد",
        """<?php
function sa_ternary_safe() {
    $in_province = array( 'rank' => 3 );
    return esc_html( $in_province ? $in_province['rank'] : '—' );
}
""",
        0,
    ),
    (
        "عملگر Elvis (?:) می‌تواند خود آرایه را برگرداند",
        """<?php
function sa_elvis() {
    $arr = array( 'x' );
    return esc_html( $arr ?: '—' );
}
""",
        1,
    ),
    (
        "عملگر null-coalescing (??) می‌تواند خود آرایه را برگرداند",
        """<?php
function sa_null_coalesce() {
    $arr = array( 'x' );
    return esc_html( $arr ?? '—' );
}
""",
        1,
    ),
    (
        "شاخهٔ then در سه‌تایی وقتی خود آرایه باشد گرفته شود",
        """<?php
function sa_ternary_then_bad() {
    $arr = array( 'x' );
    return esc_html( $arr ? $arr : '—' );
}
""",
        1,
    ),
    (
        "شاخهٔ else در سه‌تایی وقتی خود آرایه باشد گرفته شود",
        """<?php
function sa_ternary_else_bad( $flag ) {
    $arr = array( 'x' );
    return esc_html( isset( $flag ) ? 'ok' : $arr );
}
""",
        1,
    ),
    (
        "الحاق رشته‌ای (.) روی آرایه همچنان گرفته شود",
        """<?php
function sa_concat_bad() {
    $arr = [1, 2];
    return esc_html( $arr . ' پسوند' );
}
""",
        1,
    ),
    (
        "کلوژر با use($arr) باید گرفته شود و بدون use نشت نکند",
        """<?php
function sa_closure() {
    $arr = array( 'x' );
    $bad = function () use ( $arr ) {
        return esc_html( $arr );
    };
    $ok = function ( $arr ) {
        return esc_html( $arr );
    };
    return array( $bad, $ok );
}
""",
        1,
    ),
    (
        "global $arr درون تابع باید با سطح بالا وصل شود",
        """<?php
$shared = array( 'x' );
function sa_uses_global() {
    global $shared;
    return esc_html( $shared );
}
function sa_no_global( $shared ) {
    return esc_html( $shared );
}
""",
        1,
    ),
    (
        "آکولاد و esc_html درون رشته/توضیح/HTML و رشتهٔ درونیابی‌شده حوزه را نشکند",
        """<?php
function sa_braces() {
    $x = array( 'a' => 1 );
    $s = '}';
    $t = "hello {$x['a']} }";
    /* esc_html( $x ) */
    $u = 'esc_html( $x )';
    return $s . $t . $u;
}
?>
<div>esc_html( $x ) }</div>
<?php
function sa_after( $x ) {
    return esc_html( $x );
}
""",
        0,
    ),
    (
        "توضیحِ پایان خط حاوی is_array نباید نگهبان را دور بزند",
        """<?php
function sa_comment_bypass() {
    $arr = array( 'x' );
    return esc_html( $arr ); // is_array
}
""",
        1,
    ),
    (
        "نگهبان واقعی is_array در همان خط مجاز باشد",
        """<?php
function sa_real_guard() {
    $arr = array( 'x' );
    return is_array( $arr ) ? '' : esc_html( $arr );
}
""",
        0,
    ),
]


def load_guard():
    spec = importlib.util.spec_from_file_location("array_guard", GUARD)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def check(guard, source: str, filename: str) -> list[tuple]:
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        (scratch / filename).write_text(source, encoding="utf-8")
        os.environ["SA_THEME_DIR"] = str(scratch)
        try:
            return [h for h in guard.findings() if filename in h[0]]
        finally:
            os.environ.pop("SA_THEME_DIR", None)


def main() -> int:
    guard = load_guard()
    failures = 0

    for idx, (label, source, expected) in enumerate(CASES, 1):
        hits = check(guard, source, f"_fixture_{idx}.php")
        if len(hits) == expected:
            print(f"ok - {label}")
        else:
            print(f"FAIL: {label} — انتظار {expected}، دریافت {len(hits)}: {hits}")
            failures += 1

    # خودِ قالب: همان بخشی که باگ داشت + کل درخت قالب (شامل inc/rankings.php).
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

    print(f"\nهمهٔ {len(CASES) + 1} سنجهٔ نگهبان آرایه قبول شدند.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

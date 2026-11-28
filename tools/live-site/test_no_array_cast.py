#!/usr/bin/env python3
"""نگهبان: فراخوانیِ توابعِ رشته‌ای روی مقداری که می‌تواند آرایه باشد.

چرا (۱۴۰۵/۰۹/۰۸): صفحهٔ `/city/tabriz/` روی سایت زنده این را چاپ می‌کرد:

    Warning: Array to string conversion in
    /home/haftpair/public_html/wp-includes/formatting.php on line 1128
    Array

علت: مقدارِ `divisions` در پروفایل شهرستان یک آرایه است
(`array( 'بخش' => '۳', 'شهر' => '۴', ... )`) و قالب آن را مستقیم به
`esc_html()` می‌داد. `esc_html()` روی آرایه هشدار می‌دهد و رشتهٔ `Array`
را چاپ می‌کند. دو زیان: تجربهٔ خواننده خراب می‌شود، و **مسیر مطلق سرور**
(`/home/haftpair/public_html/...`) در صفحهٔ عمومی لو می‌رود.

این نگهبان همان الگو را در سطح کد می‌گیرد: هر `esc_html( $x )` /
`esc_attr( $x )` که `$x` در همان فایل آرایه شود، خطاست.

کاربرد:
    python3 tools/live-site/test_no_array_cast.py
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

DEFAULT_THEME = "wp-content/themes/sarzaminaryan-child"

# فقط خانوادهٔ esc_*: روی آرایه هشدار PHP چاپ می‌کنند و رشتهٔ «Array»
# برمی‌گردانند — دقیقاً همان چیزی که سایت زنده نشان داد. trim/strlen عمداً
# نیستند: در جاهای زیادی روی رشتهٔ واقعی به کار می‌روند و مثبت کاذب می‌سازند.
RISKY = re.compile(
    r"\b(esc_html|esc_attr|esc_textarea|esc_html__|esc_html_e|esc_attr__)\s*\(\s*"
    r"(\(string\)\s*)?\$([A-Za-z_][A-Za-z0-9_]*)"
)

ARRAY_MAKERS = (
    "array_filter",
    "array_map",
    "array_keys",
    "array_values",
    "wp_list_pluck",
)


def theme_root() -> Path:
    """پوشهٔ قالب؛ با متغیر محیطی SA_THEME_DIR قابل تغییر است (برای آزمون خودِ نگهبان)."""
    return Path(os.environ.get("SA_THEME_DIR", DEFAULT_THEME))


def php_files() -> list[Path]:
    root = theme_root()
    if not root.is_dir():
        return []
    return sorted(p for p in root.rglob("*.php") if "/tests/" not in p.as_posix())


def _array_vars(text: str) -> set[str]:
    """نام متغیرهایی که در همین فایل مقدار آرایه می‌گیرند."""
    names = set(re.findall(r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:array\s*\(|\[)", text))
    names |= set(
        re.findall(
            r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:" + "|".join(ARRAY_MAKERS) + r")\s*\(",
            text,
        )
    )
    return names


def findings() -> list[tuple[str, int, str, str]]:
    out: list[tuple[str, int, str, str]] = []
    for path in php_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        arrays = _array_vars(text)
        if not arrays:
            continue

        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith(("//", "*", "/*", "#")):
                continue
            for match in RISKY.finditer(line):
                var = match.group(3)
                if var not in arrays:
                    continue
                # فقط متغیرِ لخت مهم است: `$x['key']` یعنی درایه، نه خود آرایه.
                if line[match.end() : match.end() + 1] == "[":
                    continue
                # اگر همان خط محافظت دارد، ایراد نیست.
                if re.search(r"\b(is_array|implode|count|array_)", line):
                    continue
                out.append((path.as_posix(), lineno, var, stripped[:120]))
    return out


def main() -> int:
    hits = findings()
    if not hits:
        print("نگهبان آرایه: هیچ فراخوانیِ رشته‌ای روی آرایه پیدا نشد.")
        return 0

    for path, lineno, var, snippet in hits:
        print(f"{path}:{lineno}: ${var} آرایه است ولی رشته‌ای استفاده شده → {snippet}")
        if os.environ.get("GITHUB_ACTIONS"):
            print(
                f"::error file={path},line={lineno} title=Array to string::"
                f"${var} آرایه است؛ پیش از esc_html با implode/is_array محافظت کنید"
            )
    return 1


if __name__ == "__main__":
    sys.exit(main())

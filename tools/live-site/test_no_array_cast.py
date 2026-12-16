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

این نگهبان همان الگو را در سطح هر حوزهٔ تابعِ PHP (و کد سطح بالای فایل‌های
قالب، به‌همراه `global` و `use(...)` در کلوژرها) می‌گیرد: هر `esc_html( $x )` /
`esc_attr( $x )` که `$x` در همان حوزه آرایه شود، خطاست. رشته‌ها، توضیح‌ها و
HTML بیرون از تگ PHP نادیده گرفته می‌شوند و شرط سه‌تاییِ امن
(`$x ? ... : ...` بدون بازگرداندن خودِ `$x`) خطای کاذب نمی‌دهد.

کاربرد:
    python3 tools/live-site/test_no_array_cast.py
"""
from __future__ import annotations

from bisect import bisect_right
import os
import re
import sys
from pathlib import Path

DEFAULT_THEME = "wp-content/themes/sarzaminaryan-child"

# فقط خانوادهٔ esc_*: روی آرایه هشدار PHP چاپ می‌کنند و رشتهٔ «Array»
# برمی‌گردانند — دقیقاً همان چیزی که سایت زنده نشان داد. trim/strlen عمداً
# نیستند: در جاهای زیادی روی رشتهٔ واقعی به کار می‌روند و مثبت کاذب می‌سازند.
RISKY = re.compile(
    r"\b(esc_html|esc_attr|esc_textarea|esc_html__|esc_html_e|esc_attr__)\s*\("
)

ARRAY_MAKERS = (
    "array_filter",
    "array_map",
    "array_keys",
    "array_values",
    "wp_list_pluck",
)

ARRAY_ASSIGN_LITERAL = re.compile(r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:array\s*\(|\[)")
ARRAY_ASSIGN_CALL = re.compile(
    r"\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:" + "|".join(ARRAY_MAKERS) + r")\s*\("
)
GLOBAL_DECL = re.compile(r"\bglobal\s+([^;]+);")
VAR_NAME = re.compile(r"\$([A-Za-z_][A-Za-z0-9_]*)")
HEREDOC_START = re.compile(r"<<<[ \t]*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1[ \t]*\r?\n")
FUNC_HEAD = re.compile(
    r"\bfunction\b(?:\s*&)?(?:\s+[A-Za-z_][A-Za-z0-9_]*)?\s*\("
)
USE_CLAUSE = re.compile(r"use\s*\(([^)]*)\)")
GUARD_CALL = re.compile(r"\b(is_array|implode|count|array_)")
LEADING_VAR = re.compile(r"^(?:\(string\)\s*)?\$([A-Za-z_][A-Za-z0-9_]*)")
SAFE_CONTINUATION = re.compile(
    r"^(?:\[|\??->|::|===|!==|==|!=|<>|<=>|<=|>=|<|>|&&|\|\||(?:and|or|xor|instanceof)\b)"
)


def _is_ident(ch: str) -> bool:
    return ch.isalnum() or ch == "_"


def _blank(buf: list[str], start: int, end: int) -> None:
    limit = min(end, len(buf))
    for idx in range(start, limit):
        if buf[idx] != "\n":
            buf[idx] = " "


def _mask_php(text: str) -> str:
    """هم‌طول با متن اصلی؛ HTML، توضیح‌ها و رشته‌های PHP را با فاصله می‌پوشاند."""
    n = len(text)
    buf = list(text)
    i = 0
    in_php = False

    while i < n:
        if not in_php:
            pos = text.find("<?", i)
            if pos == -1:
                _blank(buf, i, n)
                break
            _blank(buf, i, pos)
            if text.startswith("<?=", pos):
                _blank(buf, pos, pos + 3)
                i = pos + 3
                in_php = True
            elif text[pos : pos + 5].lower() == "<?php" and (
                pos + 5 == n or not _is_ident(text[pos + 5])
            ):
                _blank(buf, pos, pos + 5)
                i = pos + 5
                in_php = True
            elif text[pos : pos + 5].lower() == "<?xml" and (
                pos + 5 == n or not _is_ident(text[pos + 5])
            ):
                _blank(buf, pos, pos + 5)
                i = pos + 5
            else:
                # short open tag `<?`
                _blank(buf, pos, pos + 2)
                i = pos + 2
                in_php = True
            continue

        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        if ch == "?" and nxt == ">":
            _blank(buf, i, i + 2)
            i += 2
            in_php = False
            continue

        if (ch == "/" and nxt == "/") or ch == "#":
            # در PHP، `?>` توضیح تک‌خطی را می‌بندد.
            nl = text.find("\n", i)
            close = text.find("?>", i)
            if close != -1 and (nl == -1 or close < nl):
                _blank(buf, i, close + 2)
                i = close + 2
                in_php = False
            else:
                end = n if nl == -1 else nl
                _blank(buf, i, end)
                i = end
            continue

        if ch == "/" and nxt == "*":
            end = text.find("*/", i + 2)
            end = n if end == -1 else end + 2
            _blank(buf, i, end)
            i = end
            continue

        if ch == "'":
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == "'":
                    j += 1
                    break
                j += 1
            _blank(buf, i, j)
            i = j
            continue

        if ch == '"':
            j = i + 1
            while j < n:
                c = text[j]
                if c == "\\":
                    j += 2
                    continue
                if c == '"':
                    j += 1
                    break
                if (c == "{" and j + 1 < n and text[j + 1] == "$") or (
                    c == "$" and j + 1 < n and text[j + 1] == "{"
                ):
                    depth = 1
                    j += 2
                    while j < n and depth > 0:
                        ic = text[j]
                        if ic == "'":
                            j += 1
                            while j < n and text[j] != "'":
                                j += 2 if text[j] == "\\" else 1
                            j += 1
                        elif ic == '"':
                            j += 1
                            while j < n and text[j] != '"':
                                j += 2 if text[j] == "\\" else 1
                            j += 1
                        elif ic == "{":
                            depth += 1
                            j += 1
                        elif ic == "}":
                            depth -= 1
                            j += 1
                        else:
                            j += 1
                    continue
                j += 1
            _blank(buf, i, j)
            i = j
            continue

        if ch == "<" and text.startswith("<<<", i):
            hm = HEREDOC_START.match(text, i)
            if hm:
                label = hm.group(2)
                j = hm.end()
                while j < n:
                    ls = j
                    while ls < n and text[ls] in (" ", "\t"):
                        ls += 1
                    if text.startswith(label, ls):
                        after = ls + len(label)
                        if after == n or not _is_ident(text[after]):
                            j = after
                            break
                    nl = text.find("\n", j)
                    if nl == -1:
                        j = n
                        break
                    j = nl + 1
                _blank(buf, i, j)
                i = j
                continue

        i += 1

    return "".join(buf)


def _match_delim(text: str, pos: int, open_ch: str, close_ch: str) -> int:
    """اندیسِ کاراکتر پس از بستهٔ متناظر با `open_ch` در `pos` (یا `-1`)."""
    depth = 0
    for idx in range(pos, len(text)):
        c = text[idx]
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return idx + 1
    return -1


def _find_function_bodies(masked: str) -> dict[int, tuple[set[str], int, int]]:
    """نگاشتِ اندیسِ `{` آغاز هر تابع به `(متغیرهای use، آغاز پرانتز پارامتر، پایان پرانتز)`."""
    bodies: dict[int, tuple[set[str], int, int]] = {}
    n = len(masked)
    for m in FUNC_HEAD.finditer(masked):
        # فراخوانی متد با نام `function` (مثل `$x->function()`) را رد کن.
        prev = m.start() - 1
        while prev >= 0 and masked[prev].isspace():
            prev -= 1
        if prev >= 0 and (
            masked[prev] == "$" or (prev >= 1 and masked[prev - 1 : prev + 1] in ("->", "::"))
        ):
            continue

        open_paren = m.end() - 1
        after_params = _match_delim(masked, open_paren, "(", ")")
        if after_params == -1:
            continue

        k = after_params
        while k < n and masked[k].isspace():
            k += 1

        use_vars: set[str] = set()
        um = USE_CLAUSE.match(masked, k)
        if um:
            use_vars = set(VAR_NAME.findall(um.group(1)))
            k = um.end()

        # عبور از نوع بازگشتی اختیاری (`: ?string`, `: array|false`, ...) تا `{` یا `;`.
        while k < n and masked[k] not in ("{", ";"):
            k += 1
        if k < n and masked[k] == "{":
            bodies[k] = (use_vars, open_paren, after_params)
    return bodies


def _partition_scopes(
    masked: str,
) -> tuple[list[int], list[int], dict[int, str], dict[int, tuple[int, set[str]]]]:
    """متن پوشانده‌شده را به حوزه‌های جداگانهٔ تابع و سطح بالا می‌شکند."""
    func_bodies = _find_function_bodies(masked)
    # برای این‌که مقدار پیش‌فرض پارامتر (مثل `function f( $a = array() )`) به
    # حوزهٔ بیرونی نشت نکند، پرانتز پارامترها را به حوزهٔ خود تابع می‌سپاریم.
    param_buf: list[str] = list(masked)
    func_params_text: dict[int, str] = {}
    for brace_idx, (_, open_paren, after_params) in func_bodies.items():
        func_params_text[brace_idx] = masked[open_paren:after_params]
        _blank(param_buf, open_paren, after_params)
    masked_no_params = "".join(param_buf)

    next_id = 1
    # پشتهٔ (scope_id, brace_depth_at_entry)
    stack: list[tuple[int, int]] = [(0, 0)]
    chunks: dict[int, list[str]] = {0: []}
    closure_meta: dict[int, tuple[int, set[str]]] = {}
    span_starts: list[int] = [0]
    span_scopes: list[int] = [0]

    def switch(pos: int, new_sid: int) -> None:
        if pos == span_starts[-1]:
            span_scopes[-1] = new_sid
        else:
            span_starts.append(pos)
            span_scopes.append(new_sid)

    depth = 0
    seg_start = 0
    for idx, ch in enumerate(masked_no_params):
        if ch == "{":
            depth += 1
            if idx in func_bodies:
                cur_sid = stack[-1][0]
                chunks[cur_sid].append(masked_no_params[seg_start:idx])
                sid = next_id
                next_id += 1
                chunks[sid] = [func_params_text[idx]]
                closure_meta[sid] = (cur_sid, func_bodies[idx][0])
                stack.append((sid, depth))
                seg_start = idx
                switch(idx, sid)
        elif ch == "}":
            if len(stack) > 1 and depth == stack[-1][1]:
                cur_sid = stack[-1][0]
                chunks[cur_sid].append(masked_no_params[seg_start : idx + 1])
                stack.pop()
                seg_start = idx + 1
                switch(idx + 1, stack[-1][0])
            depth = max(0, depth - 1)

    chunks[stack[-1][0]].append(masked_no_params[seg_start:])
    scope_texts = {sid: " ".join(parts) for sid, parts in chunks.items()}
    return span_starts, span_scopes, scope_texts, closure_meta


def _strip_outer_parens(expr: str) -> str:
    expr = expr.strip()
    while expr.startswith("(") and expr.endswith(")"):
        if _match_delim(expr, 0, "(", ")") == len(expr):
            expr = expr[1:-1].strip()
        else:
            break
    return expr


def _split_top_ternary(expr: str) -> tuple[str, str, str] | None:
    """اگر `expr` در سطح بالا `cond ? then : else` باشد (نه `?:` و نه `??`)، می‌شکند."""
    n = len(expr)
    paren = bracket = brace = 0
    q_pos = -1
    q_depth = 0
    i = 0
    while i < n:
        c = expr[i]
        if c == "(":
            paren += 1
        elif c == ")":
            paren = max(0, paren - 1)
        elif c == "[":
            bracket += 1
        elif c == "]":
            bracket = max(0, bracket - 1)
        elif c == "{":
            brace += 1
        elif c == "}":
            brace = max(0, brace - 1)
        elif paren == bracket == brace == 0:
            nxt = expr[i + 1] if i + 1 < n else ""
            if c == "?":
                if nxt in ("?", ":") or expr[i : i + 3] == "?->":
                    i += 2
                    continue
                if q_pos == -1:
                    q_pos = i
                q_depth += 1
            elif c == ":" and nxt != ":" and q_pos != -1:
                q_depth -= 1
                if q_depth == 0:
                    return expr[:q_pos], expr[q_pos + 1 : i], expr[i + 1 :]
        i += 1
    return None


def _expr_passes_array(expr: str, arrays: set[str]) -> str | None:
    """اگر عبارت می‌تواند مستقیماً یک متغیر آرایه‌ای برگرداند، نام آن را برمی‌گرداند."""
    expr = _strip_outer_parens(expr)
    if not expr:
        return None

    # اگر کل عبارت یک شرط سه‌تایی است، هر دو شاخه را مستقل بررسی کن؛
    # در `cond ? then : else`، شرطِ بولی به رشته تبدیل نمی‌شود (برخلاف `?:` و `??`).
    ternary = _split_top_ternary(expr)
    if ternary is not None:
        _, then_expr, else_expr = ternary
        return _expr_passes_array(then_expr, arrays) or _expr_passes_array(else_expr, arrays)

    m = LEADING_VAR.match(expr)
    if not m:
        return None

    var = m.group(1)
    rest = expr[m.end() :].lstrip()

    if var not in arrays:
        return None

    # دسترسی به درایه/ویژگی یا مقایسهٔ بولی، خودِ آرایه را به رشته تبدیل نمی‌کند.
    if rest and SAFE_CONTINUATION.match(rest):
        return None

    return var


def _extract_first_arg(masked: str, open_paren: int) -> str | None:
    end = _match_delim(masked, open_paren, "(", ")")
    if end == -1:
        return None
    inner = masked[open_paren + 1 : end - 1]
    paren = bracket = brace = 0
    for idx, c in enumerate(inner):
        if c == "(":
            paren += 1
        elif c == ")":
            paren = max(0, paren - 1)
        elif c == "[":
            bracket += 1
        elif c == "]":
            bracket = max(0, bracket - 1)
        elif c == "{":
            brace += 1
        elif c == "}":
            brace = max(0, brace - 1)
        elif c == "," and paren == bracket == brace == 0:
            return inner[:idx]
    return inner


def theme_root() -> Path:
    """پوشهٔ قالب؛ با متغیر محیطی SA_THEME_DIR قابل تغییر است (برای آزمون خودِ نگهبان)."""
    return Path(os.environ.get("SA_THEME_DIR", DEFAULT_THEME))


def php_files() -> list[Path]:
    root = theme_root()
    if not root.is_dir():
        return []
    return sorted(p for p in root.rglob("*.php") if "/tests/" not in p.as_posix())


def _array_vars(text: str) -> set[str]:
    """نام متغیرهایی که در یک حوزه مقدار آرایه می‌گیرند."""
    names = set(ARRAY_ASSIGN_LITERAL.findall(text))
    names |= set(ARRAY_ASSIGN_CALL.findall(text))
    return names


def _scope_array_vars(
    scope_texts: dict[int, str], closure_meta: dict[int, tuple[int, set[str]]]
) -> dict[int, set[str]]:
    """متغیرهای آرایه‌ای هر حوزه را با احتساب `global` و `use(...)` محاسبه می‌کند."""
    arrays_by_scope = {sid: _array_vars(body) for sid, body in scope_texts.items()}
    globals_by_scope = {
        sid: {v for decl in GLOBAL_DECL.findall(body) for v in VAR_NAME.findall(decl)}
        for sid, body in scope_texts.items()
    }

    changed = True
    while changed:
        changed = False
        top = arrays_by_scope[0]
        for sid, gvars in globals_by_scope.items():
            if sid == 0 or not gvars:
                continue
            added = gvars & top
            if not added.issubset(arrays_by_scope[sid]):
                arrays_by_scope[sid] |= added
                changed = True
        for sid, (parent, use_vars) in closure_meta.items():
            if not use_vars:
                continue
            added = use_vars & arrays_by_scope[parent]
            if not added.issubset(arrays_by_scope[sid]):
                arrays_by_scope[sid] |= added
                changed = True

    return arrays_by_scope


def findings() -> list[tuple[str, int, str, str]]:
    out: list[tuple[str, int, str, str]] = []
    for path in php_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        # فیلتر سریع: فایل‌های دادهٔ بزرگ بدون هیچ فراخوانی esc_* نیاز به پوشاندن ندارند.
        if not RISKY.search(text):
            continue
        masked = _mask_php(text)
        span_starts, span_scopes, scope_texts, closure_meta = _partition_scopes(masked)
        arrays_by_scope = _scope_array_vars(scope_texts, closure_meta)
        if not any(arrays_by_scope.values()):
            continue

        raw_lines = text.splitlines()
        masked_lines = masked.splitlines()
        line_starts = [0]
        for idx, ch in enumerate(text):
            if ch == "\n":
                line_starts.append(idx + 1)

        for match in RISKY.finditer(masked):
            # فراخوانی متدِ هم‌نام (مثل `$obj->esc_html(...)`) را رد کن.
            prev = match.start() - 1
            while prev >= 0 and masked[prev].isspace():
                prev -= 1
            if prev >= 1 and masked[prev - 1 : prev + 1] in ("->", "::"):
                continue

            sid = span_scopes[bisect_right(span_starts, match.start()) - 1]
            arrays = arrays_by_scope[sid]
            if not arrays:
                continue

            arg = _extract_first_arg(masked, match.end() - 1)
            if arg is None:
                continue

            var = _expr_passes_array(arg, arrays)
            if var is None:
                continue

            lineno = bisect_right(line_starts, match.start())
            masked_line = masked_lines[lineno - 1] if lineno <= len(masked_lines) else ""
            # اگر همان خط (بیرون از توضیح/رشته) محافظت دارد، ایراد نیست.
            if GUARD_CALL.search(masked_line):
                continue

            snippet = raw_lines[lineno - 1].strip()[:120] if lineno <= len(raw_lines) else ""
            out.append((path.as_posix(), lineno, var, snippet))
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

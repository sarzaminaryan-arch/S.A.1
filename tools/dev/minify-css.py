#!/usr/bin/env python3
"""فاز ۶ (Core Web Vitals): مینیفای محافظه‌کارانهٔ برگه‌های CSS قالب فرزند.

python3 tools/dev/minify-css.py            # child.css و m3.css → *.min.css
python3 tools/dev/minify-css.py --check    # فقط بررسی هم‌گامی (برای CI)

خروجی با سرآیند «source-sha256» ساخته می‌شود تا tests/test-css-min.php و
functions.php بتوانند کهنه‌بودن فایل مینیفای را تشخیص دهند. رشته‌ها، url() و
فاصله‌های داخل پرانتز (calc / color-mix) دست نمی‌خورند.
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CSS = ROOT / 'wp-content/themes/sarzaminaryan-child/assets/css'
FILES = ('child.css', 'm3.css')


def minify(src: str) -> str:
    out, i, n = [], 0, len(src)
    depth = 0
    while i < n:
        c = src[i]
        if c == '/' and src.startswith('/*', i):
            j = src.find('*/', i + 2)
            i = n if j < 0 else j + 2
            continue
        if c in '"\'':
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == '\\' else 1
            out.append(src[i:j + 1])
            i = j + 1
            continue
        if c == '(':
            depth += 1
        elif c == ')':
            depth = max(0, depth - 1)
        if c.isspace():
            j = i
            while j < n and src[j].isspace():
                j += 1
            prev = out[-1][-1] if out else ''
            nxt = src[j] if j < n else ''
            if depth == 0 and (prev in '{};:,>+~' or nxt in '{};,>+~' or (nxt == ':' and prev != ')') or prev == '' or nxt == ''):
                pass
            elif depth == 0 and nxt == ')':
                pass
            else:
                out.append(' ')
            i = j
            continue
        out.append(c)
        i += 1
    text = ''.join(out)
    text = re.sub(r';+}', '}', text)
    text = re.sub(r'(?<![\w-])0\.(\d)', r'.\1', text)
    return text


def header(src_bytes: bytes) -> str:
    return '/* sa-min source-sha256:%s */\n' % hashlib.sha256(src_bytes).hexdigest()


def main(check: bool) -> int:
    stale = []
    for name in FILES:
        src = CSS / name
        dst = CSS / name.replace('.css', '.min.css')
        data = src.read_bytes()
        want = header(data) + minify(data.decode('utf-8'))
        if check:
            if not dst.exists() or dst.read_text('utf-8') != want:
                stale.append(name)
            continue
        dst.write_text(want, 'utf-8', newline='\n')
        print('%s: %d -> %d bytes' % (name, len(data), len(want.encode('utf-8'))))
    if stale:
        print('STALE: ' + ', '.join(stale) + ' (run tools/dev/minify-css.py)')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main('--check' in sys.argv[1:]))

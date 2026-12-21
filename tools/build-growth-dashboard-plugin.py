#!/usr/bin/env python3
"""بیلد ZIP قابل‌نصب افزونهٔ گزارش رشد از روی سورس مخزن.

    python3 tools/build-growth-dashboard-plugin.py release/sarzamin-growth-dashboard-1.1.0.zip

ریشهٔ ZIP پوشهٔ sarzamin-growth-dashboard/ است (همان ساختار نصب وردپرس).
پوشه‌های کش و فایل‌های موقت وارد بسته نمی‌شوند؛ tests/ حذف نمی‌شود چون
خطر ندارد، ولی برای بستهٔ تمیزتربه‌استثنای آن آزاد است — فعلی: شامل است.
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_DIR = ROOT / 'wp-content' / 'plugins' / 'sarzamin-growth-dashboard'
SLUG = 'sarzamin-growth-dashboard'
EXCLUDE_SUFFIXES = {'.pyc', '.zip', '.sha256'}
EXCLUDE_DIRS = {'__pycache__', '.git'}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print('usage: build-growth-dashboard-plugin.py <output.zip>', file=sys.stderr)
        return 2
    out = Path(argv[1])
    if not (PLUGIN_DIR / f'{SLUG}.php').is_file():
        print(f'plugin main file missing: {PLUGIN_DIR}', file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(PLUGIN_DIR.rglob('*')):
            if path.is_dir() or any(part in EXCLUDE_DIRS for part in path.relative_to(PLUGIN_DIR).parts):
                continue
            if path.suffix in EXCLUDE_SUFFIXES:
                continue
            archive.write(path, f'{SLUG}/{path.relative_to(PLUGIN_DIR)}')
            count += 1
    print(f'built {out} with {count} files')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ساخت کامل مجموعهٔ ۳۶ اینفوگرافیک مینیمال، تمیز و سه‌بعدی با شیشه‌ای براق (سری موضوعی).

خروجی در مسیر:
  tools/instagram/output/infographics_3d/<نام-پوشه>/
    - infographic.jpg   (1080×1350)
    - grid-square.jpg   (1080×1080)
    - story.jpg         (1080×1920)
    - کپشن و کامنت.txt
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from render_infographic_3d import render_topic_bundle
from topics_infographics_3d import TOPICS_3D

OUT_ROOT = 'tools/instagram/output/infographics_3d'


def main():
    t0 = time.time()
    os.makedirs(OUT_ROOT, exist_ok=True)
    only = set(sys.argv[1:])
    count = 0
    for topic in TOPICS_3D:
        if only and topic['slug'] not in only:
            continue
        res = render_topic_bundle(topic, OUT_ROOT)
        count += 1
        print(f"[{count:02d}/{len(TOPICS_3D)}] OK: {topic['folder']} ({topic['archetype']}, {topic['palette']}) -> {res['infographic']}")
    dt = time.time() - t0
    print(f"\nDONE — Rendered {count} 3D glossy minimal infographics in {dt:.1f}s -> {OUT_ROOT}")


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""نگهبان کیفیت (QA) برای مجموعهٔ ۳۶ اینفوگرافیک سه‌بعدی و شیشه‌ای براق."""

import os
import re
import sys
from fontTools.ttLib import TTFont
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from topics_infographics_3d import TOPICS_3D
from render_infographic_3d import FONT_BOLD, PALETTES, W, H, GRID_W, GRID_H, STORY_W, STORY_H

OUT_ROOT = 'tools/instagram/output/infographics_3d'


def _load_live_urls():
    urls = {'https://sarzaminaryan.ir/'}
    for fn in ('docs/live-site/articles-province.md', 'docs/live-site/articles-city.md'):
        if os.path.exists(fn):
            txt = open(fn, encoding='utf-8').read()
            for m in re.findall(r'https://sarzaminaryan\.ir/(?:province|city)/[a-z0-9-]+/', txt):
                urls.add(m)
    return urls


def _collect_strings(obj, out):
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in ('slug', 'palette', 'archetype', 'cta_url'):
                continue
            _collect_strings(v, out)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _collect_strings(v, out)


def main():
    assert len(TOPICS_3D) == 36, f"Expected 36 topics, got {len(TOPICS_3D)}"

    cmap = TTFont(FONT_BOLD).getBestCmap()
    ignore_chars = {'\n', '\r', '\t', ' ', '\u200c', '\u200d', '\u200f', '\u200e'}
    live_urls = _load_live_urls()

    seen_slugs = set()
    seen_folders = set()
    archetypes = set()

    for t in TOPICS_3D:
        slug = t['slug']
        folder = t['folder']
        assert slug not in seen_slugs, f"Duplicate slug: {slug}"
        assert folder not in seen_folders, f"Duplicate folder: {folder}"
        seen_slugs.add(slug)
        seen_folders.add(folder)

        assert t['palette'] in PALETTES, f"Unknown palette: {t['palette']} in {slug}"
        assert t['archetype'] in ('podium3d', 'bars3d', 'duel3d', 'tiers3d'), f"Unknown archetype in {slug}"
        archetypes.add(t['archetype'])

        # منبع و سال اجباری
        assert t.get('source') and t.get('year'), f"Missing source/year in {slug}"

        # هشتگ‌ها (۳ تا ۴ هشتگ) + حضور برند وبسایت در کپشن
        ht = [tok for tok in t['caption'].split() if tok.startswith('#')]
        assert 3 <= len(ht) <= 4, f"{slug}: expected 3-4 hashtags, got {len(ht)} ({ht})"
        assert 'sarzaminaryan.ir' in t['caption'], f"{slug}: missing sarzaminaryan.ir in caption"

        # بررسی لینک زندهٔ سایت
        assert t['cta_url'] in live_urls, f"{slug}: unverified URL {t['cta_url']}"

        # بررسی کامل گلیف‌ها
        texts = []
        _collect_strings(t, texts)
        for s in texts:
            for ch in s:
                if ch in ignore_chars:
                    continue
                assert ord(ch) in cmap, f"{slug}: missing glyph U+{ord(ch):04X} ({ch!r}) in {s!r}"

        # بررسی فایل‌های خروجی و ابعاد
        d = os.path.join(OUT_ROOT, folder)
        for fn, exp_size in (
            ('infographic.jpg', (W, H)),
            ('grid-square.jpg', (GRID_W, GRID_H)),
            ('story.jpg', (STORY_W, STORY_H)),
        ):
            p = os.path.join(d, fn)
            assert os.path.exists(p), f"Missing output: {p}"
            with Image.open(p) as im:
                assert im.size == exp_size, f"{p}: expected {exp_size}, got {im.size}"
        txt_p = os.path.join(d, 'کپشن و کامنت.txt')
        assert os.path.exists(txt_p) and os.path.getsize(txt_p) > 200, f"Missing/tiny caption file: {txt_p}"

    assert archetypes == {'podium3d', 'bars3d', 'duel3d', 'tiers3d'}, f"Missing archetype coverage: {archetypes}"
    print(f"ALL 3D INFOGRAPHIC QA TESTS PASSED! ({len(TOPICS_3D)} topics · 4 3D archetypes · {len(TOPICS_3D)*4} files verified)")


if __name__ == '__main__':
    main()

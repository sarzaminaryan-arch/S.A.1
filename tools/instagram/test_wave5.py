#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""نگهبان کیفیت (QA) موج ۵ — امنیت، تصادف، ترافیک و بلایای طبیعی (زمینهٔ روشن).

بررسی‌ها:
1. یکتا بودن اسلاگ/پوشه، وجود پالت و چیدمان معتبر
2. پشتیبانی همهٔ گلیف‌های فارسی در فونت Vazirmatn-Bold
3. قواعد کپشن: ۸ تا ۱۰ هشتگ، وجود سلب مسئولیت، ارجاع به sarzaminaryan.ir،
   و نبود نام منابع بیرونی در متن انتشارپذیر (قانون ۲.۰)
4. اعتبار لینک سایت (از فهرست صفحات زندهٔ مخزن)
5. خروجی: ۱۰ پست × (post.jpg ۱۰۸۰×۱۳۵۰ + story.jpg ۱۰۸۰×۱۹۲۰ + کپشن.txt)
"""

import os
import re
import sys

from fontTools.ttLib import TTFont
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bank_wave5_security import POSTS_W5
from render_wave5_light import FONT_BOLD, PALETTES, LAYOUTS, W, H, STORY_W, STORY_H

OUT_ROOT = 'tools/instagram/output/wave5_light'

# نام منابع بیرونی که نباید در متن انتشارپذیر اینستاگرام بیاید (قانون ۲.۰)
FORBIDDEN_SOURCE_WORDS = ('Numbeo', 'WHO', 'ویکی‌پدیا', 'Wikipedia', 'ایران‌استاتیس')


def _load_live_urls():
    urls = {'https://sarzaminaryan.ir/'}
    for fn in ('docs/live-site/articles-province.md', 'docs/live-site/articles-city.md'):
        if os.path.exists(fn):
            txt = open(fn, encoding='utf-8').read()
            for m in re.findall(r'https://sarzaminaryan\.ir/(?:province|city)/[a-z0-9-]+/', txt):
                urls.add(m)
    return urls


def _image_text(post):
    """متن‌هایی که روی تصویر رندر می‌شوند (بررسی گلیف فقط برای همین‌ها لازم است)."""
    chunks = [post['headline'], post['subline'], post['kicker'], post['title'],
              post['category'], post.get('hero_value', ''), post.get('hero_unit', ''),
              post.get('hero_label', ''), post.get('insight', ''), post.get('story_note', ''),
              post.get('disclaimer', '')]
    for label, value, note in post.get('stats', []):
        chunks += [label, value, note]
    for name, value, _ in post.get('rows', []):
        chunks += [name, value]
    return '\n'.join(c for c in chunks if c)


def _public_text(post):
    """متن‌هایی که واقعاً منتشر می‌شوند (نه یادداشت داخلی)."""
    chunks = [post['caption'], post['first_comment'], post['headline'], post['subline'],
              post['kicker'], post['hero_label'], post.get('insight', ''), post.get('story_note', '')]
    for label, value, note in post.get('stats', []):
        chunks += [label, value, note]
    for name, value, _ in post.get('rows', []):
        chunks += [name, value]
    return '\n'.join(c for c in chunks if c)


def main():
    assert len(POSTS_W5) == 10, f'Expected 10 posts, got {len(POSTS_W5)}'

    cmap = TTFont(FONT_BOLD).getBestCmap()
    ignore_chars = {'\n', '\r', '\t', ' ', '\u200c', '\u200d', '\u200f', '\u200e'}
    live_urls = _load_live_urls()
    allowed_layouts = set(LAYOUTS)

    seen_slugs, seen_folders = set(), set()
    for p in POSTS_W5:
        slug, folder = p['slug'], p['folder']
        assert slug not in seen_slugs, f'Duplicate slug: {slug}'
        assert folder not in seen_folders, f'Duplicate folder: {folder}'
        seen_slugs.add(slug)
        seen_folders.add(folder)

        assert p['palette'] in PALETTES, f'{slug}: unknown palette {p["palette"]}'
        assert p['layout'] in allowed_layouts, f'{slug}: unknown layout {p["layout"]}'
        assert p.get('disclaimer'), f'{slug}: missing disclaimer (RULES 2.2)'
        assert p.get('source_primary'), f'{slug}: missing documented source'
        assert p.get('year'), f'{slug}: missing data year'
        assert p['cta_url'] in live_urls, f'{slug}: unverified URL {p["cta_url"]}'
        assert len(p.get('rows', [])) >= 2 or len(p.get('stats', [])) >= 3, \
            f'{slug}: needs at least 2 rows or 3 stats'
        assert len(p['hero_value']) <= 12, f'{slug}: hero_value too long for layout'

        # گلیف‌ها
        for ch in _image_text(p):
            if ch in ignore_chars:
                continue
            assert ord(ch) in cmap, f'{slug}: glyph missing in font → {ch!r} (U+{ord(ch):04X})'

        # کپشن: هشتگ ۸ تا ۱۰ + سلب مسئولیت + سایت
        tags = re.findall(r'#[\w\u200c0-9_]+', p['caption'])
        assert 8 <= len(tags) <= 10, f'{slug}: hashtag count {len(tags)} (need 8..10)'
        assert 'sarzaminaryan.ir' in p['caption'], f'{slug}: caption missing site link'
        assert 'قطعی' in p['caption'] or 'تخمین' in p['caption'] or 'تقریبی' in p['caption'], \
            f'{slug}: caption needs a non-definitive wording'
        assert '👇' in p['first_comment'], f'{slug}: first comment needs engagement question'
        assert p['first_comment'].startswith('✅'), f'{slug}: first comment must start with ✅'

        # قانون ۲.۰: نام منبع بیرونی در متن انتشارپذیر نباشد
        public = _public_text(p) + p['caption'] + p['first_comment']
        for word in FORBIDDEN_SOURCE_WORDS:
            assert word not in public, f'{slug}: external source named publicly → {word}'

        # فایل‌های خروجی
        out_dir = os.path.join(OUT_ROOT, folder)
        post_jpg = os.path.join(out_dir, 'post.jpg')
        story_jpg = os.path.join(out_dir, 'story.jpg')
        caption_txt = os.path.join(out_dir, 'کپشن.txt')
        for f in (post_jpg, story_jpg, caption_txt):
            assert os.path.exists(f), f'{slug}: missing output {f}'

        with Image.open(post_jpg) as im:
            assert im.size == (W, H), f'{slug}: post.jpg is {im.size}, expected {(W, H)}'
            assert im.mode == 'RGB', f'{slug}: post.jpg must be RGB (Instagram-safe)'
            assert os.path.getsize(post_jpg) < 1_000_000, f'{slug}: post.jpg over 1 MB'
        with Image.open(story_jpg) as im:
            assert im.size == (STORY_W, STORY_H), f'{slug}: story.jpg is {im.size}'
            assert os.path.getsize(story_jpg) < 1_000_000, f'{slug}: story.jpg over 1 MB'

        txt = open(caption_txt, encoding='utf-8').read()
        assert '--- کپشن پست' in txt and '--- کامنت اول' in txt, f'{slug}: caption file structure'
        assert 'یادداشت داخلی منبع' in txt, f'{slug}: internal source note missing'

    print('ALL WAVE-5 QA TESTS PASSED! '
          f'({len(POSTS_W5)} posts · {len(seen_slugs)} unique slugs · {len(LAYOUTS)} layouts · '
          f'{len(POSTS_W5) * 3} output files verified)')


if __name__ == '__main__':
    main()

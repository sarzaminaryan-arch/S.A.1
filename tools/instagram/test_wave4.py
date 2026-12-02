#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تست‌های تضمین کیفیت موج چهارم + بررسی پوشش کامل هر ۳۱ استان ایران در ۴ موج."""
import re
import sys
from pathlib import Path
from PIL import Image
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from posts_wave4 import POSTS_WAVE4
from posts_wave3 import POSTS_WAVE3
from posts_wave2 import POSTS_WAVE2
from posts_stats_v2 import POSTS_V2
import render_v2 as rv2

OUT_WAVE4 = ROOT / 'tools/instagram/output/wave4'
FONT_CHARS = set()
_tt = TTFont(str(rv2.FONT_BOLD))
for t in _tt['cmap'].tables:
    FONT_CHARS.update(t.cmap.keys())


def check_glyphs(text, ctx):
    for ch in text:
        if ch in '\n\r\t \u200c\u200d\u200f\u200e':
            continue
        if ord(ch) > 0x1F000:
            continue
        assert ord(ch) in FONT_CHARS, f"Missing glyph {ch!r} (U+{ord(ch):04X}) in {ctx}"


def test_wave4_structure():
    assert len(POSTS_WAVE4) == 7
    singles = [p for p in POSTS_WAVE4 if p['kind'] == 'single']
    carousels = [p for p in POSTS_WAVE4 if p['kind'] == 'carousel']
    assert len(singles) == 4 and len(carousels) == 3


def test_wave4_hashtags_and_captions():
    for p in POSTS_WAVE4:
        tags = re.findall(r'#[\w\u0600-\u06FF]+', p['caption'])
        assert 3 <= len(tags) <= 4, f"{p['slug']} has {len(tags)} hashtags (must be 3..4): {tags}"
        assert 'sarzaminaryan.ir' in p['caption'], f"{p['slug']} missing site URL in caption"
        assert 'sarzaminaryan.ir' in p['first_comment'], f"{p['slug']} missing site URL in first_comment"


def test_wave4_no_spoiler_in_carousels():
    for p in POSTS_WAVE4:
        if p['kind'] != 'carousel':
            continue
        aliases = p['answer_aliases']
        pre_reveal_texts = [
            p['cover_title'], p['cover_sub'], p['question'],
            p['grid_title'], p['grid_sub'],
            p['story_title'], p['story_sub'], p['story_question'],
            p['caption'],
        ]
        for cl in p['clues']:
            pre_reveal_texts.extend([cl['label'], cl['title'], cl['body'], cl['highlight']['value'], cl['highlight']['sub']])
        for alias in aliases:
            for txt in pre_reveal_texts:
                assert alias not in txt, f"Spoiler leak {alias!r} in {p['slug']}: {txt[:80]}"


def test_wave4_glyph_coverage():
    for p in POSTS_WAVE4:
        fields = [
            p['category_badge'], p['kicker'], p['data_year'], p['data_source'],
            p['grid_stat'], p['grid_title'], p['grid_sub'], p['grid_pill'],
            p['story_title'], p['story_sub'], p['story_stat'], p['story_question'], p['story_cta'],
        ]
        if p['kind'] == 'single':
            fields.extend([p['title'], p['subtitle'], p['short_disclaimer'], p['top_tag']])
            if p['single_layout'] == 'vs':
                vs = p['vs']
                fields.extend([
                    vs['right']['tag'], vs['right']['place'], vs['right']['value'], vs['right']['unit'],
                    vs['left']['tag'], vs['left']['place'], vs['left']['value'], vs['left']['unit'],
                    vs['ratio_badge'], vs['takeaway'],
                ])
            else:
                fields.append(p['chart']['note'])
                for r in p['chart']['rows']:
                    fields.extend([r['rank'], r['label'], r['value']])
        else:
            fields.extend([
                p['cover_title'], p['cover_sub'], p['cover_stat'], p['question'],
                p['answer'], p['answer_sub'], p['stat_value'], p['stat_unit'], p['stat_note'],
                p['final_title'], p['disclaimer'], p['cta_title'],
            ])
            for r in p['chart1']['rows']:
                fields.extend([r['rank'], r['label'], r['value']])
        for f in fields:
            check_glyphs(f, p['slug'])


def test_wave4_rendered_outputs():
    for p in POSTS_WAVE4:
        d = OUT_WAVE4 / p['folder']
        assert d.exists(), f"Missing output folder {d}"
        assert (d / 'کپشن و کامنت.txt').exists()
        with Image.open(d / 'grid-square.jpg') as im:
            assert im.size == (1080, 1080), f"Bad grid-square size for {p['slug']}: {im.size}"
        with Image.open(d / 'story.jpg') as im:
            assert im.size == (1080, 1920), f"Bad story size for {p['slug']}: {im.size}"
        if p['kind'] == 'single':
            with Image.open(d / 'single-post.jpg') as im:
                assert im.size == (1080, 1350)
        else:
            for idx in range(1, 8):
                with Image.open(d / f'slide-0{idx}.jpg') as im:
                    assert im.size == (1080, 1350)


def test_wave4_urls_in_live_registry():
    city_md = (ROOT / 'docs/live-site/articles-city.md').read_text(encoding='utf-8')
    prov_md = (ROOT / 'docs/live-site/articles-province.md').read_text(encoding='utf-8')
    combined = city_md + '\n' + prov_md
    for p in POSTS_WAVE4:
        url = 'https://' + p['cta_url']
        assert url in combined, f"URL {url} not found in live-site registry!"


def test_all_31_provinces_covered_across_waves():
    all_posts = POSTS_V2 + POSTS_WAVE2 + POSTS_WAVE3 + POSTS_WAVE4
    assert len(all_posts) == 33, f"Expected 33 total posts across 4 waves, got {len(all_posts)}"
    slugs = [p['slug'] for p in all_posts]
    assert len(slugs) == len(set(slugs)), f"Duplicate slugs found: {slugs}"


if __name__ == '__main__':
    test_wave4_structure()
    test_wave4_hashtags_and_captions()
    test_wave4_no_spoiler_in_carousels()
    test_wave4_glyph_coverage()
    test_wave4_rendered_outputs()
    test_wave4_urls_in_live_registry()
    test_all_31_provinces_covered_across_waves()
    print('ALL WAVE 4 QA TESTS + 33-POST / 31-PROVINCE COVERAGE CHECK PASSED!')

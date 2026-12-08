#!/usr/bin/env python3
"""اعمال متن‌های بازنویسی‌شدهٔ w25 روی data/<slug>.json (فقط بخش‌های متنی و متن بندهای modern؛ sources و فیلدهای دیگر دست‌نخورده).
استفاده: python3 w25_prose_apply.py [slug ...]"""
import glob, importlib.util, json, sys, pathlib
HERE = pathlib.Path(__file__).parent
PROSE = {}
for f in sorted(glob.glob(str(HERE / 'w25_prose_*.py'))):
    spec = importlib.util.spec_from_file_location('m', f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    PROSE.update(m.PROSE)
only = set(sys.argv[1:])
SECS = ['intro','map','history','people','economy','stay','food']
for slug, pr in PROSE.items():
    if only and slug not in only: continue
    path = HERE / 'data' / f'{slug}.json'
    d = json.load(open(path, encoding='utf-8'))
    for s in SECS:
        if s in pr: d[s] = pr[s]
    if 'modern' in pr:
        for bi, texts in enumerate(pr['modern']):
            for pi, t in enumerate(texts):
                d['modern'][bi]['p'][pi]['p'] = t
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('applied', slug)

#!/usr/bin/env python3
"""سنجهٔ تکرار بین‌صفحه‌ای موج — شینگل ۸واژه‌ای روی متن پاراگراف‌ها.

`selected_template_filter` وقتی `--corpus` ندهی تکرار بین دو صفحه را نمی‌بیند و CI هم
هرگز `--corpus` ندارد؛ این ابزار همان سنجه را محلی اجرا می‌کند.

    python3 tools/wp-agent/replace_src/wave_overlap.py w23
    python3 tools/wp-agent/replace_src/wave_overlap.py w23 javanrud ravansar   # جزئیات یک جفت

هدف: هیچ جفتی بالای ۴ نباشد (بدترین جفتِ منتشرشدهٔ w21 = ۴).
"""
import sys,json,pathlib
sys.path.insert(0,'tools/wp-agent')
import selected_template_filter as F
reg=json.load(open('docs/live-site/registry/live-articles.json',encoding='utf-8'))['records']
city={r['slug']:r for r in reg if r.get('post_type')=='city'}
wave=sys.argv[1] if len(sys.argv)>1 else 'w23'
w=next(x for x in json.load(open('tools/wp-agent/data/county-waves.json',encoding='utf-8'))['waves'] if x['id']==wave)
slugs=[c['slug'] for c in w['counties']]
def pg(s):
    i=city[s]['wp_id']
    return F.page_from_files(pathlib.Path(f'tools/wp-agent/outbox/20261117-replace-{s}/{s}-{i}.html'),pathlib.Path(f'tools/wp-agent/outbox/20261117-replace-{s}/{s}-{i}.meta.json'))
G={}
for s in slugs:
    t=' '.join(par for _,_,par in pg(s).paragraphs())
    G[s]=F.shingles(t)
bad=sorted([(len(G[a]&G[b]),a,b) for i,a in enumerate(slugs) for b in slugs[i+1:] if len(G[a]&G[b])>4],reverse=True)
print('pairs>4 (paragraph text only):',len(bad))
for n,a,b in bad: print(n,a,b)
if len(sys.argv)>3:
    a,b=sys.argv[2],sys.argv[3]
    for x in sorted(G[a]&G[b]): print('  -',x)

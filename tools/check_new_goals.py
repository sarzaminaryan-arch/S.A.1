#!/usr/bin/env python3
"""Guard for content-catalog/new-goals/: every province figure covers all 31 provinces.

Run from anywhere: python3 tools/check_new_goals.py
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'content-catalog' / 'new-goals'
THEME = ROOT / 'wp-content' / 'themes' / 'sarzaminaryan-child'
sys.path.insert(0, str(ROOT))

from irangeo.registry import GeoRegistry  # noqa: E402


def read(name):
    with open(DATA / name, encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle))


def main():
    errors = []

    def check(ok, message):
        if not ok:
            errors.append(message)

    registry = {p.geo_id: p for p in GeoRegistry.load().provinces}
    provinces = read('province-data.csv')
    check([r['geo_id'] for r in provinces] == sorted(registry), 'province-data.csv: not the 31 provinces')
    for row in provinces:
        province = registry.get(row['geo_id'])
        check(province and (province.slug, province.name_fa) == (row['slug'], row['name_fa']), f"{row['geo_id']}: slug/name")
        for column, value in row.items():
            if column not in ('geo_id', 'slug', 'name_fa'):
                check(re.fullmatch(r'\d+(\.\d+)?', value or ''), f"{row['slug']}.{column}: {value!r} is not a number")

    sources = read('data-sources.csv')
    columns = list(provinces[0])[3:]
    check([r['column'] for r in sources if r['column'] != '-'] == columns, 'data-sources.csv: one row per column, same order')
    for row in sources:
        complete = row['provinces_covered'] == '31'
        check(complete == (row['use'] != 'rejected'), f"{row['indicator_fa']} {row['period_fa']}: only a 31-province release may be used")

    # The live unemployment table and this sheet must never drift apart.
    with open(ROOT / 'irangeo' / 'raw' / 'lfs_unemployment_1405_q2.csv', encoding='utf-8') as handle:
        live = {r['geo_id']: float(r['raw_value']) for r in csv.DictReader(handle)}
    check(live == {r['geo_id']: float(r['unemployment_1405_q2']) for r in provinces}, 'unemployment differs from irangeo/raw')

    counties = {c.geo_id: c for c in GeoRegistry.load().counties}
    welfare = read('county-welfare.csv')
    check(len({r['geo_id'] for r in welfare}) == len(welfare) == 428, 'county-welfare.csv: 428 different counties')
    for row in welfare:
        county = counties.get(row['geo_id'])
        check(county and (county.slug, county.name_fa, county.province_slug) == (row['slug'], row['county_fa'], row['province_slug']), f"county {row['geo_id']}: slug/name/province")
        check(0 < float(row['top_decile_pct']) < float(row['top3_deciles_pct']) < 100 - float(row['low3_deciles_pct']), f"county {row['slug']}: decile shares")
    cities = read('medical-cities.csv')
    members = [int(r['medical_members']) for r in cities]
    check(members == sorted(members, reverse=True) and [int(r['rank']) for r in cities] == list(range(1, len(cities) + 1)), 'medical-cities.csv: order')
    check(all(bool(r['hospitals']) == bool(r['hospitals_period_fa']) for r in cities), 'medical-cities.csv: a hospital count needs its year')
    check(sum(int(r['doctors_1405']) for r in provinces) == 176643, 'doctors_1405: not the national total')

    text = (THEME / 'data' / 'topics.php').read_text(encoding='utf-8')
    categories = set(re.findall(r"^\t'([a-z0-9-]+)'\s*=>", text, flags=re.M))
    parents = set(re.findall(r"'parent'\s*=> '([a-z0-9-]+)'", text))
    check(len(parents) == 2, 'data/topics.php: only two top-level categories')
    check('100-rankings' in categories - parents, 'data/topics.php: 100-rankings is a subcategory')
    block = re.search(r"'100-rankings' => array\(.*?'articles'\s*=> array\((.*?)\)", text, flags=re.S)
    planned_100 = re.findall(r"'([a-z0-9-]+)'", block.group(1)) if block else []
    rnk = json.loads((ROOT / 'content-catalog' / 'ranking-articles' / 'topics-100.json').read_text(encoding='utf-8'))['topics']
    check([row['slug'] for row in rnk] == planned_100, 'data/topics.php: RNK-001..100 planned in 100-rankings')
    topics = read('topics.csv')
    check([int(r['id']) for r in topics] == list(range(1, 68)), 'topics.csv: ids 1-67')
    for row in topics:
        check(row['category'] in categories - parents, f"topic {row['id']}: not a subcategory {row['category']}")
        check(row['article_status'] in ('ready', 'draft', 'queued', 'merged'), f"topic {row['id']}: status")
        check((row['article_status'] == 'merged') == bool(row['merged_into']), f"topic {row['id']}: merged_into")
    slugs = Counter(r['slug'] for r in topics if r['slug'])
    check(max(slugs.values()) == 1, 'topics.csv: duplicate slug')

    clubs = read('football-clubs.csv')
    known = {p.slug for p in registry.values()}
    for row in clubs:
        check(row['province_slug'] in known, f"club {row['id']}: province {row['province_slug']}")
        check(row['needs_check'] == 'no', f"club {row['id']}: open question")
    levels = Counter(r['league_1405_06'] for r in clubs)
    check(levels['premier-league'] == 18 and levels['azadegan'] == 16, f'clubs per league: {dict(levels)}')

    for message in errors:
        print('FAIL:', message)
    if not errors:
        print(f'OK: 31 provinces x {len(columns)} columns, {len(welfare)} counties, {len(topics)} topics, {len(clubs)} clubs.')
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())

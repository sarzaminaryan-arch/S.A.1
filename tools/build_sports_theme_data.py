#!/usr/bin/env python3
"""Generate the sports-hub data file for the child theme.

Reads the verified sports catalog and emits
``wp-content/themes/sarzaminaryan-child/data/sports.php``:

* clubs from ``content-catalog/sports/provinces/*-football.csv``
  (granular ``league_1405_06`` lives here, not in the unified table),
* born footballers from ``*-football-born.csv``,
* world-level athletes from ``*-sports.csv``.

Only rows with ``verified=yes`` are published; ``needs-check`` and ``no``
rows stay in the repo catalog and never reach the live site. Province and
county Persian names come from the irangeo registry.

Regenerate after every catalog change:

    python3 tools/build_sports_theme_data.py
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from irangeo.registry import GeoRegistry  # noqa: E402

PROVINCES_DIR = ROOT / "content-catalog" / "sports" / "provinces"
OUT = ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "data" / "sports.php"
COUNTIES_OUT = OUT.parent / 'sports-counties.php'

LEAGUE_FA = {
    "premier-league": "لیگ برتر",
    "azadegan": "لیگ آزادگان",
    "league-2": "لیگ دسته دوم",
    "league-3": "لیگ دسته سوم",
    "other": "سایر / تاریخی",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def php_str(value: str) -> str:
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def php_array(items: list[dict[str, str]], indent: int) -> str:
    pad = "\t" * indent
    if not items:
        return "array()"
    lines = ["array("]
    for item in items:
        lines.append(pad + "\tarray(")
        for key, value in item.items():
            lines.append(f"{pad}\t\t{php_str(key)} => {php_str(value)},")
        lines.append(pad + "\t),")
    lines.append(pad + ")")
    return "\n".join(lines)


def main() -> None:
    registry = GeoRegistry.load()
    province_name = {p.slug: p.name_fa for p in registry.provinces}
    county_name = {c.slug: c.name_fa for c in registry.counties}
    province_order = [p.slug for p in registry.provinces]

    provinces: list[dict[str, object]] = []
    for slug in province_order:
        clubs = []
        for row in read_csv(PROVINCES_DIR / f"{slug}-football.csv"):
            if row.get("verified") != "yes":
                continue
            clubs.append(
                {
                    "name": row["club_fa"],
                    "county": county_name.get(row["county_slug"], row["county_slug"]),
                    "county_slug": row["county_slug"],
                    "league": LEAGUE_FA.get(row["league_1405_06"], row["league_1405_06"]),
                    "stadium": row["stadium_fa"] if row["stadium_fa"] not in ("", "نامشخص") else "",
                    "status": row["status_fa"],
                    "intro": row["intro_fa"],
                    "players": row["famous_players_fa"]
                    if row["famous_players_fa"] not in ("", "— (بازیکن شاخص تأییدشده ثبت نشده)")
                    else "",
                }
            )

        born = []
        for row in read_csv(PROVINCES_DIR / f"{slug}-football-born.csv"):
            if row.get("verified") != "yes":
                continue
            born.append(
                {
                    "name": row["name_fa"],
                    "born": row["born_fa"] if row["born_fa"] != "نامشخص" else "",
                    "county": county_name.get(row["county_slug"], row["county_slug"]),
                    "county_slug": row["county_slug"],
                    "clubs": row["clubs_fa"],
                    "honours": row["honours_fa"],
                }
            )

        athletes = []
        for row in read_csv(PROVINCES_DIR / f"{slug}-sports.csv"):
            if row.get("verified") != "yes":
                continue
            athletes.append(
                {
                    "sport": row["sport_fa"],
                    "name": row["athlete_or_team_fa"],
                    "county": county_name.get(row["county_slug"], row["county_slug"]),
                    "county_slug": row["county_slug"],
                    "achievement": row["achievement_fa"],
                    "intro": row["intro_fa"],
                }
            )

        provinces.append(
            {
                "slug": slug,
                "name": province_name.get(slug, slug),
                "clubs": clubs,
                "born": born,
                "athletes": athletes,
            }
        )

    # «افتخارات ورزشی» per-county map (v2.55.3) — same verified rows, regrouped by county_slug.
    counties: dict[str, dict[str, object]] = {}
    for province in provinces:
        for kind, items in (
            ("clubs", province["clubs"]),
            ("born", province["born"]),
            ("athletes", province["athletes"]),
        ):
            for item in items:  # type: ignore[union-attr]
                cslug = str(item.get("county_slug") or "")  # type: ignore[union-attr]
                if not cslug:
                    continue
                bucket = counties.setdefault(
                    cslug,
                    {
                        "name": county_name.get(cslug, cslug),
                        "province": str(province["slug"]),
                        "province_name": str(province["name"]),
                        "clubs": [],
                        "born": [],
                        "athletes": [],
                    },
                )
                trimmed = {k: v for k, v in item.items() if k not in ("county", "county_slug")}
                bucket[kind].append(trimmed)  # type: ignore[index]

    total_clubs = sum(len(p["clubs"]) for p in provinces)  # type: ignore[arg-type]
    total_born = sum(len(p["born"]) for p in provinces)  # type: ignore[arg-type]
    total_athletes = sum(len(p["athletes"]) for p in provinces)  # type: ignore[arg-type]
    print(
        f"sports data: {len(provinces)} provinces, {total_clubs} clubs, "
        f"{total_born} born footballers, {total_athletes} world athletes (verified only)"
    )
    print(f"county honors map: {len(counties)} counties")

    header = (
        "<?php\n"
        "/**\n"
        " * GENERATED FILE — do not edit by hand.\n"
        " * Source: content-catalog/sports/provinces/* via tools/build_sports_theme_data.py.\n"
        " * Only rows with verified=yes are published; needs-check / no rows never reach\n"
        " * the live site. League labels are the granular 1405-06 values from the\n"
        " * province deep dives (the unified table keeps league_1405_06='other').\n"
        " *\n"
        " * @package Sarzaminaryan_Child\n"
        " * @since   2.55.0\n"
        " */\n\n"
        "if ( ! defined( 'ABSPATH' ) ) {\n\texit;\n}\n\n"
        "return array(\n"
    )
    body_lines = []
    for province in provinces:
        body_lines.append("\t" + php_str(province["slug"]) + " => array(")  # type: ignore[arg-type]
        body_lines.append("\t\t'name' => " + php_str(province["name"]) + ",")  # type: ignore[arg-type]
        body_lines.append("\t\t'clubs' => " + php_array(province["clubs"], 2) + ",")  # type: ignore[arg-type]
        body_lines.append("\t\t'born' => " + php_array(province["born"], 2) + ",")  # type: ignore[arg-type]
        body_lines.append("\t\t'athletes' => " + php_array(province["athletes"], 2) + ",")  # type: ignore[arg-type]
        body_lines.append("\t),")
    OUT.write_text(header + "\n".join(body_lines) + "\n);\n", encoding="utf-8")
    print(f"wrote {OUT}")

    counties_header = (
        "<?php\n"
        "/**\n"
        " * GENERATED FILE — do not edit by hand.\n"
        " * Source: content-catalog/sports/provinces/* via tools/build_sports_theme_data.py.\n"
        " * باکس «افتخارات ورزشی» شهرستان‌ها (v2.55.3) — فقط ردیف‌های verified=yes.\n"
        " *\n"
        " * @package Sarzaminaryan_Child\n"
        " * @since   2.55.3\n"
        " */\n\n"
        "if ( ! defined( 'ABSPATH' ) ) {\n\texit;\n}\n\n"
        "return array(\n"
    )
    county_lines = []
    for cslug in sorted(counties):
        c = counties[cslug]
        county_lines.append("\t" + php_str(cslug) + " => array(")
        county_lines.append("\t\t'name' => " + php_str(str(c["name"])) + ",")
        county_lines.append("\t\t'province' => " + php_str(str(c["province"])) + ",")
        county_lines.append("\t\t'province_name' => " + php_str(str(c["province_name"])) + ",")
        for kind in ("clubs", "born", "athletes"):
            county_lines.append("\t\t'" + kind + "' => " + php_array(c[kind], 2) + ",")  # type: ignore[arg-type]
        county_lines.append("\t),")
    COUNTIES_OUT.write_text(counties_header + "\n".join(county_lines) + "\n);\n", encoding="utf-8")
    print(f"wrote {COUNTIES_OUT}")


if __name__ == "__main__":
    main()

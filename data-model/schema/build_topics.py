#!/usr/bin/env python3
"""Generate the theme's data/topics.php: the category plan and the articles of each category.

Categories come from `editorial_categories` in data-model.yaml. Article slugs come from
content-catalog/new-goals/topics.csv, plus RNK-001..100 from
content-catalog/ranking-articles/topics-100.json (all planned in `100-rankings`).

Usage:  python3 data-model/schema/build_topics.py [--check]
"""
import csv
import json
import pathlib
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SRC = HERE / "data-model.yaml"
OUT = ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "data" / "topics.php"
SPECS = ROOT / "irangeo" / "specs"
TOPICS = ROOT / "content-catalog" / "new-goals" / "topics.csv"
RNK_TOPICS = ROOT / "content-catalog" / "ranking-articles" / "topics-100.json"
RNK_CATEGORY = "100-rankings"
# Empty terms with these slugs are redirected to /travel-guide/ by inc/guide-hub.php.
FORBIDDEN = {"culture", "tourism-news", "travel-tips", "travel-guide", "uncategorized"}


def check(terms: list) -> None:
    seen: dict = {}
    for term in terms:
        slug = term["slug"]
        assert slug not in seen, f"duplicate slug {slug}"
        assert slug not in FORBIDDEN, f"{slug}: reserved by the travel-guide redirects"
        assert term["name"] and term["description"], f"{slug}: name and description are required"
        parent = term.get("parent")
        if parent:
            assert parent in seen and not seen[parent].get("parent"), f"{slug}: parent must be an earlier top-level term"
        else:
            assert term.get("nav") and term.get("section"), f"{slug}: a top-level term needs nav and section"
        for key in term.get("indicators", []):
            spec = SPECS / f"{key}.yaml"
            assert spec.is_file(), f"{slug}: unknown indicator {key}"
            assert yaml.safe_load(spec.read_text(encoding="utf-8"))["status"] == "live", f"{slug}: {key} is not live"
        seen[slug] = term


def articles() -> dict:
    """Article slugs per category, in topic order; merged topics have no article."""
    plan: dict = {}
    with open(TOPICS, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["slug"]:
                plan.setdefault(row["category"], []).append(row["slug"])

    # DEBT-22: every RNK article (RNK-001..100) is planned in the single collection
    # subcategory `100-rankings` under `rankings-iran`. A slug may be planned only once,
    # so an RNK slug already present in topics.csv would be a plan collision, not a merge.
    planned = {slug for slugs in plan.values() for slug in slugs}
    with open(RNK_TOPICS, encoding="utf-8") as handle:
        rnk_topics = json.load(handle)["topics"]
    for row in rnk_topics:
        slug = row["slug"]
        assert slug not in planned, f"{row.get('id')}: slug already planned in another category: {slug}"
        plan.setdefault(RNK_CATEGORY, []).append(slug)
        planned.add(slug)
    return plan


def quote(value: str) -> str:
    return "'" + str(value).replace("\\", "\\\\").replace("'", "\\'") + "'"


def render(model: dict, plan: dict) -> str:
    lines = [
        "<?php",
        "/**",
        " * GENERATED FILE — do not edit by hand.",
        f" * Source: data-model/schema/data-model.yaml (model v{model['model']['version']}),\n"
        " *         content-catalog/new-goals/topics.csv and\n"
        " *         content-catalog/ranking-articles/topics-100.json via build_topics.py",
        " * Plan of the article categories, keyed by slug; parents come before their children.",
        " * Being listed here creates nothing: see inc/topics.php.",
        " *",
        " * @package Sarzaminaryan_Child",
        " */",
        "",
        "if ( ! defined( 'ABSPATH' ) ) {",
        "\texit;",
        "}",
        "",
        "return array(",
    ]
    sections: dict = {}
    for term in model["editorial_categories"]["terms"]:
        parent = term.get("parent", "")
        section = sections[parent] if parent else term["section"]
        sections[term["slug"]] = section
        indicators = ", ".join(quote(k) for k in term.get("indicators", []))
        planned = ", ".join(quote(k) for k in plan.get(term["slug"], []))
        lines += [
            f"\t{quote(term['slug'])} => array(",
            f"\t\t'name'        => {quote(term['name'])},",
            f"\t\t'nav'         => {quote(term.get('nav', term['name']))},",
            f"\t\t'parent'      => {quote(parent)},",
            f"\t\t'section'     => {quote(section)},",
            f"\t\t'description' => {quote(term['description'])},",
            f"\t\t'indicators'  => array({' ' + indicators + ' ' if indicators else ''}),",
            f"\t\t'articles'    => array({' ' + planned + ' ' if planned else ''}),",
            "\t),",
        ]
    return "\n".join(lines + [");", ""])


def main() -> int:
    model = yaml.safe_load(SRC.read_text(encoding="utf-8"))
    check(model["editorial_categories"]["terms"])
    plan = articles()
    unknown = set(plan) - {term["slug"] for term in model["editorial_categories"]["terms"] if term.get("parent")}
    assert not unknown, f"article plan: not a planned subcategory: {sorted(unknown)}"
    text = render(model, plan)
    if "--check" in sys.argv[1:]:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != text:
            print("STALE: run python3 data-model/schema/build_topics.py")
            return 1
        print("OK: data/topics.php matches data-model.yaml and topics.csv")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(model['editorial_categories']['terms'])} terms)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

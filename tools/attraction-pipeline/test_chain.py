#!/usr/bin/env python3
"""Regression tests for optional YAML parsing of attraction frontmatter."""
import importlib.util
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "attraction_chain", ROOT / "tools/attraction-pipeline/chain.py"
)
chain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chain)


def test_nested_frontmatter_builds_schema_and_faq():
    raw = '''---
slug: sample
province_slug: isfahan
roadmap:
  province_order: 3
sa_city_id: "3429"
sa_faq:
  - q: "پرسش نخست؟"
    a: "پاسخ نخست کامل است."
  - q: "پرسش دوم؟"
    a: "پاسخ دوم کامل است."
  - q: "پرسش سوم؟"
    a: "پاسخ سوم کامل است."
---
بدنهٔ مقاله است.
'''
    fm, body = chain.parse_frontmatter(raw)
    assert isinstance(fm.get("roadmap"), dict)
    assert isinstance(fm.get("sa_faq"), list)
    with tempfile.TemporaryDirectory() as tmp:
        old_repo = chain.REPO
        chain.REPO = Path(tmp)
        try:
            chain.stage3_schema(Path("sample.md"), fm, body, chain.Report())
            schema = json.loads((Path(tmp) / "tools/attraction-pipeline/out/sample/schema.jsonld").read_text(encoding="utf-8"))
        finally:
            chain.REPO = old_repo
    assert any(x["@type"] == "FAQPage" for x in schema["@graph"])
    breadcrumb = next(x for x in schema["@graph"] if x["@type"] == "BreadcrumbList")
    assert breadcrumb["itemListElement"][1]["item"] == "https://sarzaminaryan.ir/province/isfahan/"


def test_string_roadmap_value_is_safe_for_schema_stage():
    fm = {
        "slug": "sample",
        "roadmap": "province_order: 3",
        "sa_faq": [
            {"q": "پرسش نخست؟", "a": "پاسخ نخست کامل است."},
            {"q": "پرسش دوم؟", "a": "پاسخ دوم کامل است."},
            {"q": "پرسش سوم؟", "a": "پاسخ سوم کامل است."},
        ],
    }
    with tempfile.TemporaryDirectory() as tmp:
        old_repo = chain.REPO
        chain.REPO = Path(tmp)
        try:
            chain.stage3_schema(Path("sample.md"), fm, "body", chain.Report())
        finally:
            chain.REPO = old_repo


def test_latest_photo_manifest_is_preferred():
    with tempfile.TemporaryDirectory() as tmp:
        old_repo = chain.REPO
        root = Path(tmp)
        (root / "tools/photos").mkdir(parents=True)
        try:
            for name, note in (
                ("20261127-old.json", "old"),
                ("20261201-owner.json", "new"),
            ):
                (root / "tools/photos" / name).write_text(json.dumps({
                    "photos": [{"slug": "sample", "place": note}]
                }), encoding="utf-8")
            chain.REPO = root
            assert chain.find_manifest_for("sample")[0]["place"] == "new"
        finally:
            chain.REPO = old_repo


if __name__ == "__main__":
    test_nested_frontmatter_builds_schema_and_faq()
    test_string_roadmap_value_is_safe_for_schema_stage()
    test_latest_photo_manifest_is_preferred()
    print("ALL TESTS PASSED")

#!/usr/bin/env python3
"""تست بستهٔ پیش‌نویس: ZIP، WXR و پیش‌نویس‌بودن همهٔ موارد."""

import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "wp-agent"))

import build_draft_bundle as bdb  # noqa: E402

WXR = "{http://wordpress.org/export/1.2/}"
CONTENT = "{http://purl.org/rss/1.0/modules/content/}"


def sample_page(slug="fahraj", post_id=501):
    meta = {
        "sa_city_slug": slug,
        "sa_seo_description": "توضیح آزمایشی",
        "sa_cty_population": "66791",
        "sa_faq": [{"q": "پرسش", "a": "پاسخ"}],
        "sa_cty_neighbors": f"kerman - شمال",
    }
    html = "<h1>شهرستان آزمایشی</h1><p>" + ("واژه " * 40) + "</p>"
    return {
        "slug": slug,
        "post_id": post_id,
        "title": "شهرستان آزمایشی",
        "html": html,
        "meta": meta,
        "source": Path(f"{slug}-{post_id}.html"),
    }


class DraftBundleTest(unittest.TestCase):
    def xml(self, pages):
        return bdb.build_document(pages, "test", datetime(2026, 12, 2, tzinfo=timezone.utc))

    def test_every_item_is_draft_city(self):
        root = ET.fromstring(self.xml([sample_page(), sample_page("bahmai", 434)]))
        items = root.findall("./channel/item")
        self.assertEqual(len(items), 2)
        for it in items:
            self.assertEqual(it.find(f"{WXR}status").text, "draft")
            self.assertEqual(it.find(f"{WXR}post_type").text, "city")
            self.assertEqual(it.find(f"{WXR}post_id").text, "0")
            self.assertTrue(it.find(f"{CONTENT}encoded").text.strip())

    def test_meta_roundtrip(self):
        root = ET.fromstring(self.xml([sample_page()]))
        metas = {}
        for m in root.findall("./channel/item/wp:postmeta", {"wp": "http://wordpress.org/export/1.2/"}):
            metas[m.find(f"{WXR}meta_key").text] = m.find(f"{WXR}meta_value").text
        self.assertEqual(metas["sa_cty_population"], "66791")
        self.assertEqual(metas["sa_draft_target_id"], "501")
        self.assertTrue(metas["sa_faq"].startswith("["))

    def test_titles_and_links(self):
        root = ET.fromstring(self.xml([sample_page("bahmai", 434)]))
        item = root.find("./channel/item")
        self.assertEqual(item.find("{http://purl.org/dc/elements/1.1/}creator").text, "owner")
        self.assertTrue(item.find("link").text.endswith("/city/bahmai/"))

    def test_cli_builds_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            meta = tmp / "demo-999.meta.json"
            meta.write_text(json.dumps({"sa_city_slug": "demo", "sa_seo_description": "x"}, ensure_ascii=False), encoding="utf-8")
            (tmp / "demo-999.html").write_text("<h1>نمونه</h1><p>متن</p>", encoding="utf-8")
            source_root = tmp / "data"
            source_root.mkdir()
            (source_root / "demo.json").write_text(json.dumps({"id": 999, "slug": "demo", "name": "نمونه"}, ensure_ascii=False), encoding="utf-8")
            out = tmp / "out"
            res = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "tools" / "wp-agent" / "build_draft_bundle.py"),
                    "--wave", "t",
                    "--page", str(tmp / "demo-999.html"),
                    "--out", str(out), "--source-root", str(source_root),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            zpath = out / "sarzaminaryan-drafts-t.zip"
            self.assertTrue(zpath.exists())
            with zipfile.ZipFile(zpath) as zf:
                names = zf.namelist()
                self.assertIn("README-t.md", names)
                xml = zf.read("wxr/drafts-t.xml").decode()
            self.assertIn("<wp:status>draft</wp:status>", xml)
            self.assertIn("pages/demo-999.html", names)


if __name__ == "__main__":
    unittest.main(verbosity=2)

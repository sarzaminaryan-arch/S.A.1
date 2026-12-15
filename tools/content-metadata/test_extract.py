#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""آزمون آفلاین extract.py — با سرور جعلی محلی، بدون شبکه و بدون رمز.

اجرا:
    python3 tools/content-metadata/test_extract.py
"""
from __future__ import annotations

import csv
import json
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import extract  # noqa: E402

PAGE_COUNT = 205


def make_rows() -> list[dict]:
    rows = []
    for i in range(1, PAGE_COUNT + 1):
        rows.append(
            {
                "wp_id": 1000 + i,
                "post_type": "city" if i % 2 else "attraction",
                "slug": f"s{i}",
                "title": f"عنوان {i}",
                "permalink": f"https://example.test/{i}/",
                "date_modified": "2026-12-01 10:00:00",
                "layer": "L2",
                "sa_seo_title": ("ع" * 65) if i in (3, 150, 206) else f"عنوان سئوی {i}",
                "rank_math_title": "",
                "base_hash": f"abc{i:04d}",
            }
        )
    return rows


class Handler(BaseHTTPRequestHandler):
    rows = make_rows()

    def do_GET(self):  # noqa: N802
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        if parsed.path.endswith("/status"):
            body = json.dumps({"plugin": "sa-content-metadata", "version": "0.1.0"}).encode()
        elif parsed.path.endswith("/export"):
            page = int(query.get("page", ["1"])[0])
            per = min(100, int(query.get("per_page", ["100"])[0]))
            start = (page - 1) * per
            chunk = self.rows[start : start + per]
            body = json.dumps(
                {
                    "layer": "L2",
                    "page": page,
                    "per_page": per,
                    "total": len(self.rows),
                    "total_pages": (len(self.rows) + per - 1) // per,
                    "rows": chunk,
                }
            ).encode()
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # noqa: D401
        pass


def serve():
    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def _invoke(base: str, extra: tuple[str, ...]) -> int:
    import os

    os.environ["SA_SITE_URL"] = base
    os.environ["SA_USER"] = "u"
    os.environ["SA_APP_PASSWORD"] = "p"
    return extract.main(["--layer", "L2", "--out-dir", str(TMP), *extra])


def main() -> int:
    global TMP
    TMP = Path(tempfile.mkdtemp(prefix="cm-test-"))
    server = serve()
    try:
        assert _invoke(f"http://127.0.0.1:{server.server_address[1]}", ()) == 0
        csvs = list((TMP / "snapshots").glob("L2-*.csv"))
        assert len(csvs) == 1, csvs
        with csvs[0].open(encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        assert len(rows) == PAGE_COUNT, len(rows)
        assert rows[0]["wp_id"] == "1001"
        assert rows[-1]["base_hash"] == "abc0205"
        assert "sa_seo_title" in rows[0] and "rank_math_title" in rows[0]

        runs = list((TMP / "runs").glob("L2-*.json"))
        summary = json.loads(runs[0].read_text(encoding="utf-8"))
        assert summary["total_rows"] == PAGE_COUNT
        assert summary["checks"]["seo_title_gt60"] == 2  # ids 3 و 150 (۲۰۶ وجود ندارد)
        assert summary["by_post_type"]["city"] + summary["by_post_type"]["attraction"] == PAGE_COUNT
        print("ok: pagination, CSV, summary, checks")
    finally:
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

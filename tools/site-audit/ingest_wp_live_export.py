#!/usr/bin/env python3
"""ورود خروجی مستقیم وردپرس (افزونهٔ sa-live-article-audit) به دادهٔ ممیزی.

ورودی‌ها (خروجی افزونه روی سایت، JSON + CSV هم‌ارز):
  - live-articles-<ts>.json : رکورد کامل هر قلم منتشرشده (محتوا، متا، تاکسونومی، لینک، تصویر)
  - live-articles-<ts>.csv  : همان داده به‌صورت خلاصه (برای راستی‌آزمایی هش/تعداد واژه)
  - audit-report-<ts>.json  : مقایسهٔ خط مبنای قالب (sa_ready_articles_data) با زنده
  - audit-report-<ts>.csv   : همان گزارش به‌صورت ردیف‌های تفاوت

خروجی‌ها (در data/site-audit/live):
  - live_wp_export_inventory.csv          موجودی نرمال‌شدهٔ سطح دیتابیس (بدون متن کامل محتوا)
  - live_wp_audit_summary.csv             خلاصهٔ گزارش ممیزی (metric/value)
  - live_wp_audit_field_differences.csv   تفاوت‌های فیلدی نرمال‌شده (انگلیسی)

نکته: این داده «سطح دیتابیس» است، نه HTML رندرشده؛ وضعیت HTTP/canonical رندرشده
و schema خروجی نهایی فقط از خزش HTML (G-01) می‌آید.
فقط کتابخانهٔ استاندارد. متن کامل محتوا در خروجی نوشته نمی‌شود (فقط هش‌ها).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def flat(value) -> str:
    """تبدیل مقدار متای وردپرس (رشته/لیست/دیکشنری) به رشتهٔ ساده."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        return "|".join(flat(v) for v in value if flat(v))
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value)


def inv_row(rec: dict, source_file: str, generated_at: str) -> dict:
    meta = rec.get("meta") or {}
    headings = rec.get("headings") or []
    links = rec.get("links") or []
    images = rec.get("content_images") or []
    feat = rec.get("featured_image") or {}
    tax = rec.get("taxonomies") or {}
    tax_str = ";".join(
        f"{name}:" + ",".join(str(t.get("slug", "")) for t in (terms or []) if isinstance(t, dict))
        for name, terms in sorted(tax.items())
    )
    seo_title = flat(meta.get("sa_seo_title"))
    seo_desc = flat(meta.get("sa_seo_description"))
    return {
        "record_key": rec.get("key", ""),
        "wp_id": rec.get("wp_id", ""),
        "post_type": rec.get("post_type", ""),
        "slug": rec.get("slug", ""),
        "title": flat(rec.get("title")),
        "status": rec.get("status", ""),
        "permalink": rec.get("permalink", ""),
        "date_published": rec.get("date_published", ""),
        "date_modified": rec.get("date_modified", ""),
        "author_display_name": flat((rec.get("author") or {}).get("display_name")),
        "author_login": flat((rec.get("author") or {}).get("login")),
        "word_count": rec.get("word_count", ""),
        "content_hash": rec.get("content_hash", ""),
        "content_text_hash": rec.get("content_text_hash", ""),
        "content_raw_hash": rec.get("content_raw_hash", ""),
        "password_protected": rec.get("password_protected", ""),
        "headings_count": len(headings),
        "h2_count": sum(1 for h in headings if h.get("level") == 2),
        "internal_links": sum(1 for l in links if l.get("internal")),
        "external_links": sum(1 for l in links if not l.get("internal")),
        "content_images": len(images),
        "images_without_alt": sum(1 for im in images if not flat(im.get("alt"))),
        "has_featured_image": bool(feat),
        "featured_image_file": flat(feat.get("file")),
        "featured_image_alt": flat(feat.get("alt")),
        "faq_count": len(rec.get("faq") or []),
        "relations_count": len(rec.get("relations") or []),
        "taxonomies": tax_str,
        "meta_count": len(meta),
        "has_seo_title": bool(seo_title),
        "seo_title_len": len(seo_title),
        "has_seo_description": bool(seo_desc),
        "seo_desc_len": len(seo_desc),
        "has_focus_keyword": bool(flat(meta.get("sa_focus_keyword")) or flat(meta.get("rank_math_focus_keyword"))),
        "sa_canonical_url": flat(meta.get("sa_canonical_url")),
        "excerpt_present": bool(flat(rec.get("excerpt"))),
        "menu_order": rec.get("menu_order", ""),
        "comment_count": rec.get("comment_count", ""),
        "data_epoch": "live",
        "source_system": "wp_live_export",
        "source_file": source_file,
        "collected_at": generated_at,
    }


HEADER = [
    "record_key", "wp_id", "post_type", "slug", "title", "status", "permalink",
    "date_published", "date_modified", "author_display_name", "author_login",
    "word_count", "content_hash", "content_text_hash", "content_raw_hash",
    "password_protected", "headings_count", "h2_count", "internal_links",
    "external_links", "content_images", "images_without_alt", "has_featured_image",
    "featured_image_file", "featured_image_alt", "faq_count", "relations_count",
    "taxonomies", "meta_count", "has_seo_title", "seo_title_len",
    "has_seo_description", "seo_desc_len", "has_focus_keyword", "sa_canonical_url",
    "excerpt_present", "menu_order", "comment_count",
    "data_epoch", "source_system", "source_file", "collected_at",
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--live-json", required=True, help="live-articles-*.json (افزونهٔ سایت)")
    ap.add_argument("--live-csv", default="", help="live-articles-*.csv (راستی‌آزمایی هش)")
    ap.add_argument("--audit-json", default="", help="audit-report-*.json (اختیاری)")
    ap.add_argument("--audit-csv", default="", help="audit-report-*.csv (اختیاری)")
    ap.add_argument("--out-dir", default="data/site-audit/live")
    args = ap.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    live = json.loads(Path(args.live_json).read_text(encoding="utf-8"))
    records = live.get("records") or []
    generated_at = str(live.get("generated_at") or "")
    source_file = Path(args.live_json).name

    rows = [inv_row(r, source_file, generated_at) for r in records]
    inv_path = out / "live_wp_export_inventory.csv"
    with inv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        w.writerows(rows)
    print(f"inventory: {len(rows)} rows -> {inv_path}")

    # راستی‌آزمایی CSV هم‌ارز: هش محتوا و تعداد واژه باید دقیقاً یکی باشد.
    if args.live_csv:
        with Path(args.live_csv).open(encoding="utf-8-sig", newline="") as f:
            csv_rows = list(csv.DictReader(f))
        by_key = {r["record_key"]: r for r in rows}
        mism = sum(
            1 for r in csv_rows
            if r.get("کلید") in by_key
            and (by_key[r["کلید"]]["content_hash"] != r.get("هش محتوا (نرمال)", "")
                 or str(by_key[r["کلید"]]["word_count"]) != (r.get("واژه", "") or "0"))
        )
        missing = sum(1 for r in csv_rows if r.get("کلید") not in by_key)
        print(f"csv cross-check: {len(csv_rows)} rows, hash/word mismatches={mism}, missing_in_json={missing}")
        if mism or missing:
            print("WARNING: CSV و JSON ناهمخوان‌اند؛ هر دو را نگه دارید و اختلاف را بررسی کنید.", file=sys.stderr)

    if args.audit_json:
        audit = json.loads(Path(args.audit_json).read_text(encoding="utf-8"))
        summary = audit.get("summary") or {}
        sum_rows = [{"metric": k, "value": v} for k, v in summary.items() if k != "field_differences"]
        for field, count in (summary.get("field_differences") or {}).items():
            sum_rows.append({"metric": f"field_difference:{field}", "value": count})
        meta = audit.get("meta") or {}
        sum_rows.append({"metric": "audit_generated_at", "value": meta.get("generated_at", "")})
        sum_rows.append({"metric": "baseline_source", "value": ((meta.get("baseline") or {}).get("label", ""))})
        sum_path = out / "live_wp_audit_summary.csv"
        with sum_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["metric", "value"])
            w.writeheader()
            w.writerows(sum_rows)
        print(f"audit summary: {len(sum_rows)} rows -> {sum_path}")

    if args.audit_csv:
        with Path(args.audit_csv).open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            fa = {name: name for name in (reader.fieldnames or [])}
            diff_rows = []
            for r in reader:
                diff_rows.append({
                    "section": r.get(fa.get("بخش", ""), "") if "بخش" in fa else "",
                    "record_key": r.get("کلید", ""),
                    "title": r.get("عنوان", ""),
                    "field": r.get("فیلد", ""),
                    "severity": r.get("شدت", ""),
                    "baseline": r.get("مخزن/خط مبنا", ""),
                    "live": r.get("سایت زنده", ""),
                    "note": r.get("یادداشت", ""),
                })
        diff_path = out / "live_wp_audit_field_differences.csv"
        with diff_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["section", "record_key", "title", "field", "severity", "baseline", "live", "note"])
            w.writeheader()
            w.writerows(diff_rows)
        print(f"audit differences: {len(diff_rows)} rows -> {diff_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

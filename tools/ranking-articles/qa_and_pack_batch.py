#!/usr/bin/env python3
"""Reusable 12-filter QA verifier & sa-ranking-article/1 ZIP packer for any 10-article batch."""
import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qa_and_pack_rnk as base

# Auto-discover infographic batch folder for every RNK-XXX on disk
INFO_MAP = dict(base.INFO_BATCH_MAP)
info_root = base.ROOT / "deliverables/ranking-infographics"
if info_root.exists():
    for bdir in sorted(info_root.iterdir()):
        if not bdir.is_dir():
            continue
        for rdir in bdir.iterdir():
            if rdir.is_dir() and rdir.name.startswith("RNK-"):
                INFO_MAP[rdir.name] = bdir.name
base.INFO_BATCH_MAP.update(INFO_MAP)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=int, required=True, help="Batch number (e.g. 2 for RNK-011..RNK-020)")
    args = ap.parse_args()

    b = args.batch
    start = (b - 1) * 10 + 1
    end = b * 10
    target_ids = [f"RNK-{i:03d}" for i in range(start, end + 1)]
    out_dir = base.ROOT / f"deliverables/ranking-articles-batch{b}"
    out_dir.mkdir(parents=True, exist_ok=True)

    seen_titles, seen_descs, all_ngrams = set(), set(), {}
    # Seed anti-dup ngrams with all previous articles in repo to prevent cross-batch overlap!
    for prev_id in [f"RNK-{i:03d}" for i in range(1, start)]:
        pp = base.ART_DIR / f"{prev_id}.html"
        if pp.exists():
            import re
            txt = pp.read_text(encoding="utf-8")
            p_texts = [base.strip_tags(x) for x in re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>", txt, re.S)]
            pw = []
            for pt in p_texts:
                pw.extend(base.words_of(pt))
            all_ngrams[prev_id] = set(tuple(pw[i:i + 8]) for i in range(max(0, len(pw) - 7)))

    zips = []
    summary = []
    any_fail = False

    for rid in target_ids:
        art_path = base.ART_DIR / f"{rid}.json"
        if not art_path.exists():
            print(f"MISSING: {art_path}", file=sys.stderr)
            sys.exit(1)
        art, body_html, wc, filters, passed, img_paths = base.verify_article(art_path, seen_titles, seen_descs, all_ngrams)
        print(f"{rid} ({wc} words): {'PASS' if passed else 'FAIL'}")
        if not passed:
            any_fail = True
            for fk, fv in filters.items():
                if fv["status"] == "FAIL":
                    print(f"  FAIL {fk}: {fv['detail']}")

        pkg_json = {
            "schema": "sa-ranking-article/1",
            "id": rid,
            "post_type": "post",
            "status": "draft",
            "slug": art["slug"],
            "title": art["title"],
            "excerpt": art["excerpt"],
            "cluster": art["cluster"],
            "category_slug": art["category_slug"],
            "category_label": art["category_label"],
            "data_source": art["data_source"],
            "data_period": art["data_period"],
            "schema_type": "Article + BreadcrumbList",
            "featured_image_alt": art["featured_image_alt"],
            "serp_thumb_alt": art["serp_thumb_alt"],
            "seo": art["seo"],
            "sources": art["sources"],
            "faq": art["faq"],
            "meta": {
                "sa_byline": "تحریریه سرزمین آریان",
                "sa_facts_checked": "2026-12-26",
                "sa_primary_kw": art["seo"]["keyword"],
                "sa_secondary_kws": art.get("secondary_kws", ""),
            },
            "filter": {
                "passed": passed,
                "passed_count": sum(1 for v in filters.values() if v["status"] == "PASS"),
                "total": len(filters),
            },
        }
        report_json = {
            "schema": "sa-ranking-filter-report/1",
            "id": rid,
            "slug": art["slug"],
            "word_count": wc,
            "schema_type": "Article + BreadcrumbList",
            "passed": passed,
            "filters": filters,
        }
        report_md = base.build_md_report(rid, art["title"], wc, filters, passed)

        zip_name = f"{rid}-{art['slug']}.zip"
        zp = out_dir / zip_name
        with zipfile.ZipFile(zp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.writestr("article.json", json.dumps(pkg_json, ensure_ascii=False, indent=2))
            zf.writestr("content.html", body_html)
            zf.writestr("cover.webp", img_paths["featured"].read_bytes())
            zf.writestr("serp_thumb.webp", img_paths["serp_thumb"].read_bytes())
            zf.writestr("filter-report.json", json.dumps(report_json, ensure_ascii=False, indent=2))
            zf.writestr("filter-report.md", report_md)

        zips.append((rid, zp))
        summary.append({
            "id": rid, "slug": art["slug"], "words": wc, "meta_desc_len": len(art["seo"]["description"]),
            "passed": passed, "zip": zip_name, "bytes": zp.stat().st_size,
            "sha256": hashlib.sha256(zp.read_bytes()).hexdigest(),
        })

    if any_fail:
        print(f"\nERROR: Batch {b} failed one or more QA filters!", file=sys.stderr)
        sys.exit(1)

    for suffix, slice_zips, s_id, e_id in [
        ("a", zips[:5], start, start + 4),
        ("b", zips[5:], start + 5, end),
    ]:
        bname = f"RNK-Batch{b:02d}{suffix}-{s_id:03d}-to-{e_id:03d}.zip"
        bzp = out_dir / bname
        with zipfile.ZipFile(bzp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bzf:
            for rid, zp in slice_zips:
                bzf.writestr(f"{rid}.zip", zp.read_bytes())
        sz = bzp.stat().st_size
        assert sz <= 8 * 1024 * 1024, f"Batch exceeds 8MB: {bname} ({sz})"
        sha = hashlib.sha256(bzp.read_bytes()).hexdigest()
        (out_dir / f"{bname}.sha256").write_text(f"{sha}  {bname}\n", encoding="utf-8")
        print(f"Packed batch {bname}: {sz:,} bytes | SHA-256: {sha}")

    (out_dir / f"batch{b}-qa-summary.json").write_text(
        json.dumps({"batch": f"batch-{b}", "count": len(summary), "all_passed": True, "items": summary}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"\nALL 10/10 BATCH {b} ARTICLES PASSED 12/12 QA FILTERS!")


if __name__ == "__main__":
    main()

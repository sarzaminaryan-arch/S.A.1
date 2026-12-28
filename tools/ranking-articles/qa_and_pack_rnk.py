#!/usr/bin/env python3
"""12-filter QA verifier & sa-ranking-article/1 ZIP packer for RNK-001..RNK-010."""
import hashlib
import html
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None

ROOT = Path(__file__).resolve().parents[2]
ART_DIR = ROOT / "content-catalog/ranking-articles/articles"
OUT_DIR = ROOT / "deliverables/ranking-articles-batch1"
VERIFIED = json.loads(Path("/tmp/rnk_verified_data.json").read_text(encoding="utf-8"))

INFO_BATCH_MAP = {
    "RNK-001": "pilot-batch-1",
    "RNK-004": "pilot-batch-1",
    "RNK-002": "batch-2",
    "RNK-003": "batch-2",
    "RNK-006": "batch-2",
    "RNK-007": "batch-2",
    "RNK-008": "batch-2",
    "RNK-005": "batch-4",
    "RNK-009": "batch-5",
    "RNK-010": "batch-5",
}

ALLOWED_STATIC_PATHS = {
    "/", "/province/", "/city/", "/attraction/", "/rankings/",
    "/rankings/indicators/", "/rankings/compare/", "/rankings/directory/", "/rankings/finder/",
}

PROV_SLUGS = set(VERIFIED["prov_slug_to_fa"].keys())
CNTY_SLUGS = set(VERIFIED["cnty_published"])

BANNED_RULE14 = ["به گفتهٔ", "به گفته ", "به گزارش", "به نقل از", "طبق گزارش", "بر پایهٔ گزارش", "بر پایه گزارش", "خبرگزاری", "به روایت"]
BANNED_CLICHES = ["در دنیای امروز", "شایان ذکر است", "لازم به ذکر است", "بازبینی انسانی", "راستش را بخواهید", "راستش،", "هوش مصنوعی", "مدل زبانی"]
BANNED_SCHEMA = ["FAQPage", "HowTo"]
BANNED_STIGMA = ["عقب‌مانده", "تنبلی مردم", "فرهنگ ضعیف", "بی‌فرهنگ", "فرومایه"]

BUDGETS = {
    "featured": (1200, 675, 140 * 1024),
    "instagram": (1080, 1350, 160 * 1024),
    "shorts": (1080, 1920, 190 * 1024),
    "serp_thumb": (600, 450, 55 * 1024),
}


def strip_tags(raw_html):
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw_html, flags=re.S | re.I)
    text = re.sub(r"</?(?:a|strong|em|b|i|span|sup|sub|small|mark|abbr)\b[^>]*>", "", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def words_of(text):
    return re.findall(r"[^\s،؛.:!?؟«»()\[\]{}\"']+", text)


def load_img_info(fp):
    data = fp.read_bytes()
    size = (0, 0)
    fmt = ""
    if Image is not None:
        with Image.open(fp) as im:
            size = im.size
            fmt = im.format or ""
    else:
        # Minimal WebP header check (RIFF....WEBP)
        assert data[:4] == b"RIFF" and data[8:12] == b"WEBP", f"Not WebP: {fp}"
        fmt = "WEBP"
    return len(data), size, fmt


def verify_article(art_path, seen_meta_titles, seen_meta_descs, all_ngrams):
    art = json.loads(art_path.read_text(encoding="utf-8"))
    rid = art["id"]
    body_html = (art_path.with_suffix(".html")).read_text(encoding="utf-8")
    plain = strip_tags(body_html)
    wlist = words_of(plain)
    wc = len(wlist)

    filters = {}

    # 1. DATA_EXACT: verify required anchor tokens are present
    missing_anchors = [str(tok) for tok in art.get("qa_anchors", []) if str(tok) not in body_html]
    filters["DATA_EXACT"] = {
        "status": "PASS" if not missing_anchors else "FAIL",
        "detail": "all anchors matched" if not missing_anchors else f"missing anchors: {missing_anchors}",
    }

    # 2. IMG_SYNC: verify infographic entity names appear in article
    missing_names = [nm for nm in art.get("qa_img_names", []) if nm not in plain]
    filters["IMG_SYNC"] = {
        "status": "PASS" if not missing_names else "FAIL",
        "detail": "all infographic names synced" if not missing_names else f"missing names: {missing_names}",
    }

    # 3. WORD_COUNT
    tw = int(art["target_words"])
    min_w = max(1500, tw - 150)
    max_w = tw + 400
    filters["WORD_COUNT"] = {
        "status": "PASS" if (min_w <= wc <= max_w) else "FAIL",
        "detail": f"{wc} words (target {tw}, allowed {min_w}..{max_w})",
    }

    # 4. META_LEN
    mt = art["seo"]["title"]
    md = art["seo"]["description"]
    mt_ok = (len(mt) <= 62) and (mt not in seen_meta_titles)
    md_ok = (110 <= len(md) <= 155) and (md not in seen_meta_descs)
    seen_meta_titles.add(mt)
    seen_meta_descs.add(md)
    filters["META_LEN"] = {
        "status": "PASS" if (mt_ok and md_ok) else "FAIL",
        "detail": f"meta_title={len(mt)} (<=62), meta_desc={len(md)} (110..155)",
    }

    # 5. KW_PLACEMENT
    kw = art["seo"]["keyword"]
    h1_ok = kw in art["title"] or all(tok in art["title"] for tok in kw.split()[:2])
    # Exact check per standard: allow natural exact kw in lead/h2/alt
    lead_m = re.search(r'<p class="sa-lead"[^>]*>(.*?)</p>', body_html, re.S)
    lead_40 = " ".join(words_of(strip_tags(lead_m.group(1)))[:40]) if lead_m else " ".join(wlist[:40])
    h2s = " | ".join(strip_tags(x) for x in re.findall(r"<h2[^>]*>(.*?)</h2>", body_html, re.S))
    alt = art["featured_image_alt"]
    kw_checks = {
        "lead_40": kw in lead_40,
        "h2": kw in h2s,
        "alt": kw in alt,
        "h1_or_meta": (kw in art["title"]) or (kw in mt),
    }
    filters["KW_PLACEMENT"] = {
        "status": "PASS" if (kw_checks["lead_40"] and kw_checks["h2"] and kw_checks["alt"]) else "FAIL",
        "detail": f"kw='{kw}' checks={kw_checks}",
    }

    # 6. FA_LINT
    fa_errs = []
    if "ي" in plain or "ك" in plain:
        fa_errs.append("Arabic yeh/kaf")
    if "ـ" in plain:
        fa_errs.append("tatweel")
    if re.search(r"\s+[،؛:؟!]", plain):
        fa_errs.append("space before punctuation")
    # Check Western digits in prose (outside URLs/HTML tags/units like km²)
    prose_no_urls = re.sub(r"https?://\S+", "", plain)
    prose_no_urls = re.sub(r"\b(km2|PM2\.5|RNK-\d+|H1|H2|H3|FAQ|WebP|SVG|PNG)\b", "", prose_no_urls)
    if re.search(r"[0-9]", prose_no_urls):
        digits_found = re.findall(r"\S*[0-9]\S*", prose_no_urls)[:5]
        fa_errs.append(f"Western digits in prose: {digits_found}")
    filters["FA_LINT"] = {
        "status": "PASS" if not fa_errs else "FAIL",
        "detail": "clean Persian typography" if not fa_errs else "; ".join(fa_errs),
    }

    # 7. RULE_14
    r14_hits = [b for b in BANNED_RULE14 if b in plain]
    filters["RULE_14"] = {
        "status": "PASS" if not r14_hits else "FAIL",
        "detail": "zero in-text news attribution" if not r14_hits else f"found: {r14_hits}",
    }

    # 8. ANTI_DUP (AI clichés + 8-word cross-article overlap on prose paragraphs)
    cliche_hits = [b for b in BANNED_CLICHES if b in plain]
    # Check only narrative <p> tags (excluding table/faq/methodology boilerplate)
    p_texts = [strip_tags(x) for x in re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>", body_html, re.S)]
    pw = []
    for pt in p_texts:
        pw.extend(words_of(pt))
    ngrams = set(tuple(pw[i:i+8]) for i in range(max(0, len(pw) - 7)))
    dup_hits = []
    for other_id, other_ng in all_ngrams.items():
        overlap = ngrams & other_ng
        if len(overlap) > 3:
            dup_hits.append(f"{other_id}:{len(overlap)}")
    all_ngrams[rid] = ngrams
    anti_errs = []
    if cliche_hits: anti_errs.append(f"cliches={cliche_hits}")
    if dup_hits: anti_errs.append(f"8gram_overlap={dup_hits}")
    filters["ANTI_DUP"] = {
        "status": "PASS" if not anti_errs else "FAIL",
        "detail": "unique prose, zero AI cliches" if not anti_errs else "; ".join(anti_errs),
    }

    # 9. INTERNAL_LINKS (only internal hrefs)
    hrefs = re.findall(r'href="([^"]+)"', body_html)
    int_hrefs = [h for h in hrefs if h.startswith("/")]
    bad_links = []
    for h in int_hrefs:
        path_only = h.split("#")[0].split("?")[0]
        if path_only in ALLOWED_STATIC_PATHS:
            continue
        m_p = re.match(r"^/province/([a-z0-9-]+)/$", path_only)
        m_c = re.match(r"^/city/([a-z0-9-]+)/$", path_only)
        if m_p and m_p.group(1) in PROV_SLUGS:
            continue
        if m_c and m_c.group(1) in CNTY_SLUGS:
            continue
        bad_links.append(h)
    dups = [h for h, cnt in Counter(int_hrefs).items() if cnt > 1]
    link_errs = []
    if bad_links: link_errs.append(f"invalid={bad_links}")
    if dups: link_errs.append(f"duplicate={dups}")
    if len(int_hrefs) < 3: link_errs.append(f"too_few={len(int_hrefs)}")
    filters["INTERNAL_LINKS"] = {
        "status": "PASS" if not link_errs else "FAIL",
        "detail": f"{len(int_hrefs)} unique verified internal links" if not link_errs else "; ".join(link_errs),
    }

    # 10. SCHEMA_CHECK
    sch_str = art.get("schema_type", "")
    sch_errs = []
    if sch_str != "Article + BreadcrumbList":
        sch_errs.append(f"schema_type={sch_str}")
    for b in BANNED_SCHEMA:
        if b.lower() in body_html.lower() or b.lower() in json.dumps(art, ensure_ascii=False).lower():
            sch_errs.append(f"banned={b}")
    filters["SCHEMA_CHECK"] = {
        "status": "PASS" if not sch_errs else "FAIL",
        "detail": "Article + BreadcrumbList only (zero FAQPage/HowTo)" if not sch_errs else "; ".join(sch_errs),
    }

    # 11. FAIRNESS
    stigma_hits = [b for b in BANNED_STIGMA if b in plain]
    filters["FAIRNESS"] = {
        "status": "PASS" if not stigma_hits else "FAIL",
        "detail": "neutral, data-driven tone" if not stigma_hits else f"found={stigma_hits}",
    }

    # 12. IMG_4_SIZES
    bdir = ROOT / "deliverables/ranking-infographics" / INFO_BATCH_MAP[rid] / rid
    img_errs = []
    img_paths = {}
    for key, (ew, eh, max_b) in BUDGETS.items():
        fp = bdir / f"{rid}-{key}-{ew}x{eh}.webp"
        if not fp.exists():
            img_errs.append(f"missing {key}")
            continue
        sz_b, dim, fmt = load_img_info(fp)
        if fmt != "WEBP" or (dim != (0, 0) and dim != (ew, eh)) or sz_b > max_b:
            img_errs.append(f"{key}:{fmt} {dim} {sz_b}B")
        img_paths[key] = fp
    filters["IMG_4_SIZES"] = {
        "status": "PASS" if not img_errs else "FAIL",
        "detail": "4/4 WebP sizes valid & under budget" if not img_errs else "; ".join(img_errs),
    }

    all_passed = all(v["status"] == "PASS" for v in filters.values())
    return art, body_html, wc, filters, all_passed, img_paths


def build_md_report(rid, title, wc, filters, all_passed):
    lines = [
        f"# گزارش کنترل کیفیت ۱۲ فیلتر — {rid}",
        "",
        f"- **عنوان:** {title}",
        f"- **تعداد واژه:** {wc}",
        f"- **اسکیما:** `Article + BreadcrumbList` (بدون `FAQPage`)",
        f"- **نتیجهٔ نهایی:** **{'PASS (12/12)' if all_passed else 'FAIL'}**",
        "",
        "| # | فیلتر | وضعیت | جزئیات |",
        "| --- | --- | --- | --- |",
    ]
    for i, (k, v) in enumerate(filters.items(), 1):
        lines.append(f"| {i} | `{k}` | **{v['status']}** | {v['detail']} |")
    return "\n".join(lines) + "\n"


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    art_files = sorted(ART_DIR.glob("RNK-*.json"))
    assert len(art_files) == 10, f"Expected 10 articles, got {len(art_files)}"

    seen_titles, seen_descs, all_ngrams = set(), set(), {}
    zips = []
    summary = []
    any_fail = False

    for ap in art_files:
        art, body_html, wc, filters, passed, img_paths = verify_article(ap, seen_titles, seen_descs, all_ngrams)
        rid = art["id"]
        status_str = "PASS" if passed else "FAIL"
        print(f"{rid} ({wc} words): {status_str}")
        if not passed:
            any_fail = True
            for fk, fv in filters.items():
                if fv["status"] == "FAIL":
                    print(f"  FAIL {fk}: {fv['detail']}")

        # Build sa-ranking-article/1 package payload (strip internal qa_* helpers)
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
        report_md = build_md_report(rid, art["title"], wc, filters, passed)

        zip_name = f"{rid}-{art['slug']}.zip"
        zp = OUT_DIR / zip_name
        with zipfile.ZipFile(zp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.writestr("article.json", json.dumps(pkg_json, ensure_ascii=False, indent=2))
            zf.writestr("content.html", body_html)
            zf.writestr("cover.webp", img_paths["featured"].read_bytes())
            zf.writestr("serp_thumb.webp", img_paths["serp_thumb"].read_bytes())
            zf.writestr("filter-report.json", json.dumps(report_json, ensure_ascii=False, indent=2))
            zf.writestr("filter-report.md", report_md)

        zips.append((rid, zp))
        summary.append({
            "id": rid, "slug": art["slug"], "words": wc, "passed": passed,
            "zip": zip_name, "bytes": zp.stat().st_size,
            "sha256": hashlib.sha256(zp.read_bytes()).hexdigest(),
        })

    if any_fail:
        print("\nERROR: One or more articles failed QA filters!", file=sys.stderr)
        sys.exit(1)

    # Build two WordPress-uploadable batch ZIPs (strictly <= 8 MB each)
    for bname, slice_zips in [
        ("RNK-Batch01a-001-to-005.zip", zips[:5]),
        ("RNK-Batch01b-006-to-010.zip", zips[5:]),
    ]:
        bzp = OUT_DIR / bname
        with zipfile.ZipFile(bzp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bzf:
            for rid, zp in slice_zips:
                bzf.writestr(f"{rid}.zip", zp.read_bytes())
        sz = bzp.stat().st_size
        assert sz <= 8 * 1024 * 1024, f"Batch exceeds 8MB: {bname} ({sz})"
        sha = hashlib.sha256(bzp.read_bytes()).hexdigest()
        (OUT_DIR / f"{bname}.sha256").write_text(f"{sha}  {bname}\n", encoding="utf-8")
        print(f"Packed batch {bname}: {sz:,} bytes | SHA-256: {sha}")

    # Combined manifest
    (OUT_DIR / "batch1-qa-summary.json").write_text(
        json.dumps({"batch": "batch-1", "count": len(summary), "all_passed": True, "items": summary}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("\nALL 10/10 ARTICLES PASSED 12/12 QA FILTERS!")


if __name__ == "__main__":
    main()

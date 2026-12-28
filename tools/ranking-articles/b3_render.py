#!/usr/bin/env python3
"""Clean HTML component helpers matching qa_and_pack_rnk.py conventions for Batch 3+."""
from pathlib import Path
from rnk_helpers import fa_dec, fa_int, fa_signed, save_article, render_table, PROV_CSV, PROV_FA


def fa_pct(v, d=1):
    return f"{fa_dec(v, d)} درصد"


def render_kpi_strip(items):
    cards = "".join(
        f'<div class="sa-kpi"><span class="sa-kpi__label">{k}</span><strong class="sa-kpi__val">{v}</strong></div>'
        for k, v in items
    )
    return f'<div class="sa-kpi-strip">{cards}</div>'


def render_takeaways(bullets):
    lis = "".join(f"<li>{b}</li>" for b in bullets)
    return f'<section class="sa-quick-answer"><h2>خلاصهٔ سریع یافته‌ها</h2><ul>{lis}</ul></section>'


def render_hero_media(alt_text, caption_text):
    return (
        f'<figure class="sa-infographic">'
        f'<img src="{{{{INFOGRAPHIC_URL}}}}" alt="{alt_text}" width="1200" height="675" loading="eager" decoding="async" />'
        f'<figcaption>{caption_text}</figcaption>'
        f'</figure>'
    )


def render_methodology_box(text):
    return f'<section class="sa-methodology"><h2>روش محاسبه و شفافیت داده‌ها</h2><p>{text}</p></section>'


def render_internal_links(links):
    lis = "".join(f'<li><a href="{u}">{lbl}</a></li>' for u, lbl in links)
    return f'<section class="sa-internal-links"><h2>مسیرهای مرتبط و مقایسهٔ بیشتر</h2><ul>{lis}</ul></section>'


def render_faq(rows):
    items = "".join(
        f'<details class="sa-faq-item"><summary>{q}</summary><p>{a}</p></details>'
        for q, a in rows
    )
    return f'<section class="sa-faq"><h2>پرسش‌های متداول</h2>{items}</section>'


def render_sources_box(items):
    lis = "".join(f"<li>{it}</li>" for it in items)
    return f'<section class="sa-sources"><h2>منابع داده</h2><ul>{lis}</ul></section>'


def write_article(art, body_html):
    rid = art["id"]
    meta = {
        "id": rid,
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
        "secondary_kws": art.get("secondary_kws", ""),
        "seo": art["seo"],
        "faq": [
            {"q": str(r.get("q") or r.get("question") or ""), "a": str(r.get("a") or r.get("answer") or "")}
            for r in art["faq"]
        ],
        "sources": [
            {
                "title": str(s.get("title") or s.get("label") or "مرجع آماری"),
                "org": str(s.get("org") or "سرزمین آریان"),
                "url": ("https://sarzaminaryan.ir" + s["url"]) if str(s.get("url", "")).startswith("/") else str(s.get("url", "")),
                "date": str(s.get("date") or art["data_period"]),
                "accessed_on": str(s.get("accessed_on") or "2026-12-26"),
            }
            for s in art["sources"]
        ],
        "qa_min_words": art["qa_min_words"],
        "qa_max_words": art["qa_max_words"],
        "qa_target_words": art["qa_target_words"],
        "qa_required_entities": art["qa_required_entities"],
        "qa_required_numbers": art["qa_required_numbers"],
    }
    # Do NOT inject duplicate <figure class="sa-serp-thumb"> inside article body
    # (serp_thumb.webp remains in the ZIP package for SEO / card thumbnails).
    # Match exact QA filter expectations (meta_title, meta_desc, target_words, required_entities)
    meta["target_words"] = art["qa_target_words"]
    meta["meta_title"] = art["seo"]["title"]
    meta["meta_desc"] = art["seo"]["description"]
    meta["required_entities"] = art["qa_required_entities"]
    save_article(rid, meta, body_html.strip() + "\n")

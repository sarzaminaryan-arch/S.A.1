#!/usr/bin/env python3
"""Shared exact-data formatting helpers for RNK-001..RNK-010 article builders."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART_DIR = ROOT / "content-catalog/ranking-articles/articles"
TOPICS = {t["id"]: t for t in json.loads((ROOT / "content-catalog/ranking-articles/topics-100.json").read_text(encoding="utf-8"))["topics"]}
DB = json.loads(Path("/tmp/rnk_verified_data.json").read_text(encoding="utf-8"))

PROV_FA = DB["prov_slug_to_fa"]
PROV_SLUG = {v: k for k, v in PROV_FA.items()}
CNTY_PUB = set(DB["cnty_published"])
COUNTIES_429 = DB["counties_429"]
PROV_CSV = {r["slug"]: r for r in DB["prov_csv"]}
IRANGEO = DB["irangeo"]

FA_TRANS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa_int(val):
    return f"{int(round(val)):,}".replace(",", "٬").translate(FA_TRANS)


def fa_dec(val, dec=1):
    s = f"{float(val):,.{dec}f}"
    return s.replace(",", "٬").replace(".", "٫").translate(FA_TRANS)


def fa_signed(val, dec=2):
    v = float(val)
    if v > 0:
        return "+" + fa_dec(v, dec)
    if v < 0:
        return "−" + fa_dec(abs(v), dec)
    return fa_dec(0.0, dec)


def fa_str(val):
    return str(val).replace(",", "٬").translate(FA_TRANS)


def cnty_link_once(name, slug, used_links):
    url = f"/city/{slug}/"
    if slug in CNTY_PUB and url not in used_links:
        used_links.add(url)
        return f'<a href="{url}"><strong>{name}</strong></a>'
    return f"<strong>{name}</strong>"


def prov_link_once(name, slug, used_links):
    url = f"/province/{slug}/"
    if slug in PROV_FA and url not in used_links:
        used_links.add(url)
        return f'<a href="{url}"><strong>{name}</strong></a>'
    return f"<strong>{name}</strong>"


def static_link_once(label, url, used_links):
    if url not in used_links:
        used_links.add(url)
        return f'<a href="{url}">{label}</a>'
    return label


def render_table(headers, rows, caption=""):
    cap = f"<caption>{caption}</caption>" if caption else ""
    ths = "".join(f'<th scope="col">{h}</th>' for h in headers)
    trs = []
    for row in rows:
        tds = "".join(f"<td>{c}</td>" for c in row)
        trs.append(f"<tr>{tds}</tr>")
    return f'<div class="sa-table-wrap"><table class="sa-rank-table">{cap}<thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def render_article_html(lead, quick_bullets, serp_alt, fig_alt, fig_caption, body_sections, internal_box_html, faq_rows, method_html, sources):
    bullets_html = "".join(f"<li>{b}</li>" for b in quick_bullets)
    sec_html = "\n".join(body_sections)
    faq_html = "\n".join(
        f'<div class="sa-faq-item"><h3>{q}</h3><p>{a}</p></div>'
        for q, a in faq_rows
    )
    src_items = "".join(
        f'<li><a href="{s["url"]}" target="_blank" rel="noopener noreferrer">{s["title"]}</a> — {s["org"]} (دسترسی: {fa_str(s["accessed_on"])})</li>'
        for s in sources
    )
    return f"""<p class="sa-lead">{lead}</p>

<figure class="sa-serp-figure">
  <img src="{{{{SERP_THUMB_URL}}}}" alt="{serp_alt}" width="600" height="450" loading="eager" fetchpriority="high" decoding="async" />
  <figcaption>{fig_caption}</figcaption>
</figure>

<aside class="sa-quick-box" aria-label="خلاصه سریع رتبه‌ها">
  <h2>خلاصهٔ سریع رتبه‌ها</h2>
  <ul>{bullets_html}</ul>
</aside>

{sec_html}

<figure class="sa-infographic-figure">
  <img src="{{{{INFOGRAPHIC_URL}}}}" alt="{fig_alt}" width="1200" height="675" loading="lazy" decoding="async" />
  <figcaption>{fig_caption}</figcaption>
</figure>

<section class="sa-related-box" aria-label="مسیرها و لینک‌های مرتبط">
  <h2>کاوش بیشتر در داده‌های مرتبط</h2>
  <p>{internal_box_html}</p>
</section>

<section class="sa-faq-visible" aria-label="پرسش‌های متداول">
  <h2>پرسش‌های متداول</h2>
  {faq_html}
</section>

<section class="sa-methodology" aria-label="روش‌شناسی و منابع">
  <h2>روش‌شناسی و منابع رسمی</h2>
  {method_html}
  <ul>{src_items}</ul>
</section>
"""


def save_article(rid, meta, body_html):
    ART_DIR.mkdir(parents=True, exist_ok=True)
    (ART_DIR / f"{rid}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ART_DIR / f"{rid}.html").write_text(body_html, encoding="utf-8")
    print(f"Wrote {rid}: {meta['slug']}")

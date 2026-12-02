#!/usr/bin/env python3
"""بستهٔ پیش‌نویس قابل ایمپورت (ZIP + WXR) برای ویرایش دستی مالک.

قانون ۲۰۲۶-۱۲-۰۲ (دستور مالک): هیچ نوشتن زنده‌ای روی sarzaminaryan.ir انجام نمی‌شود.
هر محتوای تازه به شکل **پیش‌نویس** در یک ZIP تحویل می‌شود که مالک خودش
از پیشخوان وردپرس (ابزارها → درون‌ریزی → WordPress) وارد می‌کند.

این ابزار هیچ تماسی با سایت ندارد و فقط فایل می‌سازد.

نمونهٔ اجرا:
    python3 tools/wp-agent/build_draft_bundle.py \
        --wave a2-sample \
        --page tools/wp-agent/outbox/20261117-replace-fahraj/fahraj-501.html \
        --page tools/wp-agent/outbox/20261117-replace-bahmai/bahmai-434.html

هر `--page` یک فایل HTML خروجی `county_page.py` است؛ متای همنام (`.meta.json`)
کنارش خوانده می‌شود.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[2]
SITE = "https://sarzaminaryan.ir"
WXR_VERSION = "1.2"

# ترتیب و برچسب بخش‌ها در README
TITLE_SUFFIX = " | سرزمین آریان"


def page_title(html: str, slug: str, source_root: str) -> str:
    """عنوان صفحه: H1 داخل HTML، وگرنه «شهرستان <name>» از فایل منبع، وگرنه نامک."""
    m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    if m:
        text = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        if text:
            return re.sub(r"\s+", " ", text)
    src = ROOT / source_root / f"{slug}.json"
    if src.exists():
        try:
            name = json.loads(src.read_text(encoding="utf-8")).get("name")
            if name:
                return f"شهرستان {name}"
        except Exception:
            pass
    return slug


def read_page(html_path: Path, source_root: str = "tools/wp-agent/replace_src/data") -> dict:
    """HTML + متا را از یک صفحهٔ تولیدشده بخوان."""
    html_path = html_path.resolve()
    meta_path = html_path.with_name(html_path.stem + ".meta.json")
    if not meta_path.exists():
        raise SystemExit(f"متا پیدا نشد: {meta_path}")
    html = html_path.read_text(encoding="utf-8")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))

    slug = meta.get("sa_city_slug") or html_path.stem.rsplit("-", 1)[0]
    m = re.search(r"-(\d+)$", html_path.stem)
    post_id = int(m.group(1)) if m else 0
    title = page_title(html, slug, source_root)
    src_path = ROOT / source_root / f"{slug}.json"
    if not src_path.exists():
        raise SystemExit(f"JSON منبع برای ورود ZIP لازم است: {src_path}")
    try:
        source = json.loads(src_path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        raise SystemExit(f"JSON منبع معتبر نیست: {src_path}: {exc}") from exc
    if source.get("review_status") or "غیرقابل درون‌ریزی" in html:
        raise SystemExit(f"مقاله قرنطینه و غیرقابل بسته‌بندی است: {slug}")
    if (source.get("slug") != slug or str(source.get("id")) != str(post_id)
            or not isinstance(source.get("name"), str) or not source["name"].strip()):
        raise SystemExit(f"نام، نامک یا شناسهٔ JSON با خروجی همخوان نیست: {slug}")

    return {
        "slug": slug,
        "post_id": post_id,
        "title": title,
        "html": html,
        "meta": meta,
        "source": html_path,
    }


def wxr(page: dict, now: datetime) -> str:
    """یک <item> پیش‌نویس WXR."""
    meta_xml = []
    for key, value in page["meta"].items():
        if isinstance(value, (list, dict)):
            value = json.dumps(value, ensure_ascii=False)
        meta_xml.append(
            "    <wp:postmeta>\n"
            f"      <wp:meta_key>{xml_escape(str(key))}</wp:meta_key>\n"
            f"      <wp:meta_value>{xml_escape(str(value))}</wp:meta_value>\n"
            "    </wp:postmeta>"
        )

    date = now.strftime("%Y-%m-%d %H:%M:%S")
    description = page["meta"].get("sa_seo_description", "")
    return "\n".join(
        [
            "  <item>",
            f"    <title>{xml_escape(page['title'])}</title>",
            f"    <link>{SITE}/city/{page['slug']}/</link>",
            f"    <pubDate>{now.strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate>",
            "    <dc:creator><![CDATA[owner]]></dc:creator>",
            f"    <guid isPermaLink=\"false\">{SITE}/?p={page['post_id'] or 'new'}-{page['slug']}</guid>",
            f"    <description><![CDATA[{description}]]></description>",
            f"    <content:encoded><![CDATA[{page['html']}]]></content:encoded>",
            f"    <excerpt:encoded><![CDATA[{description}]]></excerpt:encoded>",
            "    <wp:post_id>0</wp:post_id>",
            f"    <wp:post_date>{date}</wp:post_date>",
            "    <wp:post_date_gmt>0000-00-00 00:00:00</wp:post_date_gmt>",
            "    <wp:comment_status>closed</wp:comment_status>",
            "    <wp:ping_status>closed</wp:ping_status>",
            f"    <wp:post_name>{xml_escape(page['slug'])}</wp:post_name>",
            "    <wp:status>draft</wp:status>",
            "    <wp:post_parent>0</wp:post_parent>",
            "    <wp:menu_order>0</wp:menu_order>",
            "    <wp:post_type>city</wp:post_type>",
            "    <wp:post_password></wp:post_password>",
            "    <wp:is_sticky>0</wp:is_sticky>",
            *meta_xml,
            f"    <wp:postmeta><wp:meta_key>sa_draft_target_id</wp:meta_key><wp:meta_value>{page['post_id']}</wp:meta_value></wp:postmeta>",
            "  </item>",
        ]
    )


def build_document(pages: list[dict], wave: str, now: datetime) -> str:
    head = f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0"
  xmlns:excerpt="http://wordpress.org/export/{WXR_VERSION}/excerpt/"
  xmlns:content="http://purl.org/rss/1.0/modules/content/"
  xmlns:wfw="http://wellformedweb.org/CommentAPI/"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:wp="http://wordpress.org/export/{WXR_VERSION}/">
<channel>
  <title>سرزمین آریان — پیش‌نویس‌های {xml_escape(wave)}</title>
  <link>{SITE}</link>
  <description>پیش‌نویس‌های آمادهٔ بازبینی مالک؛ هیچ‌کدام روی سایت منتشر نشده‌اند</description>
  <pubDate>{now.strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate>
  <language>fa-IR</language>
  <wp:wxr_version>{WXR_VERSION}</wp:wxr_version>
  <wp:base_site_url>{SITE}</wp:base_site_url>
  <wp:base_blog_url>{SITE}</wp:base_blog_url>
  <wp:author>
    <wp:author_id>0</wp:author_id>
    <wp:author_login><![CDATA[owner]]></wp:author_login>
    <wp:author_email><![CDATA[]]></wp:author_email>
    <wp:author_display_name><![CDATA[owner]]></wp:author_display_name>
    <wp:author_first_name><![CDATA[]]></wp:author_first_name>
    <wp:author_last_name><![CDATA[]]></wp:author_last_name>
  </wp:author>
"""
    body = "\n".join(wxr(p, now) for p in pages)
    return head + body + "\n</channel>\n</rss>\n"


def readme(pages: list[dict], wave: str) -> str:
    rows = "\n".join(
        f"| {i+1} | {p['title']} | `{p['slug']}` | {p['post_id']} | {len(re.sub(r'<[^>]+>', ' ', p['html']).split()):,} |"
        for i, p in enumerate(pages)
    )
    return f"""# بستهٔ پیش‌نویس {wave}

همهٔ موارد این بسته **پیش‌نویس** هستند. هیچ نوشتنی روی سایت زنده انجام نشده است.

| # | عنوان | نامک | شناسهٔ صفحهٔ فعلی | واژه |
|---:|---|---|---:|---:|
{rows}

## چطور وارد کنم؟

1. پس از نصب نسخهٔ قالب دارای درون‌ریز ZIP، در پیشخوان **سرزمین آریان ← درون‌ریزی ZIP پیش‌نویس** را باز کنید.
2. خودِ فایل ZIP را انتخاب و دکمهٔ «وارد کردن به‌صورت پیش‌نویس» را بزنید؛ حداکثر ۳۰ شهرستان در هر بسته.
3. نتیجهٔ هر ردیف را بررسی کنید. پیش‌نویس جداگانه ساخته می‌شود و صفحهٔ زنده تغییر نمی‌کند؛ ورود تکراریِ همان نسخه رد می‌شود.
4. پیش‌نویس و متا را با صفحهٔ فعلی مقایسه کنید؛ جایگزینی صفحهٔ اصلی با پشتیبان و بازبینی دستی مالک انجام می‌شود. منتشر کردن پیش‌نویس جداگانه جایگزین صفحهٔ اصلی نیست و می‌تواند صفحهٔ تکراری بسازد.

> اگر از درون‌ریز استاندارد وردپرس استفاده می‌کنید، فایل XML داخل پوشهٔ `wxr` را پس از استخراج انتخاب کنید، نه خود ZIP.

> فیلدهای سفارشی (`sa_cty_*`، `sa_faq`، `sa_sources`، مختصات و …) همراه همین فایل منتقل می‌شوند.

## فایل‌های همراه

- `pages/<نامک>-<شناسه>.html` — همان HTML خام (برای مقایسه یا کپی دستی).
- `pages/<نامک>-<شناسه>.meta.json` — متای کامل هر صفحه.
- `pages/<نامک>-<شناسه>.json` — منبع متنی (`replace_src/data`) برای ویرایش آینده.

## بررسی پیش از تحویل

پیش از ساخت بسته، گاردهای قالب، املا، نثر و سئو و بازبینی منابع و وضعیت صفحه جداگانه اجرا و ثبت می‌شوند؛ ساخت ZIP به‌تنهایی گواه تأیید نیست.
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", required=True, help="نام موج، مثلاً a3")
    ap.add_argument("--page", action="append", required=True, help="مسیر HTML تولیدشده (تکرارشدنی)")
    ap.add_argument("--out", default="dist", help="پوشهٔ خروجی ZIP")
    ap.add_argument("--source-root", default="tools/wp-agent/replace_src/data",
                    help="ریشهٔ JSON منبع برای کپی داخل بسته")
    args = ap.parse_args()

    pages = [read_page(Path(p), args.source_root) for p in args.page]
    now = datetime.now(timezone.utc)
    out_dir = (ROOT / args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"sarzaminaryan-drafts-{args.wave}.zip"

    xml = build_document(pages, args.wave, now)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"README-{args.wave}.md", readme(pages, args.wave))
        zf.writestr(f"wxr/drafts-{args.wave}.xml", xml)
        for p in pages:
            stem = f"{p['slug']}-{p['post_id']}"
            zf.writestr(f"pages/{stem}.html", p["html"])
            zf.writestr(f"pages/{stem}.meta.json", json.dumps(p["meta"], ensure_ascii=False, indent=2))
            src = ROOT / args.source_root / f"{p['slug']}.json"
            if src.exists():
                zf.writestr(f"pages/{stem}.json", src.read_text(encoding="utf-8"))

    # اعتبارسنجی سبک: XML باید تجزیه شود و تعداد item درست باشد
    import xml.etree.ElementTree as ET

    root = ET.fromstring(xml)
    items = root.findall("./channel/item")
    if len(items) != len(pages):
        raise SystemExit(f"تعداد item نادرست: {len(items)} != {len(pages)}")
    for it in items:
        status = it.find("{http://wordpress.org/export/1.2/}status")
        if status is None or status.text != "draft":
            raise SystemExit("همهٔ موارد باید draft باشند")

    size_kb = zip_path.stat().st_size / 1024
    try:
        shown = zip_path.relative_to(ROOT)
    except ValueError:
        shown = zip_path
    print(f"OK   {shown} — {len(pages)} پیش‌نویس، {size_kb:.1f} KB")
    for p in pages:
        print(f"     {p['slug']} (شناسهٔ فعلی {p['post_id']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

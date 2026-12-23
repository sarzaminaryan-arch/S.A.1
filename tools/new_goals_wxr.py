#!/usr/bin/env python3
"""ساخت فایل درون‌ریزی وردپرس (WXR) از پیش‌نویس‌های docs/new-goals/articles.

همهٔ مقاله‌ها با وضعیت «پیش‌نویس» و بدون دسته ساخته می‌شوند؛ پوستهٔ 2.51.1 و بالاتر
هنگام نخستین انتشار، دسته را از روی نامک می‌گذارد. پرسش‌ها و منابع به متای پوسته می‌روند.

    python3 tools/new_goals_wxr.py خروجی.xml
"""
from __future__ import annotations

import datetime
import html
import json
import re
import sys
from pathlib import Path

ARTICLES = Path(__file__).resolve().parent.parent / "docs/new-goals/articles"
SITE = "https://sarzaminaryan.ir"


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)


def table(lines: list[str]) -> str:
    rows = [[c.strip() for c in line.strip()[1:-1].split("|")] for line in lines]
    head, body = rows[0], rows[2:]
    out = ['<table class="sa-table"><thead><tr>']
    out += [f'<th scope="col">{inline(c)}</th>' for c in head]
    out.append("</tr></thead><tbody>")
    for row in body:
        if len(row) != len(head):
            raise ValueError(f"ردیف ناقص در جدول: {row}")
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>")
    return "".join(out) + "</tbody></table>"


def to_html(text: str) -> str:
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.split("\n")
        if lines[0].startswith("|"):
            out.append(table(lines))
        elif lines[0].startswith("## "):
            out.append(f"<h2>{inline(lines[0][3:])}</h2>")
        elif all(x.startswith("- ") for x in lines):
            out.append("<ul>" + "".join(f"<li>{inline(x[2:])}</li>" for x in lines) + "</ul>")
        elif all(re.match(r"\d+\. ", x) for x in lines):
            items = (re.sub(r"^\d+\. ", "", x) for x in lines)
            out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ol>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n\n".join(out)


def parse(path: Path) -> dict:
    front, text = path.read_text(encoding="utf-8").split("\n---\n", 1)
    meta = {k: v.strip('"') for k, v in re.findall(r"^(\w+): (.+)$", front, re.MULTILINE)}
    body, rest = text.split("\n## پرسش‌های متداول\n", 1)
    faq_text, sources = rest.split("\n## منابع\n", 1)
    meta["content"] = to_html(body)
    meta["faq"] = [
        {"q": q.strip(), "a": a.strip()}
        for q, a in re.findall(r"### (.+?)\n\n(.+?)(?=\n\n### |\Z)", faq_text.strip(), re.DOTALL)
    ]
    meta["sources"] = re.findall(r"^- \[(.+?)\]\((.+?)\)$", sources, re.MULTILINE)
    return meta


def cdata(value: str) -> str:
    return "<![CDATA[" + value.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def item(number: int, art: dict, now: str) -> str:
    meta = {
        "sa_seo_title": art["seo_title"],
        "sa_seo_description": art["seo_description"],
        "sa_focus_keyword": art["focus_keyword"],
        "sa_sources": "\n".join(f"{t} | {u}" for t, u in art["sources"]),
        "sa_faq": json.dumps(art["faq"], ensure_ascii=False),
    }
    rows = "".join(
        f"<wp:postmeta><wp:meta_key>{k}</wp:meta_key><wp:meta_value>{cdata(v)}</wp:meta_value></wp:postmeta>\n"
        for k, v in meta.items()
    )
    return f"""<item>
<title>{cdata(art['title'])}</title>
<link>{SITE}/?p={number}</link>
<dc:creator>{cdata('admin')}</dc:creator>
<guid isPermaLink="false">{SITE}/?new-goals={art['topic']}</guid>
<content:encoded>{cdata(art['content'])}</content:encoded>
<excerpt:encoded>{cdata(art['excerpt'])}</excerpt:encoded>
<wp:post_id>{number}</wp:post_id>
<wp:post_date>{now}</wp:post_date>
<wp:post_date_gmt>0000-00-00 00:00:00</wp:post_date_gmt>
<wp:comment_status>closed</wp:comment_status>
<wp:ping_status>closed</wp:ping_status>
<wp:post_name>{art['slug']}</wp:post_name>
<wp:status>draft</wp:status>
<wp:post_parent>0</wp:post_parent>
<wp:menu_order>0</wp:menu_order>
<wp:post_type>post</wp:post_type>
<wp:post_password></wp:post_password>
<wp:is_sticky>0</wp:is_sticky>
{rows}</item>
"""


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    articles = [parse(p) for p in sorted(ARTICLES.glob("[0-9]*.md"))]
    items = "".join(item(i, a, now) for i, a in enumerate(articles, 1))
    Path(sys.argv[1]).write_text(
        f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:wp="http://wordpress.org/export/1.2/">
<channel>
<title>سرزمین آریان</title>
<link>{SITE}</link>
<language>fa-IR</language>
<wp:wxr_version>1.2</wp:wxr_version>
<wp:base_site_url>{SITE}</wp:base_site_url>
<wp:base_blog_url>{SITE}</wp:base_blog_url>
{items}</channel>
</rss>
""",
        encoding="utf-8",
    )
    print(f"{len(articles)} پیش‌نویس در {sys.argv[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

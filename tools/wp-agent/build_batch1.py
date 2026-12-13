"""Shared Gutenberg primitives reconstructed from the delivered county ZIPs."""

import re
from html import unescape
from urllib.parse import urlsplit

BANS = (
    "باید",
    "راستش",
    "به‌زودی",
    "در حال ساخت",
    "کلنگ",
    "اسرائیل",
    "اسراییل",
    "منبع معتبر",
    "فاقد منبع",
    "بدون منبع",
    "تأیید نمی‌شود",
    "تایید نمی‌شود",
    "بررسی بیشتر",
    "بازبینی",
    "منبعی یافت",
    "نیازمند بررسی",
    "نامشخص",
    "منبع پایهٔ شهرستان",
    "تأیید نشده",
    "در حال تکمیل",
    "placeholder",
    "TODO",
    "[منبع",
    "منبع؟",
    "تقریبی و نیازمند",
    "برآوردی و",
    "ثبت نشده",
    "یادداشت اصلاحی",
    "جمع‌بندی اصلاحی",
    "دادهٔ پایهٔ شهرستان",
    "لازم است",
    "در بر می‌گیرد",
    "به گفته",
    "به گزارش",
    "به نقل از",
    "به معرفی",
    "به روایت",
    "همان منبع",
    "همان معرفی",
    "بر پایهٔ گزارش",
    "در گزارش‌های محلی",
    "در گزارش‌های استانی",
    "خبرگزاری",
    "ایرنا",
    "ایسنا",
    "تسنیم",
)
FLOORS = {
    "intro": 150,
    "map": 200,
    "history": 240,
    "people": 200,
    "economy": 200,
    "stay": 260,
    "modern": 20,
}
H3 = (
    "زیرساخت‌های ۱۰ سال اخیر",
    "وعده‌ها و پروژه‌های رفاهی: چه شد؟",
    "مشکلات امروز شهرستان",
    "مردم چه می‌خواهند؟",
)


def paras(v):
    return [p.strip() for p in (v if isinstance(v, list) else [v]) if p.strip()]


def para_blocks(ps):
    return "\n".join(
        f"<!-- wp:paragraph --><p>{p}</p><!-- /wp:paragraph -->" for p in ps
    )


def h2_block(text):
    return f'<!-- wp:heading --><h2 class="wp-block-heading">{text}</h2><!-- /wp:heading -->'


def h3_block(text):
    return (
        '<!-- wp:heading {"level":3} --><h3 class="wp-block-heading">'
        + text
        + "</h3><!-- /wp:heading -->"
    )


def list_block(items):
    return (
        "<!-- wp:list --><ul>"
        + "".join(f"<li>{v}</li>" for v in items)
        + "</ul><!-- /wp:list -->"
    )


def section(key, h2, inner):
    return f"<!-- sa:sec:{key} -->\n{h2_block(h2)}\n{inner}\n<!-- /sa:sec:{key} -->"


def plain(text):
    return unescape(re.sub("<[^>]+>", " ", text))


def sections(text):
    return re.findall(r"<!-- sa:sec:(\w+) -->(.*?)<!-- /sa:sec:\1 -->", text, re.DOTALL)


def validate(content, sources, faq, name):
    text = plain(content)
    w = len(text.split())
    rows = []

    def check(label, good, detail):
        rows.append(("green" if good else "red", label, str(detail)))

    check("واژه با تیتر", 1000 <= w <= 1550, w)
    bad = [b for b in BANS if b in text]
    check("زبان", not bad, ", ".join(bad) or "۰")
    invalid = re.findall(
        r"<(?:table|tr|td|th|h1|sup)\b|\[\d+\]|```|[كية]", content, re.IGNORECASE
    )
    check("قالب", not invalid, len(invalid))
    keys = [k for k, _ in sections(content)]
    check("ترتیب", keys == list(FLOORS), ", ".join(keys))
    headings = re.findall("<h3[^>]*>(.*?)</h3>", content)
    check("زیربخش‌ها", tuple(headings) == H3, len(headings))
    links = re.findall(r'href="([^"]+)"', content)
    check("پیوند", len(links) == 1 and "/province/" in links[0], len(links))
    urls = [urlsplit(x["url"]) for x in sources]
    check(
        "منابع",
        2 <= len(urls) <= 4
        and len({u.hostname for u in urls}) >= 2
        and all(
            u.hostname and u.path.strip("/") and u.scheme in ("http", "https")
            for u in urls
        ),
        len(urls),
    )
    check("پرسش‌ها", len(faq) >= 3 and all(x["q"] and x["a"] for x in faq), len(faq))
    return rows, ("red" if any(x[0] == "red" for x in rows) else "green"), w

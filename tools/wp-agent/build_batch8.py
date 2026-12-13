"""Build locally only; refuse to package incomplete, invalid or repeated texts."""

import json
import re
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from batch8_data import HERE, PROVINCE, REG_POP, ROOT, SOURCES, load
from batch8_geo import CENTERS, GEO
from build_batch1 import (
    FLOORS,
    H3,
    h3_block,
    para_blocks,
    plain,
    section,
    sections,
    validate,
)
from run_shingle8 import check, strip_h

TITLES = {
    "map": "شهرستان {n} کجاست؟ موقعیت، جغرافیا و همسایه‌ها",
    "history": "تاریخچه، پیشینه و میراث تاریخی {n}",
    "people": "مردم، زبان، فرهنگ و هنرهای بومی",
    "economy": "اقتصاد، مشاغل و محصولات شاخص {n}",
    "stay": "راهنمای سفر به {n}؛ مسیرها، اقامت و نکات ایمنی",
    "modern": "{n} امروز؛ زیرساخت، تحولات و چهرهٔ معاصر",
}


def archive(files):
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        for name, data in files.items():
            z.writestr(
                ZipInfo(name, (2026, 12, 13, 0, 0, 0)), data, compress_type=ZIP_DEFLATED
            )
    return buf.getvalue()


def build(slug):
    return render(
        slug,
        load(slug),
        PROVINCE[slug][1],
        REG_POP[slug],
        GEO[slug][6],
        slug in CENTERS,
    )


def render(slug, d, code, population, note, city_point, population_note=None):
    name, m = d["name"], d["modern"]
    lat, lng = d["lat"], d["lng"]
    blocks = [section("intro", d["tagline"], para_blocks(d["intro"]))]
    for key, title in TITLES.items():
        if key == "modern":
            inner = "\n".join(
                h3_block(h) + "\n" + para_blocks([m[k]])
                for h, k in zip(
                    H3, ("infra", "promises_txt", "problems_txt", "needs_txt")
                )
            )
        else:
            inner = para_blocks(d[key])
        blocks.append(section(key, title.format(n=name), inner))
    content = "\n".join(blocks)
    sources = d["sources"]
    meta = {"sa_cty_" + k: v for k, v in d["meta"].items()}
    if "sa_cty_elevation" in meta:
        meta["sa_city_elevation"] = meta.pop("sa_cty_elevation")
    meta.update(
        sa_city_slug=slug,
        sa_cty_population=population,
        sa_cty_census_year=1395,
        lat=lat,
        lng=lng,
        sa_city_latitude=lat,
        sa_city_longitude=lng,
        sa_google_map_url=f"https://www.google.com/maps?q={lat},{lng}",
        sa_city_schema_type="City + TouristDestination",
        sa_schema_contained_in=code,
        sa_cty_promises=m["promises"],
        sa_cty_problems=m["problems"],
        sa_cty_needs=m["needs"],
        sa_sources="\n".join(
            "{title} | {org} | {url} | {date}".format(**s) for s in sources
        ),
    )
    article = {
        "schema": "sa-county-article/1.0",
        "slug": slug,
        "registry_slug": slug,
        "post_type": "city",
        "name": name,
        "title": "شهرستان " + name,
        "excerpt": d["seo"]["description"],
        "meta": meta,
        "sources": sources,
        "seo": d["seo"],
        "faq": d["faq"],
    }
    rows, _, words = validate(content, sources, d["faq"], name)

    def test(label, valid, value):
        rows.append(("green" if valid else "red", label, str(value)))

    body_words = len(plain(strip_h(content)).split())
    test("واژه بدون تیتر", 1000 <= body_words <= 1550, body_words)
    test("استان", f'href="/province/{code}/"' in d["intro"][0], code)
    test("مختصات", 25 <= lat <= 40 and 44 <= lng <= 63.8, f"{lat}, {lng}")
    test("متا", len(meta) == 28 and all(meta.values()), len(meta))
    test("سئو", len(d["seo"]) == 5 and all(d["seo"].values()), len(d["seo"]))
    test(
        "عنوان منابع",
        len(sources) <= 3 and all(len(s["title"]) >= 12 for s in sources),
        len(sources),
    )
    total = 0
    for k, html in sections(content):
        count = len(re.findall(r"[^\W\d_]+", plain(html)))
        test(k, count >= FLOORS[k], f"{count} / {FLOORS[k]}")
        if k != "modern":
            total += count
    test("واژه افزونه بدون بخش امروز", total >= 1250, total)
    errors = [r for r in rows if r[0] == "red"]
    status = "FAIL" if errors else "PASS"
    print(f"{slug:18} {words} (body {body_words}, PHP {total}) {status}", errors or "")
    report = [
        f"# گزارش محلی {name} — {status}",
        "",
        "| آزمون | نتیجه | مقدار |",
        "|---|---|---|",
    ]
    report += [f"| {label} | {level} | {result} |" for level, label, result in rows]
    report += [
        "",
        "## قیدها",
        population_note
        or f"- جمعیت {population} از master-catalog برای ۱۳۹۵ است، نه برآورد امروز.",
        "- نقطه تقریبی مرکز شهرستان است، نه جاذبه."
        if city_point
        else "- مختصات از region-facts.php برای نمایش کلی شهرستان است، نه ورودی جاذبه.",
        "- " + note,
        "- فاصله، ارتفاع و تقسیمات فقط در صورت وجود پشتوانه درج شده‌اند. اعداد مسیر تقریبی‌اند.",
        "- وضعیت طرح‌ها تا تاریخ خبر است؛ نشانه اجرا به معنی نظرسنجی رضایت نیست.",
        "- شمارش اول با فاصله است؛ کف‌های بخشی از الگوی حروف یونیکد افزونه استفاده می‌کنند.",
    ]
    return article, content, "\n".join(report) + "\n", errors


def main():
    articles = {slug: build(slug) for slug in SOURCES}
    package(articles, 8)


def package(articles, batch):
    bad = sum(bool(v[3]) for v in articles.values())
    print("BAD:", bad)
    if check({slug: v[1] for slug, v in articles.items()}, batch) or bad:
        raise SystemExit(1)
    files = {
        slug + ".zip": archive(
            {
                "article.json": json.dumps(a, ensure_ascii=False, indent=2),
                "content.html": html,
                "filter-report.md": report,
            }
        )
        for slug, (a, html, report, _) in articles.items()
    }
    dest = ROOT / f"deliverables/county-import/batch{batch}"
    for path in (HERE / f"out/b{batch}", dest):
        path.mkdir(parents=True, exist_ok=True)
        for fn, data in files.items():
            (path / fn).write_bytes(data)
    (dest / f"batch{batch}-counties.zip").write_bytes(archive(files))


if __name__ == "__main__":
    main()

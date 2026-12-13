"""Build the owner's last two groups of nine. Use the delivered previous archive."""

import sys

from batch8_data import CATALOG, read_county
from build_batch8 import package, render
from final_geo import GEO

GROUPS = {10: tuple(GEO)[:9], 11: tuple(GEO)[9:]}


def build(batch, slug, record):
    x = CATALOG[slug]
    name = x["name"]
    center, point, numbers, relation = GEO[slug]
    counts, scope, card, desc, faq, sources = record
    pop = sum(counts)
    if x["population_1395"] not in (None, pop):
        raise ValueError("Registry changed: " + slug)
    pairs = [line.partition("؟ ") for line in faq.split("|")]
    questions = [(q + sep.strip(), a) for q, sep, a in pairs if sep]
    data = read_county(
        batch,
        slug,
        name,
        x["province"],
        x["province_slug"],
        *point,
        center + "|" + card,
        numbers,
        desc,
        pop,
        questions,
        sources,
    )
    persian = str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹٬")
    answer = f"{pop:,} نفر؛ {scope}".translate(persian)
    data["faq"][-1] = {
        "q": f"جمعیت محدوده {name} در سرشماری ۱۳۹۵ چقدر بود؟",
        "a": answer,
    }
    if (
        len(data["faq"]) != 5
        or len(sources) != 3
        or len({s["url"] for s in sources}) != 3
    ):
        raise ValueError(slug)
    popnote = (
        "- کاتالوگ فاقد رقم است. "
        + answer
        + " مبنای سال ۱۳۹۵: "
        + " + ".join(map(str, counts))
        + "؛ نه جمعیت امروز یا سرشماری شهرستان مستقل."
    )
    area = (
        f"مساحت محاسبه‌شده از مرز © OpenStreetMap contributors (ODbL) https://www.openstreetmap.org/relation/{relation}"
        if relation
        else "وسعت تقریبی از گزارش زمین‌لرزه صفی‌آباد، رکنا ۱۱۸۷۲۵۷."
    )
    note = (
        "فاصله مستقیم مرکز تا مرکز استان است، نه جاده‌ای. ارتفاع تخمین شبکه زمین ETOPO2 در حوالی شهر است. تقسیمات پایان ۱۴۰۴. "
        + area
    )
    return render(slug, data, x["province_slug"], pop, note, True, popnote)


if __name__ == "__main__":
    batch = int(sys.argv[1])
    if batch == 10:
        from batch10_data import RECORDS
    elif batch == 11:
        from batch11_data import RECORDS
    else:
        raise ValueError(batch)
    if set(RECORDS) != set(GROUPS[batch]):
        raise ValueError("Unexpected county list")
    package({s: build(batch, s, RECORDS[s]) for s in GROUPS[batch]}, batch)

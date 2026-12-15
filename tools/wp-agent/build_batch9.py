"""Batch 9: source MDX, editorial cards and the same importer checks as batch 8."""

from batch8_data import CATALOG, read_county
from batch9_data import RECORDS
from build_batch8 import package, render


def build(slug):
    x = CATALOG[slug]
    if x["wave"] != "w32":
        raise ValueError(slug)
    numbers, point, note, card, desc, questions, sources, _refs = RECORDS[slug]
    population = x["population_1395"]
    population_note = None
    if slug == "baruq":
        if population is not None and population != 22385:
            raise ValueError("Review revised Baruq registry")
        population = 15800 + 6585
        population_note = "- باروق در رجیستری عدد ندارد. ۲۲٬۳۸۵ حاصل بازتجمیع ۱۵٬۸۰۰ و ۶٬۵۸۵ نفر در محدوده امروزی دو بخش برای سال ۱۳۹۵ است؛ شهرستان در ۱۴۰۰ مستقل شد."
    d = read_county(
        9,
        slug,
        x["name"],
        x["province"],
        x["province_slug"],
        *point,
        card,
        numbers,
        desc,
        population,
        questions,
        sources,
    )
    if population_note:
        d["faq"][-1] = {
            "q": "جمعیت محدوده کنونی باروق در ۱۳۹۵ چقدر بود؟",
            "a": "با جمع آمار آبادی‌ها و شهر در مرزهای امروزی، ۲۲٬۳۸۵ نفر به دست می‌آید. آن سال باروق هنوز تابع میاندوآب بود.",
        }
    a, h, r, e = render(
        slug, d, x["province_slug"], population, note, True, population_note
    )
    if len(a["faq"]) != 5 or len(sources) != 3:
        raise ValueError(slug)
    return a, h, r, e


if __name__ == "__main__":
    package({slug: build(slug) for slug in CATALOG if slug in RECORDS}, 9)

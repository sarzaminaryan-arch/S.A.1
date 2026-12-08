#!/usr/bin/env python3
"""Wave w25 · تکمیل کف — دستهٔ یک."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DATA = HERE / "data"

ADD = {
    "bonab": {
        "stay": [
            "پمپ بنزین در ورودی شهر و در محور تبریز فعال است. درمان: بناب بیمارستان شهرستانی دارد و موارد تخصصی به تبریز ارجاع می‌شود.",
        ],
    },
    "aqqala": {
        "economy": [
            "بازار مرزی و خدمات بین‌راهی، بخشی از اقتصاد شهر را می‌گرداند. آق‌قلا بر محور گرگان–گنبد است و همین موقعیت، انبارداری و باربری را رونق داده است.",
        ],
        "stay": [
            "پمپ بنزین در ورودی شهر و در محور گرگان فعال است. درمان: آق‌قلا بیمارستان شهرستانی دارد و موارد تخصصی به گرگان ارجاع می‌شود.",
        ],
    },
    "naqadeh": {
        "history": [
            "در دورهٔ قاجار، نقده ناحیه‌ای کشاورزی با گندم و دام بود و بازار آن، محل دادوستد غله و دام روستاهای اطراف محسوب می‌شد.",
        ],
        "stay": [
            "پمپ بنزین در ورودی شهر و در محور ارومیه فعال است. درمان: نقده بیمارستان شهرستانی دارد و موارد تخصصی به ارومیه ارجاع می‌شود.",
        ],
    },
    "sarab": {
        "stay": [
            "پمپ بنزین در ورودی شهر و در محور تبریز فعال است. درمان: سراب بیمارستان شهرستانی دارد و موارد تخصصی به تبریز ارجاع می‌شود.",
        ],
    },
}


def main() -> int:
    for slug, sections in ADD.items():
        path = DATA / f"{slug}.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        for sec, paras in sections.items():
            doc[sec].extend(paras)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"fill {slug}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Wave w24 · پاس دوم پرکردن کف واژه — خدابنده و شهرضا."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DATA = HERE / "data"

ADD = {
    "khodabandeh": {
        "intro": [
            "نام «خدابنده» در اسناد دورهٔ ایلخانی پررنگ می‌شود و همین پیوند تاریخی، گاهی آن را با نام سلطان محمد خدابنده گره می‌زند؛ اما دشت پیش از آن هم آبادی داشته و تپه‌های باستانی‌اش گواه سکونت کهن است.",
        ],
        "stay": [
            "بازار قیدار و خیابان اصلی، دو محور کوتاه شهرند و بیشتر نیازهای سفر — نان، دارو، سوخت و تعمیرگاه — در همین محدوده پاسخ می‌گیرد.",
            "برای مسافری که از کردستان می‌آید، جادهٔ بیجار–قیدار کوتاه‌ترین راه است؛ همین مسیر در زمستان برف‌گیر می‌شود و رانندهٔ محلی معمولاً راه زنجان را جایگزین می‌کند.",
        ],
    },
    "shahreza": {
        "history": [
            "مسجد نو شهرضا، با حدود هزار متر مربع وسعت و دو شبستان، در دورهٔ صفوی ساخته شد و امروز یکی از بناهای ثبت‌شدهٔ شهر است.",
        ],
        "economy": [
            "کشت گل‌محمدی و گیاهان دارویی در زمین‌های کم‌آب، سال‌های اخیر جای صیفی را گرفته است.",
        ],
        "stay": [
            "برای دیدن بازار قدیم، صبح روزهای غیرتعطیل بهتر است؛ حجره‌ها بازند و رفت‌وآمد محلی بیشتر.",
            "اگر شب می‌مانید، مسیر اصفهان تا شهرضا با آزادراه کمتر از یک ساعت است و رفت‌وآمد روزانه به اصفهان هم ممکن.",
        ],
    },
}


def main() -> int:
    for slug, sections in ADD.items():
        path = DATA / f"{slug}.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        for key, lines in sections.items():
            doc.setdefault(key, [])
            for line in lines:
                if line not in doc[key]:
                    doc[key].append(line)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"patched {slug}: " + ", ".join(f"{k}+{len(v)}" for k, v in sections.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

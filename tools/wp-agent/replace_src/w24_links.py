#!/usr/bin/env python3
"""Wave w24 · پیوند استان در بدنهٔ هر بیست صفحه.

`selected_template_filter` پیوند `/province/<استان>/` را در بخش intro یا map
می‌خواهد و فقط `href` داخل گیومهٔ دوتایی را می‌شناسد. این پاس بعد از
`w24_fill*` اجرا می‌شود و پیوند را در نخستین بندِ intro که نام استان دارد
جای می‌گذارد.
"""
from __future__ import annotations

import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

PROVINCES = {
    "tonekabon": ("mazandaran", "مازندران"),
    "zabol": ("sistan-baluchestan", "سیستان و بلوچستان"),
    "khodabandeh": ("zanjan", "زنجان"),
    "shahreza": ("isfahan", "اصفهان"),
    "bandar-lengeh": ("hormozgan", "هرمزگان"),
    "baneh": ("kurdistan", "کردستان"),
    "osku": ("east-azerbaijan", "آذربایجان شرقی"),
    "ahar": ("east-azerbaijan", "آذربایجان شرقی"),
    "mobarakeh": ("isfahan", "اصفهان"),
    "meshgin-shahr": ("ardabil", "اردبیل"),
    "qeshm": ("hormozgan", "هرمزگان"),
    "shirvan": ("north-khorasan", "خراسان شمالی"),
    "eslamabad-e-gharb": ("kermanshah", "کرمانشاه"),
    "ghorveh": ("kurdistan", "کردستان"),
    "bandar-e-anzali": ("gilan", "گیلان"),
    "khaf": ("razavi-khorasan", "خراسان رضوی"),
    "piranshahr": ("west-azerbaijan", "آذربایجان غربی"),
    "shadegan": ("khuzestan", "خوزستان"),
    "zarand": ("kerman", "کرمان"),
    "shabestar": ("east-azerbaijan", "آذربایجان شرقی"),
}


def main() -> int:
    for slug, (pslug, pname) in PROVINCES.items():
        path = DATA / f"{slug}.json"
        if not path.is_file():
            print(f"skip {slug}: no data file yet")
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        anchor = f'<a href="/province/{pslug}/" target="_self">استان {pname}</a>'
        if any("/province/" in p for sec in ("intro", "map") for p in doc.get(sec, [])):
            print(f"has  {slug}")
            continue
        needle = f"استان {pname}"
        placed = False
        for sec in ("intro", "map"):
            for i, para in enumerate(doc.get(sec, [])):
                if needle in para:
                    doc[sec][i] = para.replace(needle, anchor, 1)
                    placed = True
                    break
            if placed:
                break
        if not placed:
            for i, para in enumerate(doc.get("intro", [])):
                if not isinstance(para, str) or "/province/" in para:
                    continue
                doc["intro"][i] = (
                    '<a href="/province/' + pslug + '/" target="_self">استان ' + pname + "</a>؛ "
                    + para[0].lower() + para[1:]
                )
                placed = True
                break
            if not placed:
                print(f"WARN {slug}: جایی برای پیوند پیدا نشد")
                continue
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"link {slug} → /province/{pslug}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

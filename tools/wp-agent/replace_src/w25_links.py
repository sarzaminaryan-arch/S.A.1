#!/usr/bin/env python3
"""Wave w25 · پیوند استان در بدنهٔ هر شانزده صفحه."""
from __future__ import annotations

import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

PROVINCES = {
    "bonab": ("east-azerbaijan", "آذربایجان شرقی"),
    "aqqala": ("golestan", "گلستان"),
    "naqadeh": ("west-azerbaijan", "آذربایجان غربی"),
    "sarab": ("east-azerbaijan", "آذربایجان شرقی"),
    "gachsaran": ("kohgiluyeh-boyer-ahmad", "کهگیلویه و بویراحمد"),
    "buin-zahra": ("qazvin", "قزوین"),
    "firuzabad": ("fars", "فارس"),
    "esfarayen": ("north-khorasan", "خراسان شمالی"),
    "sardasht": ("west-azerbaijan", "آذربایجان غربی"),
    "kalaleh": ("golestan", "گلستان"),
    "qayenat": ("south-khorasan", "خراسان جنوبی"),
    "ramhormoz": ("khuzestan", "خوزستان"),
    "masjed-soleyman": ("khuzestan", "خوزستان"),
    "malekan": ("east-azerbaijan", "آذربایجان شرقی"),
    "azarshahr": ("east-azerbaijan", "آذربایجان شرقی"),
    "astaneh-ye-ashrafiyeh": ("gilan", "گیلان"),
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

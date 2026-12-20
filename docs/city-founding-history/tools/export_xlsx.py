"""Export counties-founding.json to counties-founding.xlsx (one row per county, sorted as in JSON).
Run: python3 export_xlsx.py  (needs openpyxl)."""
import json, pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

root = pathlib.Path(__file__).resolve().parents[1]
d = json.loads((root / "counties-founding.json").read_text(encoding="utf-8"))

cols = [
    ("ردیف", None), ("slug", "slug"), ("شهرستان", "county_name"), ("استان (slug)", "province_slug"),
    ("سال تأسیس استقرار (میلادی؛ منفی = پ.م.)", "settlement_year_bce_ce"), ("مبنای استقرار", "settlement_basis"),
    ("سال تأسیس شهر (میلادی)", "city_founding_year"), ("مبنای تأسیس شهر", "city_founding_basis"),
    ("سال تأسیس شهرستان (میلادی)", "county_founding_year"), ("جداشده از", "separated_from"),
    ("نام‌های پیشین", "former_names"), ("سال تغییر نام", "rename_year"),
    ("اطمینان", "confidence"), ("وضعیت", "status"), ("منابع", "sources"),
]
wb = Workbook(); ws = wb.active; ws.title = "counties"
ws.append([c[0] for c in cols])
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E78")
    c.alignment = Alignment(wrap_text=True, vertical="center")
for i, row in enumerate(d["counties"], 1):
    out = [i]
    for _, key in cols[1:]:
        v = row.get(key) if key else None
        if isinstance(v, list): v = " | ".join(str(x) for x in v)
        out.append(v)
    ws.append(out)
widths = [7, 16, 20, 18, 18, 40, 16, 44, 18, 24, 34, 12, 12, 16, 60]
for idx, w in enumerate(widths, 1):
    ws.column_dimensions[ws.cell(1, idx).column_letter].width = w
for r in ws.iter_rows(min_row=2):
    for c in r: c.alignment = Alignment(wrap_text=True, vertical="top")
ws.freeze_panes = "C2"; ws.auto_filter.ref = ws.dimensions
wb.save(root / "counties-founding.xlsx")
print("rows:", len(d["counties"]))

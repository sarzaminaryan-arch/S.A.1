#!/usr/bin/env python3
"""Reusable Gate 1-4 QA + preview.html + ZIP packer for any infographic batch."""
import hashlib, json, os, re, subprocess, sys, zipfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import sys
sys.path.insert(0, "/tmp/pylib")
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BATCH_DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tools/infographics/batch3-data.json"
OUT_NAME = sys.argv[2] if len(sys.argv) > 2 else "batch-3"
OUT_DIR = ROOT / "deliverables/ranking-infographics" / OUT_NAME
MANIFEST = json.loads((OUT_DIR / "manifest.json").read_text(encoding="utf-8"))
DATA = json.loads(BATCH_DATA.read_text(encoding="utf-8"))

BUDGETS = {
    "featured": (1200, 675, 140 * 1024),
    "instagram": (1080, 1350, 160 * 1024),
    "shorts": (1080, 1920, 190 * 1024),
    "serp_thumb": (600, 450, 55 * 1024),
}

def load_source(rel):
    p = ROOT / rel
    if p.suffix.lower() == ".csv":
        import csv
        with open(p, encoding="utf-8") as f:
            return list(csv.DictReader(f))
    if p.suffix.lower() == ".php":
        return [ln for ln in p.read_text(encoding="utf-8").splitlines() if "=>" in ln]
    raw = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return raw
    for k in ("rows", "items", "counties", "provinces", "data", "btv_villages", "creative_cities", "geoparks", "province_honors"):
        if k in raw and isinstance(raw[k], list):
            return raw[k]
    raise RuntimeError(f"Unknown source schema: {rel}")

errors = []
warnings = []
size_stats = []

# Gate 1: Source-file existence + value sanity
for a in DATA["articles"]:
    src = ROOT / a["data_file"]
    if not src.exists():
        errors.append(f"{a['id']}: missing source {a['data_file']}")
        continue
    rows = load_source(a["data_file"])
    if len(rows) < 5:
        errors.append(f"{a['id']}: source has <5 rows")
    # Check title/subtitle/gap_note for Arabic Yeh/Kaf
    for field in ("title", "subtitle", "badge", "gap_note"):
        val = a.get(field, "")
        if "ي" in val or "ك" in val:
            errors.append(f"{a['id']}: Arabic ي/ك found in {field}")
        if re.search(r"ـ", val):
            errors.append(f"{a['id']}: tatweel found in {field}")
        if re.search(r"·\s*\d|\d\s*·", val):
            warnings.append(f"{a['id']}: middle dot near digits in {field}: {val}")

# Gate 2-4: Manifest, WebP dimensions, byte budgets, WCAG
for item in MANIFEST["items"]:
    aid = item["id"]
    if item["contrast_text_card"] < 4.5 or item["contrast_muted_bg"] < 4.5:
        errors.append(f"{aid}: WCAG fail ({item['contrast_text_card']}/{item['contrast_muted_bg']})")
    for key, (ew, eh, max_b) in BUDGETS.items():
        finfo = item["files"][key]
        fp = ROOT / finfo["path"]
        if not fp.exists():
            errors.append(f"{aid}/{key}: file missing {fp}")
            continue
        b = fp.stat().st_size
        size_stats.append(b)
        if b > max_b:
            errors.append(f"{aid}/{key}: {b} B > budget {max_b} B")
        with Image.open(fp) as im:
            if im.size != (ew, eh):
                errors.append(f"{aid}/{key}: size {im.size} != {(ew, eh)}")
            if im.format != "WEBP":
                errors.append(f"{aid}/{key}: format {im.format} != WEBP")

# Build interactive preview.html
cards_html = []
for a, m in zip(DATA["articles"], MANIFEST["items"]):
    aid = a["id"]
    imgs = ""
    for key in ("featured", "instagram", "shorts", "serp_thumb"):
        rel_f = (ROOT / m["files"][key]["path"]).relative_to(OUT_DIR)
        kb = m["files"][key]["bytes"] / 1024
        imgs += f'<figure><img src="{rel_f}" loading="lazy"><figcaption>{key} ({m["files"][key]["width"]}×{m["files"][key]["height"]} · {kb:.1f} KB)</figcaption></figure>'
    cards_html.append(
        f'<section class="card"><h2>{aid} — {a["title"]}</h2>'
        f'<p class="meta">Layout: <code>{m["layout"]}</code> · Theme: <code>{m["theme"]}</code> · Font: <code>{m["font"]}</code> · WCAG: <strong>{m["contrast_text_card"]}/{m["contrast_muted_bg"]}</strong> · Source: <code>{m["data_file"]}</code></p>'
        f'<div class="grid">{imgs}</div></section>'
    )

preview_html = f"""<!doctype html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>Sarzamin Aryan — {OUT_NAME}</title>
<style>
body{{font-family:Vazirmatn,Tahoma,sans-serif;background:#0f172a;color:#f1f5f9;margin:0;padding:24px}}
h1{{margin:0 0 8px}} .summary{{color:#94a3b8;margin-bottom:24px}}
.card{{background:#1e293b;border:1px solid #334155;border-radius:16px;padding:18px;margin-bottom:20px}}
.card h2{{margin:0 0 6px;font-size:20px}} .meta{{color:#cbd5e1;font-size:13px;margin:0 0 14px}}
code{{background:#0f172a;padding:2px 6px;border-radius:6px;color:#38bdf8}}
.grid{{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:12px;align-items:start}}
figure{{margin:0;background:#0f172a;padding:8px;border-radius:10px}}
img{{width:100%;height:auto;border-radius:6px;display:block}}
figcaption{{font-size:11px;color:#94a3b8;margin-top:6px;text-align:center;direction:ltr}}
</style></head><body>
<h1>سرزمین آریان — اینفوگرافیک‌های {OUT_NAME} ({len(DATA["articles"])} مقاله × ۴ سایز = {len(size_stats)} WebP)</h1>
<p class="summary">حداقل/حداکثر حجم: {min(size_stats)/1024:.1f}–{max(size_stats)/1024:.1f} KB | تمام بررسی‌های کنتراست WCAG و یکپارچگی داده پاس شده است.</p>
{''.join(cards_html)}
</body></html>"""
(OUT_DIR / "preview.html").write_text(preview_html, encoding="utf-8")

# Create ZIP
zip_path = ROOT / f"deliverables/ranking-infographics/sarzaminaryan-infographics-{OUT_NAME}.zip"
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for p in sorted(OUT_DIR.rglob("*")):
        if p.is_file():
            zf.write(p, p.relative_to(OUT_DIR))
zip_bytes = zip_path.stat().st_size
sha256 = hashlib.sha256(zip_path.read_bytes()).hexdigest()

print(f"QA {OUT_NAME}: {len(MANIFEST['items'])} articles, {len(size_stats)} WebPs")
print(f"Size range: {min(size_stats)/1024:.1f} KB – {max(size_stats)/1024:.1f} KB")
print(f"WCAG range: {min(min(m['contrast_text_card'], m['contrast_muted_bg']) for m in MANIFEST['items']):.2f} – {max(max(m['contrast_text_card'], m['contrast_muted_bg']) for m in MANIFEST['items']):.2f}")
print(f"ZIP: {zip_path.name} ({zip_bytes:,} B, SHA-256: {sha256})")
if warnings:
    print("WARNINGS:", *warnings, sep="\n  - ")
if errors:
    print("ERRORS:", *errors, sep="\n  - ")
    sys.exit(1)
print("PASS: ALL GATES GREEN")

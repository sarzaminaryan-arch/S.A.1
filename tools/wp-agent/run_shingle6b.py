# -*- coding: utf-8 -*-
"""شنگل مشترک نوبت ۶ — از همهٔ خروجی‌های موجود (html و زیپ‌های تک‌شهری)"""
import sys, os, zipfile, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shingle import extract, ngrams, runs

ROOT = "/home/user/S.A.1"
files = []

# نوبت ۳: htmlهای باز
b3 = os.path.join(ROOT, "tools/wp-agent/out/b3")
if os.path.isdir(b3):
    for fn in sorted(os.listdir(b3)):
        if fn.endswith(".html"):
            files.append(("b3/" + fn[:-5], extract(open(os.path.join(b3, fn), encoding="utf-8").read())))

# زیپ‌های تک‌شهری out/b4, b5, b6
for d, pref in (("b4", "b4"), ("b5", "b5"), ("b6", "b6")):
    full = os.path.join(ROOT, "tools/wp-agent/out", d)
    if not os.path.isdir(full):
        continue
    for fn in sorted(os.listdir(full)):
        if fn.endswith(".zip") and "counties" not in fn:
            with zipfile.ZipFile(os.path.join(full, fn)) as z:
                files.append((pref + "/" + fn[:-4], extract(z.read("content.html").decode("utf-8"))))

# زیپ‌های تک‌شهری deliverables بچ ۱ و ۲
for d, pref in (("batch1", "b1"), ("batch2", "b2")):
    full = os.path.join(ROOT, "deliverables/county-import", d)
    if not os.path.isdir(full):
        continue
    for fn in sorted(os.listdir(full)):
        if fn.endswith(".zip") and "counties" not in fn:
            with zipfile.ZipFile(os.path.join(full, fn)) as z:
                names = [n for n in z.namelist() if n.endswith("content.html")]
                if names:
                    files.append((pref + "/" + fn[:-4], extract(z.read(names[0]).decode("utf-8"))))

print("files:", len(files))
grammars, signatures = {}, {}
for fn, txt in files:
    for g in ngrams(txt, 6):
        grammars.setdefault(g, set()).add(fn)
    for s in runs(txt, 12):
        signatures.setdefault(s, set()).add(fn)

w = open(os.path.join(ROOT, "tools/wp-agent/out/b6-shingle.txt"), "w", encoding="utf-8")
ranked = sorted(grammars.items(), key=lambda x: (-len(x[1]), x[0]))
top = [x for x in ranked if len(x[1]) >= 2][:220]
w.write("== SHINGLE TOP (>=2 files) ==\n")
for g, where in top:
    w.write("[%d] %r -> %s\n" % (len(where), g, sorted(where)))
sigs = sorted(signatures.items(), key=lambda x: (-len(x[1]), x[0]))
w.write("\n== SIGNATURE RUNS (>=2 files) ==\n")
for s, where in sigs:
    if len(where) >= 2:
        w.write("[%d] %r -> %s\n" % (len(where), s, sorted(where)))
w.close()
print("grammars:", len([x for x in ranked if len(x[1]) >= 2]))
print("signatures:", len([x for x in sigs if len(x[1]) >= 2]))

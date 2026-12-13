# -*- coding: utf-8 -*-
"""شنگل مشترک نوبت ۶ — برابر یونیون نوبت‌های ۱ تا ۵"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shingle import extract, ngrams, runs

BASE = "/home/user/S.A.1/tools/wp-agent/out"
files = []
for d in ["b1", "b2", "b3", "b4", "b5", "b6"]:
    full = os.path.join(BASE, d)
    if not os.path.isdir(full):
        continue
    for fn in sorted(os.listdir(full)):
        if fn.endswith(".html"):
            prefix = d
            if d == "b2" and fn in ("gorgan.html", "tabas.html"):
                prefix = "b1"
            files.append((prefix + "/" + fn, extract(os.path.join(full, fn))))

grammars, signatures = {}, {}
for fn, txt in files:
    for g in ngrams(extract_plain := txt, 6):
        grammars.setdefault(g, set()).add(fn)
    for s in runs(extract_plain, 12):
        signatures.setdefault(s, set()).add(fn)

w = open(os.path.join(BASE, "b6-shingle.txt"), "w", encoding="utf-8")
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

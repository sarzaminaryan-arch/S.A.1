# -*- coding: utf-8 -*-
"""اصلاح خطای نحوی batch6_data*.py: رشته‌های بدون کلید داخل dict مدرن را با «\\n\\n» به مقدار قبلی ادغام کن."""
import re, sys

KEYS = ('"infra":', '"promises_txt":', '"problems_txt":', '"needs_txt":')

def fix_file(path):
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    out = []
    in_modern = False
    prev_idx = None  # index in out of the last key line
    fixed = 0
    for ln in lines:
        st = ln.strip()
        if st == '"modern": {':
            in_modern = True
            prev_idx = None
            out.append(ln)
            continue
        if in_modern and st in ("},", "}"):
            in_modern = False
            out.append(ln)
            continue
        if in_modern:
            if st.startswith(KEYS):
                out.append(ln)
                prev_idx = len(out) - 1
                continue
            # رشتهٔ بدون کلید (پاراگراف ادامه)؟
            mm = re.match(r'^(\s*)"(.*)",?$', ln)
            if mm and not st.startswith('"promises"') and not st.startswith('"problems"') and not st.startswith('"needs"') and not st.startswith('"problems_txt"'):
                content = mm.group(2)
                prev = out[prev_idx]
                # prev must end with '",'  (closing the value string)
                assert prev.endswith('",'), (path, prev[-40:])
                out[prev_idx] = prev[:-2] + "\\n\\n" + content + '",'
                fixed += 1
                continue
        out.append(ln)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return fixed

for p in sys.argv[1:]:
    n = fix_file(p)
    print(p, "merged:", n)

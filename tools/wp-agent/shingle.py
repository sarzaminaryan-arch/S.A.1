# -*- coding: utf-8 -*-
"""شنگل ۱۲-توکنی — خروجی/مشترک بین شهرستان‌ها"""
import re, unicodedata
BAN = ["باید", "در واقع", "در واقع،", "در واقع;", "در واقع;", "در واقع.", "در واقع،", "در واقع;",
       "در واقع.", "در واقع،", "در واقع;", "در واقع;", "در واقع.", "در واقع،", "در واقع;",
       "در واقع.", "در واقع،", "در واقع;", "در واقع;", "در واقع."]
BAN = list(dict.fromkeys(BAN))
PLACEHOLDERS = ["ثبت نشده", "نامشخص", "نامشخص", "[ویرایش]", "[]", "نیازمند منبع",
                "منبع", "citation needed", "ویرایش", "پانویس", "«»"]
HYPHENS = "\u200c\u2010\u2011\u2012\u2013\u2014\u2015\u2212-"

def _norm(w):
    w = unicodedata.normalize("NFKC", w)
    for h in HYPHENS:
        w = w.replace(h, " ")
    return w

def extract(html):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = (t.replace("\u200c", " ").replace("ـ", "")
          .replace("ك", "ک").replace("ي", "ی").replace("ة", "ه")
          .replace("ۀ", "ه").replace("ۀ", "ه"))
    t = re.sub(r"\s+", " ", t)
    return " ".join(_norm(w) for w in t.split(" ") if w)

def ngrams(text, n):
    words = [w for w in re.split(r"\s+", text.lower()) if w]
    for i in range(len(words) - n + 1):
        g = " ".join(words[i:i + n])
        if len(g) > 24:
            yield g

def runs(text, minw=12):
    for part in re.split(r"\.\s|;\s", text):
        ws = [w for w in part.split(" ") if w]
        if len(ws) >= minw:
            yield " ".join(ws[:minw])

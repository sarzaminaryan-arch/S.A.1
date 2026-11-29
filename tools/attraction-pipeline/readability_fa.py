#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
readability_fa.py — سنجش خوانایی فارسی مقاله (قدم ۵ از ۱۰ اقدام عملی).

با استفاده از Hazm جملات را جدا می‌کند و این شاخص‌ها را می‌سازد:
  - میانگین طول جمله (واژه)
  - میانگین طول واژه (نویسه)
  - درصد جمله‌های بلندتر از ۲۵ واژه (جملهٔ پُرپیچ)
  - امتیاز خوانایی تقریبی ۰–۱۰۰ (ساختهٔ همین پروژه؛ هرچه بالاتر، روان‌تر)

امتیاز خوانایی خالی از دخالت سلیقه نیست؛ «هشدار» است نه «قفل».

کاربرد:
  python3 readability_fa.py FILE.md       گزارش متنی
  python3 readability_fa.py --json FILE.md  خروجی JSON
"""
import json
import re
import sys

WORD_RE = re.compile(r'[\u0600-\u06FF\u200c]+|[A-Za-z][A-Za-z\-]*|[۰-۹0-9]+')
PERSIAN_WORD_RE = re.compile(r'[\u0600-\u06FF]')


def load_sent_tokenizer():
    try:
        from hazm import sent_tokenize
        return sent_tokenize
    except Exception:
        return None


def strip_markdown(text: str) -> str:
    text = re.sub(r'```.*?```', ' ', text, flags=re.S)
    text = re.sub(r'`[^`]*`', ' ', text)
    text = re.sub(r'!\[[^\]]*\]\([^)]*\)', ' ', text)
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'^#{1,6}\s*', '', text, flags=re.M)
    text = re.sub(r'[*_>]+', '', text)
    text = re.sub(r'\|', ' ', text)
    return text


def split_frontmatter(raw: str):
    lines = raw.splitlines(keepends=True)
    if lines and lines[0].strip() == '---':
        for i in range(1, len(lines)):
            if lines[i].strip() == '---':
                return ''.join(lines[:i + 1]), ''.join(lines[i + 1:])
    return '', raw


def analyze(path: str) -> dict:
    raw = open(path, encoding='utf-8').read()
    _, body = split_frontmatter(raw)
    text = strip_markdown(body)
    sent_tokenize = load_sent_tokenizer()
    if sent_tokenize:
        try:
            sentences = [s.strip() for s in sent_tokenize(text) if s.strip()]
        except Exception:
            sentences = [s for s in re.split(r'(?<=[\.!\?؟۔])\s+', text) if s.strip()]
    else:
        sentences = [s for s in re.split(r'(?<=[\.!\?؟۔])\s+', text) if s.strip()]
    total_words = 0
    total_chars = 0
    long_sentences = 0
    sent_lengths = []
    for s in sentences:
        words = WORD_RE.findall(s)
        if not words:
            continue
        total_words += len(words)
        total_chars += sum(len(w) for w in words if PERSIAN_WORD_RE.search(w))
        sent_lengths.append(len(words))
        if len(words) > 25:
            long_sentences += 1
    fa_words = len(WORD_RE.findall(text))
    if total_words == 0 or fa_words == 0:
        return {'sentences': 0, 'words': 0, 'avg_sentence_words': 0.0,
                'avg_word_chars': 0.0, 'long_sentence_ratio': 0.0, 'score': 0,
                'band': 'نامشخص', 'hazm': sent_tokenize is not None}
    avg_sent = total_words / max(len(sent_lengths), 1)
    fa_body_words = [w for w in WORD_RE.findall(text) if PERSIAN_WORD_RE.search(w)]
    avg_word = (sum(len(w) for w in fa_body_words) / len(fa_body_words)) if fa_body_words else 0.0
    long_ratio = long_sentences / max(len(sent_lengths), 1)
    # امتیاز خوانایی: ترکیب خطیِ طول جمله و طول واژه — کالیبرهٔ دستی روی پیکرهٔ فارسی سایت؛
    # هرچه بالاتر، روان‌تر. (فرمان تقریبی؛ هشدار است نه قفل)
    score = 100.0 - (1.6 * avg_sent) - (18.0 * max(0.0, avg_word - 4.0)) - (45.0 * long_ratio)
    score = int(max(0, min(100, round(score))))
    if score >= 60:
        band = 'روان'
    elif score >= 40:
        band = 'قابل‌قبول'
    elif score >= 25:
        band = 'سنگین؛ ساده‌سازی توصیه می‌شود'
    else:
        band = 'بسیار سنگین؛ بازنویسی لازم است'
    return {'sentences': len(sent_lengths), 'words': total_words,
            'avg_sentence_words': round(avg_sent, 2),
            'avg_word_chars': round(avg_word, 2),
            'long_sentence_ratio': round(long_ratio, 3),
            'score': score, 'band': band, 'hazm': sent_tokenize is not None}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    as_json = '--json' in argv
    files = [a for a in argv if a != '--json']
    if not files:
        print('usage: readability_fa.py [--json] FILE.md …', file=sys.stderr)
        return 2
    out = {}
    for f in files:
        out[f] = analyze(f)
        if not as_json:
            r = out[f]
            print(f'— {f}')
            print(f'   جملات: {r["sentences"]} · واژه‌ها: {r["words"]} · میانگین طول جمله: {r["avg_sentence_words"]} واژه · میانگین طول واژه: {r["avg_word_chars"]} نویسه')
            print(f'   جمله‌های بالای ۲۵ واژه: {int(r["long_sentence_ratio"]*100)}٪ · امتیاز خوانایی: {r["score"]} — {r["band"]} · Hazm: {"فعال" if r["hazm"] else "غیرفعال (تقریبی)"}')
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

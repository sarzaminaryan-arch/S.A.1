#!/usr/bin/env python3
"""Convert the owner's Markdown course files (content-md/*.md) into:

1. user-course-import.json / user-course-import.csv — importable by the
   EN-laxpartem app (ImportPanel: topic, level 1-8, english, persian).
2. A merge into src/lib/bundled-course.json — any md card missing from the
   bundled course is appended to its topic/level part (existing cards,
   including bundled-only ones, are kept).

Markdown format per file (one file = one topic):
    ## <n>
    سطح A1 — ۳۰ مورد
    <br>
    1.
    EN: <english>
    FA: <persian>
    سطح: A1
    واژگان اختیاری: word = معنی، word2 = معنی۲
    <br>
    ...

Level codes: A1=1 A2=2 B1=3 B2=4 C1=5 C2=6 slang=7 intimate=8.
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD_DIR = ROOT / "content-md"
BUNDLED = ROOT / "src" / "lib" / "bundled-course.json"

# file number -> topic id (order follows bundled-course.json topics)
FILE_TOPIC = {
    1: "greetings", 2: "help", 3: "opinions", 4: "routine", 5: "feelings",
    6: "family", 8: "shopping", 9: "restaurant", 10: "entertainment",
    11: "weather", 12: "transport", 13: "work", 14: "education",
    15: "technology", 16: "planning", 17: "environment",
}
LEVEL_VALUE = {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5, "C2": 6, "slang": 7, "intimate": 8}

CONTRACTIONS = {
    "it's": "it is", "don't": "do not", "can't": "cannot", "i'm": "i am",
    "you're": "you are", "we're": "we are", "they're": "they are", "i've": "i have",
    "we've": "we have", "i'll": "i will", "you'll": "you will", "we'll": "we will",
    "that's": "that is", "there's": "there is", "what's": "what is",
    "i'd": "i would", "you'd": "you would", "isn't": "is not", "aren't": "are not",
    "didn't": "did not", "doesn't": "does not", "won't": "will not",
    "haven't": "have not", "couldn't": "could not", "wouldn't": "would not",
    "shouldn't": "should not", "wasn't": "was not", "weren't": "were not",
}


def norm_en(text: str) -> str:
    t = text.lower().replace("’", "'").replace("‘", "'").strip()
    for src, dst in CONTRACTIONS.items():
        t = t.replace(src, dst)
    t = re.sub(r"\s+", " ", t)
    return t.rstrip(" .!?")


def parse_vocab(raw: str):
    vocab = []
    for part in raw.split("،"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        word, meaning = part.split("=", 1)
        vocab.append({"word": word.strip(), "meaning": meaning.strip()})
    return vocab


def parse_md(path: Path):
    text = path.read_text(encoding="utf-8")
    cards = []
    for block in re.split(r"\n<br>\n", text):
        en = re.search(r"^EN:\s*(.+)$", block, re.M)
        fa = re.search(r"^FA:\s*(.+)$", block, re.M)
        lv = re.search(r"^سطح:\s*(\S+)\s*$", block, re.M)
        if not (en and fa and lv):
            continue
        code = lv.group(1).strip()
        vocab_m = re.search(r"^واژگان اختیاری:\s*(.+)$", block, re.M)
        cards.append({
            "level_code": code,
            "level": LEVEL_VALUE[code],
            "english": en.group(1).strip(),
            "persian": fa.group(1).strip(),
            "vocab": parse_vocab(vocab_m.group(1)) if vocab_m else [],
        })
    return cards


def main() -> int:
    md_cards = []  # (topic, card) in file/level/position order
    for number, topic in FILE_TOPIC.items():
        path = MD_DIR / f"{number}.md"
        if not path.exists():
            print(f"MISSING {path}", file=sys.stderr)
            return 1
        for card in parse_md(path):
            md_cards.append((topic, card))

    # --- validation mirroring the app's import rules (panels.tsx / route.ts) ---
    problems = []
    groups = {}
    for topic, card in md_cards:
        groups.setdefault((topic, card["level"]), []).append(card)
        if not re.search(r"[A-Za-z]", card["english"]):
            problems.append(f"english w/o latin letters: {topic}-{card['level']} {card['english'][:40]}")
        if not re.search(r"[\u0600-\u06ff]", card["persian"]):
            problems.append(f"persian w/o arabic script: {topic}-{card['level']} {card['persian'][:40]}")
        if len(card["english"]) > 600:
            problems.append(f"english >600 chars: {topic}-{card['level']} ({len(card['english'])})")
        if len(card["persian"]) > 800:
            problems.append(f"persian >800 chars: {topic}-{card['level']} ({len(card['persian'])})")
    for (topic, level), items in sorted(groups.items()):
        unique = {c["english"].strip().lower() for c in items}
        if len(items) != 30 or len(unique) != 30:
            problems.append(f"group {topic}-{level}: {len(items)} rows, {len(unique)} unique (want 30/30)")
    if len(groups) != 128:
        problems.append(f"groups: {len(groups)} (want 128 = 16 topics x 8 levels)")
    for p in problems:
        print("PROBLEM:", p)

    rows = [
        {"topic": topic, "level": c["level"], "english": c["english"], "persian": c["persian"]}
        for topic, c in md_cards
    ]
    (ROOT / "user-course-import.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(ROOT / "user-course-import.csv", "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh, quoting=csv.QUOTE_ALL)
        writer.writerow(["topic", "level", "english", "persian"])
        for r in rows:
            writer.writerow([r["topic"], r["level"], r["english"], r["persian"]])
    print(f"import rows: {len(rows)} (json+csv written)")

    # --- merge missing md cards into bundled-course.json ---
    bundled = json.loads(BUNDLED.read_text(encoding="utf-8"))
    parts = {p["index"]: p for p in bundled["parts"]}
    existing = set()
    next_pos = {}
    for p in bundled["parts"]:
        for c in p["cards"]:
            existing.add((c["topic_id"], p["index"], norm_en(c["english"])))
            m = re.search(r"-(\d+)$", c["id"])
            if m:
                key = (c["topic_id"], p["index"])
                next_pos[key] = max(next_pos.get(key, 0), int(m.group(1)))
    appended = Counter()
    for topic, card in md_cards:
        key = (topic, card["level"], norm_en(card["english"]))
        if key in existing:
            continue
        existing.add(key)
        pos = next_pos.get((topic, card["level"]), 0) + 1
        next_pos[(topic, card["level"])] = pos
        parts[card["level"]]["cards"].append({
            "id": f"u-{topic}-{card['level']:02d}-{pos:02d}",
            "english": card["english"],
            "persian": card["persian"],
            "ipa": None,
            "topic_id": topic,
            "vocab": card["vocab"],
            "note": card["level_code"],
            "difficulty": None,
            "start_ms": None,
            "reviewed": True,
            "source": "lexiflash-user-content",
            "license": "User-provided",
        })
        appended[topic] += 1
    total = sum(len(p["cards"]) for p in bundled["parts"])
    if sum(appended.values()):
        bundled["content_version"] = int(bundled.get("content_version", 4)) + 1
        BUNDLED.write_text(json.dumps(bundled, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"bundled total after merge: {total}; appended from md: {dict(appended)}")
    print(f"problems: {len(problems)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

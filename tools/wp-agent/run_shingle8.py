"""Compare the new county texts with the actual archived ZIPs, not old drafts."""

import io
import re
from pathlib import Path
from zipfile import ZipFile

from shingle import extract, ngrams, runs

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def strip_h(html):
    return re.sub(
        r"<h([23])\b[^>]*>.*?</h\1>", " ", html, flags=re.DOTALL | re.IGNORECASE
    )


COUNTS = (16, 6, 12, 11, 19, 14, 14, 11, 14, 9, 9)


def corpus(batch=8):
    counts = COUNTS[: batch - 1]
    docs = {}
    for i, count in enumerate(counts, 1):
        with ZipFile(ROOT / "google_drive" / f"batch{i}-counties.zip") as archive:
            members = archive.namelist()
            if len(members) != count or len(set(members)) != count:
                raise ValueError(archive.filename)
            for member in members:
                with ZipFile(io.BytesIO(archive.read(member))) as z:
                    docs[f"b{i}/{Path(member).stem}"] = z.read("content.html").decode()
    if len(docs) != sum(counts):
        raise ValueError("incomplete comparison corpus")
    return docs


def check(current, batch=8):
    if len(current) != COUNTS[batch - 1]:
        raise ValueError(f"incomplete batch {batch}")
    prior = corpus(batch)
    lines = [f"archives b1–b{batch - 1}: {len(prior)}; b{batch}: {len(current)}"]
    total = 0
    for label, tokens in [("six", lambda s: ngrams(s, 6)), ("signatures", runs)]:
        index = {}
        for slug, html in {**prior, **current}.items():
            for g in tokens(extract(strip_h(html))):
                index.setdefault(g, set()).add(slug)
        hits = {
            g: owners
            for g, owners in index.items()
            if len(owners) > 1 and owners.intersection(current)
        }
        total += len(hits)
        lines.append(
            f"{label}: involving-b{batch}={len(hits)}, internal={sum(len(o.intersection(current)) > 1 for o in hits.values())}, cross={sum(bool(o.intersection(prior)) for o in hits.values())}"
        )
        lines.extend(f"{sorted(hits[g])}: {g}" for g in sorted(hits))
    report = "\n".join(lines) + "\n"
    print(report)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / f"out/b{batch}-shingle.txt").write_text(report, encoding="utf8")
    return total


if __name__ == "__main__":
    import sys

    batch = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    current = {}
    for path in (HERE / f"out/b{batch}").glob("*.zip"):
        with ZipFile(path) as z:
            current[path.stem] = z.read("content.html").decode()
    raise SystemExit(bool(check(current, batch)))

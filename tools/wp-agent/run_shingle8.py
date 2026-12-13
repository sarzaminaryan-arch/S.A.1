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


def corpus():
    docs = {}
    for i, count in enumerate([16, 6, 12, 11, 19, 14, 14], 1):
        with ZipFile(ROOT / "google_drive" / f"batch{i}-counties.zip") as archive:
            members = archive.namelist()
            if len(set(members)) != count:
                raise ValueError(archive.filename)
            for member in members:
                with ZipFile(io.BytesIO(archive.read(member))) as z:
                    docs[f"b{i}/{Path(member).stem}"] = z.read("content.html").decode()
    if len(docs) != 92:
        raise ValueError("incomplete comparison corpus")
    return docs


def check(current):
    if len(current) != 11:
        raise ValueError("expected all eleven counties")
    prior = corpus()
    lines = [f"archives b1–b7: {len(prior)}; b8: {len(current)}"]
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
            f"{label}: involving-b8={len(hits)}, internal={sum(len(o.intersection(current)) > 1 for o in hits.values())}, cross={sum(bool(o.intersection(prior)) for o in hits.values())}"
        )
        lines.extend(f"{sorted(hits[g])}: {g}" for g in sorted(hits))
    report = "\n".join(lines) + "\n"
    print(report)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out/b8-shingle.txt").write_text(report, encoding="utf8")
    return total


if __name__ == "__main__":
    current = {}
    for path in (HERE / "out/b8").glob("*.zip"):
        with ZipFile(path) as z:
            current[path.stem] = z.read("content.html").decode()
    raise SystemExit(bool(check(current)))

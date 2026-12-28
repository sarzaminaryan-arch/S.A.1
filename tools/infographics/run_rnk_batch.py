#!/usr/bin/env python3
"""
Batch renderer + ZIP packer for animated Ranking Infographics (DEBT-22, RNK-001..100).
Renders 10 articles per batch (or slice via --start / --end), copies final cover PNG,
runs 2 workers concurrently on the 2-vCPU sandbox, and builds a clean Drive-ready ZIP.

Usage:
  python3 tools/infographics/run_rnk_batch.py --batch=1
"""
import argparse
import concurrent.futures
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import time
import zipfile

ROOT = pathlib.Path.cwd()
INFO_DIR = ROOT / "tools" / "infographics"
DATA_FILES = [
    "pilot-data.json",
    "batch2-data.json",
    "batch3-data.json",
    "batch4-data.json",
    "batch5-data.json",
    "batch6-data.json",
    "batch7-data.json",
]
PACKS_DIR = ROOT / "deliverables" / "rnk-anim-packs"
ZIPS_DIR = ROOT / "deliverables" / "rnk-anim-zips"


def load_sorted_catalog():
    rows = []
    for fn in DATA_FILES:
        d = json.loads((INFO_DIR / fn).read_text(encoding="utf-8"))
        for a in d.get("articles", []):
            rows.append((a["id"], fn, a.get("title", ""), a.get("theme", "dark")))
    rows.sort(key=lambda r: r[0])
    return rows


def render_one(entry):
    rid, fn, title, theme = entry
    out_dir = PACKS_DIR / rid
    out_dir.mkdir(parents=True, exist_ok=True)
    mp4 = out_dir / f"{rid}-reels-shorts-1080x1920.mp4"
    cover = out_dir / f"{rid}-cover-1080x1920.png"
    tmp_dir = pathlib.Path(f"/tmp/sa-rnk-b-{rid.lower()}")
    cmd = [
        "node",
        str(INFO_DIR / "render_ranking_anim.mjs"),
        f"--data=tools/infographics/{fn}",
        f"--id={rid}",
        f"--out={mp4}",
        f"--tmp={tmp_dir}",
        "--item-pause=1.25",
        "--section-pause=1.75",
    ]
    t0 = time.time()
    res = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"{rid} failed:\n{res.stderr}\n{res.stdout}")
    kf_final = tmp_dir / "kf-04-final.png"
    if kf_final.exists():
        shutil.copy2(kf_final, cover)
    elapsed = time.time() - t0
    sz = mp4.stat().st_size
    last_line = [ln for ln in res.stdout.splitlines() if ln.startswith("DONE:") or ln.startswith("AUDIO:")]
    return rid, title, theme, sz, elapsed, " | ".join(last_line)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=int, required=True, help="1-based batch index (10 items each; batch 10 has 9)")
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()

    catalog = load_sorted_catalog()
    i0 = (args.batch - 1) * 10
    chunk = catalog[i0 : i0 + 10]
    if not chunk:
        sys.exit(f"Empty batch {args.batch} (catalog has {len(catalog)} articles)")

    PACKS_DIR.mkdir(parents=True, exist_ok=True)
    ZIPS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"=== RNK Anim Batch {args.batch}: {chunk[0][0]}..{chunk[-1][0]} ({len(chunk)} articles) ===")
    t_all = time.time()
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(render_one, e) for e in chunk]
        for fut in concurrent.futures.as_completed(futs):
            r = fut.result()
            results.append(r)
            print(f"  OK {r[0]} ({r[2]}) | {r[3]:,} B | {r[4]:.1f}s | {r[5]}", flush=True)

    results.sort(key=lambda x: x[0])
    zip_name = f"RNK-Anim-Batch{args.batch:02d}-{chunk[0][0]}-{chunk[-1][0]}.zip"
    zip_path = ZIPS_DIR / zip_name
    with zipfile.ZipFile(zip_path, "w") as zf:
        for rid, _, _, _, _, _ in results:
            folder = PACKS_DIR / rid
            for p in sorted(folder.iterdir()):
                if p.is_file():
                    ctype = zipfile.ZIP_STORED if p.suffix == ".mp4" else zipfile.ZIP_DEFLATED
                    zf.write(p, arcname=f"{rid}/{p.name}", compress_type=ctype)
    sha = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    print(f"ZIP: {zip_path} | {zip_path.stat().st_size:,} B | SHA-256: {sha} | TOTAL: {time.time() - t_all:.1f}s")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Rebuild RNK article packages with new featured images.

Takes the ORIGINAL Drive batch ZIPs (outer ZIP of inner RNK-XXX.zip packages:
article.json + content.html + cover.webp + serp_thumb.webp + filter reports),
swaps in the newly rendered featured cover, keeps the ORIGINAL cover as
the in-article image, and emits outer ZIPs the GP article-ZIP importer
accepts (live tool caps uploads at 20, so deliver in <=20 batches).

On import the new cover becomes the featured image. The old infographic
rides the package's serp slot: content.html's infographic figure is pointed
at {{SERP_THUMB_URL}} (the theme strips the sa-serp-figure on render but
keeps sa-infographic-figure), so the body shows the old image — different
from the featured image, no duplication. The new covers are rendered with
a horizontal safe zone (see render_rnk_featured.mjs) so archive-card
center-crops never cut text.

Usage:
  python3 tools/infographics/build_rnk_packages.py --from 1 --to 30 \
      --covers deliverables/rnk-featured-samples,deliverables/rnk-featured-030 \
      --out deliverables/RNK-001-to-030-Featured-Updated.zip \
      --covers-out deliverables/RNK-Featured-Covers-001-030.zip
Requires Sharp for the serp thumbs (default /tmp/sh/node_modules/sharp).
"""
import argparse
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
SERP_JS = r"""
const sharp = require(process.env.SHARP_PATH || '/tmp/sh/node_modules/sharp');
const [cover, out] = process.argv.slice(1);
sharp(cover).resize(600, 450, { fit: 'cover', position: 'centre' })
  .webp({ quality: 90 }).toFile(out)
  .then(() => console.log('ok')).catch((e) => { console.error(e); process.exit(1); });
"""
ALLOWED = {"article.json", "content.html", "cover.webp", "serp_thumb.webp",
           "filter-report.json", "filter-report.md"}
ORDER = ["article.json", "content.html", "cover.webp", "serp_thumb.webp",
         "filter-report.json", "filter-report.md"]


def org_guess(title, url):
    t = title or ""
    if "sarzaminaryan.ir" in url:
        return "سرزمین آریان"
    if "تابناک" in t:
        return "تابناک"
    if "همشهری" in t:
        return "همشهری آنلاین"
    m = re.match(r"^https?://([^/\s]+)", url or "")
    return m.group(1) if m else "سرزمین آریان"


def normalize_article(raw):
    """
    Bring article.json into the dialect the GP importer validates
    (sa_gp_article_meta): sources rows must be {title, org, url[, date,
    accessed_on]} with string values and absolute URLs; faq rows must be
    {q, a}. The RNK-021..030 originals use an older dialect
    ({label, url} with site-relative URLs; {question, answer}) which the
    importer rejects with 'ساختار منبع نادرست است.' / 'پرسش یا پاسخ ناقص است.'
    Idempotent for already-valid packages (RNK-001..020).
    """
    data = json.loads(raw)
    srcs = data.get("sources")
    if isinstance(srcs, list):
        fixed = []
        for row in srcs:
            if not isinstance(row, dict):
                fixed.append(row)
                continue
            url = str(row.get("url") or "")
            if url.startswith("/"):
                url = "https://sarzaminaryan.ir" + url
            title = str(row.get("title") or row.get("label") or "")
            org = str(row.get("org") or "") or org_guess(title, url)
            new = {"title": title, "org": org, "url": url}
            for k in ("date", "accessed_on"):
                if isinstance(row.get(k), str):
                    new[k] = row[k]
            fixed.append(new)
        data["sources"] = fixed
    faq = data.get("faq")
    if isinstance(faq, list):
        fixed = []
        for row in faq:
            if isinstance(row, dict):
                fixed.append({
                    "q": str(row.get("q") or row.get("question") or ""),
                    "a": str(row.get("a") or row.get("answer") or ""),
                })
            else:
                fixed.append(row)
        data["faq"] = fixed
    return json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8")


def load_originals(patterns):
    inners = {}
    for pat in patterns:
        for zp in sorted(ROOT.glob(pat)):
            with zipfile.ZipFile(zp) as z:
                for name in z.namelist():
                    if not name.endswith(".zip"):
                        continue
                    rid = name[:-4]
                    if rid in inners:
                        continue
                    data = z.read(name)
                    with zipfile.ZipFile(io.BytesIO(data)) as iz:
                        inners[rid] = {n: iz.read(n) for n in iz.namelist()}
    return inners


def find_cover(dirs, rid):
    for d in dirs:
        p = ROOT / d / f"{rid}-cover.webp"
        if p.is_file():
            return p
    return None


def make_serp(cover_path, tmpdir):
    out = pathlib.Path(tmpdir) / (cover_path.stem + "-serp.webp")
    subprocess.run(["node", "-e", SERP_JS, str(cover_path), str(out)],
                   check=True, capture_output=True, text=True)
    return out.read_bytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="frm", type=int, required=True)
    ap.add_argument("--to", type=int, required=True)
    ap.add_argument("--covers", required=True, help="comma-separated cover dirs (searched in order)")
    ap.add_argument("--orig", nargs="*", default=["google_drive/RNK-Batch*.zip"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--covers-out", default="")
    args = ap.parse_args()

    cover_dirs = [d.strip() for d in args.covers.split(",") if d.strip()]
    originals = load_originals(args.orig)
    ids = [f"RNK-{i:03d}" for i in range(args.frm, args.to + 1)]

    missing = [r for r in ids if r not in originals or find_cover(cover_dirs, r) is None]
    if missing:
        print("MISSING originals/covers:", missing)
        return 1

    inner_blobs = {}
    with tempfile.TemporaryDirectory() as td:
        for rid in ids:
            orig = originals[rid]
            if set(orig) - ALLOWED:
                print(f"{rid}: unexpected files {sorted(set(orig) - ALLOWED)}")
                return 1
            cover_path = find_cover(cover_dirs, rid)
            files = dict(orig)
            files["article.json"] = normalize_article(orig["article.json"])
            files["cover.webp"] = cover_path.read_bytes()
            # Body image = the ORIGINAL cover, riding the serp slot (see
            # module docstring): infographic figure -> {{SERP_THUMB_URL}}.
            files["serp_thumb.webp"] = orig["cover.webp"]
            html = orig["content.html"].replace(
                b"{{INFOGRAPHIC_URL}}", b"{{SERP_THUMB_URL}}")
            # Batch04+ originals carry the misspelled {{INFOGRAFIC_URL}} token
            # and a single sa-infographic figure (no serp figure). Normalize
            # to the approved package shape (001-020): swap the typo token,
            # upgrade figure classes, and insert the (theme-stripped) serp
            # figure so the body infographic rides {{SERP_THUMB_URL}} twice.
            if b"{{INFOGRAFIC_URL}}" in html:
                html = html.replace(b"{{INFOGRAFIC_URL}}", b"{{SERP_THUMB_URL}}")
                art = json.loads(orig["article.json"].decode("utf-8", "replace"))
                alt = (art.get("serp_thumb_alt") or art.get("featured_image_alt") or "").replace('"', "&quot;")
                serp_fig = (f'<figure class="sa-serp-figure"><img src="{{{{SERP_THUMB_URL}}}}" alt="{alt}" '
                            'width="600" height="450" loading="eager" decoding="async" /></figure> ').encode("utf-8")
                html = html.replace(b'<figure class="sa-infographic">', serp_fig + b'<figure class="sa-infographic">', 1)
            html = html.replace(b'class="sa-serp-thumb"', b'class="sa-serp-figure"')
            html = html.replace(b'class="sa-infographic"', b'class="sa-infographic-figure"')
            files["content.html"] = html
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
                for name in ORDER:
                    if name in files:
                        z.writestr(name, files[name])
            inner_blobs[rid] = buf.getvalue()

    out_path = ROOT / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        for rid in ids:
            z.writestr(f"{rid}.zip", inner_blobs[rid])
    print(f"wrote {out_path} ({out_path.stat().st_size} bytes, {len(ids)} packages)")

    if args.covers_out:
        covers_path = ROOT / args.covers_out
        with zipfile.ZipFile(covers_path, "w", zipfile.ZIP_DEFLATED) as z:
            for rid in ids:
                z.write(find_cover(cover_dirs, rid), f"{rid}-cover.webp")
        print(f"wrote {covers_path} ({covers_path.stat().st_size} bytes)")

    # ---- validate the built outer ZIP the way the importer reads it ----
    orig_cover_bytes = {rid: originals[rid]["cover.webp"] for rid in ids}
    subprocess.run(["node", "-e", r"""
const sharp = require(process.env.SHARP_PATH || '/tmp/sh/node_modules/sharp');
const AdmZip = null;
"""], capture_output=True)  # placeholder no-op; real validation below in python
    ok = True
    with zipfile.ZipFile(out_path) as z:
        names = z.namelist()
        assert names == [f"{r}.zip" for r in ids], names[:3]
        for rid in ids:
            with zipfile.ZipFile(io.BytesIO(z.read(f"{rid}.zip"))) as iz:
                fnames = iz.namelist()
                if set(fnames) != ALLOWED:
                    print(rid, "BAD files", fnames); ok = False; continue
                meta = json.loads(iz.read("article.json"))
                if meta.get("id") != rid:
                    print(rid, "BAD id", meta.get("id")); ok = False
                if meta.get("filter", {}).get("passed") is not True:
                    print(rid, "filter not passed"); ok = False
                # simulate importer validation (sa_gp_article_meta)
                src_allowed = {"title", "org", "url", "date", "accessed_on"}
                for row in meta.get("sources") or []:
                    if (not isinstance(row, dict) or set(row) - src_allowed
                            or not all(isinstance(v, str) for v in row.values())
                            or not re.match(r"^https?://[^/\s]+", row.get("url") or "")):
                        print(rid, "BAD source row", row); ok = False
                for row in meta.get("faq") or []:
                    if not (isinstance(row, dict) and str(row.get("q") or "").strip()
                            and str(row.get("a") or "").strip()):
                        print(rid, "BAD faq row", row); ok = False
                seo_allowed = {"title", "description", "keyword", "og_title",
                               "og_description", "canonical", "noindex",
                               "alt", "serp_alt", "schema_type"}
                bad_seo = set(meta.get("seo") or {}) - seo_allowed
                if bad_seo:
                    print(rid, "BAD seo keys", bad_seo); ok = False
                html = iz.read("content.html").decode("utf-8", "replace")
                # After the swap: no {{INFOGRAPHIC_URL}}; {{SERP_THUMB_URL}}
                # appears twice (infographic figure + stripped serp figure).
                if html.count("{{INFOGRAPHIC_URL}}") != 0 or html.count("{{INFOGRAFIC_URL}}") != 0 or html.count("{{SERP_THUMB_URL}}") != 2:
                    print(rid, "placeholder counts INFO/TYPO/SERP",
                          html.count("{{INFOGRAPHIC_URL}}"), html.count("{{INFOGRAFIC_URL}}"), html.count("{{SERP_THUMB_URL}}")); ok = False
                if iz.read("serp_thumb.webp") != orig_cover_bytes[rid]:
                    print(rid, "serp_thumb is not the original cover"); ok = False
                pathlib.Path(f"/tmp/validate-{rid}-cover.webp").write_bytes(iz.read("cover.webp"))
                pathlib.Path(f"/tmp/validate-{rid}-serp.webp").write_bytes(iz.read("serp_thumb.webp"))
    # dimension check via sharp
    js = r"""
const sharp = require(process.env.SHARP_PATH || '/tmp/sh/node_modules/sharp');
(async () => {
  const ids = process.argv.slice(1);
  for (const id of ids) {
    const c = await sharp(`/tmp/validate-${id}-cover.webp`).metadata();
    const s = await sharp(`/tmp/validate-${id}-serp.webp`).metadata();
    if (c.width !== 1200 || c.height !== 675 || c.format !== 'webp') { console.log(id, 'BAD cover', c.width, c.height, c.format); process.exitCode = 1; }
    if (s.width !== 1200 || s.height !== 675 || s.format !== 'webp') { console.log(id, 'BAD serp(original cover)', s.width, s.height, s.format); process.exitCode = 1; }
  }
  console.log('dims OK for', ids.length, 'packages');
})();
"""
    r = subprocess.run(["node", "-e", js, *ids], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode != 0:
        ok = False
    print("VALIDATION", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

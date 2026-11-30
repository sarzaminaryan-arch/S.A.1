#!/usr/bin/env python3
"""واردکردن تصاویر «مجاز» مکان‌ها از راه پل ایجنت (قالب ۲.۲۲.۹۸+).

چرا این ابزار وجود دارد
-----------------------
دستور مالک: تصویر مکان‌های جذابی که در صفحه‌های شهرستان تعریف می‌کنیم باید
«کاملاً قانونی، با نام‌بردن از عکاس» در سایت بیاید. سندباکس ایجنت به
دامنه‌های تصویری (upload.wikimedia.org) دسترسی ندارد، ولی رانر گیت‌هاب دارد؛
پس فایل به‌صورت base64 از این‌جا فرستاده نمی‌شود — سایت خودش فایل را
می‌گیرد و مجوز را پیش از ذخیره بررسی می‌کند.

قرارداد فایل دسته (`tools/photos/<batch>.json`)
------------------------------------------------
    {
      "note": "چرا این عکس‌ها",
      "photos": [
        {
          "city_id": 71,
          "place": "آیینه‌خانه مفخم",
          "kind": "heritage",            # heritage | fun | nature | modern
          "url": "https://upload.wikimedia.org/…/640px-….jpg",
          "author": "حسین معمری",         # نام عکاس — اجباری
          "license": "cc-by-4",          # cc0 | pd | cc-by-4 | cc-by-sa-4 …
          "license_url": "https://creativecommons.org/licenses/by/4.0/",
          "source_page": "https://commons.wikimedia.org/wiki/File:…",
          "alt": "…",
          "note": "یک پاراگراف راهنما برای کادر «مکان در یک نگاه»",
          "points": "نکتهٔ اول|نکتهٔ دوم|نکتهٔ سوم",
          "highlight": "یک خط هایلایت برای نوار سه‌کادره",
          "tag": "تفریحی"
        }
      ]
    }

پروندهٔ ارسالی مالک (قالب ۲.۲۲.۱۱۵+)
-------------------------------------
همهٔ عکس‌ها از ویکی‌مدیا نمی‌آیند: مالک خودش هم پرونده می‌فرستد (مثلاً نمای
هوایی معبد آناهیتای بیشاپور). آن پرونده‌ها میزبان و مجوز کریتیوکامنز ندارند،
پس به‌جای `url` کلید `file` (مسیر داخل مخزن) می‌گیرند و به‌صورت base64 به
`POST /wp-json/sa-agent/v1/photos/upload` می‌روند؛ کد مجوزشان `sa-archive`
(«بایگانی سرزمین آریان — ارسالی مالک») است و نام پدیدآور همچنان اجباری است.

    {
      "city_id": 325,
      "place": "معبد آناهیتای بیشاپور (نمای هوایی)",
      "overlay": "نمای هوایی معبد آناهیتا",
      "kind": "heritage",
      "file": "tools/photos/files/kazerun-anahita-aerial.webp",
      "author": "سرزمین آریان",
      "license": "sa-archive",
      "lead": true,          # نمای اول کادر «مکان در یک نگاه»
      "order": 1             # ترتیب دستی در اسلایدر
    }

هر عکس پیش از ارسال در همین‌جا هم سنجیده می‌شود: مجوز باید در فهرست مجاز
باشد، نام عکاس خالی نباشد، و برای عکس دارای `url` نشانی https و از دامنهٔ
مجاز باشد؛ برای پروندهٔ مالک، خودِ فایل باید داخل مخزن، در سقف ۳ مگابایت و
با بایت‌های هم‌خوانِ jpeg/webp/png باشد. آن‌گاه سایت همان قواعد را دوباره
اعمال می‌کند (دفاع در دو لایه).

قالب ۲.۲۲.۱۱۶ — WebP چهار‌به‌سه زیر ۱۰۰ کیلوبایت
------------------------------------------------
هر عکس شهرستان روی سایت باید ۴:۳ و کم‌حجم باشد. پیش از ارسال، همان کار در
همین ابزار انجام می‌شود تا پهنای باند رانر و سرور تلف نشود و نتیجه از پیش
قابل بازبینی باشد:

* پروندهٔ مالک (`file`) با Pillow خوانده، به کادر ۴:۳ برش مرکزی می‌خورد، با
  Lanczos به ۸۰۰×۶۰۰ می‌رسد و با `libwebp` و `method=6` در نردبان کیفیت
  ۸۴→۶۰ تا رسیدن به ≤ ۹۹٬۰۰۰ بایت ذخیره می‌شود (بدون بزرگ‌نمایی منابع کوچک).
  اگر Pillow نصب نباشد یا WebP پشتیبانی نشود، فایل دست‌نخورده می‌رود و سایت
  همان تبدیل را انجام می‌دهد.
* عکس ویکی‌مدیا (`url`) با نشانی بندانگشتی ۸۰۰px خواسته می‌شود (نسبت ۴:۳
  همان‌جا حفظ می‌شود) و سایت هم هنگام ذخیره دوباره به WebP زیر ۱۰۰ کیلوبایت
  تبدیلش می‌کند.

سقف ۹۹٬۰۰۰ بایت عمداً کمی زیر ۱۰۰ کیلوبایت (۱۰۲٬۴۰۰ بایت) است تا هدر WebP و
تفاوت گردکردن، هیچ‌گاه از بودجهٔ مالک رد نشود.
"""
from __future__ import annotations

import base64
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ALLOWED_LICENSES = {
    "cc0", "pd",
    "cc-by-4", "cc-by-3", "cc-by-2",
    "cc-by-sa-4", "cc-by-sa-3", "cc-by-sa-2",
}
ALLOWED_HOSTS = {"upload.wikimedia.org", "thumb.wikimedia.org"}
RESULT_DIR = ROOT / "tools" / "photos" / "results"

# v2.22.115 — پروندهٔ ارسالی مالک: میزبان ویکی‌مدیا ندارد، پس کد مجوز داخلی
# `sa-archive` می‌گیرد (در قالب هم مجاز است) و بایت‌هایش باید با نوع اعلام‌شده بخواند.
OWNER_LICENSES = ALLOWED_LICENSES | {"sa-archive"}
OWNER_FILE_DIR = ROOT / "tools" / "photos" / "files"
MAX_BYTES = 3 * 1024 * 1024  # همان سقف مسیر واردات کامانز
MIME_BY_MAGIC = (
    (b"\xff\xd8\xff", "image/jpeg"),
    (b"\x89PNG", "image/png"),
)

# v2.22.116 — همان بودجهٔ قالب: قاب ۴:۳، ۸۰۰×۶۰۰، و سقف ۹۹٬۰۰۰ بایت.
MAX_WEBP_BYTES = 99_000
TARGET_W, TARGET_H = 800, 600
WEBP_QUALITIES = (84, 78, 72, 66, 60)
COMMONS_THUMB_WIDTH = 800


def normalise_license(code: str) -> str:
    """ویکی‌مدیا مجوز را با نسخه می‌دهد (`cc-by-sa-3.0`); یک شکل کافی است."""
    code = code.strip().lower()
    return code[:-2] if code.endswith(".0") else code


def host(url: str) -> str:
    rest = url.split("://", 1)[-1]
    return rest.split("/", 1)[0].lower()


def sniff_mime(data: bytes) -> str:
    """نوع واقعی فایل از بایت‌های اول — نه از پسوند نام فایل."""
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    for magic, mime in MIME_BY_MAGIC:
        if data.startswith(magic):
            return mime
    return ""


def crop_box(src_w: int, src_h: int, target_w: int = TARGET_W, target_h: int = TARGET_H) -> tuple[int, int, int, int]:
    """کادر برش ۴:۳ — همان محاسبهٔ `sa_photo_crop_box` در قالب.

    تصویر افقی از وسط بریده می‌شود و تصویر عمودی از ۴۰٪ بالا، تا سرِ بناها و
    افق در کادر بماند. منابع کوچک‌تر هرگز بزرگ‌نمایی نمی‌شوند.
    """
    src_w, src_h = max(1, int(src_w)), max(1, int(src_h))
    want, have = target_w / target_h, src_w / src_h
    if have > want:
        crop_h = src_h
        crop_w = min(src_w, max(1, round(src_h * want)))
        src_x, src_y = max(0, (src_w - crop_w) // 2), 0
    else:
        crop_w = src_w
        crop_h = min(src_h, max(1, round(src_w / want)))
        src_x, src_y = 0, max(0, int((src_h - crop_h) * 0.40))
    scale = min(1.0, target_w / crop_w, target_h / crop_h)
    return (src_x, src_y, max(1, round(crop_w * scale)), max(1, round(crop_h * scale)))


def optimize_to_webp(data: bytes, max_bytes: int = MAX_WEBP_BYTES) -> bytes:
    """JPEG/PNG/WebP → WebP چهار‌به‌سه زیر سقف بایت.

    اگر Pillow یا پشتیبانی WebP در دسترس نباشد، همان بایت‌های ورودی برمی‌گردد؛
    سایت هنگام ذخیره همان تبدیل را انجام می‌دهد، پس نبودِ Pillow هیچ‌گاه
    جلوی واردات را نمی‌گیرد.
    """
    try:
        from io import BytesIO

        from PIL import Image, ImageOps
    except ImportError:
        return data
    try:
        with Image.open(BytesIO(data)) as img:
            img = ImageOps.exif_transpose(img)
            has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
            img = img.convert("RGBA" if has_alpha else "RGB")
            src_w, src_h = img.size
            want, have = TARGET_W / TARGET_H, src_w / src_h
            if abs(have - want) > 0.02:
                if have > want:
                    crop_w = min(src_w, max(1, round(src_h * want)))
                    box = (max(0, (src_w - crop_w) // 2), 0,
                           max(0, (src_w - crop_w) // 2) + crop_w, src_h)
                else:
                    crop_h = min(src_h, max(1, round(src_w / want)))
                    top = max(0, int((src_h - crop_h) * 0.40))
                    box = (0, top, src_w, top + crop_h)
                img = img.crop(box)
            scale = min(1.0, TARGET_W / img.width, TARGET_H / img.height)
            if scale < 1.0:
                img = img.resize(
                    (max(1, round(img.width * scale)), max(1, round(img.height * scale))),
                    Image.Resampling.LANCZOS,
                )
            best = b""
            for quality in WEBP_QUALITIES:
                buf = BytesIO()
                img.save(buf, format="WEBP", quality=quality, method=6)
                best = buf.getvalue()
                if len(best) <= max_bytes:
                    break
            if not best:
                return data
            # اگر حتی کم‌ترین کیفیت هم از بودجه رد شد، یک پله کوچک‌تر می‌کنیم.
            if len(best) > max_bytes:
                smaller = img.resize(
                    (max(1, round(img.width * 0.85)), max(1, round(img.height * 0.85))),
                    Image.Resampling.LANCZOS,
                )
                buf = BytesIO()
                smaller.save(buf, format="WEBP", quality=WEBP_QUALITIES[-1], method=6)
                if len(buf.getvalue()) < len(best):
                    best = buf.getvalue()
            return best
    except Exception:  # noqa: BLE001 — هر خطای تصویری: فایل دست‌نخورده می‌رود.
        return data


POST_TIMEOUT_SECONDS = 300


def write_report(name: str, report: dict) -> None:
    """گزارش دسته را بنویس، حتی اگر کار در میانه مرده باشد.

    پیش از این، گزارش فقط در پایان نوشته می‌شد؛ کار ۱۳۳ وسط یک تایم‌اوت مرد و
    هیچ فایلی نگذاشت که بگوید کدام عکس‌ها رسیده‌اند.
    """
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    (RESULT_DIR / f"{name}.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )


def optimized_owner_bytes(photo: dict, data: bytes) -> bytes:
    """بایت‌های آمادهٔ ارسال برای پروندهٔ مالک، همراه با WebP کردن پیش از آپلود."""
    if photo.get("preoptimize") is False:
        return data
    return optimize_to_webp(data)


def _latest_source_record(attachment_id: int, city_id: int, place: str) -> tuple[dict, str]:
    """Latest tracked manifest entry for an existing attachment, needed for exact recovery."""
    matches: list[tuple[str, dict, str]] = []
    for receipt_path in sorted(RESULT_DIR.glob("*.json"), reverse=True):
        try:
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        batch_name = str(receipt.get("batch") or receipt_path.stem)
        if receipt.get("failed") or receipt.get("refused"):
            continue
        if not any(int(row.get("id") or 0) == attachment_id and row.get("place") == place
                   for row in receipt.get("imported", []) + receipt.get("reused", [])):
            continue
        manifest_path = ROOT / "tools" / "photos" / f"{batch_name}.json"
        if not manifest_path.is_file():
            continue
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        for source in manifest.get("photos", []):
            if (int(source.get("city_id") or 0) == city_id
                    and str(source.get("place") or "") == place):
                matches.append((receipt_path.name, source, batch_name))
    if not matches:
        raise ValueError(f"no tracked source manifest for attachment {attachment_id} / {place!r}")
    _, source_record, batch_name = max(matches, key=lambda item: item[0])
    return dict(source_record), batch_name


def _download_existing_media(url: str, site_url: str) -> bytes:
    """Fetch only an attachment on this WordPress origin, with a strict small-file cap."""
    import urllib.request

    requested, origin = urllib.parse.urlsplit(url), urllib.parse.urlsplit(site_url)
    if (requested.scheme != "https" or not requested.hostname
            or requested.hostname.lower() != (origin.hostname or "").lower()
            or requested.port != origin.port or requested.username or requested.password):
        raise ValueError("existing attachment URL is not HTTPS on the configured site origin")
    req = urllib.request.Request(url, headers={"User-Agent": "sa-photo-replacement-backup/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        final = urllib.parse.urlsplit(response.geturl())
        if (final.scheme != "https" or (final.hostname or "").lower() != (origin.hostname or "").lower()
                or final.port != origin.port):
            raise ValueError("existing attachment redirected outside the configured site origin")
        data = response.read(MAX_BYTES + 1)
    if len(data) < 2_000 or len(data) > MAX_BYTES or not sniff_mime(data):
        raise ValueError(f"existing attachment is not a supported image under {MAX_BYTES} bytes")
    return data


def snapshot_owner_replacements(
    batch: dict,
    client,
    site_url: str,
    backup_dir: Path | None = None,
    download=_download_existing_media,
) -> dict[int, dict]:
    """Verify live post/media identity and save old bytes + source metadata before in-place swaps.

    This path is opt-in (`snapshot_existing_owner_attachments`) and fail-closed. It is for
    replacing the file of an existing gallery attachment by the same city/place key, so the
    post's featured-media ID remains stable. The runner uploads `backup/agent/` as a private
    short-retention artifact after the job; a partial batch is restored before returning.
    """
    photos = [photo for photo in batch.get("photos", []) if str(photo.get("file") or "").strip()]
    if not batch.get("snapshot_existing_owner_attachments"):
        return {}
    if not photos:
        raise ValueError("replacement snapshot requested but the batch has no owner files")
    for photo in photos:
        for key in ("expected_attachment_id", "attraction_id", "attraction_slug", "expected_featured_id"):
            if not photo.get(key):
                raise ValueError(f"replacement preflight is missing {key} for {photo.get('place')!r}")
        if int(photo["expected_attachment_id"]) != int(photo["expected_featured_id"]):
            raise ValueError(f"featured-media and attachment IDs differ for {photo.get('place')!r}")

    # Re-read each exact attraction immediately before writing; stale or replaced targets stop the batch.
    for photo in photos:
        query = urllib.parse.urlencode({"type": "attraction", "slug": photo["attraction_slug"], "per_page": 1})
        found = client.get(f"/posts?{query}").get("items", [])
        if len(found) != 1:
            raise ValueError(f"expected exactly one live post for {photo['attraction_slug']!r}")
        current = found[0]
        if (int(current.get("id") or 0) != int(photo["attraction_id"])
                or current.get("status") != "publish"
                or int(current.get("featured_media") or 0) != int(photo["expected_featured_id"])):
            raise ValueError(f"live post/featured attachment changed for {photo['attraction_slug']!r}")

    city_rows: dict[int, list[dict]] = {}
    for photo in photos:
        city_id = int(photo["city_id"])
        if city_id not in city_rows:
            query = urllib.parse.urlencode({"city_id": city_id, "per_page": 500})
            city_rows[city_id] = client.get(f"/photos?{query}").get("photos", [])

    directory = backup_dir or (ROOT / "backup" / "agent" / "photos" / Path(str(batch.get("batch_name") or "owner-replacement")).stem)
    directory.mkdir(parents=True, exist_ok=True)
    backups: dict[int, dict] = {}
    index: list[dict] = []
    for photo in photos:
        attachment_id = int(photo["expected_attachment_id"])
        matches = [row for row in city_rows[int(photo["city_id"])]
                   if int(row.get("id") or 0) == attachment_id
                   and int(row.get("city_id") or 0) == int(photo["city_id"])
                   and row.get("place") == photo.get("place")]
        if len(matches) != 1:
            raise ValueError(f"exact existing media key not found for {photo.get('place')!r} ({attachment_id})")
        media = matches[0]
        source_record, source_batch = _latest_source_record(attachment_id, int(photo["city_id"]), str(photo["place"]))
        data = download(str(media.get("url") or ""), site_url)
        backup_path = directory / f"{attachment_id}-before.webp"
        backup_path.write_bytes(data)
        item = {"photo": photo, "media": media, "source_record": source_record,
                "source_batch": source_batch, "backup_path": backup_path}
        backups[attachment_id] = item
        index.append({"attachment_id": attachment_id, "attraction_id": int(photo["attraction_id"]),
                      "attraction_slug": str(photo["attraction_slug"]), "city_id": int(photo["city_id"]),
                      "place": str(photo["place"]), "old_url": str(media.get("url") or ""),
                      "old_bytes": len(data), "old_mime": sniff_mime(data),
                      "source_batch": source_batch, "source_record": source_record,
                      "backup_file": backup_path.name})
    (directory / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return backups


def _owner_upload_body(photo: dict, data: bytes, filename: str) -> dict:
    shared = ("city_id", "place", "kind", "alt", "note", "points", "highlight", "tag",
              "overlay", "area", "author", "license", "license_url", "source_page")
    body = {key: photo.get(key) for key in shared + ("order", "lead", "origin_url")}
    body.update({"file_base64": base64.b64encode(data).decode(), "filename": filename, "mime": sniff_mime(data)})
    return {key: value for key, value in body.items() if value is not None}


def restore_owner_replacements(backups: dict[int, dict], client) -> list[dict]:
    """Restore every attachment in a snapshotted batch after any ambiguous/partial write."""
    failures = []
    for attachment_id, item in sorted(backups.items()):
        try:
            data = item["backup_path"].read_bytes()
            old = dict(item["source_record"])
            old["origin_url"] = str(item["media"].get("source") or old.get("url") or "")
            out = client.post("/photos/upload", _owner_upload_body(old, data, item["backup_path"].name))
            if int(out.get("id") or 0) != attachment_id or not out.get("reused"):
                raise ValueError(f"restored a different attachment: {out.get('id')}")
            item["restore_url"] = str(out.get("url") or "")
        except (Exception, SystemExit) as err:
            failures.append({"attachment_id": attachment_id, "error": str(err)[:400]})
    return failures


def _public_image_probe(page_url: str, image_url: str, site_url: str) -> dict:
    """Require a healthy attraction page whose HTML points at the newly stored image."""
    import time
    import urllib.request

    page, origin = urllib.parse.urlsplit(page_url), urllib.parse.urlsplit(site_url)
    if (page.scheme != "https" or (page.hostname or "").lower() != (origin.hostname or "").lower()
            or page.port != origin.port):
        raise ValueError("attraction probe URL is not on the configured HTTPS site")
    query = urllib.parse.parse_qsl(page.query, keep_blank_values=True)
    query.append(("sa_photo_probe", str(int(time.time()))))
    request_url = urllib.parse.urlunsplit(page._replace(query=urllib.parse.urlencode(query)))
    req = urllib.request.Request(request_url, headers={"User-Agent": "sa-photo-replacement-probe/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        status = int(response.status)
        final = urllib.parse.urlsplit(response.geturl())
        html = response.read(2 * 1024 * 1024).decode("utf-8", errors="replace")
    if status != 200:
        raise ValueError(f"public page returned HTTP {status}: {page_url}")
    if (final.scheme != "https" or (final.hostname or "").lower() != (origin.hostname or "").lower()):
        raise ValueError("attraction probe redirected outside the configured site")
    image_name = Path(urllib.parse.urlsplit(image_url).path).name
    if not image_name or image_name not in html:
        raise ValueError(f"public HTML does not reference the new image {image_name!r}")
    title_match = re.search(r"<title[^>]*>(.*?)</title>", html, flags=re.IGNORECASE | re.DOTALL)
    title = re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else ""
    if not title:
        raise ValueError(f"public page has no HTML title: {page_url}")
    return {"url": page_url, "status": status, "title": title, "image_url": image_url}


def verify_owner_replacements(batch: dict, client, site_url: str, report: dict, backups: dict[int, dict]) -> list[dict]:
    """Purge only target page caches, then verify each visible page; restore on failure."""
    photos = batch.get("photos", [])
    posts = []
    ids = []
    urls = {}
    for photo in photos:
        query = urllib.parse.urlencode({"type": "attraction", "slug": photo["attraction_slug"], "per_page": 1})
        rows = client.get(f"/posts?{query}").get("items", [])
        if len(rows) != 1:
            raise ValueError(f"post disappeared after image replacement: {photo['attraction_slug']}")
        post = rows[0]
        if (int(post.get("id") or 0) != int(photo["attraction_id"])
                or post.get("status") != "publish"
                or int(post.get("featured_media") or 0) != int(photo["expected_featured_id"])):
            raise ValueError(f"featured attachment changed for {photo['attraction_slug']}")
        rows = [row for row in report["reused"] if int(row.get("id") or 0) == int(photo["expected_attachment_id"])]
        if len(rows) != 1 or not rows[0].get("url"):
            raise ValueError(f"new media URL missing for {photo['attraction_slug']}")
        ids.append(int(post["id"]))
        posts.append(post)
        urls[int(photo["expected_attachment_id"])] = str(rows[0]["url"])

    purge = client.post("/cache-purge", {"ids": ids})
    purged = {int(value) for value in purge.get("ids", [])}
    if purged != set(ids):
        raise ValueError("LiteSpeed did not confirm purging every target page")
    probes = []
    for post, photo in zip(posts, photos):
        probes.append(_public_image_probe(
            str(post.get("link") or ""), urls[int(photo["expected_attachment_id"])], site_url
        ))
    return probes


COMMONS_THUMB_WIDTH = 800


def commons_original_url(url: str) -> str:
    """نشانی «فایل اصلی» ویکی‌مدیا از هر شکلی از نشانی.

    درس کار ۱۳۴: ویکی‌مدیا از پاییز ۲۰۲۶ بندانگشتی با عرض دلخواه (۸۰۰px، ۶۴۰px…)
    را با خطای ۴۰۰ «Use thumbnail sizes listed on https://w.wiki/GHai» رد می‌کند،
    پس سایت ۵۰۲ می‌گرفت و هیچ عکسی از دستهٔ مشهد وارد نشد. دسته‌های موفق پیش از
    این (۷، ۸، ۹) همه نشانی فایل اصلی داشتند. حالا هر نشانی بندانگشتی به همان
    فایل اصلی برگردانده می‌شود؛ خودِ سایت فایل را ۴:۳ و WebP می‌کند و سقف دریافت
    ۱۰ مگابایت است، پس کیفیت هم بهتر می‌شود.
    """
    parsed = urllib.parse.urlparse(url)
    path = urllib.parse.unquote(parsed.path)
    if "/thumb/" not in path:
        return url
    head, _, tail = path.partition("/thumb/")
    segs = [seg for seg in tail.split("/") if seg]
    if len(segs) < 4:
        return url
    original = "/".join(segs[:-1])          # …/commons/a/ab/<file> (فقط عرض می‌افتد)
    # thumb.wikimedia.org فقط میزبان بندانگشتی است؛ فایل اصلی روی upload است.
    host = "upload.wikimedia.org" if parsed.netloc.endswith("thumb.wikimedia.org") else parsed.netloc
    return urllib.parse.urlunparse(parsed._replace(netloc=host, path=f"{head}/{original}", query=""))


def commons_source_url(url: str, preserve_thumbnail: bool = False) -> str:
    """نشانی امن برای ارسال به سایت.

    پیش‌فرض فایل اصلی است؛ یک استثنای صریح برای بندانگشتی معتبرِ صفحهٔ Commons
    وجود دارد تا عکس اصلیِ بزرگ‌تر از سقف دریافت سرور باعث شکست واردات نشود.
    """
    cleaned = str(url or "").strip()
    return cleaned if preserve_thumbnail else commons_original_url(cleaned)


def owner_file(photo: dict) -> tuple[Path, str]:
    """مسیر و خطای پروندهٔ ارسالی مالک (خالی یعنی درست)."""
    raw = str(photo.get("file") or "").strip()
    path = Path(raw if os.path.isabs(raw) else ROOT / raw)
    try:
        path = path.resolve()
    except OSError:
        return Path(raw), "file path cannot be resolved"
    if OWNER_FILE_DIR not in path.parents:
        return path, "file must live inside tools/photos/files/"
    if not path.is_file():
        return path, f"file {raw!r} is not in the repository"
    return path, ""


def check(photo: dict) -> list[str]:
    """Everything that would make the photo illegal to publish."""
    if str(photo.get("file") or "").strip():
        return check_owner_file(photo)
    problems = []
    url = str(photo.get("url") or "")
    if not url.startswith("https://"):
        problems.append("url must be https")
    if host(url) not in ALLOWED_HOSTS:
        problems.append(f"host {host(url)!r} is not on the allow-list")
    if not str(photo.get("author") or "").strip():
        problems.append("author is required (the photographer must be named)")
    lic = normalise_license(str(photo.get("license") or ""))
    if lic not in ALLOWED_LICENSES:
        problems.append(f"license {lic!r} is not reuse-friendly")
    if not commons_thumb_shape(url):
        problems.append("thumbnail URL must repeat the file name (/thumb/a/ab/<file>/<N>px-<file>)")
    if not str(photo.get("place") or "").strip():
        problems.append("place is required")
    if not int(photo.get("city_id") or 0):
        problems.append("city_id is required")
    kind = str(photo.get("kind") or "")
    if kind not in {"heritage", "fun", "nature", "modern"}:
        problems.append(f"kind {kind!r} must be heritage|fun|nature|modern")
    return problems


def check_owner_file(photo: dict) -> list[str]:
    """سنجش پرونده‌ای که مالک فرستاده: فایل واقعی، نوع هم‌خوان، سقف حجم، اعتبار."""
    problems = []
    path, err = owner_file(photo)
    if err:
        problems.append(err)
    else:
        data = path.read_bytes()
        if len(data) < 2000:
            problems.append("file is smaller than 2 KB (probably not a real photo)")
        if len(data) > MAX_BYTES:
            problems.append(f"file is {len(data)} bytes, over the {MAX_BYTES}-byte ceiling")
        mime = sniff_mime(data)
        if not mime:
            problems.append("file bytes are not jpeg, webp or png")
        elif str(photo.get("mime") or mime) != mime:
            problems.append(f"declared mime does not match the file bytes ({mime})")
    if not str(photo.get("author") or "").strip():
        problems.append("author is required (the photographer must be named)")
    lic = normalise_license(str(photo.get("license") or ""))
    if lic not in OWNER_LICENSES:
        problems.append(f"license {lic!r} is not allowed for an owner-sent file")
    if not str(photo.get("place") or "").strip():
        problems.append("place is required")
    if not int(photo.get("city_id") or 0):
        problems.append("city_id is required")
    kind = str(photo.get("kind") or "")
    if kind not in {"heritage", "fun", "nature", "modern"}:
        problems.append(f"kind {kind!r} must be heritage|fun|nature|modern")
    return problems


def commons_thumb_shape(url: str) -> bool:
    """آیا نشانی، شکل درست «بندانگشتی ویکی‌مدیا» را دارد؟

    خطای واقعی کار ۱۱۷: نشانی بندانگشتی یک بار نام فایل داشت
    (`/thumb/c/c9/960px-<file>` بدون تکرار نام) و ویکی‌مدیا ۴۰۴ داد. شکل درست:
    `/thumb/<a>/<ab>/<file>/<عرض>px-<file>` — نام فایل پیش و پس از عرض می‌آید.
    """
    path = urllib.parse.unquote(urllib.parse.urlparse(url).path)
    if "/thumb/" not in path:
        return True  # فایل اصلی: بررسی شکل لازم ندارد
    segs = [s for s in path.split("/") if s]
    if len(segs) < 5:
        return False
    width, _, tail = segs[-1].partition("px-")
    return width.isdigit() and segs[-2] == tail


class Client:
    def __init__(self, site: str, user: str, password: str):
        self.base = site.rstrip("/") + "/wp-json/sa-agent/v1"
        token = base64.b64encode(f"{user}:{password}".encode()).decode()
        self.token = token

    def post(self, path: str, body: dict) -> dict:
        import urllib.error
        import urllib.request

        req = urllib.request.Request(
            self.base + path,
            data=json.dumps(body).encode(),
            headers={
                "Authorization": f"Basic {self.token}",
                "X-SA-Authorization": f"Basic {self.token}",  # اگر میزبان Authorization را بردارد
                "Content-Type": "application/json; charset=utf-8",
                "Accept": "application/json",
                "User-Agent": "sa-wp-agent/1.0 (photo import)",
            },
            method="POST",
        )
        try:
            # سایت خودش فایل را از ویکی‌مدیا می‌گیرد و ۴:۳ می‌کند؛ برای عکس‌های
            # چندمگابایتی ۱۲۰ ثانیه کم بود و کل دسته را می‌کشت (کار ۱۳۳).
            with urllib.request.urlopen(req, timeout=POST_TIMEOUT_SECONDS) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as err:
            detail = err.read().decode()[:400]
            raise SystemExit(f"HTTP {err.code} on {path}: {detail}") from err
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            # یک عکسِ کند نباید بقیهٔ دسته را بی‌نتیجه رها کند؛ بالا در حلقه گرفته می‌شود.
            raise SystemExit(f"network error on {path}: {err}") from err

    def get(self, path: str) -> dict:
        import urllib.request

        req = urllib.request.Request(
            self.base + path,
            headers={
                "Authorization": f"Basic {self.token}",
                "X-SA-Authorization": f"Basic {self.token}",
                "Accept": "application/json",
                "User-Agent": "sa-wp-agent/1.0 (photo import)",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode())


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: import_photos.py tools/photos/<batch>.json", file=sys.stderr)
        return 2
    batch_path = Path(argv[1] if os.path.isabs(argv[1]) else ROOT / argv[1])
    batch = json.loads(batch_path.read_text(encoding="utf-8"))
    name = batch_path.stem

    site = os.environ.get("SA_SITE_URL", "")
    user = os.environ.get("SA_USER", "")
    password = (os.environ.get("SA_APP_PASSWORD", "")).replace(" ", "")
    if not (site and user and password):
        print("SA_SITE_URL, SA_USER and SA_APP_PASSWORD are required", file=sys.stderr)
        return 2

    report: dict = {
        "batch": name,
        "note": batch.get("note", ""),
        "imported": [],
        "reused": [],
        "refused": [],
        "failed": [],
    }

    # ۱) سنجش محلی همهٔ عکس‌ها پیش از هر تماس با سایت.
    for photo in batch.get("photos", []):
        problems = check(photo)
        if problems:
            report["refused"].append({"place": photo.get("place"), "problems": problems})
    if report["refused"]:
        RESULT_DIR.mkdir(parents=True, exist_ok=True)
        (RESULT_DIR / f"{name}.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )
        print(f"{len(report['refused'])} photo(s) refused locally; nothing sent.", file=sys.stderr)
        return 1

    client = Client(site, user, password)
    ping = client.get("/ping")
    if not ping.get("can_write"):
        print("the WordPress account cannot write", file=sys.stderr)
        return 1

    photos = batch.get("photos", [])
    backups: dict[int, dict] = {}
    if batch.get("snapshot_existing_owner_attachments"):
        try:
            backups = snapshot_owner_replacements(
                batch, client, site,
                backup_dir=ROOT / "backup" / "agent" / "photos" / name,
            )
            report["replacement_backups"] = [
                {"attachment_id": att_id, "file": item["backup_path"].name,
                 "old_bytes": len(item["backup_path"].read_bytes())}
                for att_id, item in sorted(backups.items())
            ]
        except Exception as err:
            report["refused"].append({"place": "replacement preflight", "problems": [str(err)[:500]]})
            write_report(name, report)
            print("replacement preflight/backup failed; nothing was sent", file=sys.stderr)
            return 1

    try:
        try:
            _send_all(photos, client, report)
        except (Exception, SystemExit) as err:
            report["failed"].append({"place": "replacement upload", "error": str(err)[:500]})
        if backups:
            expected = {int(photo["expected_attachment_id"]) for photo in photos}
            actual = {int(row.get("id") or 0) for row in report["reused"]}
            invalid = [row for row in report["reused"]
                       if int(row.get("bytes") or 0) >= MAX_WEBP_BYTES
                       or row.get("mime") != "image/webp"
                       or int(row.get("width") or 0) > TARGET_W
                       or int(row.get("height") or 0) > TARGET_H]
            if actual != expected or report["imported"] or invalid:
                report["failed"].append({
                    "place": "replacement verification",
                    "error": "not every existing attachment was reused unchanged by ID as a small WebP",
                    "expected_ids": sorted(expected), "reused_ids": sorted(actual),
                    "invalid": invalid,
                })
            if not report["failed"] and batch.get("verify_public_replacements"):
                try:
                    report["public_probe"] = verify_owner_replacements(batch, client, site, report, backups)
                except (Exception, SystemExit) as err:
                    report["failed"].append({"place": "public replacement probe", "error": str(err)[:500]})
            if report["failed"] or report["refused"]:
                rollback_errors = restore_owner_replacements(backups, client)
                rollback_probe = []
                if not rollback_errors:
                    try:
                        post_ids = [int(photo["attraction_id"]) for photo in photos]
                        purge = client.post("/cache-purge", {"ids": post_ids})
                        if {int(value) for value in purge.get("ids", [])} != set(post_ids):
                            raise ValueError("cache purge did not confirm all pages after restoration")
                        for photo in photos:
                            rows = client.get(f"/posts?{urllib.parse.urlencode({'type': 'attraction', 'slug': photo['attraction_slug'], 'per_page': 1})}").get("items", [])
                            if len(rows) != 1:
                                raise ValueError(f"post missing during rollback probe: {photo['attraction_slug']}")
                            item = backups[int(photo["expected_attachment_id"])]
                            rollback_probe.append(_public_image_probe(
                                str(rows[0].get("link") or ""), str(item.get("restore_url") or ""), site
                            ))
                    except (Exception, SystemExit) as err:
                        rollback_errors.append({"attachment_id": 0, "error": str(err)[:400]})
                report["replacement_rollback"] = {
                    "attempted": len(backups), "restored": len(backups) - len(rollback_errors),
                    "errors": rollback_errors, "public_probe": rollback_probe,
                }
                if rollback_errors:
                    report["failed"].append({
                        "place": "replacement rollback",
                        "error": "restoration or its public verification failed; inspect the private runner artifact immediately",
                    })
            else:
                report["replacement_rollback"] = {"attempted": 0, "restored": 0, "errors": []}
    finally:
        # هر خروجی (تایم‌اوت، خطای شبکه، Ctrl-C) گزارش را می‌نویسد.
        write_report(name, report)
    print(
        f"imported {len(report['imported'])}, reused {len(report['reused'])}, "
        f"failed {len(report['failed'])}, refused {len(report['refused'])}"
    )
    return 0 if not report["failed"] and not report["refused"] else 1


def _send_all(photos: list, client: "Client", report: dict) -> None:
    shared = ("city_id", "place", "kind", "alt", "note", "points",
              "highlight", "tag", "overlay", "area", "author", "license",
              "license_url", "source_page")
    for photo in photos:
        if str(photo.get("file") or "").strip():
            path, _ = owner_file(photo)
            data = optimized_owner_bytes(photo, path.read_bytes())
            # نام فایل با پسوند واقعی بایت‌های ارسالی هم‌خوان می‌شود؛ سایت هم
            # پیش از ذخیره همان سنجه را دوباره انجام می‌دهد.
            filename = f"{path.stem}.webp" if sniff_mime(data) == "image/webp" else path.name
            body = _owner_upload_body(photo, data, filename)
            endpoint = "/photos/upload"
        else:
            body = {k: photo.get(k) for k in shared + ("url",)}
            source_url = str(photo.get("url") or "").strip()
            # The default remains the original file (best source quality). A batch may
            # explicitly retain a Commons thumbnail when the original exceeds the site
            # endpoint's 10 MB remote-fetch ceiling; only use a size listed on its file page.
            body["url"] = commons_source_url(source_url, preserve_thumbnail=photo.get("preserve_thumbnail") is True)
            endpoint = "/photos/import"
        body = {k: v for k, v in body.items() if v is not None}
        try:
            out = client.post(endpoint, body)
        except SystemExit as err:  # پیام دقیق سرور در خروجی می‌ماند
            report["failed"].append({"place": photo.get("place"), "error": str(err)[:400]})
            if photo.get("expected_attachment_id"):
                break  # replacement batches stop at the first uncertain write
            continue
        row = {"place": photo.get("place"), "id": out.get("id"), "url": out.get("url"),
               "reused": bool(out.get("reused"))}
        if endpoint == "/photos/upload":
            row.update({"owner_file": str(photo.get("file")), "bytes_sent": len(data),
                        "mime_sent": sniff_mime(data), "bytes": int(out.get("bytes") or 0),
                        "mime": out.get("mime", ""), "width": int(out.get("width") or 0),
                        "height": int(out.get("height") or 0)})
        (report["reused"] if out.get("reused") else report["imported"]).append(row)
        if photo.get("expected_attachment_id") and (
                not out.get("reused") or int(out.get("id") or 0) != int(photo["expected_attachment_id"])):
            report["failed"].append({
                "place": photo.get("place"), "error": "replacement endpoint did not reuse the expected attachment ID",
                "expected_attachment_id": int(photo["expected_attachment_id"]),
                "actual_attachment_id": int(out.get("id") or 0),
            })
            break


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

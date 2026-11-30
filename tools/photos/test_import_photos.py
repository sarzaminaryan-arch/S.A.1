#!/usr/bin/env python3
"""آزمون آفلاین «واردکردن تصویر مجاز» — سیاست مجوز، نه رابط کاربری.

قاعدهٔ مالک: تصویر فقط وقتی منتشر می‌شود که مجوزش اجازهٔ استفاده بدهد و نام
عکاس بیاید. این تست همان قاعده را در دو لایه می‌سنجد: سنجهٔ پایتون (پیش از
ارسال) و قاعدهٔ PHP (پیش از ذخیره).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import import_photos as ip  # noqa: E402

GOOD = {
    "city_id": 71,
    "place": "آیینه‌خانه مفخم",
    "kind": "heritage",
    "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ee/x.jpg/640px-x.jpg",
    "author": "حسین معمری",
    "license": "cc-by-4",
    "license_url": "https://creativecommons.org/licenses/by/4.0/",
    "source_page": "https://commons.wikimedia.org/wiki/File:x.jpg",
}

assert ip.check(GOOD) == [], "a complete, reuse-friendly photo passes"
assert ip.check({**GOOD, "license": "cc-by-sa-3.0"}) == [], "the 3.0 spelling Commons returns is accepted"

# مجوزها: NC و ND «آزاد» نیستند و صفحه‌ای با آن‌ها قانونی نیست.
for bad in ("cc-by-nd-4", "cc-by-nc-4", "all-rights-reserved", ""):
    assert any("license" in p for p in ip.check({**GOOD, "license": bad})), bad

# نام عکاس اجباری است.
assert any("author" in p for p in ip.check({**GOOD, "author": ""})), "author is required"

# فقط دامنهٔ فایل مجاز، فقط https.
assert any("allow-list" in p for p in ip.check({**GOOD, "url": "https://kojaro.com/x.jpg"}))
assert any("https" in p for p in ip.check({**GOOD, "url": "http://upload.wikimedia.org/x.jpg"}))
assert any("allow-list" in p for p in ip.check({**GOOD, "url": "https://evil.test/upload.wikimedia.org/x.jpg"}))
assert ip.check({**GOOD, "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/x.jpg/960px-x.jpg"}) == [], "the thumbnail host is allowed too" 

# نوع مکان محدود است (نوار سه‌کادره فقط kind=fun را می‌خواند).
assert any("kind" in p for p in ip.check({**GOOD, "kind": "food"}))

# قاعدهٔ PHP: همان فهرست مجوز و همان دامنه.
php = (HERE.parents[1] / "wp-content/themes/sarzaminaryan-child/inc/county-media.php").read_text(encoding="utf-8")
for token in ("'cc0'", "'pd'", "'cc-by-4'", "'cc-by-sa-4'", "'upload.wikimedia.org'", "'thumb.wikimedia.org'", "sa_photo_is_publishable"):
    assert token in php, token
assert "cc-by-nd" not in php and "cc-by-nc" not in php, "ND/NC must not be allow-listed"
assert ("update_post_meta( (int) $att_id, SA_PHOTO_META_AUTHOR" in php
        or "update_post_meta( $att_id, SA_PHOTO_META_AUTHOR" in php), "the author is stored with the file"

# قرارداد دسته: هر عکس باید کلیدهای اجباری را داشته باشد.
required = {"city_id", "place", "kind", "url", "author", "license"}
assert required <= set(GOOD), "the batch contract carries every required key"

# شکل نشانی بندانگشتی: کار ۱۱۷ سه تصویر را با نشانی یک‌بار-نام‌دار از دست داد و
# ویکی‌مدیا ۴۰۴ داد. حالا همان خطا پیش از ارسال گرفته می‌شود.
bad_thumb = "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c9/960px-x.jpg"
ok_thumb = "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c9/x.jpg/960px-x.jpg"
assert ip.commons_thumb_shape(ok_thumb) is True
assert ip.commons_thumb_shape(bad_thumb) is False
assert any("repeat the file name" in p for p in ip.check({**GOOD, "url": bad_thumb})), "a malformed thumb URL is refused before upload"
assert ip.commons_thumb_shape("https://upload.wikimedia.org/wikipedia/commons/e/ee/x.jpg") is True, "an original file needs no thumb shape"

# v2.22.115 — پروندهٔ ارسالی مالک: بدون میزبان ویکی‌مدیا و بدون مجوز کامانز، ولی با
# فایل واقعی داخل مخزن، بایت‌های هم‌خوان و نام پدیدآور. مسیرش /photos/upload است.
assert ip.sniff_mime(b"\xff\xd8\xff\xe0junk") == "image/jpeg", "jpeg magic bytes are sniffed"
assert ip.sniff_mime(b"RIFFxxxxWEBPjunk") == "image/webp", "webp magic bytes are sniffed"
assert ip.sniff_mime(b"\x89PNG\r\n\x1a\njunk") == "image/png", "png magic bytes are sniffed"
assert ip.sniff_mime(b"GIF89ajunk") == "", "an unlisted format has no mime"
OWNER = {
    "city_id": 325,
    "place": "معبد آناهیتای بیشاپور (نمای هوایی)",
    "kind": "heritage",
    "file": "tools/photos/files/kazerun-anahita-aerial.webp",
    "author": "سرزمین آریان",
    "license": "sa-archive",
}
if (HERE / "files" / "kazerun-anahita-aerial.webp").is_file():
    assert ip.check(OWNER) == [], "the owner's aerial passes with a named author and the archive licence"
assert any("license" in x for x in ip.check({**OWNER, "license": "cc-by-nd-4"})), "ND stays refused even for owner files"
assert any("license" in x for x in ip.check({**OWNER, "license": ""})), "an owner file still needs a licence code"
assert any("author" in x for x in ip.check({**OWNER, "author": ""})), "an owner file still names its author"
assert any("not in the repository" in x for x in ip.check({**OWNER, "file": "tools/photos/files/nope.webp"})), "a missing file is refused before any upload"
assert any("tools/photos/files/" in x for x in ip.check({**OWNER, "file": "/etc/passwd"})), "a file outside the repo folder is refused"
assert any("kind" in x for x in ip.check({**OWNER, "kind": "food"})), "the kind vocabulary is shared by both routes"
php_src = (HERE.parents[1] / "wp-content/themes/sarzaminaryan-child/inc/county-media.php").read_text(encoding="utf-8")
assert "'sa-archive'" in php_src, "the theme's licence table carries the owner-archive code"
assert "sa_photo_bytes_match_mime" in php_src, "the theme re-checks the declared mime against the real bytes"
assert "function sa_photo_replace_with_attachment" in php_src, "the theme can swap a photo's file in place"
admin_src = (HERE.parents[1] / "wp-content/themes/sarzaminaryan-child/inc/county-photos-admin.php").read_text(encoding="utf-8")
for token in ("'sa-county-photos'", "wp_ajax_sa_photo_attach", "wp_ajax_sa_photo_swap", "wp_ajax_sa_photo_detach", "wp_ajax_sa_photo_save", "wp_ajax_sa_photo_trash", "wp_ajax_sa_photo_optimize", "sa_photo_optimize_attachment"):
    assert token in admin_src, token

# هر فایل دستهٔ داخل مخزن هم باید از فیلتر فارسی تمیز بگذرد (قاعدهٔ مالک: بدون «باید»،
# بدون ماه میلادی، بدون واژهٔ لاتین جاافتاده در متن فارسی).
try:
    sys.path.insert(0, str(HERE.parents[1] / "tools" / "wp-agent" / "replace_src"))
    import fa_lint  # type: ignore

    for batch_file in sorted(HERE.glob("2*.json")):
        for photo in json.loads(batch_file.read_text(encoding="utf-8")).get("photos", []):
            text = " ".join(str(photo.get(k, "")) for k in ("note", "points", "highlight", "tag", "alt"))
            hits = fa_lint.scan(text)
            assert not hits, f"{batch_file.name} / {photo.get('place')}: {hits}"
except ImportError:
    pass

# --- v2.22.116: هر عکس شهرستان ۴:۳ و WebP زیر ۱۰۰ کیلوبایت -------------------
assert ip.MAX_WEBP_BYTES == 99_000 and ip.MAX_WEBP_BYTES < 100 * 1024, "the byte budget stays under 100 KB"
assert (ip.TARGET_W, ip.TARGET_H) == (800, 600), "the target frame is 4:3"
assert ip.WEBP_QUALITIES[0] == 84 and ip.WEBP_QUALITIES[-1] == 60, "the quality ladder starts high and ends usable"

# همان محاسبهٔ sa_photo_crop_box در قالب.
assert ip.crop_box(1600, 1200) == (0, 0, 800, 600), "a 4:3 source keeps the whole frame"
assert ip.crop_box(1200, 1600) == (0, 280, 800, 600), "a portrait source is cropped from the top (40 % of the slack)"
assert ip.crop_box(300, 200)[2] <= 300, "a small source is never upscaled"

# v2.22.118 (کار ۱۳۴) — ویکی‌مدیا از پاییز ۲۰۲۶ بندانگشتی با عرض دلخواه را با
# خطای ۴۰۰ («Use thumbnail sizes listed on https://w.wiki/GHai») رد می‌کند.
# کار ۱۳۴ هر چهار عکس مشهد را با ۸۰۰px فرستاد و سایت ۵۰۲ گرفت. حالا هر نشانی به
# «فایل اصلی» برگردانده می‌شود؛ خودِ سایت آن را ۴:۳ و WebP می‌کند (سقف ۱۰ مگابایت).
assert ip.commons_source_url(
    "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ee/x.jpg/640px-x.jpg"
) == "https://upload.wikimedia.org/wikipedia/commons/e/ee/x.jpg", "a thumb URL falls back to the original file"
assert ip.commons_source_url(
    "https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ee/My%20Photo%20(2).jpg/960px-My%20Photo%20(2).jpg?x=1"
) == "https://upload.wikimedia.org/wikipedia/commons/e/ee/My Photo (2).jpg", "thumb host and query string are dropped"
assert ip.commons_source_url("https://upload.wikimedia.org/wikipedia/commons/e/ee/x.jpg").endswith("/e/ee/x.jpg"), "an original file URL is left alone"
assert "/thumb/" not in ip.commons_source_url(
    "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ee/x.jpg/1280px-x.jpg")
known_thumb = "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/98/x.jpg/1280px-x.jpg"
assert ip.commons_source_url(known_thumb, preserve_thumbnail=True) == known_thumb, "an explicitly size-verified thumb is retained"
assert ip.commons_source_url(known_thumb, preserve_thumbnail=False) == "https://upload.wikimedia.org/wikipedia/commons/9/98/x.jpg", "default remains original-file behavior"

try:
    from io import BytesIO

    from PIL import Image

    src = Image.new("RGB", (1600, 1000), (120, 90, 60))
    buf = BytesIO()
    src.save(buf, "JPEG", quality=92)
    webp = ip.optimize_to_webp(buf.getvalue())
    assert webp[:4] == b"RIFF" and webp[8:12] == b"WEBP", "the optimizer really writes WebP"
    with Image.open(BytesIO(webp)) as out:
        assert out.size == (800, 600), out.size
    assert len(webp) <= ip.MAX_WEBP_BYTES, len(webp)
    # پروندهٔ مالک هم از همین مسیر می‌رود، مگر این‌که صریحاً خاموش شود.
    assert ip.optimized_owner_bytes({"preoptimize": False}, buf.getvalue()) == buf.getvalue()
    assert ip.optimized_owner_bytes({}, buf.getvalue()) == webp
    kazerun = HERE / "files" / "kazerun-anahita-aerial.webp"
    if kazerun.is_file():
        with Image.open(BytesIO(kazerun.read_bytes())) as out:
            assert out.size == (800, 600), out.size
except ImportError:
    # بدون Pillow ابزار باید فایل را دست‌نخورده بفرستد، نه این‌که بترکد.
    raw = b"\xff\xd8\xff\xe0junk"
    assert ip.optimize_to_webp(raw) == raw, "without Pillow the bytes pass through untouched"

# بودجهٔ بایت لازم نیست Pillow داشته باشد: پروندهٔ مالک همیشه باید زیر ۱۰۰ کیلوبایت
# و WebP باشد، چون سایت فقط همین را روی صفحه می‌گذارد.
kazerun = HERE / "files" / "kazerun-anahita-aerial.webp"
if kazerun.is_file():
    data = kazerun.read_bytes()
    assert len(data) <= ip.MAX_WEBP_BYTES, f"the owner's aerial is {len(data)} bytes"
    assert ip.sniff_mime(data) == "image/webp", ip.sniff_mime(data)

# Targeted in-place replacement: exact post + featured attachment + gallery key are
# re-read before write, and the old media bytes/source manifest are staged for rollback.
import tempfile

old_bytes = b"RIFF" + b"0000" + b"WEBP" + (b"x" * 2048)
replacement = {
    "snapshot_existing_owner_attachments": True,
    "photos": [{
        "city_id": 213, "place": "دربند تهران", "file": "tools/photos/files/owner-20261130/darband-darakeh.webp",
        "expected_attachment_id": 5538, "expected_featured_id": 5538,
        "attraction_id": 5480, "attraction_slug": "darband-darakeh",
    }],
}
class _ReplacementClient:
    def __init__(self, featured=5538):
        self.featured = featured
        self.posts = []
    def get(self, path):
        if path.startswith("/posts?"):
            return {"items": [{"id": 5480, "status": "publish", "featured_media": self.featured}]}
        if path.startswith("/photos?"):
            return {"photos": [{"id": 5538, "city_id": 213, "place": "دربند تهران",
                                "url": "https://sarzaminaryan.ir/wp-content/uploads/2026/11/old.webp"}]}
        raise AssertionError(path)
    def post(self, path, body):
        self.posts.append((path, body))
        return {"id": 5538, "reused": True}

with tempfile.TemporaryDirectory() as tmp:
    client = _ReplacementClient()
    backups = ip.snapshot_owner_replacements(
        replacement, client, "https://sarzaminaryan.ir", Path(tmp),
        download=lambda url, site: old_bytes,
    )
    assert set(backups) == {5538}
    assert (Path(tmp) / "5538-before.webp").read_bytes() == old_bytes
    assert backups[5538]["source_record"]["place"] == "دربند تهران"
    assert (Path(tmp) / "index.json").is_file(), "backup artifact index is written before the mutation"
    assert ip.restore_owner_replacements(backups, client) == []
    restore_path, restore_body = client.posts[-1]
    assert restore_path == "/photos/upload" and restore_body["place"] == "دربند تهران"
    assert restore_body["license"] == backups[5538]["source_record"]["license"]
    assert restore_body["mime"] == "image/webp"

try:
    ip.snapshot_owner_replacements(
        replacement, _ReplacementClient(featured=99), "https://sarzaminaryan.ir",
        Path(tempfile.mkdtemp()), download=lambda url, site: (_ for _ in ()).throw(AssertionError("must not download")),
    )
    raise AssertionError("a stale featured-media ID must stop before backup/write")
except ValueError as err:
    assert "changed" in str(err)

# The whole 11-image manifest must resolve to the exact current post/media keys before a write.
owner_batch = HERE / "20261130-owner-featured-replacements.json"
if owner_batch.is_file():
    full_batch = json.loads(owner_batch.read_text(encoding="utf-8"))
    assert full_batch.get("snapshot_existing_owner_attachments") is True
    assert full_batch.get("verify_public_replacements") is True
    for photo in full_batch["photos"]:
        owner_path, error = ip.owner_file(photo)
        assert not error, error
        payload = owner_path.read_bytes()
        assert ip.sniff_mime(payload) == "image/webp"
        assert len(payload) < ip.MAX_WEBP_BYTES, (owner_path, len(payload))
    class _AllReplacementClient:
        def __init__(self):
            self.purged = []
        def get(self, path):
            from urllib.parse import parse_qs, urlsplit
            query = parse_qs(urlsplit(path).query)
            if path.startswith("/posts?"):
                slug = query["slug"][0]
                photo = next(p for p in full_batch["photos"] if p["attraction_slug"] == slug)
                return {"items": [{"id": photo["attraction_id"], "status": "publish",
                                   "featured_media": photo["expected_featured_id"],
                                   "link": f"https://sarzaminaryan.ir/attraction/{slug}/"}]}
            if path.startswith("/photos?"):
                city = int(query["city_id"][0])
                return {"photos": [{"id": p["expected_attachment_id"], "city_id": city,
                                     "place": p["place"], "url": f"https://sarzaminaryan.ir/wp-content/uploads/old-{p['expected_attachment_id']}.webp",
                                     "source": "https://commons.wikimedia.org/wiki/File:old.jpg"}
                                    for p in full_batch["photos"] if int(p["city_id"]) == city]}
            raise AssertionError(path)
        def post(self, path, body):
            if path == "/cache-purge":
                self.purged.extend(body["ids"])
                return {"purged": "posts", "ids": body["ids"]}
            return {"id": 5538, "reused": True, "url": "https://sarzaminaryan.ir/wp-content/uploads/new.webp"}
    all_client = _AllReplacementClient()
    with tempfile.TemporaryDirectory() as tmp:
        all_backups = ip.snapshot_owner_replacements(
            full_batch, all_client, "https://sarzaminaryan.ir", Path(tmp),
            download=lambda url, site: old_bytes,
        )
        assert len(all_backups) == 11
        media_rows = [{"id": p["expected_attachment_id"], "url": f"https://sarzaminaryan.ir/wp-content/uploads/new-{p['expected_attachment_id']}.webp"}
                      for p in full_batch["photos"]]
        full_report = {"reused": media_rows}
        from unittest.mock import patch
        with patch.object(ip, "_public_image_probe", side_effect=lambda page, image, site: {"url": page, "status": 200, "image_url": image, "title": "ok"}):
            probes = ip.verify_owner_replacements(full_batch, all_client, "https://sarzaminaryan.ir", full_report, all_backups)
        assert len(probes) == 11 and len(all_client.purged) == 11

print("ALL TESTS PASSED")

#!/usr/bin/env python3
"""ساخت ریل عمودی ۹:۱۶ (۱۰۸۰×۱۹۲۰) از ۵ تا ۶ عکس ثابت — بدون GPU و بدون مدل هوش مصنوعی.

این ابزار پایهٔ مقایسه است: حرکت دوربین (Ken Burns)، کراس‌فید، زیرنویس فارسی،
عنوان و نوار پیشرفت. موتور ویدیوی هوش مصنوعی (Wan / LTX / Kling …) جای این
ابزار را برای «تولید حرکت از خود تصویر» می‌گیرد؛ این ابزار همیشه روی هر
ماشینی اجرا می‌شود و خروجی قطعی دارد.

استفاده:
    python make_reel.py manifest.json outputs/reel.mp4 --style zoom|pan|parallax

فرمت manifest.json:
    {
      "title": "آثار تاریخی ایران",
      "subtitle": "سرزمین آریان · sarzaminaryan.ir",
      "seconds": 3.0,
      "slides": [
        {"image": "google_drive/بیستون-هرسین-کرمانشاه.jpg", "caption": "بیستون · کرمانشاه"}
      ]
    }

نیازمندی‌ها: numpy, pillow, imageio-ffmpeg, arabic-reshaper, python-bidi
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import arabic_reshaper
import imageio_ffmpeg
import numpy as np
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30
XFADE = 0.6  # ثانیه کراس‌فید بین دو اسلاید
FONT_DIR = Path(__file__).parent / "assets" / "fonts"
FONT_BOLD = FONT_DIR / "Vazirmatn-Bold.woff"
FONT_REG = FONT_DIR / "Vazirmatn-Regular.woff"
FONT_LATIN_BOLD = FONT_DIR / "Vazirmatn-Latin-Bold.woff"  # زیرمجموعهٔ لاتین؛ فایل فارسی گلیف لاتین ندارد
IMG_W, IMG_H = 1080, 810  # کادر ۴:۳ عکس‌های پردازش‌شده


def fa(text: str) -> str:
    """متن فارسی را برای نمایش صحیح (اتصال حروف + ترتیب راست‌به‌چپ) آماده می‌کند."""
    return get_display(arabic_reshaper.reshape(text))


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def cover_crop(img: Image.Image, w: int, h: int) -> Image.Image:
    """کادر w×h را پر می‌کند و از مرکز برش می‌زند."""
    scale = max(w / img.width, h / img.height)
    nw, nh = round(img.width * scale), round(img.height * scale)
    im = img.resize((nw, nh), Image.LANCZOS)
    x, y = (nw - w) // 2, (nh - h) // 2
    return im.crop((x, y, x + w, y + h))


def make_background(img: Image.Image) -> np.ndarray:
    """پس‌زمینهٔ تار و تیره برای پر کردن کادر عمودی."""
    bg = cover_crop(img, W, H).filter(ImageFilter.GaussianBlur(45))
    bg = ImageEnhance.Brightness(bg).enhance(0.42)
    return np.asarray(bg, dtype=np.float32)


def text_layer(lines: list[tuple[str, Path, int, int, tuple]], box_at: int | None = None) -> np.ndarray:
    """لایهٔ RGBA شفاف با متن‌ها. هر خط: (متن، فونت، اندازه، y، رنگ)."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for text, fpath, size, y, color in lines:
        f = font(fpath, size)
        shown = fa(text)
        bbox = d.textbbox((0, 0), shown, font=f)
        tw = bbox[2] - bbox[0]
        x = (W - tw) // 2
        if box_at is not None and y == box_at:
            pad = 28
            d.rounded_rectangle(
                (x - pad, y - pad // 2, x + tw + pad, y + (bbox[3] - bbox[1]) + pad // 2),
                radius=24,
                fill=(0, 0, 0, 150),
            )
        d.text((x, y), shown, font=f, fill=color)
    return np.asarray(layer, dtype=np.float32) / 255.0


def premultiply(rgba: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    a = rgba[..., 3:4]
    return rgba[..., :3], a


def over(dst: np.ndarray, rgb: np.ndarray, a: np.ndarray, opacity: float = 1.0) -> np.ndarray:
    aa = a * opacity
    return dst * (1 - aa) + rgb * 255.0 * aa


def foreground_frame(img: Image.Image, style: str, p: float, idx: int) -> np.ndarray:
    """تصویر اصلی در لحظهٔ p (0..1) از اسلاید؛ حرکت بسته به سبک."""
    if style == "zoom":          # زوم آرام به داخل
        s = 1.00 + 0.10 * p
        ox, oy = 0.0, 0.0
    elif style == "pan":         # پن افقی، جهت به‌صورت متناوب
        s = 1.14
        span = IMG_W * s - IMG_W
        direction = 1 if idx % 2 == 0 else -1
        ox = span * (p if direction > 0 else 1 - p) - span / 2
        oy = 0.0
    elif style == "parallax":    # زوم خروجی از روی کادر بزرگ
        s = 1.16 - 0.14 * p
        ox, oy = 0.0, 0.0
    else:
        raise ValueError(style)

    sw, sh = round(IMG_W * s), round(IMG_H * s)
    big = img.resize((sw, sh), Image.LANCZOS)
    cx = (sw - IMG_W) / 2 + ox
    cy = (sh - IMG_H) / 2 + oy
    cx = min(max(cx, 0), sw - IMG_W)
    cy = min(max(cy, 0), sh - IMG_H)
    crop = big.crop((round(cx), round(cy), round(cx) + IMG_W, round(cy) + IMG_H))
    return np.asarray(crop, dtype=np.float32)


def build(manifest: dict, out_path: Path, style: str, brand: bool = True) -> None:
    slides = manifest["slides"]
    seconds = float(manifest.get("seconds", 3.0))
    n = len(slides)
    step = seconds - XFADE                 # شروع هر اسلاید نسبت به قبلی
    total = step * (n - 1) + seconds       # طول کل ویدیو (ثانیه)
    total_frames = round(total * FPS)

    imgs, bgs, caps = [], [], []
    top_overlay = text_layer(
        [
            (manifest.get("title", ""), FONT_BOLD, 84, 150, (255, 255, 255)),
            (manifest.get("subtitle", ""), FONT_REG, 46, 270, (240, 210, 140)),
        ]
    )
    bottom_overlay = text_layer(
        [("sarzaminaryan.ir", FONT_LATIN_BOLD, 50, 1790, (255, 255, 255))] if brand else [],
    )
    overlay_rgb_top, overlay_a_top = premultiply(top_overlay)
    overlay_rgb_bot, overlay_a_bot = premultiply(bottom_overlay)

    for s in slides:
        im = Image.open(s["image"]).convert("RGB")
        imgs.append(cover_crop(im, IMG_W, IMG_H))
        bgs.append(make_background(im))
        cap = text_layer([(s.get("caption", ""), FONT_BOLD, 56, 1170, (255, 255, 255))], box_at=1170)
        caps.append(premultiply(cap))

    cmd = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(out_path),
    ]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    bar_h = 10
    for f in range(total_frames):
        t = f / FPS
        frame = np.zeros((H, W, 3), dtype=np.float32)
        # اسلایدهایی که در زمان t فعال‌اند
        active = []
        for i in range(n):
            start = i * step
            if start <= t < start + seconds:
                active.append((i, (t - start) / seconds))
        weights = []
        for i, p in active:
            start = i * step
            local = t - start
            w = 1.0
            if i > 0 and local < XFADE:              # ورود با کراس‌فید
                w = local / XFADE
            if i < n - 1 and (seconds - local) < XFADE:  # خروج با کراس‌فید
                w = min(w, (seconds - local) / XFADE)
            weights.append((i, p, max(0.0, min(1.0, w))))
        wsum = sum(w for _, _, w in weights) or 1.0

        for i, p, w in weights:
            bg = bgs[i]
            fg = foreground_frame(imgs[i], style, p, i)
            layer = bg.copy()
            fy = (H - IMG_H) // 2 + 40
            layer[fy:fy + IMG_H, :, :] = fg
            # ورود زیرنویس: در ۰٫۴ ثانیهٔ اول با محو شدن
            cap_rgb, cap_a = caps[i]
            cap_op = min(1.0, (t - i * step) / 0.4) if (t - i * step) >= 0 else 0.0
            layer = over(layer, cap_rgb, cap_a, cap_op)
            frame += layer * (w / wsum)

        frame = over(frame, overlay_rgb_top, overlay_a_top)
        frame = over(frame, overlay_rgb_bot, overlay_a_bot)
        # نوار پیشرفت پایین
        filled = int(W * (t / total))
        frame[H - 60 : H - 60 + bar_h, :filled, :] = 255.0
        frame[H - 60 : H - 60 + bar_h, filled:, :] = 255.0 * 0.25

        proc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())

    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg failed")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--style", choices=["zoom", "pan", "parallax"], default="zoom")
    ap.add_argument("--no-brand", action="store_true", help="بدون متن برند پایین کادر")
    args = ap.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    if not 1 <= len(manifest["slides"]) <= 10:
        sys.exit("manifest must have 1..10 slides")
    build(manifest, args.out, args.style, brand=not args.no_brand)
    print(f"ok: {args.out} ({args.style})")


if __name__ == "__main__":
    main()

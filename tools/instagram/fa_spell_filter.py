#!/usr/bin/env python3
"""
فیلتر خودکار املای صحیح و ویرایش فارسی برای کاروسل‌ها و کپشن‌های اینستاگرام.

موارد بررسی‌شده:
1. حروف غیراستاندارد عربی (ي، ك، ة، أ، إ، ؤ، ۀ، کشیده «ـ») و نرمال‌سازی
2. فاصله و نیم‌فاصلهٔ استاندارد (ZWNJ) در واژگان پرکاربرد فارسی
3. فرهنگ غلط‌های املایی رایج (چک سخت‌گیرانه + اصلاح خودکار اختیاری)
4. اعداد لاتین سرگردان بیرون از URL/واحد فنی (kWh/m²)
5. فاصله‌های اضافی، فاصله قبل از علائم نگارشی، تکرار ناخواستهٔ کلمه
6. منع نام منابع خارجی در اینستاگرام (قانون §2.0 در RULES.md)
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

# حروف عربی ممنوع در متن فارسی استاندارد
ARABIC_CHAR_MAP = {
    "\u064a": "ی",  # ي
    "\u0649": "ی",  # ى
    "\u0643": "ک",  # ك
    "\u0629": "ه",  # ة
    "\u0623": "ا",  # أ
    "\u0625": "ا",  # إ
    "\u06c0": "هٔ",  # ۀ
    "\u0640": "",   # کشیده ـ
}

# غلط‌های املایی رایج و شکل صحیح استاندارد
COMMON_TYPOS: dict[str, str] = {
    "باسواد ی": "باسوادی",
    "رتبه بندی": "رتبه‌بندی",
    "هم استانی": "هم‌استانی",
    "هم مرز": "هم‌مرز",
    "هم‌زبانان": "هم‌زبانان",
    "پرباران ترین": "پرباران‌ترین",
    "پرجمعیت ترین": "پرجمعیت‌ترین",
    "کم جمعیت ترین": "کم‌جمعیت‌ترین",
    "پهناور ترین": "پهناورترین",
    "گرم ترین": "گرم‌ترین",
    "سرد ترین": "سردترین",
    "بزرگ ترین": "بزرگ‌ترین",
    "کوچک ترین": "کوچک‌ترین",
    "بهترین": "بهترین",  # بدون نیم‌فاصله درست است
    "کم تراکم": "کم‌تراکم",
    "پر جمعیت": "پرجمعیت",
    "رو‌به‌رشد": "روبه‌رشد",  # نیم‌فاصلهٔ اضافی بین و و ب
    "رو به رشد": "روبه‌رشد",
    "می دانید": "می‌دانید",
    "می شود": "می‌شود",
    "می کنند": "می‌کنند",
    "می کند": "می‌کند",
    "می دهد": "می‌دهد",
    "می درخشد": "می‌درخشد",
    "می سازد": "می‌سازد",
    "می رسد": "می‌رسد",
    "می رود": "می‌رود",
    "ثبت شده": "ثبت‌شده",  # فقط در کاربرد صفتی (استثنا: فعل مجهول «ثبت شده است»)
    "ساخته شده": "ساخته‌شده",
    "شناخته شده": "شناخته‌شده",
    "ارزیابی شده": "ارزیابی‌شده",
    "گزارش شده": "گزارش‌شده",
    "نشان دهنده": "نشان‌دهنده",
    "تعیین کننده": "تعیین‌کننده",
    "پنج ساله": "پنج‌ساله",
    "بی رقیب": "بی‌رقیب",
    "بی نظیر": "بی‌نظیر",
    "کم نظیر": "کم‌نظیر",
    "جمع و جور": "جمع‌وجور",
    "به طور": "به‌طور",
    "دانش آموختگان": "دانش‌آموختگان",
    "مترمربع": "متر مربع",
    "همه چیز": "همه‌چیز",
    "تاریخی ترین": "تاریخی‌ترین",
    "قدیمی ترین": "قدیمی‌ترین",
    "متمایز ترین": "متمایزترین",
    "شگفت انگیز": "شگفت‌انگیز",
    "قابل توجه": "قابل‌توجه",
    "استنان": "استان",
    "تهران‌": "تهران",
    "رنگیگ": "رنکینگ",
    "اتسان": "استان",
    "جمیعت": "جمعیت",
    "تحصلات": "تحصیلات",
    "بیکار ی": "بیکاری",
    "آزربایجان": "آذربایجان",
    "سیستن": "سیستان",
    "بلوچتسان": "بلوچستان",
    "کرمان‌شاه": "کرمانشاه",
    "خورستان": "خوزستان",
    "اصفحان": "اصفهان",
    "مرکز ی": "مرکزی",
    "جهانگ": "جهانی",
    "گیلن": "گیلان",
    "قزوبن": "قزوین",
}

# واژگانی که اگر بیرون از نیم‌فاصله/کلمه باشند بررسی می‌شوند (مثل «می » یا «نمی » قبل از فعل)
ME_PREFIX_RE = re.compile(r"(?<![\u0600-\u06FF])(?:ن?می)\s+([\u0600-\u06FF]{2,})")

# منابع خارجی ممنوع در محتوای اینستاگرام (§2.0 از RULES.md)
FORBIDDEN_EXTERNAL_SOURCES = [
    "ویکی‌پدیا",
    "ویکی پدیا",
    "wikipedia",
    "ایسنا",
    "ایرنا",
    "تسنیم",
    "خبرگزاری مهر",
    "مهرنیوز",
    "مرکز آمار",
    "سازمان هواشناسی",
    "ناسا",
    "nasa",
    "un tourism",
    "britannica",
    "بریتانیکا",
    "ایرانیکا",
    "iranica",
    "به گفتهٔ",
    "به گزارش",
    "به نقل از",
    "بر پایهٔ گزارش",
]

# عبارات مجاز دارای حروف یا اعداد لاتین
SAFE_LATIN_RE = re.compile(
    r"https?://\S+|sarzaminaryan\.ir|kWh/m²|°C|#[A-Za-z0-9_\u0600-\u06FF\u200c]+",
    re.IGNORECASE,
)


@dataclass
class LintResult:
    ok: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def add_error(self, msg: str) -> None:
        self.ok = False
        self.errors.append(msg)


def _strip_safe_tokens(text: str) -> str:
    return SAFE_LATIN_RE.sub(" ", text)


def normalize_persian(text: str) -> str:
    """نرمال‌سازی ایمن متن فارسی (حروف عربی، کشیده، فاصلهٔ اضافی، چند اصلاح نیم‌فاصلهٔ قطعی)."""
    out = text
    for bad, good in ARABIC_CHAR_MAP.items():
        out = out.replace(bad, good)
    # حذف نیم‌فاصلهٔ تکراری یا پس از «و» که نیم‌فاصله نمی‌خواهد
    out = out.replace("\u200c\u200c", "\u200c")
    out = out.replace("رو‌به‌رشد", "روبه‌رشد")
    out = out.replace("به طور", "به‌طور")
    out = out.replace("دوره پنج‌ساله", "دورهٔ پنج‌ساله")
    out = out.replace("کیلووات‌ساعت بر مترمربع", "کیلووات‌ساعت بر متر مربع")
    return out


def check_text(text: str, context: str = "text") -> LintResult:
    """بررسی سخت‌گیرانهٔ املا، نگارش، اعداد و قوانین اینستاگرام روی یک متن."""
    res = LintResult()
    if not text or not text.strip():
        return res

    # ۱. حروف عربی ممنوع
    for bad, good in ARABIC_CHAR_MAP.items():
        if bad in text:
            res.add_error(f"[{context}] حرف غیراستاندارد عربی {repr(bad)} (باید «{good}» باشد)")

    # ۲. نیم‌فاصلهٔ اضافی/تکراری یا اشتباه پس از حرف ناچسبان
    if "\u200c\u200c" in text:
        res.add_error(f"[{context}] نیم‌فاصلهٔ تکراری یافت شد")
    if re.search(r"[\s]\u200c|\u200c[\s]", text):
        res.add_error(f"[{context}] نیم‌فاصلهٔ چسبیده به فاصلهٔ معمولی یافت شد")
    if re.search(r"([ادذرزژو])\u200c", text):
        # استثنا: هٔ یا پسوندها — اما در این الگو ا/د/ذ/ر/ز/ژ/و هرگز نیازی به ZWNJ ندارند
        m = re.search(r"[\u0600-\u06FF]*[ادذرزژو]\u200c[\u0600-\u06FF]*", text)
        res.add_error(f"[{context}] نیم‌فاصلهٔ اضافی پس از حرف ناچسبان: «{m.group(0) if m else ''}»")

    # ۳. فرهنگ غلط‌های املایی و نیم‌فاصله‌های جاافتاده
    for bad, good in COMMON_TYPOS.items():
        if bad == good:
            continue
        if bad in text:
            # استثنا: فعل مجهول در پایان جمله («ثبت شده است»، «گزارش شده است») با فاصلهٔ معمولی درست است
            if bad.endswith(" شده") and re.search(rf"{re.escape(bad)}\s+(?:است|بود|بودند|و\b|که\b)", text):
                if not re.search(rf"{re.escape(bad)}(?!\s+(?:است|بود|بودند|و\b|که\b))", text):
                    continue
            res.add_error(f"[{context}] املا/نگارش نادقیق: «{bad}» ← باید «{good}» باشد")

    # ۴. «می » با فاصلهٔ معمولی
    for m in ME_PREFIX_RE.finditer(text):
        next_word = m.group(1)
        # جلوگیری از خطای کاذب در ترکیبات نادر
        if next_word not in {"توان", "گسار"}:
            res.add_error(f"[{context}] «{m.group(0)}» نیاز به نیم‌فاصله دارد (به‌جای فاصلهٔ معمولی)")

    # ۵. اعداد لاتین سرگردان
    stripped = _strip_safe_tokens(text)
    latin_nums = re.findall(r"[0-9]+", stripped)
    if latin_nums:
        res.add_error(f"[{context}] عدد انگلیسی سرگردان یافت شد: {latin_nums[:5]}")

    # ۶. فاصله قبل از علائم نگارشی یا فاصلهٔ دوگانه
    for line_no, line in enumerate(text.splitlines(), 1):
        if "  " in line:
            # اجازهٔ ۲ فاصلهٔ تزیینی در جداکنندهٔ چیپ (مثلاً «·  ») را محدود به خودِ توکن می‌کنیم
            if re.search(r"[^\s·←]\s{2,}[^\s·←]", line):
                res.warnings.append(f"[{context}:{line_no}] فاصلهٔ چندگانه در خط: {line[:50]}")
        if re.search(r"\s+[،؛!؟]", line):
            res.add_error(f"[{context}:{line_no}] فاصلهٔ اضافی قبل از علامت نگارشی: {line[:50]}")

    # ۷. تکرار ناخواستهٔ یک کلمه پشت سر هم (مثل «استان استان»)
    cleaned_words = re.findall(r"[\u0600-\u06FF\u200c]{2,}", text)
    for a, b in zip(cleaned_words, cleaned_words[1:]):
        if a == b and a not in {"بله", "کم", "تهران"}:
            # استثنا: «استان تهران (مرکز: تهران)» با علامت نگارشی جدا شده، پس اینجا نباید باشد
            if re.search(rf"(?<![\u0600-\u06FF]){re.escape(a)}\s+{re.escape(b)}(?![\u0600-\u06FF])", text):
                res.add_error(f"[{context}] تکرار ناخواستهٔ کلمه: «{a} {b}»")

    # ۸. منع منابع خارجی در اینستاگرام (§2.0 از RULES.md)
    low = text.lower()
    for src in FORBIDDEN_EXTERNAL_SOURCES:
        if src.lower() in low:
            res.add_error(f"[{context}] نام منبع خارجی ممنوع در اینستاگرام: «{src}» (طبق RULES.md فقط sarzaminaryan.ir)")

    return res


def lint_caption_file(path: Path) -> LintResult:
    return check_text(path.read_text(encoding="utf-8"), context=path.parent.name + "/" + path.name)


if __name__ == "__main__":
    import sys

    targets = [Path(p) for p in sys.argv[1:]]
    if not targets:
        targets = sorted(Path("tools/instagram/output/provinces").glob("*/کپشن.txt"))
    any_err = False
    for t in targets:
        r = lint_caption_file(t)
        status = "PASS" if r.ok else "FAIL"
        print(f"{status}  {t.parent.name}/{t.name}" + (f" ({len(r.errors)} خطا)" if r.errors else ""))
        for e in r.errors:
            print("   ERR:", e)
        for w in r.warnings:
            print("   WARN:", w)
        if not r.ok:
            any_err = True
    sys.exit(1 if any_err else 0)

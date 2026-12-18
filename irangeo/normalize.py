"""Deterministic text and slug normalization for exact-match geo lookup.

No fuzzy matching is performed here. Only lossless orthographic normalization
(Arabic-to-Persian letters, ZWNJ-to-space, diacritic stripping, digit folding,
and whitespace collapsing) plus the repository slug-suffix convention documented
in ``docs/county-slug-convention.md``.
"""

from __future__ import annotations

import re

_CHAR_MAP = str.maketrans(
    {
        "\u064a": "\u06cc",  # ي -> ی
        "\u0649": "\u06cc",  # ى -> ی
        "\u0643": "\u06a9",  # ك -> ک
        "\u0629": "\u0647",  # ة -> ه
        "\u06c0": "\u0647",  # ۀ -> ه
        "\u0623": "\u0627",  # أ -> ا
        "\u0625": "\u0627",  # إ -> ا
        "\u0671": "\u0627",  # ٱ -> ا
        "\u0624": "\u0648",  # ؤ -> و
        "\u0626": "\u06cc",  # ئ -> ی
        "\u200c": " ",       # ZWNJ -> space
        "\u200d": "",        # ZWJ -> strip
        "\u200e": "",        # LRM -> strip
        "\u200f": "",        # RLM -> strip
        "\u00a0": " ",       # NBSP -> space
        "۰": "0",
        "۱": "1",
        "۲": "2",
        "۳": "3",
        "۴": "4",
        "۵": "5",
        "۶": "6",
        "۷": "7",
        "۸": "8",
        "۹": "9",
        "٠": "0",
        "١": "1",
        "٢": "2",
        "٣": "3",
        "٤": "4",
        "٥": "5",
        "٦": "6",
        "٧": "7",
        "٨": "8",
        "٩": "9",
    }
)

# Arabic/Persian diacritics (harakat, tanwin, shadda, sukun, superscript alef, tatweel).
_DIACRITICS_RE = re.compile(r"[\u0610-\u061a\u0640\u064b-\u065f\u0670]")
_WHITESPACE_RE = re.compile(r"\s+")
_FA_PREFIX_RE = re.compile(r"^(?:استان|شهرستان)\s+")
_EN_SUFFIX_RE = re.compile(r"\s+(?:province|county)$")


def normalize_text(value: str, *, strip_prefix: bool = False) -> str:
    """Normalize a Persian or Latin geographic label for exact-match lookup.

    When ``strip_prefix`` is True, removes an explicit leading ``استان `` or
    ``شهرستان `` (or trailing `` province`` / `` county`` in English). Never
    strips partial words or performs approximate matching.
    """
    text = _DIACRITICS_RE.sub("", value.translate(_CHAR_MAP))
    text = _WHITESPACE_RE.sub(" ", text).strip().lower()
    if strip_prefix:
        text = _FA_PREFIX_RE.sub("", text)
        text = _EN_SUFFIX_RE.sub("", text)
        text = _WHITESPACE_RE.sub(" ", text).strip()
    return text


def normalize_slug(value: str) -> str:
    """Lowercase and strip surrounding whitespace from an ASCII slug."""
    return value.strip().lower()


def canonical_slug(slug: str) -> str:
    """Strip ``-city`` / ``-county`` disambiguation suffix per repo convention.

    See ``docs/county-slug-convention.md``.
    """
    cleaned = normalize_slug(slug)
    for suffix in ("-city", "-county"):
        if cleaned.endswith(suffix):
            return cleaned[: -len(suffix)]
    return cleaned


def normalize_code(value: str | int) -> str:
    """Normalize a Statistical Center of Iran numeric code (digits folded)."""
    return _WHITESPACE_RE.sub("", str(value).translate(_CHAR_MAP)).strip()

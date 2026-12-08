#!/usr/bin/env python3
"""Guard: every rebuilt county page keeps the same article shape.

The owner's rule (2026-11-15): all county pages should look like the reference
pages (تهران، مشهد، تبریز، درگز) — a readable intro, a map/neighbours section,
history, climate, economy, people, sights, staying, notables, small tips — and
the traveller-experience block is rendered by the theme, so every rebuilt page
must also have a vetted record with a non-empty field_update_note.

Owner orders of 2026-11-15: the short identity table (شناسنامهٔ کوتاه) and the
closing reader-request block (از مردم عزیز …) never come back, and from the
evening order (2.22.86) the body is EIGHT sections — climate and sights moved
into the theme's traveller block, so a new page carries neither as a body
section (legacy pages may still carry them, in order). A county without honest
content for a section skips that section (notables is the usual one).

Owner order of 2026-11-16: the body «چند نکتهٔ کوچک» (tips) section is retired —
its practical notes belong to the traveller block's own tips, so a new page
carries neither the tips heading nor its markers (old pages may keep it, in
order).

Evening orders also enforced here: a FAQ question without a solid, sourceable
answer is dropped entirely (no «no-source» phrasing anywhere — use probability
words instead), and sa_sources names wikipedia at most once.

Template-analysis orders (2026-11-16, theme 2.22.87): a new page ships with
clean numeric coordinates (Iran bounds checked; the in-page map is rendered by
the theme, never baked into post_content), the FAQ section needs at least
three valid rows, the map section tells the geography WITHOUT re-listing the
neighbour names (the identity-card chips own that), and no two parts of the
page may tell the same story (3-gram shingle Jaccard, body↔body and
body↔traveller-seed).

County-generality pass (2026-11-17, owner order «برای شهرستان‌های دیگه کارکرد
کامل‌تری داشته باشه»): the required body is the six sections every county can
honestly write; `notables` stays supported but optional, so a county whose
names cannot be verified ships without an empty heading. A page that has a map
section must carry usable coordinates — without them the theme cannot draw the
in-page map, and the page promises a map it will not show (Khorramshahr case).
The sources block is the theme's, so `sa_sources` must name at least two
distinct domains and never more than one wikipedia line.

This checks the built outbox files (not the live site) and prints one line per
problem. Exit code 1 on any violation so the batch cannot ship half-templated.

Usage: python3 replace_src/check_template.py outbox/<batch-dir> [...]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT))          # prose_guard sits in tools/wp-agent/

# The locked order comes from the single registry in template.py: adding,
# dropping or renaming a section is one edit there and nowhere else.
from template import (order_patterns, OPTIONAL_IDS, TOTAL_MAX,  # noqa: E402
                      TOTAL_MIN, WORD_BUDGET, REQUIRED_IDS)
from fa_lint import scan as fa_scan, scan_meta as fa_scan_meta  # noqa: E402
from prose_guard import check as prose_check  # noqa: E402  (نگهبان نثر — ریشه در بازنویسی ۲۲ نوامبر)
from theme_sources import is_forbidden, is_wiki  # noqa: E402

ORDER = order_patterns()

REMOVED = ("card", "request")          # still in the registry, never on a new page
LEGACY = ("climate", "sights")         # pre-2.22.86 body sections; order-checked when present
RETIRED = ("tips",)                    # owner-retired body section (2026-11-16): new pages must not carry it
# تمپلیت منتخب شهرستان (۲ آذر ۱۴۰۵): `modern` (پژوهشِ امروزِ شهرستان) اجباری است؛
# food/notables اختیاری‌اند (هرگز تیتر خالی). تنها مرجع: docs/live-site/county-selected-template.md
REQUIRED = ("intro", "map", "history", "people", "economy", "stay", "modern")
OPTIONAL = ("food", "notables")            # supported, never demanded (never an empty heading)
V3 = ("modern", "food")                    # sections of the 2026-11-23 rewrite model
ORDER = tuple((label, rx) for label, rx in ORDER if label not in REMOVED)
REMOVED_PATTERNS = tuple((label, rx) for label, rx in order_patterns() if label in REMOVED)
LEGACY_PATTERNS = tuple((label, rx) for label, rx in order_patterns() if label in LEGACY)
RETIRED_PATTERNS = tuple((label, rx) for label, rx in order_patterns() if label in RETIRED)

# Section markers written by build_section_batch.py. When present they must
# exist exactly once per live section, in registry order.
MARK_OPEN = "<!-- sa:sec:{} -->"
MARK_CLOSE = "<!-- /sa:sec:{} -->"

MIN_WORDS = 900


def strip(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html)


def words(html: str) -> int:
    return len(strip(html).split())


def shingles(text: str, n: int = 3) -> set:
    """Word 3-grams of normalized text (ZWNJ kept, punctuation dropped)."""
    toks = [t for t in re.split(r"[\s،؛.!؟:«»()\-—]+", strip(text)) if t]
    return {" ".join(toks[i:i + n]) for i in range(len(toks) - n + 1)}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if (a or b) else 0.0


def section_slice(html: str, key: str) -> str:
    """Inner HTML of one sa:sec section ('' when the page has no marker)."""
    m = re.search(
        re.escape(MARK_OPEN.format(key)) + r"(.*?)" + re.escape(MARK_CLOSE.format(key)),
        html, re.S,
    )
    return m.group(1) if m else ""


FA_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٫", "0123456789.")


def parse_coord(raw: str):
    """First float in any stored format (persian digits, «شمالی»…), or None."""
    raw = str(raw or "").translate(FA_DIGITS)
    m = re.search(r"-?\d+(?:\.\d+)?", raw)
    return float(m.group(0)) if m else None


# body↔traveller-seed overlap: the seed lives in the theme data file; the slug
# key tells which record to compare against (no record → that pair is skipped).
SEED_FILE = ROOT.parent.parent / "wp-content/themes/sarzaminaryan-child/data/county-experiences.php"  # ROOT=tools/wp-agent
SIM_THRESHOLD = 0.35


def seed_block(slug: str) -> dict:
    """Rough per-key extraction of one county record from the bundled seed."""
    if not SEED_FILE.is_file():
        return {}
    src = SEED_FILE.read_text(encoding="utf-8")
    m = re.search(r"\n\t'" + re.escape(slug) + r"' => array\(.*?\n\t\'[^']+\' => array\(", src, re.S)
    if not m:
        return {}
    blk = m.group(0)
    out = {}
    for key in ("road_quality", "access_difficulty", "parking_status",
                "local_tips", "extra_places", "people_character"):
        km = re.search(r"'" + key + r"' => '((?:[^'\\]|\\.)*)'", blk, re.S)
        if km:
            out[key] = km.group(1).replace("\\n", "\n").replace("\\'", "'")
    return out


# Which parts of the page must not tell the same story (تحلیل مالک، بخش ۲):
# body section ↔ traveller-block/identity data it could drift into.
OVERLAP_PAIRS = (
    ("tips", "seed:local_tips"),
    ("tips", "seed:extra_places"),
    ("people", "seed:people_character"),
    ("stay", "seed:road_quality"),
    ("map", "seed:access_difficulty"),
)


# صدای متن — دستور مالک ۱۴۰۵/۰۹/۱۷: نام رسانه/مقام/منبع در بدنه نمی‌آید؛
# استناد فقط در فهرست منابع پایان صفحه. سند: county-selected-template.md §۹٫۱
VOICE_BANNED = (
    ("به گفته", re.compile(r"به\s*گفتهٔ?")),
    ("به گزارش", re.compile(r"به\s*گزارش")),
    ("به معرفی", re.compile(r"به\s*معرفی\s+(?!برند|مردم|عموم|گردشگر|جهان|خود|دیگران|فرهنگ)")),
    ("بر پایهٔ گزارش/معرفی/گفته", re.compile(r"بر\s*پایهٔ\s*(?:گزارش|معرفی|گفته)")),
    ("طبق گزارش", re.compile(r"(?:طبق|بر\s*اساس)\s*گزارش")),
    ("در گزارش", re.compile(r"در\s*گزارش")),
    ("به نقل از", re.compile(r"به\s*نقل\s*از")),
    ("به روایت", re.compile(r"به\s*روایت")),
    ("به گواه", re.compile(r"به\s*گواه")),
    ("معرفی سایت", re.compile(r"معرفی\s*سایت")),
    ("همان/همین منبع", re.compile(r"(?:همان|همین)\s*(?:منبع|معرفی|گزارش|مطلب)")),
    ("نام خبرگزاری در بدنه", re.compile(r"خبرگزاری")),
    (
        "نام رسانه در بدنه",
        re.compile(
            r"(?<![\u0600-\u06FF])(?:ایسنا|ایرنا|ایمنا|ایلنا|تسنیم|تابناک|دیوارپرس|ایکنا|برنا|آفتاب\s*نیوز"
            r"|صداوسیما|باشگاه\s*خبرنگاران|جماران|اقتصاد\s*نیوز)(?![\u0600-\u06FF])"
        ),
    ),
)


def check_voice(html: str) -> list[str]:
    """جلوگیری از استناد درون‌متنی: نام رسانه/منبع در بدنه، بیرون از فهرست منابع."""
    body = re.sub(r"<[^>]+>", " ", html)
    problems: list[str] = []
    for label, rx in VOICE_BANNED:
        for m in rx.finditer(body):
            start = max(0, m.start() - 45)
            frag = re.sub(r"\s+", " ", body[start:m.end() + 55]).strip()
            problems.append(f"استناد درون‌متنی ممنوع «{label}» — «…{frag}…»")
            break
    return problems


def check_html(path: Path) -> list[str]:
    html = path.read_text(encoding="utf-8")
    problems: list[str] = []
    h2 = [strip(x).strip() for x in re.findall(r"<h2[^>]*>(.*?)</h2>", html, re.S)]
    joined = "\n".join(h2)
    if words(html) < MIN_WORDS:
        problems.append(f"only {words(html)} words (< {MIN_WORDS})")
    problems += check_voice(html)
    problems += check_budget(html)
    problems += check_markers(html)
    pos = -1
    for label, rx in ORDER:
        found = None
        for i, title in enumerate(h2):
            if i > pos and re.search(rx, title):
                found = i
                break
        if found is None:
            if label in REQUIRED:
                problems.append(f"missing or out-of-order section: {label}")
        else:
            pos = found
    # the two owner-removed sections must not come back
    for label, rx in REMOVED_PATTERNS:
        if any(re.search(rx, title) for title in h2):
            problems.append(f"owner-removed section is present: {label}")
        if MARK_OPEN.format(label) in html or MARK_CLOSE.format(label) in html:
            problems.append(f"owner-removed section has markers: {label}")
    # owner-retired body section (tips, 2026-11-16): its notes belong to the
    # traveller block; a new page must not carry the body section.
    for label, rx in RETIRED_PATTERNS:
        if any(re.search(rx, title) for title in h2):
            problems.append(f"owner-retired section is present: {label}")
        if MARK_OPEN.format(label) in html or MARK_CLOSE.format(label) in html:
            problems.append(f"owner-retired section has markers: {label}")
    # pre-2.22.86 body sections (climate, sights): legacy pages carry them WITH
    # markers and stay valid; a page carrying the H2 WITHOUT its marker was
    # hand-written after the order — that is the violation.
    for label, rx in LEGACY_PATTERNS:
        if any(re.search(rx, title) for title in h2) and MARK_OPEN.format(label) not in html:
            problems.append(f"legacy body section on a new page: {label}")
    # one link per URL rule — it is about links inside the text, not the numbered
    # citation marks (a source keeps its number wherever it is cited again).
    text_only = re.sub(r'<sup class="sa-cite">.*?</sup>', "", html, flags=re.S)
    hrefs = re.findall(r'href="([^"]+)"', text_only)
    dupes = {h for h in hrefs if hrefs.count(h) > 1}
    if dupes:
        problems.append(f"repeated links: {sorted(dupes)[:3]}")
    # Every link behind a footnote must be a source the theme will actually
    # print: its own forbidden list plus the wiki family (never rendered).
    for u in re.findall(r'<sup class="sa-cite"><a href="([^"]+)"', html):
        if is_forbidden(u):
            problems.append(f"citation to a domain the theme never renders: {u[:60]}")
            break
        if is_wiki(u):
            problems.append(f"wiki citation in the body (wikipedia belongs to sa_sources once): {u[:60]}")
            break
    # banned wording (owner rules)
    for bad in ("باید", "راستش", "به‌زودی", "در حال ساخت", "کلنگ", "اسرائیل", "اسراییل",
                "منبع معتبر", "فاقد منبع", "بدون منبع", "تأیید نمی‌شود", "تایید نمی‌شود",
                "بررسی بیشتر", "بازبینی", "منبعی یافت"):
        if bad in html:
            problems.append(f"banned wording: {bad}")
    # no-tables rule (owner order 2026-11-23): tables break the template on
    # mobile and in RTL. Not one table, pipe row or simulated column layout.
    problems += check_tables(html)
    if re.search(r"<td>https", html):
        problems.append("raw URL inside a table cell")
    # v2.22.87: the in-page map is INJECTED BY THE THEME (the_content, prio 20);
    # a baked map block in post_content means someone hardcoded it — never again.
    if 'id="sa-map"' in html or "sa-map__facade" in html:
        problems.append("map block baked into post_content (the theme injects it)")
    # فیلتر املا و نگارش فارسی (دستور مالک، ۱۶ نوامبر ۱۴۰۵): نام ماه میلادی،
    # نیم‌فاصلهٔ جاافتاده، حرف عربی، واژهٔ ممنوع — هر یافته صفحه را رد می‌کند.
    problems += [f"fa: {line}" for line in fa_scan(html)]
    # نگهبان نثر: جملهٔ تکراری/نیمه‌تکرار، الگوی ماشینی، متن پیش‌نویس، نویسهٔ غیرفارسی.
    # این گیت با ۲ آذر ۱۴۰۵ (۲۰۲۶-۱۱-۲۳) اضافه شد، چون متنِ فارسیِ بی‌غلطِ شغل ۱۳ از
    # همهٔ دروازه‌های موجود رد شد و روی سایت رفت.
    #
    # ارجاع‌های پانویس (`<sup class="sa-cite">`) پیش از سنجش حذف می‌شوند. چرا: تگ‌ها
    # برداشته می‌شوند ولی شماره‌هایشان می‌مانند و «2 1» یا «5 3» به آغاز جمله
    # می‌چسبد؛ آن‌وقت `_repeat_openers` یک الگوی ماشینی می‌بیند که ساختهٔ خودِ ابزار
    # است، نه متن. این با خط ۲۰۴ همین فایل یکسان رفتار می‌کند.
    prose_html = re.sub(r'<sup class="sa-cite">.*?</sup>', "", html, flags=re.S)
    problems += [f"prose: {line}" for line in prose_check(prose_html)["problems"]]
    # v2.22.87 boundary rule: the map section tells the geography; the neighbour
    # NAMES belong to the identity-card chips. 3+ names repeated = the old drift.
    map_html = section_slice(html, "map")
    if map_html:
        meta_path = path.with_suffix(".meta.json")
        if meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            labels = []
            for line in str(meta.get("sa_cty_neighbors") or "").splitlines():
                name = line.split(" - ")[0].strip()
                if name:
                    labels.append(name)
            hit = [n for n in labels if n in strip(map_html)]
            if len(hit) >= 3:
                problems.append(f"map section re-lists neighbour names ({hit[:3]}; the chips own them)")
    return problems


NO_TABLES = (
    (re.compile(r"<table\b", re.I), "HTML <table>"),
    (re.compile(r"<tr\b", re.I), "HTML <tr>"),
    (re.compile(r"<td\b", re.I), "HTML <td>"),
    (re.compile(r"<!--\s*wp:table", re.I), "Gutenberg table block"),
)


def check_tables(html: str) -> list[str]:
    """The no-tables rule (owner order 2026-11-23, overrides every earlier rule).

    A pipe character, a `<table>` (or `<tr>`/`<td>`), a Gutenberg table block or
    a simulated column layout (`a | b | c` with aligned spacing) breaks the
    WordPress template on mobile and in RTL. The province fact sheet, the
    attraction list and every comparison are bullets, never tables.

    Note on scope: the internal report (not published) keeps its tables; this
    guard only reads the article body that is written to the site.
    """
    problems = []
    for rx, label in NO_TABLES:
        if rx.search(html):
            problems.append(f"table in the article body ({label}); lists only")
    body = strip(html)
    if "|" in body:
        line = next(l for l in body.splitlines() if "|" in l)
        problems.append(f"pipe character in the article body — «{line.strip()[:40]}»")
    # a "column layout" simulated with runs of two-plus spaces on a short line
    for line in body.splitlines():
        t = line.strip()
        if t and len(t) < 120 and re.search(r"\S {3,}\S", t) and t.count("  ") >= 2:
            problems.append(f"simulated column layout — «{t[:40]}»")
            break
    return problems


def section_words(html: str, key: str) -> int:
    return len(strip(section_slice(html, key)).split())


def check_budget(html: str) -> list[str]:
    """Per-section word budget — selected template (`county-selected-template.md`).

    `modern` is REQUIRED by the selected template; a page that still lacks it is
    already a REQUIRED failure elsewhere, so the budget check is skipped for it
    (it is an old-shape page awaiting rewrite on the same slug).

    A section far under its floor means the page is a skeleton with a heading;
    that is reported so the rewrite is finished, never padded with filler. Over
    the ceiling is not an error — verified content always wins over a budget.
    """
    problems = []
    # `modern` is required since ۲ آذر ۱۴۰۵ (its absence is a REQUIRED failure);
    # a page that still lacks it is judged by the old shape only.
    if MARK_OPEN.format("modern") not in html:
        return problems
    for key, (low, _high) in WORD_BUDGET.items():
        n = section_words(html, key)
        if n and n < low * 0.5:
            problems.append(f"section «{key}» is only {n} words (budget {low}–{_high})")
    total = sum(section_words(html, k) for k in WORD_BUDGET)
    if total and total < TOTAL_MIN * 0.6:
        problems.append(f"body is {total} words; the selected template expects about "
                        f"at least {TOTAL_MIN} verified words (modern is free)")
    return problems


def check_markers(html: str) -> list[str]:
    """Section markers must be balanced and in registry order (unmarked pages
    are the older shape and are covered by the H2 order check alone)."""
    opens = re.findall(r"<!-- sa:sec:([a-z]+) -->", html)
    if not opens:
        return []
    ids = [label for label, _ in ORDER]
    problems = []
    for key in opens:
        if html.count(MARK_OPEN.format(key)) != 1 or html.count(MARK_CLOSE.format(key)) != 1:
            problems.append(f"section marker not paired once: {key}")
    if opens != [k for k in ids if k in opens]:
        problems.append(f"section markers out of order: {opens}")
    return problems


COUNTIES_FILE = ROOT.parent.parent / "wp-content/themes/sarzaminaryan-child/data/counties.php"  # ROOT=tools/wp-agent


def county_slugs() -> set:
    """Slugs the theme can resolve, including the legacy `-city` alias.

    `sa_county_parse_neighbor()` looks a neighbour up by slug and, when that
    fails, tries the `-city` (or de-suffixed) variant before giving up — nine
    counties carry the suffixed form in `counties.php` while their live post
    slug has no suffix (تهران، اهواز، اصفهان، …). A guard stricter than the
    renderer would refuse correct data, so both forms are accepted here.
    """
    if not COUNTIES_FILE.is_file():
        return set()
    slugs = set(re.findall(r"'slug'\s*=>\s*'([a-z0-9\-]+)'",
                           COUNTIES_FILE.read_text(encoding="utf-8")))
    aliases = set()
    for slug in slugs:
        if slug.endswith("-city"):
            aliases.add(slug[:-5])
        elif slug.endswith("-county"):
            aliases.add(slug[:-7])
        else:
            aliases.add(slug + "-city")
            aliases.add(slug + "-county")
    return slugs | aliases


FAQ_BANNED = ("منبع معتبر", "فاقد منبع", "بدون منبع", "تأیید نمی‌شود", "تایید نمی‌شود",
               "بررسی بیشتر", "بازبینی", "منبعی یافت", "مشخص نیست")


def html_of(path: Path) -> str:
    """Sibling .html of a `.meta.json` path ('' when the pair is missing)."""
    h = path.with_name(path.name.replace(".meta.json", ".html"))
    return h.read_text(encoding="utf-8") if h.exists() else ""


def wikipedia_lines(meta: dict) -> list[str]:
    """Count bibliographic entries, not image credits or JSON-LD identities."""
    lines = []
    for line in str(meta.get("sa_sources") or "").splitlines():
        for url in re.findall(r"https?://[^\s|]+", line, re.I):
            host = (urlsplit(url).hostname or "").lower().rstrip(".")
            if host == "wikipedia.org" or host.endswith(".wikipedia.org"):
                lines.append(line)
                break
    return lines


def check_meta(path: Path) -> list[str]:
    meta = json.loads(path.read_text(encoding="utf-8"))
    need = ["sa_cty_neighbors", "sa_cty_climate", "sa_cty_best_time", "sa_cty_language",
            "sa_cty_livelihood", "sa_faq", "sa_sources"]
    problems = [f"meta missing {k}" for k in need if not str(meta.get(k) or "").strip()]
    # owner rule: a FAQ question without a solid answer is dropped, and no
    # answer ever talks about missing sources — probability words instead
    try:
        faq = json.loads(meta.get("sa_faq") or "[]")
    except (ValueError, TypeError):
        faq = []
    for row in faq if isinstance(faq, list) else []:
        blob = str(row.get("q", "")) + " " + str(row.get("a", ""))
        for bad in FAQ_BANNED:
            if bad in blob:
                problems.append(f"faq wording: {bad}")
                break
    # v2.22.87 (تحلیل مالک): بخش FAQ با کمتر از ۳ پرسش معتبر اصلاً بخش نیست.
    if isinstance(faq, list) and 0 < len(faq) < 3:
        problems.append(f"faq has only {len(faq)} valid rows (< 3 → drop the section)")
    # 2026-11-17: one wikipedia line is the rule, but a page carried only by
    # wikipedia is not sourced at all — two distinct domains minimum.
    src_lines = [l for l in str(meta.get("sa_sources") or "").splitlines() if l.strip()]
    domains = set()
    for line in src_lines:
        for part in line.split("|"):
            m = re.match(r"\s*https?://(?:www\.)?([^/]+)", part)
            if m:
                domains.add(m.group(1).lower())
    if src_lines and len(domains) < 2:
        problems.append(f"sa_sources rests on {len(domains)} domain(s); needs 2+ independent ones")
    # Neighbour lines are «slug - جهت»: a chip asks the theme for /city/<slug>/,
    # so a slug that does not exist in the theme's county table is a dead chip.
    known = county_slugs()
    if known:
        unknown = [l.split(" - ")[0].strip() for l in str(meta.get("sa_cty_neighbors") or "").splitlines()
                   if " - " in l and l.split(" - ")[0].strip() and l.split(" - ")[0].strip() not in known]
        if unknown:
            problems.append(f"neighbour slugs the theme does not know: {unknown}")
    # owner rule: wikipedia named at most once in sa_sources (never rendered)
    wiki_lines = wikipedia_lines(meta)
    if len(wiki_lines) > 1:
        problems.append(f"sa_sources names wikipedia {len(wiki_lines)} times (max 1)")
    # owner order 2026-11-26 (سخت‌گیرانه): ویکی‌پدیا فقط یک خط، و تنها وقتی که منبع رسمی
    # برای جمعیت یا مساحت نیست. اگر خط ویکی هست ولی مرکز آمار/فرمانداری هم در فهرست است،
    # یعنی عدد را می‌شد از منبع رسمی گرفت و خط ویکی زائد است.
    official = ("amar.org.ir", "ostan-", "farmandari", "mashhad.ir", "shahrdari",
                "iribnews", "irna.ir", "mehrnews", "isna.ir", "imna.ir")
    has_official = any(d in (meta.get("sa_sources") or "") for d in official)
    if wiki_lines and has_official:  # sa_sources only; sa_schema_sameas is JSON-LD, not a source
        problems.append("sa_sources carries a wikipedia line while an official source is "
                        "present — wikipedia is only for population/area with no official source")
    # v2.22.87: clean numeric coordinates are part of the master template (the
    # theme renders the in-page map + geo JSON-LD from them).
    lat = parse_coord(str(meta.get("lat") or meta.get("sa_city_latitude") or ""))
    lng = parse_coord(str(meta.get("lng") or meta.get("sa_city_longitude") or ""))
    has_map = bool(section_slice(html_of(path), "map")) if path.with_suffix(".html").exists() else False
    if lat is None or lng is None:
        # only a page that claims a map needs coordinates; a county with none on
        # record is «incomplete», and this line is how it gets reported.
        problems.append("no usable coordinates (lat/lng)" + (" — the map section cannot render" if has_map else ""))
    elif not (25 <= lat <= 40 and 44 <= lng <= 63.8):
        problems.append(f"coordinates outside Iran: {lat}, {lng}")
    zoom = str(meta.get("sa_map_zoom") or "").strip()
    if zoom and not (8 <= int(float(zoom)) <= 13):
        problems.append(f"zoom out of range 8..13: {zoom}")
    # دستهٔ ۹ (۱۴۰۵/۰۸/۲۷): شناسنامه فاصله را با `preg_replace('/[^\d]/','')` می‌خواند و
    # بعد `sa_number()` می‌زند؛ یعنی مقدار بازه‌ای «۲۵ تا ۳۰ کیلومتر تا اردبیل» روی صفحهٔ
    # زنده «فاصله تا مرکز استان: ۲٬۵۳۰ کیلومتر» چاپ می‌شد. این فیلد یا رقم خالص است یا
    # خالی — تقریب و بازه جای خودشان در متن بدنه است، نه در کارت عددی.
    for key in ("distance_to_capital_km", "sa_cty_distance_center"):
        raw = str(meta.get(key) or "").strip()
        if raw and not raw.translate(FA_DIGITS).isdigit():
            problems.append(f"{key} must be plain digits or empty; the identity card strips "
                            f"every other character and would print «{raw}» as one number")
    # فیلتر املا/نگارش روی متن‌های نمایشی متا (سوالات، منابع، توضیح‌ها)
    problems += [f"fa meta: {line}" for line in fa_scan_meta(meta)]
    # v2.22.87: arabic yeh/kaf leak into display text via copy-paste from wiki.
    for key, val in meta.items():
        if isinstance(val, str) and ("ي" in val or "ك" in val):
            problems.append(f"arabic yeh/kaf in meta {key}")
            break
    return problems


def check_overlap(html_path: Path, meta_path) -> list[str]:
    """No two parts of the page may tell the same story (تحلیل مالک، بخش ۲).

    Body↔body pairs drift when a section repeats another; body↔seed pairs when
    the article copies the traveller block (tips↔local_tips is the classic).
    3-gram shingle Jaccard must stay under SIM_THRESHOLD.
    """
    html = html_path.read_text(encoding="utf-8")
    problems = []
    sections = {k: section_slice(html, k) for k in ("map", "people", "stay", "tips", "history", "economy")}
    body_pairs = (("map", "people"), ("map", "stay"), ("people", "economy"), ("stay", "tips"), ("history", "people"))
    for a, b in body_pairs:
        if sections[a] and sections[b]:
            sim = jaccard(shingles(sections[a]), shingles(sections[b]))
            if sim >= SIM_THRESHOLD:
                problems.append(f"sections tell the same story: {a}↔{b} = {sim:.2f}")
    if meta_path is None:
        return problems
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    slug = str(meta.get("slug") or html_path.stem.rsplit("-", 1)[0])
    seed = seed_block(slug)
    for body_key, seed_ref in OVERLAP_PAIRS:
        seed_key = seed_ref.split(":", 1)[1]
        if sections.get(body_key) and seed.get(seed_key):
            sim = jaccard(shingles(sections[body_key]), shingles(seed[seed_key]))
            if sim >= SIM_THRESHOLD:
                problems.append(f"body {body_key} copies the traveller block ({seed_key}) = {sim:.2f}")
    return problems


def main(argv: list[str]) -> int:
    dirs = [Path(a).resolve() for a in argv[1:]] or sorted((ROOT / "outbox").glob("*-replace-*"))
    total = 0
    bad = 0
    stage_wiki = []
    for d in dict.fromkeys(dirs):
        for html in sorted(d.glob("*.html")):
            total += 1
            problems = check_html(html)
            meta = html.with_suffix(".meta.json")
            if meta.exists():
                problems += check_meta(meta)
                stage_wiki += [html.stem] * len(wikipedia_lines(json.loads(meta.read_text(encoding="utf-8"))))
            else:
                problems.append("no .meta.json")
            problems += check_overlap(html, meta if meta.exists() else None)
            if problems:
                bad += 1
                print(f"FAIL {html.relative_to(ROOT)}")
                for p in problems:
                    print(f"      - {p}")
            else:
                print(f"OK   {html.relative_to(ROOT)}")
    print(f"\n{total - bad}/{total} pages conform to the county template")
    # Explicit directories are one editorial stage. With no arguments this is
    # a historical archive scan, not a new publication stage.
    if argv[1:]:
        print(f"Stage Wikipedia sources: {len(stage_wiki)} (target 0; maximum 1)")
    if argv[1:] and len(stage_wiki) > 1:
        print(f"FAIL stage: {len(stage_wiki)} Wikipedia source entries (max 1 across all pages): {stage_wiki}")
        return 1
    return 1 if bad or not total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

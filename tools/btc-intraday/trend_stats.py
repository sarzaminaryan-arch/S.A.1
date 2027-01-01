#!/usr/bin/env python3
"""آمار رفتاری روند در تایم‌فریم یک‌ساعته: عمق برگشت، ادامهٔ روند و اعتبار شکست.

پرسش مالک: در نمودار یک‌ساعته، هر روند صعودی معمولاً چند درصد برگشت می‌خورد و
دوباره ادامه می‌دهد؟ تا چه عمق برگشتی می‌توان به ادامهٔ روند اعتماد کرد؟ بعد از
شکست کف، چند درصد مواقع روند واقعاً برمی‌گردد و چند درصد فقط فیک‌اوت است؟

روش (دو لایه، تا نتیجه به انتخاب آستانه حساس نباشد):
  **لایهٔ ۱ — روند (θ_struct، پیش‌فرض ۳٪):** زیگزاگ آستانه‌ای روی ۱-ساعته؛ پیوت
  وقتی تأیید می‌شود که قیمت حداقل θ_struct درصد از سقف/کف در حال شکل‌گیری برگردد.
  پاهای متناوب ساخته می‌شوند و «روند» = زنجیرهٔ سقف‌ها و کف‌های بالارونده (یا پایین‌رونده).

  **لایهٔ ۲ — برگشت‌های درون‌روندی (θ_micro، پیش‌فرض ۰٫۸٪):** داخل هر پای روند،
  زیگزاگ ریز اجرا می‌شود و هر برگشت (micro counter-leg) یک «رویداد» است:
    عمق = (سقفِ قبل از برگشت − کف برگشت) ÷ (سقفِ قبل از برگشت − کفِ روند) × ۱۰۰
    ادامه = پس از کف برگشت، سقف قبلی زودتر فتح شد یا کفِ پایین‌تر؟
  با این کار توزیع عمق برگشت، «سنسور» نمی‌شود (برخلاف اندازه‌گیری با پای بعدی).

  **لایهٔ ۳ — شکست ساختار:** در روند صعودی، اولین کندلی که زیر آخرین کف بالارونده
  ببندد. عمق شکست با ATR سنجیده می‌شود و سرنوشت آن (بازپس‌گیری = فیک‌اوت، سقف
  تازه = ادامه، افت بیش از ۲ ATR = تأیید برگشت) در جدول می‌آید.

همهٔ اعداد با شمار نمونه گزارش می‌شوند و تحلیل حساسیت θ هم محاسبه می‌شود.
خروجی: گزارش مارک‌داون فارسی + JSON + نمودار PNG.

اجرا:
    python3 tools/btc-intraday/trend_stats.py --tf 1h --struct 3 --micro 0.8
"""

from __future__ import annotations

import argparse
import json
import statistics as st
import sys
import time
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import analysis as A  # noqa: E402
import btclib as B  # noqa: E402

DEPTH_EDGES = [0, 20, 30, 40, 50, 61.8, 75, 100, 1000]
DEPTH_NAMES = {
    0: "۰–۲۰٪",
    20: "۲۰–۳۰٪",
    30: "۳۰–۴۰٪",
    40: "۴۰–۵۰٪",
    50: "۵۰–۶۱٫۸٪",
    61.8: "۶۱٫۸–۷۵٪",
    75: "۷۵–۱۰۰٪",
    100: "بیش از ۱۰۰٪",
}
BREAK_EDGES = [(0, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 99.0)]


# --------------------------------------------------------------------------- #
# لایهٔ ۱: زیگزاگ و پاهای روند
# --------------------------------------------------------------------------- #
@dataclass(slots=True)
class Pivot:
    i: int
    price: float
    kind: str  # "high" | "low"


def zigzag(highs: list[float], lows: list[float], theta_pct: float) -> list[Pivot]:
    """پیوت‌های متناوب سقف/کف با آستانهٔ برگشت θ درصد (بدون نگاه به آینده)."""
    n = len(highs)
    if n < 3:
        return []
    theta = theta_pct / 100.0
    piv: list[Pivot] = []
    direction = 0
    hi_i = lo_i = 0
    hi, lo = highs[0], lows[0]
    for i in range(1, n):
        if direction == 0:
            if highs[i] > hi:
                hi_i, hi = i, highs[i]
            if lows[i] < lo:
                lo_i, lo = i, lows[i]
            if hi_i > lo_i and hi >= lo * (1 + theta):
                piv.append(Pivot(lo_i, lo, "low"))
                direction = 1
                hi_i, hi = i, highs[i]
            elif lo_i > hi_i and lo <= hi * (1 - theta):
                piv.append(Pivot(hi_i, hi, "high"))
                direction = -1
                lo_i, lo = i, lows[i]
            continue
        if direction > 0:
            if highs[i] >= hi:
                hi_i, hi = i, highs[i]
            if lows[i] <= hi * (1 - theta):
                piv.append(Pivot(hi_i, hi, "high"))
                direction = -1
                lo_i, lo = i, lows[i]
        else:
            if lows[i] <= lo:
                lo_i, lo = i, lows[i]
            if highs[i] >= lo * (1 + theta):
                piv.append(Pivot(lo_i, lo, "low"))
                direction = 1
                hi_i, hi = i, highs[i]
    return piv


@dataclass(slots=True)
class Leg:
    kind: str
    i0: int
    i1: int
    p0: float
    p1: float

    @property
    def size_pct(self) -> float:
        return 100 * abs(self.p1 / self.p0 - 1)

    @property
    def bars(self) -> int:
        return self.i1 - self.i0


def legs_from_pivots(piv: list[Pivot]) -> list[Leg]:
    out: list[Leg] = []
    for a, b in zip(piv, piv[1:]):
        if a.kind == b.kind:
            continue
        out.append(Leg("up" if b.price > a.price else "down", a.i, b.i, a.price, b.price))
    return out


def trends(piv: list[Pivot]) -> list[dict]:
    """زنجیره‌های هم‌جهت: تا وقتی سقف‌ها و کف‌ها هم‌جهت بالا (یا پایین) می‌روند."""
    out: list[dict] = []
    i = 0
    while i + 2 < len(piv):
        start = piv[i]
        if start.kind != "low":
            i += 1
            continue
        # روند صعودی: کف‌های بالارونده و سقف‌های بالارونده
        j = i
        legs = 0
        last_low = start.price
        last_high = None
        while j + 2 < len(piv):
            low, high = piv[j], piv[j + 1]
            if low.kind != "low" or high.kind != "high":
                break
            if low.price < last_low:
                break
            if last_high is not None and high.price <= last_high:
                break
            last_low, last_high = low.price, high.price
            legs += 1
            j += 2
        if legs >= 2:
            out.append(
                {
                    "kind": "up",
                    "start_i": start.i,
                    "end_i": piv[j - 1].i,
                    "low": start.price,
                    "high": piv[j - 1].price,
                    "legs": legs,
                    "size_pct": 100 * (piv[j - 1].price / start.price - 1),
                }
            )
            i = j - 1
            continue
        i += 1

    i = 0
    while i + 2 < len(piv):
        start = piv[i]
        if start.kind != "high":
            i += 1
            continue
        j = i
        legs = 0
        last_high = start.price
        last_low = None
        while j + 2 < len(piv):
            high, low = piv[j], piv[j + 1]
            if high.kind != "high" or low.kind != "low":
                break
            if high.price > last_high:
                break
            if last_low is not None and low.price >= last_low:
                break
            last_high, last_low = high.price, low.price
            legs += 1
            j += 2
        if legs >= 2:
            out.append(
                {
                    "kind": "down",
                    "start_i": start.i,
                    "end_i": piv[j - 1].i,
                    "high": start.price,
                    "low": piv[j - 1].price,
                    "legs": legs,
                    "size_pct": 100 * (1 - piv[j - 1].price / start.price),
                }
            )
            i = j - 1
            continue
        i += 1
    out.sort(key=lambda d: d["start_i"])
    return out


# --------------------------------------------------------------------------- #
# لایهٔ ۲: برگشت‌های درون‌روندی
# --------------------------------------------------------------------------- #
def pullback_events(
    highs: list[float], lows: list[float], trend: dict, theta_micro: float
) -> list[dict]:
    """برگشت‌های ریز درون روند: عمق + مسابقهٔ «سقف تازه» در برابر «شکست ساختار».

    عمق نسبت به صعودِ انباشتهٔ همان روند سنجیده می‌شود؛ «ادامه» یعنی پس از کف برگشت،
    سقف قبلی زودتر از شکستن آخرین کف بالارونده (سطح ساختار) فتح شود. این تعریف
    دوسویه است و به برچسب‌گذاری روند وابسته نیست.
    """
    i0, i1 = trend["start_i"], trend["end_i"]
    up = trend["kind"] == "up"
    base = trend["low"] if up else trend["high"]
    piv = zigzag(highs[i0 : i1 + 1], lows[i0 : i1 + 1], theta_micro)
    n = len(highs)
    events: list[dict] = []
    last_low = base if up else base
    last_high = base
    for a, b in zip(piv, piv[1:]):
        if up:
            if a.kind == "low":
                last_low = a.price
                continue
            if b.kind != "low":
                continue
            structure = last_low  # آخرین کف بالارونده
            advance = a.price - base
            if advance <= 0:
                continue
            depth = 100 * (a.price - b.price) / advance
            a_i, b_i = i0 + a.i, i0 + b.i
            cont = None
            for k in range(b_i + 1, min(b_i + 400, n)):
                if highs[k] > a.price:
                    cont = True
                    break
                if lows[k] < structure:
                    cont = False
                    break
        else:
            if a.kind == "high":
                last_high = a.price
                continue
            if b.kind != "high":
                continue
            structure = last_high  # آخرین سقف پایین‌رونده
            advance = base - a.price
            if advance <= 0:
                continue
            depth = 100 * (b.price - a.price) / advance
            a_i, b_i = i0 + a.i, i0 + b.i
            cont = None
            for k in range(b_i + 1, min(b_i + 400, n)):
                if lows[k] < a.price:
                    cont = True
                    break
                if highs[k] > structure:
                    cont = False
                    break
        if cont is None:
            continue
        events.append(
            {
                "trend": trend["kind"],
                "a_i": a_i,
                "b_i": b_i,
                "depth": depth,
                "continued": cont,
                "abs_move_pct": 100 * abs(a.price - b.price) / a.price,
            }
        )
    return events


def depth_table(events: list[dict]) -> list[dict]:
    rows = []
    for lo, hi in zip(DEPTH_EDGES, DEPTH_EDGES[1:]):
        sub = [e for e in events if lo <= e["depth"] < hi]
        if not sub:
            continue
        cont = sum(1 for e in sub if e["continued"])
        rows.append(
            {
                "bucket": DEPTH_NAMES.get(lo, f"{lo}–{hi}"),
                "from": lo,
                "n": len(sub),
                "continued": cont,
                "continue_pct": round(100 * cont / len(sub), 1),
            }
        )
    return rows


def survival_curve(events: list[dict]) -> list[dict]:
    """درصد برگشت‌هایی که «تا این عمق» هنوز ادامه داده‌اند."""
    out = []
    for level in (10, 20, 30, 40, 50, 61.8, 75, 90, 100):
        sub = [e for e in events if e["depth"] >= level]  # فقط آن‌هایی که تا این عمق رسیدند
        if not sub:
            continue
        cont = sum(1 for e in sub if e["continued"])
        out.append({"level": level, "n": len(sub), "continue_pct": round(100 * cont / len(sub), 1)})
    return out


# --------------------------------------------------------------------------- #
# لایهٔ ۳: شکست ساختار در بستر روند
# --------------------------------------------------------------------------- #
def structure_breaks(c: B.Candles, atr: list[float | None], piv: list[Pivot]) -> list[dict]:
    """شکست هر کف بالارونده / سقف پایین‌رونده در پیوت‌های اصلی و سرنوشتش."""
    n = len(c.c)
    out: list[dict] = []
    lows = [p for p in piv if p.kind == "low"]
    highs = [p for p in piv if p.kind == "high"]

    def fate(brk: int, level: float, up: bool, ref: float) -> dict:
        a = atr[brk] or 1.0
        depth = ((level - min(c.l[brk : brk + 5])) / a) if up else ((max(c.h[brk : brk + 5]) - level) / a)
        reclaim = None
        for j in range(brk + 1, min(brk + 21, n)):
            if (up and c.c[j] > level) or (not up and c.c[j] < level):
                reclaim = j - brk
                break
        new_extreme = None
        for j in range(brk + 1, min(brk + 61, n)):
            if (up and c.h[j] > ref) or (not up and c.l[j] < ref):
                new_extreme = j - brk
                break
        worse = False
        for j in range(brk + 1, min(brk + 21, n)):
            if (up and c.l[j] < level - 2 * a) or (not up and c.h[j] > level + 2 * a):
                worse = True
                break
        return {"depth_atr": round(depth, 2), "reclaim_bars": reclaim, "new_extreme_bars": new_extreme, "worse_2atr": worse}

    for prev, cur in zip(lows, lows[1:]):
        if cur.price >= prev.price:
            continue  # هنوز کف بالارونده است
        brk = None
        for i in range(prev.i + 1, min(cur.i + 1, n)):
            if c.c[i] < prev.price:
                brk = i
                break
        if brk is None:
            brk = cur.i
        ref = max((p.price for p in highs if prev.i <= p.i <= brk), default=prev.price)
        out.append({"kind": "up", "time": c.t[brk], "level": prev.price, **fate(brk, prev.price, True, ref)})

    for prev, cur in zip(highs, highs[1:]):
        if cur.price <= prev.price:
            continue
        brk = None
        for i in range(prev.i + 1, min(cur.i + 1, n)):
            if c.c[i] > prev.price:
                brk = i
                break
        if brk is None:
            brk = cur.i
        ref = min((p.price for p in lows if prev.i <= p.i <= brk), default=prev.price)
        out.append({"kind": "down", "time": c.t[brk], "level": prev.price, **fate(brk, prev.price, False, ref)})
    return out


def post_break_stats(items: list[dict]) -> dict:
    """بعد از شکست: اگر کف/سقف بازپس‌گیری شد (فیک‌اوت)، چقدر احتمال ادامهٔ روند هست؟"""
    if not items:
        return {"n": 0}
    rec = [x for x in items if x["reclaim_bars"] is not None]
    no = [x for x in items if x["reclaim_bars"] is None]
    def pct_new(sub):
        return round(100 * sum(1 for x in sub if x["new_extreme_bars"] is not None) / len(sub), 1) if sub else None
    return {
        "n": len(items),
        "reclaimed_n": len(rec),
        "reclaimed_new_extreme_pct": pct_new(rec),
        "not_reclaimed_n": len(no),
        "not_reclaimed_new_extreme_pct": pct_new(no),
        "not_reclaimed_worse_pct": round(100 * sum(1 for x in no if x["worse_2atr"]) / len(no), 1) if no else None,
    }


def break_table(items: list[dict]) -> dict:
    def agg(sub: list[dict]) -> dict:
        n = len(sub)
        if not n:
            return {"n": 0}
        reclaims = [x["reclaim_bars"] for x in sub if x["reclaim_bars"] is not None]
        return {
            "n": n,
            "reclaim_pct": round(100 * len(reclaims) / n, 1),
            "reclaim_median_bars": st.median(reclaims) if reclaims else None,
            "new_extreme_pct": round(100 * sum(1 for x in sub if x["new_extreme_bars"] is not None) / n, 1),
            "worse_pct": round(100 * sum(1 for x in sub if x["worse_2atr"]) / n, 1),
        }

    rows = []
    for lo, hi in BREAK_EDGES:
        sub = [x for x in items if lo <= x["depth_atr"] < hi]
        if not sub:
            continue
        rows.append({"range": f"{lo}–{hi}", **agg(sub)})
    return {"all": agg(items), "by_depth": rows}


# --------------------------------------------------------------------------- #
# جمع‌بندی
# --------------------------------------------------------------------------- #
def summarize(vals: list[float]) -> dict:
    vals = [v for v in vals if v is not None]
    if not vals:
        return {"n": 0}
    s = sorted(vals)

    def q(p: float) -> float:
        k = (len(s) - 1) * p
        lo, hi = int(k), min(int(k) + 1, len(s) - 1)
        return s[lo] + (s[hi] - s[lo]) * (k - lo)

    return {
        "n": len(s),
        "median": round(st.median(s), 1),
        "mean": round(st.fmean(s), 1),
        "p25": round(q(0.25), 1),
        "p75": round(q(0.75), 1),
        "p90": round(q(0.90), 1),
        "min": round(min(s), 1),
        "max": round(max(s), 1),
    }


def analyze(c: B.Candles, theta_struct: float, theta_micro: float) -> dict:
    atr = B.atr(c.h, c.l, c.c, 14)
    piv = zigzag(c.h, c.l, theta_struct)
    leg_list = legs_from_pivots(piv)
    trend_list = trends(piv)

    events: list[dict] = []
    for tr in trend_list:
        events.extend(pullback_events(c.h, c.l, tr, theta_micro))

    up_events = [e for e in events if e["trend"] == "up"]
    dn_events = [e for e in events if e["trend"] == "down"]

    breaks = structure_breaks(c, atr, piv)
    up_breaks = [b for b in breaks if b["kind"] == "up"]
    dn_breaks = [b for b in breaks if b["kind"] == "down"]

    up_trends = [t for t in trend_list if t["kind"] == "up"]
    dn_trends = [t for t in trend_list if t["kind"] == "down"]

    return {
        "tf": c.tf,
        "params": {"theta_struct": theta_struct, "theta_micro": theta_micro},
        "bars": len(c),
        "range": {"start": A.clock(c.t[0]), "end": A.clock(c.t[-1])},
        "pivots": len(piv),
        "legs": {"total": len(leg_list), "up": sum(1 for l in leg_list if l.kind == "up"), "down": sum(1 for l in leg_list if l.kind == "down")},
        "leg_size_pct": {
            "up": summarize([l.size_pct for l in leg_list if l.kind == "up"]),
            "down": summarize([l.size_pct for l in leg_list if l.kind == "down"]),
        },
        "leg_bars": {
            "up": summarize([float(l.bars) for l in leg_list if l.kind == "up"]),
            "down": summarize([float(l.bars) for l in leg_list if l.kind == "down"]),
        },
        "trends": {
            "count": len(trend_list),
            "up": len(up_trends),
            "down": len(dn_trends),
            "up_size_pct": summarize([t["size_pct"] for t in up_trends]),
            "down_size_pct": summarize([t["size_pct"] for t in dn_trends]),
            "up_legs_per_trend": summarize([float(t["legs"]) for t in up_trends]),
            "down_legs_per_trend": summarize([float(t["legs"]) for t in dn_trends]),
        },
        "pullbacks": {
            "total": len(events),
            "up": {
                "n": len(up_events),
                "depth": summarize([e["depth"] for e in up_events]),
                "continued": sum(1 for e in up_events if e["continued"]),
                "continue_pct": round(100 * sum(1 for e in up_events if e["continued"]) / len(up_events), 1) if up_events else None,
                "table": depth_table(up_events),
                "survival": survival_curve(up_events),
            },
            "down": {
                "n": len(dn_events),
                "depth": summarize([e["depth"] for e in dn_events]),
                "continued": sum(1 for e in dn_events if e["continued"]),
                "continue_pct": round(100 * sum(1 for e in dn_events if e["continued"]) / len(dn_events), 1) if dn_events else None,
                "table": depth_table(dn_events),
                "survival": survival_curve(dn_events),
            },
            "all_table": depth_table(events),
            "all_survival": survival_curve(events),
            "all_depth": summarize([e["depth"] for e in events]),
        },
        "breaks": {
            "up": break_table(up_breaks),
            "down": break_table(dn_breaks),
            "up_post": post_break_stats(up_breaks),
            "down_post": post_break_stats(dn_breaks),
            "up_list": up_breaks,
            "down_list": dn_breaks,
        },
        "events_raw": events,
    }


# --------------------------------------------------------------------------- #
# گزارش فارسی
# --------------------------------------------------------------------------- #
def to_markdown(r: dict, sens: list[dict] | None = None) -> str:
    p = r["params"]
    L = [
        "# آمار روند یک‌ساعته BTCUSDT — برگشت، ادامه و اعتبار شکست",
        "",
        f"> بازه: **{r['range']['start']}** تا **{r['range']['end']}** · {r['bars']:,} کندل ۱ ساعته · "
        f"آستانهٔ روند **{p['theta_struct']}٪** · آستانهٔ برگشت ریز **{p['theta_micro']}٪**",
        "",
        f"- پاهای روند: {r['legs']['total']} ({r['legs']['up']} صعودی / {r['legs']['down']} نزولی)",
        f"- روندهای شناسایی‌شده: {r['trends']['count']} ({r['trends']['up']} صعودی / {r['trends']['down']} نزولی)",
        f"- رویدادهای برگشت درون‌روندی: {r['pullbacks']['total']}",
        "",
        "## ۱. اندازهٔ روند و پاها",
        "",
        "| سنجه | صعودی | نزولی |",
        "|---|---|---|",
        f"| میانهٔ اندازهٔ پا | {r['leg_size_pct']['up'].get('median')}٪ | {r['leg_size_pct']['down'].get('median')}٪ |",
        f"| میانگین اندازهٔ پا | {r['leg_size_pct']['up'].get('mean')}٪ | {r['leg_size_pct']['down'].get('mean')}٪ |",
        f"| میانهٔ مدت پا | {r['leg_bars']['up'].get('median')} کندل | {r['leg_bars']['down'].get('median')} کندل |",
        f"| میانهٔ اندازهٔ روند | {r['trends']['up_size_pct'].get('median')}٪ | {r['trends']['down_size_pct'].get('median')}٪ |",
        f"| میانهٔ تعداد پا در روند | {r['trends']['up_legs_per_trend'].get('median')} | {r['trends']['down_legs_per_trend'].get('median')} |",
        "",
        "## ۲. برگشت‌های درون‌روندی چقدر عمق دارند؟",
        "",
        f"- میانهٔ عمق برگشت (همهٔ رویدادها، نسبت به صعود/ریزش انباشته): **{r['pullbacks']['all_depth'].get('median')}٪** · "
        f"چارک ۷۵٪: {r['pullbacks']['all_depth'].get('p75')}٪ · صدک ۹۰: {r['pullbacks']['all_depth'].get('p90')}٪",
        f"- روند صعودی: میانه {r['pullbacks']['up']['depth'].get('median')}٪ · نرخ ادامه **{r['pullbacks']['up']['continue_pct']}٪** از {r['pullbacks']['up']['n']} رویداد",
        f"- روند نزولی: میانه {r['pullbacks']['down']['depth'].get('median')}٪ · نرخ ادامه **{r['pullbacks']['down']['continue_pct']}٪** از {r['pullbacks']['down']['n']} رویداد",
        "",
        "### ۲.۱ احتمال ادامه، به‌شرط عمق برگشت",
        "",
        "| عمق برگشت | نمونه | ادامه داد | نرخ ادامه |",
        "|---|---|---|---|",
    ]
    for row in r["pullbacks"]["all_table"]:
        star = "*" if row["n"] < 15 else ""
        L.append(f"| {row['bucket']} | {row['n']} | {row['continued']} | **{row['continue_pct']}٪**{star} |")
    L += [
        "",
        "### ۲.۲ منحنی بقا: اگر برگشت تا این سطح برسد، چند درصد روند ادامه می‌دهد؟",
        "",
        "| عمق برگشت | نمونه | نرخ ادامه |",
        "|---|---|---|",
    ]
    for row in r["pullbacks"]["all_survival"]:
        star = "*" if row["n"] < 15 else ""
        L.append(f"| {row['level']}٪ | {row['n']} | **{row['continue_pct']}٪**{star} |")

    L += [
        "",
        "## ۳. اعتبار شکست ساختار (واقعی یا فیک‌اوت؟)",
        "",
        f"### شکست کف در روند صعودی — {r['breaks']['up']['all'].get('n')} نمونه",
        "",
        f"- بازگشت بالای کف شکسته در ۲۰ کندل (فیک‌اوت): **{r['breaks']['up']['all'].get('reclaim_pct')}٪** "
        f"(میانه {r['breaks']['up']['all'].get('reclaim_median_bars')} کندل)",
        f"- سقف تازه در ۶۰ کندل (ادامهٔ روند): {r['breaks']['up']['all'].get('new_extreme_pct')}٪",
        f"- افت بیش از ۲ ATR (تأیید برگشت): {r['breaks']['up']['all'].get('worse_pct')}٪",
        "",
        "| عمق شکست (ATR) | نمونه | بازگشت بالای کف | میانهٔ کندل | سقف تازه | افت >۲ATR |",
        "|---|---|---|---|---|---|",
    ]
    for row in r["breaks"]["up"]["by_depth"]:
        star = "*" if row["n"] < 10 else ""
        L.append(
            f"| {row['range']} | {row['n']}{star} | **{row['reclaim_pct']}٪** | {row['reclaim_median_bars'] or '—'} | "
            f"{row['new_extreme_pct']}٪ | {row['worse_pct']}٪ |"
        )
    L += [
        "",
        f"### شکست سقف در روند نزولی — {r['breaks']['down']['all'].get('n')} نمونه",
        "",
        f"- بازگشت زیر سقف شکسته (فیک‌اوت): **{r['breaks']['down']['all'].get('reclaim_pct')}٪** · "
        f"کف تازه: {r['breaks']['down']['all'].get('new_extreme_pct')}٪ · صعود بیش از ۲ ATR: {r['breaks']['down']['all'].get('worse_pct')}٪",
        "",
        "| عمق شکست (ATR) | نمونه | بازگشت زیر سقف | کف تازه | صعود >۲ATR |",
        "|---|---|---|---|---|",
    ]
    for row in r["breaks"]["down"]["by_depth"]:
        star = "*" if row["n"] < 10 else ""
        L.append(f"| {row['range']} | {row['n']}{star} | **{row['reclaim_pct']}٪** | {row['new_extreme_pct']}٪ | {row['worse_pct']}٪ |")

    up_post = r["breaks"]["up_post"]
    dn_post = r["breaks"]["down_post"]
    L += [
        "",
        "### اگر شکست فیک‌اوت شد، روند ادامه می‌دهد؟",
        "",
        f"- شکست کف و بازپس‌گیری (فیک‌اوت): {up_post.get('reclaimed_n')} مورد → سقف تازه در ۶۰ کندل: "
        f"**{up_post.get('reclaimed_new_extreme_pct')}٪**",
        f"- شکست کف و بازپس‌گیری‌نشده: {up_post.get('not_reclaimed_n')} مورد → سقف تازه: "
        f"{up_post.get('not_reclaimed_new_extreme_pct')}٪ · افت بیشتر از ۲ ATR: {up_post.get('not_reclaimed_worse_pct')}٪",
        f"- شکست سقف در روند نزولی: فیک‌اوت {dn_post.get('reclaimed_n')} مورد → کف تازه "
        f"**{dn_post.get('reclaimed_new_extreme_pct')}٪** · بازپس‌گیری‌نشده {dn_post.get('not_reclaimed_n')} مورد → "
        f"کف تازه {dn_post.get('not_reclaimed_new_extreme_pct')}٪",
        "",
        "> ردیف‌هایی با نمونهٔ کمتر از ۱۵ مورد را با احتیاط بخوانید؛ در جدول با «*» علامت خورده‌اند.",
    ]

    if sens:
        L += [
            "",
            "## ۴. حساسیت به آستانهٔ روند",
            "",
            "| θ روند | روندها | رویداد برگشت | میانهٔ عمق برگشت | ادامه زیر ۳۰٪ | ادامه ۳۰–۵۰٪ | ادامه بالای ۵۰٪ |",
            "|---|---|---|---|---|---|---|",
        ]
        for s in sens:
            t = {row["from"]: row for row in s["pullbacks"]["all_table"]}
            low = t.get(0)
            mid = t.get(30)
            high = t.get(50) or t.get(61.8)
            L.append(
                f"| {s['params']['theta_struct']}٪ | {s['trends']['count']} | {s['pullbacks']['total']} | "
                f"{s['pullbacks']['all_depth'].get('median')}٪ | "
                f"{low['continue_pct'] if low else '—'}٪ | {mid['continue_pct'] if mid else '—'}٪ | {high['continue_pct'] if high else '—'}٪ |"
            )

    L += [
        "",
        "## ۵. تعریف‌ها، دام‌ها و هشدارها",
        "",
        "- **پا:** حرکت از یک پیوت تأییدشده تا پیوت بعدی؛ پیوت با برگشت ≥ θ_struct تأیید می‌شود (پس با تأخیر شناسایی می‌شود، نه با نگاه به آینده).",
        "- **عمق برگشت:** (سقفِ پیش از برگشت − کفِ برگشت) ÷ (سقفِ پیش از برگشت − کفِ روند). پس «۱۰۰٪» یعنی کل صعود تا آن لحظه پاک شد.",
        "- **ادامه:** پس از کف برگشت، سقف قبلی زودتر از شکستن «آخرین کف بالارونده» (سطح ساختار) فتح شود؛ در روند نزولی برعکس.",
        "- **فیک‌اوت:** بعد از بسته‌شدن زیر کف، قیمت در ۲۰ کندل بعدی دوباره بالای همان کف ببندد.",
        "- نمونه‌ها هم‌پوشان‌اند (یک حرکت در چند رویداد دیده می‌شود)، پس اعداد «توصیفی»‌اند نه آزمون آماری مستقل.",
        "- یک سال داده (۲۰۲۶) و یک رژیم بازار؛ برای اعتماد بیشتر باید روی چند سال و چند دارایی تکرار شود.",
        "- منبع: ۱-دقیقهٔ Binance از آینهٔ گیت‌هابی، بازنمونه‌گیری به ۱ ساعت؛ آخرین کندل ۲۰۲۶-۱۲-۲۶ ۲۳:۰۰ UTC.",
    ]
    return "\n".join(L) + "\n"


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="آمار برگشت/ادامهٔ روند در تایم‌فریم یک‌ساعته")
    ap.add_argument("--tf", default="1h", choices=list(B.TF_MINUTES))
    ap.add_argument("--struct", type=float, default=3.0, help="آستانهٔ روند (درصد)")
    ap.add_argument("--micro", type=float, default=0.8, help="آستانهٔ برگشت ریز (درصد)")
    ap.add_argument("--start")
    ap.add_argument("--end")
    ap.add_argument("--sensitivity", default="2,3,4,5", help="فهرست θ روند برای تحلیل حساسیت")
    ap.add_argument("--md")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--charts-dir")
    args = ap.parse_args(argv)

    cov = B.coverage()
    start_ms = B.parse_time(args.start) if args.start else cov["first_ms"]
    end_ms = B.parse_time(args.end) if args.end else cov["last_ms"] + B.MS_MIN
    c = B.candles_between(args.tf, start_ms, end_ms).closed()
    if len(c) < 300:
        raise SystemExit("کندل کافی نیست.")

    t0 = time.time()
    res = analyze(c, args.struct, args.micro)
    sens: list[dict] = []
    for theta in [float(x) for x in args.sensitivity.split(",") if x.strip()]:
        sens.append(analyze(c, theta, args.micro))

    md = to_markdown(res, sens)
    if args.md:
        Path(args.md).parent.mkdir(parents=True, exist_ok=True)
        Path(args.md).write_text(md, encoding="utf-8")
        print(f"گزارش: {args.md}")
    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        slim = {k: v for k, v in res.items() if k != "events_raw"}
        Path(args.json_out).write_text(
            json.dumps({"main": slim, "sensitivity": [{k: v for k, v in s.items() if k != "events_raw"} for s in sens]}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"JSON: {args.json_out}")
    if args.charts_dir:
        try:
            import trend_stats_charts as TC
        except ImportError as exc:
            print(f"نمودار ساخته نشد (matplotlib؟): {exc}", file=sys.stderr)
        else:
            TC.render_all(res, sens, Path(args.charts_dir))
            print(f"نمودارها: {args.charts_dir}")
    if not args.md and not args.json_out:
        print(md)
    print(f"زمان محاسبه: {time.time()-t0:.1f}s", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

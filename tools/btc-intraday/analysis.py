#!/usr/bin/env python3
"""موتور تحلیل درون‌روزی بیت‌کوین: از کندل خام تا گزارش فارسی قابل‌خواندن.

خروجی این ماژول یک دیکشنری ساخت‌یافته است (برای API وب) و یک متن مارک‌داون
فارسی (برای گزارش/چت). هیچ توصیهٔ سرمایه‌گذاری صادر نمی‌شود؛ خروجی «خوانش
وضعیت» است با امتیازدهی شفاف و وزن‌های اعلام‌شده.

اجرا:
    python3 tools/btc-intraday/analysis.py --tf 15m --last 3d
    python3 tools/btc-intraday/analysis.py --tf 4h --start 2026-10-01 --end 2026-12-27 --md out.md
"""

from __future__ import annotations

import argparse
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import btclib as B  # noqa: E402

# --------------------------------------------------------------------------- #
# کمکی‌های قالب‌بندی فارسی
# --------------------------------------------------------------------------- #
FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(text: str) -> str:
    """ارقام لاتین را به فارسی تبدیل می‌کند (برای متن گزارش)."""
    return str(text).translate(FA_DIGITS)


def fmt(x: float | None, nd: int = 2) -> str:
    if x is None:
        return "—"
    return f"{x:,.{nd}f}"


def pct(x: float | None, nd: int = 2) -> str:
    if x is None:
        return "—"
    return f"{x:+,.{nd}f}٪"


def clock(ms: int) -> str:
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(ms // 1000)) + " UTC"


def clean(seq: list[float | None]) -> list[float]:
    return [x for x in seq if x is not None]


def last_or_none(seq: list[float | None]) -> float | None:
    for x in reversed(seq):
        if x is not None:
            return x
    return None


# --------------------------------------------------------------------------- #
# تحلیل
# --------------------------------------------------------------------------- #
SESSIONS = [
    ("آسیا", 0, 7),
    ("اروپا", 7, 13),
    ("آمریکا", 13, 21),
    ("آسیا–اقیانوسیه (شب)", 21, 24),
]


def _structure(c: B.Candles) -> dict:
    hi_idx, lo_idx = B.swings(c.h, c.l, k=2)
    labels: list[dict] = []
    for i in hi_idx:
        labels.append({"i": i, "t": c.t[i], "price": c.h[i], "kind": "high"})
    for i in lo_idx:
        labels.append({"i": i, "t": c.t[i], "price": c.l[i], "kind": "low"})
    labels.sort(key=lambda d: d["i"])
    # برچسب‌گذاری HH/HL/LH/LL
    seq: list[dict] = []
    last_high: float | None = None
    last_low: float | None = None
    for item in labels:
        if item["kind"] == "high":
            if last_high is None:
                tag = "H"
            else:
                tag = "HH" if item["price"] > last_high else "LH"
            last_high = item["price"]
        else:
            if last_low is None:
                tag = "L"
            else:
                tag = "HL" if item["price"] > last_low else "LL"
            last_low = item["price"]
        seq.append({**item, "tag": tag})

    tags = [s["tag"] for s in seq]
    tail = tags[-6:]
    # وزنِ تازگی: پیوت‌های جدیدتر بیشتر بر خوانش اثر دارند
    weights = [1.0, 1.0, 1.0, 1.5, 2.0, 3.0][-len(tail):]
    score = 0.0
    wsum = 0.0
    for w, tag in zip(weights, tail):
        wsum += w
        if tag in ("HH", "HL"):
            score += w
        elif tag in ("LH", "LL"):
            score -= w
    norm = score / wsum if wsum else 0.0
    if norm >= 0.4:
        verdict = "صعودی (سقف و کف‌های بالارونده)"
    elif norm <= -0.4:
        verdict = "نزولی (سقف و کف‌های پایین‌رونده)"
    elif "HH" in tail and "LL" in tail:
        verdict = "بی‌نظم / رنج گسترده"
    else:
        verdict = "خنثی یا در حال تغییر ساختار"
    last_tag = tail[-1] if tail else "—"
    return {
        "sequence": seq[-10:],
        "score": round(norm, 2),
        "last_tag": last_tag,
        "tags": tail,
        "verdict": verdict,
        "last_high": last_high,
        "last_low": last_low,
        "highs": sorted({round(c.h[i], 2) for i in hi_idx[-12:]}),
        "lows": sorted({round(c.l[i], 2) for i in lo_idx[-12:]}),
    }


def _cluster_levels(values: list[float], tol: float) -> list[dict]:
    """سطوح نزدیک را در خوشه‌های پرتکرار جمع می‌کند."""
    out: list[dict] = []
    for v in sorted(values):
        if out and abs(v - out[-1]["price"]) <= tol:
            g = out[-1]
            g["price"] = (g["price"] * g["touches"] + v) / (g["touches"] + 1)
            g["touches"] += 1
        else:
            out.append({"price": v, "touches": 1})
    return out


def _sessions(c: B.Candles, days: int) -> list[dict]:
    acc = {name: {"ret": 0.0, "vol": 0.0, "bars": 0, "wins": 0, "days": 0} for name, _, _ in SESSIONS}
    by_day: dict[int, list[int]] = {}
    for i, t in enumerate(c.t):
        by_day.setdefault(t - (t % B.MS_DAY), []).append(i)
    for _, idxs in sorted(by_day.items()):
        for name, h0, h1 in SESSIONS:
            part = [i for i in idxs if h0 <= time.gmtime(c.t[i] // 1000).tm_hour < h1]
            if len(part) < 2:
                continue
            a = acc[name]
            first_open = c.o[part[0]]
            last_close = c.c[part[-1]]
            if first_open:
                r = (last_close / first_open - 1) * 100
                a["ret"] += r
                a["days"] += 1
                if r > 0:
                    a["wins"] += 1
            a["vol"] += sum(c.v[i] for i in part)
            a["bars"] += len(part)
    total_vol = sum(a["vol"] for a in acc.values()) or 1.0
    rows = []
    for name, h0, h1 in SESSIONS:
        a = acc[name]
        rows.append(
            {
                "session": name,
                "utc": f"{h0:02d}–{h1:02d}",
                "avg_move_pct": a["ret"] / a["days"] if a["days"] else 0.0,
                "total_move_pct": a["ret"],
                "vol_share_pct": 100 * a["vol"] / total_vol,
                "win_rate_pct": 100 * a["wins"] / a["days"] if a["days"] else 0.0,
                "days": a["days"],
            }
        )
    return rows


def analyze(candles: B.Candles, note: str | None = None) -> dict:
    """تحلیل کامل یک برش زمانی."""
    c = candles.closed()
    if len(c) < 30:
        return {
            "error": "کندل کافی نیست",
            "detail": f"فقط {len(c)} کندل در این برش هست؛ دست‌کم ۳۰ کندل لازم است.",
            "tf": candles.tf,
        }

    closes, highs, lows, vols = c.c, c.h, c.l, c.v
    price = closes[-1]
    ema20, ema50, ema200 = B.ema(closes, 20), B.ema(closes, 50), B.ema(closes, 200)
    rsi14 = B.rsi(closes, 14)
    macd_line, macd_sig, macd_hist = B.macd(closes)
    atr14 = B.atr(highs, lows, closes, 14)
    adx14, pdi, mdi = B.adx(highs, lows, closes, 14)
    bb_up, bb_mid, bb_lo = B.bollinger(closes, 20, 2.0)
    stoch_k, stoch_d = B.stochastic(highs, lows, closes)
    vwap = B.vwap_series(highs, lows, closes, vols)
    profile = B.volume_profile(highs, lows, vols, bins=64)

    atr_v = last_or_none(atr14) or 0.0
    atr_pct = 100 * atr_v / price if price else 0.0
    ema20_v, ema50_v, ema200_v = last_or_none(ema20), last_or_none(ema50), last_or_none(ema200)
    rsi_v = last_or_none(rsi14)
    macd_v, sig_v, hist_v = last_or_none(macd_line), last_or_none(macd_sig), last_or_none(macd_hist)
    adx_v, pdi_v, mdi_v = last_or_none(adx14), last_or_none(pdi), last_or_none(mdi)
    k_v, d_v = last_or_none(stoch_k), last_or_none(stoch_d)

    win_high = max(highs)
    win_low = min(lows)
    win_range = win_high - win_low
    pos_in_range = 100 * (price - win_low) / win_range if win_range else 50.0
    chg_pct = 100 * (price / c.o[0] - 1) if c.o[0] else 0.0
    bars = len(c)
    span_hours = bars * B.TF_MINUTES[c.tf] / 60

    slope_closes, r2_closes = B.linreg(closes)
    # شیب روزشده: حرکت خط رگرسیون به ازای هر ۱۰۰ کندل، برحسب ATR
    slope_atr = (slope_closes * 100 / atr_v) if atr_v else 0.0
    drift_atr = (slope_closes * bars / atr_v) if atr_v else 0.0

    struct = _structure(c)
    fib = B.fib_levels(win_low, win_high)

    # پیوت‌های کلاسیک بر پایهٔ روز معاملاتی قبلی
    daily = B.daily_bars(c)
    piv = {}
    if len(daily) >= 2:
        piv = B.pivots_classic(daily.h[-2], daily.l[-2], daily.c[-2])

    # سطوح: خوشه‌بندی سوئینگ‌ها + پروفایل حجم + EMA/VWAP
    tol = max(atr_v * 0.35, price * 0.0008)
    raw = list(struct["highs"]) + list(struct["lows"])
    raw += [profile.get("poc"), profile.get("vah"), profile.get("val")]
    raw += [vwap[-1], ema50_v, ema200_v]
    raw = [r for r in raw if r]
    clusters = _cluster_levels(raw, tol)
    clusters.sort(key=lambda d: d["price"])
    near = max(atr_v * 0.3, price * 0.0015)  # سطوح نزدیک‌تر از این، نویز درون‌کندلی‌اند
    above = [d for d in clusters if d["price"] > price + near][:4]
    below = [d for d in clusters if d["price"] < price - near][-4:]

    buy_ratio = 100 * c.tbv[-1] / c.v[-1] if c.v[-1] else 50.0
    buy_ratio_win = (
        100 * sum(c.tbv) / sum(vols) if sum(vols) else 50.0
    )
    vol_avg = sum(vols[:-1]) / max(len(vols) - 1, 1)
    vol_ratio = vols[-1] / vol_avg if vol_avg else 1.0
    ann_vol = B.annualized_vol(closes, c.tf)
    bb_width = [(u - l) / m * 100 for u, m, l in zip(bb_up, bb_mid, bb_lo) if u and l and m]
    bb_w = bb_width[-1] if bb_width else 0.0
    bb_w_pct = B.percentile_rank(bb_width[:-1] if len(bb_width) > 1 else bb_width, bb_w) if bb_width else 0.0

    # ---- امتیازدهی شفاف ----
    factors: list[dict] = []

    def add(name: str, score: float, weight: float, note: str) -> None:
        factors.append({"factor": name, "score": round(score, 2), "weight": weight, "note": note})

    if ema20_v and ema50_v:
        if ema200_v:
            stack = (price > ema20_v, ema20_v > ema50_v, ema50_v > ema200_v)
            s = (1 if stack[0] else -1) + (1 if stack[1] else -1) + (1 if stack[2] else -1)
            add("چیدمان EMA", s / 3, 1.5, f"قیمت {fmt(price)} · EMA20 {fmt(ema20_v)} · EMA50 {fmt(ema50_v)} · EMA200 {fmt(ema200_v)}")
        else:
            s = (1 if price > ema20_v else -1) + (1 if ema20_v > ema50_v else -1)
            add("چیدمان EMA", s / 2, 1.2, f"قیمت {fmt(price)} · EMA20 {fmt(ema20_v)} · EMA50 {fmt(ema50_v)} (EMA200 در این برش کافی نیست)")
    add(
        "شیب روند",
        max(-1.0, min(1.0, slope_atr / 1.5)),
        1.2,
        f"شیب خط رگرسیون: {slope_atr:+.2f} ATR به‌ازای هر ۱۰۰ کندل · رانش کل {drift_atr:+.1f} ATR · R²={r2_closes:.2f}",
    )
    if adx_v and pdi_v and mdi_v:
        direction = 1 if pdi_v > mdi_v else -1
        strength = 1 if adx_v >= 25 else (0.5 if adx_v >= 20 else 0.2)
        add("ADX/DI", direction * strength, 1.0, f"ADX {fmt(adx_v,1)} · +DI {fmt(pdi_v,1)} · −DI {fmt(mdi_v,1)}")
    if hist_v is not None and macd_v is not None:
        s = 1 if (hist_v > 0 and macd_v > (sig_v or 0)) else (-1 if (hist_v < 0 and macd_v < (sig_v or 0)) else 0)
        add("MACD", s, 1.0, f"MACD {fmt(macd_v)} · سیگنال {fmt(sig_v)} · هیستوگرام {fmt(hist_v)}")
    if rsi_v is not None:
        s = 1 if rsi_v >= 55 else (-1 if rsi_v <= 45 else 0)
        note = f"RSI(14) = {fmt(rsi_v,1)}"
        if rsi_v >= 70:
            note += " — اشباع خرید"
        elif rsi_v <= 30:
            note += " — اشباع فروش"
        add("RSI", s, 1.0, note)
    add("ساختار سوئینگ", max(-1.0, min(1.0, struct["score"] * 1.4)), 1.3, f"{struct['verdict']} · برچسب آخر: {struct['last_tag']}")
    if vwap[-1]:
        add("VWAP برش", 1 if price > vwap[-1] else -1, 0.6, f"VWAP برش {fmt(vwap[-1])} · قیمت {fmt(price)}")
    add("جریان خرید تیکر", max(-1, min(1, (buy_ratio_win - 50) / 10)), 0.6, f"سهم خریدار از حجم برش: {fmt(buy_ratio_win,1)}٪")
    add("جایگاه در دامنه", max(-1, min(1, (pos_in_range - 50) / 35)), 0.5, f"قیمت در {fmt(pos_in_range,0)}٪ دامنهٔ برش ({fmt(win_low)} تا {fmt(win_high)})")

    wsum = sum(f["weight"] for f in factors) or 1.0
    raw_score = sum(f["score"] * f["weight"] for f in factors) / wsum
    bias_score = round(100 * raw_score, 1)
    if bias_score >= 45:
        bias_label, bias_label_en = "صعودی قوی", "STRONG BULLISH"
    elif bias_score >= 15:
        bias_label, bias_label_en = "صعودی", "BULLISH"
    elif bias_score > -15:
        bias_label, bias_label_en = "خنثی / دوطرفه", "NEUTRAL"
    elif bias_score > -45:
        bias_label, bias_label_en = "نزولی", "BEARISH"
    else:
        bias_label, bias_label_en = "نزولی قوی", "STRONG BEARISH"

    # ---- سطوح کلیدی ----
    key_levels = {
        "resistance": [{"price": round(d["price"], 2), "touches": d["touches"]} for d in above],
        "support": [{"price": round(d["price"], 2), "touches": d["touches"]} for d in reversed(below)],
        "poc": round(profile.get("poc", 0), 2),
        "value_area": [round(profile.get("val", 0), 2), round(profile.get("vah", 0), 2)],
        "vwap": round(vwap[-1], 2),
        "fib": {k: round(v, 2) for k, v in fib.items()},
        "pivots": {k: round(v, 2) for k, v in piv.items()},
        "window": {"high": round(win_high, 2), "low": round(win_low, 2)},
    }

    nearest_res = above[0]["price"] if above else None
    nearest_sup = below[-1]["price"] if below else None

    def dedupe(vals: list[float], reverse: bool) -> list[float]:
        out: list[float] = []
        for v in sorted((x for x in vals if x), reverse=reverse):
            if not any(abs(v - o) < atr_v * 0.25 for o in out):
                out.append(round(v, 2))
        return out

    scenarios = {
        "bull_invalidation": round(min(struct["last_low"] or win_low, price - 1.5 * atr_v), 2),
        "bear_invalidation": round(max(struct["last_high"] or win_high, price + 1.5 * atr_v), 2),
        "atr": round(atr_v, 2),
        "atr_pct": round(atr_pct, 2),
        "upside_targets": dedupe([nearest_res, fib["0.236"], fib["0.0"], fib["ext_1.272"], fib["ext_1.618"]], reverse=False),
        "downside_targets": dedupe([nearest_sup, fib["0.618"], fib["0.786"], fib["1.0"]], reverse=True),
    }

    sessions = _sessions(c, max(1, int(span_hours // 24)))
    analysis = {
        "meta": {
            "tf": c.tf,
            "bars": bars,
            "start_utc": B.iso_utc(c.t[0]),
            "end_utc": B.iso_utc(c.t[-1]),
            "open_ms": c.t[0],
            "last_open_ms": c.t[-1],
            "close_ms": c.t[-1] + B.TF_MINUTES[c.tf] * B.MS_MIN,
            "span_hours": round(span_hours, 1),
            "note": note,
        },
        "price": {
            "last": round(price, 2),
            "change_pct": round(chg_pct, 2),
            "high": round(win_high, 2),
            "low": round(win_low, 2),
            "range_pct": round(100 * win_range / win_low, 2) if win_low else 0,
            "pos_in_range_pct": round(pos_in_range, 1),
        },
        "trend": {
            "ema20": round(ema20_v, 2) if ema20_v else None,
            "ema50": round(ema50_v, 2) if ema50_v else None,
            "ema200": round(ema200_v, 2) if ema200_v else None,
            "adx": round(adx_v, 1) if adx_v else None,
            "plus_di": round(pdi_v, 1) if pdi_v else None,
            "minus_di": round(mdi_v, 1) if mdi_v else None,
            "slope_atr_per_100": round(slope_atr, 2),
            "drift_atr": round(drift_atr, 1),
            "r2": round(r2_closes, 2),
            "structure_score": struct["score"],
            "last_swing_tag": struct["last_tag"],
            "structure": struct["verdict"],
            "structure_tags": struct["tags"],
        },
        "momentum": {
            "rsi": round(rsi_v, 1) if rsi_v is not None else None,
            "macd": round(macd_v, 2) if macd_v is not None else None,
            "macd_signal": round(sig_v, 2) if sig_v is not None else None,
            "macd_hist": round(hist_v, 2) if hist_v is not None else None,
            "stoch_k": round(k_v, 1) if k_v is not None else None,
            "stoch_d": round(d_v, 1) if d_v is not None else None,
        },
        "volatility": {
            "atr": round(atr_v, 2),
            "atr_pct": round(atr_pct, 2),
            "annualized_vol_pct": round(ann_vol, 1),
            "bb_width_pct": round(bb_w, 2),
            "bb_width_percentile": round(bb_w_pct, 0),
            "bb_upper": round(last_or_none(bb_up) or 0, 2),
            "bb_lower": round(last_or_none(bb_lo) or 0, 2),
        },
        "volume": {
            "last": round(vols[-1], 3),
            "avg": round(vol_avg, 3),
            "ratio": round(vol_ratio, 2),
            "taker_buy_last_pct": round(buy_ratio, 1),
            "taker_buy_window_pct": round(buy_ratio_win, 1),
            "quote_volume": round(sum(c.qv), 0),
            "trades": sum(c.n),
        },
        "levels": key_levels,
        "sessions": sessions,
        "bias": {"score": bias_score, "label": bias_label, "label_en": bias_label_en, "factors": factors},
        "scenarios": scenarios,
        "candles": {
            "t": c.t,
            "o": c.o,
            "h": c.h,
            "l": c.l,
            "c": c.c,
            "v": c.v,
        },
        "series": {
            "ema20": ema20,
            "ema50": ema50,
            "ema200": ema200,
            "vwap": vwap,
            "bb_up": bb_up,
            "bb_lo": bb_lo,
            "rsi": rsi14,
            "macd": macd_line,
            "macd_signal": macd_sig,
            "macd_hist": macd_hist,
        },
        "vwap_last": round(vwap[-1], 2),
    }
    analysis["narrative"] = build_narrative(analysis)
    return analysis


# --------------------------------------------------------------------------- #
# روایت فارسی
# --------------------------------------------------------------------------- #
def ema_stack_verdict(t: dict, price: float) -> str:
    """خوانش چیدمان میانگین‌های نمایی."""
    e20, e50, e200 = t.get("ema20"), t.get("ema50"), t.get("ema200")
    if not (e20 and e50):
        return "دادهٔ کافی نیست"
    if e20 > e50 and price > e20:
        base = "صعودی"
    elif e20 < e50 and price < e20:
        base = "نزولی"
    else:
        base = "مخلوط/در حال چرخش"
    if e200:
        base += " و قیمت بالای EMA200" if price > e200 else " و قیمت زیر EMA200"
    return base


def build_narrative(a: dict) -> dict:
    m, p, t = a["meta"], a["price"], a["trend"]
    mo, vo, vl, lv = a["momentum"], a["volatility"], a["volume"], a["levels"]
    b, sc = a["bias"], a["scenarios"]
    tf_fa = {"1m": "۱ دقیقه", "3m": "۳ دقیقه", "5m": "۵ دقیقه", "15m": "۱۵ دقیقه", "30m": "۳۰ دقیقه", "1h": "۱ ساعته", "2h": "۲ ساعته", "4h": "۴ ساعته", "6h": "۶ ساعته", "12h": "۱۲ ساعته", "1d": "روزانه"}.get(m["tf"], m["tf"])

    headline = (
        f"در تایم‌فریم {tf_fa} از {clock(m['open_ms'])} تا {clock(m['close_ms'])} "
        f"({fa(str(m['bars']))} کندل، حدود {fa(fmt(m['span_hours'],0))} ساعت) بیت‌کوین در {fmt(p['last'])} دلار است؛ "
        f"{pct(p['change_pct'])} نسبت به ابتدای برش. خوانش کلی: {b['label']} (امتیاز {fa(fmt(b['score'],0))} از ۱۰۰)."
    )

    bullets = [
        f"دامنهٔ برش {fmt(p['low'])} تا {fmt(p['high'])} ({fa(fmt(p['range_pct'],2))}٪) و قیمت در {fa(fmt(p['pos_in_range_pct'],0))}٪ این دامنه قرار دارد.",
        f"ساختار سوئینگ: {t['structure']}" + (f" · آخرین برچسب‌ها: {'، '.join(t['structure_tags']) or '—'}"),
        "چیدمان میانگین‌ها: "
        + "، ".join(
            f"{k} {fmt(t[key])}" for k, key in (("EMA20", "ema20"), ("EMA50", "ema50"), ("EMA200", "ema200")) if t.get(key)
        )
        + f" · وضعیت: {ema_stack_verdict(t, p['last'])}",
        f"قدرت روند: ADX {fmt(t['adx'],1)} · +DI {fmt(t['plus_di'],1)} · −DI {fmt(t['minus_di'],1)} · شیب {fmt(t['slope_atr_per_100'],2)} ATR به‌ازای هر ۱۰۰ کندل (رانش کل {fmt(t['drift_atr'],1)} ATR) با R² {fmt(t['r2'],2)}.",
        f"مومنتوم: RSI {fmt(mo['rsi'],1)} · MACD {fmt(mo['macd'])} (هیستوگرام {fmt(mo['macd_hist'])}) · استوکاستیک {fmt(mo['stoch_k'],1)}/{fmt(mo['stoch_d'],1)}.",
        f"نوسان: ATR {fmt(vo['atr'])} دلار ({fa(fmt(vo['atr_pct'],2))}٪ قیمت) · نوسان سالانه‌شده {fa(fmt(vo['annualized_vol_pct'],0))}٪ · پهنای باند بولینگر {fa(fmt(vo['bb_width_pct'],2))}٪ که در صدک {fa(fmt(vo['bb_width_percentile'],0))} برش است.",
        f"حجم: کندل آخر {fa(fmt(vl['ratio'],2))} برابر میانگین برش · سهم خریدار تیکر در کل برش {fa(fmt(vl['taker_buy_window_pct'],1))}٪.",
        "نزدیک‌ترین مقاومت: "
        + (fmt(lv["resistance"][0]["price"]) if lv["resistance"] else "—")
        + " · نزدیک‌ترین حمایت: "
        + (fmt(lv["support"][0]["price"]) if lv["support"] else "—")
        + f" · VWAP برش {fmt(lv['vwap'])} · POC پروفایل حجم {fmt(lv['poc'])} (ناحیهٔ ارزش {fmt(lv['value_area'][0])}–{fmt(lv['value_area'][1])}).",
    ]

    if lv["pivots"]:
        piv_txt = " · ".join(f"{k} {fmt(val)}" for k, val in lv["pivots"].items())
        bullets.append(f"پیوت کلاسیک روز قبل: {piv_txt}")

    scen = [
        f"سناریوی صعودی: تثبیت بالای {fmt(lv['resistance'][0]['price']) if lv['resistance'] else fmt(p['last'])} مسیر را به سمت "
        + "، ".join(fmt(x) for x in sc["upside_targets"][:3])
        + f" باز می‌کند؛ باطل‌شدن آن با بسته‌شدن زیر {fmt(sc['bull_invalidation'])} (کف سوئینگ اخیر یا ۱٫۵ برابر ATR، هرکدام پایین‌تر).",
        f"سناریوی نزولی: شکست {fmt(lv['support'][0]['price']) if lv['support'] else fmt(p['last'])} هدف‌های "
        + "، ".join(fmt(x) for x in sc["downside_targets"][:3])
        + f" را در دسترس می‌گذارد؛ باطل‌شدن آن با بسته‌شدن بالای {fmt(sc['bear_invalidation'])}.",
        f"مدیریت ریسک: با ATR این برش ({fmt(sc['atr'],1)} دلار) حد ضرر تنگ‌تر از {fmt(sc['atr_pct']/2,2)}٪ قیمت در نویز روزانه حذف می‌شود.",
    ]

    top = sorted(a["bias"]["factors"], key=lambda f: -abs(f["score"]) * f["weight"])[:4]
    factors_txt = [f"{f['factor']}: امتیاز {fmt(f['score'],2)} (وزن {fmt(f['weight'],1)}) — {f['note']}" for f in top]

    sessions = [
        f"{s['session']} ({s['utc']} UTC): میانگین حرکت روزانه {pct(s['avg_move_pct'])} · سهم از حجم {fa(fmt(s['vol_share_pct'],0))}٪ · نرخ روزهای مثبت {fa(fmt(s['win_rate_pct'],0))}٪"
        for s in a["sessions"]
    ]

    warnings = [
        "این متن «خوانش وضعیت» است، نه توصیهٔ معاملاتی؛ هیچ سفارشی به‌صورت خودکار اجرا نمی‌شود.",
        "دادهٔ ۱-دقیقه از آینهٔ گیت‌هابی Binance خوانده می‌شود و تا ۲۰۲۶-۱۲-۲۷ UTC کامل است؛ کندل‌های بعد از آن در این برش نیست.",
    ]
    if a["meta"].get("note"):
        warnings.append(a["meta"]["note"])

    return {
        "headline": headline,
        "bullets": bullets,
        "scenarios": scen,
        "top_factors": factors_txt,
        "sessions": sessions,
        "warnings": warnings,
    }


def to_markdown(a: dict) -> str:
    if a.get("error"):
        return f"## خطا\n\n{a['error']} — {a.get('detail','')}\n"
    m, n = a["meta"], a["narrative"]
    lines = [
        f"# تحلیل درون‌روزی BTCUSDT — تایم‌فریم {m['tf']}",
        "",
        f"> برش زمانی: **{clock(m['open_ms'])}** تا **{clock(m['close_ms'])}** · {m['bars']} کندل · منبع: آینهٔ گیت‌هابی Binance (۱-دقیقه، بازنمونه‌گیری‌شده)",
        "",
        "## خلاصه",
        "",
        n["headline"],
        "",
    ]
    lines += [f"- {b}" for b in n["bullets"]]
    lines += ["", "## امتیازدهی عوامل", "", "| عامل | امتیاز | وزن | توضیح |", "|---|---|---|---|"]
    for f in a["bias"]["factors"]:
        lines.append(f"| {f['factor']} | {f['score']:+.2f} | {f['weight']:.1f} | {f['note']} |")
    lines += ["", f"**امتیاز نهایی: {a['bias']['score']:+.0f} از ۱۰۰ → {a['bias']['label']}**", ""]
    lines += ["## سناریوها", ""] + [f"- {s}" for s in n["scenarios"]]
    lines += ["", "## سطوح کلیدی", ""]
    lines += ["| نوع | سطح |", "|---|---|"]
    for key, label in (("resistance", "مقاومت"), ("support", "حمایت")):
        for item in a["levels"][key]:
            lines.append(f"| {label} | {item['price']:,.2f} (برخورد {item['touches']}) |")
    lines.append(f"| VWAP | {a['levels']['vwap']:,.2f} |")
    lines.append(f"| POC | {a['levels']['poc']:,.2f} |")
    lines.append(f"| ناحیهٔ ارزش | {a['levels']['value_area'][0]:,.2f} – {a['levels']['value_area'][1]:,.2f} |")
    for k, v in a["levels"]["fib"].items():
        lines.append(f"| فیبوناچی {k} | {v:,.2f} |")
    if a["levels"]["pivots"]:
        for k, v in a["levels"]["pivots"].items():
            lines.append(f"| پیوت {k} | {v:,.2f} |")
    lines += ["", "## رفتار سشن‌ها (UTC)", ""] + [f"- {s}" for s in n["sessions"]]
    lines += ["", "## سنجه‌های خام", "", "```json"]
    raw = {
        "price": a["price"],
        "trend": a["trend"],
        "momentum": a["momentum"],
        "volatility": a["volatility"],
        "volume": a["volume"],
    }
    import json as _json

    lines.append(_json.dumps(raw, ensure_ascii=False, indent=2))
    lines += ["```", "", "## هشدارها", ""] + [f"- {w}" for w in n["warnings"]]
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def resolve_window(
    tf: str, start: str | None, end: str | None, last: str | None, store: Path | str
) -> tuple[int, int]:
    cov = B.coverage(store)
    if cov["first_ms"] is None:
        raise SystemExit("داده‌ای موجود نیست؛ اول fetch_btc_1m.py را اجرا کنید.")
    data_end = cov["last_ms"] + B.MS_MIN
    if last:
        step = B.TF_MINUTES[tf]
        n = int(last[:-1]) if last[-1] in "dh" else int(last)
        unit = last[-1]
        minutes = n * 1440 if unit == "d" else (n * 60 if unit == "h" else n)
        minutes = max(minutes, step * 30)
        end_ms = data_end
        start_ms = end_ms - minutes * B.MS_MIN
    else:
        start_ms = B.parse_time(start) if start else cov["first_ms"]
        end_ms = B.parse_time(end) if end else data_end
    start_ms = max(start_ms, cov["first_ms"])
    end_ms = min(end_ms, data_end)
    return start_ms, end_ms


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="تحلیل یک برش زمانی از BTCUSDT در تایم‌فریم دلخواه")
    ap.add_argument("--tf", default="15m", choices=list(B.TF_MINUTES))
    ap.add_argument("--start", help="مثل «2026-12-20» یا «2026-12-20 14:30»")
    ap.add_argument("--end")
    ap.add_argument("--last", help="مثل 6h / 3d — جای start/end")
    ap.add_argument("--store", default=str(B.DEFAULT_STORE))
    ap.add_argument("--md", help="نوشتن گزارش مارک‌داون در این مسیر")
    ap.add_argument("--json", action="store_true", help="چاپ JSON خام")
    args = ap.parse_args(argv)

    start_ms, end_ms = resolve_window(args.tf, args.start, args.end, args.last, args.store)
    t0 = time.time()
    candles = B.candles_between(args.tf, start_ms, end_ms, args.store)
    a = analyze(candles)
    if a.get("error"):
        print(a["error"], "-", a.get("detail"), file=sys.stderr)
        return 2
    a["meta"]["load_seconds"] = round(time.time() - t0, 2)
    if args.json:
        print(B.dumps(a))
    else:
        md = to_markdown(a)
        print(md)
        if args.md:
            Path(args.md).parent.mkdir(parents=True, exist_ok=True)
            Path(args.md).write_text(md, encoding="utf-8")
            print(f"\nگزارش نوشته شد: {args.md}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

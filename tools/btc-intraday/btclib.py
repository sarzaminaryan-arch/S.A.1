#!/usr/bin/env python3
"""هستهٔ تحلیل درون‌روزی بیت‌کوین: بارگذاری ۱-دقیقه، بازنمونه‌گیری و اندیکاتورها.

همهٔ محاسبات با کتابخانهٔ استاندارد پایتون انجام می‌شود (بدون pandas/numpy) تا
روی هر ماشینی بی‌وابستگی اجرا شود. منبع داده: فایل‌های ماهانهٔ
`data/market/btc/1m/BTCUSDT_1m_YYYY-MM.csv` که `fetch_btc_1m.py` می‌سازد.

دام‌ها:
  * بازه‌ها همیشه نیم‌بازند: [start, end) — مثل قرارداد Binance/TradingView.
  * برای تایم‌فریم‌های ۴ساعته و روزانه، مرز کندل‌ها از مبدأ UTC شمرده می‌شود
    (۴ساعته: ۰۰:۰۰، ۰۴:۰۰، …؛ روزانه: ۰۰:۰۰ UTC).
  * هیچ کندلی که داده‌اش ناقص است ساخته نمی‌شود؛ کندل جاری (in-progress) در
    محاسبات اندیکاتور «آخرین کندل بسته‌شده» جدا می‌شود.
"""

from __future__ import annotations

import bisect
import calendar
import csv
import functools
import json
import math
import time
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_STORE = Path("data/market/btc/1m")

#: تایم‌فریم‌های پشتیبانی‌شده (دقیقه)
TF_MINUTES: dict[str, int] = {
    "1m": 1,
    "3m": 3,
    "5m": 5,
    "15m": 15,
    "30m": 30,
    "1h": 60,
    "2h": 120,
    "4h": 240,
    "6h": 360,
    "12h": 720,
    "1d": 1440,
}

MS_MIN = 60_000
MS_DAY = 86_400_000


# --------------------------------------------------------------------------- #
# بارگذاری داده
# --------------------------------------------------------------------------- #
@dataclass(slots=True)
class Bar:
    """کندل ۱-دقیقهٔ خام."""

    t: int  # زمان باز شدن کندل، میلی‌ثانیهٔ UTC
    o: float
    h: float
    l: float
    c: float
    v: float
    qv: float
    n: int  # تعداد معامله
    tbv: float  # حجم خریدار تیکر (taker buy volume)


def available_months(store: Path | str = DEFAULT_STORE) -> list[str]:
    store = Path(store)
    return sorted(p.stem.replace("BTCUSDT_1m_", "") for p in store.glob("BTCUSDT_1m_*.csv"))


def month_of(ms: int) -> str:
    return time.strftime("%Y-%m", time.gmtime(ms // 1000))


def _read_month(path: Path) -> list[Bar]:
    out: list[Bar] = []
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        col = {name: i for i, name in enumerate(header)}

        def f(row: list[str], name: str, default: float = 0.0) -> float:
            i = col.get(name)
            if i is None or i >= len(row) or row[i] == "":
                return default
            return float(row[i])

        for row in reader:
            if not row:
                continue
            out.append(
                Bar(
                    t=int(row[col["timestamp"]]),
                    o=f(row, "open"),
                    h=f(row, "high"),
                    l=f(row, "low"),
                    c=f(row, "close"),
                    v=f(row, "volume"),
                    qv=f(row, "quote_volume"),
                    n=int(f(row, "trade_count")),
                    tbv=f(row, "taker_buy_volume"),
                )
            )
    return out


@functools.lru_cache(maxsize=24)
def _month_bars(path_str: str) -> tuple[Bar, ...]:
    return tuple(_read_month(Path(path_str)))


def load_1m(start_ms: int, end_ms: int, store: Path | str = DEFAULT_STORE) -> list[Bar]:
    """کندل‌های ۱-دقیقه در بازهٔ [start_ms, end_ms)."""
    store = Path(store)
    months = available_months(store)
    if not months:
        raise FileNotFoundError(
            f"داده‌ای در {store} نیست. اول اجرا کنید: python3 tools/btc-intraday/fetch_btc_1m.py --from 2026-01 --to 2026-12"
        )
    out: list[Bar] = []
    for month in months:
        m_start = _month_start_ms(month)
        m_end = _month_start_ms(_next_month(month))
        if m_end <= start_ms or m_start >= end_ms:
            continue
        bars = _month_bars(str(store / f"BTCUSDT_1m_{month}.csv"))
        ts = [b.t for b in bars]
        lo = bisect.bisect_left(ts, start_ms)
        hi = bisect.bisect_left(ts, end_ms)
        out.extend(bars[lo:hi])
    return out


def _month_start_ms(month: str) -> int:
    y, m = (int(x) for x in month.split("-"))
    return calendar.timegm((y, m, 1, 0, 0, 0, 0, 0, 0)) * 1000


def _next_month(month: str) -> str:
    y, m = (int(x) for x in month.split("-"))
    m += 1
    if m == 13:
        y, m = y + 1, 1
    return f"{y:04d}-{m:02d}"


def coverage(store: Path | str = DEFAULT_STORE) -> dict:
    """بازهٔ پوشش دادهٔ موجود روی دیسک."""
    store = Path(store)
    first = last = None
    total = 0
    for month in available_months(store):
        bars = _month_bars(str(store / f"BTCUSDT_1m_{month}.csv"))
        if not bars:
            continue
        total += len(bars)
        if first is None:
            first = bars[0].t
        last = bars[-1].t
    return {
        "first_ms": first,
        "last_ms": last,
        "bars": total,
        "months": available_months(store),
    }


# --------------------------------------------------------------------------- #
# بازنمونه‌گیری
# --------------------------------------------------------------------------- #
@dataclass(slots=True)
class Candles:
    """سری کندل بازنمونه‌گیری‌شده."""

    tf: str
    t: list[int] = field(default_factory=list)
    o: list[float] = field(default_factory=list)
    h: list[float] = field(default_factory=list)
    l: list[float] = field(default_factory=list)
    c: list[float] = field(default_factory=list)
    v: list[float] = field(default_factory=list)
    qv: list[float] = field(default_factory=list)
    n: list[int] = field(default_factory=list)
    tbv: list[float] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.t)

    def closed(self) -> "Candles":
        """سری بدون آخرین کندل اگر هنوز بسته نشده باشد."""
        if not self.t:
            return self
        step = TF_MINUTES[self.tf] * MS_MIN
        if self.t[-1] + step > time.time() * 1000:
            return self.slice(0, len(self.t) - 1)
        return self

    def slice(self, a: int, b: int) -> "Candles":
        return Candles(
            tf=self.tf,
            t=self.t[a:b],
            o=self.o[a:b],
            h=self.h[a:b],
            l=self.l[a:b],
            c=self.c[a:b],
            v=self.v[a:b],
            qv=self.qv[a:b],
            n=self.n[a:b],
            tbv=self.tbv[a:b],
        )


def bucket_start(ms: int, tf: str) -> int:
    step = TF_MINUTES[tf] * MS_MIN
    return ms - (ms % step)


def resample(bars: list[Bar], tf: str) -> Candles:
    """کندل‌های ۱-دقیقه را به تایم‌فریم دلخواه تجمیع می‌کند."""
    if tf not in TF_MINUTES:
        raise ValueError(f"تایم‌فریم ناشناخته: {tf}")
    step = TF_MINUTES[tf] * MS_MIN
    out = Candles(tf=tf)
    if not bars:
        return out
    cur_start = bucket_start(bars[0].t, tf)
    acc_minutes = 0
    for b in bars:
        bs = bucket_start(b.t, tf)
        if bs != cur_start:
            cur_start = bs
            acc_minutes = 0
            out.t.append(bs)
            out.o.append(b.o)
            out.h.append(b.h)
            out.l.append(b.l)
            out.c.append(b.c)
            out.v.append(b.v)
            out.qv.append(b.qv)
            out.n.append(b.n)
            out.tbv.append(b.tbv)
        else:
            if not out.t:  # نخستین کندل
                out.t.append(bs)
                out.o.append(b.o)
                out.h.append(b.h)
                out.l.append(b.l)
                out.c.append(b.c)
                out.v.append(b.v)
                out.qv.append(b.qv)
                out.n.append(b.n)
                out.tbv.append(b.tbv)
            else:
                out.h[-1] = max(out.h[-1], b.h)
                out.l[-1] = min(out.l[-1], b.l)
                out.c[-1] = b.c
                out.v[-1] += b.v
                out.qv[-1] += b.qv
                out.n[-1] += b.n
                out.tbv[-1] += b.tbv
        acc_minutes += 1
    return out


def candles_between(
    tf: str, start_ms: int, end_ms: int, store: Path | str = DEFAULT_STORE
) -> Candles:
    """کندل‌های تایم‌فریم `tf` که کاملاً داخل [start_ms, end_ms) می‌افتند."""
    step = TF_MINUTES[tf] * MS_MIN
    bars = load_1m(start_ms - step, end_ms, store)
    series = resample(bars, tf)
    idx = [i for i, t in enumerate(series.t) if start_ms <= t and t + step <= end_ms]
    if not idx:
        return Candles(tf=tf)
    return series.slice(idx[0], idx[-1] + 1)


# --------------------------------------------------------------------------- #
# اندیکاتورها (بدون وابستگی بیرونی)
# --------------------------------------------------------------------------- #
def sma(values: list[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(values)
    s = 0.0
    for i, x in enumerate(values):
        s += x
        if i >= n:
            s -= values[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


def ema(values: list[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(values)
    if len(values) < n:
        return out
    k = 2 / (n + 1)
    prev = sum(values[:n]) / n
    out[n - 1] = prev
    for i in range(n, len(values)):
        prev = values[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def rma(values: list[float], n: int) -> list[float | None]:
    """میانگین متحرک وایلدر (همان rma در TradingView)."""
    out: list[float | None] = [None] * len(values)
    if len(values) < n:
        return out
    prev = sum(values[:n]) / n
    out[n - 1] = prev
    for i in range(n, len(values)):
        prev = (prev * (n - 1) + values[i]) / n
        out[i] = prev
    return out


def rsi(closes: list[float], n: int = 14) -> list[float | None]:
    out: list[float | None] = [None] * len(closes)
    if len(closes) <= n:
        return out
    gains = [0.0] + [max(closes[i] - closes[i - 1], 0.0) for i in range(1, len(closes))]
    losses = [0.0] + [max(closes[i - 1] - closes[i], 0.0) for i in range(1, len(closes))]
    ag = rma(gains[1:], n)
    al = rma(losses[1:], n)
    for i in range(n, len(closes)):
        g = ag[i - 1]
        l = al[i - 1]
        if g is None or l is None:
            continue
        if l == 0:
            out[i] = 100.0
        else:
            rs = g / l
            out[i] = 100 - 100 / (1 + rs)
    return out


def macd(
    closes: list[float], fast: int = 12, slow: int = 26, signal: int = 9
) -> tuple[list[float | None], list[float | None], list[float | None]]:
    ef = ema(closes, fast)
    es = ema(closes, slow)
    line: list[float | None] = [
        (a - b) if (a is not None and b is not None) else None for a, b in zip(ef, es)
    ]
    valid = [(i, x) for i, x in enumerate(line) if x is not None]
    sig: list[float | None] = [None] * len(closes)
    if valid:
        vals = [x for _, x in valid]
        e = ema(vals, signal)
        for (i, _), v in zip(valid, e):
            sig[i] = v
    hist = [
        (a - b) if (a is not None and b is not None) else None for a, b in zip(line, sig)
    ]
    return line, sig, hist


def true_range(h: list[float], l: list[float], c: list[float]) -> list[float]:
    out = [0.0] * len(h)
    for i in range(len(h)):
        if i == 0:
            out[i] = h[i] - l[i]
        else:
            out[i] = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
    return out


def atr(h: list[float], l: list[float], c: list[float], n: int = 14) -> list[float | None]:
    return rma(true_range(h, l, c), n)


def adx(
    h: list[float], l: list[float], c: list[float], n: int = 14
) -> tuple[list[float | None], list[float | None], list[float | None]]:
    plus_dm = [0.0] * len(h)
    minus_dm = [0.0] * len(h)
    for i in range(1, len(h)):
        up = h[i] - h[i - 1]
        down = l[i - 1] - l[i]
        plus_dm[i] = up if (up > down and up > 0) else 0.0
        minus_dm[i] = down if (down > up and down > 0) else 0.0
    tr = rma(true_range(h, l, c)[1:], n)
    pdm = rma(plus_dm[1:], n)
    mdm = rma(minus_dm[1:], n)
    pdi: list[float | None] = [None] * len(h)
    mdi: list[float | None] = [None] * len(h)
    dx: list[float | None] = [None] * len(h)
    for i in range(1, len(h)):
        t = tr[i - 1]
        if not t:
            continue
        p = 100 * (pdm[i - 1] or 0) / t
        m = 100 * (mdm[i - 1] or 0) / t
        pdi[i], mdi[i] = p, m
        if p + m:
            dx[i] = 100 * abs(p - m) / (p + m)
    dx_vals = [x if x is not None else 0.0 for x in dx[n:]]
    adx_series = rma(dx_vals, n)
    adx_out: list[float | None] = [None] * n + list(adx_series)
    return adx_out[: len(h)], pdi, mdi


def bollinger(
    closes: list[float], n: int = 20, k: float = 2.0
) -> tuple[list[float | None], list[float | None], list[float | None]]:
    mid = sma(closes, n)
    up: list[float | None] = [None] * len(closes)
    lo: list[float | None] = [None] * len(closes)
    for i in range(len(closes)):
        if mid[i] is None:
            continue
        window = closes[i - n + 1 : i + 1]
        m = mid[i]
        var = sum((x - m) ** 2 for x in window) / n
        sd = math.sqrt(var)
        up[i] = m + k * sd
        lo[i] = m - k * sd
    return up, mid, lo


def stochastic(
    h: list[float], l: list[float], c: list[float], n: int = 14, d: int = 3
) -> tuple[list[float | None], list[float | None]]:
    k: list[float | None] = [None] * len(c)
    for i in range(n - 1, len(c)):
        hh = max(h[i - n + 1 : i + 1])
        ll = min(l[i - n + 1 : i + 1])
        k[i] = 100 * (c[i] - ll) / (hh - ll) if hh > ll else 50.0
    valid = [(i, x) for i, x in enumerate(k) if x is not None]
    dline: list[float | None] = [None] * len(c)
    if valid:
        vals = [x for _, x in valid]
        sm = sma(vals, d)
        for (i, _), v in zip(valid, sm):
            dline[i] = v
    return k, dline


def vwap_series(h: list[float], l: list[float], c: list[float], v: list[float]) -> list[float]:
    """VWAP لنگرشده به ابتدای برش (typical price)."""
    out: list[float] = []
    pv = 0.0
    vv = 0.0
    for i in range(len(c)):
        tp = (h[i] + l[i] + c[i]) / 3
        pv += tp * v[i]
        vv += v[i]
        out.append(pv / vv if vv else c[i])
    return out


def swings(h: list[float], l: list[float], k: int = 2) -> tuple[list[int], list[int]]:
    """پیوت‌های فرکتالی: های‌های بالاتر/پایین‌تر از k کندل دو طرف."""
    hi: list[int] = []
    lo: list[int] = []
    for i in range(k, len(h) - k):
        if h[i] == max(h[i - k : i + k + 1]):
            hi.append(i)
        if l[i] == min(l[i - k : i + k + 1]):
            lo.append(i)
    return hi, lo


def linreg(values: list[float]) -> tuple[float, float]:
    """شیب (بر حسب «قیمت به ازای هر کندل») و R² خط رگرسیون."""
    n = len(values)
    if n < 3:
        return 0.0, 0.0
    xs = list(range(n))
    mx = (n - 1) / 2
    my = sum(values) / n
    sxy = sum((xs[i] - mx) * (values[i] - my) for i in range(n))
    sxx = sum((xs[i] - mx) ** 2 for i in range(n))
    syy = sum((values[i] - my) ** 2 for i in range(n))
    slope = sxy / sxx if sxx else 0.0
    r2 = (sxy**2) / (sxx * syy) if sxx and syy else 0.0
    return slope, r2


def volume_profile(
    h: list[float], l: list[float], v: list[float], bins: int = 60
) -> dict:
    """پروفایل حجم: POC و ناحیهٔ ارزش ۷۰٪."""
    if not v:
        return {}
    lo = min(l)
    hi = max(h)
    if hi <= lo:
        return {"poc": lo, "val": lo, "vah": lo, "bins": []}
    step = (hi - lo) / bins
    vols = [0.0] * bins
    for i in range(len(v)):
        a = int((l[i] - lo) / step)
        b = int((h[i] - lo) / step)
        a = max(0, min(bins - 1, a))
        b = max(0, min(bins - 1, b))
        share = v[i] / (b - a + 1)
        for j in range(a, b + 1):
            vols[j] += share
    total = sum(vols)
    poc_i = max(range(bins), key=lambda i: vols[i])
    # گسترش حول POC تا ۷۰٪ حجم
    inside = vols[poc_i]
    lo_i = hi_i = poc_i
    target = total * 0.7
    while inside < target and (lo_i > 0 or hi_i < bins - 1):
        left = vols[lo_i - 1] if lo_i > 0 else -1
        right = vols[hi_i + 1] if hi_i < bins - 1 else -1
        if right >= left:
            hi_i += 1
            inside += right
        else:
            lo_i -= 1
            inside += left
    return {
        "poc": lo + (poc_i + 0.5) * step,
        "val": lo + lo_i * step,
        "vah": lo + (hi_i + 1) * step,
        "bins": [{"low": lo + i * step, "high": lo + (i + 1) * step, "v": vols[i]} for i in range(bins)],
        "total": total,
    }


def fib_levels(lo: float, hi: float) -> dict[str, float]:
    d = hi - lo
    return {
        "0.0": hi,
        "0.236": hi - 0.236 * d,
        "0.382": hi - 0.382 * d,
        "0.5": hi - 0.5 * d,
        "0.618": hi - 0.618 * d,
        "0.786": hi - 0.786 * d,
        "1.0": lo,
        "ext_1.272": hi + 0.272 * d,
        "ext_1.618": hi + 0.618 * d,
    }


def pivots_classic(ph: float, pl: float, pc: float) -> dict[str, float]:
    p = (ph + pl + pc) / 3
    return {
        "P": p,
        "R1": 2 * p - pl,
        "S1": 2 * p - ph,
        "R2": p + (ph - pl),
        "S2": p - (ph - pl),
        "R3": ph + 2 * (p - pl),
        "S3": pl - 2 * (ph - p),
    }


def daily_bars(candles: Candles) -> Candles:
    """کندل‌های روزانه از کندل‌های ریزتر (برای پیوت‌های روز قبل)."""
    if candles.tf == "1d":
        return candles
    out = Candles(tf="1d")
    cur = None
    for i in range(len(candles)):
        d = candles.t[i] - (candles.t[i] % MS_DAY)
        if d != cur:
            cur = d
            out.t.append(d)
            out.o.append(candles.o[i])
            out.h.append(candles.h[i])
            out.l.append(candles.l[i])
            out.c.append(candles.c[i])
            out.v.append(candles.v[i])
            out.qv.append(candles.qv[i])
            out.n.append(candles.n[i])
            out.tbv.append(candles.tbv[i])
        else:
            out.h[-1] = max(out.h[-1], candles.h[i])
            out.l[-1] = min(out.l[-1], candles.l[i])
            out.c[-1] = candles.c[i]
            out.v[-1] += candles.v[i]
            out.qv[-1] += candles.qv[i]
            out.n[-1] += candles.n[i]
            out.tbv[-1] += candles.tbv[i]
    return out


# --------------------------------------------------------------------------- #
# سنجه‌های آماری
# --------------------------------------------------------------------------- #
def log_returns(closes: list[float]) -> list[float]:
    return [
        math.log(closes[i] / closes[i - 1])
        for i in range(1, len(closes))
        if closes[i] > 0 and closes[i - 1] > 0
    ]


def stdev(values: list[float]) -> float:
    n = len(values)
    if n < 2:
        return 0.0
    m = sum(values) / n
    return math.sqrt(sum((x - m) ** 2 for x in values) / (n - 1))


def annualized_vol(closes: list[float], tf: str) -> float:
    rets = log_returns(closes)
    if not rets:
        return 0.0
    per_year = 365 * 24 * 60 / TF_MINUTES[tf]
    return stdev(rets) * math.sqrt(per_year) * 100


def percentile_rank(values: list[float], x: float) -> float:
    clean = [v for v in values if v is not None]
    if not clean:
        return 0.0
    below = sum(1 for v in clean if v <= x)
    return 100 * below / len(clean)


def iso_utc(ms: int | None) -> str | None:
    if ms is None:
        return None
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ms // 1000))


def parse_time(text: str) -> int:
    """«2026-12-20» یا «2026-12-20 14:30» یا ISO کامل → میلی‌ثانیهٔ UTC."""
    text = text.strip()
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return calendar.timegm(time.strptime(text, fmt)) * 1000
        except ValueError:
            continue
    raise ValueError(f"قالب زمان ناشناخته: {text}")


def to_json_ready(obj):
    """None و float های نامعتبر را برای JSON امن می‌کند."""
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return round(obj, 8)
    if isinstance(obj, dict):
        return {k: to_json_ready(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_json_ready(v) for v in obj]
    return obj


def dumps(obj) -> str:
    return json.dumps(to_json_ready(obj), ensure_ascii=False, separators=(",", ":"))

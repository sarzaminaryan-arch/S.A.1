#!/usr/bin/env python3
"""آزمون آفلاین موتور تحلیل درون‌روزی BTCUSDT — بدون نیاز به دادهٔ بازار.

قاعده‌هایی که می‌سنجیم:
  ۱) بازنمونه‌گیری درست تجمیع می‌کند (OHLC، حجم، تعداد معامله) و مرز کندل‌ها را
     از مبدأ UTC می‌شمارد.
  ۲) اندیکاتورها روی سری ساختگی، مقدار ریاضی درست می‌دهند.
  ۳) تحلیل روی یک روند مصنوعی، امتیاز هم‌جهت می‌دهد و کلیدهای گزارش را دارد.
  ۴) زمان‌ها بدون خطای منطقهٔ زمانی رفت‌وبرگشت می‌کنند.

اجرا:  python3 tools/btc-intraday/test_btc_intraday.py   (یا python3 -m pytest -q)
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import analysis as A  # noqa: E402
import btclib as B  # noqa: E402

MIN = 60_000
T0 = 1_767_225_600_000  # 2026-01-01T00:00:00Z — مضرب کامل ۴ ساعت


def make_bars(n: int, start: int = T0, price: float = 50_000.0, step: float = 1.0) -> list[B.Bar]:
    bars = []
    p = price
    for i in range(n):
        o = p
        c = p + step
        bars.append(
            B.Bar(
                t=start + i * MIN,
                o=o,
                h=max(o, c) + 0.5,
                l=min(o, c) - 0.5,
                c=c,
                v=1.0,
                qv=c,
                n=10,
                tbv=0.6,
            )
        )
        p = c
    return bars


# --------------------------------------------------------------- بازنمونه‌گیری
bars = make_bars(60)
hour = B.resample(bars, "1h")
assert len(hour) == 1, "۶۰ کندل ۱-دقیقه باید یک کندل ساعتی بدهد"
assert hour.o[0] == bars[0].o
assert hour.c[0] == bars[-1].c
assert hour.h[0] == max(b.h for b in bars)
assert hour.l[0] == min(b.l for b in bars)
assert abs(hour.v[0] - 60.0) < 1e-9, "حجم باید جمع شود"
assert hour.n[0] == 600, "تعداد معامله باید جمع شود"
assert hour.t[0] == T0, "مرز کندل ساعتی از مبدأ UTC"

four = B.resample(make_bars(600), "4h")  # ۱۰ ساعت → ۲ کندل ۴ ساعته کامل + باقی‌مانده
assert len(four) == 3, f"۱۰ ساعت باید ۳ سهماهانهٔ ناقص/کامل بسازد، شد {len(four)}"
assert four.t[1] - four.t[0] == 4 * 60 * MIN
assert four.t[1] == T0 + 4 * 3600_000, "کندل ۴ ساعته باید روی ۰۴:۰۰ UTC باز شود"

day = B.resample(make_bars(1440 * 2), "1d")
assert len(day) == 2, "دو روز ۱-دقیقه باید دو کندل روزانه بدهد"
assert day.t[0] % B.MS_DAY == 0, "کندل روزانه باید روی نیمه‌شب UTC باز شود"

# ۳۰ دقیقه داده فقط یک کندل ساعتی ناقص می‌سازد، نه دو کندل
partial = B.resample(make_bars(30), "1h")
assert len(partial) == 1

# ----------------------------------------------------------------- اندیکاتورها
closes = [float(x) for x in range(1, 51)]
assert B.sma(closes, 5)[4] == 3.0
assert B.sma(closes, 5)[0] is None
ema = B.ema(closes, 10)
assert ema[8] is None and ema[9] is not None
assert B.rsi([float(x) for x in range(1, 60)], 14)[-1] == 100.0, "سری فقط صعودی → RSI=۱۰۰"
assert B.rsi([float(x) for x in range(60, 1, -1)], 14)[-1] == 0.0, "سری فقط نزولی → RSI=۰"

h = [10, 11, 12, 13, 14, 15]
l = [8, 9, 10, 11, 12, 13]
c = [9, 10, 11, 12, 13, 14]
atr_series = B.atr(h, l, c, 3)
assert atr_series[-1] is not None and atr_series[-1] > 0
tr = B.true_range(h, l, c)
assert tr[0] == 2.0

line, sig, hist = B.macd([float(x) for x in range(1, 80)])
assert line[-1] is not None, "MACD روی سری روندی باید مقدار بدهد"
assert hist[-1] is not None

up, mid, low = B.bollinger([float(x) for x in range(1, 60)], 20, 2.0)
assert up[-1] > mid[-1] > low[-1]

k, d = B.stochastic(h * 5, l * 5, c * 5, 3, 3)
assert 0 <= k[-1] <= 100

slope, r2 = B.linreg([float(x) for x in range(20)])
assert slope == 1.0 and r2 > 0.99

prof = B.volume_profile([100, 101, 102], [98, 99, 100], [1, 10, 1], bins=10)
assert 98 <= prof["poc"] <= 102
assert prof["val"] <= prof["poc"] <= prof["vah"]

fib = B.fib_levels(100.0, 200.0)
assert fib["0.0"] == 200.0 and fib["1.0"] == 100.0 and fib["0.5"] == 150.0

piv = B.pivots_classic(110.0, 90.0, 100.0)
assert piv["P"] == 100.0 and piv["R1"] == 110.0 and piv["S1"] == 90.0

vw = B.vwap_series([2, 2], [0, 0], [1, 1], [1, 3])
assert vw[0] == 1.0 and vw[-1] == 1.0, "VWAP با typical price ثابت نباید تغییر کند"

# --------------------------------------------------------------------- تحلیل
candles = B.resample(make_bars(400, step=5.0), "5m")  # روند صعودی مصنوعی
res = A.analyze(candles)
assert "error" not in res
assert res["bias"]["score"] > 0, "روند صعودی مصنوعی باید امتیاز مثبت بگیرد"
assert res["price"]["last"] > 0
for key in ("meta", "price", "trend", "momentum", "volatility", "volume", "levels", "bias", "scenarios", "narrative"):
    assert key in res, f"کلید {key} در خروجی تحلیل نیست"
assert set(("headline", "bullets", "scenarios", "top_factors", "sessions", "warnings")) <= set(res["narrative"])
assert 0 <= res["volatility"]["atr_pct"] < 100
assert len(res["levels"]["fib"]) >= 7

md = A.to_markdown(res)
assert "# تحلیل درون‌روزی" in md and "امتیاز نهایی" in md

# تحلیل روی سری نزولی → امتیاز منفی
down_bars = make_bars(400, step=-5.0)
down = A.analyze(B.resample(down_bars, "5m"))
assert down["bias"]["score"] < 0

# داده ناکافی → خطای کنترل‌شده، نه استثنا
short = A.analyze(B.resample(make_bars(5), "1h"))
assert short.get("error")

# ---------------------------------------------------------------------- زمان‌ها
assert B.iso_utc(T0) == "2026-01-01T00:00:00Z"
assert B.parse_time("2026-01-01") == T0
assert B.parse_time("2026-01-01 06:30") == T0 + 6 * 3_600_000 + 30 * MIN
assert A.fmt(1234.5) == "1,234.50"

# ------------------------------------------------------------------- برش‌ها
cov = B.coverage()
assert cov["bars"] == 0 or cov["last_ms"] > cov["first_ms"]
if cov["bars"]:
    piece = B.candles_between("15m", cov["last_ms"] - 3 * B.MS_DAY, cov["last_ms"] + MIN)
    assert len(piece) > 100
    assert piece.t[-1] + 15 * MIN <= cov["last_ms"] + MIN
    assert all(piece.t[i] % (15 * MIN) == 0 for i in range(len(piece))), "مرز کندل ۱۵ دقیقه‌ای"


# ------------------------------------------------------ آمار روند (بدون تصویر)
import trend_stats as TS  # noqa: E402


def _saw(n_cycles: int = 6, up_pct: float = 5.0, down_pct: float = 4.0, leg: int = 20, start: float = 100.0):
    """سری ارّه‌ای: هر چرخه یک ساق صعودی up_pct٪ و یک اصلاح down_pct٪ (بزرگ‌تر از آستانه)."""
    highs, lows = [], []
    p = start
    for _ in range(n_cycles):
        for k in range(leg):
            p_step = p * (1 + up_pct / 100 / leg)
            highs.append(max(p, p_step) * 1.0005)
            lows.append(min(p, p_step) * 0.9995)
            p = p_step
        for k in range(leg):
            p_step = p * (1 - down_pct / 100 / leg)
            highs.append(max(p, p_step) * 1.0005)
            lows.append(min(p, p_step) * 0.9995)
            p = p_step
    return highs, lows


_h, _l = _saw()
_piv = TS.zigzag(_h, _l, 3.0)
assert len(_piv) >= 8, f"زیگزاگ باید پیوت‌های سقف/کف را پیدا کند، شد {len(_piv)}"
assert all(a.kind != b.kind for a, b in zip(_piv, _piv[1:])), "پیوت‌ها باید متناوب باشند"
_legs = TS.legs_from_pivots(_piv)
assert len(_legs) == len(_piv) - 1
assert all(l.size_pct >= 3.0 for l in _legs), "هر پا باید حداقل آستانه را داشته باشد"

_s = TS.summarize([1.0, 2.0, 3.0, 4.0, 5.0])
assert _s["n"] == 5 and _s["median"] == 3.0 and _s["min"] == 1.0

_tbl = TS.break_table([
    {"depth_atr": 0.1, "reclaim_bars": 2, "new_extreme_bars": 30, "worse_2atr": False},
    {"depth_atr": 3.0, "reclaim_bars": None, "new_extreme_bars": None, "worse_2atr": True},
])
assert _tbl["all"]["n"] == 2 and _tbl["all"]["reclaim_pct"] == 50.0
assert _tbl["by_depth"], "جدول عمق شکست باید پر شود"

# ------------------------------------------------------- تصویر (اختیاری)
try:
    import matplotlib  # noqa: F401
    import arabic_reshaper  # noqa: F401
    from bidi.algorithm import get_display  # noqa: F401
except ImportError:
    print("توجه: matplotlib/arabic-reshaper نصب نیست؛ آزمون تصویر رد شد (اختیاری).")
else:
    import tempfile
    import chart_image as CI

    assert CI.fa("خوانش") != "خوانش", "متن فارسی باید شکل‌دهی و راست‌به‌چپ شود"
    assert cov["bars"] > 0, "برای آزمون تصویر، دادهٔ محلی لازم است"
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "smoke.png"
        info = CI.render("15m", cov["last_ms"] - 3 * B.MS_DAY, cov["last_ms"] + B.MS_MIN, out, panels="vol,rsi")
        assert out.exists() and out.stat().st_size > 20_000, "تصویر تولید نشد"
        out2 = Path(tmp) / "smoke-line.png"
        CI.render("1h", cov["last_ms"] - 5 * B.MS_DAY, cov["last_ms"] + B.MS_MIN, out2,
                  style="line", swing_k=2, ema_keys=(20, 50),
                  show_levels=False, panels="vol")
        assert out2.exists() and out2.stat().st_size > 20_000, "تصویر خطی تولید نشد"
        assert len(info["levels"]["fib"]) >= 7



if cov["bars"] > 500:
    _c = B.candles_between("1h", cov["first_ms"], cov["last_ms"] + B.MS_MIN).closed()
    _r = TS.analyze(_c, 3.0, 0.8)
    assert _r["legs"]["total"] > 50
    assert _r["pullbacks"]["total"] > 50
    assert 0 <= _r["pullbacks"]["up"]["continue_pct"] <= 100
    assert _r["breaks"]["up"]["all"]["n"] > 5
    assert TS.to_markdown(_r).count("|") > 50

# --- شبیه‌سازی هج (hedge_sim) ------------------------------------------------
import hedge_sim as HS  # noqa: E402

_be = HS.breakeven_table(100.0, 0.05, 0.01)
assert abs(_be["both_legs_round_trip"] - 0.24) < 1e-9, "هزینهٔ چرخهٔ کامل دو پا باید ۰٫۲۴ دلار باشد"
assert abs(_be["monthly_bleed_full_hedge"] - 172.8) < 1e-6

if cov["bars"] > 5_000:
    _hc = B.candles_between("1m", cov["last_ms"] - 2 * B.MS_DAY, cov["last_ms"] + B.MS_MIN).closed()
    _hold = HS.run_variant(_hc, "hold", 10_000.0, 100.0, 1.0, 1.0, 0.05, 0.01, None)
    assert abs(_hold["gross_pnl"]) < 1e-6, "هج متقارن باید سود ناخالص صفر بدهد"
    assert _hold["net_pnl"] < 0 and abs(_hold["net_pnl"] + _hold["fees_paid"]) < 1e-6
    _tp = HS.run_variant(_hc, "tp_sl", 10_000.0, 100.0, 1.0, 1.0, 0.05, 0.01, None)
    assert _tp["trades"] > 0 and _tp["win_rate"] is not None
    assert _tp["net_pnl"] < _hold["net_pnl"], "چرخهٔ بیشتر ⇒ هزینهٔ بیشتر"
    assert _hold["curve"] and len(_hold["curve"]) > 10, "منحنی سرمایه باید ساخته شود"

print("همهٔ آزمون‌های موتور تحلیل درون‌روزی BTCUSDT پاس شد ✓")

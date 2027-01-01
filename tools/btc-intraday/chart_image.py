#!/usr/bin/env python3
"""رندر تصویری (PNG) از هر برش زمانی BTCUSDT — نمودار شمعی + اندیکاتورها + تحلیل.

این ماژول همان خروجی `analysis.analyze` را می‌گیرد و به تصویر تبدیل می‌کند تا
پاسخ‌ها را بتوان با نمودار نشان داد. برای متن فارسی از فونت Vazirmatn
(`fonts/`، مجوز OFL) و arabic-reshaper/python-bidi استفاده می‌شود.

پیش‌نیاز اختیاری (فقط برای تصویر؛ بقیهٔ ابزار بدون آن کار می‌کند):
    python3 -m pip install matplotlib arabic-reshaper python-bidi

اجرا:
    python3 tools/btc-intraday/chart_image.py --tf 1d --last 365d --out year.png
    python3 tools/btc-intraday/chart_image.py --tf 15m --start "2026-12-23" --end "2026-12-27" --out zoom.png
"""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import analysis as A  # noqa: E402
import btclib as B  # noqa: E402

HERE = Path(__file__).resolve().parent
FONT_DIR = HERE / "fonts"

BG = "#0b0e11"
PANEL = "#11161c"
GRID = "#22303d"
TXT = "#e7edf3"
MUTED = "#8b9bab"
UP = "#26a69a"
DOWN = "#ef5350"
EMA_COLORS = {20: "#f5c542", 50: "#4c8dff", 200: "#c77dff"}


def _require_deps():
    try:
        import matplotlib  # noqa: F401
        import arabic_reshaper  # noqa: F401
        from bidi.algorithm import get_display  # noqa: F401
    except ImportError as exc:  # pragma: no cover - راهنمای نصب
        raise SystemExit(
            "برای تولید تصویر این بسته‌ها لازم‌اند:\n"
            "  python3 -m pip install matplotlib arabic-reshaper python-bidi\n"
            f"({exc})"
        ) from exc


def _setup_fonts() -> str:
    from matplotlib import font_manager as fm

    for name in ("Vazirmatn-Regular.ttf", "Vazirmatn-Bold.ttf"):
        path = FONT_DIR / name
        if path.exists():
            fm.fontManager.addfont(str(path))
    return "Vazirmatn"


def fa(s: str) -> str:
    """شکل‌دهی و ترتیب راست‌به‌چپ متن فارسی برای matplotlib."""
    import arabic_reshaper
    from bidi.algorithm import get_display

    return get_display(arabic_reshaper.reshape(str(s)))


def _dt(ms: int) -> datetime:
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)


def render(
    tf: str,
    start_ms: int,
    end_ms: int,
    out: Path,
    store: Path | str = B.DEFAULT_STORE,
    width: float = 15.0,
    height: float | None = None,
    panels: str = "vol,rsi",
    title: str | None = None,
    dpi: int = 130,
) -> dict:
    """رندر یک برش به PNG؛ دیکشنری تحلیل را برمی‌گرداند."""
    _require_deps()
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    font = _setup_fonts()
    plt.rcParams.update(
        {
            "font.family": font,
            "figure.facecolor": BG,
            "axes.facecolor": PANEL,
            "axes.edgecolor": GRID,
            "axes.labelcolor": MUTED,
            "text.color": TXT,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "grid.color": GRID,
            "grid.alpha": 0.5,
            "figure.autolayout": False,
        }
    )

    candles = B.candles_between(tf, start_ms, end_ms, store)
    info = A.analyze(candles)
    if info.get("error"):
        raise SystemExit(f"{info['error']} — {info.get('detail','')}")
    c = candles.closed()

    want = [p.strip() for p in panels.split(",") if p.strip()]
    rows = [3.2] + [1.05 for _ in want]
    height = height or (2.6 + 1.15 * len(want))
    fig = plt.figure(figsize=(width, height), dpi=dpi)
    gs = fig.add_gridspec(len(rows), 1, height_ratios=rows, hspace=0.06, left=0.055, right=0.985, top=0.885, bottom=0.09)
    ax = fig.add_subplot(gs[0])
    axes = {"main": ax}
    for i, name in enumerate(want, start=1):
        axes[name] = fig.add_subplot(gs[i], sharex=ax)

    times = [_dt(t) for t in c.t]
    x = mdates.date2num(times)
    step = B.TF_MINUTES[tf] * B.MS_MIN / 86_400_000.0  # عرض کندل برحسب روز (matplotlib date)
    dense = len(c) > 260

    # ---- کندل‌ها ----
    if dense:
        segs_up, segs_dn = [], []
        for i in range(len(c)):
            seg = [(x[i], c.l[i]), (x[i], c.h[i])]
            (segs_up if c.c[i] >= c.o[i] else segs_dn).append(seg)
        ax.add_collection(LineCollection(segs_up, colors=UP, linewidths=0.7, alpha=0.95))
        ax.add_collection(LineCollection(segs_dn, colors=DOWN, linewidths=0.7, alpha=0.95))
        ax.set_xlim(x[0] - step, x[-1] + step)
        for key, color, lw in ((20, EMA_COLORS[20], 0.9), (50, EMA_COLORS[50], 0.9), (200, EMA_COLORS[200], 0.9)):
            series = info["series"][f"ema{key}"]
            ys = [v for v in series]
            ax.plot(x, ys, color=color, linewidth=lw, alpha=0.9, label=f"EMA{key}")
    else:
        band = step * 0.62
        for i in range(len(c)):
            color = UP if c.c[i] >= c.o[i] else DOWN
            ax.plot([x[i], x[i]], [c.l[i], c.h[i]], color=color, linewidth=0.8, solid_capstyle="round")
            lo, hi = min(c.o[i], c.c[i]), max(c.o[i], c.c[i])
            ax.add_patch(
                plt.Rectangle(
                    (x[i] - band / 2, lo), band, max(hi - lo, 1e-9),
                    facecolor=color, edgecolor=color, linewidth=0.5, alpha=0.95,
                )
            )
        ax.set_xlim(x[0] - step, x[-1] + step)
        for key in (20, 50, 200):
            ax.plot(x, info["series"][f"ema{key}"], color=EMA_COLORS[key], linewidth=1.0, alpha=0.95, label=f"EMA{key}")
        if info["series"].get("vwap"):
            ax.plot(x, info["series"]["vwap"], color="#26c6da", linewidth=0.9, linestyle="--", alpha=0.85, label="VWAP")
        if info["series"].get("bb_up"):
            ax.plot(x, info["series"]["bb_up"], color=MUTED, linewidth=0.7, linestyle=":", alpha=0.8)
            ax.plot(x, info["series"]["bb_lo"], color=MUTED, linewidth=0.7, linestyle=":", alpha=0.8)

    # ---- سطوح کلیدی ----
    levels = info["levels"]
    price = info["price"]["last"]
    line_specs = []
    for i, item in enumerate(levels["resistance"][:3]):
        line_specs.append((item["price"], DOWN, f"R{i+1}*" if i == 0 else f"R{i+1}"))
    for i, item in enumerate(levels["support"][:3]):
        line_specs.append((item["price"], UP, f"S{i+1}*" if i == 0 else f"S{i+1}"))
    line_specs.append((levels["poc"], "#f0b429", "POC"))
    # برچسب سطوح با جلوگیری از روی‌هم‌افتادن (جابه‌جایی عمودی حداقلی)
    span = max(c.h) - min(c.l)
    min_gap = span * 0.032
    used: list[float] = []
    for lvl, color, label in sorted(line_specs, key=lambda d: d[0]):
        ax.axhline(lvl, color=color, linewidth=0.7, alpha=0.5, linestyle="--")
        y_lab = lvl
        while any(abs(y_lab - u) < min_gap for u in used):
            y_lab += min_gap
        used.append(y_lab)
        ax.text(x[-1] + step * 2.5, y_lab, f" {label} {lvl:,.0f}", color=color, fontsize=7, va="center", ha="left")
    ax.axhline(price, color=TXT, linewidth=0.6, alpha=0.35)
    ax.set_xlim(x[0] - step * 0.8, x[-1] + step * 18)  # فضای برچسب سطوح در سمت راست
    ax.set_ylim(min(c.l) - (info["volatility"]["atr"] * 0.6), max(c.h) + info["volatility"]["atr"] * 0.6)

    if title:
        ax.set_title(fa(title), loc="right", fontsize=11.5, color=TXT, pad=10)
    handles = [plt.Line2D([], [], color=EMA_COLORS[20], lw=1.2, label="EMA20"),
               plt.Line2D([], [], color=EMA_COLORS[50], lw=1.2, label="EMA50"),
               plt.Line2D([], [], color=EMA_COLORS[200], lw=1.2, label="EMA200")]
    if not dense and info["series"].get("vwap"):
        handles.append(plt.Line2D([], [], color="#26c6da", lw=1.0, ls="--", label="VWAP"))
    leg = ax.legend(handles=handles, loc="upper left", fontsize=7.5, frameon=False, ncol=len(handles))
    for text in leg.get_texts():
        text.set_color(MUTED)
    ax.yaxis.tick_left()  # مقیاس قیمت سمت چپ تا برچسب سطوح در راست جا شود
    ax.yaxis.set_label_position("left")
    ax.grid(True, axis="y", linewidth=0.5)
    ax.tick_params(labelbottom=False, labelsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_ylabel(fa("قیمت (دلار)"), fontsize=8)

    # سرنویس‌ها چپ‌چین‌اند و متن تاریخ‌دار همیشه ASCII است تا دوسویه‌نویسی (BiDi)
    # ترتیب تاریخ و عدد را جابه‌جا نکند. فارسی فقط در خط مستقل و بدون واژهٔ لاتین.
    head = (
        f"BTCUSDT · {tf} · {A.clock(c.t[0])[:16]} to {A.clock(c.t[-1] + B.TF_MINUTES[tf]*B.MS_MIN)[:16]} UTC"
        f"  ·  READ: {info['bias']['label_en']}  ·  SCORE {info['bias']['score']:+.0f}/100"
    )
    fig.text(0.055, 0.966, head, fontsize=9, color=TXT, ha="left")
    sub = (
        f"{price:,.2f} USDT   {info['price']['change_pct']:+.2f}%   "
        f"range {info['price']['low']:,.0f} - {info['price']['high']:,.0f}   "
        f"RSI {info['momentum']['rsi']:.1f}   ATR {info['volatility']['atr']:,.0f} ({info['volatility']['atr_pct']:.2f}%)   "
        f"bars {len(c)}"
    )
    fig.text(0.055, 0.938, sub, fontsize=8.5, color=MUTED, ha="left")
    fig.text(
        0.055, 0.905,
        fa(f"خوانش وضعیت: {info['bias']['label']} · امتیاز جهت‌دار {info['bias']['score']:+.0f} از ۱۰۰"),
        fontsize=9.5, color=TXT, ha="left",
    )

    # ---- پنل‌ها ----
    bottom = ax
    if "vol" in axes:
        av = axes["vol"]
        colors = [UP if c.c[i] >= c.o[i] else DOWN for i in range(len(c))]
        av.bar(x, c.v, width=(step * 0.7 if dense else step * 0.62), color=colors, alpha=0.55, linewidth=0)
        av.set_ylabel(fa("حجم"), fontsize=8)
        av.grid(True, axis="y", linewidth=0.4)
        av.tick_params(labelbottom=False, labelsize=8)
        for side in ("top", "right", "bottom"):
            av.spines[side].set_visible(False)
        bottom = av

    if "rsi" in axes:
        ar = axes["rsi"]
        ar.plot(x, info["series"]["rsi"], color="#e0aaff", linewidth=0.9)
        for lvl, alpha in ((70, 0.4), (50, 0.25), (30, 0.4)):
            ar.axhline(lvl, color="#f0b429" if lvl != 50 else MUTED, linewidth=0.6, alpha=alpha, linestyle="--")
        ar.set_ylim(0, 100)
        ar.set_ylabel(fa("RSI"), fontsize=8)
        ar.grid(True, axis="y", linewidth=0.4)
        ar.tick_params(labelbottom=False, labelsize=8)
        for side in ("top", "right", "bottom"):
            ar.spines[side].set_visible(False)
        bottom = ar

    if "macd" in axes:
        am = axes["macd"]
        hist = [h if h is not None else 0.0 for h in info["series"]["macd_hist"]]
        am.bar(x, hist, width=(step * 0.7 if dense else step * 0.62),
               color=[UP if h >= 0 else DOWN for h in hist], alpha=0.5, linewidth=0)
        am.plot(x, info["series"]["macd"], color="#4c8dff", linewidth=0.8)
        am.plot(x, info["series"]["macd_signal"], color="#f5c542", linewidth=0.8)
        am.set_ylabel(fa("MACD"), fontsize=8)
        am.grid(True, axis="y", linewidth=0.4)
        am.tick_params(labelsize=8)
        for side in ("top", "right"):
            am.spines[side].set_visible(False)
        bottom = am

    bottom.xaxis.set_major_locator(mdates.AutoDateLocator(maxticks=9))
    bottom.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d\n%H:%M" if tf not in ("1d",) else "%Y-%m-%d", tz=timezone.utc))
    bottom.tick_params(labelbottom=True, labelsize=8)

    fig.text(
        0.985, 0.012,
        "data: Binance 1m via GitHub mirror  ·  all times UTC  ·  read of market condition, not investment advice",
        fontsize=7.5, color=MUTED, ha="right",
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor=BG)
    plt.close(fig)
    return info


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="رندر PNG نمودار و تحلیل یک برش BTCUSDT")
    ap.add_argument("--tf", default="15m", choices=list(B.TF_MINUTES))
    ap.add_argument("--start")
    ap.add_argument("--end")
    ap.add_argument("--last")
    ap.add_argument("--store", default=str(B.DEFAULT_STORE))
    ap.add_argument("--out", required=True)
    ap.add_argument("--panels", default="vol,rsi", help="پنل‌های پایین: vol,rsi,macd")
    ap.add_argument("--title")
    ap.add_argument("--width", type=float, default=15.0)
    ap.add_argument("--height", type=float, default=None)
    ap.add_argument("--dpi", type=int, default=130)
    args = ap.parse_args(argv)

    start_ms, end_ms = A.resolve_window(args.tf, args.start, args.end, args.last, args.store)
    t0 = time.time()
    info = render(
        args.tf, start_ms, end_ms, Path(args.out),
        store=args.store, width=args.width, height=args.height,
        panels=args.panels, title=args.title, dpi=args.dpi,
    )
    print(f"تصویر نوشته شد: {args.out} ({Path(args.out).stat().st_size/1024:.0f}KB، {time.time()-t0:.1f}s)")
    print(f"بازه: {info['meta']['start_utc']} → {info['meta']['end_utc']} · {info['meta']['bars']} کندل · امتیاز {info['bias']['score']:+.0f} ({info['bias']['label']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

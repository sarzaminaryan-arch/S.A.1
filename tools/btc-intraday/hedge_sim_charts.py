#!/usr/bin/env python3
"""نمودارهای شبیه‌سازی «لانگ و شورت همزمان» (`hedge_sim.py`) — نیازمند matplotlib."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import chart_image as CI  # noqa: E402

BG, PANEL, GRID, TXT, MUTED = CI.BG, CI.PANEL, CI.GRID, CI.TXT, CI.MUTED
UP, DOWN = CI.UP, CI.DOWN
ACCENT, AMBER, PURPLE = "#4c8dff", "#f0b429", "#c77dff"

LABELS = {
    "hold": ("A) هج کامل بدون مدیریت", MUTED),
    "tp_sl": ("B) TP/SL متقارن", ACCENT),
    "tp_only": ("C) فقط TP، بازنده رها", AMBER),
    "directional": ("D) جهت‌دار با فیلتر EMA200", PURPLE),
}


def esc(s: str) -> str:
    """جلوگیری از تفسیر «$» به‌عنوان math-text در matplotlib (دو دلار متن را خراب می‌کند)."""
    return str(s).replace("$", r"\$")


def _plt():
    CI._require_deps()
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.family": CI._setup_fonts(),
            "figure.facecolor": BG,
            "axes.facecolor": PANEL,
            "axes.edgecolor": GRID,
            "axes.labelcolor": MUTED,
            "text.color": TXT,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "grid.color": GRID,
            "grid.alpha": 0.45,
        }
    )
    return plt


def _style(ax) -> None:
    ax.yaxis.tick_left()
    ax.yaxis.set_label_position("left")
    ax.grid(True, axis="y", linewidth=0.5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def render(res: dict, out_dir: Path) -> None:
    plt = _plt()
    fa = CI.fa
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    p, runs = res["params"], res["runs"]

    fig = plt.figure(figsize=(16.5, 10.5), dpi=125)
    gs = fig.add_gridspec(2, 2, hspace=0.34, wspace=0.18, left=0.06, right=0.98, top=0.9, bottom=0.07)

    # ---------- ۱) منحنی سرمایه
    ax = fig.add_subplot(gs[0, :])
    for key in ("hold", "tp_sl", "tp_only", "directional"):
        r = runs[key]
        if not r["curve"]:
            continue
        xs = [c[0] / 1440 for c in r["curve"]]
        ys = [c[1] for c in r["curve"]]
        label, color = LABELS[key]
        ax.plot(xs, ys, color=color, linewidth=1.7, label=esc(fa(f"{label}  ({r['net_pnl']:+,.2f}$)")))
    ax.axhline(p["equity"], color=TXT, linewidth=0.7, linestyle="--", alpha=0.35)
    ax.set_xlabel(fa("روز از شروع آزمون"), fontsize=9)
    ax.set_ylabel(fa("ارزش حساب (دلار)"), fontsize=9)
    ax.set_title(fa("۱) سرمایهٔ ۱۰٬۰۰۰ دلاری در چهار حالت — هر پا ۱۰۰ دلار، TP/SL یک درصد"), fontsize=11.5, loc="right", color=TXT)
    _style(ax)
    leg = ax.legend(fontsize=8.5, frameon=False, loc="lower left")
    for t in leg.get_texts():
        t.set_color(MUTED)

    # ---------- ۲) ناخالص / کارمزد / خالص
    ax2 = fig.add_subplot(gs[1, 0])
    keys = ["hold", "tp_sl", "tp_only", "directional"]
    xs = range(len(keys))
    w = 0.26
    ax2.bar([x - w for x in xs], [runs[k]["gross_pnl"] for k in keys], width=w, color=UP, alpha=0.9, label=fa("سود ناخالص"))
    ax2.bar(list(xs), [-runs[k]["fees_paid"] for k in keys], width=w, color=DOWN, alpha=0.9, label=fa("کارمزد و اسلیپیج"))
    ax2.bar([x + w for x in xs], [runs[k]["net_pnl"] for k in keys], width=w, color=ACCENT, alpha=0.9, label=fa("سود خالص"))
    ax2.axhline(0, color=TXT, linewidth=0.7, alpha=0.5)
    ax2.set_xticks(list(xs))
    ax2.set_xticklabels([fa(LABELS[k][0].split(")")[0] + ")") for k in keys], fontsize=8.5)
    ax2.set_ylabel(fa("دلار"), fontsize=9)
    ax2.set_title(fa("۲) سود ناخالص در برابر هزینه — هج متقارن ناخالص صفر است"), fontsize=11, loc="right", color=TXT)
    _style(ax2)
    leg2 = ax2.legend(fontsize=7.5, frameon=False, loc="lower left")
    for t in leg2.get_texts():
        t.set_color(MUTED)

    # ---------- ۳) توزیع سود هر معامله در حالت C
    ax3 = fig.add_subplot(gs[1, 1])
    closed = runs["tp_only"].get("closed", [])
    pnls = [x["pnl"] for x in closed]
    if pnls:
        ax3.hist(pnls, bins=40, color=AMBER, alpha=0.75)
        ax3.axvline(0, color=TXT, linewidth=0.8, alpha=0.5)
        wins = sum(1 for x in pnls if x > 0)
        ax3.text(
            0.02, 0.9,
            esc(fa(f"{len(pnls)} معامله · برد {100*wins/len(pnls):.0f}٪")),
            transform=ax3.transAxes, fontsize=9, color=TXT,
        )
        ax3.text(
            0.02, 0.8,
            esc(fa(f"بدترین معامله {min(pnls):,.2f}$ · بیشترین افت {runs['tp_only']['max_drawdown']:,.2f}$")),
            transform=ax3.transAxes, fontsize=8.5, color=MUTED,
        )
    ax3.set_xlabel(fa("سود/زیان هر معامله (دلار)"), fontsize=9)
    ax3.set_ylabel(fa("تعداد"), fontsize=9)
    ax3.set_title(fa("۳) دام نرخ برد بالا: بردهای ۱ دلاری و باخت‌های بزرگ"), fontsize=11, loc="right", color=TXT)
    _style(ax3)

    rng = p["range"]
    fig.text(
        0.06, 0.958,
        fa("لانگ و شورت هم‌زمان — شبیه‌سازی با دادهٔ یک‌دقیقه‌ای"),
        fontsize=11, color=TXT, ha="left",
    )
    fig.text(
        0.06, 0.930,
        esc(
            f"equity ${p['equity']:,.0f}   |   leg ${p['notional_per_leg']:,.0f}   |   "
            f"{p['days']:.0f} days   |   {rng['start']} to {rng['end']}   |   "
            f"fee {p['fees_pct_per_side']}% + slip {p['slip_pct_per_side']}% per side"
        ),
        fontsize=8, color=MUTED, ha="left", family="monospace",
    )
    fig.text(
        0.06, 0.906,
        esc(
            fa("هزینهٔ هر چرخهٔ کامل") + "  $" + f"{res['costs']['both_legs_round_trip']:.2f}"
            + fa("   ·   اگر ساعتی یک چرخه بزنید") + "  $" + f"{res['costs']['monthly_bleed_full_hedge']:,.1f}"
            + fa(" در ماه")
        ),
        fontsize=8.5, color=MUTED, ha="left",
    )
    fig.text(0.98, 0.012, "BTCUSDT 1m · Binance via GitHub mirror · simulation with taker fees and slippage · not advice",
             fontsize=7.5, color=MUTED, ha="right")

    out = out_dir / "hedge-sim.png"
    fig.savefig(out, facecolor=BG)
    plt.close(fig)
    print(f"نمودار: {out}")

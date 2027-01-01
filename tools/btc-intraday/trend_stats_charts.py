#!/usr/bin/env python3
"""نمودارهای آمار روند یک‌ساعته (`trend_stats.py`) — نیازمند matplotlib.

پیش‌نیاز: python3 -m pip install matplotlib arabic-reshaper python-bidi
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import chart_image as CI  # noqa: E402  (فونت، رنگ و شکل‌دهی فارسی)

BG, PANEL, GRID, TXT, MUTED = CI.BG, CI.PANEL, CI.GRID, CI.TXT, CI.MUTED
UP, DOWN = CI.UP, CI.DOWN
ACCENT, AMBER, PURPLE = "#4c8dff", "#f0b429", "#c77dff"
MIN_N = 15  # کمترین نمونهٔ قابل‌اعتماد برای رسم منحنی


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


def _axis_style(ax) -> None:
    ax.yaxis.tick_left()
    ax.yaxis.set_label_position("left")
    ax.grid(True, axis="y", linewidth=0.5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def render_all(res: dict, sens: list[dict], out_dir: Path) -> None:
    plt = _plt()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    fa = CI.fa

    fig = plt.figure(figsize=(16.5, 15.5), dpi=120)
    gs = fig.add_gridspec(3, 2, hspace=0.42, wspace=0.18, left=0.06, right=0.98, top=0.93, bottom=0.05)

    # ---------------- ۱) توزیع عمق برگشت
    ax0 = fig.add_subplot(gs[0, 0])
    events = res.get("events_raw", [])
    up_d = [min(e["depth"], 130) for e in events if e["trend"] == "up"]
    dn_d = [min(e["depth"], 130) for e in events if e["trend"] == "down"]
    bins = list(range(0, 135, 5))
    ax0.hist(up_d, bins=bins, color=UP, alpha=0.55, label=fa(f"روند صعودی (n={len(up_d)})"))
    ax0.hist(dn_d, bins=bins, color=DOWN, alpha=0.45, label=fa(f"روند نزولی (n={len(dn_d)})"))
    med = res["pullbacks"]["all_depth"]["median"]
    p75 = res["pullbacks"]["all_depth"]["p75"]
    ax0.axvline(med, color=AMBER, linewidth=1.2, linestyle="--")
    ax0.axvline(p75, color=PURPLE, linewidth=1.2, linestyle=":")
    ax0.text(med + 2, ax0.get_ylim()[1] * 0.92, fa(f"میانه {med}٪"), color=AMBER, fontsize=8.5)
    ax0.text(p75 + 2, ax0.get_ylim()[1] * 0.82, fa(f"چارک ۷۵٪ {p75}٪"), color=PURPLE, fontsize=8.5)
    ax0.set_xlabel(fa("عمق برگشت (درصد از صعود/ریزش انباشته)"), fontsize=9)
    ax0.set_ylabel(fa("تعداد رویداد"), fontsize=9)
    ax0.set_title(fa("۱) برگشت‌های درون‌روندی چقدر عمق دارند؟"), fontsize=11, loc="right", color=TXT)
    _axis_style(ax0)
    leg0 = ax0.legend(fontsize=8, frameon=False, loc="center right")
    for t in leg0.get_texts():
        t.set_color(MUTED)

    # ---------------- ۲) احتمال ادامه برحسب عمق
    ax1 = fig.add_subplot(gs[0, 1])
    table = [r for r in res["pullbacks"]["all_table"] if r["n"] >= MIN_N]
    names = {0: "۰–۲۰", 20: "۲۰–۳۰", 30: "۳۰–۴۰", 40: "۴۰–۵۰", 50: "۵۰–۶۲", 61.8: "۶۲–۷۵", 75: "۷۵–۱۰۰", 100: "۱۰۰+"}
    xs = range(len(table))
    cont = [row["continue_pct"] for row in table]
    bars = ax1.bar(xs, cont, color=ACCENT, alpha=0.9, width=0.66)
    for b, row in zip(bars, table):
        ax1.text(b.get_x() + b.get_width() / 2, row["continue_pct"] + 2, f'{row["continue_pct"]:.0f}%',
                 ha="center", fontsize=8.5, color=TXT)
        ax1.text(b.get_x() + b.get_width() / 2, 3, f"n={row['n']}", ha="center", fontsize=7,
                 color="#dfe7ee")
    ax1.axhline(50, color=AMBER, linewidth=0.8, linestyle="--", alpha=0.8)
    ax1.set_xticks(list(xs))
    ax1.set_xticklabels([fa(names.get(row["from"], str(row["from"])) + "٪") for row in table], fontsize=8)
    ax1.set_ylim(0, 105)
    ax1.set_xlabel(fa("عمق برگشت"), fontsize=9)
    ax1.set_ylabel(fa("احتمال ادامهٔ روند (درصد)"), fontsize=9)
    ax1.set_title(fa("۲) هرچه برگشت عمیق‌تر، ادامهٔ روند ضعیف‌تر"), fontsize=11, loc="right", color=TXT)
    _axis_style(ax1)

    # ---------------- ۳) منحنی بقا
    ax2 = fig.add_subplot(gs[1, 0])
    surv = [r for r in res["pullbacks"]["all_survival"] if r["n"] >= MIN_N]
    xs2 = [r["level"] for r in surv]
    ys2 = [r["continue_pct"] for r in surv]
    ax2.plot(xs2, ys2, color=UP, linewidth=2.2, marker="o", markersize=6)
    for x, y, r in zip(xs2, ys2, surv):
        ax2.annotate(f"{y:.0f}%\n(n={r['n']})", (x, y), textcoords="offset points", xytext=(0, -24),
                     ha="center", fontsize=7.5, color=MUTED)
    ax2.set_xlabel(fa("اگر برگشت تا این سطح برسد (درصد از صعود)"), fontsize=9)
    ax2.set_ylabel(fa("احتمال ادامه (درصد)"), fontsize=9)
    ax2.set_ylim(40, 100)
    ax2.set_title(fa("۳) منحنی بقا: روند تا چه عمق برگشتی زنده می‌ماند؟"), fontsize=11, loc="right", color=TXT)
    _axis_style(ax2)

    # ---------------- ۴) شکست کف در روند صعودی
    ax3 = fig.add_subplot(gs[1, 1])
    rows = res["breaks"]["up"]["by_depth"]
    xs3 = list(range(len(rows)))
    w = 0.27
    ax3.bar([x - w for x in xs3], [r["reclaim_pct"] for r in rows], width=w, color=UP, alpha=0.9, label=fa("بازپس‌گیری (فیک‌اوت)"))
    ax3.bar(xs3, [r["new_extreme_pct"] for r in rows], width=w, color=ACCENT, alpha=0.9, label=fa("سقف تازه (ادامه)"))
    ax3.bar([x + w for x in xs3], [r["worse_pct"] for r in rows], width=w, color=DOWN, alpha=0.9, label=fa("افت >۲ATR (برگشت واقعی)"))
    ax3.set_xticks(xs3)
    ax3.set_xticklabels([f"{r['range']}\n(n={r['n']})" for r in rows], fontsize=8)
    ax3.set_ylim(0, 108)
    ax3.set_xlabel(fa("عمق شکست کف (برابر ATR)"), fontsize=9)
    ax3.set_ylabel(fa("احتمال (درصد)"), fontsize=9)
    ax3.set_title(fa("۴) شکست کف در روند صعودی: فیک‌اوت یا برگشت واقعی؟"), fontsize=11, loc="right", color=TXT)
    _axis_style(ax3)
    leg3 = ax3.legend(fontsize=7.5, frameon=False, loc="upper center", ncol=3)
    for t in leg3.get_texts():
        t.set_color(MUTED)

    # ---------------- ۵) شکست سقف در روند نزولی
    ax4 = fig.add_subplot(gs[2, 0])
    rows = res["breaks"]["down"]["by_depth"]
    xs4 = list(range(len(rows)))
    ax4.bar([x - w for x in xs4], [r["reclaim_pct"] for r in rows], width=w, color=DOWN, alpha=0.9, label=fa("بازگشت زیر سقف (فیک‌اوت)"))
    ax4.bar(xs4, [r["new_extreme_pct"] for r in rows], width=w, color=ACCENT, alpha=0.9, label=fa("کف تازه (ادامه)"))
    ax4.bar([x + w for x in xs4], [r["worse_pct"] for r in rows], width=w, color=UP, alpha=0.9, label=fa("صعود >۲ATR (برگشت واقعی)"))
    ax4.set_xticks(xs4)
    ax4.set_xticklabels([f"{r['range']}\n(n={r['n']})" for r in rows], fontsize=8)
    ax4.set_ylim(0, 108)
    ax4.set_xlabel(fa("عمق شکست سقف (برابر ATR)"), fontsize=9)
    ax4.set_ylabel(fa("احتمال (درصد)"), fontsize=9)
    ax4.set_title(fa("۵) شکست سقف در روند نزولی: فیک‌اوت یا برگشت واقعی؟"), fontsize=11, loc="right", color=TXT)
    _axis_style(ax4)
    leg4 = ax4.legend(fontsize=7.5, frameon=False, loc="upper center", ncol=3)
    for t in leg4.get_texts():
        t.set_color(MUTED)

    # ---------------- ۶) حساسیت به آستانه
    ax5 = fig.add_subplot(gs[2, 1])
    colors = [ACCENT, UP, AMBER, PURPLE]
    for i, s in enumerate(sorted(sens, key=lambda d: d["params"]["theta_struct"])):
        rows = [r for r in s["pullbacks"]["all_table"] if r["n"] >= MIN_N]
        ax5.plot([r["from"] for r in rows], [r["continue_pct"] for r in rows], marker="o", markersize=4.5,
                 linewidth=1.5, color=colors[i % 4],
                 label=fa(f"آستانهٔ روند {s['params']['theta_struct']:g}٪ (رویداد {s['pullbacks']['total']})"))
    ax5.set_xlabel(fa("عمق برگشت (درصد)"), fontsize=9)
    ax5.set_ylabel(fa("احتمال ادامه (درصد)"), fontsize=9)
    ax5.set_ylim(35, 102)
    ax5.set_title(fa("۶) حساسیت نتیجه به آستانهٔ تشخیص روند"), fontsize=11, loc="right", color=TXT)
    _axis_style(ax5)
    leg5 = ax5.legend(fontsize=7.5, frameon=False, loc="upper right")
    for t in leg5.get_texts():
        t.set_color(MUTED)

    fig.text(
        0.06, 0.968,
        fa(f"آمار {res['bars']:,} کندل یک‌ساعته BTCUSDT — روند با آستانهٔ {res['params']['theta_struct']:g}٪ · برگشت ریز {res['params']['theta_micro']:g}٪"),
        fontsize=11, color=TXT, ha="left",
    )
    fig.text(
        0.06, 0.947,
        fa(
            f"میانهٔ عمق برگشت {res['pullbacks']['all_depth']['median']}٪ · "
            f"ادامهٔ روند پس از برگشت {res['pullbacks']['up']['continue_pct']}٪ (صعودی) / {res['pullbacks']['down']['continue_pct']}٪ (نزولی) · "
            f"بازپس‌گیری شکست کف {res['breaks']['up']['all']['reclaim_pct']}٪ · بازپس‌گیری شکست سقف {res['breaks']['down']['all']['reclaim_pct']}٪"
        ),
        fontsize=8.5, color=MUTED, ha="left",
    )
    fig.text(0.98, 0.012, "BTCUSDT 1h · Binance 1m via GitHub mirror · descriptive statistics, not investment advice",
             fontsize=7.5, color=MUTED, ha="right")

    out = out_dir / "trend-stats-1h.png"
    fig.savefig(out, facecolor=BG)
    plt.close(fig)
    print(f"نمودار: {out}")

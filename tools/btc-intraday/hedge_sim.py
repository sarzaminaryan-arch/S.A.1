#!/usr/bin/env python3
"""شبیه‌سازی «لانگ و شورت همزمان» روی دادهٔ واقعی ۱-دقیقهٔ BTCUSDT.

پرسش مالک: با ۱۰٬۰۰۰ دلار حساب دمو، بدون توجه به روند، ۱۰۰ دلار لانگ و ۱۰۰ دلار
شورت را همزمان باز کنیم — خوب است؟

این ابزار همان ایده را با ریاضیات و با دادهٔ واقعی می‌سنجد. سه حالت شبیه‌سازی می‌شود:

  A) **هج کامل (hold):** هر دو پا تا پایان دوره باز می‌مانند.
     نتیجهٔ ریاضی: سود/زیان ناخالص دقیقاً صفر است؛ فقط هزینه می‌مانَد.

  B) **TP/SL متقارن (tp_sl):** هر پا هدف +X٪ و حد ضرر −X٪ دارد؛ هر پا بسته شد
     فوراً در قیمت بازار بازگشایی می‌شود تا همیشه دو پا باز باشد (سبک گرید/هج).

  C) **فقط TP، بازنده رها (tp_only):** پا برنده در +X٪ بسته و بازگشایی می‌شود،
     ولی پا بازنده بدون حد ضرر رها می‌شود (سبک «هج کردن ضرر»).

  D) **همان ریسک با فیلتر روند در مقایسه (directional):** فقط یک پا در جهت روند
     (بالای EMA200 لانگ، زیر آن شورت) با همان هدف/حد ضرر — برای مقایسه.

هزینه‌ها واقعی‌اند: کارمزد تیکر (پیش‌فرض ۰٫۰۵٪ فیوچرز)، اسلیپیج ۰٫۰۱٪ هر سمت.
پر شدن TP/SL درون کندل ۱-دقیقه و در حالت ابهام، «بدترین حالت» (SL اول) فرض می‌شود.

اجرا:
    python3 tools/btc-intraday/hedge_sim.py --days 90 --tp 1.0 --fees 0.05
"""

from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import analysis as A  # noqa: E402
import btclib as B  # noqa: E402


@dataclass
class Leg:
    side: str  # "long" | "short"
    entry: float
    notional: float
    opened_i: int
    tp: float | None = None
    sl: float | None = None

    @property
    def qty(self) -> float:
        return self.notional / self.entry


@dataclass
class Sim:
    """وضعیت شبیه‌سازی: پول نقد، پاهای باز، تاریخچه."""

    equity0: float
    fees_pct: float
    slip_pct: float
    tp_pct: float
    sl_pct: float
    legs: list[Leg] = field(default_factory=list)
    realized: float = 0.0
    fees_paid: float = 0.0
    trades: int = 0
    wins: int = 0
    losses: int = 0
    curve: list[tuple[int, float]] = field(default_factory=list)
    closed: list[dict] = field(default_factory=list)

    # ---------- هزینه ----------
    def _cost(self, notional: float) -> float:
        return notional * (self.fees_pct + self.slip_pct) / 100.0

    def open_leg(self, side: str, price: float, notional: float, i: int, use_brackets: bool = True) -> Leg:
        leg = Leg(side, price, notional, i)
        if use_brackets:
            if side == "long":
                leg.tp = price * (1 + self.tp_pct / 100) if self.tp_pct > 0 else None
                leg.sl = price * (1 - self.sl_pct / 100) if self.sl_pct > 0 else None
            else:
                leg.tp = price * (1 - self.tp_pct / 100) if self.tp_pct > 0 else None
                leg.sl = price * (1 + self.sl_pct / 100) if self.sl_pct > 0 else None
        self.fees_paid += self._cost(notional)
        self.legs.append(leg)
        return leg

    def close_leg(self, leg: Leg, price: float, i: int, reason: str) -> None:
        pnl = (price - leg.entry) * leg.qty if leg.side == "long" else (leg.entry - price) * leg.qty
        self.fees_paid += self._cost(leg.notional)
        self.realized += pnl
        self.trades += 1
        if pnl > 0:
            self.wins += 1
        else:
            self.losses += 1
        self.closed.append({"side": leg.side, "pnl": pnl, "reason": reason, "i": i})
        self.legs.remove(leg)

    def mark(self, i: int, price: float) -> float:
        unreal = sum(
            (price - l.entry) * l.qty if l.side == "long" else (l.entry - price) * l.qty for l in self.legs
        )
        eq = self.equity0 + self.realized + unreal - self.fees_paid
        self.curve.append((i, eq))
        return eq


def _hit(leg: Leg, high: float, low: float) -> tuple[str, float] | None:
    """آیا در این کندل TP یا SL خورد؟ در ابهام، SL اول فرض می‌شود (بدترین حالت)."""
    if leg.side == "long":
        if leg.sl is not None and low <= leg.sl:
            return ("sl", leg.sl)
        if leg.tp is not None and high >= leg.tp:
            return ("tp", leg.tp)
    else:
        if leg.sl is not None and high >= leg.sl:
            return ("sl", leg.sl)
        if leg.tp is not None and low <= leg.tp:
            return ("tp", leg.tp)
    return None


def run_variant(
    c: B.Candles,
    variant: str,
    equity: float,
    notional: float,
    tp_pct: float,
    sl_pct: float,
    fees_pct: float,
    slip_pct: float,
    ema: list[float | None] | None = None,
) -> dict:
    sim = Sim(equity, fees_pct, slip_pct, tp_pct, sl_pct)
    n = len(c)

    open_snapshot: list[dict] = []

    def snapshot() -> None:
        open_snapshot.clear()
        for leg in sim.legs:
            px = c.c[-1]
            pnl = (px - leg.entry) * leg.qty if leg.side == "long" else (leg.entry - px) * leg.qty
            open_snapshot.append({"side": leg.side, "entry": round(leg.entry, 2), "pnl": round(pnl, 2)})

    if variant == "hold":
        sim.open_leg("long", c.o[0], notional, 0, use_brackets=False)
        sim.open_leg("short", c.o[0], notional, 0, use_brackets=False)
        for i in range(n):
            sim.mark(i, c.c[i])
        px = c.c[-1]
        snapshot()
        for leg in list(sim.legs):
            sim.close_leg(leg, px, n - 1, "end")

    elif variant in ("tp_sl", "tp_only"):
        use_sl = variant == "tp_sl"
        sim.open_leg("long", c.o[0], notional, 0, use_brackets=True)
        sim.open_leg("short", c.o[0], notional, 0, use_brackets=True)
        if not use_sl:
            for leg in sim.legs:
                leg.sl = None
        for i in range(1, n):
            high, low = c.h[i], c.l[i]
            # بستن پاهایی که سطحشان خورده
            for leg in list(sim.legs):
                hit = _hit(leg, high, low)
                if hit:
                    reason, px = hit
                    sim.close_leg(leg, px, i, reason)
                    # فوراً همان سمت را دوباره باز کن (هج همیشه برقرار)
                    sim.open_leg(leg.side, px, notional, i, use_brackets=True)
                    if not use_sl:
                        for lg in sim.legs:
                            if lg.side == leg.side and lg.sl is not None:
                                lg.sl = None
            sim.mark(i, c.c[i])
        snapshot()
        for leg in list(sim.legs):
            sim.close_leg(leg, c.c[-1], n - 1, "end")

    elif variant == "directional":
        side = None
        for i in range(n):
            e = ema[i] if ema else None
            if e is None:
                sim.mark(i, c.c[i])
                continue
            want = "long" if c.c[i] > e else "short"
            if side != want:
                for leg in list(sim.legs):
                    sim.close_leg(leg, c.c[i], i, "flip")
                sim.open_leg(want, c.c[i], notional, i, use_brackets=True)
                side = want
            for leg in list(sim.legs):
                hit = _hit(leg, c.h[i], c.l[i])
                if hit:
                    reason, px = hit
                    sim.close_leg(leg, px, i, reason)
                    sim.open_leg(leg.side, px, notional, i, use_brackets=True)
            sim.mark(i, c.c[i])
        snapshot()
        for leg in list(sim.legs):
            sim.close_leg(leg, c.c[-1], n - 1, "end")
    else:
        raise ValueError(variant)

    final_eq = sim.equity0 + sim.realized - sim.fees_paid
    pnls = [x["pnl"] for x in sim.closed]
    peak = -1e18
    max_dd = 0.0
    for _, eq in sim.curve:
        peak = max(peak, eq)
        max_dd = min(max_dd, eq - peak)
    return {
        "variant": variant,
        "equity0": equity,
        "final_equity": round(final_eq, 2),
        "net_pnl": round(final_eq - equity, 2),
        "net_pct": round(100 * (final_eq / equity - 1), 3),
        "gross_pnl": round(sim.realized, 2),
        "fees_paid": round(sim.fees_paid, 2),
        "trades": sim.trades,
        "wins": sim.wins,
        "losses": sim.losses,
        "win_rate": round(100 * sim.wins / sim.trades, 1) if sim.trades else None,
        "max_drawdown": round(max_dd, 2),
        "avg_trade": round(st.fmean(pnls), 4) if pnls else None,
        "median_trade": round(st.median(pnls), 4) if pnls else None,
        "worst_trade": round(min(pnls), 2) if pnls else None,
        "best_trade": round(max(pnls), 2) if pnls else None,
        "open_legs_at_end": open_snapshot,
        "open_pnl_at_end": round(sum(x["pnl"] for x in open_snapshot), 2),
        "curve_stride": max(1, len(sim.curve) // 400),
        "curve": [(sim.curve[i][0], round(sim.curve[i][1], 2)) for i in range(0, len(sim.curve), max(1, len(sim.curve) // 400))],
        "closed": sim.closed[:5000],
    }


def breakeven_table(notional: float, fees_pct: float, slip_pct: float) -> dict:
    """هزینهٔ چرخه‌های معاملاتی و نقطهٔ سربه‌سر."""
    per_side = notional * (fees_pct + slip_pct) / 100
    per_leg_rt = 2 * per_side
    both_legs = 2 * per_leg_rt
    return {
        "per_side": round(per_side, 3),
        "per_leg_round_trip": round(per_leg_rt, 3),
        "both_legs_round_trip": round(both_legs, 3),
        "cycles_per_month_at_1h": 30 * 24,
        "monthly_bleed_full_hedge": round(both_legs * 30 * 24, 2),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="شبیه‌سازی لانگ و شورت همزمان با ۱۰٬۰۰۰ دلار دمو")
    ap.add_argument("--equity", type=float, default=10_000.0)
    ap.add_argument("--notional", type=float, default=100.0, help="اندازهٔ هر پا (دلار)")
    ap.add_argument("--tp", type=float, default=1.0, help="هدف سود درصد")
    ap.add_argument("--sl", type=float, default=1.0, help="حد ضرر درصد")
    ap.add_argument("--fees", type=float, default=0.05, help="کارمزد تیکر هر سمت (درصد)")
    ap.add_argument("--slip", type=float, default=0.01, help="اسلیپیج هر سمت (درصد)")
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--start")
    ap.add_argument("--end")
    ap.add_argument("--md")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--charts-dir")
    args = ap.parse_args(argv)

    cov = B.coverage()
    end_ms = B.parse_time(args.end) if args.end else cov["last_ms"] + B.MS_MIN
    start_ms = B.parse_time(args.start) if args.start else end_ms - args.days * B.MS_DAY
    start_ms = max(start_ms, cov["first_ms"] or 0)
    c = B.candles_between("1m", start_ms, end_ms).closed()
    if len(c) < 1000:
        raise SystemExit("کندل کافی نیست.")

    # EMA200 روی ۱-ساعته برای حالت مقایسهٔ جهت‌دار
    ch = B.resample(B.load_1m(start_ms - 300 * B.MS_MIN * 60 // 60, end_ms), "1h")
    ch = ch.closed()
    ema_h = B.ema(ch.c, 200)
    # نگاشت هر کندل ۱-دقیقه به آخرین EMA ساعتیِ معلوم
    ema_map: dict[int, float | None] = {}
    j = 0
    cur: float | None = None
    for i, t in enumerate(c.t):
        while j < len(ch.t) and ch.t[j] <= t:
            cur = ema_h[j] if ema_h[j] is not None else cur
            j += 1
        ema_map[i] = cur
    ema_list = [ema_map[i] for i in range(len(c))]

    runs = {}
    for variant in ("hold", "tp_sl", "tp_only", "directional"):
        runs[variant] = run_variant(
            c, variant, args.equity, args.notional, args.tp, args.sl, args.fees, args.slip, ema_list
        )

    be = breakeven_table(args.notional, args.fees, args.slip)

    res = {
        "params": {
            "equity": args.equity,
            "notional_per_leg": args.notional,
            "gross_exposure": 2 * args.notional,
            "exposure_pct_of_equity": round(100 * 2 * args.notional / args.equity, 2),
            "tp_pct": args.tp,
            "sl_pct": args.sl,
            "fees_pct_per_side": args.fees,
            "slip_pct_per_side": args.slip,
            "bars_1m": len(c),
            "range": {"start": A.clock(c.t[0]), "end": A.clock(c.t[-1])},
            "days": round(len(c) / 1440, 1),
        },
        "costs": be,
        "runs": runs,
    }

    md = to_markdown(res)
    if args.md:
        Path(args.md).parent.mkdir(parents=True, exist_ok=True)
        Path(args.md).write_text(md, encoding="utf-8")
        print(f"گزارش: {args.md}")
    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        slim = json.loads(json.dumps(res))
        for k in slim["runs"]:
            slim["runs"][k]["closed"] = slim["runs"][k]["closed"][:200]
        Path(args.json_out).write_text(json.dumps(slim, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"JSON: {args.json_out}")
    if args.charts_dir:
        try:
            import hedge_sim_charts as HC
        except ImportError as exc:
            print(f"نمودار ساخته نشد: {exc}", file=sys.stderr)
        else:
            HC.render(res, Path(args.charts_dir))
            print(f"نمودارها: {args.charts_dir}")
    if not args.md and not args.json_out:
        print(md)
    return 0


def to_markdown(res: dict) -> str:
    p, cost, runs = res["params"], res["costs"], res["runs"]
    hold, tpsl, tponly, direc = runs["hold"], runs["tp_sl"], runs["tp_only"], runs["directional"]
    L = [
        "# لانگ و شورت همزمان با ۱۰٬۰۰۰ دلار دمو — آزمون با دادهٔ واقعی",
        "",
        f"> بازهٔ آزمون: **{p['range']['start']}** تا **{p['range']['end']}** ({p['days']} روز، {p['bars_1m']:,} کندل ۱-دقیقه)",
        f"> هر پا {p['notional_per_leg']:,.0f} دلار · اهرم ناخالص {p['exposure_pct_of_equity']}٪ سرمایه · "
        f"کارمزد {p['fees_pct_per_side']}٪ + اسلیپیج {p['slip_pct_per_side']}٪ هر سمت · TP {p['tp_pct']}٪ / SL {p['sl_pct']}٪",
        "",
        "## ۰. اول ریاضیات: هج متقارن، سود ناخالص صفر دارد",
        "",
        "اگر دقیقاً هم‌اندازه لانگ و شورت باز شود، حرکت قیمت روی جمع دو پا اثر صفر دارد:",
        "`PnL = (P−P₀)·q + (P₀−P)·q = 0`. پس تنها چیزی که می‌ماند هزینه است:",
        "",
        f"- هزینهٔ هر سمت هر پا: **{cost['per_side']}$** · رفت‌وبرگشت هر پا: {cost['per_leg_round_trip']}$",
        f"- یک چرخهٔ کامل (بستن هر دو پا): **{cost['both_legs_round_trip']}$**",
        f"- اگر هر ساعت یک چرخه بزنید: {cost['monthly_bleed_full_hedge']}$ در ماه (۲۴ ساعت × ۳۰ روز)",
        "",
        "## ۱. نتیجهٔ چهار حالت",
        "",
        "| حالت | سود ناخالص | کارمزد | سود خالص | بازده | معامله | نرخ برد | بیشترین افت |",
        "|---|---|---|---|---|---|---|---|",
    ]
    names = {
        "hold": "A) هج کامل بدون مدیریت",
        "tp_sl": f"B) TP/SL متقارن {p['tp_pct']}٪",
        "tp_only": "C) فقط TP، بازنده رها",
        "directional": "D) جهت‌دار با فیلتر EMA200 (مقایسه)",
    }
    for key in ("hold", "tp_sl", "tp_only", "directional"):
        r = runs[key]
        L.append(
            f"| {names[key]} | {r['gross_pnl']:+,.2f}$ | {r['fees_paid']:,.2f}$ | **{r['net_pnl']:+,.2f}$** | "
            f"{r['net_pct']:+.3f}٪ | {r['trades']} | {r['win_rate']}٪ | {r['max_drawdown']:,.2f}$ |"
        )
    L += [
        "",
        "### جزئیات معامله‌ها",
        "",
        "| حالت | میانهٔ هر معامله | میانگین | بدترین | بهترین |",
        "|---|---|---|---|---|",
    ]
    for key in ("hold", "tp_sl", "tp_only", "directional"):
        r = runs[key]
        L.append(f"| {names[key]} | {r['median_trade']} $ | {r['avg_trade']} $ | {r['worst_trade']} $ | {r['best_trade']} $ |")
    L += [
        "",
        "## ۲. خواندن نتیجه",
        "",
        f"1. **حالت A** دقیقاً همان چیزی است که ریاضی می‌گوید: سود ناخالص صفر و خالص {hold['net_pnl']:+,.2f}$ — فقط هزینه.",
        f"2. **حالت B** (هج با TP/SL متقارن) هم برنده‌ها و بازنده‌ها را جفت‌جفت خنثی می‌کند؛ هر «برد» یک «باخت» هم‌اندازه دارد، "
        f"ولی کارمزد {tpsl['trades']} معامله را می‌پردازید: {tpsl['fees_paid']:,.2f}$ هزینه در برابر {tpsl['gross_pnl']:+,.2f}$ سود ناخالص.",
        f"3. **حالت C** (بازنده رها) در بازه‌های آرام سود کوچک نشان می‌دهد چون ضرر بازنده هنوز «شناسایی» نشده؛ "
        f"افت حساب {tponly['max_drawdown']:,.2f}$ نشان می‌دهد این سود از جیب خودش است.",
        f"4. **حالت D** نشان می‌دهد تفاوت از کجا می‌آید: وقتی یک سمت را حذف می‌کنید (یعنی جهت‌گیری)، "
        f"نتیجه از «صفر منهای هزینه» به {direc['net_pnl']:+,.2f}$ تغییر می‌کند — یعنی سود از فیلتر جهت می‌آید، نه از هج.",
        "",
        "### دریفت هج: چرا این دو پا دیگر هم‌پوشان نیستند",
        "",
        f"- در حالت C، پاها مستقل بازگشایی می‌شوند؛ در پایان دوره پاهای باز: "
        + ("، ".join(f"{('لانگ' if x['side']=='long' else 'شورت')} {x['entry']:,.0f} → {x['pnl']:+,.2f}$" for x in tponly["open_legs_at_end"]) or "—")
        + f" (جمع {tponly['open_pnl_at_end']:+,.2f}$).",
        "- یعنی وقتی فقط برنده را بازگشایی می‌کنید، دو پا در قیمت‌های مختلف لنگر می‌اندازند و «هج» به دو معاملهٔ مستقل تبدیل می‌شود؛ "
        "سود کوچک دفتری، از ضرر بازِ بزرگ تغذیه می‌شود.",
        "",
        "## ۳. پاسخ کوتاه",
        "",
        "- «لانگ و شورت همزمان و هم‌اندازه» = **موقعیت خنثی** با یک هزینهٔ تضمینی. خوب است برای قفل‌کردن موقت ریسک، بد است برای سود.",
        f"- با ۱۰۰ دلار در هر پا و ۱۰٬۰۰۰ دلار سرمایه، هر چرخه حدود **{cost['both_legs_round_trip']}$** هزینه دارد؛ "
        "برای اینکه این کار معنادار شود باید اندازهٔ پا بزرگ یا تعداد چرخه کم شود — و در آن صورت ریسک هم بزرگ می‌شود.",
        "- اگر هدف «سود» است، ناچارید یکی از این‌ها را اضافه کنید: **جهت (فیلتر روند)**، **مدیریت نامتقارن خروج**، یا **بازگشت به میانگین با آستانه**. "
        "هیچ‌کدام «بدون روند» نیست؛ فقط اسمش عوض می‌شود.",
        "- اگر هدف «محافظت» است، هج کامل با اندازهٔ مساوی درست است، ولی بدانید هزینهٔ آن را می‌پردازید (کاملاً مثل بیمه).",
        "",
        "## ۴. هشدارها",
        "",
        "- این شبیه‌سازی روی دادهٔ ۲۰۲۶ (یک رژیم بازار) و با فرض پر شدن کامل در قیمت سطح است؛ در واقعیت اسلیپیج در لحظهٔ خبر بیشتر است.",
        "- حالت‌های B و C با بازگشایی فوری پا، تعداد معامله را زیاد می‌کنند و کارمزد را چند برابر؛ با کارمزد ۰٫۱٪ (اسپات) اعداد بدتر می‌شوند.",
        "- هیچ‌کدام توصیهٔ معاملاتی نیست؛ هدف نشان‌دادن ساختار ریاضی سود/زیان است.",
        "- منبع داده: ۱-دقیقهٔ Binance از آینهٔ گیت‌هابی، آخرین کندل ۲۰۲۶-۱۲-۲۶ ۲۳:۵۹ UTC.",
    ]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())

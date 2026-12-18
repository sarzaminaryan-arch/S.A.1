"""Offline sensitivity simulator comparing live SIS v1 against draft SIS v2 weights.

Does **not** modify any live ``SIS v1`` artifact (which remains locked until
``2027-03-18`` / 27 Esfand 1405). Reuses ``irangeo.engine.composite.compute_sis_scores``
verbatim on verified 31-province data and produces a deterministic Markdown report for
the public 90-day weight review.

Usage:
    python3 -m irangeo simulate-sis-v2 [--write] [--check] [--json-out PATH]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from ..engine.composite import (
    SIS_CLUSTERS,
    SIS_REVIEW_DATE_FA,
    SIS_REVIEW_DATE_ISO,
    SIS_VERSION,
    SisClusterDef,
    SisMetricDef,
    compute_sis_scores,
)
from ..registry import PROVINCE_COUNT, GeoRegistry
from .build_evolution import _load_metric_values

REPO_ROOT = Path(__file__).resolve().parents[2]
DRAFT_SPEC_PATH = REPO_ROOT / "irangeo" / "drafts" / "sis_v2_draft.json"
DEFAULT_REPORT_PATH = REPO_ROOT / "docs" / "iran-city-ranking" / "06-SIS-V2-SENSITIVITY-REPORT.md"


def average_ranks(values: Sequence[float]) -> list[float]:
    """Compute 1-based fractional (midrank) ascending ranks for Spearman correlation."""
    n = len(values)
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman_rho(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Exact tie-adjusted Spearman rank correlation (Pearson correlation of midranks)."""
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("Need two equal-length sequences of length >= 2")
    rx = average_ranks(xs)
    ry = average_ranks(ys)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=True))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx == 0.0 or dy == 0.0:
        return 0.0
    return num / (dx * dy)


def kendall_tau_b(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Exact tie-adjusted Kendall tau-b rank correlation."""
    n = len(xs)
    if n != len(ys) or n < 2:
        raise ValueError("Need two equal-length sequences of length >= 2")
    concordant = 0
    discordant = 0
    ties_x = 0
    ties_y = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = xs[i] - xs[j]
            dy = ys[i] - ys[j]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                ties_x += 1
            elif dy == 0:
                ties_y += 1
            elif (dx > 0 and dy > 0) or (dx < 0 and dy < 0):
                concordant += 1
            else:
                discordant += 1
    denom = math.sqrt((concordant + discordant + ties_x) * (concordant + discordant + ties_y))
    if denom == 0.0:
        return 0.0
    return (concordant - discordant) / denom


def _parse_clusters(raw_clusters: Sequence[Mapping[str, Any]]) -> tuple[SisClusterDef, ...]:
    out: list[SisClusterDef] = []
    for c in raw_clusters:
        metrics = tuple(
            SisMetricDef(
                key=str(m["key"]),
                direction=str(m["direction"]),
                normalization=str(m["normalization"]),
            )
            for m in c["metrics"]
        )
        out.append(
            SisClusterDef(
                key=str(c["key"]),
                label_fa=str(c["label_fa"]),
                short_fa=str(c["label_fa"]),
                weight=int(c["weight"]),
                description_fa="",
                metrics=metrics,
            )
        )
    return tuple(out)


def scale_heritage_weight(
    base_clusters: tuple[SisClusterDef, ...],
    heritage_weight: int,
) -> tuple[SisClusterDef, ...]:
    """Return a copy of ``base_clusters`` with ``heritage_tourism`` set to ``heritage_weight``.

    The remaining ``100 - heritage_weight`` points are distributed proportionally across
    the other clusters using largest-remainder integer rounding so weights sum to 100.
    """
    if not (0 < heritage_weight < 100):
        raise ValueError("heritage_weight must lie in (0, 100)")
    others = [c for c in base_clusters if c.key != "heritage_tourism"]
    heritage = [c for c in base_clusters if c.key == "heritage_tourism"]
    if len(heritage) != 1:
        raise ValueError("Expected exactly one 'heritage_tourism' cluster")

    target_other = 100 - heritage_weight
    sum_other = sum(c.weight for c in others)
    exact = [(c.key, c.weight * target_other / sum_other) for c in others]
    floored = {k: math.floor(v) for k, v in exact}
    remainder = target_other - sum(floored.values())
    by_frac = sorted(exact, key=lambda kv: (-(kv[1] - math.floor(kv[1])), kv[0]))
    for k, _ in by_frac[:remainder]:
        floored[k] += 1

    rebuilt: list[SisClusterDef] = []
    for c in base_clusters:
        w = heritage_weight if c.key == "heritage_tourism" else floored[c.key]
        rebuilt.append(
            SisClusterDef(
                key=c.key,
                label_fa=c.label_fa,
                short_fa=c.short_fa,
                weight=w,
                description_fa=c.description_fa,
                metrics=c.metrics,
            )
        )
    return tuple(rebuilt)


def _compare_variant(
    v1_rows: Sequence[Mapping[str, Any]],
    v2_rows: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    r1 = {str(r["slug"]): r for r in v1_rows}
    r2 = {str(r["slug"]): r for r in v2_rows}
    slugs = sorted(r1.keys())
    s1 = [float(r1[s]["value"]) for s in slugs]
    s2 = [float(r2[s]["value"]) for s in slugs]

    diffs: list[dict[str, Any]] = []
    for s in slugs:
        a = r1[s]
        b = r2[s]
        rank_delta = int(a["rank_country"]) - int(b["rank_country"])
        score_delta = round(float(b["value"]) - float(a["value"]), 2)
        diffs.append(
            {
                "slug": s,
                "name_fa": str(a["name_fa"]),
                "v1_rank": int(a["rank_country"]),
                "v1_score": round(float(a["value"]), 2),
                "v2_rank": int(b["rank_country"]),
                "v2_score": round(float(b["value"]), 2),
                "rank_delta": rank_delta,
                "score_delta": score_delta,
            }
        )

    abs_rank = [abs(d["rank_delta"]) for d in diffs]
    abs_score = [abs(d["score_delta"]) for d in diffs]
    ordered = sorted(diffs, key=lambda d: (d["v2_rank"], d["slug"]))
    gainers = sorted(diffs, key=lambda d: (-d["rank_delta"], -d["score_delta"], d["slug"]))[:5]
    losers = sorted(diffs, key=lambda d: (d["rank_delta"], d["score_delta"], d["slug"]))[:5]

    return {
        "spearman_rho": round(spearman_rho(s1, s2), 4),
        "kendall_tau_b": round(kendall_tau_b(s1, s2), 4),
        "mae_score": round(sum(abs_score) / len(abs_score), 2),
        "max_abs_score_delta": round(max(abs_score), 2),
        "mean_abs_rank_shift": round(sum(abs_rank) / len(abs_rank), 2),
        "max_abs_rank_shift": max(abs_rank),
        "unchanged_ranks": sum(1 for x in abs_rank if x == 0),
        "top_gainers": gainers,
        "top_losers": losers,
        "rows": ordered,
    }


def _swap_labor_with_lfs(
    clusters: tuple[SisClusterDef, ...],
) -> tuple[SisClusterDef, ...]:
    out: list[SisClusterDef] = []
    for c in clusters:
        if c.key == "labor":
            metrics = tuple(
                SisMetricDef("lfs_unemployment", "asc", "percentile")
                if m.key == "unemployment_rate"
                else m
                for m in c.metrics
            )
            out.append(
                SisClusterDef(c.key, c.label_fa, c.short_fa, c.weight, c.description_fa, metrics)
            )
        else:
            out.append(c)
    return tuple(out)


def run_simulation(draft_path: Path = DRAFT_SPEC_PATH) -> dict[str, Any]:
    """Run all draft SIS v2 scenarios against live SIS v1 on verified 31-province data."""
    draft = json.loads(draft_path.read_text(encoding="utf-8"))
    reg = GeoRegistry.load()
    prov_vals, _, _ = _load_metric_values(reg)

    entities = {
        p.slug: {
            "geo_id": p.geo_id,
            "name_fa": p.name_fa,
            "province_geo_id": None,
            "province_slug": None,
            "population": p.population_1395,
            "_total_expected": PROVINCE_COUNT,
        }
        for p in reg.provinces
    }

    v1_payload, _ = compute_sis_scores(entities, prov_vals, level="province", clusters=SIS_CLUSTERS)

    variants_out: dict[str, Any] = {}
    for vkey, vdef in draft["variants"].items():
        clusters = _parse_clusters(vdef["clusters"])
        v2_payload, _ = compute_sis_scores(entities, prov_vals, level="province", clusters=clusters)
        comp = _compare_variant(v1_payload["rows"], v2_payload["rows"])

        lfs_clusters = _swap_labor_with_lfs(clusters)
        v2_lfs, _ = compute_sis_scores(entities, prov_vals, level="province", clusters=lfs_clusters)
        comp_lfs = _compare_variant(v1_payload["rows"], v2_lfs["rows"])

        variants_out[vkey] = {
            "label_fa": vdef["label_fa"],
            "description_fa": vdef["description_fa"],
            "weights": {c.key: c.weight for c in clusters},
            "comparison_census_base": comp,
            "comparison_with_lfs_unemployment": {
                "spearman_rho": comp_lfs["spearman_rho"],
                "kendall_tau_b": comp_lfs["kendall_tau_b"],
                "mae_score": comp_lfs["mae_score"],
                "mean_abs_rank_shift": comp_lfs["mean_abs_rank_shift"],
                "max_abs_rank_shift": comp_lfs["max_abs_rank_shift"],
                "top_gainers": comp_lfs["top_gainers"][:3],
                "top_losers": comp_lfs["top_losers"][:3],
            },
        }

    # Sensitivity sweep on heritage_tourism weight (using v2_doc05 and v2_dedup).
    sweep_out: list[dict[str, Any]] = []
    for vkey in ("v2_doc05", "v2_dedup"):
        base_c = _parse_clusters(draft["variants"][vkey]["clusters"])
        for hw in draft.get("sensitivity_weights_heritage", [8, 12, 16]):
            scaled = scale_heritage_weight(base_c, int(hw))
            payload, _ = compute_sis_scores(entities, prov_vals, level="province", clusters=scaled)
            comp = _compare_variant(v1_payload["rows"], payload["rows"])
            sweep_out.append(
                {
                    "variant": vkey,
                    "heritage_weight": int(hw),
                    "weights": {c.key: c.weight for c in scaled},
                    "spearman_rho": comp["spearman_rho"],
                    "kendall_tau_b": comp["kendall_tau_b"],
                    "mae_score": comp["mae_score"],
                    "mean_abs_rank_shift": comp["mean_abs_rank_shift"],
                    "max_abs_rank_shift": comp["max_abs_rank_shift"],
                }
            )

    return {
        "schema": "irangeo-sis-v2-simulation/1",
        "live_sis_version": SIS_VERSION,
        "review_date_iso": SIS_REVIEW_DATE_ISO,
        "review_date_fa": SIS_REVIEW_DATE_FA,
        "province_count": PROVINCE_COUNT,
        "variants": variants_out,
        "sensitivity_sweep": sweep_out,
    }


def _fmt_delta(d: int) -> str:
    if d > 0:
        return f"+{d} ▲"
    if d < 0:
        return f"{d} ▼"
    return "0 ="


def render_markdown(sim: Mapping[str, Any]) -> str:
    """Render a deterministic Persian Markdown review report (no timestamps)."""
    lines: list[str] = [
        "# گزارش شبیه‌سازی حساسیت `SIS v2` در برابر `SIS v1` (آفلاین — فاز ۱۰)",
        "",
        f"> **هشدار وضعیت:** این گزارش **صرفاً آفلاین** برای جلسهٔ بازنگری عمومی **۹۰روزه** در "
        f"تاریخ **`{sim['review_date_fa']}` (`{sim['review_date_iso']}`)** تهیه شده است. "
        f"شاخص زندهٔ سایت (`SIS v{sim['live_sis_version']}` با ۶ خوشه و وزن‌های "
        "`20/20/20/15/15/10`) **بدون هیچ تغییری قفل باقی مانده است**.",
        "",
        "تولید خودکار و بازتولیدپذیر با:",
        "",
        "```bash",
        "python3 -m irangeo simulate-sis-v2 --check",
        "```",
        "",
        "## ۱. خلاصهٔ مقایسهٔ سناریوها (۳۱ استان)",
        "",
        "| سناریو | پایهٔ بیکاری | Spearman ρ | Kendall τ-b | MAE امتیاز | "
        "میانگین جابه‌جایی رتبه | بیشترین جابه‌جایی |",
        "| --- | --- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for vkey in ("v2_doc05", "v2_dedup"):
        v = sim["variants"][vkey]
        c = v["comparison_census_base"]
        lines.append(
            f"| `{vkey}` — {v['label_fa']} | سرشماری ۱۳۹۵ | "
            f"`{c['spearman_rho']:.4f}` | `{c['kendall_tau_b']:.4f}` | "
            f"`{c['mae_score']:.2f}` | `{c['mean_abs_rank_shift']:.2f}` | "
            f"`{c['max_abs_rank_shift']}` |"
        )
        cl = v["comparison_with_lfs_unemployment"]
        lines.append(
            f"| `{vkey}` + LFS | نیروی کار جاری (LFS) | "
            f"`{cl['spearman_rho']:.4f}` | `{cl['kendall_tau_b']:.4f}` | "
            f"`{cl['mae_score']:.2f}` | `{cl['mean_abs_rank_shift']:.2f}` | "
            f"`{cl['max_abs_rank_shift']}` |"
        )

    lines += [
        "",
        "## ۲. بیشترین صعود و سقوط رتبه‌ای (وزن ۱۲٪ خوشهٔ میراث و گردشگری، پایهٔ ۱۳۹۵)",
        "",
    ]
    for vkey in ("v2_doc05", "v2_dedup"):
        v = sim["variants"][vkey]
        c = v["comparison_census_base"]
        lines.append(f"### `{vkey}` — {v['label_fa']}")
        lines.append("")
        lines.append(v["description_fa"])
        lines.append("")
        lines.append("| جهت | استان | رتبه `v1` | رتبه `v2` | تغییر رتبه | تغییر امتیاز |")
        lines.append("| --- | --- | :---: | :---: | :---: | :---: |")
        for row in c["top_gainers"]:
            lines.append(
                f"| صعود | {row['name_fa']} | {row['v1_rank']} | {row['v2_rank']} | "
                f"`{_fmt_delta(row['rank_delta'])}` | `{row['score_delta']:+.2f}` |"
            )
        for row in c["top_losers"]:
            lines.append(
                f"| سقوط | {row['name_fa']} | {row['v1_rank']} | {row['v2_rank']} | "
                f"`{_fmt_delta(row['rank_delta'])}` | `{row['score_delta']:+.2f}` |"
            )
        lines.append("")

    lines += [
        "## ۳. تحلیل حساسیت وزن خوشهٔ «میراث و گردشگری» (`۸٪`، `۱۲٪`، `۱۶٪`)",
        "",
        "| سناریو | وزن میراث | Spearman ρ | Kendall τ-b | MAE امتیاز | "
        "میانگین جابه‌جایی رتبه | بیشترین جابه‌جایی |",
        "| --- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for item in sim["sensitivity_sweep"]:
        lines.append(
            f"| `{item['variant']}` | **{item['heritage_weight']}٪** | "
            f"`{item['spearman_rho']:.4f}` | `{item['kendall_tau_b']:.4f}` | "
            f"`{item['mae_score']:.2f}` | `{item['mean_abs_rank_shift']:.2f}` | "
            f"`{item['max_abs_rank_shift']}` |"
        )

    lines += [
        "",
        "## ۴. جدول کامل ۳۱ استان (`v1` در برابر `v2_doc05` و `v2_dedup`، وزن ۱۲٪)",
        "",
        "| استان | رتبه `v1` | امتیاز `v1` | رتبه `v2_doc05` | تغییر | رتبه `v2_dedup` | تغییر |",
        "| --- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    doc_rows = {r["slug"]: r for r in sim["variants"]["v2_doc05"]["comparison_census_base"]["rows"]}
    ded_rows = {r["slug"]: r for r in sim["variants"]["v2_dedup"]["comparison_census_base"]["rows"]}
    for slug in sorted(doc_rows, key=lambda s: (doc_rows[s]["v1_rank"], s)):
        a = doc_rows[slug]
        b = ded_rows[slug]
        lines.append(
            f"| {a['name_fa']} | {a['v1_rank']} | `{a['v1_score']:.2f}` | "
            f"{a['v2_rank']} | `{_fmt_delta(a['rank_delta'])}` | "
            f"{b['v2_rank']} | `{_fmt_delta(b['rank_delta'])}` |"
        )

    lines += [
        "",
        "## ۵. نکتهٔ تصمیم‌گیری برای ۲۷ اسفند ۱۴۰۵",
        "",
        "- **هم‌پوشانی شاخص‌ها:** در `v2_doc05`، شاخص `world_honors_total` مجموع "
        "`unesco_wh_dossiers_count` و `unesco_biosphere_count` (همراه با ژئوپارک، شهر خلاق "
        "و روستاهای UN Tourism) را در بر دارد؛ بنابراین اگر اصل «عدم دوباره‌شماری» "
        "`SIS v1` حفظ شود، گزینهٔ `v2_dedup` از نظر روش‌شناختی پاک‌تر است.",
        "- **تکمیل نهایی در بهار ۱۴۰۶:** تا زمانی که پوشش شهرستانی گردشگری/میراث در فاز ۱۱ "
        "کامل نشده، در سطح شهرستان وزن خوشهٔ هفتم (مشابه خوشهٔ جغرافیا در `v1`) روی خوشه‌های "
        "موجود بازتوزیع می‌شود.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="irangeo simulate-sis-v2",
        description="Run offline sensitivity simulation for draft SIS v2 weights.",
    )
    parser.add_argument("--draft", type=Path, default=DRAFT_SPEC_PATH)
    parser.add_argument("--out", type=Path, default=DEFAULT_REPORT_PATH)
    parser.add_argument("--write", action="store_true", help="Write Markdown report to --out.")
    parser.add_argument("--check", action="store_true", help="Exit 1 if --out report is stale.")
    parser.add_argument("--json-out", type=Path, help="Optional path to dump raw JSON results.")
    args = parser.parse_args(argv)

    sim = run_simulation(args.draft)
    md = render_markdown(sim)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps(sim, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    if args.check:
        if not args.out.is_file() or args.out.read_text(encoding="utf-8") != md:
            print(f"ERROR: stale SIS v2 report {args.out}", file=sys.stderr)
            print("Run: python3 -m irangeo simulate-sis-v2 --write", file=sys.stderr)
            return 1
        print(f"OK: {args.out.relative_to(REPO_ROOT)} matches deterministic SIS v2 simulation.")
        return 0

    if args.write:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md, encoding="utf-8", newline="\n")
        print(f"WROTE {args.out.relative_to(REPO_ROOT)} ({len(md.encode('utf-8'))} bytes)")
        return 0

    for vkey in ("v2_doc05", "v2_dedup"):
        c = sim["variants"][vkey]["comparison_census_base"]
        print(
            f"{vkey}: rho={c['spearman_rho']:.4f} tau={c['kendall_tau_b']:.4f} "
            f"mae={c['mae_score']:.2f} mean_shift={c['mean_abs_rank_shift']:.2f} "
            f"max_shift={c['max_abs_rank_shift']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

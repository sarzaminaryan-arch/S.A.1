"""Deterministic Phase 5 Wave 1 raw CSV builder (SCI 1390 & 1395 + GeoRegistry).

Reads the pinned upstream ``jalilian/iran2016census`` archive (commit
``208d713f6fd07073321aa27719bd998d95054d39``, GPL-3.0) together with
``irangeo/registry/masters.json`` and emits the 12 canonical raw CSV files in
``irangeo/raw/`` for the 8 Wave 1 indicators (4 province-only + 4 province &
county). Reuses ``tools/rankings/build_rankings.py`` Table 1 & Table 5 parsers
so every row-sum and column-sum guard is enforced against the original SCI XLS
workbooks.

Requires ``xlrd`` only when executed (not at import time / CI).

Usage:
    python3 -m irangeo.scripts.build_wave1 --zip /tmp/iran2016census.zip [--check]
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from ..registry import NATIONAL_AREA_KM2_1395, NATIONAL_POPULATION_1395, GeoRegistry
from ..specs import SPECS_DIR, load_spec

IRANGEO_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = IRANGEO_DIR.parent
RAW_DIR = IRANGEO_DIR / "raw"

UPSTREAM_ROOT = "iran2016census-208d713f6fd07073321aa27719bd998d95054d39"
NATIONAL_POPULATION_1390 = 75_149_669
TABAS_1390_POPULATION = 69_658
PROVINCE_COUNT = 31
COUNTY_COUNT_1395 = 429
CSV_HEADER = ("geo_id", "raw_value", "denominator", "year", "confidence")


def _fmt_float(value: float, places: int = 8) -> str:
    text = f"{value:.{places}f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def _render_csv(rows: list[tuple[str, str, str, int, str]]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(CSV_HEADER)
    for row in sorted(rows, key=lambda r: r[0]):
        writer.writerow(row)
    return buf.getvalue()


def _load_build_rankings() -> object:
    tools_dir = str(REPO_ROOT / "tools" / "rankings")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    import build_rankings  # type: ignore[import-not-found]

    return build_rankings


def build_wave1_csvs(source_dir: Path) -> dict[str, str]:
    """Extract, cross-check, and format all 12 Wave 1 raw CSV payloads."""
    br = _load_build_rankings()
    reg = GeoRegistry.load()
    provs_by_code = {e.province_code: e for e in reg.provinces}
    counties_by_code = {
        e.official_code: e for e in reg.counties if e.official_code is not None
    }
    assert len(provs_by_code) == PROVINCE_COUNT
    assert len(counties_by_code) == COUNTY_COUNT_1395

    t1 = br.parse_table1(source_dir)  # type: ignore[attr-defined]
    t5 = br.parse_table5(source_dir)  # type: ignore[attr-defined]
    assert set(t1) == set(counties_by_code) == set(t5)
    assert sum(int(r["total"]) for r in t1.values()) == NATIONAL_POPULATION_1395

    # Cross-check Table 5 higher-education active/unemployed against upstream CSV.
    csv_he: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    with (source_dir / "iran2016unemployment.csv").open(encoding="utf-8-sig") as handle:
        for rec in csv.DictReader(handle):
            cc = rec["county_code"].zfill(4)
            val = int(rec["Higher education"])
            if rec["status"] == "Active":
                csv_he[cc][0] += val
            elif rec["status"] == "Unemployed":
                csv_he[cc][1] += val
    for cc, rec in sorted(t5.items()):
        t5_a = int(rec["all"]["active"]["higher"])
        t5_u = int(rec["all"]["unemployed"]["higher"])
        assert t5_a == int(rec["male"]["active"]["higher"]) + int(
            rec["female"]["active"]["higher"]
        ), cc
        assert t5_u == int(rec["male"]["unemployed"]["higher"]) + int(
            rec["female"]["unemployed"]["higher"]
        ), cc
        assert (t5_a, t5_u) == tuple(csv_he[cc]), f"CSV mismatch for {cc}"

    # Read 1390 (2011) census and verify exact total + Tabas boundary transfer.
    p11: dict[str, int] = defaultdict(int)
    tabas_1390 = 0
    with (source_dir / "iran2011census.csv").open(encoding="utf-8-sig") as handle:
        for rec in csv.DictReader(handle):
            pc = rec["province_code"].zfill(2)
            val = int(rec["male"]) + int(rec["female"])
            p11[pc] += val
            if "طبس" in rec["county_name"]:
                assert pc == "21", f"Expected Tabas in Yazd (21) in 1390, got {pc}"
                tabas_1390 += val
    assert sum(p11.values()) == NATIONAL_POPULATION_1390
    assert tabas_1390 == TABAS_1390_POPULATION
    p11["21"] -= tabas_1390
    p11["29"] += tabas_1390
    assert sum(p11.values()) == NATIONAL_POPULATION_1390

    # Aggregate 1395 counts per county and per province strictly from raw integers.
    p_pop: dict[str, int] = defaultdict(int)
    p_youth: dict[str, int] = defaultdict(int)
    p_work: dict[str, int] = defaultdict(int)
    p_elder: dict[str, int] = defaultdict(int)
    p_he_act: dict[str, int] = defaultdict(int)
    p_he_un: dict[str, int] = defaultdict(int)
    p_f_tot: dict[str, int] = defaultdict(int)
    p_f_lit: dict[str, int] = defaultdict(int)
    p_counties: Counter[str] = Counter()

    c_work_rows: list[tuple[str, str, str, int, str]] = []
    c_aging_rows: list[tuple[str, str, str, int, str]] = []
    c_grad_rows: list[tuple[str, str, str, int, str]] = []
    c_flit_rows: list[tuple[str, str, str, int, str]] = []

    for cc, rec1 in sorted(t1.items()):
        rec5 = t5[cc]
        ent = counties_by_code[cc]
        pc = cc[:2]
        assert ent.population_1395 == int(rec1["total"]), cc

        pop = int(rec1["total"])
        ages: dict[int, int] = rec1["ages"]
        youth = sum(int(v) for a, v in ages.items() if a < 15)
        work = sum(int(v) for a, v in ages.items() if 15 <= a <= 64)
        elder = sum(int(v) for a, v in ages.items() if a >= 65)
        assert youth + work + elder == pop

        he_act = int(rec5["all"]["active"]["higher"])
        he_un = int(rec5["all"]["unemployed"]["higher"])
        f_tot = int(rec5["female"]["total"]["total"])
        f_lit = int(rec5["female"]["total"]["literate"])
        assert he_act > 0 and f_tot > 0 and youth > 0

        p_pop[pc] += pop
        p_youth[pc] += youth
        p_work[pc] += work
        p_elder[pc] += elder
        p_he_act[pc] += he_act
        p_he_un[pc] += he_un
        p_f_tot[pc] += f_tot
        p_f_lit[pc] += f_lit
        p_counties[pc] += 1

        c_work_rows.append((ent.geo_id, _fmt_float(work / pop * 100.0), str(pop), 1395, "A"))
        c_aging_rows.append((ent.geo_id, _fmt_float(elder / youth * 100.0), str(youth), 1395, "A"))
        c_grad_rows.append((ent.geo_id, _fmt_float(he_un / he_act * 100.0), str(he_act), 1395, "A"))
        c_flit_rows.append((ent.geo_id, _fmt_float(f_lit / f_tot * 100.0), str(f_tot), 1395, "A"))

    # Verify national sums and weighted spec national_value parity (6 decimals).
    nat_area = sum(int(e.area_km2 or 0) for e in reg.provinces)
    assert nat_area == NATIONAL_AREA_KM2_1395
    assert sum(p_pop.values()) == NATIONAL_POPULATION_1395
    assert sum(p_counties.values()) == COUNTY_COUNT_1395

    expected_national = {
        "population_share": 100.0,
        "population_growth_1390_1395": (
            (NATIONAL_POPULATION_1395 / NATIONAL_POPULATION_1390) ** 0.2 - 1.0
        )
        * 100.0,
        "working_age_share": sum(p_work.values()) / NATIONAL_POPULATION_1395 * 100.0,
        "aging_index": sum(p_elder.values()) / sum(p_youth.values()) * 100.0,
        "graduate_unemployment_rate": sum(p_he_un.values()) / sum(p_he_act.values()) * 100.0,
        "female_literacy_rate": sum(p_f_lit.values()) / sum(p_f_tot.values()) * 100.0,
    }
    for key, val in expected_national.items():
        spec = load_spec(SPECS_DIR / f"{key}.yaml")
        assert spec.national_value is not None, f"Missing national_value in {key}.yaml"
        assert round(spec.national_value, 6) == round(val, 6), (
            f"{key}: spec {spec.national_value} != computed {val:.6f}"
        )

    p_area_rows: list[tuple[str, str, str, int, str]] = []
    p_cnt_rows: list[tuple[str, str, str, int, str]] = []
    p_share_rows: list[tuple[str, str, str, int, str]] = []
    p_growth_rows: list[tuple[str, str, str, int, str]] = []
    p_work_rows: list[tuple[str, str, str, int, str]] = []
    p_aging_rows: list[tuple[str, str, str, int, str]] = []
    p_grad_rows: list[tuple[str, str, str, int, str]] = []
    p_flit_rows: list[tuple[str, str, str, int, str]] = []

    for pc, ent in sorted(provs_by_code.items()):
        assert ent.population_1395 == p_pop[pc], pc
        assert ent.area_km2 is not None and ent.area_km2 > 0
        cagr = ((p_pop[pc] / p11[pc]) ** 0.2 - 1.0) * 100.0
        share = (p_pop[pc] / NATIONAL_POPULATION_1395) * 100.0

        p_area_rows.append((ent.geo_id, str(int(ent.area_km2)), "", 1395, "A"))
        p_cnt_rows.append((ent.geo_id, str(p_counties[pc]), "", 1395, "A"))
        p_share_rows.append(
            (ent.geo_id, _fmt_float(share), str(NATIONAL_POPULATION_1395), 1395, "A")
        )
        p_growth_rows.append((ent.geo_id, _fmt_float(cagr), str(p11[pc]), 1395, "A"))
        p_work_rows.append(
            (ent.geo_id, _fmt_float(p_work[pc] / p_pop[pc] * 100.0), str(p_pop[pc]), 1395, "A")
        )
        p_aging_rows.append(
            (
                ent.geo_id,
                _fmt_float(p_elder[pc] / p_youth[pc] * 100.0),
                str(p_youth[pc]),
                1395,
                "A",
            )
        )
        p_grad_rows.append(
            (
                ent.geo_id,
                _fmt_float(p_he_un[pc] / p_he_act[pc] * 100.0),
                str(p_he_act[pc]),
                1395,
                "A",
            )
        )
        p_flit_rows.append(
            (
                ent.geo_id,
                _fmt_float(p_f_lit[pc] / p_f_tot[pc] * 100.0),
                str(p_f_tot[pc]),
                1395,
                "A",
            )
        )

    return {
        "area_km2_1395_province.csv": _render_csv(p_area_rows),
        "county_count_1395_province.csv": _render_csv(p_cnt_rows),
        "population_share_1395_province.csv": _render_csv(p_share_rows),
        "population_growth_1390_1395_province.csv": _render_csv(p_growth_rows),
        "working_age_share_1395_province.csv": _render_csv(p_work_rows),
        "working_age_share_1395_county.csv": _render_csv(c_work_rows),
        "aging_index_1395_province.csv": _render_csv(p_aging_rows),
        "aging_index_1395_county.csv": _render_csv(c_aging_rows),
        "graduate_unemployment_rate_1395_province.csv": _render_csv(p_grad_rows),
        "graduate_unemployment_rate_1395_county.csv": _render_csv(c_grad_rows),
        "female_literacy_rate_1395_province.csv": _render_csv(p_flit_rows),
        "female_literacy_rate_1395_county.csv": _render_csv(c_flit_rows),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Phase 5 Wave 1 raw CSVs for irangeo.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--zip", type=Path, help="Path to pinned iran2016census zip archive.")
    group.add_argument("--source", type=Path, help="Path to extracted iran2016census directory.")
    parser.add_argument("--check", action="store_true", help="Verify checked-in CSVs match.")
    args = parser.parse_args(argv)

    if args.zip is not None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with zipfile.ZipFile(args.zip) as zf:
                zf.extractall(tmp_path)
            src = tmp_path / UPSTREAM_ROOT
            if not src.is_dir():
                raise SystemExit(f"Expected {UPSTREAM_ROOT}/ inside {args.zip}")
            outputs = build_wave1_csvs(src)
    else:
        outputs = build_wave1_csvs(args.source)

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if args.check:
        mismatches = []
        for name, content in sorted(outputs.items()):
            path = RAW_DIR / name
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                mismatches.append(name)
        if mismatches:
            sys.stderr.write(f"Wave 1 raw CSV mismatch: {', '.join(mismatches)}\n")
            return 1
        print(f"OK: all {len(outputs)} Wave 1 raw CSVs match upstream")
        return 0

    for name, content in sorted(outputs.items()):
        (RAW_DIR / name).write_text(content, encoding="utf-8", newline="")
    print(f"Wrote {len(outputs)} Wave 1 raw CSVs to {RAW_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

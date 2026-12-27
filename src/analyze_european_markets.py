"""
Real-Data European Macroeconomic & Tech Career Hub Analytics (World Bank + Eurostat + UNESCO)
- Loads verified 2023-2025 public macroeconomic panel data into SQLite
- Executes 5 SQL analytical queries (Window Functions, LAG(), Peer Benchmarking)
- Computes Min-Max Normalised Composite Tech-Hub Attractiveness Score (0-100)
- Computes Pearson correlation matrix across real macroeconomic indicators
- Generates 2 executive SVG visualisations for GitHub & live web portfolio
"""

import csv
import html
import json
import os
import sqlite3
from typing import Dict, List
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_CSV = os.path.join(ROOT, "data", "european_macro_worldbank.csv")
DB_PATH = os.path.join(ROOT, "data", "european_macro.db")
SQL_PATH = os.path.join(ROOT, "sql", "macro_analysis.sql")
OUT_DIR = os.path.join(ROOT, "outputs")
SQL_OUT_DIR = os.path.join(OUT_DIR, "sql_results")


def load_database() -> List[Dict]:
    with open(DATA_CSV, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE macro_indicators (
            country TEXT NOT NULL,
            iso3 TEXT NOT NULL,
            year INTEGER NOT NULL,
            gdp_per_capita_usd REAL NOT NULL,
            unemployment_pct REAL NOT NULL,
            cpi_inflation_pct REAL NOT NULL,
            rd_pct_gdp REAL NOT NULL,
            PRIMARY KEY (iso3, year)
        );
        """
    )
    conn.executemany(
        """
        INSERT INTO macro_indicators VALUES (
            :country, :iso3, :year, :gdp_per_capita_usd,
            :unemployment_pct, :cpi_inflation_pct, :rd_pct_gdp
        );
        """,
        rows,
    )
    conn.commit()
    conn.close()
    return rows


def run_sql_queries() -> Dict[str, List[Dict]]:
    os.makedirs(SQL_OUT_DIR, exist_ok=True)
    with open(SQL_PATH, "r", encoding="utf-8") as f:
        raw_sql = f.read()
    statements = [s.strip() for s in raw_sql.split(";") if s.strip()]
    names = [
        "01_snapshot_2025",
        "02_yoy_gdp_growth",
        "03_two_year_expansion_disinflation",
        "04_innovation_archetypes",
        "05_peer_benchmark_spreads",
    ]
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    res = {}
    for name, stmt in zip(names, statements):
        rows = [dict(r) for r in conn.execute(stmt).fetchall()]
        res[name] = rows
        if rows:
            with open(os.path.join(SQL_OUT_DIR, f"{name}.csv"), "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)
    conn.close()
    return res


def compute_attractiveness_index(rows_2025: List[Dict]) -> List[Dict]:
    """
    Composite Market Attractiveness Score (0-100) using transparent Min-Max normalisation:
    - 35% Economic Output (GDP per capita USD — higher is better)
    - 25% Innovation & R&D Intensity (R&D % of GDP — higher is better)
    - 20% Labour Market Strength (Unemployment % — lower is better)
    - 20% Price Stability (CPI Inflation % — lower is better, capped at 10% for linear scale)
    """
    gdps = np.array([float(r["gdp_per_capita_usd"]) for r in rows_2025])
    rds = np.array([float(r["rd_pct_gdp"]) for r in rows_2025])
    unemps = np.array([float(r["unemployment_pct"]) for r in rows_2025])
    cpis = np.minimum(np.array([float(r["cpi_inflation_pct"]) for r in rows_2025]), 10.0)

    def norm_high(a):
        return (a - a.min()) / max(a.max() - a.min(), 1e-9)

    def norm_low(a):
        return (a.max() - a) / max(a.max() - a.min(), 1e-9)

    n_gdp = norm_high(gdps)
    n_rd = norm_high(rds)
    n_unemp = norm_low(unemps)
    n_cpi = norm_low(cpis)

    scored = []
    for i, r in enumerate(rows_2025):
        p_gdp = round(float(n_gdp[i] * 35.0), 1)
        p_rd = round(float(n_rd[i] * 25.0), 1)
        p_unemp = round(float(n_unemp[i] * 20.0), 1)
        p_cpi = round(float(n_cpi[i] * 20.0), 1)
        total = round(p_gdp + p_rd + p_unemp + p_cpi, 1)
        scored.append(
            {
                "country": r["country"],
                "gdp_per_capita_usd": int(float(r["gdp_per_capita_usd"])),
                "rd_pct_gdp": float(r["rd_pct_gdp"]),
                "unemployment_pct": float(r["unemployment_pct"]),
                "cpi_inflation_pct": float(r["cpi_inflation_pct"]),
                "gdp_pts": p_gdp,
                "rd_pts": p_rd,
                "labour_pts": p_unemp,
                "stability_pts": p_cpi,
                "composite_score": total,
            }
        )
    scored.sort(key=lambda x: x["composite_score"], reverse=True)
    return scored


def build_chart_01_gdp_growth(exp_rows: List[Dict], out_path: str):
    rows = sorted(exp_rows, key=lambda r: float(r["gdp_2025_usd"]), reverse=True)
    W, H = 920, 450
    pad_l, pad_r, pad_t, pad_b = 145, 160, 92, 52
    pw, ph = W - pad_l - pad_r, H - pad_t - pad_b
    max_gdp = max(float(r["gdp_2025_usd"]) for r in rows) * 1.12

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif; }</style>',
        '<text x="40" y="36" font-size="19.5" font-weight="700" fill="#0b1c36">Real World Bank Data: European GDP per Capita (2023 vs. 2025)</text>',
        '<text x="40" y="57" font-size="12.5" fill="#64748b">Current USD | 2-Year Cumulative Expansion (%) across 7 Target Career Markets</text>',
        '<rect x="645" y="45" width="13" height="13" rx="2" fill="#94a3b8"/>',
        '<text x="663" y="56" font-size="11.5" font-weight="600" fill="#475569">2023 GDP/Cap</text>',
        '<rect x="765" y="45" width="13" height="13" rx="2" fill="#16335e"/>',
        '<text x="783" y="56" font-size="11.5" font-weight="700" fill="#16335e">2025 GDP/Cap</text>',
    ]

    rh = ph / len(rows)
    for idx, r in enumerate(rows):
        yc = pad_t + idx * rh + rh / 2.0
        g23 = float(r["gdp_2023_usd"])
        g25 = float(r["gdp_2025_usd"])
        gr = float(r["growth_2023_2025_pct"])
        w23 = (g23 / max_gdp) * pw
        w25 = (g25 / max_gdp) * pw
        svg.append(f'<text x="{pad_l - 12}" y="{yc + 4:.1f}" text-anchor="end" font-size="12.5" font-weight="700" fill="#0f172a">{html.escape(r["country"])}</text>')
        svg.append(f'<rect x="{pad_l}" y="{yc - 14:.1f}" width="{w23:.1f}" height="12" rx="3" fill="#94a3b8"/>')
        svg.append(f'<rect x="{pad_l}" y="{yc + 1:.1f}" width="{w25:.1f}" height="14" rx="3" fill="#16335e"/>')
        svg.append(f'<text x="{pad_l + w25 + 8:.1f}" y="{yc + 12:.1f}" font-size="11.5" font-weight="700" fill="#16335e">${g25:,.0f}</text>')
        svg.append(f'<rect x="{W - 110}" y="{yc - 11:.1f}" width="78" height="22" rx="11" fill="#dcfce7"/>')
        svg.append(f'<text x="{W - 71}" y="{yc + 4:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="#166534">+{gr:.1f}%</text>')

    svg.append(f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + ph}" stroke="#94a3b8" stroke-width="1.3"/>')
    svg.append(f'<text x="40" y="{H - 14}" font-size="11" fill="#64748b">Source: Official World Bank WDI (2023-2025) | SQL Query: sql/macro_analysis.sql | Author: Efe Altindag</text>')
    svg.append("</svg>")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(svg))


def build_chart_02_attractiveness_index(scored: List[Dict], out_path: str):
    W, H = 920, 460
    pad_l, pad_r, pad_t, pad_b = 145, 95, 102, 52
    pw, ph = W - pad_l - pad_r, H - pad_t - pad_b

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif; }</style>',
        '<text x="40" y="36" font-size="19.5" font-weight="700" fill="#0b1c36">European Tech &amp; Analytics Hub Attractiveness Index (2025 Real Data)</text>',
        '<text x="40" y="57" font-size="12.5" fill="#64748b">Composite Score (0–100) Weighted Across Output (35%), R&amp;D Innovation (25%), Employment (20%) &amp; Price Stability (20%)</text>',
        # Legend
        '<rect x="40" y="70" width="12" height="12" rx="2" fill="#16335e"/><text x="57" y="80" font-size="11" font-weight="600" fill="#334155">GDP/Cap (35)</text>',
        '<rect x="155" y="70" width="12" height="12" rx="2" fill="#d4a64a"/><text x="172" y="80" font-size="11" font-weight="600" fill="#334155">R&amp;D Intensity (25)</text>',
        '<rect x="295" y="70" width="12" height="12" rx="2" fill="#2b6cb0"/><text x="312" y="80" font-size="11" font-weight="600" fill="#334155">Low Unemp (20)</text>',
        '<rect x="425" y="70" width="12" height="12" rx="2" fill="#16a34a"/><text x="442" y="80" font-size="11" font-weight="600" fill="#334155">Low Inflation (20)</text>',
    ]

    rh = ph / len(scored)
    bar_h = 26
    for idx, r in enumerate(scored):
        yc = pad_t + idx * rh + rh / 2.0
        by = yc - bar_h / 2.0
        svg.append(f'<text x="{pad_l - 12}" y="{yc + 4:.1f}" text-anchor="end" font-size="12.5" font-weight="700" fill="#0f172a">{html.escape(r["country"])}</text>')

        x_cur = pad_l
        for key, col in [("gdp_pts", "#16335e"), ("rd_pts", "#d4a64a"), ("labour_pts", "#2b6cb0"), ("stability_pts", "#16a34a")]:
            w = (r[key] / 100.0) * pw
            if w > 0.5:
                svg.append(f'<rect x="{x_cur:.1f}" y="{by:.1f}" width="{w:.1f}" height="{bar_h}" fill="{col}"/>')
                x_cur += w

        svg.append(f'<text x="{x_cur + 10:.1f}" y="{yc + 4.5:.1f}" font-size="13" font-weight="800" fill="#0b1c36">{r["composite_score"]:.1f} / 100</text>')

    svg.append(f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + ph}" stroke="#94a3b8" stroke-width="1.3"/>')
    svg.append(f'<text x="40" y="{H - 14}" font-size="11" fill="#64748b">Sources: World Bank WDI (2025), Eurostat / ILO Unemployment, UNESCO R&amp;D | Author: Efe Altindag</text>')
    svg.append("</svg>")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(svg))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    load_database()
    sql_res = run_sql_queries()
    rows_2025 = sql_res["01_snapshot_2025"]
    scored = compute_attractiveness_index(rows_2025)

    # Pearson correlations on real 2025 data
    gdps = np.array([float(r["gdp_per_capita_usd"]) for r in rows_2025])
    cpis = np.array([float(r["cpi_inflation_pct"]) for r in rows_2025])
    unemps = np.array([float(r["unemployment_pct"]) for r in rows_2025])
    rds = np.array([float(r["rd_pct_gdp"]) for r in rows_2025])

    corr = {
        "gdp_vs_inflation_r": round(float(np.corrcoef(gdps, cpis)[0, 1]), 3),
        "gdp_vs_unemployment_r": round(float(np.corrcoef(gdps, unemps)[0, 1]), 3),
        "rd_vs_unemployment_r": round(float(np.corrcoef(rds, unemps)[0, 1]), 3),
    }

    build_chart_01_gdp_growth(sql_res["03_two_year_expansion_disinflation"], os.path.join(OUT_DIR, "01_gdp_growth_and_inflation.svg"))
    build_chart_02_attractiveness_index(scored, os.path.join(OUT_DIR, "02_tech_hub_attractiveness_index.svg"))

    summary = {"rankings_2025": scored, "pearson_correlations_2025": corr}
    with open(os.path.join(OUT_DIR, "summary_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

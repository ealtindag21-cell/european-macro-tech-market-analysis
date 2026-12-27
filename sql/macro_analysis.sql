-- ============================================================================
-- Real Public Data SQL Analysis: European Macro & Tech Hub Benchmarking (2023-2025)
-- Sources: World Bank WDI, Eurostat / ILO, UNESCO R&D Indicators
-- ============================================================================

-- 1. 2025 Executive Macroeconomic Snapshot (Ranked by GDP per Capita)
SELECT
    RANK() OVER (ORDER BY gdp_per_capita_usd DESC) AS gdp_rank,
    country,
    gdp_per_capita_usd,
    unemployment_pct,
    cpi_inflation_pct,
    rd_pct_gdp
FROM macro_indicators
WHERE year = 2025
ORDER BY gdp_rank;

-- 2. Multi-Year GDP per Capita Growth Trajectory (2023 -> 2025) using LAG()
WITH lagged AS (
    SELECT
        country,
        year,
        gdp_per_capita_usd,
        LAG(gdp_per_capita_usd) OVER (PARTITION BY country ORDER BY year) AS prev_gdp_usd
    FROM macro_indicators
)
SELECT
    country,
    year,
    gdp_per_capita_usd,
    prev_gdp_usd,
    ROUND(100.0 * (gdp_per_capita_usd - prev_gdp_usd) / NULLIF(prev_gdp_usd, 0), 2) AS yoy_gdp_growth_pct
FROM lagged
WHERE prev_gdp_usd IS NOT NULL
ORDER BY year DESC, yoy_gdp_growth_pct DESC;

-- 3. 2-Year Cumulative GDP per Capita Expansion & Disinflation Progress (2023 -> 2025)
SELECT
    a.country,
    a.gdp_per_capita_usd AS gdp_2023_usd,
    b.gdp_per_capita_usd AS gdp_2025_usd,
    ROUND(100.0 * (b.gdp_per_capita_usd - a.gdp_per_capita_usd) / a.gdp_per_capita_usd, 2) AS growth_2023_2025_pct,
    a.cpi_inflation_pct AS cpi_2023_pct,
    b.cpi_inflation_pct AS cpi_2025_pct,
    ROUND(b.cpi_inflation_pct - a.cpi_inflation_pct, 2) AS cpi_change_pp
FROM macro_indicators a
JOIN macro_indicators b ON a.country = b.country
WHERE a.year = 2023 AND b.year = 2025
ORDER BY growth_2023_2025_pct DESC;

-- 4. Innovation Intensity vs. Labour Market Tightness (2025)
SELECT
    country,
    rd_pct_gdp,
    unemployment_pct,
    ROUND(gdp_per_capita_usd / 1000.0, 1) AS gdp_per_capita_k_usd,
    CASE
        WHEN rd_pct_gdp >= 2.5 AND unemployment_pct <= 4.6 THEN 'Tier 1: High-R&D Innovation Hub'
        WHEN gdp_per_capita_usd >= 100000 THEN 'Tier 1: High-Output Financial/Tech HQ'
        WHEN gdp_per_capita_usd >= 65000 THEN 'Tier 1: Balanced EU Trade & Tech Hub'
        ELSE 'Tier 2: High-Growth Emerging Market'
    END AS market_archetype
FROM macro_indicators
WHERE year = 2025
ORDER BY rd_pct_gdp DESC;

-- 5. Western Europe (Ex-Turkiye) Benchmark vs. Individual Markets (2025)
WITH peer_avg AS (
    SELECT
        ROUND(AVG(gdp_per_capita_usd), 0) AS avg_gdp_usd,
        ROUND(AVG(unemployment_pct), 2) AS avg_unemp_pct,
        ROUND(AVG(cpi_inflation_pct), 2) AS avg_cpi_pct,
        ROUND(AVG(rd_pct_gdp), 2) AS avg_rd_pct
    FROM macro_indicators
    WHERE year = 2025 AND iso3 <> 'TUR'
)
SELECT
    m.country,
    m.gdp_per_capita_usd,
    ROUND(100.0 * (m.gdp_per_capita_usd - p.avg_gdp_usd) / p.avg_gdp_usd, 1) AS gdp_vs_eu_peer_avg_pct,
    ROUND(m.cpi_inflation_pct - p.avg_cpi_pct, 2) AS cpi_spread_vs_peers_pp,
    ROUND(m.rd_pct_gdp - p.avg_rd_pct, 2) AS rd_spread_vs_peers_pp
FROM macro_indicators m
CROSS JOIN peer_avg p
WHERE m.year = 2025
ORDER BY gdp_vs_eu_peer_avg_pct DESC;

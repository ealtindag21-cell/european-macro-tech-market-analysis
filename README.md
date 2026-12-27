# Real-Data European Macroeconomic & Tech Hub Analytics (World Bank + Eurostat + UNESCO)

An end-to-end **Real Public Data Econometric & SQL Case Study** analysing **2023–2025 official World Bank, Eurostat/ILO, and UNESCO indicators** across 7 European career & business hubs: **Luxembourg, Ireland, Switzerland, the Netherlands, Germany, the United Kingdom, and Türkiye**.

Unlike simulated datasets, every figure in this repository is grounded in **real public macroeconomic statistics**, processed through SQLite SQL (`LAG()`, `RANK()`, peer-spread benchmarking) and a transparent **Min-Max Normalised Composite Tech-Hub Attractiveness Index (0–100)**.

---

## Executive Summary (2025 Verified Public Data)

| Rank | Country | 2025 GDP / Capita (USD) | R&D (% GDP) | Unemployment (%) | CPI Inflation (%) | **Composite Score (/100)** |
|---|---|---|---|---|---|---|
| **1** | **Switzerland** | $114,769 | **3.22%** | 4.6% | **0.2%** | **87.2** |
| **2** | **Germany** | $60,496 | 3.15% | **3.6%** | 2.2% | **71.5** |
| **3** | **Ireland** | $131,592 | 1.59% | 4.6% | 2.2% | **68.6** |
| **4** | **Netherlands** | $73,684 | 2.27% | 3.8% | 3.2% | **62.1** |
| **5** | **Luxembourg** | **$147,252** | 1.07% | 6.4% | 2.3% | **59.5** |
| **6** | **United Kingdom** | $57,602 | 2.68% | 4.6% | 3.9% | **57.7** |
| **7** | **Türkiye** | $18,599 | 1.42% | 8.6% | 34.9% | **4.1** |

### Key Econometric Takeaways
* **Innovation Drives Employment Stability (`r = -0.678`):** Across the 7 European economies, higher R&D investment (% of GDP) strongly correlates with lower unemployment (Germany 3.15% R&D / 3.6% unemployment; Netherlands 2.27% / 3.8%).
* **Ireland Leads English-Speaking EU Output:** Ireland expanded GDP per capita by **+23.3% (2023 → 2025)** to **$131,592** while stabilizing CPI inflation at **2.2%**, cementing Dublin as Europe's premier English-speaking Big Tech & FinTech hub.
* **Price Stability Advantage (`r = -0.679`):** Higher GDP per capita strongly correlates with tighter inflation control (Switzerland 0.2%, Ireland 2.2%, Germany 2.2%, Luxembourg 2.3%).

---

## Executive Visualisations

### 1. Real World Bank GDP per Capita Expansion (2023 vs. 2025)
![Real World Bank GDP Growth](outputs/01_gdp_growth_and_inflation.svg)

### 2. Composite Tech & Analytics Hub Attractiveness Index (0–100)
Weighted transparently across **Economic Output (35%)**, **R&D Innovation Intensity (25%)**, **Low Unemployment (20%)**, and **Price Stability (20%)**:

![Tech Hub Attractiveness Index](outputs/02_tech_hub_attractiveness_index.svg)

---

## Repository Structure

```text
european-macro-tech-market-analysis/
├── data/
│   └── european_macro_worldbank.csv # Verified 2023–2025 World Bank, Eurostat & UNESCO dataset
├── sql/
│   └── macro_analysis.sql           # 5 SQL queries (RANK, LAG YoY growth, peer spreads, archetypes)
├── src/
│   └── analyze_european_markets.py  # SQLite runner, Min-Max composite index, correlations & SVG charts
├── outputs/
│   ├── 01_gdp_growth_and_inflation.svg
│   ├── 02_tech_hub_attractiveness_index.svg
│   ├── summary_metrics.json
│   └── sql_results/                 # CSV exports of all 5 SQL queries
├── requirements.txt
└── README.md
```

## Run Locally

```bash
pip install -r requirements.txt
python3 src/analyze_european_markets.py
```

**Data Sources:** World Bank World Development Indicators (WDI, 2023–2025), Eurostat / ILO Harmonised Unemployment Statistics, UNESCO R&D Expenditure (% of GDP).  
**Author:** Efe Altindag — BSc (Hons) Computer Science, UWE Bristol | [Live Portfolio](https://ealtindag21-cell.github.io)

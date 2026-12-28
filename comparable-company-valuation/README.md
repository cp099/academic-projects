# Comparable Company Valuation — Lupin Ltd (`NSE: LUPIN`)

Institutional-grade **Trading Comps (Relative Valuation)** model benchmarking **Lupin Ltd** against 5 Indian formulations-led pharmaceutical peers using consolidated Ind AS financials (`₹ Cr`, snapshot `2026-12-28`).

> **Key Finding:** At **₹2,110/share**, Lupin trades at **10.7× TTM EV/EBITDA** and **18.5× TTM P/E** — a **~55% discount** to the ex-Lupin peer median (**24.1× EV/EBITDA**, **41.1× P/E**) — despite posting **#1 peer-leading EBITDA margin (30.1%)**, **#1 EBIT margin (24.5%)**, **#1 ROE (21.7%)**, and **+10.0% YoY revenue growth** (vs. +5.4% peer median). Across all 4 peer-median methodologies, implied share prices span **₹2,875 – ₹5,398** (+36% to +156% vs. CMP).

---

## Project Structure

```text
comparable-company-valuation/
├── data/
│   └── peer_rationale.md              # Peer inclusion/exclusion screening paper trail
├── model/
│   └── LUPIN_Trading_Comps_Model.xlsx # Dynamic Excel model (Raw_Data + Comps_Model)
├── src/
│   └── generate_charts.py             # Live Excel-to-PNG chart pipeline (300 DPI)
├── charts/
│   ├── 01_multiples_comparison.png    # EV/EBITDA & P/E vs. ex-Lupin peer median
│   ├── 02_margin_vs_multiple.png      # EBITDA Margin % vs. EV/EBITDA scatter
│   └── 03_football_field.png          # Implied share-price Football Field vs. CMP
├── tests/
│   └── test_comps_model.py            # Automated pytest validation suite (8/8 checks)
├── report/
│   ├── LUPIN_Trading_Comps_Tear_Sheet.pages # Editable Apple Pages source (REPORT_DESIGN_SYSTEM.md)
│   └── LUPIN_Trading_Comps_Tear_Sheet.pdf   # Exported 1-page A4 executive PDF tear sheet
├── requirements.txt                   # Pinned Python dependencies
├── LEARNING_LOG.md                    # Concepts, design decisions & bugs caught
└── README.md
```

---

## Peer Group Selection (Indian Formulations Pharma)

| Ticker | Role | Rationale |
| :--- | :--- | :--- |
| `LUPIN` | **Target** | US generics (incl. respiratory/complex) + India branded formulations |
| `SUNPHARMA` | Included | Largest peer; US & India mix *(global specialty premium noted)* |
| `DRREDDY` | Included | US/global generics + India formulations |
| `CIPLA` | Included | Close overlap in India branded + US respiratory/generics |
| `AUROPHARMA` | Included | Pure-generics anchor (US, EU, injectables) |
| `ZYDUSLIFE` | Included | Comparable-scale US generics + India formulations |

*Excluded:* `DIVISLAB` (pure-play API/CDMO), `APOLLOHOSP` (hospitals/retail), `TORNTPHARM` (minimal US generics exposure). Full rationale in [`data/peer_rationale.md`](data/peer_rationale.md).

---

## Valuation Summary (`Comps_Model` Tab)

### Trading Multiples (Snapshot: `2026-12-28`, TTM Consolidated)

| Company | EV (`₹ Cr`) | EV / Rev | EV / EBITDA | EV / EBIT | P/E | EBITDA Margin | ROE | Net Debt / EBITDA |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`LUPIN` (Target)** | **99,300** | **3.2×** | **10.7×** | **13.2×** | **18.5×** | **30.1%** | **21.7%** | **0.3×** |
| `SUNPHARMA` | 4,98,490 | 8.1× | 27.6× | 33.1× | 46.9× | 29.3% | 12.3% | -0.9× |
| `DRREDDY` | 1,17,111 | 3.5× | 24.1× | 43.2× | 41.1× | 14.7% | 7.1% | 0.7× |
| `CIPLA` | 1,22,921 | 4.4× | 25.7× | 35.3× | 43.6× | 17.0% | 8.1% | -0.3× |
| `AUROPHARMA` | 1,09,797 | 3.0× | 14.5× | 19.6× | 27.9× | 20.5% | 10.1% | -0.2× |
| `ZYDUSLIFE` | 1,42,159 | 4.7× | 17.3× | 23.0× | 30.2× | 27.0% | 15.5% | 1.5× |
| **Peer Median (Ex-Lupin)** | — | **4.4×** | **24.1×** | **33.1×** | **41.1×** | **20.5%** | **10.1%** | **-0.2×** |

### Implied Share-Price Range — Lupin Ltd (CMP: `₹2,110`)

| Valuation Basis | 25th Pct | **Median** | 75th Pct | Upside @ Median |
| :--- | :---: | :---: | :---: | :---: |
| `EV / Revenue` | `₹2,318` | **`₹2,875`** | `₹3,085` | **+36.3%** |
| `EV / EBITDA` | `₹3,444` | **`₹4,814`** | `₹5,123` | **+128.2%** |
| `EV / EBIT` | `₹3,724` | **`₹5,398`** | `₹5,764` | **+155.8%** |
| `P / E` | `₹3,442` | **`₹4,693`** | `₹4,972` | **+122.4%** |

---

## Visuals

![Trading Multiples Comparison](charts/01_multiples_comparison.png)
![Quality vs. Valuation Scatter](charts/02_margin_vs_multiple.png)
![Implied Valuation Football Field](charts/03_football_field.png)

---

## Stack, Setup & Verification

- **Stack:** Microsoft Excel (`.xlsx`, Wall Street color-coded live formulas) · Python 3.13 (`openpyxl`, `matplotlib`, `pytest`)
- **Install & Run:**
  ```bash
  pip install -r requirements.txt
  python src/generate_charts.py
  pytest -v tests/test_comps_model.py
  ```
- **Automated Checks:** `8/8` passing (`MODEL_PATH.exists()` guard, snapshot-date parity, EV bridge identity, `PAT` vs. `PBT` regression guard, strict ex-Lupin formula exclusion, implied price reconciliation, zero Excel error tokens).

---

## Methodology Notes & Why the Market May Discount Lupin
- **Executive Tear Sheet:** 1-page A4 PDF summary built in Apple Pages adhering to `REPORT_DESIGN_SYSTEM.md` — see [`report/LUPIN_Trading_Comps_Tear_Sheet.pdf`](report/LUPIN_Trading_Comps_Tear_Sheet.pdf) (source: `.pages`).
- **Conservative EV Bridge:** Deducts `Cash & Cash Equivalents` only (`ST Liquid Investments = 0` pending Current vs. Non-Current Balance Sheet footnote split; `Minority Interest = 0`).
- **Source Verification:** All 66 consolidated raw inputs cross-checked against Screener.in (`Sep 2026` Balance Sheet, `Mar 2026` prior FY Sales, `TTM` P&L).
- **Analytical Nuance:** Multiples alone never prove a stock is mispriced. Potential reasons for Lupin's discount include US generics peak-exclusivity/concentration risk, historical regulatory/FDA overhang, and smaller scale vs. global specialty leader `SUNPHARMA`.
- **AI Transparency:** AI assistance was used to support data cross-checking, workbook styling, chart/test scaffolding, and report drafting; all financial inputs, analytical decisions, formulas, and final outputs were reviewed and verified by the author.

*For educational and portfolio demonstration purposes only — not investment advice.*

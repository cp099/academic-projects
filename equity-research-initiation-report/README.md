# Equity Research Initiation Report — HCL Technologies Ltd (`NSE: HCLTECH`)

> **Rating:** **HOLD** · **CMP:** `₹1,392` · **DCF Fair Value Range:** `₹879 – ₹1,549` *(Base: `₹1,112`, `−20.1%`)*  
> **Author:** Chirag P Patil · **ORCID:** [0009-0006-3111-0028](https://orcid.org/0009-0006-3111-0028)

---

## Problem Statement
Institutional investors evaluate public companies by pairing qualitative business analysis with linked historical financial statements, intrinsic valuation (**DCF**), and relative peer benchmarking (**Trading Comps**). This project builds a complete, reproducible **Equity Research Initiation Report** on **HCL Technologies Ltd (`NSE: HCLTECH`)** from scratch—using consolidated Indian filings in `₹ Crores`—and arrives at an unbiased **HOLD** rating.

## Architecture & Repository Layout

```text
equity-research-initiation-report/
├── data/
│   └── HCLTECH_Screener_Raw.xlsx       # Untouched raw consolidated export (FY17–FY26 + TTM Sep-26)
├── model/
│   └── HCLTECH_Financial_Model.xlsx    # Working 3-statement, DCF & Trading Comps model (Wall Street color-coded)
├── src/
│   └── generate_charts.py              # Reproducible matplotlib chart generator (zero hardcoded history)
├── tests/
│   └── test_model.py                   # Automated pytest validation suite (8/8 passing)
├── charts/
│   ├── 01_revenue_and_margins.png      # Revenue & EBITDA/EBIT margin trend (FY22–FY26)
│   ├── 02_dcf_scenario_valuation.png   # Bear / Base / Bull DCF vs. CMP (₹1,392)
│   └── 03_peer_comps_pe.png            # Indian IT peer TTM P/E vs. Peer Median (ex-HCLTECH)
├── report/
│   ├── HCLTECH_Initiation_Report.pages # Editable Apple Pages source (2-column A4)
│   └── HCLTECH_Initiation_Report.pdf   # Final exported initiation report PDF
├── requirements.txt                    # Pinned minimal Python dependencies
├── .gitignore
├── LEARNING_LOG.md
└── README.md
```

## Tech Stack
- **Modeling:** Microsoft Excel (`.xlsx` — Blue `#0000FF` inputs, Black `#000000` formulas, Green `#008000` cross-sheet links)
- **Analytics & Charting:** Python 3.13 (`openpyxl`, `pandas`, `matplotlib`)
- **Automated Verification:** `pytest` (`tests/test_model.py`)
- **Publication:** Apple Pages (2-column A4 layout exported to PDF)

## Setup & Reproduction

```bash
cd equity-research-initiation-report
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 1. Run automated financial-model validation tests
pytest -v

# 2. Regenerate charts directly from the Excel workbook
python src/generate_charts.py
```

## Key Results & Visuals
- **Historical Performance (FY22–FY26 Consolidated):** Revenue grew from `₹85,651 Cr` to **`₹1,30,144 Cr`** (`+11.2%` YoY in FY26; `11.8%` 10Y CAGR). Operating cash flow conversion stayed **`120.0%–142.9%`** of model Net Profit every single year.
- **Balance Sheet Fortress:** Cash & Bank (`₹23,425 Cr`) minus Borrowings (`₹5,215 Cr`) leaves **`₹18,210 Cr` net cash** (~3× FY22). Balance check equals `0` in every year.
- **5-Year FCFF DCF:** Base Case (`10.0%` rev growth, `17.5%` EBIT margin, `25.0%` tax, `95.0%` FCFF conversion, `12.0%` WACC, `4.5%` terminal growth) yields **EV `₹2,83,514 Cr`**, **Equity Value `₹3,01,724 Cr`**, and **Fair Value `₹1,111.85/share`** (`−20.1%` vs. `₹1,392`). Terminal Value represents **`72.9%`** of EV.
  - Bear: **`₹879`** (`−36.8%`) · Base: **`₹1,112`** (`−20.1%`) · Bull: **`₹1,549`** (`+11.3%`)
- **Trading Comps (TTM P/E):** `HCLTECH` trades at **`19.9x`** vs. Tier-1 Indian IT peer median of **`15.1x`** *(ex-HCLTECH: TCS `16.4x`, INFY `13.9x`, WIPRO `13.7x`, TECHM `30.6x`)*.

![HCLTECH Revenue & Margins](charts/01_revenue_and_margins.png)
![HCLTECH DCF Scenario Range](charts/02_dcf_scenario_valuation.png)
![Indian IT Peer Comps P/E](charts/03_peer_comps_pe.png)

## Data Sources
- **HCL Technologies Investor Relations:** https://www.hcltech.com/investors/results-reports
- **Screener.in (Consolidated):** [HCLTECH](https://www.screener.in/company/HCLTECH/consolidated/) · [TCS](https://www.screener.in/company/TCS/consolidated/) · [INFY](https://www.screener.in/company/INFY/consolidated/) · [WIPRO](https://www.screener.in/company/WIPRO/consolidated/) · [TECHM](https://www.screener.in/company/TECHM/consolidated/)

## Key Learnings
- Consolidated vs. standalone reporting and common-size analysis (`% of Sales`) to uncover operating leverage.
- Separating core operations (EBITDA `+4.9%`) from non-operating items (`Other Income` drop) and reconciling minor `₹10 Cr` minority-interest gaps.
- Building a linked 3-statement model, Gordon Growth FCFF DCF, Bear/Base/Bull sensitivity ranges, and ex-subject peer median comps.
- Writing automated `pytest` accounting checks (`data_only=True`) and maintaining minimal pinned dependencies.

---

*Disclosure: Educational portfolio analysis only — not registered investment advice. The author holds a long position in the covered security.*

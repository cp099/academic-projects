# DCF Valuation Model — Hindustan Unilever Ltd (`NSE: HINDUNILVR`)

An institutional-grade, standalone **Discounted Cash Flow (DCF) Valuation Model** built from scratch in Excel and Python — extending Project 6's verified 3-statement model (`HINDUNILVR_3Statement_Model.xlsx`) into a complete intrinsic valuation framework.

---

## 1. Problem & Investment Question

What is the intrinsic fair value of **Hindustan Unilever Ltd (`NSE: HINDUNILVR`)** under disciplined cash-flow assumptions, and why does a textbook perpetuity DCF diverge sharply from the market price (`₹2,104`) of an Indian FMCG market leader?

---

## 2. Valuation Summary (Base Case)

| Metric | Gordon Growth (`g = 5.0%`) | Exit Multiple (`38.0x EV/EBITDA`) | Blended (50/50) |
| :--- | :---: | :---: | :---: |
| **WACC** | `10.69%` | `10.69%` | `10.69%` |
| **PV of 5-Yr FCFF (`FY27E–FY31E`)** | `₹53,917 Cr` | `₹53,917 Cr` | `₹53,917 Cr` |
| **Terminal Value (End of FY31E)** | `₹2,93,623 Cr` | `₹8,21,192 Cr` | — |
| **PV of Terminal Value (`t = 5.0`)** | `₹1,76,729 Cr` | `₹4,94,267 Cr` | — |
| **Implied Enterprise Value (EV)** | `₹2,30,646 Cr` | `₹5,48,184 Cr` | — |
| **Less: FY26A Net Debt *(Net Cash)*** | `+₹6,129 Cr` | `+₹6,129 Cr` | `+₹6,129 Cr` |
| **Implied Equity Value** | `₹2,36,775 Cr` | `₹5,54,313 Cr` | — |
| **Diluted Shares (`Cr`)** | `234.96` | `234.96` | `234.96` |
| **Implied Fair Value / Share** | **`₹1,008`** | **`₹2,359`** | **`₹1,683`** |
| **vs. CMP (`₹2,104`)** | **`−52.1%`** | **`+12.1%`** | **`−20.0%`** |
| **Implied Cross-Check** | **`13.6x` Exit `EV/EBITDA`** | **`8.6%` Terminal `g`** | — |

**Key Insight:** At a `10.69%` WACC, a textbook `5.0%` perpetual growth rate implies HUL should exit at just `13.6x` EV/EBITDA (`₹1,008`/share). Conversely, sustaining a `38.0x` exit multiple quietly bakes in `8.6%` perpetual growth — highlighting the structural quality-multiple premium investors pay for Indian FMCG staples.

---

## 3. Architecture & Model Tabs

```text
dcf-valuation-model/
├── data/
│   └── HINDUNILVR_3Statement_Model.xlsx   # Read-only verified source from Project 6
├── model/
│   └── HINDUNILVR_DCF_Model.xlsx          # Self-contained live-formula DCF workbook
├── src/
│   ├── build_inputs.py                    # Reproducible Inputs tab builder (openpyxl)
│   └── charts.py                          # Generates 3 institutional charts
├── charts/
│   ├── 01_fcff_forecast.png
│   ├── 02_valuation_comparison.png
│   └── 03_sensitivity_heatmaps.png
├── tests/
│   └── test_dcf.py                        # 8 automated Excel validation tests
├── requirements.txt                       # Pinned Python dependencies
├── LEARNING_LOG.md
└── README.md
```

**Workbook Tabs (`HINDUNILVR_DCF_Model.xlsx`):**
- `Summary` — Executive valuation landing sheet
- `DCF` — 5-year FCFF bridge, mid-year discounting, dual Terminal Value, EV → Equity bridge, live 5×5 sensitivity tables
- `WACC` — Bottom-up CAPM (`Ke = 10.70%`), after-tax Cost of Debt (`6.33%`), market-value weights (`99.7% E / 0.3% D`)
- `Assumptions` — Wall Street blue inputs + `CHOOSE` Bear/Base/Bull toggle
- `Inputs` — Reconciled `FY22A–FY31E` lines from Project 6

---

## 4. Visuals

![5-Year FCFF Forecast & Present Value](charts/01_fcff_forecast.png)
![Dual Terminal Value vs Current Market Price](charts/02_valuation_comparison.png)
![Two-Way DCF Sensitivity Heatmaps](charts/03_sensitivity_heatmaps.png)

---

## 5. Setup & Verification

```bash
cd dcf-valuation-model
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Regenerate charts directly from the live Excel model
python src/charts.py

# Run automated validation suite
pytest -v tests/test_dcf.py
```

---

## 6. Key Learnings
- Bottom-up WACC derivation using market-value capital structure weights rather than book values.
- Mid-year discounting convention (`t = 0.5 .. 4.5`) vs. end-of-year Terminal Value discounting (`t = 5.0`).
- Handling FMCG negative working capital (`ΔNWC < 0` acts as a cash **inflow** in FCFF).
- Diagnosing one-off tax distortions (`FY26A` `17.3%` ETR from spike in Other Income) and normalizing forecast taxes (`25.5%`).
- Cross-checking dual Terminal Value assumptions to expose embedded growth/multiple expectations.
- Replacing fragile Excel `{=TABLE(...)}` arrays with portable, live 2D `NPV(...)` sensitivity formulas.

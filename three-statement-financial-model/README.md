# Three-Statement Financial Model — Hindustan Unilever Ltd (`NSE: HINDUNILVR`)

An institutional-grade, **100% dynamically linked Three-Statement Financial Model** built from scratch for **Hindustan Unilever Ltd** (India's largest FMCG company, Consolidated, INR `₹ Crores`), featuring dedicated supporting schedules, a live `Bear / Base / Bull` scenario toggle, `REPORT_DESIGN_SYSTEM.md`-compliant Python visuals, and an automated `pytest` audit suite.

---

## 1. Problem & Objective

Build a standalone, Wall Street–style integrated financial model that forecasts 5 years (`FY27E–FY31E`) from 5 years of normalized historicals (`FY22A–FY26A`) with:
- **Zero hardcoded numbers inside formulas**
- **Strict Wall Street color coding** (`Blue` = input · `Black` = same-sheet formula · `Green` = cross-sheet link)
- **Zero circular references** (Opening Cash & Opening Debt drive treasury/interest lines)
- **Exact Balance Sheet tie-out** (`Assets − (Liabilities + Equity) = ₹0.00`) across **all 10 years and all 3 scenarios**

---

## 2. Model Architecture

```text
Raw_Data (FY22A–FY26A Consolidated, Screener.in)
        │
        ▼
Assumptions (Live Scenario Toggle: 1=Bear, 2=Base, 3=Bull via CHOOSE)
        │
        ▼
Schedules (Working Capital DSO/DIO · PP&E & D&A Roll-Forward · Debt & Treasury Interest)
        │
        ▼
Model (Integrated IS → CF → BS → IS · BS Check B44:K44 = 0.00)
        │
        ▼
Summary (Executive KPI Dashboard + MAX ABS Integrity Check = 0.00)
```

| Folder / File | Purpose |
| :------------ | :------ |
| `model/HINDUNILVR_3Statement_Model.xlsx` | Live 5-tab Excel model (`Summary`, `Model`, `Schedules`, `Assumptions`, `Raw_Data`) |
| `data/Hind.Unilever.xlsx` | Untouched Screener.in Consolidated source export (`FY17–FY26`) |
| `src/charts.py` | Reproducible Python script generating 3 `REPORT_DESIGN_SYSTEM.md` charts |
| `charts/` | Exported high-DPI PNG visuals (`01_revenue_ebitda_trend.png`, etc.) |
| `tests/test_model.py` | Automated `pytest` model audit suite (8/8 passing) |
| `requirements.txt` | Pinned Python dependencies |
| `LEARNING_LOG.md` | Key accounting choices, data quirks caught, and lessons learned |

---

## 3. Key Real-World Data Adjustments

1. **Historical window (`FY22A–FY26A`, not `FY17–FY26`):** Excludes the **FY21 GSK Consumer Healthcare (Horlicks/Boost) merger** step-change (`Reserves` jumped `₹8,013 Cr → ₹47,439 Cr`; `Net Block` jumped `₹5,479 Cr → ₹51,443 Cr`) so margins and return ratios remain apples-to-apples.
2. **Normalized FY26 one-off `Other Income` & tax rate:** `Dec-25` quarter recorded `₹4,048 Cr` of one-off Other Income (full-year `₹4,923 Cr`), temporarily depressing FY26's effective tax rate to `17.3%` (`Dec-25: 10.8%`), while subsequent clean quarters (`Jun-26: 26.2%`, `Sep-26: 26.7%`) returned to normal. Forecast uses **normalized treasury yield (`6.5%` Base)** and **normalized effective tax rate (`25.5%` Base)**.
3. **Materiality choice on `Minority Interest / Other`:** Historical amounts were `₹5–23 Cr` (`0.04%–0.19%` of PBT). Held at `0` in forecast so `ΔReserves = PAT − Dividends` ties exactly without an immaterial NCI equity plug.
4. **Screener sign convention:** `Change in Inventory` is subtracted from `Raw Material Cost` to match reported `Expenses` (`FY26A`: `₹29,158 − ₹429 = ₹28,729 Cr`).

---

## 4. Base Case Results (`FY26A` → `FY31E`, `₹ Cr`)

| Metric | `FY26A` | `FY27E` | `FY28E` | `FY29E` | `FY30E` | `FY31E` |
| :----- | ------: | ------: | ------: | ------: | ------: | ------: |
| **Revenue (Sales)** | `64,468` | `68,981` | `73,809` | `78,976` | `84,504` | `90,420` |
| **EBITDA** | `15,039` | `16,486` | `17,640` | `18,875` | `20,197` | `21,610` |
| **EBITDA Margin** | `23.3%` | `23.9%` | `23.9%` | `23.9%` | `23.9%` | `23.9%` |
| **Net Profit (PAT)** | `15,040`* | `11,488` | `12,467` | `13,521` | `14,644` | `15,841` |
| **EPS (`₹`)** | `64.01`* | `48.89` | `53.06` | `57.55` | `62.33` | `67.42` |
| **Operating Cash Flow (CFO)** | `10,999` | `13,789` | `15,064` | `16,204` | `17,421` | `18,721` |
| **Ending Cash & Bank** | `3,248` | `5,755` | `8,599` | `11,572` | `14,687` | `17,954` |
| **BS Check (`Assets − L&E`)** | **`0.00`** | **`0.00`** | **`0.00`** | **`0.00`** | **`0.00`** | **`0.00`** |

*\*FY26A PAT & EPS include the `₹4,048 Cr` Dec-25 one-off Other Income gain.*

---

## 5. Visuals

![Revenue and EBITDA Trend](charts/01_revenue_ebitda_trend.png)
![Cash Flow and Ending Cash](charts/02_cash_flow_and_balance.png)
![FY31E Scenario Sensitivity](charts/03_scenario_comparison.png)

---

## 6. Setup & Verification

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Regenerate all 3 charts
python src/charts.py

# Run automated 3-statement audit suite
pytest tests/test_model.py -v
```

**Latest audit result:** `8 passed in 0.08s` — covering workbook presence, required tabs, zero Excel formula error tokens, 10-year `BS Check = 0`, `Summary` check = `0`, `Raw_Data` historical parity, positive Capex/D&A, and independent simulation of **all 3 scenarios (`Bear / Base / Bull`)**.

---

## 7. Key Learnings

- Structuring supporting schedules (`Working Capital`, `PP&E`, `Debt & Treasury`) separately keeps the core statements clean and auditable.
- Using **opening balances** for interest income and interest expense cleanly eliminates circular reference errors without sacrificing realism.
- Inspecting quarterly data prevents mistaking a one-off tax/gain event (`Dec-25: 10.8%` effective tax) for a structural change in tax rates.

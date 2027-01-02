# Financial Model Audit — Coal India Ltd (`NSE: COALINDIA`)

An independent, reproducible **Financial Model Audit** of Screener.in's live consolidated Excel export for **Coal India Ltd (`NSE COALINDIA.xlsx`)** — combining an automated **`openpyxl` dual-mode formula scanner**, **10-year accounting tie-outs**, **severity-ranked materiality analysis**, a **3D dual-surface valuation sensitivity model**, and an institutional **Audit Opinion Report**.

---

## Problem Statement

Thousands of analysts download Screener.in's `.xlsx` exports and rely on their summary P&L, `Best Case` / `Worst Case` projections, and ratios without auditing the underlying formulas. In real-world M&A / Big-4 Deal Advisory, models are **never trusted unverified** — independent auditors inspect workbook mechanics, reconciliation identities, unit consistency, and projection materiality before any decision is made.

## Audit Opinion: **QUALIFIED**

- **Raw Historical Statements (`FY17–FY26`) — RELIABLE:** Balance Sheet (`L+E = Assets`), Liabilities/Assets footing, and Cash Flow footing (`CFO + CFI + CFF = Net CF`) all reconcile to **`₹0.00 Cr`** across all 10 years, with **`0` Excel error tokens** (`#REF!`, `#DIV/0!`, `#VALUE!`) and **`0` volatile functions** (`OFFSET`, `INDIRECT`).
- **Projection & Export Layer — MATERIAL DEFECTS:** Hardcoding **`Other Income = 0`** in `Profit & Loss!M7` & `N7` erases **`₹16,103.69 Cr` (`38.4%` of FY26 PBT)** and causes Screener's **`Best Case` implied price (`₹360.06`) to fall *below* Coal India's current market price (`₹390.00`)** — fixing it flips the signal to **`₹481.11` (TTM OI) / `₹508.27` (FY26 OI)**.

## Architecture

```text
data/raw/NSE COALINDIA.xlsx  (read-only, untouched client export)
        │
        ├──►  src/scanner.py          (dual-mode openpyxl: formulas + cache,
        │                              errors, volatile funcs, hardcodes,
        │                              normalized formula-shape checks)
        │
        ├──►  src/checks.py           (10-yr BS/CF/P&L tie-outs, sign checks,
        │                              Other Income materiality quantification)
        │
        ├──►  src/charts.py           (3 × 2D + 1 × 3D dual-surface PNGs,
        │                              REPORT_DESIGN_SYSTEM.md palette)
        │
        ├──►  tests/test_auditor.py   (8/8 pytest: synthetic planted-bug tests
        │                              + live target smoke checks)
        │
        ├──►  data/findings.csv       (severity-ranked F-01 → F-08 register)
        └──►  report/                 (institutional A4 Audit Brief PDF)
```

## Stack

- **Python 3.13** (`venv`)
- **Workbook Auditing:** `openpyxl==3.1.5` (dual-mode `data_only=False` / `data_only=True`)
- **Data & Visuals:** `pandas==3.1.2`, `numpy==2.6.0`, `matplotlib==3.11.2` (incl. `mplot3d` dual-surface plot)
- **Verification:** `pytest==9.2.0` (`8/8` passing in `0.11s`)

## Setup & Usage

```bash
cd financial-model-audit
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 1. Run automated formula & cache scanner
python3 -m src.scanner

# 2. Run 10-year accounting tie-outs & materiality checks
python3 -m src.checks

# 3. Generate all 4 diagnostic charts (charts/01..04.png)
python3 -m src.charts

# 4. Run planted-bug + target-model pytest suite
python3 -m pytest -v
```

## Headline Audit Findings (`data/findings.csv`)

| ID | Severity | Location | Finding | Quantified Impact |
| :--- | :---: | :--- | :--- | :--- |
| **F-01** | **Critical** | `Profit & Loss!M7, N7` | Hardcoded `Other Income = 0` in *Best Case* & *Worst Case* | **−₹16,103.69 Cr** (`38.4%` FY26 PBT); `Best Case` price drops **`₹481.11 → ₹360.06`** *(TTM OI basis)* |
| **F-02** | **High** | `Profit & Loss!M4 vs N4` | `N4` mixes base periods (`=$K4+N23*L4` vs. `=$K4+M23*K4`) | **`+₹70.58 Cr`** Sales delta today; severe divergence risk if FY ≠ TTM |
| **F-03** | **Medium** | `Profit & Loss!M11, N11` | Silent unit flip: `Tax` row stores `₹ Cr` (`B:L`) then `%` (`M:N`) | `24.86%` rate displayed inside `₹ Cr` row without label change |
| **F-04** | **Medium** | All 5 formula sheets | **`554 / 555`** formulas lack cached values (`None` in `data_only=True`) | Raw exports break automated Python/BI readers silently |
| **F-05** | **Medium** | `Data Sheet!R28–R30` | `PBT − Tax ≠ PAT` (no JV/associates/MI bridge line) | Peak **`−₹56.06 Cr`** (FY25); **`−₹23.71 Cr`** (FY26) |
| **F-06** | **Low** | `Data Sheet!R24` | Negative `Other Expenses` in 3 of last 4 years | FY23 `−₹1,467 Cr`, FY24 **`−₹1,649 Cr`**, FY26 `−₹185 Cr` |
| **F-07** | **Low** | `Profit & Loss!H23:K25` | `TRENDS` block mixes horizon lengths (incl. vs. excl. Trailing `L`) | Label ambiguity across `10Y / 7Y / 5Y / 3Y` comparisons |
| **F-08** | *Info* | `Profit & Loss!L4:L15`, `H1` | Triage of intentional design (Trailing `SUM` + `UPDATE` named range) | `0` errors — `UPDATE` checks version `2.1 == 2.1` |

### Exact Screener.in Projection Impact (`F-01` & `F-02`)

| Scenario | Sales (`₹ Cr`) | Op. Profit (`₹ Cr`) | PBT (`₹ Cr`) | PAT (`₹ Cr`) | EPS (`₹`) | P/E (`×`) | Implied Price (`₹`) | vs. CMP `₹390` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Best Case — Buggy (`M7 = 0`)** | 179,845.7 | 50,298.8 | 39,121.3 | 29,394.4 | 47.70 | 7.55× | **₹360.06** | **−7.7%** |
| **Best Case — Fixed (`M7 = TTM OI`)** | 179,845.7 | 50,298.8 | 52,274.3 | 39,277.0 | 63.73 | 7.55× | **₹481.11** | **+23.4%** |
| **Best Case — Fixed (`M7 = FY26 OI`)** | 179,845.7 | 50,298.8 | 55,225.0 | 41,494.1 | 67.33 | 7.55× | **₹508.27** | **+30.3%** |
| **Worst Case — Buggy (`N4=L4`, `N7=0`)** | 171,918.3 | 42,570.0 | 31,392.5 | 23,587.2 | 38.27 | 6.54× | **₹250.35** | **−35.8%** |
| **Worst Case — Fixed (`N4=K4`, `N7=TTM OI`)** | 171,847.8 | 42,552.5 | 44,528.0 | 33,456.7 | 54.29 | 6.54× | **₹355.11** | **−8.9%** |
| **Worst Case — Fixed (`N4=K4`, `N7=FY26 OI`)** | 171,847.8 | 42,552.5 | 47,478.7 | 35,673.8 | 57.89 | 6.54× | **₹378.64** | **−2.9%** |

## Visuals

![Audit Findings Summary](charts/01_audit_findings_summary.png)
![Other Income Materiality](charts/02_other_income_materiality.png)
![Reconciliation Gaps and Sign Checks](charts/03_reconciliation_and_sign_checks.png)
![3D Valuation Impact Surface](charts/04_valuation_impact_3d_surface.png)

## Folder Structure

```text
financial-model-audit/
├── charts/                  # 4 REPORT_DESIGN_SYSTEM.md PNGs (incl. 3D dual surface)
├── data/
│   ├── raw/                 # Untouched Screener.in NSE COALINDIA.xlsx (read-only)
│   └── findings.csv         # Severity-ranked F-01 → F-08 audit register
├── report/                  # Editable Apple Pages (.pages) + exported PDF Audit Brief
├── src/
│   ├── scanner.py           # Dual-mode formula, cache & hardcode scanner
│   ├── checks.py            # 10-year BS/CF/P&L tie-outs & materiality tests
│   └── charts.py            # Reproducible 2D & 3D diagnostic visualizations
├── tests/
│   └── test_auditor.py      # 8/8 pytest (synthetic planted bugs + live checks)
├── LEARNING_LOG.md
├── README.md
└── requirements.txt         # Pinned dependencies
```

## Key Learnings

1. **Independence & read-only evidence:** Auditing a third-party file (`data/raw/NSE COALINDIA.xlsx`) avoids self-review bias and guarantees zero corruption of source evidence.
2. **Dual-mode Excel inspection:** Always read *both* `data_only=False` (formulas) and `data_only=True` (cached values) — server-generated `.xlsx` exports omit cached values silently (`554/555`).
3. **Triage separates signal from noise:** `46` formula-shape flags narrowed down to real bugs (`M4` vs `N4`, `M11`/`N11`) once intentional `Trailing` column formulas and the `UPDATE` version-check named range were verified.
4. **Proving the smoke detector:** Synthetic planted-bug tests in `pytest` verify `#REF!` and `OFFSET()` detection even when the target workbook has zero occurrences.

---

*Author: Chirag P Patil · ORCID: `0009-0006-3111-0028` · Part of `cp099/academic-projects`*

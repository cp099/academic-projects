# Learning Log — Project 6: Three-Statement Financial Model (`NSE: HINDUNILVR`)

## Concepts Mastered
- **True Closed-Loop 3-Statement Integration:** Linking Income Statement (`PAT`, `D&A`) → Cash Flow Statement (`CFO = PAT + D&A − ΔNWC`, `CFI = −Capex`, `CFF = −Dividends + ΔDebt`) → Balance Sheet (`Cash += Net Change`, `Reserves += PAT − Dividends`, `Net Block += Capex − D&A`).
- **Supporting Schedule Architecture:** Separating Working Capital (`DSO`, `DIO`, `NWC`, `ΔNWC`), PP&E & Depreciation roll-forward, and Debt/Treasury Interest onto a dedicated `Schedules` tab.
- **Non-Circular Interest Modeling:** Driving Treasury Income and Interest Expense off **Opening Cash + Investments** and **Opening Borrowings** eliminates Excel circular reference errors cleanly.
- **Live Scenario Toggle:** Using `=CHOOSE($B$4, Bear, Base, Bull)` on `Assumptions` so changing one cell switches the entire workbook seamlessly.
- **Wall Street Color Coding:** Blue = hardcoded input · Black = same-sheet formula · Green = cross-sheet link (`!` in formula bar).
- **Automated Model Auditing (`pytest`):** Validating `BS Check = 0`, formula errors, historical parity, and independently verifying all 3 scenarios (`Bear / Base / Bull`).

## Design Decisions & Data Quirks Caught
1. **Selected `FY22A–FY26A` over `FY17–FY26`:** Excluded the FY21 GSK Consumer Healthcare (Horlicks/Boost) merger step-change (`Reserves`: `₹8,013 Cr → ₹47,439 Cr`).
2. **Caught FY26 `Other Income` & Tax distortion:** Full-year FY26 Other Income spiked to `₹4,923 Cr` (`Dec-25` alone: `₹4,048 Cr`), pushing effective tax down to `17.3%` (`Dec-25: 10.8%`), while `Jun-26` (`26.2%`) and `Sep-26` (`26.7%`) returned to normal. Normalized forecast to `6.5%` treasury yield and `25.5%` effective tax rate (Base).
3. **Materiality simplification (`Minority Interest = 0`):** Historical `₹5–23 Cr` (`0.04%–0.19%` of PBT) held at `0` so `ΔReserves = PAT − Dividends` ties exactly without an immaterial NCI equity plug.
4. **Negative Working Capital engine:** HUL's FMCG business runs at `−₹15,698 Cr` NWC (`FY26A`), expanding to `−₹21,712 Cr` (`FY31E`), generating extra operating cash flow every year as revenue grows.
5. **Screener sign convention:** Confirmed `Expenses = Raw Material − Change in Inventory + Power + Other Mfg + Employee + S&A + Other OpEx`.

## Bugs / Fixes
- Caught blank `Assumptions!B7:B23` (`Active` column) before linking forecast formulas; filled with `=CHOOSE($B$4, C7, D7, E7)`.
- Clarified why `Schedules!H25:K26` temporarily showed `0` before the forecast Balance Sheet (`Model!G27:K31`) was linked; all values lit up automatically once Milestone 4 wired the Cash & Reserves links.
- Adjusted `ax1`/`ax2` y-limits in `src/charts.py` Chart 1 so the red `EBITDA Margin %` line sits cleanly above the revenue bar labels with zero overlap.

## Status
- Excel Workbook (`model/HINDUNILVR_3Statement_Model.xlsx`): **Complete** (`BS Check = 0.00` across `FY22A–FY31E`)
- Charts (`charts/01..03`): **Generated & visually verified**
- Automated QA (`tests/test_model.py`): **8/8 passing in 0.08s**
- Next Step: Passed strict `INDUSTRY_AUDIT.md` (`PASS`, 2026-12-29) and pushed to `cp099/academic-projects`. Ready to publish on LinkedIn and update Portfolio & CV.

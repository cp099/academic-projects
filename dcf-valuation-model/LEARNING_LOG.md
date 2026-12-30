# Learning Log — Project 7: DCF Valuation Model (`HINDUNILVR`)

## Concepts Mastered
- **Bottom-Up WACC:** Derived `Ke = Rf + β × ERP` (`10.70%`), `After-Tax Kd = Kd × (1 − t)` (`6.33%`), and market-value capital structure weights (`99.7%` equity, `0.3%` debt → `10.69%` WACC).
- **FCFF Bridge & Negative Working Capital:** Built `NOPAT + D&A − CapEx − ΔNWC` across `FY27E–FY31E` (`₹11,997 Cr → ₹15,903 Cr`). Learned that FMCG negative working capital means growing sales generates cash inflows (`−ΔNWC > 0`).
- **Mid-Year Discounting Convention:** Used `t = 0.5, 1.5, 2.5, 3.5, 4.5` via a toggle (`Assumptions!$B$18`) while keeping end-of-Year-5 Terminal Value at `t = 5.0`.
- **Dual Terminal Value Cross-Checks:** Compared Gordon Growth (`₹1,008`/share, implies `13.6x` EV/EBITDA) against Exit Multiple `38.0x` (`₹2,359`/share, implies `8.6%` terminal `g`).
- **Dynamic 2D Sensitivity Grids:** Built portable 5×5 live Excel formulas using `NPV()` with mid-year adjustment and mixed `$` cell locks (`$A40`, `B$39`) instead of fragile Excel Data Tables.
- **Wall Street Excel Discipline:** Blue (`#0070C0`/`#0000FF`) inputs, Black same-sheet formulas, Green (`#00B050`) cross-sheet links, custom format `0.0"x"`, and `0.0%` precision on growth rates.

## Key Design Decisions
- **Self-Contained Workbook:** Copied verified Project 6 workbook into `data/` as read-only reference, pulled `Inputs` cleanly without fragile external workbook links, and verified reconciliation via `pytest`.
- **Normalized Tax Rate (`25.5%`):** Caught that `FY26A` Effective Tax Rate dipped to `17.3%` due to a one-off `₹4,923 Cr` Other Income spike; avoided carrying that distortion into `NOPAT`.
- **No Unverified Historical CapEx:** Left `FY22A–FY26A` CapEx blank with a footnote because Screener exports combined Investing Cash Flow (`CFI`), while `FY27E–FY31E` CapEx comes directly from Project 6's `Schedules` tab.

## Bugs / Snags Fixed
- Caught `0%` rounding on `Assumptions` Terminal Growth Rate cells (`5.5%` appeared as `6%`); fixed to `0.0%`.
- Caught `$Assumptions!` / `$Inputs!` typo (Excel forbids `$` before sheet names); fixed to `Assumptions!$B$18` / `Inputs!$F$35`.
- Created local `.venv/` with pinned `requirements.txt` for reproducible `openpyxl`, `matplotlib`, and `pytest` execution.

## Next Step
- Passed strict `INDUSTRY_AUDIT.md` (`PASS`, 2026-12-30 — `8/8 pytest` passing, Chart 2 overlaps fixed & verified visually) and pushed to `cp099/academic-projects`.
- Ready to publish on LinkedIn and update Portfolio & CV.

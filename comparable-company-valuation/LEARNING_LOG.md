# Learning Log — Project 4: Comparable Company Valuation (Lupin Ltd)

## Concepts Mastered
- **Peer-Group Screening ("Why In / Why Out"):** Filtering comparables by business model (formulations vs. API/CDMO vs. hospitals), geography (US + India), scale, and fiscal year-end alignment (March 31).
- **Enterprise Value (EV) Bridge:** `EV = Market Cap + Total Debt + Preferred Stock + Minority Interest − Cash − ST Liquid Investments`. Understanding **net cash** (`SUNPHARMA`, `CIPLA`, `AUROPHARMA`) vs. **net debt** (`LUPIN`, `DRREDDY`, `ZYDUSLIFE`).
- **Standardizing Valuation Multiples:** Pairing Enterprise Value with pre-debt earnings (`EV/Revenue`, `EV/EBITDA`, `EV/EBIT`) and Market Cap with equity earnings (`P/E`).
- **Ex-Subject Peer Statistics:** Always excluding the target (`LUPIN`) from `MIN`, `PERCENTILE.INC`, `MEDIAN`, `AVERAGE`, and `MAX` ranges to prevent self-referential bias.
- **Fundamental-to-Multiple Triangulation:** Explaining valuation gaps using `YoY Growth`, `EBITDA/EBIT/Net Margins`, `ROE`, and `Net Debt / EBITDA`.
- **Wall Street Excel Color Coding:** Blue (`#0000FF`) hardcoded inputs, Green (`#008000`) cross-sheet links, Black (`#000000`) same-sheet formulas.
- **Implied Valuation Football Field:** Translating peer quartiles back into implied share prices (subtracting Net Debt and dividing by Diluted Shares for EV-based multiples; skipping Net Debt for `P/E`).

## Design Decisions
- Selected **Indian Pharmaceuticals (`NSE: LUPIN`)** for sector breadth beyond IT Services (`HCLTECH`).
- Included `SUNPHARMA` as an industry anchor while explicitly flagging its global specialty premium.
- Excluded `DIVISLAB` (API/CDMO), `APOLLOHOSP` (hospital/retail), and `TORNTPHARM` (minimal US generics).
- Kept `ST Liquid Investments = 0` conservatively because Screener.in aggregates current and non-current investments.
- Built 3 live Excel-to-PNG charts adhering to `REPORT_DESIGN_SYSTEM.md` (`#1D4E89`, `#00A6A6`, `#B91C1C`, `#EAF2F8`, `Helvetica Neue`).
- Built a 1-page A4 institutional tear sheet in Apple Pages (`report/LUPIN_Trading_Comps_Tear_Sheet.pages` + exported `.pdf`) following `REPORT_DESIGN_SYSTEM.md`, including an explicit **AI Transparency** disclosure.
- Added `MODEL_PATH.exists()` guards in both `src/generate_charts.py` and `tests/test_comps_model.py`.

## Bugs Caught & Fixed
1. **Excel Auto-Fill Date Bug:** Dragging `2026-12-28` across `Raw_Data!B6:G6` auto-incremented dates to `2026-12-32` and `2026-12-33`. Fixed to uniform snapshot date `2026-12-28` and locked in with `pytest`.
2. **Screener.in `PBT` vs. `PAT` Catch (Critical!):** Automated Screener cross-check across 66 metrics matched 65/66 and caught `LUPIN` `B23` entered as `7,047` (*Profit Before Tax*) instead of **`5,221`** (*TTM Net Profit*). Fixed before building multiples — preventing an understated `13.7×` P/E and inflated `29.3%` ROE.
3. **Chart Label Polish:** Fixed slight label overlaps on `SUNPHARMA`/`ZYDUSLIFE` in `02_margin_vs_multiple.png` and added white halo background behind `₹2,318` where it crossed the CMP line in `03_football_field.png`.

## Audit Fix & Completion Status
- Resolved stale documentation flagged by `INDUSTRY_AUDIT.md`: updated `README.md` and `LEARNING_LOG.md` to reflect the completed `report/LUPIN_Trading_Comps_Tear_Sheet.pdf` and `.pages` deliverables.
- **Next Step:** Re-run quick audit check to confirm `PASS`, then mark `PROJECT_TRACKER.md` `Completed` and publish the LinkedIn portfolio post.

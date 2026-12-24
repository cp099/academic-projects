# Learning Log — Equity Research Initiation Report (HCL Technologies Ltd)

> **Project:** `equity-research-initiation-report/`  
> **Company:** HCL Technologies Ltd (`NSE: HCLTECH` · India · Consolidated `₹ Cr`)  
> **Started:** 2026-12-24

## Concepts Mastered
- Equity research initiation report structure (*Business Model → Financials → Valuation → Thesis/Catalysts/Risks → Rating & Target Price*)
- Primary vs. secondary data sources; **Consolidated vs. Standalone** financial statements rule
- Reading `Screener.in` consolidated exports (`Profit & Loss`, `Quarters`, `Balance Sheet`, `Cash Flow`, `Data Sheet`) and keeping all inputs in `₹ Cr`
- **Common-size analysis (% of Sales)** vs. absolute % growth — spotting operating leverage (`Employee Cost` rose `48.1% → 57.0%` of Sales, offset by `Other Mfr. Exp` falling `19.5% → 15.2%` and `Selling & Admin` falling `6.3% → 3.7%`)
- IT services business model (`ITBS`, `ER&D`, `HCLSoftware`), talent/HR cost as #1 margin lever, and switching-cost moats
- Building a linked 3-statement Excel model (`Income_Statement`, `Balance_Sheet`, `Cash_Flow`) using Wall Street color coding (Blue `#0000FF` inputs, Black `#000000` same-sheet formulas, Green `#008000` cross-sheet links)
- Accounting checks (`Total Assets - Total Liab & Equity = 0.00`), Net Debt vs. Net Cash, and Cash Conversion (`CFO / Net Profit`, `120%–143%` for HCLTech)
- Intrinsic valuation (**5-year FCFF DCF**, Gordon Growth Terminal Value, `WACC`, Net Cash bridge, Bull/Base/Bear scenarios: `₹879 / ₹1,112 / ₹1,549` vs. `₹1,392` CMP)
- Relative valuation (**Trading Comps** peer median excluding subject company; `HCLTECH` `19.9×` P/E vs. `15.1×` peer median; **as-of date hygiene**)
- Automated data-validation testing (`pytest` with `openpyxl(..., data_only=True)` — `8 passed in 0.19s`) and clean dependency hygiene (`.gitignore`, minimal `.venv` + pinned `requirements.txt`)

## Design Decisions
- **Company choice:** Picked `HCLTECH` over banks (`ICICIBANK`, `FEDERALBNK`) because IT services supports a textbook 3-statement + FCFF DCF + clean peer comps (`TCS`, `INFY`, `WIPRO`, `TECHM`).
- **Privacy hygiene:** Zero personal brokerage details (user ID, quantities, avg cost, P&L) stored anywhere in repo.
- **Data source:** `data/HCLTECH_Screener_Raw.xlsx` (`Mar-17` to `Mar-26` + TTM `Sep-26`, 10 full years consolidated in `₹ Cr`); will spot-check headline numbers against official Annual Report / exchange filings.

## Bugs / Data Catches Fixed
- Early spot check flagged why **FY26 Net Profit fell (`₹17,390 Cr` → `₹16,642 Cr`)** even though Sales (`₹1,17,055 Cr` → `₹1,30,144 Cr`) and Operating Profit (`₹25,504 Cr` → `₹26,752 Cr`) rose: **Other Income plunged (`₹2,485 Cr` → `₹574 Cr`)**, with `Dec-25` quarter showing `-₹571 Cr`!

## Milestone Progress
- [x] **Milestone 1:** Scope, folder setup & raw consolidated data (`HCLTECH_Screener_Raw.xlsx`)
- [x] **Milestone 2:** Business model, industry & moat snapshot
- [x] **Milestone 3:** Historical 3-statement model & ratio analysis (Excel)
- [x] **Milestone 4:** 5-year forecast & valuation (DCF + Trading Comps) — Rating: **HOLD**
- [x] **Milestone 5:** Reproducible Python charts + automated `pytest` checks
- [x] **Milestone 6:** Final PDF report (`report/HCLTECH_Initiation_Report.pdf`), `README.md`, and `charts/` organized *(pending minor typo fixes + fresh-chat `INDUSTRY_AUDIT.md`)*

## Next Step
- Fix 3 small PDF layout items (`Disclouser` → `Disclosure`, table column wrapping, column breaks), then run `INDUSTRY_AUDIT.md` in a fresh chat before finalizing LinkedIn post.

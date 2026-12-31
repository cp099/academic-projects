# Learning Log — Project 9: Portfolio Rebalancer

## Concepts Mastered
- **Current State vs. Target Policy separation:** Keeping `holdings.csv` (daily reality) separate from `targets.csv` (long-term investment rulebook).
- **Outer-merge portfolio hygiene:** Merging holdings and targets with `how="outer"` so unheld target ETFs (`GOLDBEES`, `LTGILTBEES`) show up with `0.0` value instead of being dropped.
- **Drift metrics:** Absolute drift (`current_weight - target_weight`), relative drift (`abs_drift / target_weight`), rupee drift (`market_value - target_value`), and tolerance-band breach flags.
- **Executable order math:** Whole-share floor rounding (`np.floor`) for equities/ETFs, fractional units for mutual funds, minimum-trade-size filters, and cash-conservation verification.
- **Indian market friction & compliance:** CNC/long-only eligibility without salary slips (SEBI), liquidity reserve sizing for non-salaried investors (RBI/personal finance hygiene), `₹15.34` demat DP sell fee vs. zero DP fee on MF redemption, and tax-awareness flags (STCG/LTCG/Sec 50AA/FOF).
- **One-way turnover:** `0.5 * sum(|desired - current|)` to avoid double-counting buy and sell legs of the same rebalance.

## Key Design Decisions
- **Representative anonymized portfolio (`₹58,211.46`):** Framed as a representative non-salaried Indian retail investor portfolio with **no folio numbers, client IDs, or personal identifiers** saved in the repo.
- **Non-salaried diversified target (`45 / 20 / 15 / 10 / 10`):** Trims single-fund equity concentration (`77.1%` → `45%`), keeps 8 direct equities at `20%` (`2.5%` each, `±2%` band), adds `LTGILTBEES` (`15%`) and `GOLDBEES` (`10%`), and lifts cash reserve (`1.7%` → `10%`).
- **Standalone data directory:** Copied `NIFTYBEES.csv`, `LTGILTBEES.csv`, and `GOLDBEES.csv` into `data/prices/` so Project 9 has zero cross-project path coupling.
- **Pure Quant (No PDF):** Followed `PROJECT_TRACKER.md` deliverable gate — shipped Python modules, `README.md` with embedded `REPORT_DESIGN_SYSTEM.md`-palette charts, and `pytest` suite (`8/8`).

## Bugs & Edge Cases Caught
- Caught that HDFC dashboard's **"Investment Basket"** card was a *recommended* basket, not actual holdings — navigated to the **Portfolio** tab to extract the real single scheme (`HDFC Diversified Equity All Cap Active FOF Regular Growth`).
- Handled `NaN` prices for unheld target ETFs using `DEFAULT_REF_PRICES` (`GOLDBEES: 101.44`, `LTGILTBEES: 29.82` as of `2026-12-31`).
- Used `python3 -m pytest` so `portfolio-rebalancer/` is on `sys.path` for `from src.* import ...`.

## Next Step
- Passed strict `INDUSTRY_AUDIT.md` (`PASS`, 2027-01-01 — `8/8 pytest` passing, all 5 Python files EOF/whitespace spotless, 4 charts verified) and pushed to `cp099/academic-projects`.
- Ready to publish on LinkedIn and update Portfolio & CV.

# Project Tracker & Cumulative Skill Profile

> **AI Rule:** Read this file BEFORE starting any project chat. Log every new project here (`Quick Overview` + `Detailed Project Entries`) and update it on milestone/audit/completion changes.

**Status values:** `Planned` · `In Progress` · `Audit Pending` · `Completed`
**LinkedIn values:** `Not Ready` · `Ready to Post` · `Published`
**Portfolio & CV values:** `Not Updated` · `Updated`

## Quick Overview

| # | Project Name | Folder | Status | Stack | Core Skills Learned | LinkedIn | Portfolio & CV |
| :- | :----------- | :----- | :----- | :---- | :------------------ | :------- | :------------- |
| 1 | Industry Deep Dive: Semiconductor Materials & Specialty Electronic Chemicals in India | `semiconductor-materials-india-deep-dive/` | Completed | Excel + Python (`pandas`, `matplotlib`) + PDF | Value-chain mapping, ISM policy/capex analysis, CAGR modeling, Python charting, executive reporting | Ready to Post | Not Updated |
| 2 | Equity Research Initiation Report (HCL Technologies) | `equity-research-initiation-report/` | Completed | Excel + Python (`pandas`, `matplotlib`, `openpyxl`, `pytest`) + PDF | 3-statement modeling, DCF & comps valuation, thesis building, `pytest` financial validation, institutional report writing | Ready to Post | Not Updated |
| 3 | Stock Pitch Deck | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 4 | Comparable Company Valuation | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 5 | Moving Average Crossover Backtester | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 6 | Three Statement Financial Model | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 7 | DCF Valuation Model | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 8 | Portfolio Construction & Optimisation | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 9 | Portfolio Rebalancer | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 10 | Earnings Call Analyser | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 11 | Credit Risk Model | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 12 | Fraud Detection Model | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 13 | Financial Model Audit | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 14 | Monte Carlo Portfolio Risk | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 15 | LBO Model | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 16 | Market Regime Clustering | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 17 | Pairs Trading Statistical Arbitrage | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 18 | Merger Model | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 19 | Event-Driven Backtester | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |
| 20 | Implied Volatility Surface Builder | *TBD* | Planned | *TBD* | *TBD* | Not Ready | Not Updated |

## Cumulative Skill Profile

*(Read before teaching so you calibrate to the user's actual level. Update on project completion.)*

- **Languages / Frameworks:** Python (`pandas`, `matplotlib`, `openpyxl`, `pytest`)
- **Mastered Concepts:** Git & GitHub (repos, commits, pushing, monorepo workflow), front-end vs. back-end semiconductor value chain, qualification moat analysis, cross-currency unit hygiene (`₹8,400 Cr = $1 Bn`), 5-year CAGR modeling, reproducible Excel-to-Python charting, consolidated 3-statement modeling (Wall Street color coding), common-size margin analysis, 5-year FCFF DCF & Gordon Growth Terminal Value, ex-subject peer comps median, automated Excel data-validation tests (`pytest` 8/8)
- **Next Skills to Build:** Aligning all future charts strictly to `REPORT_DESIGN_SYSTEM.md` palette (`#1D4E89` / `#00A6A6`), adding `MODEL_PATH.exists()` input guards, keeping PDF tables unsplit on single pages

## Detailed Project Entries

*(Copy this exact schema for every new project under a new `###` heading.)*

```markdown
### Industry Deep Dive: Semiconductor Materials & Specialty Electronic Chemicals in India
- **Folder:** `semiconductor-materials-india-deep-dive/`
- **Status:** Completed
- **Started:** 2026-12-23 | **Completed:** 2026-12-24
- **LinkedIn:** Ready to Post
- **Portfolio & CV:** Not Updated
- **Tech Stack:** Excel (`.xlsx` data & analysis workbook) + Python (`pandas`/`matplotlib`/`openpyxl` for charts) + PDF report (`.pdf` exported from Apple Pages)
- **Brief Details:** Personal portfolio industry deep dive (1-hour sprint, basics level) analyzing India's semiconductor materials and specialty electronic chemicals ecosystem — supply chain, import dependence, policy tailwinds, key players, and white-space opportunities.
- **Description:** Structured research and analytical dossier covering the end-to-end semiconductor materials value chain (wafers, photoresists, etch/deposition gases, CMP slurries, substrates, packaging materials), India's demand drivers (ISM fabs/OSATs), domestic capabilities vs. global incumbents, unit economics/moats, risks, and strategic takeaways formatted for a LinkedIn-ready portfolio.
- **Target Skills:**
  - Industry & value-chain decomposition (upstream → midstream → downstream)
  - Primary/secondary source triangulation & citation hygiene
  - Quantitative market sizing, trade/import-dependence analysis & unit economics
  - Competitive landscape & moat benchmarking (global vs. Indian players)
  - Executive synthesis & portfolio-grade storytelling (README, visuals, LinkedIn memo)
- **Decisions & Bugs Solved:**
  - Project initialized and completed under `semiconductor-materials-india-deep-dive/`; fixed INR-to-USD factor-of-10 unit error (`=E2/84000` → `=E2/8400`), fixed Chart 2 column/axis/legend issues, verified all Excel numbers against PDF report (`$19.56B`, `78.43%` Gujarat share, CAGRs `7.96%` / `16.12%` / `18.47%`).
- **Audit Result:** Quick review PASS with 2 minor hygiene notes (unused `seaborn` in `requirements.txt`; no automated `pytest` checks yet) — 2026-12-24
```

### Equity Research Initiation Report
- **Folder:** `equity-research-initiation-report/`
- **Status:** Completed
- **Started:** 2026-12-24 | **Completed:** 2026-12-24
- **LinkedIn:** Ready to Post
- **Portfolio & CV:** Not Updated
- **Tech Stack:** Excel (`.xlsx` 3-statement & valuation model) + Python (`pandas`, `matplotlib`, `openpyxl`, `pytest`) + PDF/Markdown report
- **Brief Details:** Personal portfolio project building an institutional-style Equity Research Initiation Report from scratch on **HCL Technologies Ltd (`NSE: HCLTECH`, India, INR `₹ Cr`)** — covering business model, industry positioning, financial analysis, valuation (DCF & comps), investment thesis, catalysts, and key risks. *(No personal holdings/account data included.)*
- **Description:** End-to-end initiation-of-coverage dossier modeled after sell-side equity research reports: executive summary with rating/target price, company & business-model breakdown, competitive moat & industry context, historical financial statement analysis, forward projections, DCF and trading-comps valuation with sensitivity analysis, and risk/catalyst framework — backed by clean reproducible charts, automated validation tests, and portfolio-ready documentation.
- **Target Skills:**
  - Reading & normalizing financial statements (Income Statement, Balance Sheet, Cash Flow Statement)
  - Ratio analysis & unit-economics decomposition (margins, ROE/ROIC, leverage, working capital)
  - Discounted Cash Flow (DCF) & Relative Valuation (trading comps / multiples) + sensitivity tables
  - Investment thesis, catalysts, bull/base/bear scenarios & risk framing
  - Automated financial-data validation tests (`pytest`) & clean dependency hygiene
  - Institutional equity-research report writing & portfolio storytelling
- **Decisions & Bugs Solved:**
  - Project initialized under `equity-research-initiation-report/`; selected **HCL Technologies (`NSE: HCLTECH`)** over banks (`ICICIBANK`, `FEDERALBNK`) because IT services supports a textbook 3-statement + FCFF DCF + clean peer comps (`TCS`, `INFY`, `WIPRO`, `TECHM`).
- **Audit Result:** PASS (8/8 `pytest` passing; DCF/IS/BS/CF/Comps independently verified; PDF `Disclosure` & scenario headers fixed; `LEARNING_LOG.md` updated to `19.9×` / `15.1×`; Issue 1 ROE `22.0%` vs `30.0%` noted & waived by author — statement export vs. live Screener snapshot) — 2026-12-24

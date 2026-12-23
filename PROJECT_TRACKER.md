# Project Tracker & Cumulative Skill Profile

> **AI Rule:** Read this file BEFORE starting any project chat. Log every new project here (`Quick Overview` + `Detailed Project Entries`) and update it on milestone/audit/completion changes.

**Status values:** `Planned` · `In Progress` · `Audit Pending` · `Completed`
**LinkedIn values:** `Not Ready` · `Ready to Post` · `Published`

## Quick Overview

| # | Project Name | Folder | Status | Stack | Core Skills Learned | LinkedIn |
| :- | :----------- | :----- | :----- | :---- | :------------------ | :------- |
| 1 | Industry Deep Dive: Semiconductor Materials & Specialty Electronic Chemicals in India | `semiconductor-materials-india-deep-dive/` | Completed | Excel + Python (`pandas`, `matplotlib`) + PDF | Value-chain mapping, ISM policy/capex analysis, CAGR modeling, Python charting, executive reporting | Ready to Post |

## Cumulative Skill Profile

*(Read before teaching so you calibrate to the user's actual level. Update on project completion.)*

- **Languages / Frameworks:** Python (`pandas`, `matplotlib`, `openpyxl`)
- **Mastered Concepts:** Git & GitHub (repos, commits, pushing, monorepo workflow), front-end vs. back-end semiconductor value chain, qualification moat analysis, cross-currency unit hygiene (`₹8,400 Cr = $1 Bn`), 5-year CAGR modeling, reproducible Excel-to-Python charting
- **Next Skills to Build:** Automated data-validation tests (`pytest`), dependency hygiene (removing unused packages), running strict `INDUSTRY_AUDIT.md` before final publish

## Detailed Project Entries

*(Copy this exact schema for every new project under a new `###` heading.)*

```markdown
### Industry Deep Dive: Semiconductor Materials & Specialty Electronic Chemicals in India
- **Folder:** `semiconductor-materials-india-deep-dive/`
- **Status:** Completed
- **Started:** 2026-12-23 | **Completed:** 2026-12-24
- **LinkedIn:** Ready to Post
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

# Academic Projects Portfolio

A curated monorepo of academic and self-directed projects built to **industry standards** — each designed for hands-on mastery, reproducible verification, and clear storytelling.

Every project lives in its own self-contained subfolder with its own documentation, source code/analysis, tests/verification, and learning log.

---

## Repository Structure

```text
academic-projects/
├── README.md                  # Portfolio overview (this file)
├── PROJECT_TRACKER.md         # Master registry of projects & cumulative skills
├── AGENTS.md                  # Mentor-first engineering & quality standards
├── BASELINE_PROMPT.md         # Standardized kickoff template
├── INDUSTRY_AUDIT.md          # Strict read-only industry audit rubric
├── REPORT_DESIGN_SYSTEM.md    # Unified report typography, layout & chart color SOP
└── <project-slug>/            # One self-contained folder per project
    ├── README.md              # Problem → Architecture → Setup → Results
    ├── LEARNING_LOG.md        # Concepts, decisions & lessons learned
    └── ...                    # Source, data, tests, reports
```

---

## Projects Index

| # | Project | Stack | Status |
| :- | :------ | :---- | :----- |
| 1 | [Semiconductor Materials & Specialty Electronic Chemicals in India](./semiconductor-materials-india-deep-dive/) | Excel · Python (`pandas`, `matplotlib`) · PDF | Completed |
| 2 | [Equity Research Initiation Report — HCL Technologies Ltd](./equity-research-initiation-report/) | Excel · Python (`pandas`, `matplotlib`, `openpyxl`, `pytest`) · PDF | Completed |
| 3 | [Stock Pitch Deck — HCL Technologies Ltd](./stock-pitch-deck/) | Apple Keynote (100% native) · PDF | Completed |
| 4 | [Comparable Company Valuation — Lupin Ltd](./comparable-company-valuation/) | Excel · Python (`openpyxl`, `matplotlib`, `pytest`) · PDF | Completed |
| 5 | [Moving Average Crossover Backtester (Indian Equities)](./moving-average-crossover-backtester/) | Python (`pandas`, `numpy`, `matplotlib`, `pytest`) | Completed |
| 6 | [Three-Statement Financial Model — Hindustan Unilever Ltd](./three-statement-financial-model/) | Excel · Python (`openpyxl`, `matplotlib`, `numpy`, `pytest`) | Completed |
| 7 | [DCF Valuation Model — Hindustan Unilever Ltd](./dcf-valuation-model/) | Excel · Python (`openpyxl`, `matplotlib`, `numpy`, `pytest`) | Completed |
| 8 | [Portfolio Construction & Optimisation (India)](./portfolio-construction-optimisation/) | Python (`pandas`, `numpy`, `scipy`, `matplotlib`, `pytest`) | Completed |
| 9 | [Portfolio Rebalancer (Indian Multi-Asset Retail)](./portfolio-rebalancer/) | Python (`pandas`, `numpy`, `matplotlib`, `pytest`) | Completed |
| 10 | [Earnings Call Analyser — ICICI Bank Ltd](./earnings-call-analyser/) | Python (`FinBERT`, `torch`, `transformers`, `pypdf`, `pytest`) · PDF | Completed |
| 11 | [Financial Model Audit — Coal India Ltd](./financial-model-audit/) | Excel (`.xlsx`) · Python (`openpyxl`, `pandas`, `numpy`, `matplotlib`, `pytest`) · PDF | Completed |

> See [PROJECT_TRACKER.md](./PROJECT_TRACKER.md) for detailed scope, skills learned, and audit verdicts.

---

## Quality Standard

Before a project is marked complete or published, it goes through the strict 6-category audit in [INDUSTRY_AUDIT.md](./INDUSTRY_AUDIT.md):

1. **Accuracy & Correctness** — verified outputs & edge-case handling
2. **Completeness & End-to-End Flow** — reproducible setup and execution
3. **Code Quality & Architecture** — clean structure, naming, modularity
4. **Testing & Verification** — runnable checks for core logic & edge cases
5. **Security, Config & Hygiene** — zero secrets, pinned deps, clean `.gitignore`
6. **Docs & Portfolio Readiness** — recruiter-ready README & honest results

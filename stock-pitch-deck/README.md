# Stock Pitch Deck — HCL Technologies Ltd (`NSE: HCLTECH`)

> **Rating:** **HOLD** · **CMP:** `₹1,392` · **DCF Fair Value Range:** `₹879 – ₹1,549` *(Base: `₹1,112`, `−20.1%`)* · **TTM P/E:** `19.9×` vs. `15.1×` Peer Median  
> **Format:** 11-Slide Widescreen (16:9) Executive Pitch Deck — **100% Native Apple Keynote** (no Python charts)  
> **Author:** Chirag P Patil · **ORCID:** [0009-0006-3111-0028](https://orcid.org/0009-0006-3111-0028)

---

## Problem Statement
Buy-side and sell-side analysts must distill deep financial models and multi-page initiation reports into a **concise, 3-minute investment committee pitch**. This project translates the completed **HCL Technologies Ltd (`NSE: HCLTECH`)** Initiation Report (`equity-research-initiation-report/`) into an institutional **11-slide Stock Pitch Deck** built **100% natively in Apple Keynote** — combining vector charts, proportional valuation visuals, action titles, and a disciplined **HOLD** call.

## Deck Architecture (11 Slides)

| # | Slide | Key Insight / Visual |
| :-: | :--- | :--- |
| 1 | **Cover Slide** | Title, `NSE: HCLTECH`, author/ORCID, and right-side **HOLD Rating Snapshot Card** |
| 2 | **Executive Summary** | Answer-first action title, 4 KPI cards, and 3 Pyramid-Principle takeaways |
| 3 | **Company Snapshot** | 3 business segments (`IT & Business Services`, `ER&D`, `HCLSoftware`) + FY26 snapshot |
| 4 | **Core Thesis (3 Pillars)** | Cash engine (`120–143%`), net cash (`₹18,210 Cr`), valuation discipline (`−20.1%` DCF gap) |
| 5 | **Financial Performance** | Native Keynote grouped column chart: FY22–FY26 Revenue, EBITDA & EBIT (`₹ Cr`) |
| 6 | **Cash & Balance Sheet** | Proportional Net Cash bars (`₹6,293 → ₹18,210 Cr`, `2.9×`) + CFO conversion |
| 7 | **DCF Valuation** | Proportional Investment Banking **"Football Field"** (`₹879–₹1,549` vs. `₹1,112` Base & `₹1,392` CMP) |
| 8 | **Relative Valuation** | Horizontal Tier-1 IT Peer TTM P/E chart (`HCLTECH 19.9×` vs. `15.1×` ex-subject median) |
| 9 | **Catalysts vs. Risks** | Balanced 2-column matrix (AI/cloud deal ramp, margins vs. multiple compression, macro) |
| 10 | **Rating Triggers** | Pre-committed **Upgrade to BUY (`≤ ₹1,100–₹1,150`)** / **HOLD** / **SELL (`> ₹1,550`)** rules |
| 11 | **Appendix & Disclosure** | Methodology, primary sources, author links, and standard disclosure |

## Repository Layout

```text
stock-pitch-deck/
├── deck/
│   ├── HCLTECH_Stock_Pitch_Deck.key   # Editable 100% native Apple Keynote source (16:9)
│   └── HCLTECH_Stock_Pitch_Deck.pdf   # Final exported 11-slide pitch deck PDF
├── .gitignore
├── LEARNING_LOG.md
└── README.md
```

## Design System & Stack
- **Tool:** Apple Keynote Creator Studio (100% native vector charts, shapes, typography — exported at Best PDF quality)
- **Palette:** Matches [`REPORT_DESIGN_SYSTEM.md`](../REPORT_DESIGN_SYSTEM.md) — Navy `#1D4E89`, Teal `#00A6A6`, Slate `#6C7A89`, Ice Blue `#EAF2F8`, Brick Red `#B91C1C` (risk/bear only)
- **Typography:** `Helvetica Neue` (titles, kickers, KPIs, chart labels) + `Georgia` (concise prose bullets)
- **Source of Truth:** Every figure traces directly to [`equity-research-initiation-report/model/HCLTECH_Financial_Model.xlsx`](../equity-research-initiation-report/model/HCLTECH_Financial_Model.xlsx) (`8/8 pytest` checks passing)

## Data Sources
- **HCL Technologies Investor Relations:** https://www.hcltech.com/investors/results-reports
- **Screener.in (Consolidated):** [HCLTECH](https://www.screener.in/company/HCLTECH/consolidated/) · [TCS](https://www.screener.in/company/TCS/consolidated/) · [INFY](https://www.screener.in/company/INFY/consolidated/) · [WIPRO](https://www.screener.in/company/WIPRO/consolidated/) · [TECHM](https://www.screener.in/company/TECHM/consolidated/)

## Key Learnings
- Writing **action titles** (complete insight headlines) so reading titles alone tells the full investment story.
- Structuring executive decks with the **Pyramid Principle** (answer first on Slide 2, supporting proof on Slides 3–8, balanced risks & triggers on Slides 9–10).
- Building **native Apple Keynote charts**, editing chart data directly, and formatting Indian-style thousands separators (`1,40,000`).
- Designing proportional **Football Field valuation bands**, peer-median reference lines, and consistent multi-slide visual hierarchy without Python charting.

---

*Disclosure: Educational portfolio analysis only — not registered investment advice or a solicitation to buy or sell any security. The author holds a long position in the covered security (`NSE: HCLTECH`).*

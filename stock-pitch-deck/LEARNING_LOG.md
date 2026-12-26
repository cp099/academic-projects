# Learning Log — Stock Pitch Deck (`NSE: HCLTECH`)

## Project Summary
- **Goal:** Convert Project 2's completed HCL Technologies Equity Research Initiation Report into an institutional, 11-slide **16:9 Stock Pitch Deck** built **100% natively in Apple Keynote** (zero Python charts).
- **Result:** Clean 11-slide deck exported to `deck/HCLTECH_Stock_Pitch_Deck.pdf` (`189 KB`) alongside editable source `deck/HCLTECH_Stock_Pitch_Deck.key` (`768 KB`), aligned strictly to `REPORT_DESIGN_SYSTEM.md`.

## Concepts Mastered
1. **Action Titles:** Turning topic labels (e.g., *"Financial Performance"*) into insight-first headlines (e.g., *"Revenue Grew +52% Since FY22; Margins Stayed Resilient Above 17% EBIT"*).
2. **Pyramid Principle:** Leading with the answer (**HOLD** at `₹1,392` vs. `₹1,112` Base DCF) on Slide 2 before diving into supporting analysis.
3. **100% Native Apple Keynote Workflow:**
   - Widescreen `16:9` `Basic White` canvas + institutional brand palette (`#1D4E89`, `#00A6A6`, `#6C7A89`, `#EAF2F8`, `#B91C1C`)
   - Using Keynote's **Hex Color** input, swatch strip, **`Shift + Click`** multi-select styling, and **Border: No Border** hygiene
   - Native Keynote **2D Column Chart** with live `Edit Chart Data` table, legend placement, and Indian-style **Thousands Separator** (`1,40,000`)
   - Reordering slides cleanly in the left thumbnail sidebar
4. **Institutional Visual Alternatives:** Replacing a clunky single-row DCF bar chart with a proportional **Investment Banking "Football Field"** valuation band (`₹879–₹1,549` with vertical markers for `Base: ₹1,112` and `CMP: ₹1,392`).
5. **Pre-Committed Rating Triggers:** Framing a **HOLD** call decisively with concrete **Upgrade to BUY (`≤ ₹1,100–₹1,150`)** and **Downgrade to SELL (`> ₹1,550`)** thresholds.

## Design Decisions & Fixes
- **Dropped Python charting** per explicit project challenge so every visual is native, editable, and vector-sharp inside Keynote.
- **Swapped Slide 7 DCF bar chart → Football Field range bar** for clearer visual contrast between Base DCF (`₹1,112`) and CMP (`₹1,392`).
- **Removed unused empty folders** (`charts/`, `src/`, `tests/`) to keep the repo minimal and truthful.
- **Minor visual polish notes logged for audit:**
  - Slide 8 (`Peer Comps`): subtle extra spacing between `Peer Median` and `15.1×`.
  - Slide source footers sit near the bottom edge / subtle opacity — verify visibility if printing handouts.

## Next Step
- Passed strict `INDUSTRY_AUDIT.md` (`PASS`, 2026-12-26) and pushed to `cp099/academic-projects`.
- Ready to publish as a LinkedIn PDF carousel post and update Portfolio & CV.

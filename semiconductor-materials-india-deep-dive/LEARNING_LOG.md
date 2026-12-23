# Learning Log — Semiconductor Materials & Specialty Electronic Chemicals in India

**Started:** 2026-12-23 | **Completed:** 2026-12-24 | **Format:** Personal portfolio sprint (`Excel` + `Python` + `PDF report`)

## Concepts Mastered
- **Front-End (Fab) vs. Back-End (OSAT/ATMP):** Front-end builds circuits on silicon wafers at extreme purity (**ppt** = parts per trillion); back-end slices, wires, and seals chips in epoxy molding compounds (EMC) with more achievable tolerances.
- **Qualification Moat:** Chip fabs spend 2–3+ years qualifying a chemical supplier because one impure batch ruins millions of dollars of wafers.
- **Thesis Framing:** Anchored the dossier on a clear, falsifiable claim (*Thesis A: India’s fastest entry wedge is specialty gases & OSAT packaging materials*).
- **Market Sizing & CAGR:** Used `=(2030_Est / 2025_Est)^(1/5) - 1` in Excel and independently recalculated it in Python for resilience.
- **Data Visualization in Python:** Read Excel sheets directly with `pandas.read_excel()`, built horizontal and grouped bar charts with `matplotlib`, and eliminated legend overlaps through visual inspection.

## Key Decisions
- Kept all data and assumptions auditable inside one 4-tab Excel workbook (`india_semicon_materials.xlsx`) with explicit source notes and clear distinction between reported benchmarks and back-casts.
- Used `pathlib.Path(__file__).resolve().parent.parent` in `scripts/generate_charts.py` so there are zero hardcoded local paths.
- Focused on 3 high-signal charts that each prove one specific part of the thesis.

## Bugs Caught & Fixed
1. **Capex Text & Unit Mismatch:** Removed `~` prefixes and renamed `Capex_USD_Bn` → `Capex_INR_Cr`, adding a dedicated USD formula column.
2. **INR-to-USD Factor-of-10 Error:** Fixed `=E2/84000` → `=E2/8400` (`₹8,400 Cr = $1 Bn`), aligning Tata-PSMC to `~$10.90B` and Micron to `~$2.68B`.
3. **Chart 2 Copy-Paste Bugs:** Fixed converting the text column (`Material_Category`) with `pd.to_numeric()`, swapped `xlim` from `Capex_USD_Bn` to `(0, 5.8)`, fixed label format (`X/5`), corrected output filename, and moved legend from `lower right` to `upper right` to eliminate bar overlap.

## Next Step
- Published to `cp099/academic-projects` with verified Excel model, 3 reproducible charts, and final PDF report (`report/India_Semicon_Materials_Deep_Dive_2026.pdf`).
- Ready for LinkedIn post (optional strict audit pass anytime via `INDUSTRY_AUDIT.md`).

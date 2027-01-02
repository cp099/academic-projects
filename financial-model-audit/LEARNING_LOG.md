# Learning Log — Project 11: Financial Model Audit (`NSE: COALINDIA`)

## Concepts Mastered
- **Auditor independence & read-only evidence control:** Never auditing your own model (eliminating self-review risk) and freezing the untouched Screener.in download inside `data/raw/`.
- **Dual-mode `.xlsx` internals (`openpyxl`):** Every formula cell carries two separate layers — formula text (`data_only=False`) and cached value (`data_only=True`). Server-generated exports skip Excel recalculation, leaving `554/555` cached cells as `None`.
- **Formula-shape normalization (`re.sub`):** Collapsing column/row coordinates into `<REF>` placeholders automatically catches structural deviations across rows (`INCONSISTENT_FORMULA`).
- **Triage (Signal vs. Noise):** Distinguishing true logic defects (`M7/N7 = 0`, `M4` vs. `N4`, `M11`/`N11`) from intentional design (`Trailing = SUM(Quarters!H:K)` and named range `UPDATE = 'Data Sheet'!$E$1`).
- **Planted-bug verification (`pytest` `tmp_path`):** Testing the auditor itself on a synthetic workbook containing `#REF!`, `OFFSET(`, hardcoded overrides, and inconsistent formulas to prove detection works even when a live workbook lacks those errors.
- **3D continuous sensitivity plotting (`matplotlib` `mplot3d`):** Using `np.meshgrid` + translucent dual `plot_surface` layers to visualize a uniform `₹150/share` (`38.4%` of CMP) valuation distortion across every `Sales Growth × OPM` scenario.

## Design Decisions
- **Audit Target:** Selected **Coal India Ltd (`NSE: COALINDIA`)** (Consolidated, Screener.in export, `FY17–FY26`) over `FEDERALBNK` (banks lack standard EBITDA/WC identities), adding Energy/Mining PSU breadth to the portfolio.
- **Chart Strategy:** Retained 3 crisp 2D charts for exact readability + 1 justified 3D dual-surface plot (`04_valuation_impact_3d_surface.png`) where `(X, Y, Z)` is genuinely continuous — avoiding distorted 3D bar charts.
- **Audit Opinion:** Issued **Qualified** (not Adverse, not Clean) because all 10 years of Balance Sheet & Cash Flow accounting tie out to `₹0.00 Cr`, while the projection layer (`M7/N7 = 0`, `N4` base mix) and export layer (`554` uncached cells) contain material defects.

## Real Bugs & Quirks Caught
- **`F-01` (Critical):** `Profit & Loss!M7, N7` hardcode `Other Income = 0`, erasing `₹16,103.69 Cr` (`38.4%` FY26 PBT) / `₹13,153.00 Cr` TTM — pushing *Best Case* implied price (`₹360.06`) *below* CMP (`₹390.00`) until corrected (`₹481.11` TTM / `₹508.27` FY26 OI).
- **`F-02` (High):** `Profit & Loss!N4` mixes `FY26` (`$K4`) and `TTM` (`L4`) base periods (`=$K4+N23*L4` vs `M4`: `=$K4+M23*K4`).
- **`F-03` (Medium):** Silent `₹ Cr` → `%` unit flip inside `Profit & Loss!M11, N11` (`Tax` row).
- **`F-04` (Medium):** `554/555` uncached formula cells under `data_only=True`.
- **`F-05` (Medium):** Missing JV/associates/minority-interest bridge line (`PBT − Tax ≠ PAT`, peaking at `−₹56.06 Cr` in FY25).
- **`F-06` (Low):** Negative `Other Expenses` in FY23 (`−₹1,467 Cr`), FY24 (`−₹1,649 Cr`), and FY26 (`−₹185 Cr`).
- **`F-07` (Low):** Mixed lookback horizons across `TRENDS` rows `H23:K25`.

## Next Step
Report exported (`report/COALINDIA_Financial_Model_Audit_Brief.{pages,pdf}`), chart titles made fully dynamic, and code cleanup verified (`8/8 pytest` passing). Next: publish the summary on LinkedIn and move to **Project 12: Monte Carlo Portfolio Risk**.

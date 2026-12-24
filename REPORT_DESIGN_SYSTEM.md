# Report Design System & Institutional Styling SOP

> **Purpose:** Guarantee every research report, PDF brief, and chart across `cp099/academic-projects` looks like a **single, cohesive publication from a boutique research firm** — derived directly from Project 1 (`semiconductor-materials-india-deep-dive/`).
> **Rule for AI Chats:** Whenever building charts (`matplotlib`) or guiding a report layout (Apple Pages → PDF), **always** follow these exact fonts, hex colors, page settings, and step-by-step styling instructions.

---

## 1. Unified Color Palette (Reports & Charts)

Use these **exact hex codes** everywhere so PDFs and charts visually match:

| Role | Name | Hex | Used For |
| :--- | :--- | :-- | :------- |
| **Primary Brand** | Navy | `#1D4E89` | Report title, section headings + underline rules, primary chart bars, front-end/core series, CAGR/KPI badges |
| **Secondary Accent** | Teal | `#00A6A6` | Subtitle, left border on callout box, secondary chart bars, back-end/positive/growth series |
| **Neutral Compare** | Slate | `#6C7A89` | Baseline / prior-year / peer-comparison bars |
| **Soft Tint Fill** | Ice Blue | `#EAF2F8` | Core Thesis banner, Methodology box, KPI/badge backgrounds |
| **Body Ink** | Charcoal | `#222222` | Subheadings, body prose, chart value labels *(never harsh `#000000`)* |
| **Muted Meta** | Slate Gray | `#666666` | Running header/footer, metadata line, figure captions, chart source notes |

*(For Bear / Risk / Downside bars only, optionally use muted Brick Red `#B91C1C` — never neon red/green.)*

---

## 2. Typography Pairing (Extracted from Project 1 PDF)

| Element | Font | Weight / Style | Size | Color |
| :--- | :--- | :------------- | :--- | :---- |
| **Main Report Title** | `Helvetica Neue` | Bold | `22–26 pt` | Navy `#1D4E89` |
| **Subtitle / Tagline** | `Helvetica Neue` | Medium | `11–13 pt` | Teal `#00A6A6` |
| **Metadata Line** *(Author / ORCID / Date)* | `Helvetica Neue` | Regular | `8.5–9 pt` | `#666666` |
| **Core Thesis / Executive Callout** | `Helvetica Neue` | Regular (Bold lead-in) | `9–9.5 pt` | `#222222` on `#EAF2F8` |
| **Section Headings (`1. ...`, `2. ...`)** | `Helvetica Neue` | Bold | `12–13 pt` | Navy `#1D4E89` + thin bottom rule |
| **Subheadings** | `Helvetica Neue` | Bold | `9.5–10 pt` | `#222222` |
| **Body Prose** | `Georgia` | Regular | `9.5–10 pt` | `#222222` *(1.25–1.35× line spacing)* |
| **Tables** | `Helvetica Neue` | Bold header / Regular cells | `7.5–8.5 pt` | `#FFFFFF` on `#1D4E89` header; `#222222` rows |
| **Formulas, File Paths & Code** | `Menlo` | Regular / Bold | `8–8.5 pt` | `#222222` |
| **Figure Captions (`Figure N: ...`)** | `Helvetica Neue` | Italic | `7.5–8 pt` | `#666666` |
| **Running Header & Footer** | `Helvetica Neue` | Regular | `8 pt` | `#666666` |

---

## 3. Page Setup & Layout Standard (A4 Research Brief)

- **Paper Size:** **A4 Portrait** (`210 mm × 297 mm` / `595.28 × 841.89 pt`)
- **Margins:** Top `16–18 mm`, Bottom `16–18 mm`, Left `15–16 mm`, Right `15–16 mm`
- **Page 1 Header Block (Single-Column, Full Width):**
  1. Main Title (`Helvetica Neue Bold`, `#1D4E89`)
  2. Subtitle (`Helvetica Neue Medium`, `#00A6A6`)
  3. Author / ORCID / Date / Repo Files (`Helvetica Neue`, `#666666`)
  4. Shaded **Core Thesis / Rating Callout Box** (fill `#EAF2F8`, left border `3 pt` `#1D4E89` or `#00A6A6`, internal padding `8–10 pt`)
- **Body Layout:** **2 Columns** (`4–6 mm` gutter), starting immediately below the Page 1 callout box.
- **Running Header (every page, top right):** Short report title (`Helvetica Neue`, `8 pt`, `#666666`)
- **Running Footer (every page):** Thin top divider rule · Left: `Chirag P Patil | ORCID: 0009-0006-3111-0028` · Right: `Page X` (`Helvetica Neue`, `8 pt`, `#666666`)
- **Back Matter (Full-Width Single Column at end):**
  1. **Methodology, Formulas & Data Transparency** shaded box (`#EAF2F8`, `Helvetica Neue` + `Menlo`)
  2. **References, Data Sources & Author Links** grouped & numbered
  3. **Disclosure** (for financial/equity reports — always double-check spelling!)

---

## 4. Line-by-Line Apple Pages Build Instructions

When assembling a report in **Apple Pages**, follow this exact checklist:

1. **Document setup:** Open **Document** sidebar → **Paper Size:** `A4` · **Orientation:** Portrait · **Margins:** `1.6 cm` left/right, `1.6 cm` top/bottom · Enable **Header** and **Footer**.
2. **Running Header & Footer:** Click header right → type short title (`Helvetica Neue`, `8 pt`, `#666666`). Click footer left → `Chirag P Patil | ORCID: 0009-0006-3111-0028` · footer right → **Insert → Page Number** (`Page X`).
3. **Top Banner (1 column):** Type Title → `Helvetica Neue Bold`, `24 pt`, `#1D4E89`. Subtitle → `Helvetica Neue Medium`, `12 pt`, `#00A6A6`. Meta lines → `Helvetica Neue`, `8.5 pt`, `#666666`.
4. **Callout Box:** Insert **Shape → Rectangle** (or single-cell Table) spanning full width → Fill `#EAF2F8`, no outer border (or `3 pt` left border `#1D4E89` / `#00A6A6`), `10 pt` text inset → `Helvetica Neue`, `9 pt`, bold lead-in (`CORE THESIS:`).
5. **Switch to 2 Columns:** **Insert → Section Break** (same page layout section via **Format → Layout → Columns: 2**, gutter `0.5 cm`) for body sections `1.` through final analytical section.
6. **Section Headings:** Create a paragraph style: `Helvetica Neue Bold`, `12 pt`, `#1D4E89`, **Space Before `10–12 pt`**, **Space After `4 pt`**, **Borders & Rules → Bottom border `0.75 pt` `#1D4E89`**. Check **Keep with following paragraph**.
7. **Body Text:** Paragraph style: `Georgia`, `9.5 pt`, `#222222`, **Line Spacing `1.25–1.3`**, **Space After `6 pt`**, **Align Left** (avoid jagged justified rivers in narrow columns).
8. **Charts & Captions:** Drop PNG from `charts/` set to **Inline with Text** / **Move with Text** spanning column width (or full width for wide tables/charts). Right underneath: `Figure N: ...` in `Helvetica Neue Italic`, `7.5 pt`, `#666666`.
9. **Tables (Zero Awkward Wrapping):** Set explicit column widths so numbers stay on **one line** and headers never break mid-word (e.g., never `Scenari/o` or `WAC/C`). Header row: `#1D4E89` fill + white `Helvetica Neue Bold` `7.5–8 pt`. Alternating subtle `#F4F7FA` row shading + generous cell padding (`4 pt`). Keep every table whole on a single page/column!
10. **Back Matter (1 column):** Use a single-column section for **Methodology Box** (`#EAF2F8` fill, `Menlo` `8 pt` for formulas/paths) + **References** + **Disclosure**.
11. **Export:** **File → Export To → PDF...** (Image Quality: **Best**). Save **both** `.pages` (editable source) and `.pdf` (published file) inside `<project-slug>/report/`.

---

## 5. Python (`matplotlib`) Chart Standard

Copy this exact theme block into every project's chart script so all charts match visually:

```python
import matplotlib.pyplot as plt

# Unified Academic Projects Palette (matches REPORT_DESIGN_SYSTEM.md)
NAVY = "#1D4E89"       # Primary / Core / Front-End
TEAL = "#00A6A6"       # Secondary / Growth / Back-End
SLATE = "#6C7A89"      # Baseline / Prior Year / Peers
ICE_BLUE = "#EAF2F8"   # Callout / Badge Fill
INK = "#222222"        # Labels & Text
MUTED = "#666666"      # Source Footnotes & Subtitles
RISK_RED = "#B91C1C"   # Bear / Downside only (optional)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 150,         # 200 DPI if print-heavy
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
})
```

**Chart Hygiene Checklist:**
- Left-aligned bold title (`12–12.5 pt`) stating the **insight**, not just the metric.
- Clear axis units (`USD Mn`, `₹ Cr`, `%`, `x`).
- Direct value labels on bars/points — zero overlapping legends or clipped labels.
- Bottom-left muted source footer: `fig.text(0.01, 0.01, "Source: ...", fontsize=7, color="#666666")`.
- Always save with `fig.tight_layout(rect=[0, 0.03, 1, 1])` and `bbox_inches="tight"`.

---

## 6. Final Pre-Export Visual QA Checklist

- [ ] **No orphan tail page:** Last page is at least ~50% full (never 2–4 stray lines on an empty page).
- [ ] **No split tables or mid-word header wraps** (`Scenari/o`, `Growt/h`, `WAC/C`).
- [ ] **No merged digits** (every table cell has clear padding and horizontal alignment).
- [ ] **Zero typos** in headings, callouts, and `Disclosure` / `References`.
- [ ] **100% reconciliation:** Every number in the PDF matches the Excel model, charts, `README.md`, and `LEARNING_LOG.md`.
- [ ] **Both `.pages` and `.pdf` saved** in `<project-slug>/report/`.

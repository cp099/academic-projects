from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from matplotlib.patches import Patch

from src.scanner import scan_workbook

# Color palette
NAVY = "#1D4E89"
TEAL = "#00A6A6"
SLATE = "#6C7A89"
INK = "#222222"
MUTED = "#666666"
RISK_RED = "#B91C1C"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 180,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
})

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "data" / "raw" / "NSE COALINDIA.xlsx"
OUT_DIR = ROOT / "charts"


def plot_findings_summary(findings: list[dict], out_path: Path) -> None:
    """2-panel summary: all automated flags + non-cache flags by sheet."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
    fig.patch.set_facecolor("white")

    sev_counts = Counter(f["category"] for f in findings)
    cats = [
        "MISSING_CACHE\n(Medium)",
        "INCONSISTENT_FORMULA\n(High)",
        "HARDCODE_IN_FORMULA\n(High)",
        "ERROR_TOKEN\n(Critical)",
        "VOLATILE_FUNC\n(Low)",
    ]
    keys = [
        "MISSING_CACHE",
        "INCONSISTENT_FORMULA",
        "HARDCODE_IN_FORMULA_ROW",
        "ERROR_TOKEN",
        "VOLATILE_FUNC",
    ]
    vals = [sev_counts.get(k, 0) for k in keys]
    colors = [SLATE, NAVY, RISK_RED, RISK_RED, TEAL]

    bars1 = ax1.barh(cats[::-1], vals[::-1], color=colors[::-1], height=0.6)
    for bar, v in zip(bars1, vals[::-1]):
        ax1.text(
            v + 8,
            bar.get_y() + bar.get_height() / 2,
            f"{v}",
            va="center",
            fontsize=8.5,
            fontweight="bold",
            color=INK,
        )
    total_flags = len(findings)
    non_cache = [f for f in findings if f["category"] != "MISSING_CACHE"]
    non_cache_count = len(non_cache)
    cache_count = total_flags - non_cache_count

    ax1.set_xlim(0, max(vals) * 1.18)
    ax1.set_xlabel("Flagged Cells (count)")
    ax1.set_title(f"All {total_flags} Automated Scan Flags", loc="left", fontsize=10.5, fontweight="bold", color=NAVY, pad=8)
    ax1.tick_params(axis="y", labelsize=8)

    sheet_counts = Counter(f["sheet"] for f in non_cache)
    sheets = sorted(sheet_counts.keys(), key=lambda s: sheet_counts[s])
    s_vals = [sheet_counts[s] for s in sheets]
    bars2 = ax2.barh(sheets, s_vals, color=TEAL, height=0.55)
    for bar, v in zip(bars2, s_vals):
        ax2.text(
            v + 0.6,
            bar.get_y() + bar.get_height() / 2,
            f"{v}",
            va="center",
            fontsize=8.5,
            fontweight="bold",
            color=INK,
        )
    ax2.set_xlim(0, max(s_vals) * 1.25)
    ax2.set_xlabel("Non-Cache Flags (count)")
    ax2.set_title("Formula & Hardcode Flags by Sheet", loc="left", fontsize=10.5, fontweight="bold", color=NAVY, pad=8)
    ax2.tick_params(axis="y", labelsize=8.5)

    fig.suptitle(
        f"Automated Scan Finds {non_cache_count} Formula/Hardcode Flags & {cache_count} Uncached Cells",
        x=0.02,
        ha="left",
        fontsize=12,
        fontweight="bold",
        color=INK,
        y=0.98,
    )
    fig.text(
        0.01,
        0.01,
        "Source: Independent Python audit (openpyxl) of Screener.in export NSE COALINDIA.xlsx (read-only).",
        fontsize=7,
        color=MUTED,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_other_income_materiality(ws, years: list[str], out_path: Path) -> None:
    """Stacked 10-year PBT breakdown proving materiality of M7/N7 = 0."""
    pbt = [float(ws.cell(28, c).value or 0) for c in range(2, 12)]
    oi = [float(ws.cell(25, c).value or 0) for c in range(2, 12)]
    core_pbt = [p - o for p, o in zip(pbt, oi)]
    oi_pct = [o / p * 100 if p else 0 for o, p in zip(oi, pbt)]

    fig, ax = plt.subplots(figsize=(9.5, 4.3))
    x = range(len(years))
    ax.bar(x, core_pbt, color=NAVY, label="Core PBT (ex-Other Income)", width=0.62)
    ax.bar(x, oi, bottom=core_pbt, color=RISK_RED, label="Other Income (Omitted by M7/N7 = 0)", width=0.62)

    for i, (total, pct) in enumerate(zip(pbt, oi_pct)):
        ax.text(i, total + 1200, f"{pct:.0f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=RISK_RED)

    ax.set_xticks(list(x))
    ax.set_xticklabels(years, fontsize=8.5)
    ax.set_ylabel("₹ Crores")
    ax.set_ylim(0, max(pbt) * 1.18)
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax.set_title(
        f"Hardcoding Other Income = 0 (M7/N7) Erases {oi_pct[-1]:.0f}% of Coal India's {years[-1]} PBT",
        loc="left",
        fontsize=11.5,
        fontweight="bold",
        color=INK,
        pad=14,
    )
    ax.text(
        0.0,
        1.01,
        "Labels above bars show Other Income as % of reported PBT (₹ Cr)",
        transform=ax.transAxes,
        fontsize=8,
        color=MUTED,
    )
    fig.text(
        0.01,
        0.01,
        "Source: Screener.in export NSE COALINDIA.xlsx (Data Sheet rows 25 & 28, FY17–FY26 consolidated).",
        fontsize=7,
        color=MUTED,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.96])
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_reconciliation_checks(ws, years: list[str], out_path: Path) -> None:
    """2-panel reconciliation diagnostics: P&L tie-out gap & negative Other Expenses."""
    pbt = [float(ws.cell(28, c).value or 0) for c in range(2, 12)]
    tax = [float(ws.cell(29, c).value or 0) for c in range(2, 12)]
    pat = [float(ws.cell(30, c).value or 0) for c in range(2, 12)]
    pnl_gap = [(p - t) - n for p, t, n in zip(pbt, tax, pat)]
    other_exp = [float(ws.cell(24, c).value or 0) for c in range(2, 12)]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.1))

    c1 = [RISK_RED if abs(v) > 0.5 else SLATE for v in pnl_gap]
    ax1.bar(years, pnl_gap, color=c1, width=0.6)
    ax1.axhline(0, color=MUTED, linewidth=0.8)
    for i, v in enumerate(pnl_gap):
        if abs(v) > 5:
            va = "top" if v < 0 else "bottom"
            offset = -2.2 if v < 0 else 2.2
            ax1.text(i, v + offset, f"{v:.1f}", ha="center", va=va, fontsize=7, color=INK, fontweight="bold")
    ax1.set_ylim(min(pnl_gap) - 14, max(pnl_gap) + 14)
    ax1.set_ylabel("₹ Crores")
    ax1.set_title("P&L Tie-Out Gap: (PBT − Tax) − PAT", loc="left", fontsize=10, fontweight="bold", color=NAVY, pad=8)
    ax1.tick_params(axis="x", rotation=40, labelsize=7.5)

    c2 = [RISK_RED if v < 0 else TEAL for v in other_exp]
    ax2.bar(years, other_exp, color=c2, width=0.6)
    ax2.axhline(0, color=MUTED, linewidth=0.8)
    for i, v in enumerate(other_exp):
        if v < 0:
            ax2.text(i, v - 180, f"{v:,.0f}", ha="center", va="top", fontsize=7, color=RISK_RED, fontweight="bold")
    ax2.set_ylim(min(other_exp) - 950, max(other_exp) * 1.15)
    ax2.set_ylabel("₹ Crores")
    ax2.set_title("Other Expenses Sign Check (Red = Negative)", loc="left", fontsize=10, fontweight="bold", color=NAVY, pad=8)
    ax2.tick_params(axis="x", rotation=40, labelsize=7.5)

    fig.suptitle(
        f"Reconciliation Gaps & Sign Anomalies Across {years[0]}–{years[-1]}",
        x=0.02,
        ha="left",
        fontsize=12,
        fontweight="bold",
        color=INK,
        y=0.98,
    )
    fig.text(
        0.01,
        0.01,
        "Source: Screener.in export NSE COALINDIA.xlsx (Data Sheet rows 24, 28–30). Negative Other Expenses reflect reversals/netting.",
        fontsize=7,
        color=MUTED,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_valuation_impact_3d_surface(ws, out_path: Path) -> None:
    """3D dual-surface chart: Sales Growth x OPM -> Implied Share Price (₹).

    Compares the corrected model (retaining FY26 Other Income) against the
    buggy Screener.in projection cells (Profit & Loss!M7/N7 hardcoded to 0).
    """
    cmp_price = float(ws.cell(8, 2).value)
    mcap_cr = float(ws.cell(9, 2).value)
    shares_cr = mcap_cr / cmp_price

    sales_fy26 = float(ws.cell(17, 11).value)
    oi_fy26 = float(ws.cell(25, 11).value)
    dep_fy26 = float(ws.cell(26, 11).value)
    int_fy26 = float(ws.cell(27, 11).value)
    pbt_fy26 = float(ws.cell(28, 11).value)
    tax_fy26 = float(ws.cell(29, 11).value)
    pat_fy26 = float(ws.cell(30, 11).value)

    eff_tax = tax_fy26 / pbt_fy26
    pe_fy26 = cmp_price / (pat_fy26 / shares_cr)

    growth_vals = np.linspace(-0.05, 0.15, 25)   # -5% to +15%
    opm_vals = np.linspace(0.16, 0.30, 25)       # 16% to 30%
    G, M = np.meshgrid(growth_vals, opm_vals)

    sales_grid = sales_fy26 * (1 + G)
    op_profit_grid = sales_grid * M

    price_fixed = ((op_profit_grid + oi_fy26 - dep_fy26 - int_fy26) * (1 - eff_tax) / shares_cr) * pe_fy26
    price_buggy = ((op_profit_grid + 0.0 - dep_fy26 - int_fy26) * (1 - eff_tax) / shares_cr) * pe_fy26
    gap_rs = float(np.mean(price_fixed - price_buggy))

    fig = plt.figure(figsize=(10.5, 6.2))
    fig.patch.set_facecolor("white")
    ax = fig.add_subplot(111, projection="3d")

    ax.plot_surface(
        G * 100, M * 100, price_fixed,
        color=NAVY, alpha=0.80, edgecolor="white", linewidth=0.25, antialiased=True,
    )
    ax.plot_surface(
        G * 100, M * 100, price_buggy,
        color=RISK_RED, alpha=0.72, edgecolor="white", linewidth=0.25, antialiased=True,
    )

    ax.set_xlabel("Sales Growth (%)", labelpad=8, fontsize=9, fontweight="bold", color=INK)
    ax.set_ylabel("Operating Margin (%)", labelpad=8, fontsize=9, fontweight="bold", color=INK)
    ax.set_zlabel("Implied Price (₹/share)", labelpad=8, fontsize=9, fontweight="bold", color=INK)
    ax.tick_params(labelsize=8, colors=INK)

    ax.view_init(elev=22, azim=-132)
    ax.xaxis.pane.fill = True
    ax.yaxis.pane.fill = True
    ax.zaxis.pane.fill = True
    ax.xaxis.pane.set_facecolor("#F4F7FA")
    ax.yaxis.pane.set_facecolor("#F4F7FA")
    ax.zaxis.pane.set_facecolor("#EAF2F8")
    ax.grid(True, linestyle="--", linewidth=0.4, alpha=0.5)

    legend_handles = [
        Patch(facecolor=NAVY, alpha=0.85, label=f"Corrected Model (FY26 Other Income = ₹{oi_fy26:,.0f} Cr)"),
        Patch(facecolor=RISK_RED, alpha=0.78, label="Buggy Screener Template (M7/N7 = 0)"),
    ]
    ax.legend(handles=legend_handles, loc="upper left", frameon=True, facecolor="white", edgecolor="#D0D7DE", fontsize=8.5, bbox_to_anchor=(0.02, 0.96))

    fig.suptitle(
        f"3D Sensitivity: Zeroing Other Income Drops Implied Price by ₹{gap_rs:.0f}/share Across Every Scenario",
        x=0.03,
        ha="left",
        fontsize=11.5,
        fontweight="bold",
        color=INK,
        y=0.97,
    )
    fig.text(
        0.03,
        0.925,
        f"Holding FY26 P/E ({pe_fy26:.1f}×), effective tax ({eff_tax*100:.1f}%), D&A, and interest constant  |  Vertical gap = ₹{gap_rs:.0f}/share ({gap_rs/cmp_price*100:.1f}% of CMP ₹{cmp_price:.0f})",
        fontsize=8,
        color=MUTED,
    )
    fig.text(
        0.01,
        0.01,
        "Source: Independent sensitivity model built from NSE COALINDIA.xlsx (Data Sheet FY26 consolidated inputs).",
        fontsize=7,
        color=MUTED,
    )
    fig.subplots_adjust(left=0.02, right=0.96, bottom=0.06, top=0.91)
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    findings = scan_workbook(MODEL_PATH)
    wb = openpyxl.load_workbook(MODEL_PATH, data_only=False)
    ws = wb["Data Sheet"]
    years = [f"FY{str(ws.cell(16, c).value.year)[-2:]}" for c in range(2, 12)]

    plot_findings_summary(findings, OUT_DIR / "01_audit_findings_summary.png")
    plot_other_income_materiality(ws, years, OUT_DIR / "02_other_income_materiality.png")
    plot_reconciliation_checks(ws, years, OUT_DIR / "03_reconciliation_and_sign_checks.png")
    plot_valuation_impact_3d_surface(ws, OUT_DIR / "04_valuation_impact_3d_surface.png")
    print(f"Saved 4 charts to {OUT_DIR}")


if __name__ == "__main__":
    main()

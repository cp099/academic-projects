"""Generate 3 REPORT_DESIGN_SYSTEM.md-compliant charts directly from HINDUNILVR_DCF_Model.xlsx.

Usage:
    .venv/bin/python src/charts.py
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from openpyxl import load_workbook

PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_DIR / "model" / "HINDUNILVR_DCF_Model.xlsx"
CHARTS_DIR = PROJECT_DIR / "charts"

# REPORT_DESIGN_SYSTEM.md exact palette
NAVY = "#1D4E89"
TEAL = "#00A6A6"
SLATE = "#6C7A89"
ICE = "#EAF2F8"
CRIMSON = "#B91C1C"
INK = "#222222"
MUTED = "#666666"
GRID = "#E2E8F0"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
    "axes.edgecolor": GRID,
    "axes.linewidth": 0.8,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def load_data() -> dict:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model workbook not found: {MODEL_PATH}")
    wb = load_workbook(MODEL_PATH, data_only=True)
    dcf = wb["DCF"]
    assump = wb["Assumptions"]
    wacc = wb["WACC"]

    years = [dcf.cell(4, c).value for c in range(2, 7)]
    fcff = [dcf.cell(14, c).value for c in range(2, 7)]
    pv_fcff = [dcf.cell(19, c).value for c in range(2, 7)]

    cmp_price = assump["B7"].value
    wacc_val = wacc["B23"].value
    ggm_price = dcf["B31"].value
    exit_price = dcf["C31"].value
    blended_price = dcf["B34"].value
    ggm_implied_mult = dcf["B35"].value
    exit_implied_g = dcf["C35"].value

    # Sensitivity Table A (WACC x g)
    g_headers = [dcf.cell(39, c).value for c in range(2, 7)]
    wacc_rows_a = [dcf.cell(r, 1).value for r in range(40, 45)]
    grid_ggm = np.array([[dcf.cell(r, c).value for c in range(2, 7)] for r in range(40, 45)])

    # Sensitivity Table B (WACC x Exit Multiple)
    mult_headers = [dcf.cell(47, c).value for c in range(2, 7)]
    wacc_rows_b = [dcf.cell(r, 1).value for r in range(48, 53)]
    grid_mult = np.array([[dcf.cell(r, c).value for c in range(2, 7)] for r in range(48, 53)])

    return {
        "years": years,
        "fcff": fcff,
        "pv_fcff": pv_fcff,
        "cmp": cmp_price,
        "wacc": wacc_val,
        "ggm_price": ggm_price,
        "exit_price": exit_price,
        "blended_price": blended_price,
        "ggm_implied_mult": ggm_implied_mult,
        "exit_implied_g": exit_implied_g,
        "g_headers": g_headers,
        "wacc_rows_a": wacc_rows_a,
        "grid_ggm": grid_ggm,
        "mult_headers": mult_headers,
        "wacc_rows_b": wacc_rows_b,
        "grid_mult": grid_mult,
    }


def chart_01_fcff_forecast(d: dict) -> None:
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=200)
    x = np.arange(len(d["years"]))
    w = 0.36

    b1 = ax.bar(x - w / 2, d["fcff"], w, label="Unlevered FCFF (₹ Cr)", color=NAVY, zorder=3)
    b2 = ax.bar(x + w / 2, d["pv_fcff"], w, label="Present Value of FCFF (₹ Cr)", color=TEAL, zorder=3)

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 260,
                f"₹{h:,.0f}",
                ha="center",
                va="bottom",
                fontsize=7.8,
                fontweight="bold",
                color=INK,
            )

    ax.set_xticks(x)
    ax.set_xticklabels(d["years"], fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, max(d["fcff"]) * 1.18)
    ax.yaxis.grid(True, linestyle="--", color=GRID, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylabel("INR (₹ Crores)", fontsize=9, color=MUTED)
    ax.legend(frameon=False, loc="upper left", fontsize=8.8)

    pv_total = sum(d["pv_fcff"])
    fig.suptitle(
        "Hindustan Unilever: 5-Year FCFF Forecast & Discounted Present Value",
        x=0.06, y=0.96, ha="left", fontsize=12.5, fontweight="bold", color=NAVY,
    )
    ax.set_title(
        f"Mid-year discounting at {d['wacc']*100:.2f}% WACC  ·  Cumulative 5-Yr PV(FCFF): ₹{pv_total:,.0f} Cr",
        loc="left", fontsize=8.8, color=TEAL, pad=10,
    )
    fig.text(
        0.06, 0.02,
        "Source: model/HINDUNILVR_DCF_Model.xlsx (DCF tab) | Consolidated, INR ₹ Cr",
        fontsize=7.3, color=MUTED, style="italic",
    )
    plt.tight_layout(rect=[0.02, 0.04, 0.99, 0.91])
    fig.savefig(CHARTS_DIR / "01_fcff_forecast.png", dpi=200)
    plt.close(fig)


def chart_02_valuation_comparison(d: dict) -> None:
    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=200)

    labels = [
        f"Gordon Growth\n(g = 5.0%  ·  implies {d['ggm_implied_mult']:.1f}x)",
        "Blended Avg\n(50% GGM / 50% Exit Mult)",
        f"Exit EV/EBITDA\n(38.0x  ·  implies g = {d['exit_implied_g']*100:.1f}%)",
    ]
    values = [d["ggm_price"], d["blended_price"], d["exit_price"]]
    colors = [CRIMSON if v < d["cmp"] else TEAL for v in values]

    y = np.arange(len(labels))
    bars = ax.barh(y, values, height=0.50, color=colors, zorder=3)
    ax.axvline(d["cmp"], color=NAVY, linestyle="--", linewidth=1.8, zorder=4)
    ax.set_ylim(-0.52, 2.72)
    ax.text(
        d["cmp"], 2.44, f"CMP: ₹{d['cmp']:,.0f}",
        color=NAVY, fontsize=8.4, fontweight="bold", va="center", ha="center",
        bbox=dict(boxstyle="round,pad=0.28", facecolor=ICE, edgecolor=NAVY, linewidth=0.9),
        zorder=5,
    )

    for bar, v in zip(bars, values):
        diff = (v / d["cmp"] - 1) * 100
        sign = "+" if diff >= 0 else ""
        label_txt = f"₹{v:,.0f}  ({sign}{diff:.1f}%)"
        # Place label inside bar when outside placement would cross the CMP reference line
        if v < d["cmp"] and (d["cmp"] - v) < 700:
            ax.text(
                v - 45, bar.get_y() + bar.get_height() / 2,
                label_txt,
                va="center", ha="right", fontsize=8.6, fontweight="bold", color="white",
                zorder=5,
            )
        else:
            ax.text(
                v + 45, bar.get_y() + bar.get_height() / 2,
                label_txt,
                va="center", ha="left", fontsize=8.6, fontweight="bold", color=INK,
                zorder=5,
            )

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9, fontweight="bold")
    ax.set_xlim(0, max(max(values), d["cmp"]) * 1.32)
    ax.xaxis.grid(True, linestyle="--", color=GRID, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlabel("Implied Share Price (₹)", fontsize=9, color=MUTED)

    fig.suptitle(
        "Dual Terminal Value Cross-Check vs. Current Market Price",
        x=0.06, y=0.96, ha="left", fontsize=12.5, fontweight="bold", color=NAVY,
    )
    ax.set_title(
        "Implied Equity Value per Share (₹) — Highlights Indian FMCG Quality-Multiple Premium",
        loc="left", fontsize=8.8, color=TEAL, pad=14,
    )
    fig.text(
        0.06, 0.02,
        "Source: model/HINDUNILVR_DCF_Model.xlsx (DCF tab) | Red = Below CMP, Teal = Above CMP | NSE: HINDUNILVR",
        fontsize=7.3, color=MUTED, style="italic",
    )
    plt.tight_layout(rect=[0.02, 0.04, 0.99, 0.88])
    fig.savefig(CHARTS_DIR / "02_valuation_comparison.png", dpi=200)
    plt.close(fig)


def chart_03_sensitivity_heatmaps(d: dict) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.4), dpi=200)
    cmap = LinearSegmentedColormap.from_list("inst", ["#FCE8E6", ICE, "#BFE8E8", TEAL])

    panels = [
        (axes[0], d["grid_ggm"], d["wacc_rows_a"], [f"{g*100:.1f}%" for g in d["g_headers"]],
         "GGM: WACC vs. Terminal Growth (g)", "Terminal Growth Rate (g)"),
        (axes[1], d["grid_mult"], d["wacc_rows_b"], [f"{m:.0f}x" for m in d["mult_headers"]],
         "Exit Multiple: WACC vs. EV/EBITDA", "Exit EV/EBITDA Multiple"),
    ]

    for ax, grid, rows, cols, title, xlabel in panels:
        im = ax.imshow(grid, cmap=cmap, aspect="auto")
        ax.set_xticks(np.arange(len(cols)))
        ax.set_xticklabels(cols, fontsize=8.5, fontweight="bold")
        ax.set_yticks(np.arange(len(rows)))
        ax.set_yticklabels([f"{w*100:.2f}%" for w in rows], fontsize=8.5, fontweight="bold")
        ax.set_xlabel(xlabel, fontsize=8.5, color=MUTED, labelpad=6)
        ax.set_ylabel("WACC", fontsize=8.5, color=MUTED)
        ax.set_title(title, fontsize=9.8, fontweight="bold", color=NAVY, pad=8)

        for i in range(grid.shape[0]):
            for j in range(grid.shape[1]):
                val = grid[i, j]
                is_center = (i == 2 and j == 2)
                ax.text(
                    j, i, f"₹{val:,.0f}",
                    ha="center", va="center",
                    fontsize=7.8,
                    fontweight="bold" if is_center else "normal",
                    color=NAVY if is_center else INK,
                )
        # Highlight base-case center cell
        rect = plt.Rectangle((1.5, 1.5), 1, 1, fill=False, edgecolor=NAVY, linewidth=2.0)
        ax.add_patch(rect)

    fig.suptitle(
        "Two-Way DCF Sensitivity Analysis: Implied Share Price (₹)",
        x=0.04, y=0.97, ha="left", fontsize=12.5, fontweight="bold", color=NAVY,
    )
    fig.text(
        0.04, 0.02,
        f"Source: model/HINDUNILVR_DCF_Model.xlsx (DCF tab) | Navy box = Base Case (10.69% WACC) | CMP = ₹{d['cmp']:,.0f}",
        fontsize=7.3, color=MUTED, style="italic",
    )
    plt.tight_layout(rect=[0.01, 0.05, 0.99, 0.91])
    fig.savefig(CHARTS_DIR / "03_sensitivity_heatmaps.png", dpi=200)
    plt.close(fig)


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    data = load_data()
    chart_01_fcff_forecast(data)
    chart_02_valuation_comparison(data)
    chart_03_sensitivity_heatmaps(data)
    print(f"Saved 3 charts to {CHARTS_DIR}")


if __name__ == "__main__":
    main()

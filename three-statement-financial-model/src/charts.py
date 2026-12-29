"""Generate institutional REPORT_DESIGN_SYSTEM.md charts from HINDUNILVR 3-Statement Model."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import openpyxl

# Paths (relative to project root — no hardcoded machine paths)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "model" / "HINDUNILVR_3Statement_Model.xlsx"
CHARTS_DIR = PROJECT_ROOT / "charts"

# Unified Academic Projects Palette (REPORT_DESIGN_SYSTEM.md)
NAVY = "#1D4E89"      # Primary / Actuals / Core
TEAL = "#00A6A6"      # Secondary / Forecast / Growth
SLATE = "#6C7A89"     # Baseline / Neutral
ICE_BLUE = "#EAF2F8"  # Subtle Shading
INK = "#222222"       # Labels & Body Text
MUTED = "#666666"     # Captions & Source Footnotes
RISK_RED = "#B91C1C"  # Bear / Downside / Outflows

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#CCCCCC",
    "axes.linewidth": 0.8,
    "figure.dpi": 180,
    "savefig.facecolor": "white",
    "axes.facecolor": "white",
})


def load_model_data() -> dict:
    """Read historical + Base forecast series and scenario inputs from the Excel workbook."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Workbook not found at {MODEL_PATH}")

    wb = openpyxl.load_workbook(MODEL_PATH, data_only=True)
    ws_m = wb["Model"]
    ws_a = wb["Assumptions"]

    cols = list(range(2, 12))  # B..K (FY22A..FY31E)
    years = [str(ws_m.cell(4, c).value) for c in cols]

    def row_vals(row_idx: int) -> list[float]:
        return [float(ws_m.cell(row_idx, c).value or 0.0) for c in cols]

    # Scenario assumptions from Assumptions tab (cols C=Bear, D=Base, E=Bull)
    scenarios = {}
    for col_idx, name in [(3, "Bear"), (4, "Base"), (5, "Bull")]:
        scenarios[name] = {
            "rev_growth": float(ws_a.cell(7, col_idx).value),
            "raw_mat_pct": float(ws_a.cell(8, col_idx).value),
            "power_pct": float(ws_a.cell(9, col_idx).value),
            "other_mfg_pct": float(ws_a.cell(10, col_idx).value),
            "emp_pct": float(ws_a.cell(11, col_idx).value),
            "sga_pct": float(ws_a.cell(12, col_idx).value),
            "other_opex_pct": float(ws_a.cell(13, col_idx).value),
            "da_pct": float(ws_a.cell(14, col_idx).value),
            "treasury_yield": float(ws_a.cell(15, col_idx).value),
            "interest_rate": float(ws_a.cell(16, col_idx).value),
            "tax_rate": float(ws_a.cell(17, col_idx).value),
            "payout_ratio": float(ws_a.cell(18, col_idx).value),
            "dso": float(ws_a.cell(19, col_idx).value),
            "dio": float(ws_a.cell(20, col_idx).value),
            "other_oa_pct": float(ws_a.cell(21, col_idx).value),
            "other_liab_pct": float(ws_a.cell(22, col_idx).value),
            "capex_pct": float(ws_a.cell(23, col_idx).value),
        }

    fy26_base = {
        "rev": float(ws_m.cell(5, 6).value),
        "cash": float(ws_m.cell(27, 6).value),
        "rec": float(ws_m.cell(28, 6).value),
        "inv": float(ws_m.cell(29, 6).value),
        "other_oa": float(ws_m.cell(30, 6).value),
        "investments": float(ws_m.cell(31, 6).value),
        "net_block": float(ws_m.cell(32, 6).value),
        "cwip": float(ws_m.cell(33, 6).value),
        "other_liab": float(ws_m.cell(37, 6).value),
        "debt": float(ws_m.cell(38, 6).value),
        "share_cap": float(ws_m.cell(40, 6).value),
        "reserves": float(ws_m.cell(41, 6).value),
    }

    return {
        "years": years,
        "revenue": row_vals(5),
        "ebitda": row_vals(13),
        "pat": row_vals(21),
        "dividends": row_vals(22),
        "cash": row_vals(27),
        "cfo": row_vals(48),
        "cfi": row_vals(49),
        "cff": row_vals(50),
        "scenarios": scenarios,
        "fy26_base": fy26_base,
    }


def simulate_fy31(params: dict, base: dict) -> dict:
    """Replicate the exact non-circular Excel 3-statement logic for any scenario."""
    rev = base["rev"]
    cash = base["cash"]
    nwc = base["rec"] + base["inv"] + base["other_oa"] - base["other_liab"]
    net_block = base["net_block"]
    debt = base["debt"]
    investments = base["investments"]
    reserves = base["reserves"]

    for _ in range(5):  # FY27E..FY31E
        rev = rev * (1.0 + params["rev_growth"])
        raw_mat = rev * params["raw_mat_pct"]
        opex = rev * (
            params["raw_mat_pct"]
            + params["power_pct"]
            + params["other_mfg_pct"]
            + params["emp_pct"]
            + params["sga_pct"]
            + params["other_opex_pct"]
        )
        ebitda = rev - opex
        da = net_block * params["da_pct"]
        ebit = ebitda - da
        other_inc = (cash + investments) * params["treasury_yield"]
        interest = debt * params["interest_rate"]
        pbt = ebit + other_inc - interest
        tax = pbt * params["tax_rate"]
        pat = pbt - tax
        div = pat * params["payout_ratio"]

        new_rec = rev * params["dso"] / 365.0
        new_inv = raw_mat * params["dio"] / 365.0
        new_other_oa = rev * params["other_oa_pct"]
        new_other_liab = rev * params["other_liab_pct"]
        new_nwc = new_rec + new_inv + new_other_oa - new_other_liab
        delta_nwc = new_nwc - nwc

        capex = rev * params["capex_pct"]
        net_block = net_block + capex - da

        cfo = pat + da - delta_nwc
        cfi = -capex
        cff = -div
        cash = cash + cfo + cfi + cff
        reserves = reserves + pat - div
        nwc = new_nwc

    return {"revenue": rev, "ebitda": ebitda, "pat": pat, "cash": cash}


def make_chart_1_revenue_ebitda(data: dict) -> None:
    years = data["years"]
    rev = np.array(data["revenue"]) / 1000.0  # ₹ '000 Cr
    ebitda = np.array(data["ebitda"]) / 1000.0
    margin = (np.array(data["ebitda"]) / np.array(data["revenue"])) * 100.0

    x = np.arange(len(years))
    bar_colors = [NAVY] * 5 + [TEAL] * 5

    fig, ax1 = plt.subplots(figsize=(10.5, 5.2))
    bars = ax1.bar(x, rev, width=0.62, color=bar_colors, edgecolor="none", zorder=3)
    ax1.bar(x, ebitda, width=0.34, color="#FFFFFF", alpha=0.35, zorder=4)

    for i, (r, m) in enumerate(zip(rev, margin)):
        ax1.text(x[i], r + 1.4, f"{r:.1f}k", ha="center", va="bottom", fontsize=7.5, color=INK, fontweight="bold")

    ax1.axvline(4.5, color=SLATE, linestyle="--", linewidth=1.0, zorder=2)
    ax1.text(2.0, 121, "ACTUALS (FY22A–FY26A)", ha="center", fontsize=8, color=NAVY, fontweight="bold")
    ax1.text(7.0, 121, "BASE FORECAST (FY27E–FY31E)", ha="center", fontsize=8, color=TEAL, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels(years, fontsize=8.5, color=INK)
    ax1.set_ylabel("₹ '000 Crores", fontsize=9, color=INK, fontweight="bold")
    ax1.set_ylim(0, 130)
    ax1.grid(axis="y", color="#E5E7EB", linewidth=0.7, zorder=0)

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_color("#CCCCCC")
    ax2.plot(x, margin, color=RISK_RED, marker="o", linewidth=2.0, markersize=4.5, label="EBITDA Margin (%)", zorder=5)
    ax2.set_ylabel("EBITDA Margin (%)", fontsize=9, color=RISK_RED, fontweight="bold")
    ax2.set_ylim(8, 28)
    ax2.tick_params(axis="y", colors=RISK_RED, labelsize=8.5)

    for i, m in enumerate(margin):
        ax2.text(x[i], m + 0.5, f"{m:.1f}%", ha="center", va="bottom", fontsize=7.2, color=RISK_RED, fontweight="bold")

    fig.suptitle(
        "Hindustan Unilever Ltd: Revenue Grows to ₹90.4k Cr by FY31E at Stable ~24% EBITDA Margin",
        fontsize=11.5, fontweight="bold", color=NAVY, x=0.06, ha="left", y=0.97,
    )
    ax1.set_title(
        "Consolidated financials (₹ '000 Cr) | Inner pale bars = EBITDA | Base Case: 7.0% rev. CAGR",
        fontsize=8.8, color=MUTED, loc="left", pad=12,
    )
    fig.text(
        0.06, 0.015,
        "Source: Screener.in Consolidated Filings (FY22A–FY26A) & HINDUNILVR_3Statement_Model.xlsx (FY27E–FY31E Base Case).",
        fontsize=7.3, color=MUTED,
    )
    fig.tight_layout(rect=[0.02, 0.04, 0.98, 0.92])
    fig.savefig(CHARTS_DIR / "01_revenue_ebitda_trend.png")
    plt.close(fig)


def make_chart_2_cash_flows(data: dict) -> None:
    years = data["years"]
    cfo = np.array(data["cfo"]) / 1000.0
    capex = np.array(data["cfi"]) / 1000.0  # negative
    cash = np.array(data["cash"]) / 1000.0

    x = np.arange(len(years))
    fig, ax1 = plt.subplots(figsize=(10.5, 5.2))

    ax1.bar(x, cfo, width=0.55, color=[NAVY] * 5 + [TEAL] * 5, label="Operating Cash Flow (CFO)", zorder=3)
    ax1.bar(x, capex, width=0.55, color=SLATE, alpha=0.85, label="Investing Cash Flow / Capex", zorder=3)
    ax1.axhline(0, color=INK, linewidth=0.8, zorder=4)
    ax1.axvline(4.5, color=SLATE, linestyle="--", linewidth=1.0, zorder=2)

    for i, c in enumerate(cfo):
        ax1.text(x[i], c + 0.45, f"{c:.1f}k", ha="center", va="bottom", fontsize=7.2, color=INK)

    ax1.set_xticks(x)
    ax1.set_xticklabels(years, fontsize=8.5, color=INK)
    ax1.set_ylabel("Cash Flow (₹ '000 Crores)", fontsize=9, color=INK, fontweight="bold")
    ax1.set_ylim(-8, 23)
    ax1.grid(axis="y", color="#E5E7EB", linewidth=0.7, zorder=0)

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_color("#CCCCCC")
    ax2.plot(x, cash, color=RISK_RED, marker="s", linewidth=2.1, markersize=4.5, label="Ending Cash & Bank (Right Axis)", zorder=5)
    ax2.set_ylabel("Ending Cash & Bank (₹ '000 Cr)", fontsize=9, color=RISK_RED, fontweight="bold")
    ax2.set_ylim(0, 22)
    ax2.tick_params(axis="y", colors=RISK_RED, labelsize=8.5)

    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(handles1 + handles2, labels1 + labels2, loc="upper left", frameon=False, fontsize=8)

    fig.suptitle(
        "Strong Negative Working Capital Fuels ₹18.7k Cr CFO & ₹18.0k Cr Cash Pile by FY31E",
        fontsize=11.5, fontweight="bold", color=NAVY, x=0.06, ha="left", y=0.97,
    )
    ax1.set_title(
        "FY25A positive CFI (+₹6.5k Cr) reflects investment/asset proceeds; forecast assumes Capex = 2.2% of Revenue",
        fontsize=8.8, color=MUTED, loc="left", pad=12,
    )
    fig.text(
        0.06, 0.015,
        "Source: Screener.in Consolidated Filings (FY22A–FY26A) & HINDUNILVR_3Statement_Model.xlsx (FY27E–FY31E Base Case).",
        fontsize=7.3, color=MUTED,
    )
    fig.tight_layout(rect=[0.02, 0.04, 0.98, 0.92])
    fig.savefig(CHARTS_DIR / "02_cash_flow_and_balance.png")
    plt.close(fig)


def make_chart_3_scenarios(data: dict) -> None:
    metrics = ["Revenue", "EBITDA", "Net Profit (PAT)", "Ending Cash"]
    keys = ["revenue", "ebitda", "pat", "cash"]

    results = {
        name: simulate_fy31(params, data["fy26_base"])
        for name, params in data["scenarios"].items()
    }

    x = np.arange(len(metrics))
    width = 0.25

    fig, ax = plt.subplots(figsize=(10.2, 5.0))
    colors = {"Bear": RISK_RED, "Base": NAVY, "Bull": TEAL}

    for idx, scen in enumerate(["Bear", "Base", "Bull"]):
        vals = [results[scen][k] / 1000.0 for k in keys]
        offset = (idx - 1) * width
        bars = ax.bar(x + offset, vals, width=width, color=colors[scen], label=f"{scen} Case", zorder=3)
        for b, v in zip(bars, vals):
            ax.text(
                b.get_x() + b.get_width() / 2, v + 1.5,
                f"{v:.1f}k", ha="center", va="bottom", fontsize=7.5, color=INK, fontweight="bold",
            )

    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=9.5, color=INK, fontweight="bold")
    ax.set_ylabel("FY31E Value (₹ '000 Crores)", fontsize=9, color=INK, fontweight="bold")
    ax.set_ylim(0, 120)
    ax.grid(axis="y", color="#E5E7EB", linewidth=0.7, zorder=0)
    ax.legend(frameon=False, loc="upper right", fontsize=9, ncol=3)

    fig.suptitle(
        "FY31E Scenario Sensitivity: Bear vs. Base vs. Bull Outcomes",
        fontsize=11.5, fontweight="bold", color=NAVY, x=0.06, ha="left", y=0.97,
    )
    ax.set_title(
        "Live toggle controlled via Assumptions!B4 (1 = Bear · 2 = Base · 3 = Bull) | All 3 scenarios balance to ₹0.00",
        fontsize=8.8, color=MUTED, loc="left", pad=12,
    )
    fig.text(
        0.06, 0.015,
        "Source: HINDUNILVR_3Statement_Model.xlsx (Assumptions & Model tabs). Values shown in ₹ '000 Cr.",
        fontsize=7.3, color=MUTED,
    )
    fig.tight_layout(rect=[0.02, 0.04, 0.98, 0.92])
    fig.savefig(CHARTS_DIR / "03_scenario_comparison.png")
    plt.close(fig)


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    data = load_model_data()
    make_chart_1_revenue_ebitda(data)
    make_chart_2_cash_flows(data)
    make_chart_3_scenarios(data)
    print(f"Generated 3 charts in {CHARTS_DIR}")


if __name__ == "__main__":
    main()

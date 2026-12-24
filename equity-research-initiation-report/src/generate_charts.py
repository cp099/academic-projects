"""Generate publication-grade charts for the HCL Technologies Equity Research Initiation Report.

Reads directly from model/HCLTECH_Financial_Model.xlsx (data_only=True) with zero hardcoded
financial history values and relative paths so the script runs cleanly on any machine.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "model" / "HCLTECH_Financial_Model.xlsx"
REPORT_DIR = ROOT / "charts"

NAVY = "#1B365D"
SLATE = "#5C768D"
ACCENT = "#D95F02"
TEAL = "#0F766E"
MUTED = "#94A3B8"


def _compute_dcf_price(rev0, g, ebit_m, tax, conv, wacc, tg, net_debt, shares):
    pv = 0.0
    rev = rev0
    fcff = 0.0
    df = 1.0
    for t in range(1, 6):
        rev *= 1 + g
        fcff = rev * ebit_m * (1 - tax) * conv
        df = 1 / ((1 + wacc) ** t)
        pv += fcff * df
    tv = fcff * (1 + tg) / (wacc - tg)
    ev = pv + tv * df
    return (ev - net_debt) / shares


def chart_revenue_and_margins(wb):
    ws = wb["Income_Statement"]
    years = [ws.cell(3, c).value for c in range(2, 7)]
    sales = [ws.cell(4, c).value for c in range(2, 7)]
    ebitda_m = [ws.cell(17, c).value * 100 for c in range(2, 7)]
    ebit_m = [ws.cell(18, c).value * 100 for c in range(2, 7)]

    fig, ax1 = plt.subplots(figsize=(8.5, 4.8), dpi=200)
    bars = ax1.bar(years, sales, color=NAVY, width=0.52, alpha=0.92, label="Revenue (₹ Cr)")
    ax1.set_ylabel("Revenue (₹ Cr)", color=NAVY, fontsize=10, fontweight="bold")
    ax1.set_ylim(0, max(sales) * 1.58)
    ax1.tick_params(axis="y", colors=NAVY)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)

    for bar, val in zip(bars, sales):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            val / 2,
            f"₹{val:,.0f}",
            ha="center",
            va="center",
            fontsize=8.5,
            color="white",
            fontweight="bold",
        )

    ax2 = ax1.twinx()
    ax2.plot(years, ebitda_m, marker="o", linewidth=2.2, color=TEAL, label="EBITDA Margin (%)")
    ax2.plot(years, ebit_m, marker="s", linewidth=2.2, color=ACCENT, label="EBIT Margin (%)")
    ax2.set_ylabel("Margin (%)", color="#334155", fontsize=10, fontweight="bold")
    ax2.set_ylim(4, 30)
    ax2.spines["top"].set_visible(False)

    for x, y in zip(years, ebitda_m):
        ax2.annotate(f"{y:.1f}%", (x, y), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=8.5, color=TEAL, fontweight="bold")
    for x, y in zip(years, ebit_m):
        ax2.annotate(f"{y:.1f}%", (x, y), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=8.5, color=ACCENT, fontweight="bold")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=False, fontsize=8.5)
    ax1.set_title("HCL Technologies — Consolidated Revenue & Operating Margins (FY22–FY26)", fontsize=12, fontweight="bold", pad=14, color="#0F172A")
    fig.text(0.01, 0.01, "Source: Screener.in Consolidated Filings · Author Model (HCLTECH_Financial_Model.xlsx)", fontsize=7.5, color="#64748B")

    fig.tight_layout(rect=[0, 0.03, 1, 1])
    out = REPORT_DIR / "01_revenue_and_margins.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_dcf_scenarios(wb):
    ws = wb["DCF"]
    rev0 = ws["B4"].value
    tax = ws["B7"].value
    conv = ws["B8"].value
    net_debt = ws["B11"].value
    shares = ws["B12"].value
    cmp_price = ws["B13"].value

    labels = []
    prices = []
    for row in (36, 37, 38):  # Bear, Base, Bull scenario rows in DCF tab
        name = ws.cell(row, 1).value
        g = ws.cell(row, 2).value
        ebit_m = ws.cell(row, 3).value
        wacc = ws.cell(row, 4).value
        tg = ws.cell(row, 5).value
        price = _compute_dcf_price(rev0, g, ebit_m, tax, conv, wacc, tg, net_debt, shares)
        labels.append(f"{name} Case\n({g*100:.0f}% growth, {wacc*100:.1f}% WACC)")
        prices.append(price)

    colors = ["#B91C1C", NAVY, TEAL]

    fig, ax = plt.subplots(figsize=(8.0, 4.6), dpi=200)
    bars = ax.bar(labels, prices, color=colors, width=0.5, alpha=0.92)
    ax.axhline(cmp_price, color=ACCENT, linestyle="--", linewidth=2, label=f"Current Market Price: ₹{cmp_price:,.0f}")

    for bar, val in zip(bars, prices):
        diff = (val / cmp_price - 1) * 100
        sign = "+" if diff >= 0 else ""
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 35,
            f"₹{val:,.0f}\n({sign}{diff:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#0F172A",
        )

    ax.set_ylabel("Implied Fair Value (₹ / Share)", fontsize=10, fontweight="bold", color="#0F172A")
    ax.set_ylim(0, max(prices + [cmp_price]) * 1.25)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_title("HCLTECH — 5-Year FCFF DCF Scenario Range vs. Current Price", fontsize=12, fontweight="bold", pad=14, color="#0F172A")
    fig.text(
        0.01,
        0.01,
        f"Source: Author DCF Model (HCLTECH_Financial_Model.xlsx) · Net Cash ₹{-net_debt:,.0f} Cr added to EV",
        fontsize=7.5,
        color="#64748B",
    )

    fig.tight_layout(rect=[0, 0.03, 1, 1])
    out = REPORT_DIR / "02_dcf_scenario_valuation.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_peer_comps(wb):
    ws = wb["Comps"]
    companies = [ws.cell(r, 1).value for r in range(4, 9)]
    pes = [ws.cell(r, 3).value for r in range(4, 9)]
    peer_median = ws["C10"].value

    colors = [ACCENT if c == "HCLTECH" else SLATE for c in companies]

    fig, ax = plt.subplots(figsize=(8.0, 4.6), dpi=200)
    bars = ax.bar(companies, pes, color=colors, width=0.52, alpha=0.92)
    ax.axhline(peer_median, color=NAVY, linestyle="--", linewidth=2, label=f"Peer Median (ex-HCLTECH): {peer_median:.1f}x")

    for bar, val in zip(bars, pes):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 0.7,
            f"{val:.1f}x",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#0F172A",
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.9),
            zorder=5,
        )

    ax.set_ylabel("P/E Multiple (TTM)", fontsize=10, fontweight="bold", color="#0F172A")
    ax.set_ylim(0, max(pes) * 1.22)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_title("Indian IT Peer Valuation — TTM P/E Comparison", fontsize=12, fontweight="bold", pad=14, color="#0F172A")
    fig.text(0.01, 0.01, "Source: Screener.in Consolidated · Snapshot as of 24 Dec 2026 (HCLTECH highlighted)", fontsize=7.5, color="#64748B")

    fig.tight_layout(rect=[0, 0.03, 1, 1])
    out = REPORT_DIR / "03_peer_comps_pe.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.load_workbook(MODEL_PATH, data_only=True)
    outputs = [
        chart_revenue_and_margins(wb),
        chart_dcf_scenarios(wb),
        chart_peer_comps(wb),
    ]
    for path in outputs:
        print(f"Generated: {path}")


if __name__ == "__main__":
    main()

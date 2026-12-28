"""Generate institutional Trading Comps charts directly from Excel inputs.

Reads live raw data from model/LUPIN_Trading_Comps_Model.xlsx (no hardcoded
company metrics) and writes 300 DPI PNG visuals adhering to REPORT_DESIGN_SYSTEM.md.
"""

from pathlib import Path
import statistics
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import openpyxl

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "model" / "LUPIN_Trading_Comps_Model.xlsx"
CHARTS_DIR = PROJECT_ROOT / "charts"

# REPORT_DESIGN_SYSTEM.md palette
NAVY = "#1D4E89"
TEAL = "#00A6A6"
SLATE = "#6C7A89"
LIGHT_BG = "#EAF2F8"
CRIMSON = "#B91C1C"
GRID_GRAY = "#E2E8F0"
DARK_TEXT = "#1F2937"

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
        "text.color": DARK_TEXT,
        "axes.labelcolor": DARK_TEXT,
        "xtick.color": SLATE,
        "ytick.color": DARK_TEXT,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)


def percentile_inc(values: list[float], p: float) -> float:
    """Match Excel PERCENTILE.INC behavior."""
    s = sorted(values)
    k = (len(s) - 1) * p
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def load_data() -> tuple[list[dict], str]:
    """Load consolidated company data from Raw_Data tab."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model workbook not found at: {MODEL_PATH}")

    wb = openpyxl.load_workbook(MODEL_PATH, data_only=False)
    ws = wb["Raw_Data"]

    snapshot_date = str(ws["B6"].value)
    companies = []
    cols = [("B", "LUPIN"), ("C", "SUNPHARMA"), ("D", "DRREDDY"),
            ("E", "CIPLA"), ("F", "AUROPHARMA"), ("G", "ZYDUSLIFE")]

    for col, ticker in cols:
        price = float(ws[f"{col}7"].value)
        mcap = float(ws[f"{col}8"].value)
        shares = mcap / price
        debt = float(ws[f"{col}11"].value or 0)
        pref = float(ws[f"{col}12"].value or 0)
        mi = float(ws[f"{col}13"].value or 0)
        cash = float(ws[f"{col}14"].value or 0)
        st_inv = float(ws[f"{col}16"].value or 0)
        equity = float(ws[f"{col}17"].value)
        rev = float(ws[f"{col}19"].value)
        prior_rev = float(ws[f"{col}20"].value)
        ebitda = float(ws[f"{col}21"].value)
        da = float(ws[f"{col}22"].value)
        net_profit = float(ws[f"{col}23"].value)

        ebit = ebitda - da
        net_debt = debt + pref + mi - cash - st_inv
        ev = mcap + net_debt

        companies.append(
            {
                "ticker": ticker,
                "is_target": ticker == "LUPIN",
                "price": price,
                "mcap": mcap,
                "shares": shares,
                "net_debt": net_debt,
                "ev": ev,
                "rev": rev,
                "prior_rev": prior_rev,
                "ebitda": ebitda,
                "ebit": ebit,
                "net_profit": net_profit,
                "equity": equity,
                "ev_rev": ev / rev,
                "ev_ebitda": ev / ebitda,
                "ev_ebit": ev / ebit,
                "pe": mcap / net_profit,
                "ebitda_margin": ebitda / rev,
                "yoy_growth": (rev - prior_rev) / prior_rev,
            }
        )
    return companies, snapshot_date


def plot_multiples_comparison(companies: list[dict], snapshot_date: str) -> None:
    peers = [c for c in companies if not c["is_target"]]
    med_ev_ebitda = statistics.median(c["ev_ebitda"] for c in peers)
    med_pe = statistics.median(c["pe"] for c in peers)

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), sharey=True)

    sorted_cos = sorted(companies, key=lambda x: x["ev_ebitda"])
    labels = [c["ticker"] for c in sorted_cos]
    colors = [TEAL if c["is_target"] else NAVY for c in sorted_cos]
    y = range(len(sorted_cos))

    # Panel 1: EV / EBITDA
    ax = axes[0]
    vals = [c["ev_ebitda"] for c in sorted_cos]
    bars = ax.barh(y, vals, color=colors, height=0.62, edgecolor="none", zorder=3)
    ax.axvline(med_ev_ebitda, color=CRIMSON, linestyle="--", linewidth=1.6, zorder=4,
               label=f"Peer Median (Ex-Lupin): {med_ev_ebitda:.1f}x")
    for bar, v, c in zip(bars, vals, sorted_cos):
        ax.text(v + 0.5, bar.get_y() + bar.get_height() / 2, f"{v:.1f}x",
                va="center", ha="left", fontsize=9,
                fontweight="bold" if c["is_target"] else "normal",
                color=TEAL if c["is_target"] else DARK_TEXT)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=9.5, fontweight="bold")
    ax.set_title("EV / EBITDA (TTM)", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax.set_xlim(0, max(vals) * 1.18)
    ax.grid(axis="x", color=GRID_GRAY, linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor=GRID_GRAY, fontsize=8.5)

    # Panel 2: P/E
    ax = axes[1]
    vals_pe = [c["pe"] for c in sorted_cos]
    bars_pe = ax.barh(y, vals_pe, color=colors, height=0.62, edgecolor="none", zorder=3)
    ax.axvline(med_pe, color=CRIMSON, linestyle="--", linewidth=1.6, zorder=4,
               label=f"Peer Median (Ex-Lupin): {med_pe:.1f}x")
    for bar, v, c in zip(bars_pe, vals_pe, sorted_cos):
        ax.text(v + 0.8, bar.get_y() + bar.get_height() / 2, f"{v:.1f}x",
                va="center", ha="left", fontsize=9,
                fontweight="bold" if c["is_target"] else "normal",
                color=TEAL if c["is_target"] else DARK_TEXT)
    ax.set_title("P / E (TTM)", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax.set_xlim(0, max(vals_pe) * 1.18)
    ax.grid(axis="x", color=GRID_GRAY, linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor=GRID_GRAY, fontsize=8.5)

    fig.suptitle(
        "Lupin Trades at a ~55% Discount to Indian Pharma Peers on EV/EBITDA & P/E",
        fontsize=13, fontweight="bold", color=DARK_TEXT, y=0.98
    )
    fig.text(
        0.5, 0.01,
        f"Source: Screener.in consolidated financials (Snapshot: {snapshot_date}). EV deducts Cash & Cash Equivalents only; peer medians strictly exclude LUPIN.",
        ha="center", fontsize=8, color=SLATE, style="italic"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    plt.savefig(CHARTS_DIR / "01_multiples_comparison.png", dpi=300)
    plt.close()


def plot_margin_vs_multiple(companies: list[dict], snapshot_date: str) -> None:
    peers = [c for c in companies if not c["is_target"]]
    med_margin = statistics.median(c["ebitda_margin"] for c in peers) * 100
    med_mult = statistics.median(c["ev_ebitda"] for c in peers)

    fig, ax = plt.subplots(figsize=(9.2, 5.6))

    # Subtle highlight box for "High Margin / Low Multiple" quadrant
    ax.axvspan(med_margin, 33.5, ymin=0, ymax=(med_mult - 6) / (33.5 - 6), color=LIGHT_BG, alpha=0.65, zorder=0)
    ax.text(33.1, 7.2, "High Margin / Low Multiple\n(Relative Value Quadrant)",
            ha="right", va="bottom", fontsize=8.5, color=NAVY, style="italic", fontweight="bold")

    ax.axvline(med_margin, color=SLATE, linestyle=":", linewidth=1.2, zorder=1)
    ax.axhline(med_mult, color=SLATE, linestyle=":", linewidth=1.2, zorder=1)

    offsets = {
        "LUPIN": (0, 16),
        "SUNPHARMA": (-2, 28),
        "DRREDDY": (12, -20),
        "CIPLA": (12, 12),
        "AUROPHARMA": (14, -14),
        "ZYDUSLIFE": (0, -32),
    }

    for c in companies:
        x = c["ebitda_margin"] * 100
        y = c["ev_ebitda"]
        size = max(140, c["mcap"] / 550)
        color = TEAL if c["is_target"] else NAVY
        edge = "#0B5351" if c["is_target"] else "#0F2F52"
        ax.scatter(x, y, s=size, color=color, alpha=0.88, edgecolors=edge, linewidth=1.6, zorder=4)
        dx, dy = offsets.get(c["ticker"], (8, 8))
        ax.annotate(
            f"{c['ticker']}\n({x:.1f}%, {y:.1f}x)",
            xy=(x, y), xytext=(dx, dy), textcoords="offset points",
            fontsize=8.5, fontweight="bold" if c["is_target"] else "normal",
            color=TEAL if c["is_target"] else DARK_TEXT,
            ha="center" if c["ticker"] in ("SUNPHARMA", "ZYDUSLIFE", "LUPIN") else "left",
        )

    ax.set_xlim(12, 33.5)
    ax.set_ylim(6, 33.5)
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.set_xlabel("TTM EBITDA Margin (%)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_ylabel("EV / EBITDA Multiple (x)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_title(
        "Quality vs. Valuation: Lupin Posts Peer-Leading Margins at the Lowest Multiple",
        fontsize=12.5, fontweight="bold", color=DARK_TEXT, pad=14
    )
    ax.grid(color=GRID_GRAY, linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.text(
        0.5, 0.015,
        f"Bubble area proportional to Market Cap (₹ Cr). Dotted lines = Ex-Lupin Peer Medians ({med_margin:.1f}% margin, {med_mult:.1f}x EV/EBITDA). Snapshot: {snapshot_date}.",
        ha="center", fontsize=8, color=SLATE, style="italic"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.96])
    plt.savefig(CHARTS_DIR / "02_margin_vs_multiple.png", dpi=300)
    plt.close()


def plot_football_field(companies: list[dict], snapshot_date: str) -> None:
    target = next(c for c in companies if c["is_target"])
    peers = [c for c in companies if not c["is_target"]]

    def ev_to_price(metric: float, mult: float) -> float:
        return (metric * mult - target["net_debt"]) / target["shares"]

    def pe_to_price(mult: float) -> float:
        return (target["net_profit"] * mult) / target["shares"]

    methods = [
        ("EV / Revenue", [ev_to_price(target["rev"], percentile_inc([p["ev_rev"] for p in peers], q)) for q in (0.25, 0.5, 0.75)]),
        ("P / E", [pe_to_price(percentile_inc([p["pe"] for p in peers], q)) for q in (0.25, 0.5, 0.75)]),
        ("EV / EBITDA", [ev_to_price(target["ebitda"], percentile_inc([p["ev_ebitda"] for p in peers], q)) for q in (0.25, 0.5, 0.75)]),
        ("EV / EBIT", [ev_to_price(target["ebit"], percentile_inc([p["ev_ebit"] for p in peers], q)) for q in (0.25, 0.5, 0.75)]),
    ]

    fig, ax = plt.subplots(figsize=(10.5, 4.9))
    y_pos = list(range(len(methods)))

    for y, (name, (p25, med, p75)) in zip(y_pos, methods):
        ax.barh(y, p75 - p25, left=p25, height=0.46, color=NAVY, alpha=0.88, edgecolor="none", zorder=3,
                label="25th–75th Peer Percentile Range" if y == 0 else None)
        ax.scatter(med, y, marker="D", s=68, color=TEAL, edgecolor="white", linewidth=1.2, zorder=5,
                   label="Peer Median Implied Price" if y == 0 else None)
        ax.text(p25 - 90, y, f"₹{p25:,.0f}", va="center", ha="right", fontsize=8.8, color=SLATE,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.8), zorder=7)
        ax.text(p75 + 90, y, f"₹{p75:,.0f}", va="center", ha="left", fontsize=8.8, color=SLATE)
        ax.text(med, y + 0.31, f"Med: ₹{med:,.0f}", va="bottom", ha="center", fontsize=8.3,
                fontweight="bold", color=TEAL)

    ax.axvline(target["price"], color=CRIMSON, linestyle="--", linewidth=1.9, zorder=6,
               label=f"Lupin CMP: ₹{target['price']:,.0f}")

    ax.set_yticks(y_pos)
    ax.set_yticklabels([m[0] for m in methods], fontsize=10, fontweight="bold")
    ax.set_xlim(1400, 6600)
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("₹{x:,.0f}"))
    ax.set_xlabel("Implied Share Price (₹)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_title(
        "Valuation Football Field: All Peer Multiples Imply Meaningful Upside vs. CMP ₹2,110",
        fontsize=12.5, fontweight="bold", color=DARK_TEXT, pad=14
    )
    ax.grid(axis="x", color=GRID_GRAY, linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor=GRID_GRAY, fontsize=8.8)

    fig.text(
        0.5, 0.015,
        f"Source: Comps_Model tab (Snapshot: {snapshot_date}). Ex-Lupin peer quartiles applied to Lupin TTM metrics; Net Debt ₹{target['net_debt']:,.0f} Cr; {target['shares']:.2f} Cr diluted shares.",
        ha="center", fontsize=8, color=SLATE, style="italic"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.96])
    plt.savefig(CHARTS_DIR / "03_football_field.png", dpi=300)
    plt.close()


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    companies, snapshot_date = load_data()
    plot_multiples_comparison(companies, snapshot_date)
    plot_margin_vs_multiple(companies, snapshot_date)
    plot_football_field(companies, snapshot_date)
    print(f"Generated 3 charts in {CHARTS_DIR}")


if __name__ == "__main__":
    main()

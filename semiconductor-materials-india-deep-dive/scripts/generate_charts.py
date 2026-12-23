"""Generate publication-ready charts from India semiconductor materials Excel workbook.

Reads directly from data/india_semicon_materials.xlsx so updating Excel and
re-running this script refreshes every chart automatically.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import pandas as pd

# Project root = parent folder of scripts/ (no hardcoded local paths!)
ROOT_DIR = Path(__file__).resolve().parent.parent
EXCEL_PATH = ROOT_DIR / "data" / "india_semicon_materials.xlsx"
CHARTS_DIR = ROOT_DIR / "charts"

# Clean, portfolio-friendly visual defaults
NAVY = "#1D4E89"
TEAL = "#00A6A6"
SLATE = "#6C7A89"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 150,
    }
)


def load_workbook_sheets(path: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load the three quantitative sheets we chart from Excel."""
    if not path.exists():
        raise FileNotFoundError(f"Excel workbook not found at: {path}")

    value_chain = pd.read_excel(path, sheet_name="Value_Chain")
    ism_projects = pd.read_excel(path, sheet_name="India_Projects_ISM")
    market_sizing = pd.read_excel(path, sheet_name="Market_Sizing")
    return value_chain, ism_projects, market_sizing


def build_chart_1_ism_capex(df: pd.DataFrame) -> Path:
    """Horizontal bar chart of ISM capex ($ Bn) colored by project type."""
    plot_df = df.dropna(subset=["Company_JV", "Capex_USD_Bn"]).copy()
    plot_df["Capex_USD_Bn"] = pd.to_numeric(plot_df["Capex_USD_Bn"], errors="coerce")
    plot_df = plot_df.dropna(subset=["Capex_USD_Bn"]).sort_values("Capex_USD_Bn", ascending=True)

    colors = [NAVY if "Fab" in str(t) else TEAL for t in plot_df["Type (Fab/OSAT)"]]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    bars = ax.barh(plot_df["Company_JV"], plot_df["Capex_USD_Bn"], color=colors, height=0.68)

    for bar in bars:
        width = bar.get_width()
        ax.text(
            width + 0.15,
            bar.get_y() + bar.get_height() / 2,
            f"${width:.2f}B",
            va="center",
            fontsize=8.5,
            color="#222222",
        )

    ax.set_title(
        "India Semiconductor Mission (ISM): Approved Capex by Project",
        fontsize=12.5,
        fontweight="bold",
        loc="left",
        pad=14,
    )
    ax.set_xlabel("Estimated Capex (USD Billion, @ ₹84/USD)")
    ax.set_xlim(0, plot_df["Capex_USD_Bn"].max() * 1.18)

    legend_items = [
        Patch(facecolor=NAVY, label="Front-End Fab / Compound Fab"),
        Patch(facecolor=TEAL, label="Back-End OSAT / ATMP / Packaging"),
    ]
    ax.legend(handles=legend_items, loc="lower right", frameon=False, fontsize=8.5)

    fig.text(
        0.01,
        0.01,
        "Source: ISM / PIB / industry disclosures compiled in india_semicon_materials.xlsx (rounded estimates).",
        fontsize=7,
        color="#666666",
    )

    out_path = CHARTS_DIR / "01_ism_capex_by_project.png"
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def build_chart_2_difficulty(df: pd.DataFrame) -> Path:
    """Horizontal bar chart ranking material categories by Qualification Difficulty (1-5)."""
    col = "Qualification_Difficulty (1-5)"
    plot_df = df.dropna(subset=["Material_Category", col]).copy()
    plot_df[col] = pd.to_numeric(plot_df[col], errors="coerce")
    # Sort descending so the easiest entry wedges (lowest difficulty) sit at the TOP
    plot_df = plot_df.dropna(subset=[col]).sort_values(col, ascending=False)

    colors = [NAVY if "Front-End" in str(s) else TEAL for s in plot_df["Stage"]]

    fig, ax = plt.subplots(figsize=(9, 4.8))
    bars = ax.barh(plot_df["Material_Category"], plot_df[col], color=colors, height=0.62)

    for bar in bars:
        width = bar.get_width()
        ax.text(
            width + 0.08,
            bar.get_y() + bar.get_height() / 2,
            f"{width:.0f}/5",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#222222",
        )

    ax.set_title(
        "Semiconductor Materials: Qualification Difficulty (1–5) — India's Entry Wedge",
        fontsize=12,
        fontweight="bold",
        loc="left",
        pad=14,
    )
    ax.set_xlabel("Qualification Difficulty (1 = Easy, 5 = Hardest to Substitute)")
    ax.set_xlim(0, 5.8)
    ax.set_xticks([0, 1, 2, 3, 4, 5])

    legend_items = [
        Patch(facecolor=NAVY, label="Front-End (Fab)"),
        Patch(facecolor=TEAL, label="Back-End (OSAT / Packaging)"),
    ]
    ax.legend(handles=legend_items, loc="upper right", frameon=False, fontsize=8.5)

    fig.text(
        0.01,
        0.01,
        "Source: Author value-chain synthesis (Value_Chain tab in india_semicon_materials.xlsx). Lower score = faster Day-1 localization.",
        fontsize=7,
        color="#666666",
    )

    out_path = CHARTS_DIR / "02_difficulty_vs_entry_wedge.png"
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def build_chart_3_market_sizing(df: pd.DataFrame) -> Path:
    """Grouped bar chart comparing 2025 vs 2030 India market sizing (USD Mn) with CAGR labels."""
    plot_df = df.dropna(
        subset=["Segment", "India_2025_Est_USD_Mn", "India_2030_Est_USD_Mn"]
    ).copy()
    plot_df["India_2025_Est_USD_Mn"] = pd.to_numeric(plot_df["India_2025_Est_USD_Mn"], errors="coerce")
    plot_df["India_2030_Est_USD_Mn"] = pd.to_numeric(plot_df["India_2030_Est_USD_Mn"], errors="coerce")
    plot_df = plot_df.dropna(subset=["India_2025_Est_USD_Mn", "India_2030_Est_USD_Mn"]).reset_index(drop=True)

    # Calculate CAGR directly from the numeric columns (works even if Excel cached formula is blank)
    plot_df["cagr_pct"] = ((plot_df["India_2030_Est_USD_Mn"] / plot_df["India_2025_Est_USD_Mn"]) ** (1 / 5) - 1) * 100

    x = list(range(len(plot_df)))
    bar_width = 0.36

    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars_2025 = ax.bar(
        [i - bar_width / 2 for i in x],
        plot_df["India_2025_Est_USD_Mn"],
        width=bar_width,
        color=SLATE,
        label="2025 Est. (USD Mn)",
    )
    bars_2030 = ax.bar(
        [i + bar_width / 2 for i in x],
        plot_df["India_2030_Est_USD_Mn"],
        width=bar_width,
        color=TEAL,
        label="2030 Est. (USD Mn)",
    )

    for b in list(bars_2025) + list(bars_2030):
        h = b.get_height()
        ax.text(
            b.get_x() + b.get_width() / 2,
            h + 120,
            f"${h:,.0f}M",
            ha="center",
            va="bottom",
            fontsize=8,
            color="#222222",
        )

    # CAGR callout badge above each pair
    for i, row in plot_df.iterrows():
        top_y = max(row["India_2025_Est_USD_Mn"], row["India_2030_Est_USD_Mn"])
        ax.text(
            i,
            top_y + 620,
            f"{row['cagr_pct']:.1f}% CAGR",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color=NAVY,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#EAF2F8", edgecolor=NAVY, linewidth=0.8),
        )

    short_labels = [
        str(s).replace(" (Total)", "").replace("Semiconductor-Grade ", "Semicon-Grade\n").replace(" Materials (OSAT)", "\nMaterials (OSAT)")
        for s in plot_df["Segment"]
    ]
    ax.set_xticks(x)
    ax.set_xticklabels(short_labels, fontsize=9)
    ax.set_ylabel("Market Size (USD Million)")
    ax.set_ylim(0, plot_df["India_2030_Est_USD_Mn"].max() * 1.24)
    ax.set_title(
        "India Semiconductor Materials & Chemicals: 2025 vs 2030 Market Opportunity",
        fontsize=12,
        fontweight="bold",
        loc="left",
        pad=14,
    )
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)

    fig.text(
        0.01,
        0.01,
        "Source: IMARC / PS Market Research / Economic Times industry benchmarks compiled in Market_Sizing tab. 2025 sub-segments back-cast.",
        fontsize=7,
        color="#666666",
    )

    out_path = CHARTS_DIR / "03_market_sizing_2025_2030.png"
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    value_chain, ism_projects, market_sizing = load_workbook_sheets(EXCEL_PATH)

    c1 = build_chart_1_ism_capex(ism_projects)
    print(f"Saved Chart 1: {c1}")

    c2 = build_chart_2_difficulty(value_chain)
    print(f"Saved Chart 2: {c2}")

    c3 = build_chart_3_market_sizing(market_sizing)
    print(f"Saved Chart 3: {c3}")


if __name__ == "__main__":
    main()

"""
src/charts.py
-------------
Generates 3 REPORT_DESIGN_SYSTEM.md-compliant charts for the
ICICI Bank Earnings Call Analyser (Q3 FY26 -> Q1 FY27):

  charts/01_finbert_sentiment_trend.png
  charts/02_hedging_and_neg_share.png
  charts/03_topic_focus_heatmap.png
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

# Unified Academic Projects Palette (matches REPORT_DESIGN_SYSTEM.md)
NAVY = "#1D4E89"       # Primary / Prepared Remarks
TEAL = "#00A6A6"       # Secondary / Analyst Q&A
SLATE = "#6C7A89"      # Baseline / Neutral
ICE_BLUE = "#EAF2F8"   # Soft tint fill
INK = "#222222"        # Labels & body ink
MUTED = "#666666"      # Footnotes & subtitles
RISK_RED = "#B91C1C"   # Risk / Negative share

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 200,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
})

QUARTER_LABELS = {
    "ICICIBANK_FY26_Q3": "Q3 FY26\n(Jan 2026)",
    "ICICIBANK_FY26_Q4": "Q4 FY26\n(Apr 2026)",
    "ICICIBANK_FY27_Q1": "Q1 FY27\n(Jul 2026)",
}
QUARTER_ORDER = ["ICICIBANK_FY26_Q3", "ICICIBANK_FY26_Q4", "ICICIBANK_FY27_Q1"]
SHORT_LABELS = ["Q3 FY26", "Q4 FY26", "Q1 FY27"]


def _add_source(fig, text: str) -> None:
    fig.text(0.015, 0.012, text, fontsize=6.8, color=MUTED, style="italic")


def plot_sentiment_trend(summary_df: pd.DataFrame, out_path: Path) -> None:
    """Chart 1: FinBERT Polarity across Prepared Remarks vs. Q&A."""
    prep = summary_df[summary_df["section"] == "Prepared"].set_index("quarter").loc[QUARTER_ORDER]
    qa = summary_df[summary_df["section"] == "Q&A"].set_index("quarter").loc[QUARTER_ORDER]

    x = np.arange(len(QUARTER_ORDER))
    width = 0.34

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    b1 = ax.bar(x - width / 2, prep["fb_polarity_mean"], width, color=NAVY, label="Prepared Remarks")
    b2 = ax.bar(x + width / 2, qa["fb_polarity_mean"], width, color=TEAL, label="Analyst Q&A")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 0.006,
                f"+{h:.3f}" if h >= 0 else f"{h:.3f}",
                ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=INK,
            )

    ax.set_title(
        "Management Tone Nearly Tripled in Prepared Remarks Since Q3 FY26",
        loc="left", fontsize=11.5, fontweight="bold", color=NAVY, pad=16,
    )
    ax.text(
        0.0, 1.02,
        "Mean sentence-level FinBERT polarity: P(positive) − P(negative), range −1 to +1",
        transform=ax.transAxes, fontsize=8, color=MUTED,
    )
    ax.set_xticks(x)
    ax.set_xticklabels([QUARTER_LABELS[q] for q in QUARTER_ORDER], fontsize=8.5)
    ax.set_ylabel("Mean FinBERT Polarity", fontsize=8.8)
    ax.set_ylim(0, 0.245)
    ax.axhline(0, color=MUTED, linewidth=0.7)
    ax.grid(axis="y", linestyle="--", linewidth=0.5, alpha=0.45, color=SLATE)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8.2, loc="upper left", ncol=2)

    fig.tight_layout(rect=[0, 0.04, 1, 1])
    _add_source(fig, "Source: ICICI Bank Ltd official BSE/NSE earnings call transcripts (1,021 sentences); ProsusAI/finbert (MPS).")
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_hedging_and_neg_share(summary_df: pd.DataFrame, out_path: Path) -> None:
    """Chart 2: Two-panel view — Negative Sentence Share vs. Hedging Rate."""
    prep = summary_df[summary_df["section"] == "Prepared"].set_index("quarter").loc[QUARTER_ORDER]
    qa = summary_df[summary_df["section"] == "Q&A"].set_index("quarter").loc[QUARTER_ORDER]

    x = np.arange(len(QUARTER_ORDER))
    width = 0.34

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.2, 4.0))

    # Left panel: FinBERT negative sentence share (%)
    b1 = ax1.bar(x - width / 2, prep["fb_neg_share_pct"], width, color=NAVY, label="Prepared")
    b2 = ax1.bar(x + width / 2, qa["fb_neg_share_pct"], width, color=RISK_RED, label="Q&A")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax1.text(
                bar.get_x() + bar.get_width() / 2, h + 0.7, f"{h:.1f}%",
                ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=INK,
            )
    ax1.set_title("Negative Sentences Fell >50% in Q&A", loc="left", fontsize=9.8, fontweight="bold", color=NAVY, pad=10)
    ax1.set_ylabel("FinBERT Negative Share (%)", fontsize=8.3)
    ax1.set_xticks(x)
    ax1.set_xticklabels(SHORT_LABELS, fontsize=8.2)
    ax1.set_ylim(0, 38)
    ax1.grid(axis="y", linestyle="--", linewidth=0.5, alpha=0.45, color=SLATE)
    ax1.set_axisbelow(True)
    ax1.legend(frameon=False, fontsize=7.8, loc="upper right", ncol=2)

    # Right panel: LM hedging / uncertainty rate (%)
    b3 = ax2.bar(x - width / 2, prep["lm_unc_pct"], width, color=NAVY, label="Prepared")
    b4 = ax2.bar(x + width / 2, qa["lm_unc_pct"], width, color=TEAL, label="Q&A")
    for bars in (b3, b4):
        for bar in bars:
            h = bar.get_height()
            ax2.text(
                bar.get_x() + bar.get_width() / 2, h + 0.025, f"{h:.2f}%",
                ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=INK,
            )
    ax2.set_title("Hedging Spiked 3×–15× Higher in Q&A", loc="left", fontsize=9.8, fontweight="bold", color=NAVY, pad=10)
    ax2.set_ylabel("LM Uncertainty Words (% of total)", fontsize=8.3)
    ax2.set_xticks(x)
    ax2.set_xticklabels(SHORT_LABELS, fontsize=8.2)
    ax2.set_ylim(0, 1.08)
    ax2.grid(axis="y", linestyle="--", linewidth=0.5, alpha=0.45, color=SLATE)
    ax2.set_axisbelow(True)
    ax2.legend(frameon=False, fontsize=7.8, loc="upper left", ncol=2)

    fig.suptitle(
        "Risk Language Cooled Across Quarters — Yet Off-Script Hedging Remained Elevated in Q&A",
        x=0.02, y=1.01, ha="left", fontsize=11.0, fontweight="bold", color=INK,
    )
    fig.tight_layout(rect=[0, 0.05, 1, 0.96])
    _add_source(fig, "Source: ICICI Bank Ltd transcripts; ProsusAI/finbert negative share (left) & Loughran–McDonald uncertainty lexicon (right).")
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_topic_heatmap(topics_df: pd.DataFrame, out_path: Path) -> None:
    """Chart 3: Theme Mentions per 1,000 Words (Prepared vs. Q&A across 3 quarters)."""
    theme_order = [
        "Loan Growth & Credit",
        "Asset Quality & Credit Cost",
        "Deposits & Liquidity",
        "NIM & Margins",
        "OpEx, Digital & Capital",
    ]
    col_order = [
        ("ICICIBANK_FY26_Q3", "Prepared"),
        ("ICICIBANK_FY26_Q4", "Prepared"),
        ("ICICIBANK_FY27_Q1", "Prepared"),
        ("ICICIBANK_FY26_Q3", "Q&A"),
        ("ICICIBANK_FY26_Q4", "Q&A"),
        ("ICICIBANK_FY27_Q1", "Q&A"),
    ]
    col_labels = [
        "Q3 FY26\nPrepared", "Q4 FY26\nPrepared", "Q1 FY27\nPrepared",
        "Q3 FY26\nQ&A", "Q4 FY26\nQ&A", "Q1 FY27\nQ&A",
    ]

    pivot = topics_df.pivot_table(
        index="theme", columns=["quarter", "section"], values="mentions_per_1k"
    ).loc[theme_order, col_order]
    data = pivot.to_numpy()

    cmap = LinearSegmentedColormap.from_list("ice_navy", ["#F4F7FA", ICE_BLUE, TEAL, NAVY])

    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    im = ax.imshow(data, cmap=cmap, aspect="auto", vmin=0, vmax=17)

    # Divider line between Prepared Remarks and Q&A
    ax.axvline(2.5, color=INK, linewidth=1.6, linestyle="-")

    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            val = data[i, j]
            txt_color = "#FFFFFF" if val >= 9.5 else INK
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=8.3, fontweight="bold", color=txt_color)

    ax.set_xticks(np.arange(len(col_labels)))
    ax.set_xticklabels(col_labels, fontsize=8.0)
    ax.set_yticks(np.arange(len(theme_order)))
    ax.set_yticklabels(theme_order, fontsize=8.5, fontweight="bold")

    ax.set_title(
        "Analysts Pressed NIM 1.1×–3.5× Harder Than Management; Q4 Saw 4.2× Asset-Quality Spike",
        loc="left", fontsize=10.2, fontweight="bold", color=NAVY, pad=16,
    )
    ax.text(
        0.0, 1.02,
        "Keyword mentions per 1,000 words — normalized across section lengths",
        transform=ax.transAxes, fontsize=7.8, color=MUTED,
    )
    cbar = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.025)
    cbar.set_label("Mentions / 1,000 words", fontsize=7.5, color=MUTED)
    cbar.ax.tick_params(labelsize=7.2, colors=MUTED)

    fig.tight_layout(rect=[0, 0.05, 1, 1])
    _add_source(fig, "Source: ICICI Bank Ltd official transcripts (Q3 FY26–Q1 FY27); regex-based banking KPI dictionary (src/topics.py).")
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    proc = base / "data" / "processed"
    charts_dir = base / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    summary_path = proc / "sentiment_summary.csv"
    topics_path = proc / "topic_mentions.csv"
    if not summary_path.exists():
        raise FileNotFoundError(f"Missing {summary_path}; run src/sentiment.py first.")
    if not topics_path.exists():
        raise FileNotFoundError(f"Missing {topics_path}; run src/topics.py first.")

    summary_df = pd.read_csv(summary_path)
    topics_df = pd.read_csv(topics_path)

    plot_sentiment_trend(summary_df, charts_dir / "01_finbert_sentiment_trend.png")
    plot_hedging_and_neg_share(summary_df, charts_dir / "02_hedging_and_neg_share.png")
    plot_topic_heatmap(topics_df, charts_dir / "03_topic_focus_heatmap.png")
    print("Generated 3 REPORT_DESIGN_SYSTEM.md charts in charts/")

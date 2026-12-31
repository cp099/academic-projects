"""Generate REPORT_DESIGN_SYSTEM.md-compliant charts for the Portfolio Rebalancer."""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from src.backtester import compare_policies, load_price_panel
from src.drift import calculate_drift, load_portfolio
from src.rebalancer import generate_rebalance_orders

# Unified palette from REPORT_DESIGN_SYSTEM.md
NAVY = "#1D4E89"
TEAL = "#00A6A6"
SLATE = "#6C7A89"
TINT = "#EAF2F8"
RED = "#B91C1C"

plt.rcParams.update({
    "font.family": "Helvetica Neue",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "grid.color": "#E2E8F0",
    "grid.linewidth": 0.6,
})


def _aggregate_buckets(df: pd.DataFrame) -> pd.DataFrame:
    """Group individual stocks into 'Direct Equities (8)' for cleaner visual storytelling."""
    temp = df.copy()
    temp["bucket"] = np.where(
        temp["asset_class"] == "Direct Equity",
        "Direct Equities (8)",
        temp["symbol"],
    )
    grouped = (
        temp.groupby("bucket", as_index=False)[["market_value", "current_weight", "target_weight", "drift_inr"]]
        .sum()
    )
    order = ["HDFC_DIV_EQ_FOF", "Direct Equities (8)", "LTGILTBEES", "GOLDBEES", "CASH"]
    labels = {
        "HDFC_DIV_EQ_FOF": "HDFC Equity\nFOF MF",
        "Direct Equities (8)": "Direct Equities\n(8 Stocks)",
        "LTGILTBEES": "LTGILTBEES\n(G-Sec Debt)",
        "GOLDBEES": "GOLDBEES\n(Gold ETF)",
        "CASH": "CASH\n(Liquid Buffer)",
    }
    grouped["sort_key"] = grouped["bucket"].map({k: i for i, k in enumerate(order)})
    grouped = grouped.sort_values("sort_key").reset_index(drop=True)
    grouped["label"] = grouped["bucket"].map(labels)
    return grouped


def plot_current_vs_target(drift_df: pd.DataFrame, out_path: Path) -> None:
    """Chart 1: Current vs. Target Allocation with Drift callouts."""
    g = _aggregate_buckets(drift_df)
    x = np.arange(len(g))
    width = 0.36

    fig, ax = plt.subplots(figsize=(9.5, 5.0), dpi=200)
    bars_curr = ax.bar(x - width / 2, g["current_weight"] * 100, width, label="Current Weight", color=NAVY, zorder=3)
    bars_targ = ax.bar(x + width / 2, g["target_weight"] * 100, width, label="Target Weight", color=TEAL, zorder=3)

    ax.grid(axis="y", zorder=0)
    ax.set_xticks(x)
    ax.set_xticklabels(g["label"], fontsize=9.5, color="#1E293B")
    ax.set_ylabel("Allocation (%)", fontsize=10, color="#1E293B", fontweight="bold")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
    ax.set_ylim(0, 92)

    for b in bars_curr:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.2, f"{h:.1f}%", ha="center", va="bottom", fontsize=8.5, color=NAVY, fontweight="bold")
    for b in bars_targ:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.2, f"{h:.1f}%", ha="center", va="bottom", fontsize=8.5, color=TEAL, fontweight="bold")

    ax.set_title(
        "Current Portfolio Is 77% in One Equity MF With 0% Debt or Gold",
        loc="left", fontsize=12.5, fontweight="bold", color="#0F172A", pad=22,
    )
    ax.text(
        0, 1.02,
        "Representative Indian retail portfolio (Rs 58,211) vs. non-salaried diversified target (45 / 20 / 15 / 10 / 10)",
        transform=ax.transAxes, fontsize=9, color=SLATE,
    )
    ax.legend(frameon=False, loc="upper right", fontsize=9)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_trade_impact(drift_df: pd.DataFrame, orders_df: pd.DataFrame, out_path: Path) -> None:
    """Chart 2: Threshold Rebalance Rupee Trades (SELL vs BUY) & Fees."""
    active = orders_df[orders_df["action"] != "HOLD"].copy()
    active["signed_value"] = np.where(
        active["action"] == "SELL",
        -active["order_value_inr"],
        active["order_value_inr"],
    )
    active = active.sort_values("signed_value")

    fig, ax = plt.subplots(figsize=(9.5, 4.4), dpi=200)
    colors = [RED if v < 0 else TEAL for v in active["signed_value"]]
    bars = ax.barh(active["symbol"], active["signed_value"], color=colors, height=0.52, zorder=3)
    ax.axvline(0, color="#334155", linewidth=0.9, zorder=4)
    ax.grid(axis="x", zorder=0)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"Rs {v:,.0f}"))
    ax.set_xlim(-23500, 12800)

    for bar, (_, row) in zip(bars, active.iterrows()):
        val = row["signed_value"]
        fee = row["est_fee_inr"]
        label = f"{row['action']} Rs {abs(val):,.0f}\n(fee Rs {fee:.2f})"
        if val < 0:
            ax.text(val - 400, bar.get_y() + bar.get_height() / 2, label, ha="right", va="center", fontsize=8.5, color=RED, fontweight="bold")
        else:
            ax.text(val + 400, bar.get_y() + bar.get_height() / 2, label, ha="left", va="center", fontsize=8.5, color=NAVY, fontweight="bold")

    ax.set_title(
        "Just 3 Trades Rebalance 98% of Drift for Rs 33.16 in Total Fees",
        loc="left", fontsize=12.5, fontweight="bold", color="#0F172A", pad=22,
    )
    ax.text(
        0, 1.02,
        "Threshold mode (no new cash): all 8 direct stocks stay inside +/-2% bands, avoiding demat DP charges",
        transform=ax.transAxes, fontsize=9, color=SLATE,
    )
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_policy_comparison(curves: pd.DataFrame, summary: pd.DataFrame, out_path: Path) -> None:
    """Chart 3: Equity Curves & Rebalance Efficiency (2-panel)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.7), dpi=200, gridspec_kw={"width_ratios": [1.55, 1]})

    style_map = {
        "buy_and_hold": ("Buy & Hold (0 rebals)", SLATE, "--", 1.5),
        "annual": ("Annual (4 rebals)", "#5B8DB8", "-", 1.4),
        "quarterly": ("Quarterly (18 rebals)", NAVY, "-", 1.8),
        "threshold_5pct": ("Threshold +/-5% (2 rebals)", TEAL, "-", 2.1),
    }

    for col in ["buy_and_hold", "annual", "quarterly", "threshold_5pct"]:
        label, color, ls, lw = style_map[col]
        ax1.plot(curves.index, curves[col], label=label, color=color, linestyle=ls, linewidth=lw)

    ax1.grid(axis="y", zorder=0)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"Rs {v:,.0f}"))
    ax1.set_title("Portfolio Growth (2022-2026)", loc="left", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax1.legend(frameon=False, fontsize=8, loc="upper left")
    ax1.tick_params(axis="x", labelsize=8)

    # Panel 2: Turnover % vs Sharpe
    p_order = ["buy_and_hold", "annual", "threshold_5pct", "quarterly"]
    s_df = summary.set_index("policy").loc[p_order]
    labels = ["Buy &\nHold", "Annual", "Threshold\n+/-5%", "Quarterly"]
    bar_colors = [SLATE, "#5B8DB8", TEAL, NAVY]

    bars = ax2.bar(labels, s_df["turnover_pct"], color=bar_colors, width=0.58, zorder=3)
    ax2.grid(axis="y", zorder=0)
    ax2.set_ylabel("Cumulative One-Way Turnover (%)", fontsize=9, color="#1E293B", fontweight="bold")
    ax2.set_ylim(0, 34)
    ax2.set_title("Turnover Cost vs. Sharpe", loc="left", fontsize=10.5, fontweight="bold", color="#0F172A")

    for b, (_, row) in zip(bars, s_df.iterrows()):
        ax2.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 0.8,
            f"{row['turnover_pct']:.1f}%\n(Sharpe {row['sharpe']:.2f})",
            ha="center", va="bottom", fontsize=7.8, color="#1E293B", fontweight="bold",
        )

    fig.suptitle(
        "Threshold +/-5% Matches Quarterly Return (11.13% CAGR) With 9x Fewer Trades",
        x=0.02, ha="left", fontsize=12.5, fontweight="bold", color="#0F172A", y=1.01,
    )
    fig.text(
        0.02, 0.94,
        "1,147 trading days (May 2022 - Dec 2026) | NIFTYBEES 65% / LTGILTBEES 15% / GOLDBEES 10% / CASH 10% | 10 bps tx cost",
        fontsize=8.5, color=SLATE,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _simulate_weights_history(
    prices: pd.DataFrame,
    target_weights: dict[str, float],
    threshold: float = 0.05,
) -> tuple[pd.DataFrame, list[pd.Timestamp]]:
    """Track daily equity weight & rebalance dates for Threshold +/-5%."""
    assets = list(target_weights.keys())
    w_target = np.array([target_weights[a] for a in assets], dtype=float)
    returns = prices[assets].pct_change().fillna(0.0).to_numpy()
    dates = prices.index

    holdings = 100.0 * w_target
    w_hist = np.zeros((len(dates), len(assets)))
    w_hist[0] = w_target
    rebal_dates: list[pd.Timestamp] = []

    for i in range(1, len(dates)):
        holdings = holdings * (1.0 + returns[i])
        port_val = holdings.sum()
        curr_w = holdings / port_val
        if np.max(np.abs(curr_w - w_target)) > threshold:
            holdings = port_val * w_target
            curr_w = w_target.copy()
            rebal_dates.append(dates[i])
        w_hist[i] = curr_w

    return pd.DataFrame(w_hist, index=dates, columns=assets), rebal_dates


def plot_backtest_deep_dive(
    panel: pd.DataFrame,
    curves: pd.DataFrame,
    out_path: Path,
) -> None:
    """Chart 4: Underwater Drawdown + Equity Weight Drift & Rebalance Triggers."""
    from src.backtester import TARGET_WEIGHTS

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.6), dpi=200, sharex=True)

    # Panel 1: Underwater Drawdown curves
    dd_bh = (curves["buy_and_hold"] / curves["buy_and_hold"].cummax() - 1.0) * 100
    dd_th = (curves["threshold_5pct"] / curves["threshold_5pct"].cummax() - 1.0) * 100
    dd_qt = (curves["quarterly"] / curves["quarterly"].cummax() - 1.0) * 100

    ax1.fill_between(dd_bh.index, dd_bh, 0, color=SLATE, alpha=0.14, label="Buy & Hold (Max -11.62%)")
    ax1.plot(dd_bh.index, dd_bh, color=SLATE, linestyle="--", linewidth=1.2)
    ax1.plot(dd_qt.index, dd_qt, color=NAVY, linewidth=1.2, alpha=0.85, label="Quarterly (Max -10.09%)")
    ax1.plot(dd_th.index, dd_th, color=TEAL, linewidth=1.6, label="Threshold +/-5% (Max -10.19%)")

    ax1.grid(axis="y", zorder=0)
    ax1.yaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
    ax1.set_ylabel("Drawdown (%)", fontsize=9.5, color="#1E293B", fontweight="bold")
    ax1.set_ylim(-14, 0.8)
    ax1.set_title("Underwater Drawdown: Rebalanced vs. Buy & Hold", loc="left", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax1.legend(frameon=False, loc="lower left", fontsize=8.3, ncol=3)

    # Panel 2: Equity weight drift with exact Threshold +/-5% rebalance markers
    w_hist, rebal_dates = _simulate_weights_history(panel, TARGET_WEIGHTS, threshold=0.05)
    eq_w = w_hist["NIFTYBEES"] * 100

    ax2.axhspan(60, 70, color=TINT, alpha=0.7, label="+/-5% Tolerance Band (60%-70%)")
    ax2.axhline(65, color=NAVY, linestyle=":", linewidth=1.1, label="Target Equity Weight (65%)")
    ax2.axhline(70, color=RED, linestyle="--", linewidth=0.9, alpha=0.75)
    ax2.axhline(60, color=RED, linestyle="--", linewidth=0.9, alpha=0.75)
    ax2.plot(eq_w.index, eq_w, color=TEAL, linewidth=1.6, label="NIFTYBEES Actual Weight")

    for idx, dt in enumerate(rebal_dates):
        ax2.axvline(dt, color=RED, linestyle="-", linewidth=1.1, alpha=0.8,
                    label="Rebalance Trigger (2 total)" if idx == 0 else None)
        ax2.annotate(
            f"Rebal {idx + 1}\n{dt.strftime('%b %Y')}",
            xy=(dt, 69.8),
            xytext=(10, -2),
            textcoords="offset points",
            fontsize=7.8,
            color=RED,
            fontweight="bold",
            va="top",
        )

    ax2.grid(axis="y", zorder=0)
    ax2.yaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
    ax2.set_ylabel("Equity Weight (%)", fontsize=9.5, color="#1E293B", fontweight="bold")
    ax2.set_ylim(56.2, 72.5)
    ax2.set_title("Threshold +/-5% Equity Weight Drift & Exact Rebalance Triggers", loc="left", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax2.legend(frameon=False, loc="lower left", fontsize=8.0, ncol=2)

    fig.suptitle(
        "Backtest Deep-Dive: Cutting Drawdown by 1.4 pp With Only 2 Triggered Rebalances",
        x=0.02, ha="left", fontsize=12.5, fontweight="bold", color="#0F172A", y=1.01,
    )
    fig.text(
        0.02, 0.96,
        "1,147 trading days (May 2022 - Dec 2026) | Red lines mark dates when drift breached the +/-5% band and reset to 65%",
        fontsize=8.5, color=SLATE,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def generate_all_charts() -> None:
    root = Path(__file__).resolve().parent.parent
    charts_dir = root / "charts"
    charts_dir.mkdir(exist_ok=True)

    merged = load_portfolio(root / "data" / "holdings.csv", root / "data" / "targets.csv")
    drift_df = calculate_drift(merged)
    orders_df = generate_rebalance_orders(drift_df, mode="threshold", new_cash_inr=0.0)
    panel = load_price_panel(root / "data" / "prices")
    curves, summary = compare_policies(panel)

    plot_current_vs_target(drift_df, charts_dir / "01_current_vs_target.png")
    plot_trade_impact(drift_df, orders_df, charts_dir / "02_rebalance_trades.png")
    plot_policy_comparison(curves, summary, charts_dir / "03_policy_comparison.png")
    plot_backtest_deep_dive(panel, curves, charts_dir / "04_backtest_deep_dive.png")
    print("Generated 4 charts in", charts_dir)


if __name__ == "__main__":
    generate_all_charts()

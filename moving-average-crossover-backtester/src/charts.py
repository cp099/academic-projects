"""Generate REPORT_DESIGN_SYSTEM.md-compliant charts for the MA Crossover Backtester."""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from data_loader import load_price_data
from strategy import generate_crossover_signals
from backtester import run_backtest
from metrics import compute_metrics

CHARTS_DIR = Path(__file__).resolve().parent.parent / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# REPORT_DESIGN_SYSTEM.md palette
NAVY = "#1D4E89"
TEAL = "#00A6A6"
SLATE = "#6C7A89"
CRIMSON = "#B91C1C"
LIGHT_BG = "#F8FAFC"
GRID_COLOR = "#DCE4EC"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
    "axes.edgecolor": GRID_COLOR,
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": GRID_COLOR,
    "grid.linewidth": 0.6,
    "grid.alpha": 0.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def plot_price_and_signals(bt: pd.DataFrame, ticker: str = "NIFTY") -> Path:
    """Chart 1: Close price, 50/200 SMAs, and Golden/Death Cross markers."""
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=180)

    ax.plot(bt.index, bt["close"], color=SLATE, linewidth=1.0, alpha=0.85, label=f"{ticker} Close")
    ax.plot(bt.index, bt["fast_ma"], color=TEAL, linewidth=1.4, label="50-day SMA (Fast)")
    ax.plot(bt.index, bt["slow_ma"], color=NAVY, linewidth=1.6, label="200-day SMA (Slow)")

    buys = bt[bt["trade"] == 1]
    sells = bt[bt["trade"] == -1]
    ax.scatter(buys.index, buys["close"], marker="^", color=TEAL, s=60, zorder=5,
               edgecolors="white", linewidths=0.5, label=f"BUY / Golden Cross ({len(buys)})")
    ax.scatter(sells.index, sells["close"], marker="v", color=CRIMSON, s=60, zorder=5,
               edgecolors="white", linewidths=0.5, label=f"SELL / Death Cross ({len(sells)})")

    ax.set_title(
        f"{ticker} Daily Close with 50/200-Day SMA Crossovers (2016–2026)",
        fontsize=13, fontweight="bold", color=NAVY, loc="left", pad=12,
    )
    ax.set_ylabel("Index Level (INR)", fontsize=10, color=SLATE)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="white", edgecolor=GRID_COLOR, fontsize=8.5, loc="upper left")

    fig.text(
        0.01, 0.01,
        "Source: Bloomberg Terminal historical export (local snapshot through 2026-12-14). Signals shifted +1 day (no look-ahead bias).",
        fontsize=7.5, color=SLATE,
    )
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    out_path = CHARTS_DIR / "01_price_signals.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_equity_and_drawdown(bt: pd.DataFrame, ticker: str = "NIFTY") -> Path:
    """Chart 2: Growth of ₹1L equity curve (top) & underwater drawdown (bottom)."""
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(11, 6.8), dpi=180, sharex=True,
        gridspec_kw={"height_ratios": [1.8, 1.0]},
    )

    ax1.plot(bt.index, bt["buy_hold_equity"], color=NAVY, linewidth=1.8,
             label=f"Buy & Hold (Final: ₹{bt['buy_hold_equity'].iloc[-1]:,.0f})")
    ax1.plot(bt.index, bt["strategy_equity"], color=TEAL, linewidth=1.8,
             label=f"50/200 SMA, 10 bps cost (Final: ₹{bt['strategy_equity'].iloc[-1]:,.0f})")
    ax1.set_title(
        f"Growth of ₹1,00,000: {ticker} Buy & Hold vs. 50/200 SMA Crossover",
        fontsize=13, fontweight="bold", color=NAVY, loc="left", pad=12,
    )
    ax1.set_ylabel("Portfolio Value (₹)", fontsize=10, color=SLATE)
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("₹{x:,.0f}"))
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=True, facecolor="white", edgecolor=GRID_COLOR, fontsize=9, loc="upper left")

    bh_dd = (bt["buy_hold_equity"] / bt["buy_hold_equity"].cummax() - 1.0) * 100
    st_dd = (bt["strategy_equity"] / bt["strategy_equity"].cummax() - 1.0) * 100
    ax2.fill_between(bt.index, bh_dd, 0, color=NAVY, alpha=0.14)
    ax2.plot(bt.index, bh_dd, color=NAVY, linewidth=1.1, label=f"Buy & Hold Max DD: {bh_dd.min():.1f}%")
    ax2.plot(bt.index, st_dd, color=CRIMSON, linewidth=1.2, linestyle="--",
             label=f"50/200 SMA Max DD: {st_dd.min():.1f}%")
    ax2.set_ylabel("Drawdown (%)", fontsize=10, color=SLATE)
    ax2.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:.0f}%"))
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=True, facecolor="white", edgecolor=GRID_COLOR, fontsize=8.5, loc="lower left")

    fig.text(
        0.01, 0.01,
        "Source: Bloomberg Terminal historical export (2016-01-01 to 2026-12-14). Assumes 0% return on cash & 10 bps cost per side.",
        fontsize=7.5, color=SLATE,
    )
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    out_path = CHARTS_DIR / "02_equity_and_drawdown.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_parameter_heatmap(df: pd.DataFrame, ticker: str = "NIFTY") -> Path:
    """Chart 3: Sharpe Ratio sensitivity across Fast/Slow SMA window pairs."""
    fast_windows = [10, 20, 30, 50]
    slow_windows = [100, 150, 200, 250]
    grid = np.zeros((len(fast_windows), len(slow_windows)))

    for i, fast in enumerate(fast_windows):
        for j, slow in enumerate(slow_windows):
            sig = generate_crossover_signals(df, fast_window=fast, slow_window=slow)
            bt = run_backtest(sig, initial_capital=100_000.0, cost_bps=10.0)
            m = compute_metrics(bt["strategy_equity"], bt["net_return"])
            grid[i, j] = m["Sharpe Ratio"]

    bh_bt = run_backtest(generate_crossover_signals(df, 50, 200), 100_000.0, 10.0)
    bh_sharpe = compute_metrics(bh_bt["buy_hold_equity"], bh_bt["market_return"])["Sharpe Ratio"]

    fig, ax = plt.subplots(figsize=(8.2, 5.0), dpi=180)
    im = ax.imshow(grid, cmap="YlGnBu", aspect="auto")

    ax.set_xticks(range(len(slow_windows)))
    ax.set_xticklabels([f"{w}d" for w in slow_windows], fontsize=10, color=NAVY)
    ax.set_yticks(range(len(fast_windows)))
    ax.set_yticklabels([f"{w}d" for w in fast_windows], fontsize=10, color=NAVY)
    ax.set_xlabel("Slow SMA Window", fontsize=10, color=SLATE, labelpad=8)
    ax.set_ylabel("Fast SMA Window", fontsize=10, color=SLATE, labelpad=8)

    midpoint = (grid.max() + grid.min()) / 2.0
    for i in range(len(fast_windows)):
        for j in range(len(slow_windows)):
            val = grid[i, j]
            txt_color = "white" if val > midpoint else NAVY
            ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                    fontsize=11, fontweight="bold", color=txt_color)

    cbar = fig.colorbar(im, ax=ax, shrink=0.88)
    cbar.set_label("Strategy Sharpe Ratio", fontsize=9, color=SLATE)
    ax.grid(False)
    ax.set_title(
        f"{ticker} SMA Crossover Sensitivity — Sharpe Ratio vs. Buy & Hold ({bh_sharpe:.2f})",
        fontsize=12, fontweight="bold", color=NAVY, loc="left", pad=12,
    )

    fig.text(
        0.01, 0.01,
        "No single SMA pair cherry-picked. All runs include 10 bps cost per side & +1 day signal shift (2016–2026).",
        fontsize=7.5, color=SLATE,
    )
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    out_path = CHARTS_DIR / "03_parameter_heatmap.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def print_multi_ticker_summary() -> None:
    """Print cross-sector robustness check across all 4 Indian tickers."""
    print("\n=== Cross-Ticker Robustness Check (50/200 SMA vs. Buy & Hold, 10 bps) ===")
    rows = []
    for t in ["NIFTY", "RELIANCE", "TCS", "SBIN"]:
        df = load_price_data(t)
        bt = run_backtest(generate_crossover_signals(df, 50, 200), 100_000.0, 10.0)
        bh = compute_metrics(bt["buy_hold_equity"], bt["market_return"])
        st = compute_metrics(bt["strategy_equity"], bt["net_return"])
        rows.append({
            "Ticker": t,
            "BH CAGR%": bh["CAGR (%)"],
            "SMA CAGR%": st["CAGR (%)"],
            "BH Sharpe": bh["Sharpe Ratio"],
            "SMA Sharpe": st["Sharpe Ratio"],
            "BH MaxDD%": bh["Max Drawdown (%)"],
            "SMA MaxDD%": st["Max Drawdown (%)"],
            "Trades": int(bt["trade"].abs().sum()),
        })
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    nifty = load_price_data("NIFTY")
    bt_nifty = run_backtest(generate_crossover_signals(nifty, 50, 200), 100_000.0, 10.0)
    p1 = plot_price_and_signals(bt_nifty, "NIFTY")
    p2 = plot_equity_and_drawdown(bt_nifty, "NIFTY")
    p3 = plot_parameter_heatmap(nifty, "NIFTY")
    print(f"Saved charts:\n - {p1.name}\n - {p2.name}\n - {p3.name}")
    print_multi_ticker_summary()

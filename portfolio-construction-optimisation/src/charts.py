"""Generate publication-ready portfolio analytics charts."""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import minimize

from src.data_loader import ASSETS, BENCHMARK, compute_returns, load_aligned_prices, split_sample
from src.evaluator import compute_equity_curve
from src.optimiser import equal_weight, max_sharpe, min_variance, risk_parity
from src.portfolio_math import (
    DEFAULT_RISK_FREE_RATE,
    annualised_stats,
    portfolio_return,
    portfolio_sharpe,
    portfolio_volatility,
)

CHARTS_DIR = Path(__file__).resolve().parent.parent / "charts"

# Chart color palette
NAVY = "#1D4E89"
TEAL = "#00A6A6"
SLATE = "#6C7A89"
RED = "#B91C1C"
AMBER = "#D97706"
BG_TINT = "#EAF2F8"
GRID = "#E2E8F0"
TEXT = "#1E293B"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "axes.edgecolor": GRID,
    "axes.linewidth": 0.8,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "text.color": TEXT,
    "axes.labelcolor": TEXT,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 220,
})


def _compute_frontier_curve(
    mu: pd.Series, cov: pd.DataFrame, n_points: int = 45
) -> tuple[np.ndarray, np.ndarray]:
    """Trace the long-only Minimum-Variance Frontier."""
    n = len(mu)
    w0 = equal_weight(n)
    bounds = [(0.0, 1.0) for _ in range(n)]
    target_returns = np.linspace(float(mu.min()), float(mu.max()) * 0.999, n_points)

    vols, rets = [], []
    for target in target_returns:
        constraints = [
            {"type": "eq", "fun": lambda w: np.sum(w) - 1.0},
            {"type": "eq", "fun": lambda w, t=target: portfolio_return(w, mu) - t},
        ]
        res = minimize(
            portfolio_volatility,
            w0,
            args=(cov,),
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={"ftol": 1e-10, "maxiter": 500},
        )
        if res.success:
            vols.append(portfolio_volatility(res.x, cov) * 100)
            rets.append(target * 100)
    return np.array(vols), np.array(rets)


def plot_efficient_frontier(
    mu: pd.Series, cov: pd.DataFrame, weights_map: dict[str, np.ndarray]
) -> None:
    """Chart 1: Efficient Frontier, Capital Market Line, and 10 individual assets."""
    fig, ax = plt.subplots(figsize=(10.5, 6.4))

    # Monte Carlo cloud for visual context (5,000 random long-only portfolios)
    rng = np.random.default_rng(42)
    rand_w = rng.dirichlet(np.ones(len(mu)), size=5000)
    rand_ret = (rand_w @ mu.values) * 100
    rand_vol = np.sqrt(np.einsum("ij,jk,ik->i", rand_w, cov.values, rand_w)) * 100
    rand_sr = (rand_ret / 100 - DEFAULT_RISK_FREE_RATE) / (rand_vol / 100)
    sc = ax.scatter(
        rand_vol, rand_ret, c=rand_sr, cmap="YlGnBu", s=8, alpha=0.35, edgecolors="none", zorder=1
    )
    cbar = fig.colorbar(sc, ax=ax, pad=0.02, aspect=28)
    cbar.set_label("Sharpe Ratio (Rf = 6.5%)", fontsize=9, color=SLATE)
    cbar.outline.set_visible(False)

    # Efficient Frontier curve
    f_vols, f_rets = _compute_frontier_curve(mu, cov)
    ax.plot(f_vols, f_rets, color=NAVY, linewidth=2.4, label="Efficient Frontier (Long-Only)", zorder=3)

    # Capital Market Line (CML) from Rf through Max-Sharpe
    w_ms = weights_map["Max-Sharpe"]
    ms_vol = portfolio_volatility(w_ms, cov) * 100
    ms_ret = portfolio_return(w_ms, mu) * 100
    slope = (ms_ret - DEFAULT_RISK_FREE_RATE * 100) / ms_vol
    cml_x = np.linspace(0, 22, 100)
    ax.plot(
        cml_x,
        DEFAULT_RISK_FREE_RATE * 100 + slope * cml_x,
        color=TEAL,
        linestyle="--",
        linewidth=1.6,
        label=f"Capital Market Line (Max SR = {portfolio_sharpe(w_ms, mu, cov):.2f})",
        zorder=2,
    )

    # Individual assets
    asset_vols = np.sqrt(np.diag(cov.values)) * 100
    asset_rets = mu.values * 100
    ax.scatter(asset_vols, asset_rets, color=SLATE, s=42, zorder=4, alpha=0.85, label="Individual Assets")

    offsets = {
        "NIFTYBEES": (8, -14),
        "MID150BEES": (-26, -15),
        "MON100": (-16, 8),
        "GOLDBEES": (8, 8),
        "SILVERBEES": (-26, -14),
        "LTGILTBEES": (6, -10),
        "EMBASSY": (-10, -14),
        "RELIANCE": (6, -4),
        "TCS": (6, -4),
        "SBIN": (-14, -14),
    }
    for i, sym in enumerate(mu.index):
        dx, dy = offsets.get(sym, (5, 4))
        ax.annotate(
            sym,
            (asset_vols[i], asset_rets[i]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=8,
            color=SLATE,
        )

    # Key portfolios
    markers = {
        "Equal-Weight": ("o", AMBER, 110),
        "Min-Variance": ("s", NAVY, 110),
        "Max-Sharpe": ("*", RED, 240),
        "Risk-Parity": ("D", TEAL, 105),
    }
    for name, (mk, col, sz) in markers.items():
        w = weights_map[name]
        v = portfolio_volatility(w, cov) * 100
        r = portfolio_return(w, mu) * 100
        ax.scatter(
            v, r, marker=mk, color=col, s=sz, edgecolors="white", linewidth=0.9, label=name, zorder=5
        )

    ax.set_title("Multi-Asset Efficient Frontier — In-Sample (May 2022 – Dec 2024)", loc="left", pad=12)
    ax.set_xlabel("Annualised Volatility (%)")
    ax.set_ylabel("Annualised Expected Return (%)")
    ax.set_xlim(0, 28.5)
    ax.set_ylim(0, 34)
    ax.grid(color=GRID, linewidth=0.6, alpha=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GRID, fontsize=8.5)

    fig.text(
        0.01,
        0.008,
        "Source: NSE Bhavcopy & Bloomberg daily close data (645 trading days, May 2022 – Dec 2024). Rf = 6.5% p.a. Long-only, fully invested.",
        fontsize=7.5,
        color=SLATE,
    )
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(CHARTS_DIR / "01_efficient_frontier.png")
    plt.close(fig)


def plot_weights_and_correlation(
    is_returns: pd.DataFrame, weights_map: dict[str, np.ndarray]
) -> None:
    """Chart 2: Side-by-side Asset Correlation Heatmap & Strategy Weight Allocations."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.6), gridspec_kw={"width_ratios": [1.1, 1.0]})

    # Panel A: Correlation Heatmap
    corr = is_returns.corr()
    im = ax1.imshow(corr.values, cmap="RdBu_r", vmin=-0.5, vmax=1.0, aspect="auto")
    ax1.set_xticks(range(len(corr.columns)))
    ax1.set_yticks(range(len(corr.index)))
    ax1.set_xticklabels(corr.columns, rotation=40, ha="right", fontsize=8)
    ax1.set_yticklabels(corr.index, fontsize=8)
    for i in range(len(corr)):
        for j in range(len(corr)):
            val = corr.iloc[i, j]
            ax1.text(
                j,
                i,
                f"{val:.2f}",
                ha="center",
                va="center",
                fontsize=6.7,
                color="white" if abs(val) > 0.65 else TEXT,
            )
    ax1.set_title("A. Daily Return Correlation (2022–2024)", loc="left", pad=10, fontsize=11)
    cbar = fig.colorbar(im, ax=ax1, fraction=0.046, pad=0.03)
    cbar.outline.set_visible(False)
    cbar.ax.tick_params(labelsize=8, colors=SLATE)

    # Panel B: Stacked horizontal bar of weights
    strat_names = ["Equal-Weight", "Min-Variance", "Risk-Parity", "Max-Sharpe"]
    palette = [
        "#1D4E89", "#2E75B6", "#00A6A6", "#D97706", "#94A3B8",
        "#0F766E", "#7C3AED", "#B91C1C", "#334155", "#64748B",
    ]
    w_df = pd.DataFrame(
        {name: weights_map[name] * 100 for name in strat_names}, index=ASSETS
    )
    left = np.zeros(len(strat_names))
    y = np.arange(len(strat_names))
    for i, asset in enumerate(ASSETS):
        vals = w_df.loc[asset].values
        ax2.barh(y, vals, left=left, height=0.58, color=palette[i], edgecolor="white", linewidth=0.6, label=asset)
        for j, v in enumerate(vals):
            if v >= 9.0:
                ax2.text(
                    left[j] + v / 2,
                    y[j],
                    f"{v:.0f}%",
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=7.5,
                    fontweight="bold",
                )
        left += vals

    ax2.set_yticks(y)
    ax2.set_yticklabels(strat_names, fontsize=9, fontweight="bold", color=TEXT)
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("Portfolio Weight (%)")
    ax2.set_title("B. In-Sample Allocation by Strategy (%)", loc="left", pad=10, fontsize=11)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.16),
        ncol=5,
        frameon=False,
        fontsize=7.5,
    )

    fig.text(
        0.01,
        0.008,
        "Source: NSE Bhavcopy & Bloomberg daily close data (2022–2024). Low correlations across LTGILTBEES, GOLDBEES, MON100 & EMBASSY drive diversification.",
        fontsize=7.5,
        color=SLATE,
    )
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(CHARTS_DIR / "02_weights_and_correlation.png")
    plt.close(fig)


def plot_oos_equity_curve(
    oos_assets: pd.DataFrame,
    oos_bench: pd.Series,
    weights_map: dict[str, np.ndarray],
) -> None:
    """Chart 3: Out-of-Sample (2025–2026) cumulative growth of ₹100."""
    fig, ax = plt.subplots(figsize=(10.5, 5.8))

    styles = {
        "Equal-Weight": (AMBER, 2.0, "-"),
        "Max-Sharpe": (RED, 2.2, "-"),
        "Risk-Parity": (TEAL, 2.1, "-"),
        "Min-Variance": (NAVY, 1.8, "--"),
    }
    end_labels = []
    for name, (col, lw, ls) in styles.items():
        eq = compute_equity_curve(oos_assets @ weights_map[name]) * 100
        ax.plot(eq.index, eq.values, color=col, linewidth=lw, linestyle=ls, label=name)
        end_labels.append((eq.index[-1], float(eq.iloc[-1]), name, col))

    bench_eq = compute_equity_curve(oos_bench) * 100
    ax.plot(bench_eq.index, bench_eq.values, color=SLATE, linewidth=1.9, linestyle=":", label="NIFTY Benchmark")
    end_labels.append((bench_eq.index[-1], float(bench_eq.iloc[-1]), "NIFTY", SLATE))

    # Avoid vertical label overlap on the right margin
    end_labels.sort(key=lambda x: x[1])
    placed_y = []
    for x, y_val, lbl, col in end_labels:
        adj_y = y_val
        for py in placed_y:
            if abs(adj_y - py) < 2.2:
                adj_y = py + 2.2
        placed_y.append(adj_y)
        ax.text(
            x + pd.Timedelta(days=6),
            adj_y,
            f"{lbl}: ₹{y_val:.1f}",
            fontsize=8.3,
            fontweight="bold",
            color=col,
            va="center",
        )

    ax.axhline(100, color=SLATE, linewidth=0.8, alpha=0.4)
    ax.set_title("Out-of-Sample Test (Jan 2025 – Dec 2026): Growth of ₹100 Invested", loc="left", pad=12)
    ax.set_ylabel("Portfolio Value (₹)")
    ax.set_xlim(oos_assets.index[0], oos_assets.index[-1] + pd.Timedelta(days=115))
    ax.grid(color=GRID, linewidth=0.6, alpha=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GRID, fontsize=8.5)

    fig.text(
        0.01,
        0.008,
        "Source: Frozen May 2022 – Dec 2024 weights applied to unseen Jan 2025 – Dec 2026 returns (480 trading days, zero look-ahead bias).",
        fontsize=7.5,
        color=SLATE,
    )
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(CHARTS_DIR / "03_oos_equity_curve.png")
    plt.close(fig)


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    prices = load_aligned_prices(ASSETS + [BENCHMARK])
    is_all, oos_all = split_sample(compute_returns(prices))

    is_assets = is_all[ASSETS]
    oos_assets, oos_bench = oos_all[ASSETS], oos_all[BENCHMARK]
    mu, cov = annualised_stats(is_assets)

    weights_map = {
        "Equal-Weight": equal_weight(len(ASSETS)),
        "Min-Variance": min_variance(cov),
        "Max-Sharpe": max_sharpe(mu, cov),
        "Risk-Parity": risk_parity(cov),
    }

    plot_efficient_frontier(mu, cov, weights_map)
    plot_weights_and_correlation(is_assets, weights_map)
    plot_oos_equity_curve(oos_assets, oos_bench, weights_map)
    print(f"Saved 3 charts to {CHARTS_DIR}")


if __name__ == "__main__":
    main()

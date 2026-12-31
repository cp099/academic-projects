import numpy as np
import pandas as pd

from src.portfolio_math import DEFAULT_RISK_FREE_RATE, TRADING_DAYS


def compute_equity_curve(daily_returns: pd.Series) -> pd.Series:
    """Cumulative growth of 1.0 unit invested."""
    return (1.0 + daily_returns).cumprod()


def max_drawdown(daily_returns: pd.Series) -> float:
    """Worst peak-to-trough percentage drop (negative number)."""
    equity = compute_equity_curve(daily_returns)
    running_peak = equity.cummax()
    drawdown = (equity / running_peak) - 1.0
    return float(drawdown.min())


def evaluate_returns(
    daily_returns: pd.Series,
    risk_free_rate: float = DEFAULT_RISK_FREE_RATE,
) -> dict[str, float]:
    """Compute CAGR, Ann Vol, Sharpe, and Max Drawdown from daily returns."""
    n_days = len(daily_returns)
    equity = compute_equity_curve(daily_returns)
    total_return = float(equity.iloc[-1])

    cagr = total_return ** (TRADING_DAYS / n_days) - 1.0
    ann_vol = float(daily_returns.std() * np.sqrt(TRADING_DAYS))
    ann_ret = float(daily_returns.mean() * TRADING_DAYS)
    sharpe = (ann_ret - risk_free_rate) / ann_vol if ann_vol > 0 else 0.0
    mdd = max_drawdown(daily_returns)
    return {
        "CAGR %": cagr * 100,
        "Ann Vol %": ann_vol * 100,
        "Sharpe": sharpe,
        "Max DD %": mdd * 100,
    }


def compare_portfolios(
    asset_returns: pd.DataFrame,
    benchmark_returns: pd.Series,
    weights_map: dict[str, np.ndarray],
) -> pd.DataFrame:
    """Return a clean comparison table for all portfolios + benchmark."""
    rows = {}
    for name, w in weights_map.items():
        port_ret = asset_returns @ w
        rows[name] = evaluate_returns(port_ret)
    rows["NIFTY Benchmark"] = evaluate_returns(benchmark_returns)
    return pd.DataFrame(rows).T.round(2)


if __name__ == "__main__":
    from src.data_loader import ASSETS, BENCHMARK, compute_returns, load_aligned_prices, split_sample
    from src.optimiser import equal_weight, max_sharpe, min_variance, risk_parity
    from src.portfolio_math import annualised_stats

    prices = load_aligned_prices(ASSETS + [BENCHMARK])
    is_all, oos_all = split_sample(compute_returns(prices))

    is_assets, is_bench = is_all[ASSETS], is_all[BENCHMARK]
    oos_assets, oos_bench = oos_all[ASSETS], oos_all[BENCHMARK]

    mu, cov = annualised_stats(is_assets)
    weights_map = {
        "Equal-Weight": equal_weight(len(ASSETS)),
        "Min-Variance": min_variance(cov),
        "Max-Sharpe": max_sharpe(mu, cov),
        "Max-Sharpe (35% cap)": max_sharpe(mu, cov, max_weight=0.35),
        "Risk-Parity": risk_parity(cov),
    }

    print("=== IN-SAMPLE (2022–2024) ===")
    print(compare_portfolios(is_assets, is_bench, weights_map))
    print("\n=== OUT-OF-SAMPLE (2025–2026, UNSEEN) ===")
    print(compare_portfolios(oos_assets, oos_bench, weights_map))

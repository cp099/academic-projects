import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252


def compute_metrics(equity: pd.Series, daily_returns: pd.Series) -> dict:
    """Compute core institutional performance metrics from equity & daily returns."""
    n_days = len(equity)
    if n_days < 2:
        raise ValueError("Need at least 2 days of data to compute metrics.")

    total_return = (equity.iloc[-1] / equity.iloc[0]) - 1.0
    cagr = (equity.iloc[-1] / equity.iloc[0]) ** (TRADING_DAYS_PER_YEAR / n_days) - 1.0
    volatility = daily_returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR)
    sharpe = (daily_returns.mean() * TRADING_DAYS_PER_YEAR) / volatility if volatility != 0 else 0.0
    running_max = equity.cummax()
    drawdown = (equity / running_max) - 1.0
    max_dd = drawdown.min()

    return {
        "Total Return (%)": round(total_return * 100, 2),
        "CAGR (%)": round(cagr * 100, 2),
        "Volatility (%)": round(volatility * 100, 2),
        "Sharpe Ratio": round(sharpe, 2),
        "Max Drawdown (%)": round(max_dd * 100, 2),
    }


def summary_table(bt: pd.DataFrame) -> pd.DataFrame:
    """Return side-by-side metrics table: Buy & Hold vs. Strategy."""
    bh = compute_metrics(bt["buy_hold_equity"], bt["market_return"])
    strat = compute_metrics(bt["strategy_equity"], bt["net_return"])
    return pd.DataFrame({"Buy & Hold": bh, "50/200 SMA": strat})


if __name__ == "__main__":
    from data_loader import load_price_data
    from strategy import generate_crossover_signals
    from backtester import run_backtest

    bt = run_backtest(generate_crossover_signals(load_price_data("NIFTY")))
    print(summary_table(bt).to_string())

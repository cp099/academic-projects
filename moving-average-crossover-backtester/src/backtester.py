import pandas as pd


def run_backtest(
    df_with_signals: pd.DataFrame,
    initial_capital: float = 100_000.0,
    cost_bps: float = 10.0,
) -> pd.DataFrame:
    """Simulate crossover strategy vs. Buy-and-Hold with transaction costs."""
    if initial_capital <= 0:
        raise ValueError("initial_capital must be positive.")
    if cost_bps < 0:
        raise ValueError("cost_bps cannot be negative.")

    bt = df_with_signals.copy()
    cost_rate = cost_bps / 10_000.0

    bt["market_return"] = bt["close"].pct_change().fillna(0.0)
    bt["gross_return"] = bt["position"] * bt["market_return"]
    bt["cost"] = bt["trade"].abs() * cost_rate
    bt["net_return"] = bt["gross_return"] - bt["cost"]
    bt["buy_hold_equity"] = initial_capital * (1 + bt["market_return"]).cumprod()
    bt["strategy_equity"] = initial_capital * (1 + bt["net_return"]).cumprod()

    return bt


if __name__ == "__main__":
    from data_loader import load_price_data
    from strategy import generate_crossover_signals

    nifty = load_price_data("NIFTY")
    sig = generate_crossover_signals(nifty, fast_window=50, slow_window=200)
    initial_capital = 100_000.0
    bt = run_backtest(sig, initial_capital=initial_capital, cost_bps=10.0)
    prior_equity = bt["strategy_equity"].shift(1).fillna(initial_capital)

    print(f"Start Capital:      ₹{initial_capital:,.0f}")
    print(f"Buy & Hold Final:   ₹{bt['buy_hold_equity'].iloc[-1]:,.0f}")
    print(f"Strategy Final:     ₹{bt['strategy_equity'].iloc[-1]:,.0f}")
    print(f"Total Costs Paid:   ₹{(bt['cost'] * prior_equity).sum():,.0f}")

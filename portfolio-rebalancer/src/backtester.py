from pathlib import Path
import numpy as np
import pandas as pd

TARGET_WEIGHTS: dict[str, float] = {
    "NIFTYBEES": 0.65,
    "LTGILTBEES": 0.15,
    "GOLDBEES": 0.10,
    "CASH": 0.10,
}


def load_price_panel(prices_dir: Path, cash_rate: float = 0.05) -> pd.DataFrame:
    """Load and inner-align daily ETF closes plus a synthetic liquid-cash index."""
    frames = []
    for sym in ["NIFTYBEES", "LTGILTBEES", "GOLDBEES"]:
        path = prices_dir / f"{sym}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Missing price file: {path}")
        s = (
            pd.read_csv(path, parse_dates=["date"])
            .drop_duplicates(subset=["date"], keep="last")
            .sort_values("date")
            .set_index("date")["close"]
            .rename(sym)
        )
        frames.append(s)

    panel = pd.concat(frames, axis=1, join="inner").dropna()
    daily_cash_ret = (1.0 + cash_rate) ** (1.0 / 252.0) - 1.0
    panel["CASH"] = 100.0 * (1.0 + daily_cash_ret) ** np.arange(len(panel))
    return panel

def run_policy_backtest(
    prices: pd.DataFrame,
    target_weights: dict[str, float] = TARGET_WEIGHTS,
    policy: str = "threshold_5pct",
    initial_capital: float = 58211.46,
    threshold: float = 0.05,
    tx_cost_bps: float = 10.0,
) -> tuple[pd.Series, dict[str, float]]:
    """Simulate a portfolio under a rebalancing policy and return equity curve + stats."""
    assets = list(target_weights.keys())
    w_target = np.array([target_weights[a] for a in assets], dtype=float)
    returns = prices[assets].pct_change().fillna(0.0).to_numpy()
    dates = prices.index

    # Start fully invested at target weights
    holdings = initial_capital * w_target
    equity = np.zeros(len(dates))
    equity[0] = holdings.sum()
    rebal_count = 0
    total_turnover = 0.0
    total_cost = 0.0

    for i in range(1, len(dates)):
        # 1. Grow each asset by today's return
        holdings = holdings * (1.0 + returns[i])
        port_val = holdings.sum()
        curr_w = holdings / port_val

        # 2. Decide whether this policy triggers a rebalance
        trigger = False
        if policy == "annual" and dates[i].year != dates[i - 1].year:
            trigger = True
        elif policy == "quarterly" and (
            dates[i].year != dates[i - 1].year or dates[i].quarter != dates[i - 1].quarter
        ):
            trigger = True
        elif policy == "threshold_5pct" and np.max(np.abs(curr_w - w_target)) > threshold:
            trigger = True

        # 3. Execute rebalance (one-way turnover = half the sum of abs rupee trades)
        if trigger:
            desired = port_val * w_target
            one_way_trade = 0.5 * np.sum(np.abs(desired - holdings))
            cost = one_way_trade * (tx_cost_bps / 10_000.0)
            holdings = (port_val - cost) * w_target
            rebal_count += 1
            total_turnover += one_way_trade / port_val
            total_cost += cost

        equity[i] = holdings.sum()

    eq_series = pd.Series(equity, index=dates, name=policy)
    stats = compute_metrics(eq_series, rebal_count, total_turnover, total_cost)
    return eq_series, stats

def compute_metrics(
    equity: pd.Series,
    rebal_count: int,
    total_turnover: float,
    total_cost: float,
    rf_rate: float = 0.06,
) -> dict[str, float]:
    """Compute CAGR, annualized volatility, Sharpe ratio, and max drawdown."""
    daily_ret = equity.pct_change().dropna()
    years = (equity.index[-1] - equity.index[0]).days / 365.25
    cagr = (equity.iloc[-1] / equity.iloc[0]) ** (1.0 / years) - 1.0
    vol = daily_ret.std() * np.sqrt(252.0)
    sharpe = (cagr - rf_rate) / vol if vol > 0 else np.nan
    running_max = equity.cummax()
    max_dd = ((equity / running_max) - 1.0).min()

    return {
        "ending_value_inr": round(float(equity.iloc[-1]), 2),
        "cagr_pct": round(float(cagr * 100.0), 2),
        "vol_pct": round(float(vol * 100.0), 2),
        "sharpe": round(float(sharpe), 2),
        "max_dd_pct": round(float(max_dd * 100.0), 2),
        "rebalances": int(rebal_count),
        "turnover_pct": round(float(total_turnover * 100.0), 2),
        "total_cost_inr": round(float(total_cost), 2),
    }


def compare_policies(prices: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run all 4 rebalancing policies and return (equity_curves_df, summary_df)."""
    policies = ["buy_and_hold", "annual", "quarterly", "threshold_5pct"]
    curves, rows = {}, []
    for p in policies:
        eq, st = run_policy_backtest(prices, policy=p)
        curves[p] = eq
        rows.append({"policy": p, **st})
    return pd.DataFrame(curves), pd.DataFrame(rows)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    panel = load_price_panel(root / "data" / "prices")
    print(f"Backtest window: {panel.index[0].date()} -> {panel.index[-1].date()} ({len(panel)} trading days)\n")
    _, summary = compare_policies(panel)
    print(summary.to_string(index=False))

"""Unit tests for the Moving Average Crossover Backtester."""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from data_loader import load_price_data, DATA_DIR
from strategy import generate_crossover_signals
from backtester import run_backtest
from metrics import compute_metrics


def _synthetic_prices(values: list[float]) -> pd.DataFrame:
    idx = pd.date_range("2024-01-01", periods=len(values), freq="B")
    return pd.DataFrame({"close": values}, index=idx)


def test_data_loader_cleans_and_deduplicates():
    assert (DATA_DIR / "NIFTY.csv").exists(), "Missing NIFTY.csv in data/"
    df = load_price_data("NIFTY")
    assert df.index.is_monotonic_increasing
    assert not df.index.duplicated().any()
    assert df["close"].isna().sum() == 0
    assert df.index.max() <= pd.Timestamp("2026-12-14")
    assert df.index.tz is None


def test_data_loader_missing_ticker_raises():
    with pytest.raises(FileNotFoundError):
        load_price_data("DOES_NOT_EXIST")


def test_strategy_validates_windows():
    df = _synthetic_prices([100.0] * 10)
    with pytest.raises(ValueError):
        generate_crossover_signals(df, fast_window=0, slow_window=5)
    with pytest.raises(ValueError):
        generate_crossover_signals(df, fast_window=5, slow_window=5)
    with pytest.raises(ValueError):
        generate_crossover_signals(df, fast_window=10, slow_window=5)


def test_no_look_ahead_bias_signal_shifted():
    # Sharp jump should flip signal on day t, NOT position until day t+1
    prices = [100.0] * 6 + [200.0]
    sig = generate_crossover_signals(_synthetic_prices(prices), fast_window=2, slow_window=5)
    first_signal_idx = sig.index[sig["signal"] == 1][0]
    assert sig.loc[first_signal_idx, "position"] == 0, "Look-ahead bias detected!"
    assert sig["position"].equals(sig["signal"].shift(1).fillna(0).astype(int))


def test_trade_values_only_minus_one_zero_one():
    df = load_price_data("NIFTY")
    sig = generate_crossover_signals(df, fast_window=50, slow_window=200)
    assert set(sig["signal"].unique()).issubset({0, 1})
    assert set(sig["position"].unique()).issubset({0, 1})
    assert set(sig["trade"].unique()).issubset({-1, 0, 1})


def test_flat_market_zero_trades_constant_equity():
    df = _synthetic_prices([100.0] * 30)
    bt = run_backtest(generate_crossover_signals(df, 3, 10), initial_capital=50_000.0, cost_bps=10.0)
    assert bt["trade"].abs().sum() == 0
    assert np.allclose(bt["strategy_equity"], 50_000.0)
    assert np.allclose(bt["buy_hold_equity"], 50_000.0)


def test_transaction_costs_reduce_final_equity():
    df = load_price_data("NIFTY")
    sig = generate_crossover_signals(df, 50, 200)
    bt_free = run_backtest(sig, initial_capital=100_000.0, cost_bps=0.0)
    bt_cost = run_backtest(sig, initial_capital=100_000.0, cost_bps=10.0)
    assert bt_cost["strategy_equity"].iloc[-1] < bt_free["strategy_equity"].iloc[-1]


def test_metrics_on_flat_equity_curve():
    eq = pd.Series([100.0] * 50)
    rets = pd.Series([0.0] * 50)
    m = compute_metrics(eq, rets)
    assert m["Total Return (%)"] == 0.0
    assert m["CAGR (%)"] == 0.0
    assert m["Volatility (%)"] == 0.0
    assert m["Sharpe Ratio"] == 0.0
    assert m["Max Drawdown (%)"] == 0.0


def test_metrics_known_drawdown():
    eq = pd.Series([100.0, 120.0, 90.0, 108.0])
    rets = eq.pct_change().fillna(0.0)
    m = compute_metrics(eq, rets)
    # Peak = 120, Trough = 90 -> -25.0%
    assert m["Max Drawdown (%)"] == -25.0

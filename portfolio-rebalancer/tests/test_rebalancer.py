"""Automated unit tests for the Portfolio Rebalancer engine."""

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.backtester import compare_policies, load_price_panel, run_policy_backtest
from src.drift import calculate_drift, load_portfolio
from src.rebalancer import generate_rebalance_orders, summarize_orders

ROOT = Path(__file__).resolve().parent.parent
HOLDINGS_PATH = ROOT / "data" / "holdings.csv"
TARGETS_PATH = ROOT / "data" / "targets.csv"
PRICES_DIR = ROOT / "data" / "prices"


def test_data_files_exist():
    assert HOLDINGS_PATH.exists(), "holdings.csv missing"
    assert TARGETS_PATH.exists(), "targets.csv missing"
    for sym in ["NIFTYBEES", "LTGILTBEES", "GOLDBEES"]:
        assert (PRICES_DIR / f"{sym}.csv").exists(), f"{sym}.csv missing"


def test_target_weights_sum_to_one_and_outer_merge():
    merged = load_portfolio(HOLDINGS_PATH, TARGETS_PATH)
    assert np.isclose(merged["target_weight"].sum(), 1.0, atol=1e-6)
    # Must include new target ETFs not yet held
    assert "GOLDBEES" in set(merged["symbol"])
    assert "LTGILTBEES" in set(merged["symbol"])
    assert float(merged.loc[merged["symbol"] == "GOLDBEES", "market_value"].iloc[0]) == 0.0


def test_invalid_target_weights_raise(tmp_path: Path):
    bad_targets = tmp_path / "bad_targets.csv"
    df = pd.read_csv(TARGETS_PATH)
    df.loc[0, "target_weight"] = 0.90  # intentionally breaks sum == 1.0
    df.to_csv(bad_targets, index=False)
    with pytest.raises(ValueError, match="sum to 1.0"):
        load_portfolio(HOLDINGS_PATH, bad_targets)


def test_drift_sums_to_zero_and_flags_four_breaches():
    merged = load_portfolio(HOLDINGS_PATH, TARGETS_PATH)
    drift_df = calculate_drift(merged)
    assert np.isclose(drift_df["current_weight"].sum(), 1.0, atol=1e-6)
    assert np.isclose(drift_df["abs_drift"].sum(), 0.0, atol=1e-6)
    assert np.isclose(drift_df["drift_inr"].sum(), 0.0, atol=1e-4)
    assert int(drift_df["breach"].sum()) == 4


def test_threshold_orders_whole_shares_and_cash_conserved():
    merged = load_portfolio(HOLDINGS_PATH, TARGETS_PATH)
    drift_df = calculate_drift(merged)
    starting_cash = float(drift_df.loc[drift_df["symbol"] == "CASH", "market_value"].sum())
    orders = generate_rebalance_orders(drift_df, mode="threshold", new_cash_inr=0.0)

    # All non-fractional BUY/SELL orders must be exact integers
    non_frac = orders[(~orders["allow_fractional"].astype(bool)) & (orders["action"] != "HOLD")]
    assert not non_frac.empty
    for qty in non_frac["order_qty"]:
        assert float(qty).is_integer()

    summary = summarize_orders(orders, starting_cash=starting_cash)
    assert summary["ending_cash_inr"] >= 0.0
    expected_cash = round(
        starting_cash + summary["total_sell_inr"] - summary["total_buy_inr"] - summary["total_fees_inr"],
        2,
    )
    assert summary["ending_cash_inr"] == expected_cash


def test_cash_flow_only_triggers_zero_sells():
    merged = load_portfolio(HOLDINGS_PATH, TARGETS_PATH)
    drift_df = calculate_drift(merged)
    starting_cash = float(drift_df.loc[drift_df["symbol"] == "CASH", "market_value"].sum())
    orders = generate_rebalance_orders(drift_df, mode="cash_flow_only", new_cash_inr=5000.0)
    assert (orders["action"] != "SELL").all()
    summary = summarize_orders(orders, starting_cash=starting_cash, new_cash_inr=5000.0)
    assert summary["total_sell_inr"] == 0.0
    assert summary["total_buy_inr"] <= 5000.0


def test_invalid_mode_and_negative_cash_raise():
    merged = load_portfolio(HOLDINGS_PATH, TARGETS_PATH)
    drift_df = calculate_drift(merged)
    with pytest.raises(ValueError, match="Unsupported mode"):
        generate_rebalance_orders(drift_df, mode="yolo")
    with pytest.raises(ValueError, match="negative"):
        generate_rebalance_orders(drift_df, mode="threshold", new_cash_inr=-100.0)


def test_backtester_policies_and_monotonic_cost():
    panel = load_price_panel(PRICES_DIR)
    assert len(panel) > 1000
    curves, summary = compare_policies(panel)
    assert set(curves.columns) == {"buy_and_hold", "annual", "quarterly", "threshold_5pct"}
    by_pol = summary.set_index("policy")
    # Buy & Hold must have zero trades and zero cost
    assert by_pol.loc["buy_and_hold", "rebalances"] == 0
    assert by_pol.loc["buy_and_hold", "total_cost_inr"] == 0.0
    # Threshold should execute fewer trades than quarterly
    assert by_pol.loc["threshold_5pct", "rebalances"] < by_pol.loc["quarterly", "rebalances"]
    # Zero-cost curve must end >= costed curve
    eq_free, _ = run_policy_backtest(panel, policy="quarterly", tx_cost_bps=0.0)
    assert eq_free.iloc[-1] >= curves["quarterly"].iloc[-1]

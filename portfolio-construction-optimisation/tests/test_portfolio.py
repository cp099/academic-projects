import numpy as np
import pandas as pd
import pytest

from src.data_loader import ASSETS, BENCHMARK, DATA_DIR, compute_returns, load_aligned_prices, split_sample
from src.evaluator import max_drawdown
from src.optimiser import equal_weight, max_sharpe, min_variance, risk_parity
from src.portfolio_math import (
    annualised_stats,
    portfolio_return,
    portfolio_sharpe,
    portfolio_volatility,
)


@pytest.fixture(scope="module")
def in_sample_stats():
    if not (DATA_DIR / "NIFTYBEES.csv").exists():
        pytest.skip("Local data CSVs not found")
    prices = load_aligned_prices(ASSETS + [BENCHMARK])
    is_all, oos_all = split_sample(compute_returns(prices))
    mu, cov = annualised_stats(is_all[ASSETS])
    return prices, is_all, oos_all, mu, cov


def test_data_hygiene(in_sample_stats):
    prices, is_all, oos_all, _, _ = in_sample_stats
    assert prices.isna().sum().sum() == 0
    assert prices.index.is_unique
    assert prices.index.is_monotonic_increasing
    assert is_all.index.max() < oos_all.index.min()


def test_two_asset_portfolio_math():
    mu = pd.Series([0.10, 0.20], index=["A", "B"])
    cov = pd.DataFrame([[0.04, 0.0], [0.0, 0.09]], index=["A", "B"], columns=["A", "B"])
    w = np.array([0.5, 0.5])
    assert portfolio_return(w, mu) == pytest.approx(0.15)
    assert portfolio_volatility(w, cov) == pytest.approx(np.sqrt(0.0325))


def test_optimiser_constraints(in_sample_stats):
    _, _, _, mu, cov = in_sample_stats
    for w in [
        equal_weight(len(ASSETS)),
        min_variance(cov),
        max_sharpe(mu, cov),
        risk_parity(cov),
    ]:
        assert np.sum(w) == pytest.approx(1.0, abs=1e-6)
        assert np.all(w >= -1e-9)


def test_max_weight_cap(in_sample_stats):
    _, _, _, mu, cov = in_sample_stats
    w = max_sharpe(mu, cov, max_weight=0.30)
    assert np.all(w <= 0.30 + 1e-6)
    assert np.sum(w) == pytest.approx(1.0, abs=1e-6)


def test_optimality_ordering(in_sample_stats):
    _, _, _, mu, cov = in_sample_stats
    w_eq = equal_weight(len(ASSETS))
    w_mv = min_variance(cov)
    w_ms = max_sharpe(mu, cov)
    assert portfolio_volatility(w_mv, cov) <= portfolio_volatility(w_eq, cov) + 1e-9
    assert portfolio_sharpe(w_ms, mu, cov) >= portfolio_sharpe(w_eq, mu, cov) - 1e-9


def test_risk_parity_equal_contributions(in_sample_stats):
    _, _, _, _, cov = in_sample_stats
    w = risk_parity(cov)
    cov_arr = cov.values
    port_vol = np.sqrt(w @ cov_arr @ w)
    rc = w * (cov_arr @ w) / port_vol
    assert np.allclose(rc, port_vol / len(ASSETS), atol=1e-4)


def test_max_drawdown_non_positive():
    s = pd.Series([0.05, -0.10, 0.02, -0.05])
    assert max_drawdown(s) < 0

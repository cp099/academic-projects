import numpy as np
import pandas as pd
from scipy.optimize import minimize

from src.portfolio_math import (
    DEFAULT_RISK_FREE_RATE,
    portfolio_return,
    portfolio_sharpe,
    portfolio_volatility,
)


def _check_success(result, name: str) -> np.ndarray:
    if not result.success:
        raise RuntimeError(f"{name} optimisation failed: {result.message}")
    return result.x


def equal_weight(n_assets: int) -> np.ndarray:
    """Naive 1/N equal-weight portfolio."""
    return np.ones(n_assets) / n_assets


def min_variance(cov_matrix: pd.DataFrame, max_weight: float = 1.0) -> np.ndarray:
    """Long-only Minimum-Variance portfolio."""
    n = len(cov_matrix)
    w0 = equal_weight(n)
    bounds = [(0.0, max_weight) for _ in range(n)]
    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]

    res = minimize(
        portfolio_volatility,
        w0,
        args=(cov_matrix,),
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
    )
    return _check_success(res, "Min-Variance")


def max_sharpe(
    mean_returns: pd.Series,
    cov_matrix: pd.DataFrame,
    risk_free_rate: float = DEFAULT_RISK_FREE_RATE,
    max_weight: float = 1.0,
) -> np.ndarray:
    """Long-only Maximum-Sharpe (Tangency) portfolio."""
    n = len(cov_matrix)
    w0 = equal_weight(n)
    bounds = [(0.0, max_weight) for _ in range(n)]
    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]

    def neg_sharpe(w: np.ndarray) -> float:
        return -portfolio_sharpe(w, mean_returns, cov_matrix, risk_free_rate)

    res = minimize(neg_sharpe, w0, method="SLSQP", bounds=bounds, constraints=constraints)
    return _check_success(res, "Max-Sharpe")


def risk_parity(cov_matrix: pd.DataFrame) -> np.ndarray:
    """Long-only Equal Risk Contribution (Risk-Parity) portfolio."""
    n = len(cov_matrix)
    cov = cov_matrix.values
    w0 = equal_weight(n)
    bounds = [(1e-6, 1.0) for _ in range(n)]
    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]

    def erc_objective(w: np.ndarray) -> float:
        port_var = float(w @ cov @ w)
        if port_var <= 0:
            return 0.0
        # Marginal risk contribution of each asset * its weight
        risk_contrib = w * (cov @ w) / np.sqrt(port_var)
        target = np.sqrt(port_var) / n
        return float(np.sum((risk_contrib - target) ** 2))

    res = minimize(
        erc_objective,
        w0,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    return _check_success(res, "Risk-Parity")


if __name__ == "__main__":
    from src.data_loader import ASSETS, compute_returns, load_aligned_prices, split_sample
    from src.portfolio_math import annualised_stats

    prices = load_aligned_prices(ASSETS)
    is_ret, _ = split_sample(compute_returns(prices))
    mu, cov = annualised_stats(is_ret)

    portfolios = {
        "Equal-Weight": equal_weight(len(ASSETS)),
        "Min-Variance": min_variance(cov),
        "Max-Sharpe": max_sharpe(mu, cov),
        "Max-Sharpe (35% cap)": max_sharpe(mu, cov, max_weight=0.35),
        "Risk-Parity": risk_parity(cov),
    }

    weights_df = pd.DataFrame(
        {name: np.round(w * 100, 1) for name, w in portfolios.items()},
        index=ASSETS,
    )
    print("--- Optimal Weights (%) — In-Sample (2022–2024) ---")
    print(weights_df)
    print("\n--- In-Sample Summary ---")
    for name, w in portfolios.items():
        print(
            f"{name:22s} | Ret {portfolio_return(w, mu)*100:5.2f}% "
            f"| Vol {portfolio_volatility(w, cov)*100:5.2f}% "
            f"| Sharpe {portfolio_sharpe(w, mu, cov):4.2f}"
        )

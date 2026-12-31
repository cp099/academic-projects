import numpy as np
import pandas as pd

TRADING_DAYS = 252
DEFAULT_RISK_FREE_RATE = 0.065


def annualised_stats(returns: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    """Return (annualised_mean_returns, annualised_covariance_matrix)."""
    mean_returns = returns.mean() * TRADING_DAYS
    cov_matrix = returns.cov() * TRADING_DAYS
    return mean_returns, cov_matrix


def portfolio_return(weights: np.ndarray, mean_returns: pd.Series) -> float:
    """Expected annualised portfolio return: w . mu."""
    return float(np.dot(weights, mean_returns))


def portfolio_volatility(weights: np.ndarray, cov_matrix: pd.DataFrame) -> float:
    """Annualised portfolio volatility: sqrt(w^T Sigma w)."""
    return float(np.sqrt(weights @ cov_matrix.values @ weights))


def portfolio_sharpe(
    weights: np.ndarray,
    mean_returns: pd.Series,
    cov_matrix: pd.DataFrame,
    risk_free_rate: float = DEFAULT_RISK_FREE_RATE,
) -> float:
    """Annualised Sharpe Ratio of a portfolio."""
    ret = portfolio_return(weights, mean_returns)
    vol = portfolio_volatility(weights, cov_matrix)
    if vol == 0:
        return 0.0
    return (ret - risk_free_rate) / vol


if __name__ == "__main__":
    from src.data_loader import ASSETS, compute_returns, load_aligned_prices, split_sample

    prices = load_aligned_prices(ASSETS)
    is_ret, _ = split_sample(compute_returns(prices))
    mu, cov = annualised_stats(is_ret)

    summary = pd.DataFrame({
        "Ann Return %": (mu * 100).round(2),
        "Ann Vol %": (np.sqrt(np.diag(cov)) * 100).round(2),
    })
    print("--- In-Sample (2022–2024) Asset Stats ---")
    print(summary)

    w_eq = np.ones(len(ASSETS)) / len(ASSETS)
    print("\n--- Equal-Weight (10% each) Portfolio ---")
    print(f"Return: {portfolio_return(w_eq, mu)*100:.2f}%")
    print(f"Vol:    {portfolio_volatility(w_eq, cov)*100:.2f}%")
    print(f"Sharpe: {portfolio_sharpe(w_eq, mu, cov):.2f}")

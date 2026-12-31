from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

ASSETS = [
    "NIFTYBEES",
    "MID150BEES",
    "MON100",
    "GOLDBEES",
    "SILVERBEES",
    "LTGILTBEES",
    "EMBASSY",
    "RELIANCE",
    "TCS",
    "SBIN",
]
BENCHMARK = "NIFTY"


def load_close_series(ticker: str, data_dir: Path = DATA_DIR) -> pd.Series:
    """Load one ticker's CSV and return a clean Close series indexed by date."""
    path = data_dir / f"{ticker}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Missing data file: {path}")

    df = pd.read_csv(path)

    df = df[df["volume"] > 0].copy()
    df["date"] = pd.to_datetime(df["date"].astype(str).str[:10])
    df = df.sort_values("date").drop_duplicates(subset=["date"], keep="first")
    return df.set_index("date")["close"].astype(float).rename(ticker)


def load_aligned_prices(
    tickers: list[str] = ASSETS,
    data_dir: Path = DATA_DIR,
) -> pd.DataFrame:
    """Return aligned Close prices for all tickers (common trading dates only)."""
    series_dict = {t: load_close_series(t, data_dir) for t in tickers}
    prices = pd.DataFrame(series_dict)
    return prices.sort_index().dropna()


def compute_returns(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.pct_change().dropna()


def split_sample(returns: pd.DataFrame, split_date: str = "2025-01-01"):
    return returns.loc[returns.index < split_date], returns.loc[returns.index >= split_date]


if __name__ == "__main__":
    prices = load_aligned_prices(ASSETS + [BENCHMARK])
    print("Shape:", prices.shape)
    print("Range:", prices.index[0].date(), "->", prices.index[-1].date())
    print("Missing values:", prices.isna().sum().sum())
    print(prices.head(3))
    returns = compute_returns(prices)
    in_sample, out_of_sample = split_sample(returns)
    print("\nReturns shape:", returns.shape)
    print("In-sample:", in_sample.index[0].date(), "->", in_sample.index[-1].date(), f"({len(in_sample)} days)")
    print("Out-of-sample:", out_of_sample.index[0].date(), "->", out_of_sample.index[-1].date(), f"({len(out_of_sample)} days)")

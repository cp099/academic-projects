from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF_DATE = "2026-12-14"  # excludes incomplete 2026-12-15 bar


def load_price_data(ticker: str) -> pd.DataFrame:
    """Load, clean, and return daily OHLCV data for a ticker (e.g. 'NIFTY')."""
    csv_path = DATA_DIR / f"{ticker.upper()}.csv"

    if not csv_path.exists():
        raise FileNotFoundError(f"Missing data file: {csv_path}")

    df = pd.read_csv(csv_path, index_col="date")

    df.index = pd.to_datetime(df.index)
    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)
    df.index = df.index.normalize()

    df = df.sort_index()
    df = df[~df.index.duplicated(keep="last")]
    df = df.dropna(subset=["close"])

    df = df.loc[:CUTOFF_DATE]

    return df


if __name__ == "__main__":
    nifty = load_price_data("NIFTY")
    print(f"NIFTY rows: {len(nifty)} | {nifty.index.min().date()} -> {nifty.index.max().date()}")
    print(nifty.tail(3))

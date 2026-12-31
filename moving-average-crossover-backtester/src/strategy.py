import pandas as pd


def generate_crossover_signals(
    df: pd.DataFrame,
    fast_window: int = 50,
    slow_window: int = 200,
) -> pd.DataFrame:
    """Add fast/slow SMAs and leak-free crossover signals to OHLCV DataFrame."""
    if fast_window <= 0 or slow_window <= 0:
        raise ValueError("Moving average windows must be positive integers.")
    if fast_window >= slow_window:
        raise ValueError("fast_window must be strictly smaller than slow_window.")

    out = df.copy()

    out["fast_ma"] = out["close"].rolling(window=fast_window).mean()
    out["slow_ma"] = out["close"].rolling(window=slow_window).mean()

    out["signal"] = (out["fast_ma"] > out["slow_ma"]).astype(int)

    out["position"] = out["signal"].shift(1).fillna(0).astype(int)

    out["trade"] = out["position"].diff().fillna(0).astype(int)

    return out


if __name__ == "__main__":
    from data_loader import load_price_data

    nifty = load_price_data("NIFTY")
    sig = generate_crossover_signals(nifty, fast_window=50, slow_window=200)
    trades = sig[sig["trade"] != 0]
    print(f"Total crossover trades (50/200 SMA): {len(trades)}")
    print(trades[["close", "fast_ma", "slow_ma", "position", "trade"]].head(8))

from pathlib import Path
import numpy as np
import pandas as pd


def load_portfolio(holdings_path: Path, targets_path: Path) -> pd.DataFrame:
    """Load current holdings and target weights, validate inputs, and merge."""
    if not holdings_path.exists():
        raise FileNotFoundError(f"Holdings file not found: {holdings_path}")
    if not targets_path.exists():
        raise FileNotFoundError(f"Targets file not found: {targets_path}")

    holdings = pd.read_csv(holdings_path)
    targets = pd.read_csv(targets_path)

    weight_sum = targets["target_weight"].sum()
    if not np.isclose(weight_sum, 1.0, atol=1e-6):
        raise ValueError(f"Target weights must sum to 1.0, got {weight_sum:.6f}")

    # Outer merge keeps BOTH current holdings AND new target ETFs (GOLDBEES, LTGILTBEES)
    df = pd.merge(
        holdings,
        targets,
        on=["symbol", "asset_class"],
        how="outer",
    )

    # New target ETFs have NaN in holdings columns -> fill with safe defaults
    df["quantity"] = df["quantity"].fillna(0.0)
    df["market_value"] = df["market_value"].fillna(0.0)
    df["target_weight"] = df["target_weight"].fillna(0.0)
    df["tolerance_band"] = df["tolerance_band"].fillna(0.0)
    df["min_trade_inr"] = df["min_trade_inr"].fillna(0.0)
    df["tax_class"] = df["tax_class"].fillna("NEW_POSITION")

    return df

def calculate_drift(df: pd.DataFrame) -> pd.DataFrame:
    """Compute current weights, rupee drift, percentage drift, and breach flags."""
    out = df.copy()
    total_value = out["market_value"].sum()

    if total_value <= 0:
        raise ValueError(f"Total portfolio value must be positive, got {total_value}")

    out["current_weight"] = out["market_value"] / total_value
    out["target_value"] = out["target_weight"] * total_value

    # Positive = overweight (trim candidate); Negative = underweight (buy candidate)
    out["abs_drift"] = out["current_weight"] - out["target_weight"]
    out["drift_inr"] = out["market_value"] - out["target_value"]

    # Avoid division by zero if an asset has target_weight == 0 (legacy holding)
    out["rel_drift"] = np.where(
        out["target_weight"] > 0,
        out["abs_drift"] / out["target_weight"],
        np.nan,
    )

    out["breach"] = out["abs_drift"].abs() > out["tolerance_band"]

    # Sort biggest rupee imbalances to the top
    out = out.sort_values(by="drift_inr", key=np.abs, ascending=False).reset_index(drop=True)
    return out

if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    merged = load_portfolio(root / "data" / "holdings.csv", root / "data" / "targets.csv")
    drift_df = calculate_drift(merged)

    print(f"Total Portfolio Value: ₹{drift_df['market_value'].sum():,.2f}\n")
    cols = ["symbol", "asset_class", "market_value", "current_weight", "target_weight", "abs_drift", "drift_inr", "breach"]
    print(drift_df[cols].to_string(index=False))
    print(f"\nBreaches flagged: {int(drift_df['breach'].sum())} / {len(drift_df)}")

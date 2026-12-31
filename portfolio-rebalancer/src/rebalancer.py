from pathlib import Path
import numpy as np
import pandas as pd

from src.drift import calculate_drift, load_portfolio

# Latest NSE closing prices (2026-12-31) for target ETFs not yet held
DEFAULT_REF_PRICES: dict[str, float] = {
    "GOLDBEES": 101.44,
    "LTGILTBEES": 29.82,
}


def _tax_flag(action: str, tax_class: str) -> str:
    """Return a plain-English Indian tax reminder for SELL orders."""
    if action != "SELL":
        return "No tax event"
    if tax_class == "FOF_VERIFY":
        return "Verify FOF tax class (equity vs slab) & exit load"
    if tax_class == "EQUITY_LISTED":
        return "STCG 20% (<=12m) | LTCG 12.5% (>12m, Rs 1.25L exempt)"
    if tax_class == "GOLD_ETF":
        return "STCG slab (<=12m) | LTCG 12.5% (>12m)"
    if tax_class == "DEBT_ETF":
        return "Sec 50AA: taxed at income slab rate"
    return "No tax event"

def generate_rebalance_orders(
    drift_df: pd.DataFrame,
    mode: str = "threshold",
    new_cash_inr: float = 0.0,
    ref_prices: dict[str, float] | None = None,
    tx_cost_bps: float = 10.0,
    dp_charge_inr: float = 15.34,
) -> pd.DataFrame:
    """Convert a drift table into executable BUY/SELL/HOLD trade orders."""
    if mode not in {"threshold", "full", "cash_flow_only"}:
        raise ValueError(f"Unsupported mode: {mode}")
    if new_cash_inr < 0:
        raise ValueError(f"new_cash_inr cannot be negative, got {new_cash_inr}")

    prices = ref_prices if ref_prices is not None else DEFAULT_REF_PRICES
    df = drift_df.copy()

    # Fill missing prices for new target ETFs (GOLDBEES / LTGILTBEES)
    df["exec_price"] = df.apply(
        lambda r: r["current_price"]
        if pd.notna(r["current_price"]) and r["current_price"] > 0
        else prices.get(r["symbol"], np.nan),
        axis=1,
    )

    # New portfolio total if fresh cash is added
    total_with_cash = df["market_value"].sum() + new_cash_inr
    raw_trade_inr = (df["target_weight"] * total_with_cash) - df["market_value"]

    # Mode logic
    if mode == "cash_flow_only":
        # Never sell — allocate new cash proportionally across underweight assets
        underweight = raw_trade_inr.clip(lower=0.0)
        if underweight.sum() > 0 and new_cash_inr > 0:
            trade_target = (underweight / underweight.sum()) * new_cash_inr
        else:
            trade_target = pd.Series(0.0, index=df.index)
    elif mode == "threshold":
        # Only trade assets that breached their tolerance band
        trade_target = np.where(df["breach"], raw_trade_inr, 0.0)
    else:  # "full"
        trade_target = raw_trade_inr

    df["raw_trade_inr"] = trade_target

    actions, qtys, values, fees, tax_notes = [], [], [], [], []
    for _, row in df.iterrows():
        symbol = row["symbol"]
        amt = float(row["raw_trade_inr"])
        min_trade = float(row["min_trade_inr"])
        price = float(row["exec_price"])
        allow_frac = bool(row["allow_fractional"])
        asset_class = row["asset_class"]

        if symbol == "CASH" or abs(amt) < min_trade or np.isnan(price) or price <= 0:
            actions.append("HOLD")
            qtys.append(0.0)
            values.append(0.0)
            fees.append(0.0)
            tax_notes.append("No tax event")
            continue

        action = "BUY" if amt > 0 else "SELL"
        raw_qty = abs(amt) / price
        qty = round(raw_qty, 3) if allow_frac else float(int(np.floor(raw_qty)))

        if qty == 0:
            actions.append("HOLD")
            qtys.append(0.0)
            values.append(0.0)
            fees.append(0.0)
            tax_notes.append("No tax event")
            continue

        order_val = round(qty * price, 2)
        tx_fee = order_val * (tx_cost_bps / 10_000.0)
        # Demat DP charge applies on SELL of stocks/ETFs (not MF redemption)
        dp_fee = dp_charge_inr if (action == "SELL" and asset_class != "Equity MF") else 0.0

        actions.append(action)
        qtys.append(qty)
        values.append(order_val)
        fees.append(round(tx_fee + dp_fee, 2))
        tax_notes.append(_tax_flag(action, str(row["tax_class"])))

    df["action"] = actions
    df["order_qty"] = qtys
    df["order_value_inr"] = values
    df["est_fee_inr"] = fees
    df["tax_flag"] = tax_notes
    return df

def summarize_orders(orders_df: pd.DataFrame, starting_cash: float, new_cash_inr: float = 0.0) -> dict[str, float]:
    """Compute aggregate trade totals and ending cash residual."""
    total_buy = float(orders_df.loc[orders_df["action"] == "BUY", "order_value_inr"].sum())
    total_sell = float(orders_df.loc[orders_df["action"] == "SELL", "order_value_inr"].sum())
    total_fees = float(orders_df["est_fee_inr"].sum())
    ending_cash = starting_cash + new_cash_inr + total_sell - total_buy - total_fees
    return {
        "total_buy_inr": round(total_buy, 2),
        "total_sell_inr": round(total_sell, 2),
        "total_fees_inr": round(total_fees, 2),
        "ending_cash_inr": round(ending_cash, 2),
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    merged = load_portfolio(root / "data" / "holdings.csv", root / "data" / "targets.csv")
    drift_df = calculate_drift(merged)
    starting_cash = float(drift_df.loc[drift_df["symbol"] == "CASH", "market_value"].sum())

    print("=== MODE: THRESHOLD (No New Cash) ===")
    orders = generate_rebalance_orders(drift_df, mode="threshold", new_cash_inr=0.0)
    cols = ["symbol", "action", "order_qty", "exec_price", "order_value_inr", "est_fee_inr", "tax_flag"]
    print(orders[orders["action"] != "HOLD"][cols].to_string(index=False))
    print("Summary:", summarize_orders(orders, starting_cash=starting_cash))

    print("\n=== MODE: CASH-FLOW-ONLY (+₹5,000 Fresh Cash, Zero Sells) ===")
    cf_orders = generate_rebalance_orders(drift_df, mode="cash_flow_only", new_cash_inr=5000.0)
    print(cf_orders[cf_orders["action"] != "HOLD"][cols].to_string(index=False))
    print("Summary:", summarize_orders(cf_orders, starting_cash=starting_cash, new_cash_inr=5000.0))

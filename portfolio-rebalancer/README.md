# Portfolio Rebalancer (Indian Multi-Asset Retail Portfolio)

A modular, tax- and cost-aware **Portfolio Rebalancer** built in Python for a **representative non-salaried Indian retail investor portfolio (`₹58,211.46`)**. It measures allocation drift against a diversified target policy, converts drift into exact whole-share executable trade orders, applies real Indian friction (10 bps transaction cost proxy, `₹15.34` demat DP sell fee, tax-lot reminders), and backtests rebalancing policies over 4.6 years of real NSE ETF data (`May 2022 – Dec 2026`).

> **Disclaimer:** This project uses a representative anonymized retail portfolio for **educational and quantitative engineering purposes only**. It is not investment, tax, or legal advice.

---

## Problem Statement

A savings-funded, non-salaried investor has no regular monthly paycheck to absorb drawdowns or lazily dollar-cost average out of mistakes. In this baseline snapshot (`₹58,211.46`), **98.3% of assets sit in equities** (`77.1%` in a single equity Fund-of-Funds mutual fund + `21.2%` across 8 direct stocks), **0% in sovereign debt or gold**, and only **1.7% in cash**.

This engine answers three practical questions:
1. **How far has the portfolio drifted** from a prudent, cash-segment (CNC) diversified target (`45 / 20 / 15 / 10 / 10`)?
2. **Exactly what orders** should be placed today — *with* selling (Threshold mode) or *without* triggering any capital gains tax (Cash-Flow-Only mode)?
3. **Which rebalancing rule works best historically** after transaction costs: Buy & Hold, Annual, Quarterly, or Threshold `±5%`?

---

## Architecture

```text
data/holdings.csv + data/targets.csv + data/prices/*.csv
                    │
                    ▼
          src/drift.py       ──► Current vs. Target weights, rupee/pp drift & tolerance breaches
                    │
                    ▼
       src/rebalancer.py     ──► Whole-share orders (threshold / full / cash_flow_only),
                                 10 bps tx cost, ₹15.34 DP fee, Indian tax_flag warnings
                    │
                    ▼
       src/backtester.py     ──► 1,147-day historical simulation (Buy & Hold vs. Annual
                                 vs. Quarterly vs. Threshold ±5%)
                    │
                    ▼
          src/charts.py      ──► 4 REPORT_DESIGN_SYSTEM.md-palette charts (charts/01..04.png)
                    │
                    ▼
     tests/test_rebalancer.py ──► 8/8 pytest unit tests (weights, cash conservation, edge cases)
```

---

## Stack

- **Python 3.13**
- `pandas==3.1.2`, `numpy==2.6.0`, `matplotlib==3.11.2`, `pytest==9.2.0`
- Zero hardcoded paths; zero external API dependencies required to reproduce results.

---

## Setup & Usage

```bash
cd portfolio-rebalancer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 1. Measure current drift
python3 -m src.drift

# 2. Generate executable BUY/SELL orders (Threshold & Cash-Flow-Only modes)
python3 -m src.rebalancer

# 3. Run the 4.6-year historical rebalancing policy backtest
python3 -m src.backtester

# 4. Regenerate all 4 charts
python3 -m src.charts

# 5. Run automated tests
python3 -m pytest -v
```

---

## Key Results

### 1. Current vs. Target Allocation (`₹58,211.46`)

![Current vs Target Allocation](charts/01_current_vs_target.png)

- **4 / 12 positions breached** their tolerance bands: `HDFC_DIV_EQ_FOF` (`+32.1 pp` overweight), `LTGILTBEES` (`-15.0 pp`), `GOLDBEES` (`-10.0 pp`), and `CASH` (`-8.3 pp`).
- **All 8 direct equities** (`LUPIN`, `COALINDIA`, `ICICIBANK`, `HCLTECH`, `FEDERALBNK`, `JPL`, `REDINGTON`, `TORNTPOWER`) sit inside their `±2.0%` band — avoiding unnecessary small-ticket DP charges.

### 2. Actionable Orders (Threshold vs. Cash-Flow-Only)

![Threshold Rebalance Trades](charts/02_rebalance_trades.png)

| Mode | Action Summary | Total Fees | Ending Cash | Tax Event |
| :--- | :--- | :---: | :---: | :--- |
| **Threshold** *(no new cash)* | `SELL` 1,811.678 `HDFC_DIV_EQ_FOF` (`₹18,671.15`); `BUY` 292 `LTGILTBEES` (`₹8,707.44`); `BUY` 57 `GOLDBEES` (`₹5,782.08`) | **₹33.16** *(0.06%)* | `₹5,134.77` | Verify FOF tax class & exit load |
| **Cash-Flow-Only** *(`+₹5,000`)* | `BUY` 71 `LTGILTBEES` (`₹2,117.22`); `BUY` 13 `GOLDBEES` (`₹1,318.72`); rest held in cash | **₹3.44** | `₹2,546.92` | **Zero sells / Zero tax** |

### 3. Historical Policy Backtest (`2022-05-10` → `2026-12-31`, 1,147 Trading Days)

Target proxy weights: `NIFTYBEES` 65% · `LTGILTBEES` 15% · `GOLDBEES` 10% · `CASH` 10% (5% p.a. liquid yield), `10 bps` proportional cost per traded rupee.

![Policy Comparison](charts/03_policy_comparison.png)

![Backtest Drawdown and Drift Deep-Dive](charts/04_backtest_deep_dive.png)

| Policy | Ending Value | CAGR | Vol | Sharpe (`rf=6%`) | Max DD | Rebalances | One-Way Turnover | Costs |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `buy_and_hold` | `₹94,332.88` | `10.96%` | `8.97%` | `0.55` | `-11.62%` | `0` | `0.00%` | `₹0.00` |
| `annual` | `₹94,445.66` | `10.98%` | `8.47%` | `0.59` | `-10.09%` | `4` | `9.64%` | `₹8.11` |
| `quarterly` | `₹95,027.15` | `11.13%` | `8.51%` | `0.60` | `-10.09%` | `18` | `27.84%` | `₹22.39` |
| **`threshold_5pct`** | **`₹95,020.41`** | **`11.13%`** | **`8.51%`** | **`0.60`** | **`-10.19%`** | **`2`** | **`10.29%`** | **`₹9.07`** |

**Headline Takeaway:** `Threshold ±5%` matched `Quarterly` return and Sharpe (`11.13%` CAGR, `0.60` Sharpe) while requiring **9× fewer trades** (`2` vs `18`), **63% less turnover**, and **60% lower fees**. *(Caveat: backtest models proportional 10 bps cost only; adding flat DP fees and capital gains tax per sell would widen `Threshold ±5%`'s advantage further.)*

---

## Verification

```text
tests/test_rebalancer.py  ──  8 passed in 0.17s
```

Covers: input file existence, `sum(target_weight) == 1.0` & outer-merge inclusion of unheld ETFs, invalid-weight guards, zero-sum drift & breach counts, integer share rounding & exact cash conservation, zero-sell cash-flow-only mode, invalid-mode/negative-cash guards, and monotonic transaction-cost sanity.

---

## Regulatory & Practical Notes (India)

- **SEBI (Cash Segment):** Long-only CNC stocks, ETFs, and mutual funds require only PAN + CKYC — no salary slips or income proof (income proof is only needed for F&O / derivatives / MTF).
- **RBI / Liquidity:** A higher `10%` liquid cash + `15%` G-Sec (`LTGILTBEES`) sleeve cushions drawdowns for a savings-funded, non-salaried investor.
- **Income Tax Flags:** Engine reminds users to verify `FOF` tax classification (and Regular vs. Direct plan expense ratio), `EQUITY_LISTED` STCG `20%` (≤12m) / LTCG `12.5%` (>12m, `₹1.25L` exempt), `GOLD_ETF` (`12.5%` >12m), and `DEBT_ETF` (Sec 50AA slab rate).

---

## Key Learnings

- **Separating current state (`holdings.csv`) from target policy (`targets.csv`)** prevents hardcoding strategy rules inside code.
- **Outer merging** ensures newly targeted assets (`GOLDBEES`, `LTGILTBEES`) appear at `0%` weight instead of silently disappearing.
- **Tolerance bands + minimum trade size** solve real-world small-ticket friction (avoiding `₹15.34` DP charges on tiny stock trims).
- **Cash-flow-only rebalancing** is the most tax-efficient first move whenever fresh capital is available.

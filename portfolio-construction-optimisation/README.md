# Multi-Asset Portfolio Construction & Optimisation Engine (India)

A reproducible, institutional-grade **Modern Portfolio Theory (MPT)** portfolio construction and out-of-sample evaluation engine built in Python across a diversified **10-asset multi-class Indian investor universe** (equities, mid-caps, US tech, precious metals, sovereign bonds, commercial real estate, and single-stock tilts) benchmarked against **NIFTY 50**.

---

## Problem Statement

Most retail and textbook portfolio notebooks show an impressive Efficient Frontier on historical data—and stop there. In practice, unconstrained Markowitz optimisation often overfits to past winners and fails out-of-sample. This project answers two practical questions:

1. **How much does true multi-asset diversification reduce risk** compared to owning Indian equities alone?
2. **Do optimised weights (`Max-Sharpe`, `Min-Variance`, `Risk-Parity`) actually beat simple `1/N` Equal-Weight and `NIFTY 50` on unseen future data?**

---

## Architecture

```text
data/raw/*.csv (11 aligned OHLCV series: 7 NSE Bhavcopy + 4 Bloomberg)
        │
        ▼
src/data_loader.py     → Inner-join date alignment, volume > 0 filter, Muhurat dedup, simple returns
        │
        ▼
src/portfolio_math.py  → Annualised μ, Σ (252 days), portfolio return, volatility, Sharpe (Rf = 6.5%)
        │
        ▼
src/optimiser.py       → Constrained SLSQP solver: Equal-Weight, Min-Var, Max-Sharpe, Risk-Parity
        │
        ▼
src/evaluator.py       → Frozen 2022–2024 weights tested on unseen 2025–2026 vs. NIFTY 50
        │
        ▼
src/charts.py          → 3 REPORT_DESIGN_SYSTEM.md-compliant publication charts
tests/test_portfolio.py→ 7/7 pytest verification suite (math, constraints, ERC, zero look-ahead)
```

---

## Asset Universe (10 Investable Assets + Benchmark)

Common aligned window: **`2022-05-10` → `2026-12-14`** (`1,126` trading days, `0` missing values)
- **In-Sample (train):** `2022-05-11` → `2024-12-31` (`645` days)
- **Out-of-Sample (unseen test):** `2025-01-01` → `2026-12-14` (`480` days)

| Ticker | Asset Class | Data Source |
| :--- | :--- | :--- |
| `NIFTYBEES` | Indian Large-Cap Equity ETF | NSE Bhavcopy |
| `MID150BEES` | Indian Mid-Cap Equity ETF | NSE Bhavcopy |
| `MON100` | US Nasdaq-100 ETF (INR) | NSE Bhavcopy |
| `GOLDBEES` | Gold ETF | NSE Bhavcopy |
| `SILVERBEES` | Silver ETF | NSE Bhavcopy |
| `LTGILTBEES` | Long G-Sec Sovereign Bond ETF | NSE Bhavcopy |
| `EMBASSY` | Commercial Real Estate REIT | NSE Bhavcopy |
| `RELIANCE`, `TCS`, `SBIN` | Single-Stock Sector Tilts | Bloomberg (split-adjusted) |
| `NIFTY` | Benchmark Index | Bloomberg |

> **Data Quality Note:** `get_corporate_actions` confirmed **0 splits/bonuses** across all 7 NSE Bhavcopy tickers. `EMBASSY` distributes quarterly cash payouts (`adjustmentFactor = 1.0`), so price-only returns slightly understate its total return. `SILVERBEES` had one genuine `-23.2%` commodity move on `2026-02-02` (not a corporate action).

---

## Stack

- **Python 3.13** (`pandas==3.1.2`, `numpy==2.6.0`, `scipy==1.18.1`, `matplotlib==3.11.2`, `pytest==9.2.0`)

---

## Setup & Usage

```bash
cd portfolio-construction-optimisation
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run individual stages
python3 -m src.data_loader
python3 -m src.portfolio_math
python3 -m src.optimiser
python3 -m src.evaluator
python3 -m src.charts

# Run verification tests
python3 -m pytest -v
```

---

## Key Results

### In-Sample (`May 2022 – Dec 2024`, 645 days) vs. Out-of-Sample (`Jan 2025 – Dec 2026`, 480 unseen days)

| Strategy | IS CAGR % | IS Vol % | IS Sharpe | IS Max DD % | OOS CAGR % | OOS Vol % | OOS Sharpe | OOS Max DD % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Equal-Weight (`1/N`)** | 16.11 | 9.79 | 0.91 | -6.29 | **11.92** | 12.31 | 0.45 | -12.95 |
| **Min-Variance** | 9.77 | 3.72 | 0.78 | -2.67 | 6.97 | 3.97 | 0.08 | -4.11 |
| **Max-Sharpe** | **22.01** | 7.65 | **1.79** | -5.34 | 11.35 | 10.35 | **0.46** | -9.22 |
| **Max-Sharpe (35% cap)** | 22.02 | 7.65 | 1.79 | -5.34 | 11.35 | 10.35 | 0.46 | -9.22 |
| **Risk-Parity (ERC)** | 13.33 | 6.25 | 0.99 | -3.92 | 10.34 | 8.34 | 0.44 | -8.82 |
| **NIFTY Benchmark** | 15.81 | 13.01 | 0.69 | -10.93 | 4.97 | 13.58 | -0.05 | -15.56 |

### Core Takeaways
1. **Markowitz overfitting is real:** Unconstrained `Max-Sharpe` put `0.0%` into 6 of 10 assets and posted a **`1.79` in-sample Sharpe**, which fell **74% to `0.46` out-of-sample** (`22.01% → 11.35%` CAGR).
2. **`1/N` Equal-Weight beat `Max-Sharpe` on OOS CAGR** (`11.92%` vs. `11.35%`) with zero optimisation or parameter estimation error.
3. **Risk-Parity delivered smooth diversification:** Balanced all 10 assets by risk contribution (`40.2%` G-Sec, `4.3%–11.5%` everything else) with `8.34%` OOS volatility and `-8.82%` max drawdown.
4. **Multi-asset diversification dominated `NIFTY 50`:** In a choppy `2025–2026` equity regime (`NIFTY` `4.97%` CAGR, `-0.05` Sharpe, `-15.56%` Max DD), **all 4 multi-asset strategies outperformed by a wide margin**.

---

## Visuals

### 1. Multi-Asset Efficient Frontier & Capital Market Line (In-Sample)
![Efficient Frontier](charts/01_efficient_frontier.png)

### 2. Asset Correlation Matrix & Optimal Weight Allocations
![Correlation and Weights](charts/02_weights_and_correlation.png)

### 3. Out-of-Sample Cumulative Growth of ₹100 (`Jan 2025 – Dec 2026`)
![Out-of-Sample Equity Curve](charts/03_oos_equity_curve.png)

---

## Verification

- `python3 -m pytest -v` → **`7 passed in 0.30s`** covering data hygiene, hand-checked 2-asset MPT math, full-investment & long-only constraints, `max_weight` cap, optimality ordering, Equal Risk Contribution balance, and drawdown bounds.

---

## Learnings & Next Steps

- See [LEARNING_LOG.md](LEARNING_LOG.md) for concepts mastered, bugs fixed, and design trade-offs.
- **Natural follow-up (Project 9 — Portfolio Rebalancer):** Add periodic rebalancing (monthly/quarterly), transaction-cost drag, and rolling shrinkage covariance estimation (Ledoit-Wolf).

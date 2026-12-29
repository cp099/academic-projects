# Moving Average Crossover Backtester (Indian Equities, 2016–2026)

A clean, modular, leak-free Python backtesting engine evaluating whether classic **50/200-day Simple Moving Average (SMA) crossovers** ("Golden Cross" / "Death Cross") beat **Buy-and-Hold** on Indian equities after realistic transaction costs.

> **Core Finding:** On Nifty 50 (2016–2026), the classic 50/200 SMA **badly underperformed Buy-and-Hold** (`2.51%` vs. `11.59%` CAGR; `0.27` vs. `0.76` Sharpe) — and even suffered a *worse* max drawdown (`-42.67%` vs. `-38.44%`) because it exited near the March 2020 COVID low and missed the V-shaped recovery. Yet across 4 cross-sector tickers, it **beat `TCS` on Sharpe (`0.55` vs. `0.50`) and cut `TCS` drawdown by >21 percentage points** (`-56.46%` → `-35.09%`).

---

## Architecture

```text
data/*.csv (Bloomberg Terminal export, 2016-01-01 to 2026-12-14)
        │
        ▼
src/data_loader.py   → Normalizes dates, drops hidden duplicates (Diwali Muhurat) & incomplete 2026-12-15 bar
        │
        ▼
src/strategy.py      → Computes Fast/Slow SMAs, shifts signals +1 day (no look-ahead bias), flags +1/-1 trades
        │
        ▼
src/backtester.py    → Vectorized simulation vs. Buy-and-Hold with 10 bps transaction cost per side
        │
        ▼
src/metrics.py       → Total Return, CAGR, Annualized Volatility, Sharpe Ratio, Max Drawdown
        │
        ▼
src/charts.py        → 3 institutional charts (REPORT_DESIGN_SYSTEM.md palette) + cross-ticker table
```

---

## Stack

- **Python 3.13** (`pandas==3.1.2`, `numpy==2.6.0`, `matplotlib==3.11.2`, `pytest==9.2.0`)
- **Data:** Local Bloomberg Terminal daily OHLCV snapshots (`NIFTY`, `RELIANCE`, `TCS`, `SBIN`)

---

## Setup & Usage

```bash
cd moving-average-crossover-backtester
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run individual modules
python3 src/data_loader.py
python3 src/strategy.py
python3 src/backtester.py
python3 src/metrics.py

# Regenerate all 3 charts + cross-ticker robustness table
python3 src/charts.py

# Run automated unit tests
pytest -v
```

---

## Results

### Primary Backtest — NIFTY 50 (`2016-01-01` → `2026-12-14`, ₹1,00,000 start, 10 bps/side)

| Metric | Buy & Hold | 50/200 SMA Crossover |
| :--- | :---: | :---: |
| **Ending Portfolio** | **₹3,25,642** | ₹1,30,559 |
| **Total Return (%)** | **225.64%** | 30.56% |
| **CAGR (%)** | **11.59%** | 2.51% |
| **Volatility (%)** | 16.12% | **11.84%** |
| **Sharpe Ratio (`rf = 0%`)** | **0.76** | 0.27 |
| **Max Drawdown (%)** | **-38.44%** | -42.67% |
| **Total Trades** | 1 | 17 |

### Cross-Ticker Robustness Check (50/200 SMA vs. Buy & Hold, 10 bps/side)

| Ticker | BH CAGR% | SMA CAGR% | BH Sharpe | SMA Sharpe | BH MaxDD% | SMA MaxDD% | Trades |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **NIFTY** | 11.59 | 2.51 | 0.76 | 0.27 | -38.44 | -42.67 | 17 |
| **RELIANCE** | 17.95 | 8.66 | 0.75 | 0.48 | -45.09 | -45.79 | 14 |
| **TCS** | 10.06 | 9.50 | 0.50 | **0.55** | -56.46 | **-35.09** | 11 |
| **SBIN** | 17.31 | 5.46 | 0.65 | 0.34 | -59.49 | **-54.19** | 18 |

---

## Visuals

![NIFTY Price and 50/200 SMA Signals](charts/01_price_signals.png)
![Growth of 1 Lakh and Drawdown](charts/02_equity_and_drawdown.png)
![Parameter Sensitivity Heatmap](charts/03_parameter_heatmap.png)

---

## Key Assumptions & Limitations

1. **Zero look-ahead bias:** Signals computed at day *t* close are executed starting day *t+1* (`signal.shift(1)`).
2. **Transaction costs:** Flat **10 bps (0.10%) per side** to reflect NSE brokerage, STT, and slippage.
3. **Cash yield & risk-free rate:** Uninvested cash earns `0%`, and Sharpe Ratio uses `rf = 0%` (for comparison against Indian T-bill/G-sec yields of ~6–7%, excess Sharpe ratios would be lower).
4. **No out-of-sample split:** In the sensitivity heatmap, only `10/100` (`0.96` Sharpe) beat Buy-and-Hold (`0.76`) out of 16 parameter pairs — highlighting overfitting risk if parameters are picked after seeing full history.
5. **Data hygiene:** Local snapshot excludes the incomplete `2026-12-15` bar (`volume = 0`) and deduplicates the `2022-10-24` Diwali Muhurat evening session.

---

## Learnings

- Caught a hidden same-day duplicate (`2022-10-24` regular + Diwali Muhurat session) that only surfaced after `.normalize()`.
- Learned *why* moving averages lag fast crashes (pure averaging math keeps `SMA_50` elevated during sudden sell-offs).
- Verified through testing why reporting honest negative results and parameter sensitivity heatmaps matters more than curve-fitting a flashy backtest.

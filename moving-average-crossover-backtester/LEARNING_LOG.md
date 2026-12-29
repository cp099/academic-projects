# Learning Log — Moving Average Crossover Backtester

## Concepts Mastered
- **OHLCV time-series hygiene:** Normalizing timezone-aware indices to clean `YYYY-MM-DD` dates, sorting ascending, removing duplicates (`keep="last"`), and excluding incomplete mid-session bars.
- **Hidden market-data quirks:** Discovered `2022-10-24` had two entries in `NIFTY.csv` — the regular `09:15:00` session and the `18:15:00` **Diwali Muhurat Trading** session. Raw `.index.duplicated()` missed it, while `.normalize()` caught it cleanly.
- **Rolling windows & crossover rules:** Fast SMA (`50d`) vs. Slow SMA (`200d`), Golden Cross (`+1`) and Death Cross (`-1`).
- **Look-ahead bias prevention:** Always shifting end-of-day signals forward by 1 day (`signal.shift(1)`) before multiplying by daily returns.
- **Vectorized backtesting with friction:** Applying flat 10 bps/side transaction costs (`abs(trade) * cost_rate`) and compounding daily equity curves.
- **Risk-adjusted performance:** Computing Total Return, CAGR (252 trading days), Annualized Volatility, Sharpe Ratio, and Max Drawdown (`equity / equity.cummax() - 1`).
- **Parameter sensitivity & overfitting awareness:** Testing 16 Fast/Slow SMA combinations on a heatmap showed 15/16 failed to beat Nifty 50 Buy-and-Hold (`0.76` Sharpe), with only `10/100` (`0.96`) outperforming.

## Key Design Decisions
- Used local Bloomberg Terminal daily snapshots (`NIFTY`, `RELIANCE`, `TCS`, `SBIN`, 2016–2026) copied inside `data/` with relative `pathlib.Path` lookups (zero hardcoded local paths, zero unused `yfinance` dependency).
- Pinned exact environment versions in `requirements.txt` (`pandas==3.1.2`, `numpy==2.6.0`, `matplotlib==3.11.2`, `pytest==9.2.0`).
- Styled all 3 charts strictly to `REPORT_DESIGN_SYSTEM.md` (`#1D4E89` navy, `#00A6A6` teal, `#6C7A89` slate, `#B91C1C` crimson).

## Bugs Fixed Along the Way
- Resolved `KeyError` and `NameError` issues while wiring intermediate signal and return columns between `strategy.py`, `backtester.py`, and `metrics.py`.
- Fixed an `IndentationError` in `src/backtester.py` caused by misaligned 8-space indentation in the function body.

## Next Step
- Potential v2 extensions: add an out-of-sample train/test split, compare EMA vs. SMA crossovers, and benchmark uninvested cash at Indian T-bill rates (~6–7%) instead of 0%.

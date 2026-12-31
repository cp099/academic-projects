# Learning Log — Portfolio Construction & Optimisation

## Concepts Mastered
- **Modern Portfolio Theory (MPT):** Why portfolio volatility $\sigma_p = \sqrt{w^T \Sigma w}$ is *lower* than the weighted average of individual asset volatilities when correlations are low (`9.72%` Equal-Weight vol vs. `~17.4%` average single-asset vol).
- **Simple vs. Log Returns:** Using simple returns (`pct_change()`) for portfolio construction because returns add linearly across assets ($R_p = \sum w_i R_i$).
- **Covariance vs. Correlation:** Covariance ($\Sigma = \text{cov}(R) \times 252$) drives portfolio variance math; correlation ($\rho \in [-1, 1]$) makes diversification relationships easy to read visually.
- **Constrained Numerical Optimisation (`scipy.optimize.minimize`, SLSQP):** Translating portfolio goals into objective functions (minimizing volatility, minimizing `-Sharpe`, and minimizing squared Risk-Contribution deviations for Risk-Parity) with equality (`sum(w) == 1`) and bound (`0 <= w <= max_weight`) constraints.
- **In-Sample vs. Out-of-Sample Validation:** Detecting **Markowitz estimation error / overfitting** directly on Indian market data (`Max-Sharpe` Sharpe dropped `1.79 → 0.46` on unseen `2025–2026` data, while simple `1/N` beat it on CAGR: `11.92%` vs. `11.35%`).
- **Automated Quant Testing (`pytest`):** Hand-checking a 2-asset textbook portfolio, testing floating-point tolerance (`-1e-9`) for SLSQP constraints, and verifying Equal Risk Contribution numerically.

## Design Decisions
- **10-asset multi-class Indian universe** (instead of single-sector stocks) to test genuine cross-asset diversification across Large-Cap ETF, Mid-Cap ETF, US Nasdaq-100 ETF (INR), Gold, Silver, Long G-Sec Bonds, Commercial REIT, and 3 single-stock tilts.
- **`LTGILTBEES` instead of `LIQUIDBEES`:** `LIQUIDBEES` trades flat at `₹1,000` (daily dividend units), so price-only returns would falsely look like `0%`.
- **Risk-free rate `6.5%` p.a.:** Aligned with Indian 10-year G-Sec proxy used in Project 7 (HUL DCF).
- **Data source alignment:** Verified `0` splits/bonuses via NSE `get_corporate_actions`; inner-joined all 11 CSVs to `2022-05-10 → 2026-12-14` (`1,126` common trading days) and noted `EMBASSY`'s quarterly cash distributions as a real-world price-only caveat.

## Bugs & Fixes
- **`AttributeError: 'NoneType' object has no attribute 'shape'`** in `src/data_loader.py` — resolved by replacing skeleton `...` placeholders with real `return` statements.
- **`SyntaxError: cannot assign to function call`** in `src/optimiser.py` — replaced math-style `neg_sharpe(w) = ...` with `def neg_sharpe(w): return ...`.
- **`TypeError: unsupported operand type(s) for *: 'NoneType' and 'int'`** in `src/optimiser.py` — added missing `res = minimize(...)` call and unindented `return _check_success(...)` outside `neg_sharpe`.
- **`Ellipsis` printed in `evaluator.py` table** — replaced `...` placeholders in the returned dict with actual scaled metrics (`cagr * 100`, `ann_vol * 100`, `sharpe`, `mdd * 100`).
- **Chart 1 label overlap** (`GOLDBEES`/`NIFTYBEES` and `MID150BEES` on Efficient Frontier curve) — adjusted annotation offsets and visually re-verified all 3 PNGs.
- **`ModuleNotFoundError: No module named 'src'`** running plain `pytest -v` — fixed by invoking `python3 -m pytest -v` so the project root is on `sys.path`.

## Verification Summary
- `python3 -m pytest -v` → **`7 passed in 0.30s`**
- All 3 charts generated under `charts/` using `REPORT_DESIGN_SYSTEM.md` palette (`#1D4E89`, `#00A6A6`, `#6C7A89`, `#B91C1C`) and visually inspected.

## Next Step
- Passed strict `INDUSTRY_AUDIT.md` (`PASS`, 2026-12-31 — `7/7 pytest` passing, zero dead `...` stubs, `Pure Quant (No PDF)` honored) and pushed to `cp099/academic-projects`.
- Ready to publish on LinkedIn and update Portfolio & CV.

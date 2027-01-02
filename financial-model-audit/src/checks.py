from pathlib import Path

import openpyxl

TOLERANCE = 0.5  # ₹0.5 Cr rounding tolerance


def _num(val) -> float:
    return float(val) if isinstance(val, (int, float)) and not isinstance(val, bool) else 0.0


def _read_row(ws, row_idx: int, start_col: int = 2, end_col: int = 11) -> list[float]:
    return [_num(ws.cell(row_idx, c).value) for c in range(start_col, end_col + 1)]


def run_accounting_checks(path: Path) -> list[dict]:
    """Run accounting reconciliation & materiality checks on Screener Data Sheet."""
    if not path.exists():
        raise FileNotFoundError(f"Model not found: {path}")

    wb = openpyxl.load_workbook(path, data_only=False)
    ws = wb["Data Sheet"]
    years = [f"FY{str(ws.cell(16, c).value.year)[-2:]}" for c in range(2, 12)]
    results = []

    def add_check(name: str, diffs: list[float], note: str = ""):
        worst_idx = max(range(len(diffs)), key=lambda i: abs(diffs[i]))
        max_diff = diffs[worst_idx]
        status = "PASS" if abs(max_diff) <= TOLERANCE else "FAIL"
        results.append({
            "check": name,
            "status": status,
            "max_diff_cr": round(max_diff, 2),
            "worst_year": years[worst_idx],
            "note": note,
        })

    # Balance Sheet: Total Liabilities+Equity (R61) vs Total Assets (R66)
    liab_total = _read_row(ws, 61)
    asset_total = _read_row(ws, 66)
    add_check("BS Balance (L+E vs Assets)", [l - a for l, a in zip(liab_total, asset_total)])

    # BS Liabilities footing: R57+R58+R59+R60 vs R61
    l_sum = [sum(_read_row(ws, r)[i] for r in (57, 58, 59, 60)) for i in range(10)]
    add_check("BS Liabilities Footing", [s - t for s, t in zip(l_sum, liab_total)])

    # BS Assets footing: R62+R63+R64+R65 vs R66
    a_sum = [sum(_read_row(ws, r)[i] for r in (62, 63, 64, 65)) for i in range(10)]
    add_check("BS Assets Footing", [s - t for s, t in zip(a_sum, asset_total)])

    # Cash Flow footing: CFO(R82) + CFI(R83) + CFF(R84) vs Net CF(R85)
    cfo, cfi, cff, net_cf = (_read_row(ws, r) for r in (82, 83, 84, 85))
    add_check("CF Footing (CFO+CFI+CFF)", [o + i + f - n for o, i, f, n in zip(cfo, cfi, cff, net_cf)])

    # P&L tie-out: PBT(R28) - Tax(R29) vs reported Net Profit(R30)
    pbt, tax, pat = (_read_row(ws, r) for r in (28, 29, 30))
    add_check(
        "P&L Tie-Out (PBT - Tax vs PAT)",
        [(p - t) - n for p, t, n in zip(pbt, tax, pat)],
        note="Variances reflect JV/associates, minority interest, or exceptional items",
    )

    # Materiality of P&L!M7 / N7 (Other Income hardcoded to 0)
    other_inc_fy26 = _num(ws.cell(25, 11).value)
    pbt_fy26 = _num(ws.cell(28, 11).value)
    oi_pct = (other_inc_fy26 / pbt_fy26 * 100) if pbt_fy26 else 0.0
    results.append({
        "check": "Materiality: Other Income=0 (M7/N7)",
        "status": "FAIL",
        "max_diff_cr": round(-other_inc_fy26, 2),
        "worst_year": "FY26",
        "note": f"Zeroing Other Income omits {oi_pct:.1f}% of FY26 PBT",
    })

    # Sign check: negative operating expense line (Other Expenses R24)
    other_exp = _read_row(ws, 24)
    neg_years = [y for y, v in zip(years, other_exp) if v < 0]
    results.append({
        "check": "Sign Check: Other Expenses >= 0",
        "status": "WARN" if neg_years else "PASS",
        "max_diff_cr": round(min(other_exp), 2),
        "worst_year": years[other_exp.index(min(other_exp))],
        "note": f"Negative in: {', '.join(neg_years)}" if neg_years else "All non-negative",
    })

    return results


if __name__ == "__main__":
    model = Path(__file__).resolve().parent.parent / "data" / "raw" / "NSE COALINDIA.xlsx"
    print(f"Accounting & Materiality Checks — {model.name}\n")
    for r in run_accounting_checks(model):
        print(f"  [{r['status']:4s}] {r['check']:36s} | max_diff={r['max_diff_cr']:>10,.2f} Cr ({r['worst_year']}) {r['note']}")

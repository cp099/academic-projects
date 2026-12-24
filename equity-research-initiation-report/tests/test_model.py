"""Automated validation suite for HCLTECH_Financial_Model.xlsx.

Checks structural integrity, Excel formula errors, 3-statement accounting identities,
independent DCF recalculation, scenario sanity, and Trading Comps peer-median rules.
"""

from pathlib import Path
from statistics import median
import openpyxl
import pytest

MODEL_PATH = Path(__file__).resolve().parents[1] / "model" / "HCLTECH_Financial_Model.xlsx"
EXCEL_ERRORS = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!"}


@pytest.fixture(scope="module")
def wb():
    return openpyxl.load_workbook(MODEL_PATH, data_only=True)


def _compute_dcf(rev0, g, ebit_m, tax, conv, wacc, tg, net_debt, shares):
    pv_fcff = 0.0
    rev = rev0
    fcff = 0.0
    df = 1.0
    for t in range(1, 6):
        rev *= 1 + g
        fcff = rev * ebit_m * (1 - tax) * conv
        df = 1 / ((1 + wacc) ** t)
        pv_fcff += fcff * df
    tv = fcff * (1 + tg) / (wacc - tg)
    ev = pv_fcff + tv * df
    equity = ev - net_debt
    return ev, equity, equity / shares


def test_required_sheets_exist(wb):
    expected = {"Income_Statement", "Balance_Sheet", "Cash_Flow", "DCF", "Comps"}
    assert expected.issubset(set(wb.sheetnames))


def test_no_excel_error_tokens(wb):
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        for row in ws.iter_rows(values_only=False):
            for cell in row:
                if isinstance(cell.value, str):
                    assert cell.value not in EXCEL_ERRORS, (
                        f"Formula error {cell.value} found at {sheet_name}!{cell.coordinate}"
                    )


def test_income_statement_reconciles(wb):
    ws = wb["Income_Statement"]
    for col in range(2, 7):  # FY22–FY26
        sales = ws.cell(4, col).value
        expenses = ws.cell(5, col).value
        other_inc = ws.cell(6, col).value
        dep = ws.cell(7, col).value
        interest = ws.cell(8, col).value
        tax = ws.cell(9, col).value
        ebitda = ws.cell(10, col).value
        ebit = ws.cell(11, col).value
        pbt = ws.cell(12, col).value
        net_profit = ws.cell(13, col).value

        assert ebitda == pytest.approx(sales - expenses, abs=0.01)
        assert ebit == pytest.approx(ebitda - dep, abs=0.01)
        assert pbt == pytest.approx(ebit + other_inc - interest, abs=0.01)
        assert net_profit == pytest.approx(pbt - tax, abs=0.01)


def test_balance_sheet_balances_and_net_debt_exact(wb):
    ws = wb["Balance_Sheet"]
    for col in range(2, 7):  # FY22–FY26
        total_liab_eq = ws.cell(8, col).value
        total_assets = ws.cell(14, col).value
        diff = ws.cell(16, col).value
        borrowings = ws.cell(6, col).value
        cash = ws.cell(18, col).value
        net_debt = ws.cell(19, col).value

        assert total_assets == pytest.approx(total_liab_eq, abs=0.01)
        assert diff == 0, f"Balance check failed in column {col}: {diff}"
        assert net_debt == pytest.approx(borrowings - cash, abs=0.01)


def test_cash_flow_reconciles_and_conversion_healthy(wb):
    cf = wb["Cash_Flow"]
    inc = wb["Income_Statement"]
    for col in range(2, 7):  # FY22–FY26
        cfo = cf.cell(4, col).value
        cfi = cf.cell(5, col).value
        cff = cf.cell(6, col).value
        net_cf = cf.cell(7, col).value
        np_link = cf.cell(9, col).value
        conv = cf.cell(10, col).value

        assert net_cf == pytest.approx(cfo + cfi + cff, abs=0.01)
        assert np_link == pytest.approx(inc.cell(13, col).value, abs=0.01)
        assert conv == pytest.approx(cfo / np_link, abs=1e-4)
        assert 0.8 <= conv <= 2.0


def test_dcf_independent_recalculation_matches_excel(wb):
    ws = wb["DCF"]
    ev_calc, equity_calc, price_calc = _compute_dcf(
        rev0=ws["B4"].value,
        g=ws["B5"].value,
        ebit_m=ws["B6"].value,
        tax=ws["B7"].value,
        conv=ws["B8"].value,
        wacc=ws["B9"].value,
        tg=ws["B10"].value,
        net_debt=ws["B11"].value,
        shares=ws["B12"].value,
    )
    assert ws["B29"].value == pytest.approx(ev_calc, abs=0.05)
    assert ws["B31"].value == pytest.approx(equity_calc, abs=0.05)
    assert ws["B32"].value == pytest.approx(price_calc, abs=0.05)


def test_dcf_scenarios_valid_and_ordered(wb):
    ws = wb["DCF"]
    rev0 = ws["B4"].value
    tax = ws["B7"].value
    conv = ws["B8"].value
    net_debt = ws["B11"].value
    shares = ws["B12"].value

    prices = {}
    for row in (36, 37, 38):
        name = ws.cell(row, 1).value
        g = ws.cell(row, 2).value
        ebit_m = ws.cell(row, 3).value
        wacc = ws.cell(row, 4).value
        tg = ws.cell(row, 5).value
        assert wacc > tg, f"{name} scenario has WACC ({wacc}) <= terminal growth ({tg})"
        _, _, prices[name] = _compute_dcf(rev0, g, ebit_m, tax, conv, wacc, tg, net_debt, shares)

    assert prices["Bear"] < prices["Base"] < prices["Bull"]


def test_comps_peer_median_excludes_hcltech(wb):
    ws = wb["Comps"]
    peer_names = [ws.cell(r, 1).value for r in range(4, 8)]
    assert "HCLTECH" not in peer_names
    assert ws.cell(8, 1).value == "HCLTECH"

    peer_pes = [ws.cell(r, 3).value for r in range(4, 8)]
    assert all(p is not None and p > 0 for p in peer_pes)
    assert ws["C10"].value == pytest.approx(median(peer_pes), abs=1e-4)

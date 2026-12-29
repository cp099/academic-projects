"""Automated audit tests for HINDUNILVR_3Statement_Model.xlsx."""

from pathlib import Path

import openpyxl
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "model" / "HINDUNILVR_3Statement_Model.xlsx"
ERROR_TOKENS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!")


@pytest.fixture(scope="module")
def wb_values():
    assert MODEL_PATH.exists(), f"Missing model workbook: {MODEL_PATH}"
    return openpyxl.load_workbook(MODEL_PATH, data_only=True)


def test_model_file_exists():
    assert MODEL_PATH.exists(), f"Workbook not found at {MODEL_PATH}"


def test_required_tabs_present(wb_values):
    expected = {"Summary", "Model", "Schedules", "Assumptions", "Raw_Data"}
    assert expected.issubset(set(wb_values.sheetnames))


def test_no_excel_error_tokens(wb_values):
    errors = []
    for name in wb_values.sheetnames:
        ws = wb_values[name]
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and any(tok in cell.value for tok in ERROR_TOKENS):
                    errors.append(f"{name}!{cell.coordinate}={cell.value}")
    assert not errors, f"Excel formula errors found: {errors}"


def test_balance_sheet_balances_all_10_years(wb_values):
    ws = wb_values["Model"]
    for col in range(2, 12):  # B..K (FY22A..FY31E)
        year = ws.cell(4, col).value
        check = float(ws.cell(44, col).value)
        assert abs(check) < 1e-4, f"{year} BS Check out of balance: {check}"


def test_summary_check_is_zero(wb_values):
    ws = wb_values["Summary"]
    max_abs_err = float(ws["B14"].value)
    assert abs(max_abs_err) < 1e-4, f"Summary MAX ABS check failed: {max_abs_err}"


def test_historical_revenue_and_pat_match_raw_data(wb_values):
    ws_m = wb_values["Model"]
    ws_r = wb_values["Raw_Data"]
    for col in range(2, 7):  # B..F (FY22A..FY26A)
        year = ws_m.cell(4, col).value
        assert float(ws_m.cell(5, col).value) == pytest.approx(float(ws_r.cell(17, col).value), abs=1e-2), f"{year} Revenue mismatch"
        assert float(ws_m.cell(21, col).value) == pytest.approx(float(ws_r.cell(30, col).value), abs=1e-2), f"{year} PAT mismatch"


def test_schedules_positive_capex_and_dna(wb_values):
    ws = wb_values["Schedules"]
    for col in range(7, 12):  # G..K (FY27E..FY31E)
        year = ws.cell(4, col).value
        assert float(ws.cell(16, col).value) > 0, f"{year} Capex should be positive"
        assert float(ws.cell(17, col).value) > 0, f"{year} D&A should be positive"


def test_all_three_scenarios_balance_and_rank(wb_values):
    ws_a = wb_values["Assumptions"]
    ws_m = wb_values["Model"]

    fy26 = {
        "rev": float(ws_m.cell(5, 6).value),
        "cash": float(ws_m.cell(27, 6).value),
        "rec": float(ws_m.cell(28, 6).value),
        "inv": float(ws_m.cell(29, 6).value),
        "other_oa": float(ws_m.cell(30, 6).value),
        "investments": float(ws_m.cell(31, 6).value),
        "net_block": float(ws_m.cell(32, 6).value),
        "cwip": float(ws_m.cell(33, 6).value),
        "other_liab": float(ws_m.cell(37, 6).value),
        "debt": float(ws_m.cell(38, 6).value),
        "share_cap": float(ws_m.cell(40, 6).value),
        "reserves": float(ws_m.cell(41, 6).value),
    }

    fy31_outputs = {}
    for col_idx, name in [(3, "Bear"), (4, "Base"), (5, "Bull")]:
        rev = fy26["rev"]
        cash = fy26["cash"]
        rec, inv, other_oa = fy26["rec"], fy26["inv"], fy26["other_oa"]
        other_liab = fy26["other_liab"]
        nwc = rec + inv + other_oa - other_liab
        net_block = fy26["net_block"]
        reserves = fy26["reserves"]

        for yr in range(5):
            rev *= 1.0 + float(ws_a.cell(7, col_idx).value)
            raw_mat = rev * float(ws_a.cell(8, col_idx).value)
            opex_pct = sum(float(ws_a.cell(r, col_idx).value) for r in range(8, 14))
            ebitda = rev * (1.0 - opex_pct)
            da = net_block * float(ws_a.cell(14, col_idx).value)
            ebit = ebitda - da
            other_inc = (cash + fy26["investments"]) * float(ws_a.cell(15, col_idx).value)
            interest = fy26["debt"] * float(ws_a.cell(16, col_idx).value)
            pbt = ebit + other_inc - interest
            tax = pbt * float(ws_a.cell(17, col_idx).value)
            pat = pbt - tax
            div = pat * float(ws_a.cell(18, col_idx).value)

            rec = rev * float(ws_a.cell(19, col_idx).value) / 365.0
            inv = raw_mat * float(ws_a.cell(20, col_idx).value) / 365.0
            other_oa = rev * float(ws_a.cell(21, col_idx).value)
            other_liab = rev * float(ws_a.cell(22, col_idx).value)
            new_nwc = rec + inv + other_oa - other_liab
            delta_nwc = new_nwc - nwc
            nwc = new_nwc

            capex = rev * float(ws_a.cell(23, col_idx).value)
            net_block = net_block + capex - da

            cash = cash + (pat + da - delta_nwc) - capex - div
            reserves = reserves + pat - div

            total_assets = cash + rec + inv + other_oa + fy26["investments"] + net_block + fy26["cwip"]
            total_le = other_liab + fy26["debt"] + fy26["share_cap"] + reserves
            assert abs(total_assets - total_le) < 1e-6, f"{name} yr {yr+1} BS imbalance: {total_assets - total_le}"

        fy31_outputs[name] = (rev, ebitda, pat, cash)

    assert fy31_outputs["Bear"][0] < fy31_outputs["Base"][0] < fy31_outputs["Bull"][0]
    assert fy31_outputs["Bear"][1] < fy31_outputs["Base"][1] < fy31_outputs["Bull"][1]
    assert fy31_outputs["Base"][0] == pytest.approx(float(ws_m.cell(5, 11).value), abs=1e-2)
    assert fy31_outputs["Base"][3] == pytest.approx(float(ws_m.cell(27, 11).value), abs=1e-2)

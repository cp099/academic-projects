"""Automated validation tests for HINDUNILVR_DCF_Model.xlsx."""

from pathlib import Path
import pytest
from openpyxl import load_workbook

PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_DIR / "model" / "HINDUNILVR_DCF_Model.xlsx"
SOURCE_PATH = PROJECT_DIR / "data" / "HINDUNILVR_3Statement_Model.xlsx"

EXCEL_ERRORS = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!"}


@pytest.fixture(scope="module")
def wb_val():
    assert MODEL_PATH.exists(), f"Missing model workbook: {MODEL_PATH}"
    return load_workbook(MODEL_PATH, data_only=True)


@pytest.fixture(scope="module")
def wb_form():
    assert MODEL_PATH.exists(), f"Missing model workbook: {MODEL_PATH}"
    return load_workbook(MODEL_PATH, data_only=False)


def test_required_tabs_exist(wb_val):
    assert wb_val.sheetnames == ["Summary", "DCF", "WACC", "Assumptions", "Inputs"]


def test_no_excel_errors_anywhere(wb_val):
    errors = []
    for name in wb_val.sheetnames:
        ws = wb_val[name]
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and any(err in cell.value for err in EXCEL_ERRORS):
                    errors.append(f"{name}!{cell.coordinate}={cell.value}")
    assert not errors, f"Excel errors found: {errors}"


def test_inputs_reconcile_to_project6_source(wb_val):
    assert SOURCE_PATH.exists(), f"Missing Project 6 source workbook: {SOURCE_PATH}"
    src = load_workbook(SOURCE_PATH, data_only=True)["Model"]
    inp = wb_val["Inputs"]
    for col in range(2, 12):
        assert inp.cell(7, col).value == pytest.approx(src.cell(5, col).value, rel=1e-6), f"Revenue mismatch col {col}"
        assert inp.cell(11, col).value == pytest.approx(src.cell(15, col).value, rel=1e-6), f"EBIT mismatch col {col}"
        assert inp.cell(8, col).value == pytest.approx(src.cell(13, col).value, rel=1e-6), f"EBITDA mismatch col {col}"


def test_wacc_weights_and_bounds(wb_val):
    w = wb_val["WACC"]
    assert w["B21"].value == pytest.approx(1.0, abs=1e-6), "WACC weights must sum to 100%"
    assert 0.08 <= w["B23"].value <= 0.14, f"WACC out of expected range: {w['B23'].value}"
    assert w["B8"].value > w["B13"].value, "Cost of Equity should exceed After-Tax Cost of Debt"


def test_fcff_bridge_math_and_formulas(wb_val, wb_form):
    dcf_v, dcf_f = wb_val["DCF"], wb_form["DCF"]
    tax = wb_val["Assumptions"]["B13"].value
    for col in range(2, 7):
        ebit = dcf_v.cell(8, col).value
        da = dcf_v.cell(11, col).value
        capex_cf = dcf_v.cell(12, col).value   # negative
        dnwc_cf = dcf_v.cell(13, col).value    # positive for negative NWC growth
        expected_fcff = ebit * (1 - tax) + da + capex_cf + dnwc_cf
        assert dcf_v.cell(14, col).value == pytest.approx(expected_fcff, abs=0.5)
        assert str(dcf_f.cell(14, col).value).startswith("="), f"FCFF col {col} must be a live formula"


def test_midyear_discount_periods(wb_val):
    dcf = wb_val["DCF"]
    expected = [0.5, 1.5, 2.5, 3.5, 4.5]
    actual = [dcf.cell(17, col).value for col in range(2, 7)]
    assert actual == pytest.approx(expected, abs=1e-6)


def test_ev_to_equity_bridge_and_dual_tv(wb_val):
    dcf = wb_val["DCF"]
    net_debt = wb_val["Inputs"]["F35"].value
    shares = wb_val["Assumptions"]["B8"].value
    for col in (2, 3):
        ev = dcf.cell(23, col).value + dcf.cell(25, col).value
        assert dcf.cell(26, col).value == pytest.approx(ev, abs=1.0)
        eq = ev - net_debt
        assert dcf.cell(29, col).value == pytest.approx(eq, abs=1.0)
        assert dcf.cell(31, col).value == pytest.approx(eq / shares, abs=0.5)
    # Cross-checks must be sane positive numbers
    assert 10.0 <= dcf["B35"].value <= 25.0, "GGM implied exit multiple sanity check"
    assert 0.04 <= dcf["C35"].value <= 0.10, "Exit multiple implied g sanity check"


def test_sensitivity_center_matches_base_case(wb_val):
    dcf = wb_val["DCF"]
    # Allow small rounding diff because table row header uses 10.69% vs unrounded 10.687%
    assert dcf["D42"].value == pytest.approx(dcf["B31"].value, abs=2.0)
    assert dcf["D50"].value == pytest.approx(dcf["C31"].value, abs=2.0)
    # Monotonicity checks: higher g or exit multiple raises implied price
    assert dcf["F42"].value > dcf["B42"].value
    assert dcf["F50"].value > dcf["B50"].value
    # Higher WACC lowers implied price
    assert dcf["D40"].value > dcf["D44"].value
    assert dcf["D48"].value > dcf["D52"].value

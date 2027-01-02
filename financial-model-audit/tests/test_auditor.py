from pathlib import Path

import openpyxl
import pytest

from src.checks import run_accounting_checks
from src.scanner import normalize_formula, scan_workbook

MODEL_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "NSE COALINDIA.xlsx"


def _make_buggy_xlsx(path: Path) -> Path:
    """Create a minimal workbook with known defects for scanner verification."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Model"
    ws["A1"] = "Metric"
    ws["A2"] = "Total"
    ws["B2"] = "=SUM(B3:B4)"
    ws["C2"] = "=SUM(C3:C4)"
    ws["D2"] = "=SUM(D3:D4)"
    ws["E2"] = 999
    ws["B5"] = "=#REF!+10"
    ws["C5"] = "=OFFSET(A1,1,1)"
    ws["B6"] = "=B2*2"
    ws["C6"] = "=C2*2"
    ws["D6"] = "=D2*2"
    ws["E6"] = "=E2+500"
    wb.save(path)
    return path


def test_scanner_catches_error_token(tmp_path):
    wb_path = _make_buggy_xlsx(tmp_path / "buggy.xlsx")
    findings = scan_workbook(wb_path)
    hits = [f for f in findings if f["category"] == "ERROR_TOKEN" and f["cell"] == "B5"]
    assert len(hits) == 1
    assert hits[0]["severity"] == "Critical"


def test_scanner_catches_volatile_function(tmp_path):
    wb_path = _make_buggy_xlsx(tmp_path / "buggy.xlsx")
    findings = scan_workbook(wb_path)
    hits = [f for f in findings if f["category"] == "VOLATILE_FUNC" and f["cell"] == "C5"]
    assert len(hits) == 1


def test_scanner_catches_hardcoded_override(tmp_path):
    wb_path = _make_buggy_xlsx(tmp_path / "buggy.xlsx")
    findings = scan_workbook(wb_path)
    hits = [f for f in findings if f["category"] == "HARDCODE_IN_FORMULA_ROW" and f["cell"] == "E2"]
    assert len(hits) == 1


def test_scanner_catches_inconsistent_formula(tmp_path):
    wb_path = _make_buggy_xlsx(tmp_path / "buggy.xlsx")
    findings = scan_workbook(wb_path)
    hits = [f for f in findings if f["category"] == "INCONSISTENT_FORMULA" and f["cell"] == "E6"]
    assert len(hits) == 1


def test_scanner_raises_on_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        scan_workbook(tmp_path / "does_not_exist.xlsx")


def test_normalize_formula_ignores_cell_coords():
    assert normalize_formula("='Data Sheet'!B17") == normalize_formula("='Data Sheet'!K17")
    assert normalize_formula("=B4*2") != normalize_formula("=B4+500")


@pytest.mark.skipif(not MODEL_PATH.exists(), reason="Target Excel model not present")
def test_real_model_balance_sheet_and_cf_pass():
    checks = {c["check"]: c for c in run_accounting_checks(MODEL_PATH)}
    assert checks["BS Balance (L+E vs Assets)"]["status"] == "PASS"
    assert checks["BS Liabilities Footing"]["status"] == "PASS"
    assert checks["BS Assets Footing"]["status"] == "PASS"
    assert checks["CF Footing (CFO+CFI+CFF)"]["status"] == "PASS"


@pytest.mark.skipif(not MODEL_PATH.exists(), reason="Target Excel model not present")
def test_real_model_flags_other_income_zero():
    findings = scan_workbook(MODEL_PATH)
    m7_hits = [f for f in findings if f["sheet"] == "Profit & Loss" and f["cell"] in ("M7", "N7")]
    assert len(m7_hits) == 2
    assert all(f["category"] == "HARDCODE_IN_FORMULA_ROW" for f in m7_hits)

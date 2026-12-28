"""Automated validation tests for Lupin Ltd Trading Comps Excel workbook."""

from pathlib import Path
import statistics
import openpyxl
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "model" / "LUPIN_Trading_Comps_Model.xlsx"
EXCEL_ERRORS = ("#DIV/0!", "#REF!", "#VALUE!", "#NAME?", "#N/A", "#NUM!")


@pytest.fixture(scope="module")
def workbook():
    assert MODEL_PATH.exists(), f"Missing model workbook: {MODEL_PATH}"
    return openpyxl.load_workbook(MODEL_PATH, data_only=False)


def test_required_sheets_exist(workbook):
    assert "Raw_Data" in workbook.sheetnames
    assert "Comps_Model" in workbook.sheetnames


def test_snapshot_dates_match_across_all_companies(workbook):
    ws = workbook["Raw_Data"]
    dates = [str(ws[f"{col}6"].value) for col in ("B", "C", "D", "E", "F", "G")]
    assert len(set(dates)) == 1, f"Snapshot dates mismatch across companies: {dates}"
    assert dates[0] == "2026-12-28"


def test_no_excel_error_tokens_anywhere(workbook):
    for sheet_name in workbook.sheetnames:
        ws = workbook[sheet_name]
        for row in ws.iter_rows(values_only=True):
            for val in row:
                if isinstance(val, str):
                    for err in EXCEL_ERRORS:
                        assert err not in val, f"Error token {err} found in {sheet_name}: {val}"


def test_lupin_net_profit_is_pat_not_pbt(workbook):
    """Guard against PBT (7,047) vs PAT (5,221) regression caught in Screener check."""
    ws = workbook["Raw_Data"]
    assert float(ws["B23"].value) == pytest.approx(5221.0, abs=1.0)


def test_ev_bridge_formulas_and_identities(workbook):
    ws_r = workbook["Raw_Data"]
    ws_m = workbook["Comps_Model"]
    cols = ["B", "C", "D", "E", "F", "G"]
    for idx, col in enumerate(cols):
        row = 5 + idx
        assert ws_m[f"I{row}"].value == f"=C{row}+D{row}+E{row}+F{row}-G{row}-H{row}"
        mcap = float(ws_r[f"{col}8"].value)
        debt = float(ws_r[f"{col}11"].value or 0)
        pref = float(ws_r[f"{col}12"].value or 0)
        mi = float(ws_r[f"{col}13"].value or 0)
        cash = float(ws_r[f"{col}14"].value or 0)
        st_inv = float(ws_r[f"{col}16"].value or 0)
        ev = mcap + debt + pref + mi - cash - st_inv
        assert ev > 0


def test_peer_statistics_strictly_exclude_lupin(workbook):
    """Verify summary formulas reference rows 15:19 (ex-Lupin) and never row 14."""
    ws = workbook["Comps_Model"]
    for col in ("E", "F", "G", "H"):
        for r in range(21, 27):
            formula = str(ws[f"{col}{r}"].value)
            assert f"{col}15:{col}19" in formula, f"Expected ex-Lupin range in {col}{r}, got {formula}"
            assert "14" not in formula, f"Target LUPIN (row 14) leaked into {col}{r}: {formula}"

    for col in ("B", "C", "D", "E", "F", "G"):
        formula = str(ws[f"{col}37"].value)
        assert f"{col}31:{col}35" in formula, f"Expected ex-Lupin range in {col}37, got {formula}"


def test_implied_share_prices_reconcile(workbook):
    ws = workbook["Raw_Data"]
    lupin_price = float(ws["B7"].value)
    lupin_mcap = float(ws["B8"].value)
    lupin_shares = lupin_mcap / lupin_price
    lupin_net_debt = (
        float(ws["B11"].value or 0)
        + float(ws["B12"].value or 0)
        + float(ws["B13"].value or 0)
        - float(ws["B14"].value or 0)
        - float(ws["B16"].value or 0)
    )
    lupin_ebitda = float(ws["B21"].value)
    lupin_pat = float(ws["B23"].value)

    peer_ev_ebitda = []
    peer_pe = []
    for col in ("C", "D", "E", "F", "G"):
        mcap = float(ws[f"{col}8"].value)
        nd = (
            float(ws[f"{col}11"].value or 0)
            + float(ws[f"{col}12"].value or 0)
            + float(ws[f"{col}13"].value or 0)
            - float(ws[f"{col}14"].value or 0)
            - float(ws[f"{col}16"].value or 0)
        )
        ev = mcap + nd
        peer_ev_ebitda.append(ev / float(ws[f"{col}21"].value))
        peer_pe.append(mcap / float(ws[f"{col}23"].value))

    med_ev_ebitda_price = (lupin_ebitda * statistics.median(peer_ev_ebitda) - lupin_net_debt) / lupin_shares
    med_pe_price = (lupin_pat * statistics.median(peer_pe)) / lupin_shares

    assert med_ev_ebitda_price == pytest.approx(4814.25, rel=1e-3)
    assert med_pe_price == pytest.approx(4692.66, rel=1e-3)


def test_charts_generated():
    charts_dir = PROJECT_ROOT / "charts"
    for fname in (
        "01_multiples_comparison.png",
        "02_margin_vs_multiple.png",
        "03_football_field.png",
    ):
        assert (charts_dir / fname).exists(), f"Missing chart: {fname}"

"""Build the Inputs tab of HINDUNILVR_DCF_Model.xlsx from Project 6's verified 3-statement model.

Usage:
    python3 src/build_inputs.py
"""

from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

PROJECT_DIR = Path(__file__).resolve().parent.parent
SOURCE_PATH = PROJECT_DIR / "data" / "HINDUNILVR_3Statement_Model.xlsx"
OUTPUT_PATH = PROJECT_DIR / "model" / "HINDUNILVR_DCF_Model.xlsx"

# Institutional palette (aligned with REPORT_DESIGN_SYSTEM.md)
NAVY = "1D4E89"
TEAL = "00A6A6"
SOFT_BLUE = "EAF2F8"
LIGHT_GRAY = "F5F7FA"
BORDER_GRAY = "CBD5E1"
WHITE = "FFFFFF"
INPUT_BLUE = "0000FF"     # Wall Street convention: hardcoded inputs
FORMULA_BLACK = "000000"  # Wall Street convention: same-sheet formulas
MUTED_GRAY = "6C7A89"

FONT_NAME = "Helvetica Neue"

thin_gray = Side(border_style="thin", color=BORDER_GRAY)
med_navy = Side(border_style="medium", color=NAVY)
thin_navy = Side(border_style="thin", color=NAVY)
double_bottom = Side(border_style="double", color=NAVY)

HEADER_FILL = PatternFill("solid", fgColor=NAVY)
SECTION_FILL = PatternFill("solid", fgColor=SOFT_BLUE)
ZEBRA_FILL = PatternFill("solid", fgColor=LIGHT_GRAY)
WHITE_FILL = PatternFill("solid", fgColor=WHITE)

NUM_INT = '#,##0;(#,##0);"-"'
NUM_DEC1 = '#,##0.0;(#,##0.0);"-"'
NUM_DEC2 = '#,##0.00;(#,##0.00);"-"'
NUM_PCT = "0.0%"


def read_row_values(ws, row_idx: int, start_col: int = 2, end_col: int = 11) -> list:
    return [ws.cell(row=row_idx, column=c).value for c in range(start_col, end_col + 1)]


def style_banner(ws, title: str, subtitle: str, max_col: int = 11) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c1 = ws.cell(row=1, column=1, value=title)
    c1.font = Font(name=FONT_NAME, size=14, bold=True, color=WHITE)
    c1.fill = HEADER_FILL
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.font = Font(name=FONT_NAME, size=9, italic=True, color=MUTED_GRAY)
    c2.fill = WHITE_FILL
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 18


def style_section(ws, row_idx: int, label: str, max_col: int = 11) -> None:
    ws.cell(row=row_idx, column=1, value=label)
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row_idx, column=col)
        cell.fill = SECTION_FILL
        cell.font = Font(name=FONT_NAME, size=10, bold=True, color=NAVY)
        cell.border = Border(top=thin_navy, bottom=thin_navy)
    ws.cell(row=row_idx, column=1).alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[row_idx].height = 20


def write_data_row(
    ws,
    row_idx: int,
    label: str,
    values: list,
    num_fmt: str = NUM_INT,
    color: str = INPUT_BLUE,
    bold: bool = False,
    zebra: bool = False,
    top_border: bool = False,
    bottom_border: bool = False,
) -> None:
    fill = ZEBRA_FILL if zebra else WHITE_FILL
    b_top = thin_navy if top_border else thin_gray
    b_bot = double_bottom if bottom_border else thin_gray
    lbl = ws.cell(row=row_idx, column=1, value=label)
    lbl.font = Font(name=FONT_NAME, size=10, bold=bold, color=FORMULA_BLACK if bold else "1E293B")
    lbl.fill = fill
    lbl.alignment = Alignment(horizontal="left", vertical="center", indent=1 if not bold else 0)
    lbl.border = Border(top=b_top, bottom=b_bot)

    for i, val in enumerate(values):
        col = 2 + i
        cell = ws.cell(row=row_idx, column=col, value=val)
        cell.font = Font(name=FONT_NAME, size=10, bold=bold, color=color)
        cell.fill = fill
        cell.number_format = num_fmt
        cell.alignment = Alignment(horizontal="right", vertical="center")
        cell.border = Border(top=b_top, bottom=b_bot)
    ws.row_dimensions[row_idx].height = 19


def build_workbook() -> None:
    if not SOURCE_PATH.exists():
        raise FileNotFoundError(
            f"Source workbook not found at {SOURCE_PATH}. "
            "Copy HINDUNILVR_3Statement_Model.xlsx into data/ first."
        )

    src = load_workbook(SOURCE_PATH, data_only=True)
    m = src["Model"]
    s = src["Schedules"]

    years = read_row_values(m, 4)

    # Pull verified values from Project 6 Model & Schedules tabs
    revenue = read_row_values(m, 5)
    ebitda = read_row_values(m, 13)
    da = read_row_values(m, 14)
    ebit = read_row_values(m, 15)
    pbt = read_row_values(m, 18)
    tax_exp = read_row_values(m, 19)
    minority_is = read_row_values(m, 20)
    pat = read_row_values(m, 21)
    shares_cr = read_row_values(m, 23)

    cash_bank = read_row_values(m, 27)
    receivables = read_row_values(m, 28)
    inventory = read_row_values(m, 29)
    other_op_assets = read_row_values(m, 30)
    investments = read_row_values(m, 31)
    net_block = read_row_values(m, 32)
    other_liab = read_row_values(m, 37)
    total_debt = read_row_values(m, 38)

    # CapEx is explicitly modeled in Schedules R16 for FY27E-FY31E (cols G:K)
    capex = [None] * 5 + read_row_values(s, 16, start_col=7, end_col=11)

    wb = Workbook()
    # Create tabs in institutional order (Summary first)
    tab_names = ["Summary", "DCF", "WACC", "Assumptions", "Inputs"]
    ws_summary = wb.active
    ws_summary.title = tab_names[0]
    sheets = {"Summary": ws_summary}
    for name in tab_names[1:]:
        sheets[name] = wb.create_sheet(title=name)

    for name in ["Summary", "DCF", "WACC", "Assumptions"]:
        ws = sheets[name]
        ws.views.sheetView[0].showGridLines = True
        style_banner(
            ws,
            f"HINDUSTAN UNILEVER LTD (NSE: HINDUNILVR) — {name.upper()}",
            "Standalone Institutional DCF Valuation Model | INR ₹ Crores | Consolidated (To be built next)",
            max_col=11,
        )
        ws.column_dimensions["A"].width = 34

    # ------------------------------------------------------------------
    # Populate Inputs Tab
    # ------------------------------------------------------------------
    ws = sheets["Inputs"]
    ws.views.sheetView[0].showGridLines = True
    style_banner(
        ws,
        "HINDUSTAN UNILEVER LTD (NSE: HINDUNILVR) — HISTORICAL & FORECAST INPUTS",
        "Source: Project 6 (data/HINDUNILVR_3Statement_Model.xlsx, Model & Schedules tabs) | ₹ Crores | Blue = Inputs · Black = Formulas",
        max_col=11,
    )

    # Column Headers (Row 4)
    ws.cell(row=4, column=1, value="Line Item (₹ Cr)").alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.cell(row=4, column=1).font = Font(name=FONT_NAME, size=10, bold=True, color=WHITE)
    ws.cell(row=4, column=1).fill = HEADER_FILL
    ws.cell(row=4, column=1).border = Border(top=med_navy, bottom=med_navy)
    for i, yr in enumerate(years):
        c = ws.cell(row=4, column=2 + i, value=yr)
        c.font = Font(name=FONT_NAME, size=10, bold=True, color=WHITE)
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="right", vertical="center")
        c.border = Border(top=med_navy, bottom=med_navy)
    ws.row_dimensions[4].height = 22

    # Section 1: Income Statement Inputs
    style_section(ws, 6, "INCOME STATEMENT INPUTS")
    write_data_row(ws, 7, "Revenue (Sales)", revenue, NUM_INT, INPUT_BLUE, bold=True)
    write_data_row(ws, 8, "EBITDA (Operating Profit)", ebitda, NUM_INT, INPUT_BLUE, zebra=True)
    write_data_row(ws, 9, "EBITDA Margin (%)", [f"=IFERROR({get_column_letter(2+i)}8/{get_column_letter(2+i)}7,0)" for i in range(10)], NUM_PCT, FORMULA_BLACK)
    write_data_row(ws, 10, "Depreciation & Amortization (D&A)", da, NUM_INT, INPUT_BLUE, zebra=True)
    write_data_row(ws, 11, "EBIT", ebit, NUM_INT, INPUT_BLUE, bold=True, top_border=True)
    write_data_row(ws, 12, "EBIT Margin (%)", [f"=IFERROR({get_column_letter(2+i)}11/{get_column_letter(2+i)}7,0)" for i in range(10)], NUM_PCT, FORMULA_BLACK, zebra=True)
    write_data_row(ws, 13, "Profit Before Tax (PBT)", pbt, NUM_INT, INPUT_BLUE)
    write_data_row(ws, 14, "Tax Expense", tax_exp, NUM_INT, INPUT_BLUE, zebra=True)
    write_data_row(
        ws,
        15,
        "Effective Tax Rate (%)",
        [f"=IFERROR(ABS({get_column_letter(2+i)}14)/{get_column_letter(2+i)}13,0)" for i in range(10)],
        NUM_PCT,
        FORMULA_BLACK,
        bold=True,
    )
    write_data_row(ws, 16, "Minority Interest (IS)", minority_is, NUM_INT, INPUT_BLUE, zebra=True)
    write_data_row(ws, 17, "Net Profit (PAT)", pat, NUM_INT, INPUT_BLUE)
    write_data_row(ws, 18, "Adjusted Diluted Shares (Cr)", shares_cr, NUM_DEC2, INPUT_BLUE, zebra=True)

    # Section 2: Working Capital & CapEx Inputs
    style_section(ws, 20, "WORKING CAPITAL & CAPEX INPUTS")
    write_data_row(ws, 21, "Trade Receivables", receivables, NUM_INT, INPUT_BLUE)
    write_data_row(ws, 22, "Inventory", inventory, NUM_INT, INPUT_BLUE, zebra=True)
    write_data_row(ws, 23, "Other Operating Assets", other_op_assets, NUM_INT, INPUT_BLUE)
    write_data_row(ws, 24, "Other Operating Liabilities (incl. Payables)", other_liab, NUM_INT, INPUT_BLUE, zebra=True)
    write_data_row(
        ws,
        25,
        "Net Working Capital (NWC)",
        [f"={get_column_letter(2+i)}21+{get_column_letter(2+i)}22+{get_column_letter(2+i)}23-{get_column_letter(2+i)}24" for i in range(10)],
        NUM_INT,
        FORMULA_BLACK,
        bold=True,
        top_border=True,
    )
    d_nwc_formulas = [None] + [
        f"={get_column_letter(2+i)}25-{get_column_letter(1+i)}25" for i in range(1, 10)
    ]
    write_data_row(ws, 26, "Change in NWC (ΔNWC; negative = cash inflow)", d_nwc_formulas, NUM_DEC1, FORMULA_BLACK, zebra=True)
    write_data_row(ws, 27, "Capital Expenditure (CapEx)", capex, NUM_DEC1, INPUT_BLUE)
    write_data_row(ws, 28, "Net Block (PP&E + Intangibles)", net_block, NUM_INT, INPUT_BLUE, zebra=True)

    # Section 3: Balance Sheet Bridge Inputs
    style_section(ws, 30, "BALANCE SHEET SNAPSHOT (FOR EV → EQUITY BRIDGE)")
    write_data_row(ws, 31, "Cash & Bank Balances", cash_bank, NUM_INT, INPUT_BLUE)
    write_data_row(ws, 32, "Current / Non-Op Investments", investments, NUM_INT, INPUT_BLUE, zebra=True)
    write_data_row(
        ws,
        33,
        "Total Cash & Investments",
        [f"={get_column_letter(2+i)}31+{get_column_letter(2+i)}32" for i in range(10)],
        NUM_INT,
        FORMULA_BLACK,
        bold=True,
    )
    write_data_row(ws, 34, "Total Debt (Borrowings / Leases)", total_debt, NUM_INT, INPUT_BLUE, zebra=True)
    write_data_row(
        ws,
        35,
        "Net Debt (Debt − Cash & Investments)",
        [f"={get_column_letter(2+i)}34-{get_column_letter(2+i)}33" for i in range(10)],
        NUM_INT,
        FORMULA_BLACK,
        bold=True,
        top_border=True,
        bottom_border=True,
    )

    # Footnotes
    ws.cell(row=37, column=1, value="Notes:").font = Font(name=FONT_NAME, size=9, bold=True, color=NAVY)
    notes = [
        "1. Historical FY22A–FY26A CapEx is blank because Screener export reports combined CFI; forecast FY27E–FY31E CapEx comes directly from Project 6 Schedules tab (2.2% of Revenue).",
        "2. FY26A Effective Tax Rate (17.3%) is distorted by one-off Other Income (₹4,923 Cr vs. ₹1,355 Cr in FY25A). Forecast years use normalized 25.5%.",
        "3. Negative ΔNWC means operating liabilities grew faster than operating assets — a cash INFLOW typical of FMCG negative working capital.",
        "4. Color coding: Blue font = hardcoded input pulled from Project 6 | Black font = live Excel formula.",
    ]
    for idx, text in enumerate(notes, start=38):
        ws.cell(row=idx, column=1, value=text).font = Font(name=FONT_NAME, size=8.5, italic=True, color=MUTED_GRAY)

    # Column widths & freeze panes
    ws.column_dimensions["A"].width = 44
    for col in range(2, 12):
        ws.column_dimensions[get_column_letter(col)].width = 13
    ws.freeze_panes = "B5"

    # Page setup for clean PDF/print export
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT_PATH)
    print(f"Saved {OUTPUT_PATH} successfully.")


if __name__ == "__main__":
    build_workbook()

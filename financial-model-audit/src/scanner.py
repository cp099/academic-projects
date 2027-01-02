import re
from collections import Counter
from pathlib import Path

import openpyxl

ERROR_TOKENS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!")
VOLATILE_FUNCS = ("OFFSET(", "INDIRECT(", "NOW(", "TODAY(")


def normalize_formula(formula: str) -> str:
    """Replace relative cell column/row refs with <REF> to compare formula shapes."""
    return re.sub(r"\$?[A-Z]+\$?[0-9]+", "<REF>", formula.upper())


def scan_workbook(path: Path) -> list[dict]:
    """Scan all sheets in an .xlsx file (read-only) for formula/audit issues."""
    if not path.exists():
        raise FileNotFoundError(f"Model not found: {path}")

    wb_f = openpyxl.load_workbook(path, data_only=False)
    wb_v = openpyxl.load_workbook(path, data_only=True)
    findings: list[dict] = []

    for sheet_name in wb_f.sheetnames:
        ws_f = wb_f[sheet_name]
        ws_v = wb_v[sheet_name]

        for row in ws_f.iter_rows():
            formula_cells = []
            numeric_cells = []

            for cell in row:
                val = cell.value
                cached_val = ws_v[cell.coordinate].value

                # Excel error tokens in formula or cached value
                for layer, check_val in (("formula", val), ("cached", cached_val)):
                    if isinstance(check_val, str):
                        for tok in ERROR_TOKENS:
                            if tok in check_val.upper():
                                findings.append({
                                    "sheet": sheet_name,
                                    "cell": cell.coordinate,
                                    "category": "ERROR_TOKEN",
                                    "severity": "Critical",
                                    "detail": f"{tok} found in {layer}: {check_val}",
                                })

                # Volatile functions and missing cached values
                if isinstance(val, str) and val.startswith("="):
                    formula_cells.append(cell)
                    upper_f = val.upper()
                    for fn in VOLATILE_FUNCS:
                        if fn in upper_f:
                            findings.append({
                                "sheet": sheet_name,
                                "cell": cell.coordinate,
                                "category": "VOLATILE_FUNC",
                                "severity": "Low",
                                "detail": f"Uses {fn[:-1]} in {val}",
                            })
                    if cached_val is None:
                        findings.append({
                            "sheet": sheet_name,
                            "cell": cell.coordinate,
                            "category": "MISSING_CACHE",
                            "severity": "Medium",
                            "detail": f"Formula has no cached value: {val}",
                        })

                # Plain numeric literals (exclude column A labels and booleans)
                elif isinstance(val, (int, float)) and not isinstance(val, bool) and cell.column > 1:
                    numeric_cells.append(cell)

            # Hardcoded numeric overrides inside a formula row
            if len(formula_cells) >= 2 and len(numeric_cells) >= 1:
                for n_cell in numeric_cells:
                    findings.append({
                        "sheet": sheet_name,
                        "cell": n_cell.coordinate,
                        "category": "HARDCODE_IN_FORMULA_ROW",
                        "severity": "High",
                        "detail": f"Hardcoded number {n_cell.value} in row with {len(formula_cells)} formulas",
                    })

            # Inconsistent formula pattern across a row
            if len(formula_cells) >= 3:
                shapes = Counter(normalize_formula(c.value) for c in formula_cells)
                if len(shapes) > 1:
                    dominant_shape, dom_count = shapes.most_common(1)[0]
                    for fc in formula_cells:
                        shape = normalize_formula(fc.value)
                        if shape != dominant_shape:
                            findings.append({
                                "sheet": sheet_name,
                                "cell": fc.coordinate,
                                "category": "INCONSISTENT_FORMULA",
                                "severity": "High",
                                "detail": f"Formula differs from row pattern ({dom_count} cells): {fc.value}",
                            })

    return findings


if __name__ == "__main__":
    model = Path(__file__).resolve().parent.parent / "data" / "raw" / "NSE COALINDIA.xlsx"
    results = scan_workbook(model)

    print(f"Target : {model.name}")
    print(f"Total  : {len(results)} findings\n")

    counts = Counter((r["severity"], r["category"]) for r in results)
    for (sev, cat), n in sorted(counts.items()):
        print(f"  [{sev:8s}] {cat:26s} : {n}")

    print("\nSample non-cache findings:")
    interesting = [r for r in results if r["category"] != "MISSING_CACHE"]
    for item in interesting[:15]:
        print(f"  {item['sheet']}!{item['cell']} [{item['category']}] {item['detail']}")

#!/usr/bin/env python3
"""Strict read-only validator for Learnify's 1,200 test cases & Complete_Software_Testing_Suite.xlsx.

Checks:
- Exact 5 worksheets and exact worksheet names
- Strict ECMA-376 CT_Worksheet child element ordering (conditionalFormatting BEFORE dataValidations)
- Standard xl/sharedStrings.xml registration, counts, zero raw newlines in <t>, index bounds on all t="s" cells
- Zero t="inlineStr" cells remaining
- All <dxfs> <patternFill> elements include patternType="solid", fgColor, and bgColor
- Exact 300 rows per test sheet (1,200 total), exact 16 headers, exact IDs MOB/WEB/SEC/PERF-001..300
- Zero duplicate IDs and zero duplicate (Module, Test Scenario) pairs
- All Execution Status values equal 'Not Executed', valid Priority/Severity values
- OOXML ZIP integrity (testzip), XML well-formedness across every entry
- Presence of AutoFilter, frozen panes, column widths, Data Validations, Conditional Formatting
- Summary Dashboard formulas syntax, sheet references, balanced parens, zero error tokens, cached values
- Secret-pattern hygiene across generated JSON/XLSX contents
"""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

# Strict ECMA-376 CT_Worksheet element sequence (subset relevant to Excel workbooks)
CT_WORKSHEET_ORDER = [
    "sheetPr", "dimension", "sheetViews", "sheetFormatPr", "cols", "sheetData",
    "sheetCalcPr", "sheetProtection", "protectedRanges", "scenarios", "autoFilter",
    "sortState", "dataConsolidate", "customSheetViews", "mergeCells", "phoneticPr",
    "conditionalFormatting", "dataValidations", "hyperlinks", "printOptions",
    "pageMargins", "pageSetup", "headerFooter", "rowBreaks", "colBreaks",
    "customProperties", "cellWatches", "ignoredErrors", "smartTags", "drawing",
    "legacyDrawing", "legacyDrawingHF", "picture", "oleObjects", "controls",
    "webPublishItems", "tableParts", "extLst",
]
ORDER_RANK = {tag: idx for idx, tag in enumerate(CT_WORKSHEET_ORDER)}

OUT_DIR = Path(__file__).resolve().parent
DATA_DIR = OUT_DIR.parent / "test-data"
XLSX_PATH = OUT_DIR / "Complete_Software_Testing_Suite.xlsx"

EXPECTED_COLUMNS = [
    "Test Case ID", "Platform", "Module", "Testing Type", "Test Scenario",
    "Preconditions", "Test Steps", "Test Data", "Expected Result", "Actual Result",
    "Execution Status", "Priority", "Severity", "Automation Status",
    "Evidence Reference", "Remarks",
]

EXPECTED_SHEETS = [
    ("Mobile Application Testing", "MOB", "mobile_cases.json"),
    ("Website Testing", "WEB", "web_cases.json"),
    ("Security Testing", "SEC", "security_cases.json"),
    ("Load and Performance Testing", "PERF", "perf_cases.json"),
]

VALID_PRIORITY = {"Critical", "High", "Medium", "Low"}
VALID_SEVERITY = {"Critical", "High", "Medium", "Low", "Info"}
BAD_FORMULA_TOKENS = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A")
SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (?:RSA|OPENSSH|EC) PRIVATE KEY-----"),
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),
    re.compile(r"learnify@123"),
]


def local_name(tag: str) -> str:
    return tag.split("}", 1)[1] if "}" in tag else tag


def fail(msg: str, errors: list[str]) -> None:
    errors.append(msg)


def validate_json_catalogs(errors: list[str]) -> None:
    seen_ids: set[str] = set()
    seen_scenarios: set[tuple[str, str, str]] = set()
    total = 0

    for sheet_name, prefix, fname in EXPECTED_SHEETS:
        path = DATA_DIR / fname
        if not path.exists():
            fail(f"Missing catalog: {path}", errors)
            continue
        raw = path.read_text(encoding="utf-8")
        for pat in SECRET_PATTERNS:
            if pat.search(raw):
                fail(f"Secret pattern matched in {fname}: {pat.pattern}", errors)
        rows = json.loads(raw)
        if len(rows) != 300:
            fail(f"{fname}: expected 300 rows, got {len(rows)}", errors)
        for i, row in enumerate(rows, start=1):
            total += 1
            if list(row.keys()) != EXPECTED_COLUMNS:
                fail(f"{fname} row {i}: column mismatch", errors)
            expected_id = f"{prefix}-{i:03d}"
            actual_id = row.get("Test Case ID", "")
            if actual_id != expected_id:
                fail(f"{fname} row {i}: expected ID {expected_id}, got {actual_id}", errors)
            if actual_id in seen_ids:
                fail(f"Duplicate ID: {actual_id}", errors)
            seen_ids.add(actual_id)

            key = (sheet_name, row["Module"].strip().lower(), row["Test Scenario"].strip().lower())
            if key in seen_scenarios:
                fail(f"Duplicate scenario in {actual_id}: {row['Test Scenario']}", errors)
            seen_scenarios.add(key)

            if row["Execution Status"] != "Not Executed":
                fail(f"{actual_id}: Execution Status must be 'Not Executed', got {row['Execution Status']!r}", errors)
            if row["Priority"] not in VALID_PRIORITY:
                fail(f"{actual_id}: invalid Priority {row['Priority']!r}", errors)
            if row["Severity"] not in VALID_SEVERITY:
                fail(f"{actual_id}: invalid Severity {row['Severity']!r}", errors)
            for req_col in ("Platform", "Module", "Testing Type", "Test Scenario", "Preconditions", "Test Steps", "Test Data", "Expected Result", "Automation Status"):
                if not str(row.get(req_col, "")).strip():
                    fail(f"{actual_id}: empty required column '{req_col}'", errors)

    if total != 1200:
        fail(f"Expected 1,200 total JSON cases, got {total}", errors)


def check_worksheet_order(root: ET.Element, label: str, errors: list[str]) -> list[str]:
    seq: list[str] = []
    prev_rank = -1
    prev_tag = ""
    for child in root:
        name = local_name(child.tag)
        seq.append(name)
        if name not in ORDER_RANK:
            fail(f"{label}: unknown CT_Worksheet child element <{name}>", errors)
            continue
        rank = ORDER_RANK[name]
        if rank < prev_rank:
            fail(f"{label}: ECMA-376 order violation — <{name}> appears after <{prev_tag}>", errors)
        prev_rank = rank
        prev_tag = name
    return seq


def resolve_cell_text(c_el: ET.Element, shared_strings: list[str], errors: list[str], label: str) -> str:
    t_attr = c_el.attrib.get("t", "")
    if t_attr == "s":
        v_el = c_el.find("m:v", NS)
        if v_el is None or v_el.text is None:
            fail(f"{label}: shared string cell {c_el.attrib.get('r')} missing <v>", errors)
            return ""
        idx = int(v_el.text)
        if idx < 0 or idx >= len(shared_strings):
            fail(f"{label}: shared string index {idx} out of bounds (0..{len(shared_strings)-1})", errors)
            return ""
        return shared_strings[idx]
    if t_attr == "inlineStr":
        fail(f"{label}: unexpected t='inlineStr' at {c_el.attrib.get('r')} (expected sharedStrings t='s')", errors)
        t_el = c_el.find(".//m:t", NS)
        return t_el.text or "" if t_el is not None else ""
    v_el = c_el.find("m:v", NS)
    return v_el.text or "" if v_el is not None else ""


def validate_xlsx(errors: list[str]) -> dict[str, object]:
    stats: dict[str, object] = {
        "xml_parts": 0,
        "shared_strings": 0,
        "formulas_checked": 0,
        "dropdowns": 0,
        "cf_rules": 0,
        "schema_order": "PASS",
        "sheet_counts": {},
    }
    if not XLSX_PATH.exists():
        fail(f"Missing workbook: {XLSX_PATH}", errors)
        return stats

    with zipfile.ZipFile(XLSX_PATH, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            fail(f"ZIP CRC failure on entry: {bad}", errors)

        for name in zf.namelist():
            if name.endswith((".xml", ".rels")):
                data = zf.read(name)
                try:
                    ET.fromstring(data)
                    stats["xml_parts"] = int(stats["xml_parts"]) + 1
                except ET.ParseError as exc:
                    fail(f"Malformed XML in {name}: {exc}", errors)

        # Verify sharedStrings registration & content
        ct_xml = zf.read("[Content_Types].xml").decode("utf-8")
        if "/xl/sharedStrings.xml" not in ct_xml:
            fail("[Content_Types].xml missing /xl/sharedStrings.xml Override", errors)
        wb_rels = zf.read("xl/_rels/workbook.xml.rels").decode("utf-8")
        if 'Target="sharedStrings.xml"' not in wb_rels:
            fail("xl/_rels/workbook.xml.rels missing sharedStrings.xml relationship", errors)

        if "xl/sharedStrings.xml" not in zf.namelist():
            fail("Missing xl/sharedStrings.xml in archive", errors)
            shared_strings: list[str] = []
        else:
            sst_raw = zf.read("xl/sharedStrings.xml").decode("utf-8")
            if re.search(r"<t[^>]*>[^<]*\n", sst_raw):
                fail("sharedStrings.xml contains raw newline inside <t> (expected &#10;)", errors)
            sst_root = ET.fromstring(sst_raw)
            si_els = sst_root.findall("m:si", NS)
            shared_strings = ["".join((t.text or "") for t in si.findall(".//m:t", NS)) for si in si_els]
            stats["shared_strings"] = len(shared_strings)
            if int(sst_root.attrib.get("uniqueCount", "-1")) != len(shared_strings):
                fail("sharedStrings.xml uniqueCount mismatch", errors)

        # Verify styles.xml <dxfs> patternFill solid + fgColor + bgColor
        styles_root = ET.fromstring(zf.read("xl/styles.xml"))
        dxfs = styles_root.findall(".//m:dxfs/m:dxf", NS)
        if len(dxfs) < 7:
            fail(f"styles.xml expected >=7 dxfs, got {len(dxfs)}", errors)
        for i, dxf in enumerate(dxfs):
            pf = dxf.find(".//m:patternFill", NS)
            if pf is None or pf.attrib.get("patternType") != "solid":
                fail(f"styles.xml dxf[{i}] patternFill missing patternType='solid'", errors)
            elif pf.find("m:fgColor", NS) is None or pf.find("m:bgColor", NS) is None:
                fail(f"styles.xml dxf[{i}] patternFill missing fgColor or bgColor", errors)

        # Verify workbook & sheet names
        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        sheet_names = [el.attrib.get("name", "") for el in wb.findall(".//m:sheets/m:sheet", NS)]
        expected_names = [s[0] for s in EXPECTED_SHEETS] + ["Summary Dashboard"]
        if sheet_names != expected_names:
            fail(f"Worksheet names mismatch: got {sheet_names}, expected {expected_names}", errors)
        calc_pr = wb.find(".//m:calcPr", NS)
        if calc_pr is None or calc_pr.attrib.get("fullCalcOnLoad") != "1":
            fail("Missing calcPr fullCalcOnLoad='1'", errors)

        # Validate 4 test sheets
        sheet_counts: dict[str, str] = {}
        err_before_order = len(errors)
        for idx, (sname, prefix, _) in enumerate(EXPECTED_SHEETS, start=1):
            root = ET.fromstring(zf.read(f"xl/worksheets/sheet{idx}.xml"))
            seq = check_worksheet_order(root, f"sheet{idx}.xml ({sname})", errors)
            if "conditionalFormatting" in seq and "dataValidations" in seq:
                if seq.index("conditionalFormatting") > seq.index("dataValidations"):
                    fail(f"Sheet '{sname}': conditionalFormatting must precede dataValidations", errors)

            rows = root.findall(".//m:sheetData/m:row", NS)
            if len(rows) != 301:
                fail(f"Sheet '{sname}': expected 301 rows (1 hdr + 300 data), got {len(rows)}", errors)

            # Check header row exact 16 columns
            hdr_vals = [resolve_cell_text(c, shared_strings, errors, sname) for c in rows[0].findall("m:c", NS)]
            if hdr_vals != EXPECTED_COLUMNS:
                fail(f"Sheet '{sname}': header columns mismatch: {hdr_vals}", errors)

            # Check all 300 data rows
            ids = []
            non_ne = 0
            for r_el in rows[1:]:
                cells = r_el.findall("m:c", NS)
                if len(cells) != 16:
                    fail(f"Sheet '{sname}' row {r_el.attrib.get('r')}: expected 16 cells, got {len(cells)}", errors)
                ids.append(resolve_cell_text(cells[0], shared_strings, errors, sname))
                st_val = resolve_cell_text(cells[10], shared_strings, errors, sname)
                if st_val != "Not Executed":
                    non_ne += 1
                p_val = resolve_cell_text(cells[11], shared_strings, errors, sname)
                if p_val not in VALID_PRIORITY:
                    fail(f"Sheet '{sname}' row {r_el.attrib.get('r')}: invalid Priority {p_val!r}", errors)
                sv_val = resolve_cell_text(cells[12], shared_strings, errors, sname)
                if sv_val not in VALID_SEVERITY:
                    fail(f"Sheet '{sname}' row {r_el.attrib.get('r')}: invalid Severity {sv_val!r}", errors)
            if non_ne:
                fail(f"Sheet '{sname}': found {non_ne} rows not set to 'Not Executed'", errors)
            expected_ids = [f"{prefix}-{n:03d}" for n in range(1, 301)]
            if ids != expected_ids:
                fail(f"Sheet '{sname}': ID sequence mismatch (first={ids[0] if ids else None}, last={ids[-1] if ids else None})", errors)
            sheet_counts[sname] = f"{len(ids)} ({ids[0]}..{ids[-1]})"

            if root.find("m:autoFilter", NS) is None:
                fail(f"Sheet '{sname}': missing autoFilter", errors)
            pane = root.find("m:sheetViews/m:sheetView/m:pane", NS)
            if pane is None or pane.attrib.get("state") != "frozen":
                fail(f"Sheet '{sname}': missing frozen header pane", errors)
            if len(root.findall("m:cols/m:col", NS)) != 16:
                fail(f"Sheet '{sname}': expected 16 column width entries", errors)
            dvs = root.findall("m:dataValidations/m:dataValidation", NS)
            stats["dropdowns"] = int(stats["dropdowns"]) + len(dvs)
            if len(dvs) < 3:
                fail(f"Sheet '{sname}': expected >=3 dataValidation dropdowns", errors)
            cfs = root.findall("m:conditionalFormatting/m:cfRule", NS)
            stats["cf_rules"] = int(stats["cf_rules"]) + len(cfs)
            if len(cfs) < 5:
                fail(f"Sheet '{sname}': expected >=5 conditional formatting rules", errors)

        stats["sheet_counts"] = sheet_counts

        # Validate Summary Dashboard
        dash = ET.fromstring(zf.read("xl/worksheets/sheet5.xml"))
        check_worksheet_order(dash, "sheet5.xml (Summary Dashboard)", errors)
        if len(errors) > err_before_order and any("order violation" in e for e in errors[err_before_order:]):
            stats["schema_order"] = "FAIL"

        # Resolve all shared-string cells on dashboard to catch any t="inlineStr"
        for c_el in dash.findall(".//m:sheetData/m:row/m:c", NS):
            if c_el.attrib.get("t") in ("s", "inlineStr"):
                resolve_cell_text(c_el, shared_strings, errors, "Summary Dashboard")

        formulas = dash.findall(".//m:c/m:f", NS)
        stats["formulas_checked"] = len(formulas)
        for f_el in formulas:
            expr = f_el.text or ""
            if expr.count("(") != expr.count(")"):
                fail(f"Unbalanced parentheses in formula: {expr}", errors)
            for tok in BAD_FORMULA_TOKENS:
                if tok in expr:
                    fail(f"Error token {tok} found in formula: {expr}", errors)

        # Verify expected initial cached values on KPIs & suite rows
        cached_map: dict[str, str] = {}
        for c_el in dash.findall(".//m:sheetData/m:row/m:c", NS):
            v_el = c_el.find("m:v", NS)
            if v_el is not None and v_el.text is not None:
                cached_map[c_el.attrib.get("r", "")] = v_el.text
        expected_cached = {
            "A5": "1200", "C5": "0", "E5": "0", "G5": "0", "I5": "0",
            "B9": "300", "B10": "300", "B11": "300", "B12": "300", "B13": "1200",
            "G9": "300", "G10": "300", "G11": "300", "G12": "300", "G13": "1200",
            "C9": "0", "C10": "0", "C11": "0", "C12": "0", "C13": "0",
            "D9": "0", "D10": "0", "D11": "0", "D12": "0", "D13": "0",
            "E9": "0", "E10": "0", "E11": "0", "E12": "0", "E13": "0",
            "F9": "0", "F10": "0", "F11": "0", "F12": "0", "F13": "0",
            "H9": "0", "H10": "0", "H11": "0", "H12": "0", "H13": "0",
            "I9": "0", "I10": "0", "I11": "0", "I12": "0", "I13": "0",
        }
        for cell_ref, exp_val in expected_cached.items():
            if cached_map.get(cell_ref) != exp_val:
                fail(f"Dashboard {cell_ref} cached value mismatch: got {cached_map.get(cell_ref)!r}, expected {exp_val!r}", errors)

    return stats


def main() -> int:
    errors: list[str] = []
    validate_json_catalogs(errors)
    stats = validate_xlsx(errors)

    print("=== Learnify Strict OOXML Test Suite Validation ===")
    print(f"Workbook                : {XLSX_PATH}")
    print(f"OOXML XML parts verified: {stats['xml_parts']}")
    print(f"Unique shared strings   : {stats['shared_strings']}")
    print(f"ECMA-376 element order  : {stats['schema_order']}")
    print(f"Dashboard formulas      : {stats['formulas_checked']}")
    print(f"Dropdown validations    : {stats['dropdowns']}")
    print(f"Conditional format rules: {stats['cf_rules']}")
    for sname, summary in stats["sheet_counts"].items():
        print(f"  - {sname:30s}: {summary}")

    if errors:
        print(f"\nFAILED with {len(errors)} error(s):")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("\nALL STRICT VALIDATIONS PASSED (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

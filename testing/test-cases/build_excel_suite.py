#!/usr/bin/env python3
"""Pure Python standard-library OOXML generator for Complete_Software_Testing_Suite.xlsx.

Generates a strict ECMA-376 / ISO 29500 compliant 5-worksheet Excel workbook with ZERO
third-party dependencies:
1. Mobile Application Testing   (300 cases: MOB-001..MOB-300)
2. Website Testing              (300 cases: WEB-001..WEB-300)
3. Security Testing             (300 cases: SEC-001..SEC-300)
4. Load and Performance Testing (300 cases: PERF-001..PERF-300)
5. Summary Dashboard            (formula-driven KPIs, progress bars, breakdowns)

Key OOXML compatibility guarantees:
- Strict CT_Worksheet child element ordering (conditionalFormatting BEFORE dataValidations).
- Standard deduplicated xl/sharedStrings.xml table (t="s" references).
- Clean XML line-break encoding (&#10;) inside shared string <t> nodes.
- Complete <dxfs> <patternFill patternType="solid"> with both fgColor and bgColor.
- fullCalcOnLoad="1" with accurate precomputed cached values.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import zipfile
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

TESTING_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = TESTING_ROOT / "test-data"
OUT_DIR = Path(__file__).resolve().parent
CSV_DIR = OUT_DIR / "csv_export"
XLSX_PATH = OUT_DIR / "Complete_Software_Testing_Suite.xlsx"

COLUMNS = [
    "Test Case ID",
    "Platform",
    "Module",
    "Testing Type",
    "Test Scenario",
    "Preconditions",
    "Test Steps",
    "Test Data",
    "Expected Result",
    "Actual Result",
    "Execution Status",
    "Priority",
    "Severity",
    "Automation Status",
    "Evidence Reference",
    "Remarks",
]

COL_WIDTHS = [
    13,  # A: Test Case ID
    22,  # B: Platform
    25,  # C: Module
    20,  # D: Testing Type
    46,  # E: Test Scenario
    30,  # F: Preconditions
    42,  # G: Test Steps
    26,  # H: Test Data
    42,  # I: Expected Result
    26,  # J: Actual Result
    17,  # K: Execution Status
    12,  # L: Priority
    12,  # M: Severity
    25,  # N: Automation Status
    24,  # O: Evidence Reference
    34,  # P: Remarks
]

SHEETS_SPEC = [
    ("Mobile Application Testing", "mobile_cases.json", "mobile_300.csv", "2563EB"),
    ("Website Testing", "web_cases.json", "website_300.csv", "7C3AED"),
    ("Security Testing", "security_cases.json", "security_300.csv", "DC2626"),
    ("Load and Performance Testing", "perf_cases.json", "performance_300.csv", "059669"),
]

INVALID_XML_RE = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F]")


def normalize_text(value: str) -> str:
    txt = str(value).replace("\r\n", "\n").replace("\r", "\n")
    return INVALID_XML_RE.sub("", txt)


def xesc(value: str) -> str:
    return escape(normalize_text(value), {'"': "&quot;"})


def xesc_string_xml(value: str) -> str:
    """XML-escape text for <t> inside sharedStrings.xml, encoding line breaks as &#10;."""
    return xesc(value).replace("\n", "&#10;")


class SharedStringsTable:
    """Deduplicated OOXML sharedStrings.xml builder."""

    def __init__(self) -> None:
        self._index_by_text: dict[str, int] = {}
        self._strings: list[str] = []
        self.total_count = 0

    def add(self, text: str) -> int:
        norm = normalize_text(text)
        self.total_count += 1
        idx = self._index_by_text.get(norm)
        if idx is None:
            idx = len(self._strings)
            self._index_by_text[norm] = idx
            self._strings.append(norm)
        return idx

    def to_xml(self) -> str:
        items: list[str] = []
        for s in self._strings:
            preserve = (
                ' xml:space="preserve"'
                if (s.startswith(" ") or s.endswith(" ") or "\n" in s or "\t" in s)
                else ""
            )
            items.append(f"<si><t{preserve}>{xesc_string_xml(s)}</t></si>")
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            f'count="{self.total_count}" uniqueCount="{len(self._strings)}">'
            + "".join(items)
            + "</sst>"
        )


def col_letter(idx_1based: int) -> str:
    res = ""
    n = idx_1based
    while n > 0:
        n, rem = divmod(n - 1, 26)
        res = chr(65 + rem) + res
    return res


def calc_row_height(row: dict[str, str]) -> float:
    max_lines = 1
    for i, col in enumerate(COLUMNS):
        txt = normalize_text(row.get(col, ""))
        if not txt:
            continue
        width = max(COL_WIDTHS[i] - 2, 10)
        lines = 0
        for part in txt.split("\n"):
            lines += max(1, math.ceil(len(part) / width))
        if lines > max_lines:
            max_lines = lines
    return float(min(max(20, max_lines * 14.0 + 6), 120))


def cell_shared(ref: str, text: str, style_id: int, sst: SharedStringsTable) -> str:
    txt = normalize_text(text)
    if txt == "":
        return f'<c r="{ref}" s="{style_id}"/>'
    idx = sst.add(txt)
    return f'<c r="{ref}" s="{style_id}" t="s"><v>{idx}</v></c>'


def cell_formula_num(ref: str, formula: str, cached: int | float, style_id: int) -> str:
    return f'<c r="{ref}" s="{style_id}"><f>{xesc(formula)}</f><v>{cached}</v></c>'


def cell_formula_str(ref: str, formula: str, cached: str, style_id: int) -> str:
    return f'<c r="{ref}" s="{style_id}" t="str"><f>{xesc(formula)}</f><v>{xesc(cached)}</v></c>'


def dxf_entry(font_xml: str, rgb: str) -> str:
    return (
        f"<dxf><font>{font_xml}</font>"
        f'<fill><patternFill patternType="solid">'
        f'<fgColor rgb="{rgb}"/><bgColor rgb="{rgb}"/>'
        f"</patternFill></fill></dxf>"
    )


def build_styles_xml() -> str:
    dxfs = "".join([
        dxf_entry('<b/><color rgb="FF166534"/>', "FFDCFCE7"),  # 0: Passed
        dxf_entry('<b/><color rgb="FF991B1B"/>', "FFFEE2E2"),  # 1: Failed
        dxf_entry('<b/><color rgb="FF92400E"/>', "FFFEF3C7"),  # 2: Blocked
        dxf_entry('<b/><color rgb="FF1E40AF"/>', "FFDBEAFE"),  # 3: In Progress
        dxf_entry('<color rgb="FF475569"/>', "FFF1F5F9"),      # 4: Not Executed
        dxf_entry('<b/><color rgb="FF9A3412"/>', "FFFFEDD5"),  # 5: High Priority/Severity
        dxf_entry('<b/><color rgb="FF7F1D1D"/>', "FFFECACA"),  # 6: Critical Priority/Severity
    ])

    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <numFmts count="2">
    <numFmt numFmtId="164" formatCode="#,##0"/>
    <numFmt numFmtId="165" formatCode="0.0%"/>
  </numFmts>
  <fonts count="11">
    <font><sz val="10"/><color rgb="FF1E293B"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF0F172A"/><name val="Calibri"/></font>
    <font><b/><sz val="16"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><i/><sz val="10"/><color rgb="FF334155"/><name val="Calibri"/></font>
    <font><b/><sz val="9"/><color rgb="FF475569"/><name val="Calibri"/></font>
    <font><b/><sz val="18"/><color rgb="FF0F172A"/><name val="Calibri"/></font>
    <font><b/><sz val="18"/><color rgb="FF2563EB"/><name val="Calibri"/></font>
    <font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><sz val="9"/><color rgb="FF1D4ED8"/><name val="Consolas"/></font>
    <font><b/><sz val="9"/><color rgb="FF1E3A8A"/><name val="Consolas"/></font>
  </fonts>
  <fills count="9">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF0F172A"/><bgColor indexed="64"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF8FAFC"/><bgColor indexed="64"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFE0E7FF"/><bgColor indexed="64"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFE2E8F0"/><bgColor indexed="64"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1E293B"/><bgColor indexed="64"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF3730A3"/><bgColor indexed="64"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFFFBEB"/><bgColor indexed="64"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFCBD5E1"/></left>
      <right style="thin"><color rgb="FFCBD5E1"/></right>
      <top style="thin"><color rgb="FFCBD5E1"/></top>
      <bottom style="thin"><color rgb="FFCBD5E1"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>
  </cellStyleXfs>
  <cellXfs count="27">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="2" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="2" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="3" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment horizontal="left" vertical="center" indent="1"/></xf>
    <xf numFmtId="0" fontId="4" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center" indent="1"/></xf>
    <xf numFmtId="0" fontId="5" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="164" fontId="6" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="165" fontId="7" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="8" fillId="6" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center" indent="1"/></xf>
    <xf numFmtId="0" fontId="1" fillId="7" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="164" fontId="0" fillId="3" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="165" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="165" fontId="0" fillId="3" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="2" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center"/></xf>
    <xf numFmtId="164" fontId="2" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="165" fontId="2" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="9" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center"/></xf>
    <xf numFmtId="0" fontId="10" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center"/></xf>
    <xf numFmtId="0" fontId="0" fillId="8" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center" wrapText="1"/></xf>
  </cellXfs>
  <cellStyles count="1">
    <cellStyle name="Normal" xfId="0" builtinId="0"/>
  </cellStyles>
  <dxfs count="7">{dxfs}</dxfs>
</styleSheet>
"""


def build_test_sheet_xml(rows: list[dict[str, str]], tab_color: str, sst: SharedStringsTable) -> str:
    last_row = len(rows) + 1
    cols_xml = "".join(
        f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>'
        for i, w in enumerate(COL_WIDTHS, start=1)
    )

    data_rows: list[str] = []
    hdr_cells = "".join(
        cell_shared(f"{col_letter(i)}1", name, 1, sst)
        for i, name in enumerate(COLUMNS, start=1)
    )
    data_rows.append(f'<row r="1" ht="30" customHeight="1">{hdr_cells}</row>')

    for r_idx, row in enumerate(rows, start=2):
        stripe = r_idx % 2 == 1
        ht = calc_row_height(row)
        cells: list[str] = []
        for c_idx, col in enumerate(COLUMNS, start=1):
            ref = f"{col_letter(c_idx)}{r_idx}"
            val = row.get(col, "")
            if c_idx == 1:
                sid = 7 if stripe else 6
            elif c_idx in (11, 12, 13):
                sid = 5 if stripe else 4
            else:
                sid = 3 if stripe else 2
            cells.append(cell_shared(ref, val, sid, sst))
        data_rows.append(f'<row r="{r_idx}" ht="{ht:.1f}" customHeight="1">{"".join(cells)}</row>')

    # ECMA-376 strict CT_Worksheet order: conditionalFormatting BEFORE dataValidations!
    cf_xml = (
        f'<conditionalFormatting sqref="K2:K{last_row}">'
        '<cfRule type="cellIs" dxfId="0" priority="1" operator="equal"><formula>"Passed"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="1" priority="2" operator="equal"><formula>"Failed"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="2" priority="3" operator="equal"><formula>"Blocked"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="3" priority="4" operator="equal"><formula>"In Progress"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="4" priority="5" operator="equal"><formula>"Not Executed"</formula></cfRule>'
        '</conditionalFormatting>'
        f'<conditionalFormatting sqref="L2:L{last_row}">'
        '<cfRule type="cellIs" dxfId="6" priority="6" operator="equal"><formula>"Critical"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="5" priority="7" operator="equal"><formula>"High"</formula></cfRule>'
        '</conditionalFormatting>'
        f'<conditionalFormatting sqref="M2:M{last_row}">'
        '<cfRule type="cellIs" dxfId="6" priority="8" operator="equal"><formula>"Critical"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="5" priority="9" operator="equal"><formula>"High"</formula></cfRule>'
        '</conditionalFormatting>'
    )

    dv_xml = (
        '<dataValidations count="3">'
        f'<dataValidation type="list" allowBlank="0" showInputMessage="1" showErrorMessage="1" '
        f'promptTitle="Execution Status" prompt="Select status" sqref="K2:K{last_row}">'
        '<formula1>"Not Executed,In Progress,Passed,Failed,Blocked,Skipped"</formula1>'
        '</dataValidation>'
        f'<dataValidation type="list" allowBlank="0" showInputMessage="1" showErrorMessage="1" '
        f'promptTitle="Priority" prompt="Select priority" sqref="L2:L{last_row}">'
        '<formula1>"Critical,High,Medium,Low"</formula1>'
        '</dataValidation>'
        f'<dataValidation type="list" allowBlank="0" showInputMessage="1" showErrorMessage="1" '
        f'promptTitle="Severity" prompt="Select severity" sqref="M2:M{last_row}">'
        '<formula1>"Critical,High,Medium,Low,Info"</formula1>'
        '</dataValidation>'
        '</dataValidations>'
    )

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetPr><tabColor rgb="FF{tab_color}"/></sheetPr>'
        f'<dimension ref="A1:P{last_row}"/>'
        '<sheetViews><sheetView workbookViewId="0">'
        '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
        '</sheetView></sheetViews>'
        '<sheetFormatPr defaultRowHeight="18"/>'
        f'<cols>{cols_xml}</cols>'
        f'<sheetData>{"".join(data_rows)}</sheetData>'
        f'<autoFilter ref="A1:P{last_row}"/>'
        f'{cf_xml}'
        f'{dv_xml}'
        '<pageMargins left="0.5" right="0.5" top="0.7" bottom="0.7" header="0.3" footer="0.3"/>'
        '</worksheet>'
    )


def build_summary_sheet_xml(suites_data: list[tuple[str, list[dict[str, str]]]], sst: SharedStringsTable) -> str:
    widths = [32, 13, 13, 12, 12, 12, 14, 13, 13, 26]
    cols_xml = "".join(
        f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>'
        for i, w in enumerate(widths, start=1)
    )

    rows_xml: list[str] = []
    merges: list[str] = []

    def add_row(r_num: int, ht: float, cells: list[str]) -> None:
        rows_xml.append(f'<row r="{r_num}" ht="{ht}" customHeight="1">{"".join(cells)}</row>')

    add_row(1, 38, [cell_shared("A1", "Learnify Software Testing Suite — Summary Dashboard", 8, sst)] + [cell_shared(f"{col_letter(c)}1", "", 8, sst) for c in range(2, 11)])
    merges.append("A1:J1")
    add_row(2, 22, [cell_shared("A2", "All counts, pass percentages, and progress indicators are driven by live Excel formulas across 1,200 unique test cases. Initial status: Not Executed.", 9, sst)] + [cell_shared(f"{col_letter(c)}2", "", 9, sst) for c in range(2, 11)])
    merges.append("A2:J2")
    add_row(3, 10, [])

    kpi_defs = [
        ("A", "B", "TOTAL TEST CASES", "SUM(B9:B12)", 1200, 11),
        ("C", "D", "EXECUTED", "SUM(C9:C12)", 0, 11),
        ("E", "F", "PASSED", "SUM(D9:D12)", 0, 11),
        ("G", "H", "FAILED / BLOCKED", "SUM(E9:E12)+SUM(F9:F12)", 0, 11),
        ("I", "J", "PASS RATE", "IFERROR(SUM(D9:D12)/SUM(C9:C12),0)", 0, 12),
    ]
    r4_cells = []
    r5_cells = []
    for c1, c2, lbl, fml, cached, val_style in kpi_defs:
        r4_cells.append(cell_shared(f"{c1}4", lbl, 10, sst))
        r4_cells.append(cell_shared(f"{c2}4", "", 10, sst))
        merges.append(f"{c1}4:{c2}4")
        r5_cells.append(cell_formula_num(f"{c1}5", fml, cached, val_style))
        r5_cells.append(cell_shared(f"{c2}5", "", val_style, sst))
        merges.append(f"{c1}5:{c2}5")
    add_row(4, 20, r4_cells)
    add_row(5, 34, r5_cells)
    add_row(6, 12, [])

    add_row(7, 24, [cell_shared("A7", "1. Suite-Wise Execution Summary", 13, sst)] + [cell_shared(f"{col_letter(c)}7", "", 13, sst) for c in range(2, 11)])
    merges.append("A7:J7")

    hdrs = ["Test Suite Worksheet", "Total", "Executed", "Passed", "Failed", "Blocked", "Not Executed", "Pass %", "Exec %", "Execution Progress"]
    add_row(8, 28, [cell_shared(f"{col_letter(i)}8", h, 14, sst) for i, h in enumerate(hdrs, start=1)])

    for offset, (sname, srows) in enumerate(suites_data):
        r = 9 + offset
        stripe = r % 2 == 0
        ts = 16 if stripe else 15
        ns = 18 if stripe else 17
        ps = 20 if stripe else 19
        q = f"'{sname}'"
        n = len(srows)
        prog_fml = f'REPT("█",ROUND(I{r}*20,0))&REPT("░",20-ROUND(I{r}*20,0))'
        add_row(r, 22, [
            cell_shared(f"A{r}", sname, ts, sst),
            cell_formula_num(f"B{r}", f"COUNTA({q}!A2:A{n+1})", n, ns),
            cell_formula_num(f"C{r}", f"B{r}-G{r}", 0, ns),
            cell_formula_num(f"D{r}", f'COUNTIF({q}!K2:K{n+1},"Passed")', 0, ns),
            cell_formula_num(f"E{r}", f'COUNTIF({q}!K2:K{n+1},"Failed")', 0, ns),
            cell_formula_num(f"F{r}", f'COUNTIF({q}!K2:K{n+1},"Blocked")', 0, ns),
            cell_formula_num(f"G{r}", f'COUNTIF({q}!K2:K{n+1},"Not Executed")', n, ns),
            cell_formula_num(f"H{r}", f"IFERROR(D{r}/C{r},0)", 0, ps),
            cell_formula_num(f"I{r}", f"IFERROR(C{r}/B{r},0)", 0, ps),
            cell_formula_str(f"J{r}", prog_fml, "░" * 20, 24),
        ])

    add_row(13, 24, [
        cell_shared("A13", "TOTAL ALL SUITES", 21, sst),
        cell_formula_num("B13", "SUM(B9:B12)", 1200, 22),
        cell_formula_num("C13", "SUM(C9:C12)", 0, 22),
        cell_formula_num("D13", "SUM(D9:D12)", 0, 22),
        cell_formula_num("E13", "SUM(E9:E12)", 0, 22),
        cell_formula_num("F13", "SUM(F9:F12)", 0, 22),
        cell_formula_num("G13", "SUM(G9:G12)", 1200, 22),
        cell_formula_num("H13", "IFERROR(D13/C13,0)", 0, 23),
        cell_formula_num("I13", "IFERROR(C13/B13,0)", 0, 23),
        cell_formula_str("J13", 'REPT("█",ROUND(I13*20,0))&REPT("░",20-ROUND(I13*20,0))', "░" * 20, 25),
    ])
    add_row(14, 12, [])

    add_row(15, 24, [cell_shared("A15", "2. Priority Breakdown", 13, sst)] + [cell_shared(f"{col_letter(c)}15", "", 13, sst) for c in range(2, 6)] +
                    [cell_shared("F15", "3. Severity Breakdown", 13, sst)] + [cell_shared(f"{col_letter(c)}15", "", 13, sst) for c in range(7, 11)])
    merges.extend(["A15:E15", "F15:J15"])

    add_row(16, 24, [
        cell_shared("A16", "Priority", 14, sst), cell_shared("B16", "Mobile", 14, sst), cell_shared("C16", "Website", 14, sst),
        cell_shared("D16", "Security", 14, sst), cell_shared("E16", "Total", 14, sst),
        cell_shared("F16", "Severity", 14, sst), cell_shared("G16", "Security", 14, sst), cell_shared("H16", "Perf", 14, sst),
        cell_shared("I16", "All Suites", 14, sst), cell_shared("J16", "% Share", 14, sst),
    ])

    priorities = ["Critical", "High", "Medium", "Low"]
    severities = ["Critical", "High", "Medium", "Low", "Info"]

    mob_rows, web_rows, sec_rows, perf_rows = [sd[1] for sd in suites_data]
    mob_p = Counter(x["Priority"] for x in mob_rows)
    web_p = Counter(x["Priority"] for x in web_rows)
    sec_p = Counter(x["Priority"] for x in sec_rows)
    perf_p = Counter(x["Priority"] for x in perf_rows)
    all_s = Counter(x["Severity"] for _, rs in suites_data for x in rs)
    sec_s = Counter(x["Severity"] for x in sec_rows)
    perf_s = Counter(x["Severity"] for x in perf_rows)

    for idx in range(5):
        r = 17 + idx
        stripe = r % 2 == 0
        ts = 16 if stripe else 15
        ns = 18 if stripe else 17
        ps = 20 if stripe else 19
        row_cells: list[str] = []
        if idx < len(priorities):
            p = priorities[idx]
            ptot = mob_p[p] + web_p[p] + sec_p[p] + perf_p[p]
            row_cells.extend([
                cell_shared(f"A{r}", p, ts, sst),
                cell_formula_num(f"B{r}", f"COUNTIF('Mobile Application Testing'!L2:L301,\"{p}\")", mob_p[p], ns),
                cell_formula_num(f"C{r}", f"COUNTIF('Website Testing'!L2:L301,\"{p}\")", web_p[p], ns),
                cell_formula_num(f"D{r}", f"COUNTIF('Security Testing'!L2:L301,\"{p}\")", sec_p[p], ns),
                cell_formula_num(f"E{r}", f"B{r}+C{r}+D{r}+COUNTIF('Load and Performance Testing'!L2:L301,\"{p}\")", ptot, ns),
            ])
        else:
            row_cells.extend([
                cell_shared(f"A{r}", "Total (incl. Perf)", 21, sst),
                cell_formula_num(f"B{r}", "SUM(B17:B20)", 300, 22),
                cell_formula_num(f"C{r}", "SUM(C17:C20)", 300, 22),
                cell_formula_num(f"D{r}", "SUM(D17:D20)", 300, 22),
                cell_formula_num(f"E{r}", "SUM(E17:E20)", 1200, 22),
            ])
        sv = severities[idx]
        stot = all_s[sv]
        sv_fml = (
            f"COUNTIF('Mobile Application Testing'!M2:M301,\"{sv}\")"
            f"+COUNTIF('Website Testing'!M2:M301,\"{sv}\")"
            f"+COUNTIF('Security Testing'!M2:M301,\"{sv}\")"
            f"+COUNTIF('Load and Performance Testing'!M2:M301,\"{sv}\")"
        )
        row_cells.extend([
            cell_shared(f"F{r}", sv, ts, sst),
            cell_formula_num(f"G{r}", f"COUNTIF('Security Testing'!M2:M301,\"{sv}\")", sec_s[sv], ns),
            cell_formula_num(f"H{r}", f"COUNTIF('Load and Performance Testing'!M2:M301,\"{sv}\")", perf_s[sv], ns),
            cell_formula_num(f"I{r}", sv_fml, stot, ns),
            cell_formula_num(f"J{r}", f"IFERROR(I{r}/B13,0)", stot / 1200.0, ps),
        ])
        add_row(r, 20, row_cells)

    add_row(22, 12, [])

    add_row(23, 24, [cell_shared("A23", "4. Category-Wise Breakdown (All Modules Across All 4 Suites)", 13, sst)] + [cell_shared(f"{col_letter(c)}23", "", 13, sst) for c in range(2, 11)])
    merges.append("A23:J23")
    cat_hdrs = ["Module / Category", "Suite", "Total", "Executed", "Passed", "Failed", "Blocked", "Not Exec", "Pass %", "Coverage Share"]
    add_row(24, 24, [cell_shared(f"{col_letter(i)}24", h, 14, sst) for i, h in enumerate(cat_hdrs, start=1)])

    curr_row = 25
    for sname, srows in suites_data:
        short = sname.split()[0]
        q = f"'{sname}'"
        mod_counts = Counter(x["Module"] for x in srows)
        for mod, cnt in mod_counts.items():
            stripe = curr_row % 2 == 0
            ts = 16 if stripe else 15
            ns = 18 if stripe else 17
            ps = 20 if stripe else 19
            safe_mod = mod.replace('"', '""')
            add_row(curr_row, 19, [
                cell_shared(f"A{curr_row}", mod, ts, sst),
                cell_shared(f"B{curr_row}", short, ns, sst),
                cell_formula_num(f"C{curr_row}", f'COUNTIF({q}!C2:C301,"{safe_mod}")', cnt, ns),
                cell_formula_num(f"D{curr_row}", f"C{curr_row}-H{curr_row}", 0, ns),
                cell_formula_num(f"E{curr_row}", f'COUNTIFS({q}!C2:C301,"{safe_mod}",{q}!K2:K301,"Passed")', 0, ns),
                cell_formula_num(f"F{curr_row}", f'COUNTIFS({q}!C2:C301,"{safe_mod}",{q}!K2:K301,"Failed")', 0, ns),
                cell_formula_num(f"G{curr_row}", f'COUNTIFS({q}!C2:C301,"{safe_mod}",{q}!K2:K301,"Blocked")', 0, ns),
                cell_formula_num(f"H{curr_row}", f'COUNTIFS({q}!C2:C301,"{safe_mod}",{q}!K2:K301,"Not Executed")', cnt, ns),
                cell_formula_num(f"I{curr_row}", f"IFERROR(E{curr_row}/D{curr_row},0)", 0, ps),
                cell_formula_num(f"J{curr_row}", f"IFERROR(C{curr_row}/B13,0)", cnt / 1200.0, ps),
            ])
            curr_row += 1

    add_row(curr_row, 22, [
        cell_shared(f"A{curr_row}", "TOTAL MODULES", 21, sst),
        cell_shared(f"B{curr_row}", "All", 22, sst),
        cell_formula_num(f"C{curr_row}", f"SUM(C25:C{curr_row-1})", 1200, 22),
        cell_formula_num(f"D{curr_row}", f"SUM(D25:D{curr_row-1})", 0, 22),
        cell_formula_num(f"E{curr_row}", f"SUM(E25:E{curr_row-1})", 0, 22),
        cell_formula_num(f"F{curr_row}", f"SUM(F25:F{curr_row-1})", 0, 22),
        cell_formula_num(f"G{curr_row}", f"SUM(G25:G{curr_row-1})", 0, 22),
        cell_formula_num(f"H{curr_row}", f"SUM(H25:H{curr_row-1})", 1200, 22),
        cell_formula_num(f"I{curr_row}", f"IFERROR(E{curr_row}/D{curr_row},0)", 0, 23),
        cell_formula_num(f"J{curr_row}", f"SUM(J25:J{curr_row-1})", 1.0, 23),
    ])

    note_row = curr_row + 2
    add_row(note_row, 34, [
        cell_shared(
            f"A{note_row}",
            "Notes: Generated with Python stdlib OOXML (zero installs, strict ECMA-376 ordering, sharedStrings.xml). fullCalcOnLoad=1 recalculates all formulas on open. "
            "No test case has been executed yet; all 1,200 statuses start as 'Not Executed'. "
            "Django source at C:\\Users\\sweth\\Documents\\django\\learnify_backend was inaccessible during read-only inspection; Django-internal checks are marked pending access.",
            26,
            sst,
        )
    ] + [cell_shared(f"{col_letter(c)}{note_row}", "", 26, sst) for c in range(2, 11)])
    merges.append(f"A{note_row}:J{note_row}")

    merge_xml = f'<mergeCells count="{len(merges)}">' + "".join(f'<mergeCell ref="{m}"/>' for m in merges) + "</mergeCells>"

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<sheetPr><tabColor rgb="FF3730A3"/></sheetPr>'
        f'<dimension ref="A1:J{note_row}"/>'
        '<sheetViews><sheetView tabSelected="1" workbookViewId="0"/></sheetViews>'
        '<sheetFormatPr defaultRowHeight="18"/>'
        f'<cols>{cols_xml}</cols>'
        f'<sheetData>{"".join(rows_xml)}</sheetData>'
        f'{merge_xml}'
        '<pageMargins left="0.5" right="0.5" top="0.6" bottom="0.6" header="0.3" footer="0.3"/>'
        '</worksheet>'
    )


def write_csv_export(csv_name: str, rows: list[dict[str, str]]) -> None:
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    path = CSV_DIR / csv_name
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in COLUMNS})
    print(f"Wrote CSV ({len(rows)} rows) -> {path.name}")


def build_workbook(write_csv: bool = True) -> None:
    sst = SharedStringsTable()
    suites_data: list[tuple[str, list[dict[str, str]]]] = []
    sheet_xmls: list[str] = []

    for sheet_name, json_name, csv_name, tab_color in SHEETS_SPEC:
        src = DATA_DIR / json_name
        rows = json.loads(src.read_text(encoding="utf-8"))
        if len(rows) != 300:
            raise SystemExit(f"ERROR: {json_name} has {len(rows)} rows (expected 300)")
        suites_data.append((sheet_name, rows))
        sheet_xmls.append(build_test_sheet_xml(rows, tab_color, sst))
        if write_csv:
            write_csv_export(csv_name, rows)

    summary_name = "Summary Dashboard"
    sheet_xmls.append(build_summary_sheet_xml(suites_data, sst))
    all_sheet_names = [s[0] for s in SHEETS_SPEC] + [summary_name]

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
        + "".join(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            for i in range(1, 6)
        )
        + '</Types>'
    )

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        '</Relationships>'
    )

    wb_sheets = "".join(
        f'<sheet name="{xesc(name)}" sheetId="{i}" r:id="rId{i}"/>'
        for i, name in enumerate(all_sheet_names, start=1)
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<sheets>{wb_sheets}</sheets>'
        '<calcPr calcId="191029" fullCalcOnLoad="1"/>'
        '</workbook>'
    )

    wb_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
            for i in range(1, 6)
        )
        + '<Relationship Id="rId6" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        + '<Relationship Id="rId7" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>'
        + '</Relationships>'
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(XLSX_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types.encode("utf-8"))
        zf.writestr("_rels/.rels", root_rels.encode("utf-8"))
        zf.writestr("xl/workbook.xml", workbook_xml.encode("utf-8"))
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels.encode("utf-8"))
        zf.writestr("xl/styles.xml", build_styles_xml().encode("utf-8"))
        zf.writestr("xl/sharedStrings.xml", sst.to_xml().encode("utf-8"))
        for i, sxml in enumerate(sheet_xmls, start=1):
            zf.writestr(f"xl/worksheets/sheet{i}.xml", sxml.encode("utf-8"))

    size_kb = XLSX_PATH.stat().st_size / 1024
    print(f"Created {XLSX_PATH} ({size_kb:.1f} KB, 5 worksheets, 1,200 test cases, {len(sst._strings)} unique shared strings)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Complete_Software_Testing_Suite.xlsx")
    parser.add_argument("--no-csv", action="store_true", help="Do not rewrite CSV export files")
    args = parser.parse_args()
    build_workbook(write_csv=not args.no_csv)


if __name__ == "__main__":
    main()

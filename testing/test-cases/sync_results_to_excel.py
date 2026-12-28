#!/usr/bin/env python3
"""Sync genuine test execution results into a SEPARATE working Excel workbook copy.

Strict protection:
- NEVER modifies Complete_Software_Testing_Suite.xlsx (the clean Not Executed master).
- Reads the 4 canonical JSON catalogs, applies matching results by Test Case ID from
  a normalized results JSON file, and writes a separate strict-ECMA-376 OOXML workbook
  using build_excel_suite.py's exact styling, sharedStrings.xml, dropdowns, CF rules,
  and live Summary Dashboard formulas with updated cached values.
- NEVER fabricates results. Any test case without an entry in results JSON stays Not Executed.

Expected results JSON format:
{
  "source": "playwright-mocked | espresso | staging-api | manual",
  "is_synthetic_fixture": false,
  "results": [
    {
      "test_case_id": "WEB-001",
      "execution_status": "Passed",
      "actual_result": "Redirected to /login cleanly.",
      "evidence_reference": "testing/website/reports/junit.xml",
      "remarks": "Executed on Chromium"
    }
  ]
}
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

TEST_CASES_DIR = Path(__file__).resolve().parent
TESTING_ROOT = TEST_CASES_DIR.parent
DATA_DIR = TESTING_ROOT / "test-data"
MASTER_XLSX = TEST_CASES_DIR / "Complete_Software_Testing_Suite.xlsx"

sys.path.insert(0, str(TEST_CASES_DIR))
import build_excel_suite as bes  # noqa: E402

VALID_STATUSES = {"Not Executed", "In Progress", "Passed", "Failed", "Blocked", "Skipped"}


def _rebuild_summary_with_live_cache(suites_data: list[tuple[str, list[dict[str, str]]]], sst: bes.SharedStringsTable) -> str:
    """Reuses Summary Dashboard builder and updates cached <v> values to reflect synced statuses."""
    xml = bes.build_summary_sheet_xml(suites_data, sst)
    import xml.etree.ElementTree as ET

    ET.register_namespace("", "http://schemas.openxmlformats.org/spreadsheetml/2006/main")
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    root = ET.fromstring(xml)

    # Precompute suite-level counts
    suite_stats = []
    for sname, srows in suites_data:
        c = Counter(r["Execution Status"] for r in srows)
        ne = c["Not Executed"]
        passed = c["Passed"]
        failed = c["Failed"]
        blocked = c["Blocked"]
        executed = len(srows) - ne
        pass_pct = (passed / executed) if executed else 0.0
        exec_pct = (executed / len(srows)) if srows else 0.0
        filled = round(exec_pct * 20)
        bar = "█" * filled + "░" * (20 - filled)
        suite_stats.append((len(srows), executed, passed, failed, blocked, ne, pass_pct, exec_pct, bar))

    tot_all = sum(x[0] for x in suite_stats)
    tot_exec = sum(x[1] for x in suite_stats)
    tot_pass = sum(x[2] for x in suite_stats)
    tot_fail = sum(x[3] for x in suite_stats)
    tot_blk = sum(x[4] for x in suite_stats)
    tot_ne = sum(x[5] for x in suite_stats)
    tot_pass_pct = (tot_pass / tot_exec) if tot_exec else 0.0
    tot_exec_pct = (tot_exec / tot_all) if tot_all else 0.0
    tot_bar = "█" * round(tot_exec_pct * 20) + "░" * (20 - round(tot_exec_pct * 20))

    overrides: dict[str, str] = {
        "A5": str(tot_all),
        "C5": str(tot_exec),
        "E5": str(tot_pass),
        "G5": str(tot_fail + tot_blk),
        "I5": f"{tot_pass_pct:.6f}".rstrip("0").rstrip(".") or "0",
        "B13": str(tot_all),
        "C13": str(tot_exec),
        "D13": str(tot_pass),
        "E13": str(tot_fail),
        "F13": str(tot_blk),
        "G13": str(tot_ne),
        "H13": f"{tot_pass_pct:.6f}".rstrip("0").rstrip(".") or "0",
        "I13": f"{tot_exec_pct:.6f}".rstrip("0").rstrip(".") or "0",
        "J13": tot_bar,
    }
    for i, st in enumerate(suite_stats):
        r = 9 + i
        overrides[f"B{r}"] = str(st[0])
        overrides[f"C{r}"] = str(st[1])
        overrides[f"D{r}"] = str(st[2])
        overrides[f"E{r}"] = str(st[3])
        overrides[f"F{r}"] = str(st[4])
        overrides[f"G{r}"] = str(st[5])
        overrides[f"H{r}"] = f"{st[6]:.6f}".rstrip("0").rstrip(".") or "0"
        overrides[f"I{r}"] = f"{st[7]:.6f}".rstrip("0").rstrip(".") or "0"
        overrides[f"J{r}"] = st[8]

    # Module breakdown rows starting row 25
    curr_r = 25
    mt_exec = mt_pass = mt_fail = mt_blk = mt_ne = 0
    for _, srows in suites_data:
        mods = list(dict.fromkeys(x["Module"] for x in srows))
        for m in mods:
            mrows = [x for x in srows if x["Module"] == m]
            mc = Counter(x["Execution Status"] for x in mrows)
            mne = mc["Not Executed"]
            mp = mc["Passed"]
            mf = mc["Failed"]
            mb = mc["Blocked"]
            mexec = len(mrows) - mne
            mpp = (mp / mexec) if mexec else 0.0
            overrides[f"D{curr_r}"] = str(mexec)
            overrides[f"E{curr_r}"] = str(mp)
            overrides[f"F{curr_r}"] = str(mf)
            overrides[f"G{curr_r}"] = str(mb)
            overrides[f"H{curr_r}"] = str(mne)
            overrides[f"I{curr_r}"] = f"{mpp:.6f}".rstrip("0").rstrip(".") or "0"
            mt_exec += mexec
            mt_pass += mp
            mt_fail += mf
            mt_blk += mb
            mt_ne += mne
            curr_r += 1
    overrides[f"D{curr_r}"] = str(mt_exec)
    overrides[f"E{curr_r}"] = str(mt_pass)
    overrides[f"F{curr_r}"] = str(mt_fail)
    overrides[f"G{curr_r}"] = str(mt_blk)
    overrides[f"H{curr_r}"] = str(mt_ne)
    mt_pp = (mt_pass / mt_exec) if mt_exec else 0.0
    overrides[f"I{curr_r}"] = f"{mt_pp:.6f}".rstrip("0").rstrip(".") or "0"

    for c_el in root.findall(".//m:sheetData/m:row/m:c", ns):
        ref = c_el.attrib.get("r", "")
        if ref in overrides:
            v_el = c_el.find("m:v", ns)
            if v_el is not None:
                v_el.text = overrides[ref]

    return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + ET.tostring(root, encoding="unicode")


def sync_results(results_path: Path, output_path: Path) -> dict[str, int]:
    if output_path.resolve() == MASTER_XLSX.resolve():
        raise SystemExit("REFUSED: Cannot overwrite master Complete_Software_Testing_Suite.xlsx. Choose a separate working output path.")

    payload = json.loads(results_path.read_text(encoding="utf-8-sig"))
    by_id: dict[str, dict[str, str]] = {}
    for entry in payload.get("results", []):
        tid = str(entry.get("test_case_id", "")).strip()
        status = str(entry.get("execution_status", "")).strip()
        if not tid:
            continue
        if status not in VALID_STATUSES:
            raise SystemExit(f"ERROR: Invalid execution_status '{status}' for {tid}")
        by_id[tid] = entry

    sst = bes.SharedStringsTable()
    suites_data: list[tuple[str, list[dict[str, str]]]] = []
    sheet_xmls: list[str] = []
    updated_count = 0

    for sheet_name, json_name, _, tab_color in bes.SHEETS_SPEC:
        rows = json.loads((DATA_DIR / json_name).read_text(encoding="utf-8"))
        for row in rows:
            tid = row["Test Case ID"]
            if tid in by_id:
                res = by_id[tid]
                row["Execution Status"] = str(res["execution_status"]).strip()
                if "actual_result" in res:
                    row["Actual Result"] = str(res["actual_result"])
                if "evidence_reference" in res:
                    row["Evidence Reference"] = str(res["evidence_reference"])
                if "remarks" in res and res["remarks"]:
                    existing = row.get("Remarks", "")
                    note = str(res["remarks"])
                    row["Remarks"] = f"{existing} | {note}" if existing else note
                updated_count += 1
        suites_data.append((sheet_name, rows))
        sheet_xmls.append(bes.build_test_sheet_xml(rows, tab_color, sst))

    sheet_xmls.append(_rebuild_summary_with_live_cache(suites_data, sst))
    all_sheet_names = [s[0] for s in bes.SHEETS_SPEC] + ["Summary Dashboard"]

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
        f'<sheet name="{bes.xesc(name)}" sheetId="{i}" r:id="rId{i}"/>'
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

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types.encode("utf-8"))
        zf.writestr("_rels/.rels", root_rels.encode("utf-8"))
        zf.writestr("xl/workbook.xml", workbook_xml.encode("utf-8"))
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels.encode("utf-8"))
        zf.writestr("xl/styles.xml", bes.build_styles_xml().encode("utf-8"))
        zf.writestr("xl/sharedStrings.xml", sst.to_xml().encode("utf-8"))
        for i, sxml in enumerate(sheet_xmls, start=1):
            zf.writestr(f"xl/worksheets/sheet{i}.xml", sxml.encode("utf-8"))

    counts = Counter(r["Execution Status"] for _, rs in suites_data for r in rs)
    print(f"Synced {updated_count} result(s) -> {output_path} | Totals: {dict(counts)}")
    return {"updated": updated_count, **dict(counts)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync test results into a separate working Excel workbook")
    parser.add_argument("--results", required=True, help="Normalized results JSON file")
    parser.add_argument("--output", required=True, help="Output working .xlsx path (must NOT be master)")
    args = parser.parse_args()
    sync_results(Path(args.results), Path(args.output))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Read-only coverage audit reconciling all 1,200 test cases against actual QA assets.

Outputs testing/documentation/coverage_audit_summary.json and prints exact stats.
Never modifies test catalogs, Excel master workbook, or application files.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

TESTING_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = TESTING_ROOT / "test-data"
WEB_TESTS_DIR = TESTING_ROOT / "website" / "tests"
MOBILE_PAGES_DIR = TESTING_ROOT / "mobile" / "pages"
SEC_REPORTS_DIR = TESTING_ROOT / "security" / "reports"
PERF_SCENARIOS_DIR = TESTING_ROOT / "performance" / "scenarios"
OUT_PATH = Path(__file__).resolve().parent / "coverage_audit_summary.json"


def find_playwright_ids() -> set[str]:
    ids: set[str] = set()
    pat = re.compile(r"\bWEB-\d{3}\b")
    for f in WEB_TESTS_DIR.glob("*.spec.ts"):
        txt = f.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"test\(['\"]([^'\"]+)['\"]", txt):
            ids.update(pat.findall(m.group(1)))
    return ids


def main() -> int:
    pw_ids = find_playwright_ids()
    suite_files = [
        ("Mobile Application Testing", "mobile_cases.json"),
        ("Website Testing", "web_cases.json"),
        ("Security Testing", "security_cases.json"),
        ("Load and Performance Testing", "perf_cases.json"),
    ]
    suites_out = []
    grand_total = 0
    grand_not_exec = 0

    for sname, fname in suite_files:
        rows = json.loads((DATA_DIR / fname).read_text(encoding="utf-8"))
        auto_cnt = Counter(r["Automation Status"] for r in rows)
        status_cnt = Counter(r["Execution Status"] for r in rows)
        grand_total += len(rows)
        grand_not_exec += status_cnt["Not Executed"]
        suites_out.append({
            "suite": sname,
            "total": len(rows),
            "not_executed": status_cnt["Not Executed"],
            "automation_breakdown": dict(auto_cnt),
        })

    sec_ran = (SEC_REPORTS_DIR / "security_static_summary.json").exists()
    mob_report_path = TESTING_ROOT / "mobile" / "reports" / "mobile_static_audit.json"
    mob_status = "Not Executed"
    if mob_report_path.exists():
        mob_status = str(json.loads(mob_report_path.read_text(encoding="utf-8")).get("status", "Executed"))
    bundle_report_path = TESTING_ROOT / "performance" / "reports" / "web_bundle_audit.json"
    bundle_status = "Not Executed"
    if bundle_report_path.exists():
        bundle_status = str(json.loads(bundle_report_path.read_text(encoding="utf-8")).get("status", "Executed"))
    pw_count = sum(
        len(re.findall(r"^\s*test\(", f.read_text(encoding="utf-8"), re.M))
        for f in WEB_TESTS_DIR.glob("*.spec.ts")
    )
    k6_count = len(list(PERF_SCENARIOS_DIR.glob("*.js")))
    mob_poms = len(list(MOBILE_PAGES_DIR.glob("*.java")))

    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_test_cases": grand_total,
        "master_excel_not_executed": grand_not_exec,
        "implemented_assets": {
            "playwright_spec_files": len(list(WEB_TESTS_DIR.glob("*.spec.ts"))),
            "playwright_test_blocks": pw_count,
            "playwright_mapped_web_ids": sorted(pw_ids),
            "playwright_mapped_id_count": len(pw_ids),
            "mobile_pom_templates": mob_poms,
            "k6_scenario_files": k6_count,
            "ci_workflow_templates": len(list((TESTING_ROOT / "ci" / "workflows").glob("*.yml"))),
            "static_security_status": "Executed" if sec_ran else "Not Executed",
            "mobile_static_status": mob_status,
            "web_bundle_audit_status": bundle_status,
        },
        "suites": suites_out,
    }
    OUT_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print("=== Learnify QA Coverage Audit ===")
    print(f"Total catalog test cases   : {grand_total} (Master Excel Not Executed: {grand_not_exec})")
    print(f"Playwright test() blocks   : {pw_count} across {summary['implemented_assets']['playwright_spec_files']} specs (covers {len(pw_ids)} explicit WEB-IDs)")
    print(f"Mobile POM templates       : {mob_poms}")
    print(f"k6 performance scenarios   : {k6_count}")
    print(f"CI workflow templates      : {summary['implemented_assets']['ci_workflow_templates']}")
    print(f"Static security status     : {summary['implemented_assets']['static_security_status']}")
    print(f"Mobile static status       : {mob_status}")
    print(f"Web bundle audit status    : {bundle_status}")
    print(f"Summary JSON               : {OUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

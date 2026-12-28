#!/usr/bin/env python3
"""Merge genuine execution results from Playwright, static security, and static bundle audits.

Produces a single normalized results JSON consumable by sync_results_to_excel.py.
- NEVER fabricates results.
- Strictly marks Playwright tests as mocked Chromium evidence (not live backend verification).
- Strictly marks static security/perf checks as read-only static evidence.
- Preserves any test case without genuine evidence as omitted (stays Not Executed in Excel).
"""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"C:\xampp\htdocs\Learnify\testing")
PW_JSON = ROOT / "website" / "reports" / "results.json"
SEC_STATIC_JSON = ROOT / "security" / "reports" / "static_sec_results.json"
PERF_STATIC_JSON = ROOT / "performance" / "reports" / "static_perf_results.json"
MOB_LIVE_JSON = ROOT / "mobile" / "reports" / "live_device_batch1.json"
MOB_ADMIN_JSON = ROOT / "mobile" / "reports" / "live_device_admin_batch2.json"
MOB_ADMIN_B3_JSON = ROOT / "mobile" / "reports" / "live_device_admin_batch3.json"
MOB_STUDENT_B4_JSON = ROOT / "mobile" / "reports" / "live_device_student_batch4.json"
MOB_STAFF_B5_JSON = ROOT / "mobile" / "reports" / "live_device_staff_batch5.json"
MOB_LIVE_B6_JSON = ROOT / "mobile" / "reports" / "live_device_batch6.json"
MOB_STATIC_B7_JSON = ROOT / "mobile" / "reports" / "mobile_static_and_blocked_batch7.json"
SEC_BATCH8_JSON = ROOT / "security" / "reports" / "static_and_blocked_sec_batch8.json"
PERF_BATCH8_JSON = ROOT / "performance" / "reports" / "static_and_blocked_perf_batch8.json"
OUT_JSON = ROOT / "documentation" / "report_generator" / "output" / "merged_execution_results.json"

ID_RE = re.compile(r"\bWEB-\d{3}\b")


def _extract_pw_specs(node: dict, out: list[dict]) -> None:
    for spec in node.get("specs", []):
        title = spec.get("title", "")
        ids = ID_RE.findall(title)
        if not ids:
            continue
        tests = spec.get("tests", [])
        if not tests:
            continue
        results = tests[0].get("results", [])
        if not results:
            continue
        last = results[-1]
        raw_status = last.get("status", "skipped")
        duration_ms = last.get("duration", 0)
        if raw_status == "passed":
            status = "Passed"
            actual = f"Passed in Chromium safe mock mode ({duration_ms} ms): {title}"
        elif raw_status == "skipped":
            status = "Skipped"
            actual = f"Skipped in Chromium-only run: {title}"
        else:
            err_msg = ""
            errs = last.get("errors", [])
            if errs and isinstance(errs[0], dict):
                err_msg = errs[0].get("message", "").splitlines()[0][:240]
            elif last.get("error", {}).get("message"):
                err_msg = last["error"]["message"].splitlines()[0][:240]
            status = "Failed"
            actual = f"Failed in Chromium safe mock mode ({duration_ms} ms): {err_msg or title}"

        for tc_id in ids:
            out.append({
                "test_case_id": tc_id,
                "execution_status": status,
                "actual_result": actual,
                "evidence_reference": "testing/website/reports/results.json",
                "remarks": "Playwright Chromium mock mode (API_MOCK_MODE=true; live API/DB blocked).",
            })
    for child in node.get("suites", []):
        _extract_pw_specs(child, out)


def main() -> None:
    merged_by_id: dict[str, dict[str, str]] = {}

    if PW_JSON.exists():
        pw_raw = json.loads(PW_JSON.read_text(encoding="utf-8-sig"))
        pw_entries: list[dict] = []
        for s in pw_raw.get("suites", []):
            _extract_pw_specs(s, pw_entries)
        for e in pw_entries:
            merged_by_id[e["test_case_id"]] = e

    for extra_path in (SEC_STATIC_JSON, PERF_STATIC_JSON, MOB_LIVE_JSON, MOB_ADMIN_JSON, MOB_ADMIN_B3_JSON, MOB_STUDENT_B4_JSON, MOB_STAFF_B5_JSON, MOB_LIVE_B6_JSON, MOB_STATIC_B7_JSON, SEC_BATCH8_JSON, PERF_BATCH8_JSON):
        if extra_path.exists():
            data = json.loads(extra_path.read_text(encoding="utf-8-sig"))
            for e in data.get("results", []):
                merged_by_id[e["test_case_id"]] = e

    ordered = [merged_by_id[k] for k in sorted(merged_by_id)]
    counts = dict(Counter(r["execution_status"] for r in ordered))
    payload = {
        "source": "playwright-mocked + static-security-read-only + static-performance-bundle-audit",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "is_synthetic_fixture": False,
        "total_mapped": len(ordered),
        "status_counts": counts,
        "results": ordered,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Merged {len(ordered)} genuine results -> {OUT_JSON}")
    print("Status counts:", counts)


if __name__ == "__main__":
    main()

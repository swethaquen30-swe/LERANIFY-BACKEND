#!/usr/bin/env python3
"""Unified read-only static security evidence runner for Learnify.

Runs ONLY pure-Python static file scanners (zero HTTP requests, zero DB access,
zero modifications to application source code). Outputs sanitized JSON, CSV, HTML,
and JUnit XML into testing/security/reports/.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

TESTING_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(TESTING_ROOT / "documentation" / "report_generator"))

import android_manifest_audit  # noqa: E402
import secret_pattern_scan  # noqa: E402
import static_php_audit  # noqa: E402
from sanitize import sanitize_obj  # noqa: E402

DEFAULT_REPORTS = Path(__file__).resolve().parent.parent / "reports"
DEFAULT_ANDROID_MANIFEST = Path(r"C:\Users\sweth\AndroidStudioProjects\Learnify2\app\src\main\AndroidManifest.xml")


def write_outputs(payload: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "security_static_summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    # CSV
    with (out_dir / "security_static_findings.csv").open("w", encoding="utf-8", newline="") as f:
        fields = ["scanner", "rule_id", "severity", "file", "line", "title", "recommendation"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for item in payload["all_findings"]:
            w.writerow({k: item.get(k, "") for k in fields})

    # JUnit XML (each rule finding reported as a failure/warning entry without leaking secrets)
    cases = []
    for item in payload["all_findings"]:
        cname = escape(item["scanner"])
        name = escape(f"{item['rule_id']} [{item['severity']}] {item['file']}:{item.get('line', 1)}")
        msg = escape(item["title"])
        cases.append(f'    <testcase classname="{cname}" name="{name}"><failure message="{msg}" type="{escape(item["severity"])}">{escape(item.get("recommendation", ""))}</failure></testcase>')
    junit = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<testsuites name="Learnify Static Security Audit" tests="{len(cases)}" failures="{len(cases)}">\n'
        f'  <testsuite name="Read-Only Static Security" tests="{len(cases)}" failures="{len(cases)}">\n'
        + "\n".join(cases)
        + "\n  </testsuite>\n</testsuites>\n"
    )
    (out_dir / "security_static_junit.xml").write_text(junit, encoding="utf-8")

    # HTML
    rows = "".join(
        f"<tr><td>{html.escape(str(x['rule_id']))}</td><td><strong>{html.escape(str(x['severity']))}</strong></td>"
        f"<td>{html.escape(str(x['scanner']))}</td><td>{html.escape(str(x['file']))}:{html.escape(str(x.get('line', 1)))}</td>"
        f"<td>{html.escape(str(x['title']))}</td><td>{html.escape(str(x.get('recommendation', '')))}</td></tr>"
        for x in payload["all_findings"]
    )
    sev_badges = " | ".join(f"{k}: {v}" for k, v in payload["by_severity"].items())
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Learnify Static Security Report</title>
<style>
  body{{font-family:Segoe UI,Arial,sans-serif;margin:20px;background:#f8fafc;color:#0f172a}}
  h1{{background:#7f1d1d;color:#fff;padding:14px 18px;border-radius:8px}}
  .meta{{background:#fffbeb;border:1px solid #fcd34d;padding:10px 14px;border-radius:6px;margin-bottom:14px}}
  table{{width:100%;border-collapse:collapse;background:#fff;font-size:13px}}
  th,td{{border:1px solid #cbd5e1;padding:7px 9px;text-align:left;vertical-align:top}}
  th{{background:#1e293b;color:#fff}}
</style></head><body>
<h1>Learnify Static Security Audit Report (Read-Only)</h1>
<div class="meta"><strong>Generated:</strong> {html.escape(payload['generated_at'])} | <strong>Mode:</strong> read-only-static (no HTTP, no DB) | <strong>Total Findings:</strong> {payload['total_findings']} | <strong>Severity:</strong> {html.escape(sev_badges)}</div>
<table><thead><tr><th>Rule</th><th>Severity</th><th>Scanner</th><th>Location</th><th>Finding</th><th>Recommendation</th></tr></thead>
<tbody>{rows}</tbody></table>
</body></html>
"""
    (out_dir / "security_static_report.html").write_text(doc, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run all read-only static security scanners")
    parser.add_argument("--repo-root", default=str(TESTING_ROOT.parent))
    parser.add_argument("--android-manifest", default=str(DEFAULT_ANDROID_MANIFEST))
    parser.add_argument("--output-dir", default=str(DEFAULT_REPORTS))
    args = parser.parse_args()

    repo_root = Path(args.repo_root)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    all_findings: list[dict[str, object]] = []
    scanner_status: list[dict[str, object]] = []

    # 1. Static PHP audit
    php_findings = static_php_audit.scan_php_dir(repo_root)
    (out_dir / "static_php_audit.json").write_text(
        json.dumps(sanitize_obj({"scanner": "static_php_audit.py", "mode": "read-only-static", "total_findings": len(php_findings), "findings": php_findings}), indent=2) + "\n",
        encoding="utf-8",
    )
    for f in php_findings:
        all_findings.append({"scanner": "static_php_audit.py", **f})
    scanner_status.append({"scanner": "static_php_audit.py", "status": "Executed", "findings": len(php_findings)})

    # 2. Secret pattern scan (strictly redacted)
    sec_findings = secret_pattern_scan.scan_tree(repo_root)
    (out_dir / "secret_scan.json").write_text(
        json.dumps(sanitize_obj({"scanner": "secret_pattern_scan.py", "mode": "read-only-static", "total_findings": len(sec_findings), "findings": sec_findings}), indent=2) + "\n",
        encoding="utf-8",
    )
    for f in sec_findings:
        all_findings.append({"scanner": "secret_pattern_scan.py", **f})
    scanner_status.append({"scanner": "secret_pattern_scan.py", "status": "Executed", "findings": len(sec_findings)})

    # 3. Android manifest audit (read-only if path accessible)
    manifest_path = Path(args.android_manifest)
    try:
        if manifest_path.exists():
            man_findings = android_manifest_audit.audit_manifest(manifest_path)
            (out_dir / "android_manifest_audit.json").write_text(
                json.dumps(sanitize_obj({"scanner": "android_manifest_audit.py", "mode": "read-only-static", "total_findings": len(man_findings), "findings": man_findings}), indent=2) + "\n",
                encoding="utf-8",
            )
            for f in man_findings:
                all_findings.append({"scanner": "android_manifest_audit.py", **f})
            scanner_status.append({"scanner": "android_manifest_audit.py", "status": "Executed", "findings": len(man_findings)})
        else:
            scanner_status.append({"scanner": "android_manifest_audit.py", "status": "Blocked", "reason": f"Manifest not accessible: {manifest_path.name}"})
    except PermissionError:
        scanner_status.append({"scanner": "android_manifest_audit.py", "status": "Blocked", "reason": f"Permission denied reading {manifest_path.name} outside workspace boundary"})

    # 4. Header/CORS dynamic checker explicitly not executed in static mode
    scanner_status.append({"scanner": "header_cors_checker.py", "status": "Not Executed", "reason": "Requires approved staging URL and SECURITY_ALLOW_HTTP=true"})

    by_sev = dict(Counter(str(x["severity"]) for x in all_findings))
    summary = sanitize_obj({
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": "read-only-static",
        "scanners": scanner_status,
        "total_findings": len(all_findings),
        "by_severity": by_sev,
        "all_findings": all_findings,
    })
    write_outputs(summary, out_dir)
    print(f"Unified static security audit complete: {len(all_findings)} finding(s) -> {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

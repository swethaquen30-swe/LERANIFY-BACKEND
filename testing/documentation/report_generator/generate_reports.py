#!/usr/bin/env python3
"""Consolidated Learnify QA Report Generator (HTML, JSON, JUnit XML, CSV).

Pure Python standard library only. Supports two modes:
  --from-suite : Generates baseline Not-Executed report from the 1,200 canonical JSONs.
  --ingest     : Also ingests genuine execution/static outputs from:
                 - testing/security/reports/security_static_summary.json
                 - testing/mobile/reports/mobile_static_audit.json
                 - testing/mobile/reports/*.xml (Espresso JUnit)
                 - testing/website/reports/results.json or junit.xml (Playwright)
                 - testing/performance/reports/*_summary.json (k6)
                 - testing/performance/reports/web_bundle_audit.json

Strictly distinguishes automated vs. manual vs. static-audit findings vs. Not Executed.
Never fabricates results and redacts all sensitive fields via sanitize.py.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

from sanitize import sanitize_obj

TESTING_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = TESTING_ROOT / "test-data"
REPORTS_DIR = TESTING_ROOT / "documentation" / "report_generator" / "output"

SUITE_FILES = [
    ("Mobile Application Testing", "mobile_cases.json"),
    ("Website Testing", "web_cases.json"),
    ("Security Testing", "security_cases.json"),
    ("Load and Performance Testing", "perf_cases.json"),
]


def _parse_junit_file(path: Path) -> dict[str, int | float]:
    root = ET.fromstring(path.read_text(encoding="utf-8"))
    nodes = root.findall(".//testsuite") if root.tag == "testsuites" else [root]
    tests = failures = errors = skipped = 0
    time_s = 0.0
    for ts in nodes:
        tests += int(ts.attrib.get("tests", 0))
        failures += int(ts.attrib.get("failures", 0))
        errors += int(ts.attrib.get("errors", 0))
        skipped += int(ts.attrib.get("skipped", 0))
        time_s += float(ts.attrib.get("time", 0.0) or 0.0)
    passed = max(0, tests - failures - errors - skipped)
    return {"tests": tests, "passed": passed, "failed": failures, "errors": errors, "skipped": skipped, "duration_seconds": round(time_s, 2)}


def _ingest_artifacts() -> dict:
    ingested: dict = {
        "sources": [],
        "security_static": None,
        "mobile_static": None,
        "playwright": None,
        "espresso_xml": None,
        "k6_summaries": [],
        "web_bundle_audit": None,
    }

    sec_path = TESTING_ROOT / "security" / "reports" / "security_static_summary.json"
    if sec_path.exists():
        data = json.loads(sec_path.read_text(encoding="utf-8"))
        ingested["security_static"] = data
        ingested["sources"].append({"name": "Static Security Scanners", "file": str(sec_path.relative_to(TESTING_ROOT)), "mode": "read-only-static", "findings": data.get("total_findings", 0)})

    mob_path = TESTING_ROOT / "mobile" / "reports" / "mobile_static_audit.json"
    if mob_path.exists():
        data = json.loads(mob_path.read_text(encoding="utf-8"))
        ingested["mobile_static"] = data
        ingested["sources"].append({"name": "Mobile Static Audit", "file": str(mob_path.relative_to(TESTING_ROOT)), "mode": "read-only-static", "findings": data.get("total_findings", 0)})

    pw_junit = TESTING_ROOT / "website" / "reports" / "junit.xml"
    pw_json = TESTING_ROOT / "website" / "reports" / "results.json"
    if pw_junit.exists():
        ingested["playwright"] = _parse_junit_file(pw_junit)
        ingested["sources"].append({"name": "Playwright Website", "file": str(pw_junit.relative_to(TESTING_ROOT)), "mode": "automated-ui", **ingested["playwright"]})
    elif pw_json.exists():
        raw = json.loads(pw_json.read_text(encoding="utf-8"))
        stats = raw.get("stats", {})
        ingested["playwright"] = {
            "passed": int(stats.get("expected", 0)),
            "failed": int(stats.get("unexpected", 0)),
            "skipped": int(stats.get("skipped", 0)),
            "duration_seconds": round(float(stats.get("duration", 0.0)) / 1000.0, 2),
        }
        ingested["sources"].append({"name": "Playwright Website", "file": str(pw_json.relative_to(TESTING_ROOT)), "mode": "automated-ui", **ingested["playwright"]})

    esp_xmls = sorted((TESTING_ROOT / "mobile" / "reports").glob("*.xml"))
    if esp_xmls:
        agg = {"tests": 0, "passed": 0, "failed": 0, "errors": 0, "skipped": 0, "duration_seconds": 0.0}
        for xf in esp_xmls:
            part = _parse_junit_file(xf)
            for k in agg:
                agg[k] += part[k]
        ingested["espresso_xml"] = agg
        ingested["sources"].append({"name": "Espresso Android", "file": f"mobile/reports/ ({len(esp_xmls)} xml)", "mode": "automated-mobile", **agg})

    k6_files = sorted((TESTING_ROOT / "performance" / "reports").glob("*_summary.json"))
    for kf in k6_files:
        raw = json.loads(kf.read_text(encoding="utf-8"))
        ingested["k6_summaries"].append({"scenario": kf.stem, "metrics": raw.get("metrics", {})})
        ingested["sources"].append({"name": f"k6: {kf.stem}", "file": str(kf.relative_to(TESTING_ROOT)), "mode": "automated-perf"})

    bundle_path = TESTING_ROOT / "performance" / "reports" / "web_bundle_audit.json"
    if bundle_path.exists():
        data = json.loads(bundle_path.read_text(encoding="utf-8"))
        ingested["web_bundle_audit"] = data
        ingested["sources"].append({"name": "Web Bundle Audit", "file": str(bundle_path.relative_to(TESTING_ROOT)), "mode": "read-only-static", "total_kb": data.get("total_kb", 0)})

    return ingested


def build_report(ingest: bool) -> dict:
    suites = []
    totals = {"total": 0, "executed": 0, "passed": 0, "failed": 0, "blocked": 0, "not_executed": 0, "automated_count": 0, "manual_count": 0}
    for sname, fname in SUITE_FILES:
        rows = json.loads((DATA_DIR / fname).read_text(encoding="utf-8"))
        passed = sum(1 for r in rows if r["Execution Status"] == "Passed")
        failed = sum(1 for r in rows if r["Execution Status"] == "Failed")
        blocked = sum(1 for r in rows if r["Execution Status"] == "Blocked")
        not_exec = sum(1 for r in rows if r["Execution Status"] == "Not Executed")
        executed = len(rows) - not_exec
        automated = sum(1 for r in rows if "Manual" not in r["Automation Status"])
        manual = len(rows) - automated
        pass_pct = round((passed / executed) * 100.0, 2) if executed else 0.0

        suites.append({
            "suite": sname,
            "total": len(rows),
            "executed": executed,
            "passed": passed,
            "failed": failed,
            "blocked": blocked,
            "not_executed": not_exec,
            "automated_count": automated,
            "manual_count": manual,
            "pass_percentage": pass_pct,
            "duration_seconds": 0.0,
        })
        for k, v in [("total", len(rows)), ("executed", executed), ("passed", passed), ("failed", failed), ("blocked", blocked), ("not_executed", not_exec), ("automated_count", automated), ("manual_count", manual)]:
            totals[k] += v

    totals["pass_percentage"] = round((totals["passed"] / totals["executed"]) * 100.0, 2) if totals["executed"] else 0.0
    totals["duration_seconds"] = 0.0

    ingested = _ingest_artifacts() if ingest else {"sources": []}
    sec_findings = []
    if ingested.get("security_static"):
        for f in ingested["security_static"].get("all_findings", []):
            sec_findings.append({
                "severity": f.get("severity", "Medium"),
                "area": f"{f.get('scanner', '')} ({f.get('file', '')}:{f.get('line', 1)})",
                "summary": f.get("title", ""),
            })
    else:
        sec_findings = [
            {"severity": "Info", "area": "Baseline", "summary": "No static/dynamic security report ingested yet. Run run_static_security_suite.py and re-run with --ingest."},
        ]

    perf_metrics = []
    if ingested.get("web_bundle_audit"):
        ba = ingested["web_bundle_audit"]
        perf_metrics.append({"metric": "Web Production Bundle (dist/)", "baseline_source": "Static Bundle Audit", "value": f"{ba.get('total_kb', 0):.1f} KB total across {ba.get('asset_count', 0)} asset(s); largest JS chunk: {ba.get('largest_js_kb', 0):.1f} KB"})
    if ingested.get("k6_summaries"):
        for k6s in ingested["k6_summaries"]:
            perf_metrics.append({"metric": f"k6 {k6s['scenario']}", "baseline_source": "k6 Run", "value": f"{len(k6s['metrics'])} metric groups"})
    if not perf_metrics:
        perf_metrics.append({"metric": "Chat Polling / Admin Fan-Out", "baseline_source": "Code Audit", "value": "4,000 ms poll (+2x SHOW COLUMNS); 7 calls on Admin Overview; k6 not yet run"})

    exec_mode = "baseline-not-executed"
    if ingested["sources"]:
        has_dynamic = bool(ingested.get("playwright") or ingested.get("espresso_xml") or ingested.get("k6_summaries"))
        exec_mode = "mixed" if has_dynamic else "static-audit-plus-baseline"

    return sanitize_obj({
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "execution_mode": exec_mode,
        "excel_workbook": "testing/test-cases/Complete_Software_Testing_Suite.xlsx",
        "ingested_sources": ingested["sources"],
        "summary": totals,
        "suites": suites,
        "mobile_static_summary": (
            {
                "total_findings": ingested["mobile_static"]["total_findings"],
                "layout_ids_indexed": ingested["mobile_static"]["layout_ids_indexed"],
                "pom_missing_ids": ingested["mobile_static"]["pom_id_alignment"]["missing_total"],
            }
            if ingested.get("mobile_static")
            else None
        ),
        "security_findings_count": len(sec_findings) if ingested.get("security_static") else 0,
        "security_findings": sec_findings,
        "performance_metrics": perf_metrics,
        "recommendations": [
            "Keep Complete_Software_Testing_Suite.xlsx as clean baseline; use sync_results_to_excel.py to populate a working copy from real runs.",
            "Install @playwright/test in testing/website/ (after approval) to execute website specs in safe mock mode.",
            "Provision Android AVD + JAVA_HOME/ANDROID_HOME before running Espresso tests.",
            "Provision isolated staging DB + k6 before running dynamic security or load scenarios.",
        ],
    })


def write_outputs(report: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "consolidated_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    with (out_dir / "consolidated_summary.csv").open("w", encoding="utf-8", newline="") as f:
        fields = ["suite", "total", "executed", "passed", "failed", "blocked", "not_executed", "automated_count", "manual_count", "pass_percentage", "duration_seconds"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for s in report["suites"]:
            w.writerow({k: s.get(k, "") for k in fields})

    suites_xml = []
    for s in report["suites"]:
        suites_xml.append(
            f'  <testsuite name="{escape(s["suite"])}" tests="{s["total"]}" failures="{s["failed"]}" '
            f'errors="{s["blocked"]}" skipped="{s["not_executed"]}" time="{s["duration_seconds"]:.2f}">\n'
            f'    <testcase classname="{escape(s["suite"])}" name="suite_summary" time="0.00">'
            + (f'<skipped message="Master suite baseline: {s["not_executed"]} cases Not Executed dynamically."/>' if s["executed"] == 0 else "")
            + '</testcase>\n  </testsuite>'
        )
    junit = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<testsuites name="Learnify Complete Software Testing Suite" tests="{report["summary"]["total"]}" '
        f'failures="{report["summary"]["failed"]}" skipped="{report["summary"]["not_executed"]}">\n'
        + "\n".join(suites_xml)
        + "\n</testsuites>\n"
    )
    (out_dir / "consolidated_junit.xml").write_text(junit, encoding="utf-8")

    s = report["summary"]
    rows_html = "".join(
        f"<tr><td>{html.escape(x['suite'])}</td><td>{x['total']}</td><td>{x['executed']}</td>"
        f"<td>{x['passed']}</td><td>{x['failed']}</td><td>{x['blocked']}</td>"
        f"<td>{x['not_executed']}</td><td>{x['automated_count']}</td><td>{x['manual_count']}</td>"
        f"<td>{x['pass_percentage']:.1f}%</td></tr>"
        for x in report["suites"]
    )
    src_html = "".join(
        f"<li><strong>{html.escape(src['name'])}</strong> — mode: <code>{html.escape(src['mode'])}</code> — file: <code>{html.escape(src['file'])}</code></li>"
        for src in report.get("ingested_sources", [])
    ) or "<li>None ingested (baseline-only run).</li>"
    sec_html = "".join(
        f"<li><strong>[{html.escape(str(f['severity']))}] {html.escape(str(f['area']))}:</strong> {html.escape(str(f['summary']))}</li>"
        for f in report["security_findings"][:40]
    )
    if len(report["security_findings"]) > 40:
        sec_html += f"<li><em>...and {len(report['security_findings']) - 40} more findings in consolidated_report.json / security_static_report.html</em></li>"
    perf_html = "".join(
        f"<li><strong>{html.escape(str(p['metric']))}</strong> ({html.escape(str(p['baseline_source']))}): {html.escape(str(p['value']))}</li>"
        for p in report["performance_metrics"]
    )
    rec_html = "".join(f"<li>{html.escape(r)}</li>" for r in report["recommendations"])
    mob_note = ""
    if report.get("mobile_static_summary"):
        ms = report["mobile_static_summary"]
        mob_note = f"<section><h2>Mobile Static Audit (Read-Only)</h2><p>Findings: <strong>{ms['total_findings']}</strong> | Layout IDs indexed: <strong>{ms['layout_ids_indexed']}</strong> | Missing POM View IDs: <strong>{ms['pom_missing_ids']}</strong></p></section>"

    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Learnify QA Consolidated Report</title>
<style>
  body{{font-family:Segoe UI,Arial,sans-serif;margin:24px;color:#0f172a;background:#f8fafc}}
  h1{{background:#0f172a;color:#fff;padding:16px 20px;border-radius:8px;margin-bottom:8px}}
  .note{{background:#fffbeb;border:1px solid #fcd34d;padding:10px 14px;border-radius:6px;margin-bottom:18px;font-size:13px}}
  .kpis{{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:20px}}
  .card{{background:#fff;border:1px solid #cbd5e1;border-radius:8px;padding:14px;text-align:center}}
  .card strong{{display:block;font-size:24px;margin-top:4px}}
  table{{width:100%;border-collapse:collapse;background:#fff;margin-bottom:20px}}
  th,td{{border:1px solid #cbd5e1;padding:8px 10px;text-align:center;font-size:13px}}
  th{{background:#3730a3;color:#fff}}
  td:first-child{{text-align:left;font-weight:600}}
  section{{background:#fff;border:1px solid #cbd5e1;border-radius:8px;padding:14px 18px;margin-bottom:16px;font-size:13px}}
</style></head><body>
<h1>Learnify Software Testing Suite — Consolidated Report</h1>
<div class="note"><strong>Mode:</strong> {html.escape(report['execution_mode'])} | <strong>Generated:</strong> {html.escape(report['generated_at'])} | <strong>Redaction:</strong> Active | <strong>Master Excel:</strong> {html.escape(report['excel_workbook'])}</div>
<div class="kpis">
  <div class="card">Total Cases<strong>{s['total']}</strong></div>
  <div class="card">Executed (Dynamic)<strong>{s['executed']}</strong></div>
  <div class="card">Passed<strong>{s['passed']}</strong></div>
  <div class="card">Failed / Blocked<strong>{s['failed']} / {s['blocked']}</strong></div>
  <div class="card">Security Static Findings<strong>{report.get('security_findings_count', 0)}</strong></div>
</div>
<table><thead><tr><th>Suite</th><th>Total</th><th>Executed</th><th>Passed</th><th>Failed</th><th>Blocked</th><th>Not Executed</th><th>Automatable</th><th>Manual</th><th>Pass %</th></tr></thead><tbody>{rows_html}</tbody></table>
<section><h2>Ingested Evidence Sources</h2><ul>{src_html}</ul></section>
{mob_note}
<section><h2>Security Findings (Read-Only Static Evidence)</h2><ul>{sec_html}</ul></section>
<section><h2>Performance Metrics &amp; Bundle Audit</h2><ul>{perf_html}</ul></section>
<section><h2>Recommendations</h2><ul>{rec_html}</ul></section>
</body></html>
"""
    (out_dir / "consolidated_report.html").write_text(doc, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate consolidated Learnify QA reports")
    parser.add_argument("--from-suite", action="store_true", help="Aggregate from canonical 1,200 test-case JSONs")
    parser.add_argument("--ingest", action="store_true", help="Also ingest generated static/dynamic reports")
    parser.add_argument("--output-dir", default=str(REPORTS_DIR))
    args = parser.parse_args()

    if not args.from_suite and not args.ingest:
        print("Specify --from-suite and/or --ingest.", file=sys.stderr)
        return 1

    report = build_report(ingest=args.ingest)
    out_dir = Path(args.output_dir)
    write_outputs(report, out_dir)
    print(f"Generated consolidated HTML/JSON/JUnit XML/CSV ({report['execution_mode']}, {len(report['ingested_sources'])} ingested source(s)) -> {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

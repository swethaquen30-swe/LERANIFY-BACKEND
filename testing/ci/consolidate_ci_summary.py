#!/usr/bin/env python3
"""Consolidate Learnify per-suite QA artifacts into a master GitHub Actions summary.

Pure Python standard library only. Never fabricates results or prints secrets.
Supports two modes:
  1. --artifacts-dir <dir>   (CI mode: merges part-website, part-mobile, part-security,
                              part-performance, part-backend artifacts)
  2. --from-checkpoint <json> (Local mode: emits the exact Markdown/JSON/HTML summary
                               for a verified merged 1,200-case JSON checkpoint)
"""
from __future__ import annotations

import argparse
import html
import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


def _parse_junit(xml_path: Path) -> dict[str, int]:
    root = ET.fromstring(xml_path.read_text(encoding="utf-8", errors="replace"))
    suites = root.findall(".//testsuite") if root.tag == "testsuites" else [root]
    tests = failures = errors = skipped = 0
    for ts in suites:
        tests += int(ts.attrib.get("tests", 0))
        failures += int(ts.attrib.get("failures", 0))
        errors += int(ts.attrib.get("errors", 0))
        skipped += int(ts.attrib.get("skipped", 0))
    passed = max(0, tests - failures - errors - skipped)
    return {
        "total": tests,
        "executed": tests - skipped,
        "passed": passed,
        "failed": failures + errors,
        "blocked": 0,
        "skipped": skipped,
    }


def _collect_from_artifacts(artifacts_dir: Path) -> list[dict]:
    rows: list[dict] = []

    # 1. Website Playwright
    pw_junit = artifacts_dir / "part-website" / "junit.xml"
    if not pw_junit.exists():
        pw_junit = next(artifacts_dir.glob("part-website/**/junit.xml"), pw_junit)
    if pw_junit.exists():
        m = _parse_junit(pw_junit)
        rows.append({"suite": "Website (Playwright)", **m, "mode": "automated-mock"})
    else:
        rows.append({"suite": "Website (Playwright)", "total": 300, "executed": 0, "passed": 0, "failed": 0, "blocked": 300, "skipped": 0, "mode": "not-run"})

    # 2. Mobile Static / Espresso
    mob_xml = next(artifacts_dir.glob("part-mobile/**/*.xml"), None)
    mob_json = next(artifacts_dir.glob("part-mobile/**/mobile_static_audit.json"), None)
    if mob_xml:
        m = _parse_junit(mob_xml)
        rows.append({"suite": "Mobile (Espresso)", **m, "mode": "emulator"})
    elif mob_json:
        d = json.loads(mob_json.read_text(encoding="utf-8", errors="replace"))
        findings = int(d.get("total_findings", 0))
        rows.append({"suite": "Mobile (Static Audit)", "total": 1, "executed": 1, "passed": 1 if findings == 0 else 0, "failed": 1 if findings > 0 else 0, "blocked": 0, "skipped": 0, "mode": f"static ({findings} findings)"})
    else:
        rows.append({"suite": "Mobile (Android)", "total": 0, "executed": 0, "passed": 0, "failed": 0, "blocked": 0, "skipped": 0, "mode": "separate-repo-not-attached"})

    # 3. Security Static
    sec_json = next(artifacts_dir.glob("part-security/**/security_static_summary.json"), None)
    if sec_json:
        d = json.loads(sec_json.read_text(encoding="utf-8", errors="replace"))
        findings = int(d.get("total_findings", 0))
        rows.append({"suite": "Security (Static)", "total": findings, "executed": findings, "passed": 0, "failed": findings, "blocked": 0, "skipped": 0, "mode": f"static ({findings} findings)"})
    else:
        rows.append({"suite": "Security (Static)", "total": 0, "executed": 0, "passed": 0, "failed": 0, "blocked": 0, "skipped": 0, "mode": "not-run"})

    # 4. Performance Bundle Audit / k6
    perf_json = next(artifacts_dir.glob("part-performance/**/web_bundle_audit.json"), None)
    if perf_json:
        d = json.loads(perf_json.read_text(encoding="utf-8", errors="replace"))
        large = len(d.get("large_chunks", []))
        secrets = len(d.get("secret_hits", []))
        ok = (large == 0 and secrets == 0)
        rows.append({"suite": "Performance (Bundle)", "total": 2, "executed": 2, "passed": (1 if large == 0 else 0) + (1 if secrets == 0 else 0), "failed": (0 if large == 0 else 1) + (0 if secrets == 0 else 1), "blocked": 0, "skipped": 0, "mode": f"bundle ({d.get('total_kb', '?')} KB)" if ok else f"bundle ({large} large)"})
    else:
        rows.append({"suite": "Performance (Bundle)", "total": 0, "executed": 0, "passed": 0, "failed": 0, "blocked": 0, "skipped": 0, "mode": "not-run"})

    # 5. Backend Regression (PHP Lint + Django Isolated SQLite)
    be_json = next(artifacts_dir.glob("part-backend/**/backend_ci_summary.json"), None)
    if be_json:
        d = json.loads(be_json.read_text(encoding="utf-8", errors="replace"))
        rows.append({
            "suite": "Backend (PHP Lint + Excel)",
            "total": int(d.get("total", 0)),
            "executed": int(d.get("executed", 0)),
            "passed": int(d.get("passed", 0)),
            "failed": int(d.get("failed", 0)),
            "blocked": int(d.get("blocked", 0)),
            "skipped": int(d.get("skipped", 0)),
            "mode": str(d.get("mode", "ci-static")),
        })
    else:
        rows.append({"suite": "Backend (PHP Lint + Excel)", "total": 0, "executed": 0, "passed": 0, "failed": 0, "blocked": 0, "skipped": 0, "mode": "not-run"})

    return rows


def _collect_from_checkpoint(ckpt_path: Path) -> list[dict]:
    data = json.loads(ckpt_path.read_text(encoding="utf-8-sig"))
    labels = [
        ("MOB", "Mobile (Android)", "live-device + static"),
        ("WEB", "Website (Playwright)", "chromium-mock"),
        ("SEC", "Security", "static + live-HTTP + SQLi"),
        ("PERF", "Performance", "static + baselines + 10-VU"),
    ]
    rows: list[dict] = []
    sc = data.get("suite_counts", {})
    for key, label, mode in labels:
        c = sc.get(key, {})
        p = int(c.get("Passed", 0))
        f = int(c.get("Failed", 0))
        b = int(c.get("Blocked", 0))
        s = int(c.get("Skipped", 0))
        ne = int(c.get("Not Executed", 0))
        total = p + f + b + s + ne
        rows.append({
            "suite": label,
            "total": total,
            "executed": total - b - s - ne,
            "passed": p,
            "failed": f,
            "blocked": b,
            "skipped": s,
            "mode": mode,
        })
    return rows


def _render_markdown(rows: list[dict], title: str) -> tuple[str, dict]:
    tot_all = sum(r["total"] for r in rows)
    tot_exec = sum(r["executed"] for r in rows)
    tot_pass = sum(r["passed"] for r in rows)
    tot_fail = sum(r["failed"] for r in rows)
    tot_blk = sum(r["blocked"] for r in rows)
    tot_skip = sum(r["skipped"] for r in rows)
    pass_rate = f"{(tot_pass / tot_exec * 100):.2f}%" if tot_exec > 0 else "0.00%"

    md = [
        f"## {title}",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Total Unique Designed / Checks | {tot_all} |",
        f"| Executed | {tot_exec} |",
        f"| Passed | {tot_pass} |",
        f"| Failed | {tot_fail} |",
        f"| Blocked | {tot_blk} |",
        f"| Skipped | {tot_skip} |",
        f"| Pass Rate (of Executed) | {pass_rate} |",
        "",
        "### Suite Breakdown",
        "",
        "| Suite | Total | Passed | Failed | Blocked | Skipped | Mode |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for r in rows:
        md.append(
            f"| {r['suite']} | {r['total']} | {r['passed']} | {r['failed']} | {r['blocked']} | {r['skipped']} | {r['mode']} |"
        )
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "title": title,
        "total": tot_all,
        "executed": tot_exec,
        "passed": tot_pass,
        "failed": tot_fail,
        "blocked": tot_blk,
        "skipped": tot_skip,
        "pass_rate_of_executed": pass_rate,
        "suites": rows,
    }
    return "\n".join(md) + "\n", summary


def main() -> int:
    ap = argparse.ArgumentParser(description="Consolidate Learnify CI artifacts & emit GitHub step summary")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--artifacts-dir", help="Directory containing downloaded part-* artifacts")
    src.add_argument("--from-checkpoint", help="Merged 1,200-case checkpoint JSON file")
    ap.add_argument("--output-dir", required=True, help="Output directory for consolidated reports")
    ap.add_argument("--title", default="Learnify — Master Test Report")
    ap.add_argument("--write-step-summary", action="store_true", help="Append Markdown to $GITHUB_STEP_SUMMARY if set")
    args = ap.parse_args()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = (
        _collect_from_artifacts(Path(args.artifacts_dir))
        if args.artifacts_dir
        else _collect_from_checkpoint(Path(args.from_checkpoint))
    )
    md, summary = _render_markdown(rows, args.title)

    (out_dir / "master_ci_summary.md").write_text(md, encoding="utf-8")
    (out_dir / "master_ci_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Simple clean HTML mirror
    tr_html = "".join(
        f"<tr><td>{html.escape(r['suite'])}</td><td>{r['total']}</td><td>{r['passed']}</td>"
        f"<td>{r['failed']}</td><td>{r['blocked']}</td><td>{r['skipped']}</td><td>{html.escape(r['mode'])}</td></tr>"
        for r in rows
    )
    html_doc = (
        f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>{html.escape(args.title)}</title>"
        "<style>body{font-family:Segoe UI,Arial,sans-serif;margin:24px;background:#f8fafc;color:#0f172a}"
        "h1{background:#0f172a;color:#fff;padding:16px 20px;border-radius:8px}"
        "table{width:100%;border-collapse:collapse;background:#fff;margin-top:16px}"
        "th,td{border:1px solid #cbd5e1;padding:8px 10px;text-align:center}th{background:#3730a3;color:#fff}td:first-child{text-align:left;font-weight:600}</style>"
        f"</head><body><h1>{html.escape(args.title)}</h1>"
        f"<p><strong>Executed:</strong> {summary['executed']} / {summary['total']} | "
        f"<strong>Passed:</strong> {summary['passed']} | <strong>Failed:</strong> {summary['failed']} | "
        f"<strong>Blocked:</strong> {summary['blocked']} | <strong>Skipped:</strong> {summary['skipped']} | "
        f"<strong>Pass Rate (of Executed):</strong> {summary['pass_rate_of_executed']}</p>"
        f"<table><thead><tr><th>Suite</th><th>Total</th><th>Passed</th><th>Failed</th><th>Blocked</th><th>Skipped</th><th>Mode</th></tr></thead><tbody>{tr_html}</tbody></table>"
        "</body></html>"
    )
    (out_dir / "master_ci_summary.html").write_text(html_doc, encoding="utf-8")

    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if args.write_step_summary and step_summary:
        with Path(step_summary).open("a", encoding="utf-8") as fh:
            fh.write(md)

    print(f"Consolidated summary written -> {out_dir}")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())

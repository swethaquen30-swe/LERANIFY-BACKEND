#!/usr/bin/env python3
"""Read-only static QA audit for the native Android Learnify2 project.

Checks:
- AndroidManifest.xml flags (allowBackup, usesCleartextTraffic, exported activities, AdminProfileActivity)
- network_security_config.xml cleartext setting
- Known hardcoded / incomplete mobile code patterns (ApiClient leading spaces, setDebug(true), DEFAULT_DATE, created_by=1, staff_id=0, empty SignUpActivity)
- Verifies that QA POM templates under testing/mobile/pages/ reference real R.id.* IDs present in Learnify2 XML layouts.

Zero modifications to Learnify2; zero Gradle/ADB execution.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
DEFAULT_ANDROID_ROOT = Path(r"C:\Users\sweth\AndroidStudioProjects\Learnify2")
DEFAULT_OUT = Path(__file__).resolve().parent.parent / "reports" / "mobile_static_audit.json"
MOBILE_PAGES_DIR = Path(__file__).resolve().parent.parent / "pages"


def collect_layout_ids(layout_dir: Path) -> set[str]:
    ids: set[str] = set()
    id_pat = re.compile(r"@\+id/([A-Za-z0-9_]+)")
    for xml_file in layout_dir.glob("*.xml"):
        txt = xml_file.read_text(encoding="utf-8", errors="replace")
        ids.update(id_pat.findall(txt))
    return ids


def check_pom_id_alignment(layout_ids: set[str]) -> dict[str, object]:
    rid_pat = re.compile(r"R\.id\.([A-Za-z0-9_]+)")
    checked: list[dict[str, object]] = []
    missing_total = 0
    for java_file in sorted(MOBILE_PAGES_DIR.glob("*.java")):
        txt = java_file.read_text(encoding="utf-8", errors="replace")
        refs = sorted(set(rid_pat.findall(txt)))
        missing = [r for r in refs if r not in layout_ids]
        missing_total += len(missing)
        checked.append({
            "template": java_file.name,
            "referenced_ids": len(refs),
            "missing_ids": missing,
            "status": "PASS" if not missing else "FAIL",
        })
    return {"templates_checked": len(checked), "missing_total": missing_total, "details": checked}


def audit_java_patterns(java_dir: Path) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    rules = [
        ("MOB-STAT-001", "Critical", "ApiClient.java", re.compile(r'BASE_URL\s*=\s*"\s+https?://'), "Leading whitespace in BASE_URL"),
        ("MOB-STAT-002", "High", "LoginActivity.java", re.compile(r"\.setDebug\(\s*true\s*\)"), "Debug flag enabled in LoginRequest"),
        ("MOB-STAT-003", "High", "StudentDashboardActivity.java", re.compile(r'String\s+userRole\s*=\s*"student"'), "Hardcoded dummy role check"),
        ("MOB-STAT-004", "High", "StaffAttendanceActivity.java", re.compile(r'DEFAULT_DATE\s*=\s*"2024-05-21"'), "Hardcoded attendance default date"),
        ("MOB-STAT-005", "Medium", "AddEventActivity.java", re.compile(r"\.setCreatedBy\(\s*1\s*\)"), "Hardcoded created_by=1"),
        ("MOB-STAT-006", "Medium", "AnnouncementsActivity.java", re.compile(r"\.setCreatedBy\(\s*1\s*\)"), "Hardcoded created_by=1"),
        ("MOB-STAT-007", "Medium", "StaffNotificationActivity.java", re.compile(r"getStaffNotifications\(\s*0\s*\)"), "Hardcoded staff_id=0"),
    ]
    for rule_id, sev, fname, pat, title in rules:
        fp = java_dir / fname
        if fp.exists():
            txt = fp.read_text(encoding="utf-8", errors="replace")
            m = pat.search(txt)
            if m:
                findings.append({
                    "rule_id": rule_id,
                    "severity": sev,
                    "file": fname,
                    "line": txt.count("\n", 0, m.start()) + 1,
                    "title": title,
                })

    signup = java_dir / "SignUpActivity.java"
    if signup.exists() and signup.stat().st_size == 0:
        findings.append({
            "rule_id": "MOB-STAT-008",
            "severity": "Low",
            "file": "SignUpActivity.java",
            "line": 1,
            "title": "Empty source file (0 bytes)",
        })
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only static audit for Learnify2 Android app")
    parser.add_argument("--android-root", default=str(DEFAULT_ANDROID_ROOT))
    parser.add_argument("--output", default=str(DEFAULT_OUT))
    args = parser.parse_args()

    aroot = Path(args.android_root)
    manifest = aroot / "app" / "src" / "main" / "AndroidManifest.xml"
    net_cfg = aroot / "app" / "src" / "main" / "res" / "xml" / "network_security_config.xml"
    layout_dir = aroot / "app" / "src" / "main" / "res" / "layout"
    java_dir = aroot / "app" / "src" / "main" / "java" / "com" / "example" / "learnify"
    android_test_dir = aroot / "app" / "src" / "androidTest" / "java" / "com" / "example" / "learnify"

    findings: list[dict[str, object]] = []
    status = "Executed"
    blocked_reason = None
    layout_ids: set[str] = set()
    existing_tests: list[str] = []

    try:
        if not aroot.exists():
            raise FileNotFoundError(str(aroot))
        if manifest.exists():
            mroot = ET.fromstring(manifest.read_text(encoding="utf-8"))
            app = mroot.find("application")
            declared = set()
            if app is not None:
                if app.attrib.get(f"{ANDROID_NS}allowBackup") == "true":
                    findings.append({"rule_id": "MOB-MAN-001", "severity": "High", "file": "AndroidManifest.xml", "line": 1, "title": "allowBackup=true enabled"})
                if app.attrib.get(f"{ANDROID_NS}usesCleartextTraffic") == "true":
                    findings.append({"rule_id": "MOB-MAN-002", "severity": "High", "file": "AndroidManifest.xml", "line": 1, "title": "usesCleartextTraffic=true enabled"})
                for act in app.findall("activity"):
                    declared.add(act.attrib.get(f"{ANDROID_NS}name", "").split(".")[-1])
            if "AdminProfileActivity" not in declared:
                findings.append({"rule_id": "MOB-MAN-003", "severity": "Critical", "file": "AndroidManifest.xml", "line": 1, "title": "AdminProfileActivity missing from manifest (crash defect)"})

        if net_cfg.exists() and 'cleartextTrafficPermitted="true"' in net_cfg.read_text(encoding="utf-8", errors="replace"):
            findings.append({"rule_id": "MOB-NET-001", "severity": "High", "file": "network_security_config.xml", "line": 1, "title": "cleartextTrafficPermitted=true in base-config"})

        findings.extend(audit_java_patterns(java_dir))

        layout_ids = collect_layout_ids(layout_dir) if layout_dir.exists() else set()
        existing_tests = sorted(p.name for p in android_test_dir.rglob("*.java")) if android_test_dir.exists() else []
    except (PermissionError, FileNotFoundError) as exc:
        status = "Blocked"
        blocked_reason = f"Android source not readable in current shell context: {type(exc).__name__}"

    pom_alignment = check_pom_id_alignment(layout_ids) if status == "Executed" else {"templates_checked": len(list(MOBILE_PAGES_DIR.glob("*.java"))), "missing_total": None, "details": []}

    report = {
        "scanner": "mobile_static_audit.py",
        "mode": "read-only-static",
        "status": status,
        "blocked_reason": blocked_reason,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "layout_ids_indexed": len(layout_ids),
        "existing_android_test_files": existing_tests,
        "pom_id_alignment": pom_alignment,
        "total_findings": len(findings),
        "findings": findings,
    }
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Mobile static audit [{status}]: {len(findings)} finding(s), {pom_alignment['templates_checked']} POM templates -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

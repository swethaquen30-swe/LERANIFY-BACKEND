#!/usr/bin/env python3
"""Pure stdlib read-only AndroidManifest.xml & network_security_config.xml auditor."""

from __future__ import annotations

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def audit_manifest(manifest_path: Path) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    root = ET.fromstring(manifest_path.read_text(encoding="utf-8"))
    app = root.find("application")
    if app is not None:
        if app.attrib.get(f"{ANDROID_NS}allowBackup") == "true":
            findings.append({
                "rule_id": "MASVS-BACKUP-001",
                "severity": "High",
                "file": manifest_path.name,
                "title": "android:allowBackup='true' exposes SharedPreferences/app data to backups",
            })
        if app.attrib.get(f"{ANDROID_NS}usesCleartextTraffic") == "true":
            findings.append({
                "rule_id": "MASVS-NET-001",
                "severity": "High",
                "file": manifest_path.name,
                "title": "android:usesCleartextTraffic='true' allows unencrypted HTTP traffic",
            })
        declared = set()
        for act in app.findall("activity"):
            name = act.attrib.get(f"{ANDROID_NS}name", "")
            declared.add(name.split(".")[-1])
            exported = act.attrib.get(f"{ANDROID_NS}exported", "")
            has_launcher = act.find(".//category[@{http://schemas.android.com/apk/res/android}name='android.intent.category.LAUNCHER']") is not None
            if exported == "true" and not has_launcher:
                findings.append({
                    "rule_id": "MASVS-EXPORT-001",
                    "severity": "Medium",
                    "file": manifest_path.name,
                    "title": f"Non-launcher activity exported: {name}",
                })
        if "AdminProfileActivity" not in declared:
            findings.append({
                "rule_id": "APP-CRASH-001",
                "severity": "Critical",
                "file": manifest_path.name,
                "title": "AdminProfileActivity launched by AdminDashboardActivity is missing from AndroidManifest.xml",
            })
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only AndroidManifest.xml security auditor")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    findings = audit_manifest(Path(args.manifest))
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps({"scanner": "android_manifest_audit.py", "mode": "read-only-static", "total_findings": len(findings), "findings": findings}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Manifest audit complete: {len(findings)} finding(s) -> {out}")


if __name__ == "__main__":
    main()

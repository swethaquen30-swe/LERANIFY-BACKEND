#!/usr/bin/env python3
"""Pure stdlib read-only secret pattern scanner with strict output redaction.

Never prints matched secret values; outputs only file, line, and rule ID.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "dist", "build", ".gradle", "venv", ".venv", "__pycache__", "testing"}
SCAN_EXTS = {".php", ".java", ".kt", ".ts", ".tsx", ".js", ".xml", ".json", ".properties", ".example"}

PATTERNS = [
    ("SECRET-001", "Critical", "AWS Access Key ID pattern", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("SECRET-002", "Critical", "Private key block header", re.compile(r"-----BEGIN (?:RSA|OPENSSH|EC) PRIVATE KEY-----")),
    ("SECRET-003", "Critical", "GitHub personal access token pattern", re.compile(r"ghp_[A-Za-z0-9]{30,}")),
    ("SECRET-004", "High", "Hardcoded password assignment literal", re.compile(r"(?i)\$?password\s*=\s*['\"][^'\"]{4,}['\"]")),
    ("SECRET-005", "Medium", "Hardcoded test_password JSON key", re.compile(r"['\"]test_password['\"]\s*=>\s*['\"][^'\"]+['\"]")),
]


def scan_tree(root: Path) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file() or path.suffix.lower() not in SCAN_EXTS:
            continue
        if path.stat().st_size > 2_000_000:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = str(path.relative_to(root))
        for rule_id, severity, title, pat in PATTERNS:
            for m in pat.finditer(text):
                line_no = text.count("\n", 0, m.start()) + 1
                findings.append({
                    "rule_id": rule_id,
                    "severity": severity,
                    "file": rel,
                    "line": line_no,
                    "title": title,
                    "matched_value": "[REDACTED]",
                })
                break
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only redacted secret scanner")
    parser.add_argument("--target", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    findings = scan_tree(Path(args.target))
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps({"scanner": "secret_pattern_scan.py", "mode": "read-only-static", "total_findings": len(findings), "findings": findings}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Secret scan complete: {len(findings)} redacted finding(s) -> {out}")


if __name__ == "__main__":
    main()

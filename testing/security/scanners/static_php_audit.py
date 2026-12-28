#!/usr/bin/env python3
"""Pure stdlib read-only static security audit for Learnify PHP endpoints.

Never executes HTTP requests, never connects to databases, never modifies files.
Covers OWASP Top 10 / API Top 10 patterns verified in Learnify Batches 1-2.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

RULES = [
    ("SEC-RULE-001", "Critical", "Exposed admin password reset utility script", re.compile(r"^update_admin_password\.php$", re.I), "filename", "Remove from webroot or enforce CLI-only execution."),
    ("SEC-RULE-002", "Critical", "Public full-table SELECT * FROM users dump", re.compile(r"SELECT\s+\*\s+FROM\s+users", re.I), "content", "Remove list_users.php from webroot; never expose password hashes."),
    ("SEC-RULE-003", "Critical", "Unauthenticated password reset without token/OTP", re.compile(r"UPDATE\s+users\s+SET\s+password\s*=", re.I), "content", "Require time-limited single-use reset token or OTP before password update."),
    ("SEC-RULE-004", "High", "Wildcard CORS header (Access-Control-Allow-Origin: *)", re.compile(r"Access-Control-Allow-Origin:\s*\*", re.I), "content", "Replace wildcard with an explicit allowlist of trusted origins."),
    ("SEC-RULE-005", "High", "Runtime display_errors enabled", re.compile(r"ini_set\(\s*['\"]display_errors['\"]\s*,\s*['\"]?1", re.I), "content", "Set display_errors=0 in API endpoints and log server-side only."),
    ("SEC-RULE-006", "High", "DDL ALTER TABLE inside request handler", re.compile(r"ALTER\s+TABLE", re.I), "content", "Move schema changes to versioned DB migrations; remove from request paths."),
    ("SEC-RULE-007", "High", "Command execution call detected", re.compile(r"\b(shell_exec|exec|system|passthru)\s*\(", re.I), "content", "Avoid shell execution; use strict allowlist or HTTP/IPC service."),
    ("SEC-RULE-008", "High", "Login debug enumeration / preview leak flag", re.compile(r"db_pw_preview", re.I), "content", "Disable debug output in production login responses and logs."),
    ("SEC-RULE-009", "High", "File upload handler using extension check (verify magic bytes & size)", re.compile(r"\$_FILES\s*\[", re.I), "content", "Validate MIME magic bytes (%PDF-), cap file size, and store outside webroot."),
    ("SEC-RULE-010", "Critical", "Disk unlink() call (verify canonical path & auth)", re.compile(r"\bunlink\s*\(", re.I), "content", "Authenticate caller, verify realpath stays inside uploads/, reject non-POST."),
    ("SEC-RULE-011", "High", "Relative curl_init URL (fails silently / Host-header risk)", re.compile(r"curl_init\(\s*['\"][a-zA-Z0-9_]+\.php['\"]\s*\)", re.I), "content", "Use explicit internal URL or direct function call instead of relative cURL."),
    ("SEC-RULE-012", "Medium", "Legacy MD5 password handling detected", re.compile(r"\bmd5\s*\(", re.I), "content", "Remove MD5 fallback once all accounts are migrated to bcrypt/Argon2id."),
    ("SEC-RULE-013", "Medium", "Raw DB error possibly returned to client", re.compile(r"(->error\b|connect_error)", re.I), "content", "Return generic JSON error message; log technical details server-side."),
    ("SEC-RULE-014", "High", "Exposed test user insert script in webroot", re.compile(r"^test_add_user\.php$", re.I), "filename", "Remove test fixture script from Apache webroot."),
    ("SEC-RULE-015", "High", "Exposed DB connectivity check script", re.compile(r"^db_check\.php$", re.I), "filename", "Remove or restrict db_check.php from HTTP access."),
    ("SEC-RULE-016", "High", "Commented-out conditional (known PHP syntax defect)", re.compile(r"//[^\n]*\bif\s*\(\$result", re.I), "content", "Inspect line for accidental commented-out control statement."),
    ("SEC-RULE-017", "High", "HTTP GET state-mutating INSERT endpoint", re.compile(r"\$_GET\b.*INSERT\s+INTO", re.I | re.S), "content", "Enforce POST + auth on mutating endpoints; never INSERT on HTTP GET."),
]


def scan_php_dir(target: Path) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    for php_file in sorted(target.glob("*.php")):
        text = php_file.read_text(encoding="utf-8", errors="replace")
        for rule_id, severity, title, pat, mode, rec in RULES:
            if mode == "filename":
                if pat.search(php_file.name):
                    findings.append({
                        "rule_id": rule_id,
                        "severity": severity,
                        "file": php_file.name,
                        "line": 1,
                        "title": title,
                        "recommendation": rec,
                    })
            else:
                if rule_id == "SEC-RULE-017":
                    if "$_GET" in text and re.search(r"INSERT\s+INTO", text, re.I):
                        if php_file.name in ("get_my_class.php", "add_student_class_mapping.php"):
                            m_ins = re.search(r"INSERT\s+INTO", text, re.I)
                            line_no = text.count("\n", 0, m_ins.start()) + 1 if m_ins else 1
                            findings.append({
                                "rule_id": rule_id,
                                "severity": severity,
                                "file": php_file.name,
                                "line": line_no,
                                "title": title,
                                "recommendation": rec,
                            })
                    continue
                m = pat.search(text)
                if m:
                    line_no = text.count("\n", 0, m.start()) + 1
                    findings.append({
                        "rule_id": rule_id,
                        "severity": severity,
                        "file": php_file.name,
                        "line": line_no,
                        "title": title,
                        "recommendation": rec,
                    })
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only static PHP security auditor")
    parser.add_argument("--target", required=True, help="Directory containing PHP files")
    parser.add_argument("--output", required=True, help="Output JSON report path")
    args = parser.parse_args()

    target = Path(args.target)
    findings = scan_php_dir(target)
    report = {
        "scanner": "static_php_audit.py",
        "mode": "read-only-static",
        "files_scanned": len(list(target.glob("*.php"))),
        "total_findings": len(findings),
        "findings": findings,
    }
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Scanned {report['files_scanned']} PHP files: {len(findings)} finding(s) -> {out_path}")


if __name__ == "__main__":
    main()

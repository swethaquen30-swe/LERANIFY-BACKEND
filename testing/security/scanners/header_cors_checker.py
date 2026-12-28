#!/usr/bin/env python3
"""Read-only HTTP security header & CORS checker (guarded for approved staging URLs only).

Refuses to run unless SECURITY_ALLOW_HTTP=true AND target host is not in excluded_targets.json.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent.parent / "configurations"
REQUIRED_HEADERS = [
    "x-content-type-options",
    "x-frame-options",
    "strict-transport-security",
    "content-security-policy",
    "referrer-policy",
]


def is_blocked(url: str) -> str | None:
    excluded = json.loads((CONFIG_DIR / "excluded_targets.json").read_text(encoding="utf-8"))
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    for pat in excluded.get("blockedHostPatterns", []):
        if pat.lower() in host:
            return f"Host matches blocked pattern '{pat}'"
    for p in excluded.get("blockedPaths", []):
        if p.lower() in parsed.path.lower():
            return f"Path matches blocked endpoint '{p}'"
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Staging-only read-only security header & CORS check")
    parser.add_argument("--url", required=True, help="Approved staging endpoint URL (e.g. ping.php)")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    if os.environ.get("SECURITY_ALLOW_HTTP", "false").lower() != "true":
        print("ABORTED: Set SECURITY_ALLOW_HTTP=true to run against an approved staging URL.", file=sys.stderr)
        return 2

    reason = is_blocked(args.url)
    if reason:
        print(f"ABORTED by safety policy: {reason}", file=sys.stderr)
        return 3

    req = urllib.request.Request(args.url, method="HEAD", headers={"Origin": "https://untrusted.example"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        headers = {k.lower(): v for k, v in resp.headers.items()}
        status = resp.status

    findings = []
    if headers.get("access-control-allow-origin") == "*":
        findings.append({"severity": "High", "header": "Access-Control-Allow-Origin", "issue": "Wildcard '*' returned"})
    for h in REQUIRED_HEADERS:
        if h not in headers:
            findings.append({"severity": "Medium", "header": h, "issue": "Header missing"})

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"scanner": "header_cors_checker.py", "url": args.url, "http_status": status, "findings": findings}, indent=2) + "\n", encoding="utf-8")
    print(f"Header check complete: {len(findings)} finding(s) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

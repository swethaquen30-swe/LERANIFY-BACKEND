#!/usr/bin/env python3
"""Safety wrapper preventing accidental k6 load execution against live DB or ngrok."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

BLOCKED_HOSTS = ("ngrok-free.dev", "ngrok.io")


def main() -> int:
    parser = argparse.ArgumentParser(description="Safe staging-only k6 launcher")
    parser.add_argument("--scenario", required=True, help="Scenario JS filename under testing/performance/scenarios/")
    args = parser.parse_args()

    if os.environ.get("PERF_TARGET_ENV") != "staging":
        print("ABORTED: PERF_TARGET_ENV must explicitly equal 'staging'. Never load-test live Learnify.", file=sys.stderr)
        return 2

    base_url = os.environ.get("PERF_BASE_URL", "").strip()
    if not base_url:
        print("ABORTED: PERF_BASE_URL is empty.", file=sys.stderr)
        return 2

    host = (urlparse(base_url).hostname or "").lower()
    if any(b in host for b in BLOCKED_HOSTS):
        print(f"ABORTED: Refusing to load-test tunnel/blocked host '{host}'.", file=sys.stderr)
        return 3

    k6 = shutil.which("k6")
    if not k6:
        print("ABORTED: 'k6' is not installed on PATH. Install k6 after approval before running scenarios.", file=sys.stderr)
        return 4

    scenario_path = Path(__file__).resolve().parent.parent / "scenarios" / args.scenario
    if not scenario_path.exists():
        print(f"ABORTED: Scenario not found: {scenario_path}", file=sys.stderr)
        return 5

    report_json = Path(__file__).resolve().parent.parent / "reports" / f"{scenario_path.stem}_summary.json"
    cmd = [k6, "run", "--summary-export", str(report_json), str(scenario_path)]
    return subprocess.call(cmd)


if __name__ == "__main__":
    sys.exit(main())

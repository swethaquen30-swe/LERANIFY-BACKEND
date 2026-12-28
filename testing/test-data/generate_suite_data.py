#!/usr/bin/env python3
"""Regenerates all 4 canonical Learnify test-case JSON catalogs (1,200 unique cases).

Uses Python standard library only. Never modifies application files, databases, or Git.
"""

from __future__ import annotations

import json
from pathlib import Path

from build_mobile_cases import build_mobile_cases
from build_perf_cases import build_perf_cases
from build_security_cases import build_security_cases
from build_web_cases import build_web_cases

OUTPUT_DIR = Path(__file__).resolve().parent


def write_catalog(filename: str, cases: list[dict[str, str]]) -> None:
    target = OUTPUT_DIR / filename
    target.write_text(json.dumps(cases, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(cases):3d} cases -> {target.name}")


def main() -> None:
    suites = [
        ("mobile_cases.json", build_mobile_cases()),
        ("web_cases.json", build_web_cases()),
        ("security_cases.json", build_security_cases()),
        ("perf_cases.json", build_perf_cases()),
    ]
    total = 0
    for filename, cases in suites:
        if len(cases) != 300:
            raise SystemExit(f"ERROR: {filename} generated {len(cases)} cases (expected exactly 300)")
        write_catalog(filename, cases)
        total += len(cases)
    print(f"Total unique test cases generated: {total}")


if __name__ == "__main__":
    main()

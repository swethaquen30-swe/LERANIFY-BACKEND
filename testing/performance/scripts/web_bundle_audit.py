#!/usr/bin/env python3
"""Read-only static bundle auditor for learnify-web/dist/ (zero installs, zero HTTP).

Addresses PERF-239 & PERF-240: tracks Vite large-chunk warnings, JS/CSS sizes,
and scans built JS assets for accidental hardcoded DB credentials or secrets.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DIST = Path(__file__).resolve().parent.parent.parent.parent / "learnify-web" / "dist"
DEFAULT_OUT = Path(__file__).resolve().parent.parent / "reports" / "web_bundle_audit.json"
LARGE_CHUNK_KB = 500.0
SECRET_PATTERNS = [
    re.compile(r"learnify@123"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (?:RSA|OPENSSH|EC) PRIVATE KEY-----"),
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only Vite dist/ bundle auditor")
    parser.add_argument("--dist", default=str(DEFAULT_DIST))
    parser.add_argument("--output", default=str(DEFAULT_OUT))
    args = parser.parse_args()

    dist = Path(args.dist)
    if not dist.exists():
        report = {
            "auditor": "web_bundle_audit.py",
            "status": "Not Executed",
            "reason": f"dist/ folder not found at {dist.name} (build not yet run)",
            "total_kb": 0.0,
            "asset_count": 0,
            "largest_js_kb": 0.0,
        }
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"dist/ not present; wrote status note -> {out}")
        return 0

    assets = []
    total_bytes = 0
    largest_js = 0.0
    large_chunks = []
    secret_hits = []

    for f in sorted(dist.rglob("*")):
        if not f.is_file():
            continue
        size = f.stat().st_size
        kb = round(size / 1024.0, 2)
        total_bytes += size
        rel = str(f.relative_to(dist))
        assets.append({"file": rel, "ext": f.suffix.lower(), "kb": kb})
        if f.suffix.lower() == ".js":
            if kb > largest_js:
                largest_js = kb
            if kb >= LARGE_CHUNK_KB:
                large_chunks.append({"file": rel, "kb": kb})
            txt = f.read_text(encoding="utf-8", errors="replace")
            for pat in SECRET_PATTERNS:
                if pat.search(txt):
                    secret_hits.append({"file": rel, "rule": pat.pattern, "value": "[REDACTED]"})

    report = {
        "auditor": "web_bundle_audit.py",
        "mode": "read-only-static",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "Executed",
        "asset_count": len(assets),
        "total_kb": round(total_bytes / 1024.0, 2),
        "largest_js_kb": largest_js,
        "large_chunk_threshold_kb": LARGE_CHUNK_KB,
        "large_chunks": large_chunks,
        "secret_hits_redacted": secret_hits,
        "top_assets": sorted(assets, key=lambda x: x["kb"], reverse=True)[:15],
    }
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Bundle audit complete: {len(assets)} assets, {report['total_kb']} KB total, {len(large_chunks)} large chunk(s), {len(secret_hits)} secret hit(s) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

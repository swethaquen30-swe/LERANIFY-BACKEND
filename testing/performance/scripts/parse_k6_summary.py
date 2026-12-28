#!/usr/bin/env python3
"""Parse k6 --summary-export JSON files into compact CSV/JSON SLA evaluation."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

THRESHOLDS_PATH = Path(__file__).resolve().parent / "thresholds.json"


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate k6 summary JSON exports against thresholds.json")
    parser.add_argument("--reports-dir", default=str(Path(__file__).resolve().parent.parent / "reports"))
    args = parser.parse_args()

    rdir = Path(args.reports_dir)
    thresholds = json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))
    rows = []

    for f in sorted(rdir.glob("*_summary.json")):
        raw = json.loads(f.read_text(encoding="utf-8"))
        metrics = raw.get("metrics", {})
        dur = metrics.get("http_req_duration", {}).get("values", {})
        failed = metrics.get("http_req_failed", {}).get("values", {})
        reqs = metrics.get("http_reqs", {}).get("values", {})
        key = f.stem.replace("_summary", "")
        sla = thresholds.get(key, {})
        p95 = dur.get("p(95)", 0.0)
        err_rate = failed.get("rate", 0.0)
        p95_max = sla.get("p95_ms")
        err_max = sla.get("error_rate_max")
        verdict = "PASS"
        if (p95_max is not None and p95 > p95_max) or (err_max is not None and err_rate > err_max):
            verdict = "FAIL"
        rows.append({
            "scenario": key,
            "requests": reqs.get("count", 0),
            "rps": round(float(reqs.get("rate", 0.0)), 2),
            "p50_ms": round(float(dur.get("med", 0.0)), 2),
            "p95_ms": round(float(p95), 2),
            "p99_ms": round(float(dur.get("p(99)", 0.0)), 2),
            "error_rate": round(float(err_rate), 4),
            "sla_verdict": verdict,
        })

    if not rows:
        print("No k6 *_summary.json files found yet (no load tests executed).")
        return 0

    out_csv = rdir / "k6_sla_summary.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Parsed {len(rows)} k6 summary file(s) -> {out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

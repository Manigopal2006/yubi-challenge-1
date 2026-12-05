"""Dependency-free microbenchmark for the sample pricing request."""

import argparse
import json
import platform
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bond_engine.cli import load_request  # noqa: E402
from bond_engine.pricer import price_bond  # noqa: E402


def percentile(sorted_values, p):
    index = max(0, min(len(sorted_values) - 1, int((len(sorted_values) - 1) * p)))
    return sorted_values[index]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=5000)
    parser.add_argument("--output", type=Path, default=ROOT / "benchmarks" / "results.json")
    args = parser.parse_args()
    if args.iterations < 100:
        parser.error("--iterations must be at least 100")

    request = load_request(json.loads((ROOT / "data" / "sample_bonds.json").read_text()))
    for _ in range(100):
        price_bond(request)

    timings = []
    started = time.perf_counter_ns()
    for _ in range(args.iterations):
        call_started = time.perf_counter_ns()
        price_bond(request)
        timings.append(time.perf_counter_ns() - call_started)
    elapsed_ns = time.perf_counter_ns() - started
    ordered = sorted(timings)
    result = {
        "benchmark": "single-threaded repeated sample bond pricing",
        "measured_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "python": platform.python_version(),
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "processor": platform.processor() or "not reported",
            "dependencies": "Python standard library only",
        },
        "workload": {
            "request": "data/sample_bonds.json",
            "iterations": args.iterations,
            "warmup_iterations": 100,
            "cash_flows_per_pricing": len(price_bond(request)["cash_flows"]),
            "curve_nodes": len(request.curve),
        },
        "results": {
            "latency_us": {
                "min": round(ordered[0] / 1000, 3),
                "median": round(statistics.median(ordered) / 1000, 3),
                "p95": round(percentile(ordered, 0.95) / 1000, 3),
                "p99": round(percentile(ordered, 0.99) / 1000, 3),
                "max": round(ordered[-1] / 1000, 3),
            },
            "throughput_pricings_per_second": round(args.iterations * 1e9 / elapsed_ns, 2),
            "timing_method": "perf_counter_ns; includes Python call and result construction",
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

from __future__ import annotations

import argparse
import json
import os
import platform
import resource
import subprocess
import time
from datetime import UTC, datetime, timedelta

from pmrt.backtest import ExecutionConfig, run_threshold_backtest
from pmrt.domain import MarketObservation
from pmrt.metrics import calibration_summary


def run(size: int) -> dict[str, float | int]:
    start = datetime(2025, 1, 1, tzinfo=UTC)
    rows = [MarketObservation(f"m-{i % 50}", start + timedelta(minutes=i), 0.55 + (i % 20) / 1000, i % 3 == 0, 0.02, 10) for i in range(size)]
    probabilities, outcomes = [row.probability for row in rows], [int(row.outcome) for row in rows]
    begin = time.perf_counter()
    calibration_summary(probabilities, outcomes)
    run_threshold_backtest(rows, "benchmark", config=ExecutionConfig(max_position=2))
    elapsed = time.perf_counter() - begin
    return {"observations": size, "seconds": elapsed, "rows_per_second": size / elapsed, "max_rss_kb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="reports/benchmark.json")
    args = parser.parse_args()
    hardware = {"processor": platform.processor(), "cpu_count": os.cpu_count()}
    if platform.system() == "Darwin":
        for key, sysctl_name in (("model", "hw.model"), ("memory_bytes", "hw.memsize")):
            try:
                hardware[key] = subprocess.check_output(["sysctl", "-n", sysctl_name], text=True).strip()
            except (OSError, subprocess.CalledProcessError):
                hardware[key] = "unavailable"
    result = {"python": platform.python_version(), "platform": platform.platform(), "hardware": hardware, "method": "calibration_summary + threshold backtest; deterministic generated inputs; single process", "results": [run(size) for size in (1_000, 10_000, 100_000)]}
    with open(args.output, "w") as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

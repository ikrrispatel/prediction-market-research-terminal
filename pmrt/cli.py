from __future__ import annotations

import argparse

from .backtest import ExecutionConfig
from .ingest import load_observations
from .report import build_report, write_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Prediction Market Research Terminal")
    parser.add_argument("data", help="CSV or JSONL observations")
    parser.add_argument("--output", default="reports/backtest.json")
    parser.add_argument("--fee-rate", type=float, default=0.02)
    parser.add_argument("--entry-threshold", type=float, default=0.08)
    args = parser.parse_args()
    report = build_report(load_observations(args.data), ExecutionConfig(fee_rate=args.fee_rate, entry_threshold=args.entry_threshold))
    write_report(report, args.output)
    print(f"wrote {args.output}: test_return_pct={report['backtest']['test']['final_cash'] / report['backtest']['test']['initial_cash'] * 100 - 100:.4f}")


if __name__ == "__main__":
    main()

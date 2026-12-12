# Prediction Market Research Terminal

An independently authored, reproducible research kernel for binary prediction markets. It measures probability quality and simulates a threshold strategy with explicit fees, spread slippage, position limits, settlement, and train/test reporting.

## Quick start

```bash
python -m pip install pytest ruff
python -m pytest
python -m pmrt.cli data/demo.csv --output reports/demo-backtest.json
make benchmark
```

The demo is synthetic and intentionally makes no claim about live-market profitability. Inspect `reports/demo-backtest.json` for raw versus shrinkage-calibrated Brier/log loss, reliability gaps, fill-level costs, and separate train/test equity results.

## Design

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the data flow, validity constraints, and planned extensions. The license/provenance decisions are in [references/LICENSE_REVIEW.md](references/LICENSE_REVIEW.md).

Supported input columns are `market_id,timestamp,probability,outcome,spread,volume`; timestamps may be ISO-8601 with a timezone. JSONL uses the same field names.

## Status

This is a research and simulation platform, not trading advice or an execution gateway. A publication-readiness report and profile synchronization proposal are maintained under the ProjectForge workspace after validation.

# Prediction Market Research Terminal

An independently authored, reproducible research platform for binary prediction markets. It collects public market histories into DuckDB/Parquet, measures probability quality, performs walk-forward research, and simulates strategies with explicit fees, spread slippage, position limits, settlement, and train/test reporting.

## Quick start

```bash
python -m pip install pytest ruff
python -m pytest
python -m pmrt.cli data/demo.csv --output reports/demo-backtest.json
make benchmark
make dashboard
```

The demo is synthetic and intentionally makes no claim about live-market profitability. Inspect `reports/demo-backtest.json` for raw versus shrinkage-calibrated Brier/log loss, reliability gaps, fill-level costs, and separate train/test equity results.

## Design

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the data flow, [docs/METHODOLOGY.md](docs/METHODOLOGY.md) for the mathematics, and [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) for provenance and coverage. The license/provenance decisions are in [references/LICENSE_REVIEW.md](references/LICENSE_REVIEW.md).

## Public-data collection

```bash
make collect
```

This uses the public Polymarket Gamma and Data API v2 routes, caches raw JSON responses under `.data/http-cache`, writes `.data/polymarket.duckdb`, and exports `.data/polymarket.markets.parquet` plus `.data/polymarket.observations.parquet`. It is read-only and never places trades. Collection counts, time coverage, invalid rows, duplicates, and file hashes are recorded in a manifest. API availability and historical depth vary; the checked-in 2026-12-12 evidence is an active-market ingestion run, not a resolved-outcome performance result.

Supported input columns are `market_id,timestamp,probability,outcome,spread,volume`; timestamps may be ISO-8601 with a timezone. JSONL uses the same field names.

## Status

This is a research and simulation platform, not trading advice or an execution gateway. A publication-readiness report and profile synchronization proposal are maintained under the ProjectForge workspace after validation.

## License and attribution

Independently authored source code is released under the [MIT License](LICENSE). Reference repositories are used for architectural comparison only; their licenses and notices remain theirs. The optional resolved calibration adapter uses a separately attributed Polymarket View snapshot identified as CC BY 4.0 in [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md). No live trading or order placement is implemented.

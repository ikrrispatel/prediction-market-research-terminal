# Project plan

## Scope

Upgrade the MVP into a reproducible quantitative research platform. The upgrade adds a current Polymarket Data API v2 collector, raw-response cache, schema validation, deduplication, DuckDB/Parquet storage, walk-forward research, calibration decomposition, Kelly sizing, bootstrap intervals, event-driven replay, and a utility-first HTML research interface.

## Acceptance criteria

- Brier score, log loss, calibration bins, reliability gap, and weighted calibration error are tested.
- Backtests never use post-split outcomes to form signals; fees and slippage are recorded per fill.
- Execution simulation handles partial fills, cash/position conservation, and settlement.
- A seeded demo produces reproducible train/test results and a benchmark command.
- README, architecture, license review, CI, security configuration, and profile-sync review are present.
- The collector can reproduce a real-data manifest and explicitly records API gaps, row counts, hashes, and source terms.
- Benchmarks cover 1,000, 10,000, and 100,000 observations with measured runtime and memory methodology.

## Integration order

1. Research domain and metrics.
2. Ingestion, backtest, and report CLI.
3. Tests and deterministic demo artifacts.
4. Documentation, CI, security, benchmark, and final gate.

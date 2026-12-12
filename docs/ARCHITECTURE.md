# Architecture

```text
CSV/JSONL -> ingest -> immutable observations -> chronological split
                                      |                 |
                                      v                 v
                              calibration metrics   execution simulator
                                      |                 |
                                      +------ report --+
```

`domain.py` defines the typed boundary. `data.py` owns the public API client, content-addressed cache, schema validation, pagination, deduplication, and DuckDB/Parquet export. `public_dataset.py` adapts an openly licensed resolved snapshot for calibration-only analysis. `metrics.py` and `quant.py` contain pure scoring, decomposition, Kelly, risk, bootstrap, correlation, and walk-forward functions. `backtest.py` consumes only observations available at each timestamp, applies a threshold strategy, and records every fill's fee and spread-derived slippage. `report.py` owns the train/test boundary and JSON serialization. `dashboard.py` generates a utility-first HTML report with equity, drawdown, probability, exposure, baseline, execution-cost, and relationship views. CLI modules are deliberately thin.

## Research validity

The demo is a synthetic fixture, not historical market evidence. Outcomes are never used to create a signal before their timestamp. The report exposes raw and shrinkage-calibrated out-of-sample scores, plus train/test execution results. Costs are modeled conservatively as proportional fees and half-spread slippage; real venue fee schedules and queue position require venue-specific adapters and should be added before live decisions.

## Improvement opportunities

The reference backtester has richer venue adapters and replay infrastructure; this terminal trades breadth for auditability. The next extensions are event-level order-book replay from a licensed L2 snapshot, multi-market correlated positions, proper isotonic/Platt calibration with nested cross-validation, and vendor adapters with immutable raw-data snapshots. The current public API history sample is not a substitute for those L2 or long-horizon datasets.

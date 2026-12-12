# Architecture

```text
CSV/JSONL -> ingest -> immutable observations -> chronological split
                                      |                 |
                                      v                 v
                              calibration metrics   execution simulator
                                      |                 |
                                      +------ report --+
```

`domain.py` defines the typed boundary. `metrics.py` contains pure scoring and calibration functions. `backtest.py` consumes only observations available at each timestamp, applies a threshold strategy, and records every fill's fee and spread-derived slippage. `report.py` owns the train/test boundary and JSON serialization. `cli.py` is deliberately thin.

## Research validity

The demo is a synthetic fixture, not historical market evidence. Outcomes are never used to create a signal before their timestamp. The report exposes raw and shrinkage-calibrated out-of-sample scores, plus train/test execution results. Costs are modeled conservatively as proportional fees and half-spread slippage; real venue fee schedules and queue position require venue-specific adapters and should be added before live decisions.

## Improvement opportunities

The reference backtester has richer venue adapters and replay infrastructure; this terminal trades breadth for auditability. The next extensions are event-level order-book replay, multi-market correlated positions, proper isotonic/Platt calibration with nested cross-validation, and vendor adapters with immutable raw-data snapshots.

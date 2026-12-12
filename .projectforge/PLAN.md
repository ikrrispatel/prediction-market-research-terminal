# Project plan

## Scope

Build a reproducible Python research terminal for binary prediction markets. The first release covers CSV/JSONL ingestion, strict chronological train/test splits, probability calibration diagnostics, a threshold strategy, explicit fees/slippage, mark-to-market equity, and deterministic JSON/CSV reports.

## Acceptance criteria

- Brier score, log loss, calibration bins, reliability gap, and weighted calibration error are tested.
- Backtests never use post-split outcomes to form signals; fees and slippage are recorded per fill.
- Execution simulation handles partial fills, cash/position conservation, and settlement.
- A seeded demo produces reproducible train/test results and a benchmark command.
- README, architecture, license review, CI, security configuration, and profile-sync review are present.

## Integration order

1. Research domain and metrics.
2. Ingestion, backtest, and report CLI.
3. Tests and deterministic demo artifacts.
4. Documentation, CI, security, benchmark, and final gate.

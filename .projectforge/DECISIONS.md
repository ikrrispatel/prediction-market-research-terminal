# Engineering decisions

- 2026-12-12: Use Python standard library only. This keeps the research kernel portable and makes the demo reproducible without downloading a dependency stack; data science integrations can be layered later.
- 2026-12-12: Store market observations as immutable dataclasses and require UTC ISO timestamps. Chronological ordering is enforced at the backtest boundary to prevent look-ahead bias.
- 2026-12-12: Model a binary contract as a YES share priced in [0, 1]. Entry cost is price plus proportional fee plus half-spread slippage; settlement pays 1.0 for a winning YES share.
- 2026-12-12: Calibrate with a smoothed histogram estimator and report out-of-sample diagnostics. No claim is made that calibration improves the predictor; the report compares raw and calibrated probabilities.
- 2026-12-12: Reference repositories were studied for architecture and behavior only. No source code or assets were copied.
- 2026-12-12: Use Polymarket Data API v2 for current public price history. The legacy CLOB `/prices-history` route returned HTTP 410 with a migration notice; the v2 route accepts `token_id` and paginated history. The collector preserves that migration fact in its manifest.
- 2026-12-12: Use DuckDB as the local analytical store and Parquet as the interchange format. Raw API responses remain content-addressed JSON cache files; derived tables are rebuildable and are not committed to Git.
- 2026-12-12: The research interface is a generated, dependency-free HTML artifact with SVG plots. It is a report viewer, not a trading UI, and never sends orders.

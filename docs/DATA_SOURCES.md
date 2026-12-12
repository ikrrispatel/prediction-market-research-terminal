# Data sources and provenance

## Polymarket public APIs

- Gamma market metadata: [`gamma-api.polymarket.com/markets`](https://gamma-api.polymarket.com/markets), paginated with `limit` and `offset`.
- Current price history: [`data-api.polymarket.com/v2/prices-history`](https://data-api.polymarket.com/v2/prices-history), queried with `token_id`, `interval`, `limit`, and cursor pagination.
- Researcher-oriented API explanation: [Polymarket Institute data guide](https://institute.polymarket.com/data).

The legacy CLOB `/prices-history` route was tested on 2026-12-12 and returned HTTP 410 with a migration notice. The collector uses the migrated v2 route and preserves request URLs in the raw cache.

## Resolved calibration snapshot

For resolved-outcome calibration only, the optional adapter downloads Polymarket View's `accuracy.csv` snapshot. The publisher describes it as CC BY 4.0 and provides 1,815 source rows with prices 30, 7, and 1 days before close. The 2026-12-12 run retained 4,900 non-missing checkpoint rows. Run `make resolved-snapshot`; the generated report records the source hash and metrics. This dataset is not mixed into the active-market execution replay because its checkpoints are sparse and it does not provide order-book depth.

## Collected evidence

The 2026-12-12 collection fetched 200 active markets and 263,843 price observations. See `reports/data-collection-2026-12-12.json` for query parameters, time coverage, row-quality counters, and Parquet hashes. The local DuckDB, Parquet, and content-addressed JSON cache are ignored from Git because they are generated data artifacts.

The active-market run has no resolution labels and covers roughly one day. It is suitable for ingestion/storage/replay validation, not for claiming resolved-market calibration. A resolved-market study requires an additional licensed/public snapshot or a future API backfill with outcome joins.

## Data model

`market_metadata` contains identity, question, token, lifecycle fields, and source URL. `price_observations` contains token-level timestamps, prices, resolution granularity, and source URL. These tables are not conflated with trades or order-book updates. The current public history route does not provide full L2 depth, so the simulator documents its spread/volume assumptions instead of inventing depth.

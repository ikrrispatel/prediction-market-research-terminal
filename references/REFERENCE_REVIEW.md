# Reference repository review

Re-reviewed 2026-12-12 using the public READMEs, current repository trees, Serena symbol overviews, and selective Repomix snapshots. No source code or assets were copied.

## Ito-Markets/polymarket-universe

Strengths: a clear terminal framing; 546k+ market metadata archive; graph/category/country/timeline surfaces; local static exports for fast startup; a WebGL fallback that keeps the interface readable.

Limitations: read-only visualization; upstream ETL is not included; title search is not semantic; the README acknowledges internally inconsistent status counts; no price calibration, event replay, transaction-cost model, or statistical experiment layer.

Upgrade adopted here: preserve the research-terminal discipline and explicit data surfaces, but put provenance, normalized observations, validation, and reproducible analysis ahead of decorative 3D views. The generated HTML report uses only research-useful plots and tables.

## evan-kolberg/prediction-market-backtesting

Strengths: mature Nautilus-based architecture; venue adapters; staged loading and materialized caches; explicit fee/fill models; book replay; multi-market runners; extensive charting and regression coverage.

Limitations: heavyweight runtime and vendor-specific paths; the README explicitly distinguishes current Kalshi plumbing from a public runnable path; exact reproduction depends on data/vendor availability; breadth increases setup and operational complexity.

Upgrade adopted here: independently implement a smaller auditable kernel with explicit assumptions, cursor pagination, content-addressed HTTP caching, DuckDB/Parquet storage, calibration decomposition, Kelly/risk functions, bootstrap intervals, and deterministic tests. The project documents that it does not yet have licensed full L2 historical depth.

## Tool boundary

Context7 was not available in the configured tool registry, so current API behavior was checked against the Polymarket Institute guide and the live public endpoint. REA was not used because this project has no native binary, managed artifact, or browser bundle requiring reverse engineering; source behavior was covered with Serena, Repomix, unit/integration/property tests, and direct read-only API probes.

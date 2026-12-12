# Publication readiness

Status: publicly released as `v1.0.0` after user approval, strict ProjectForge validation, and successful GitHub Actions CI.

## Evidence

- Implementation is independently authored; reference license review is in `references/LICENSE_REVIEW.md`.
- Demo is deterministic and synthetic. It reports raw/shrunk out-of-sample calibration, a constant baseline, Brier decomposition, bootstrap interval, risk, Kelly, and train/test execution costs without claiming live performance.
- Public active-market ingestion: 200 markets, 263,843 genuine price observations, 400 paginated history requests, 0 invalid rows, 0 duplicates, 0 request errors. Coverage was 2026-12-11T21:27Z through 2026-12-12T21:28Z; no resolution labels were present. Evidence: `reports/data-collection-2026-12-12.json`.
- Public resolved calibration snapshot: 1,815 source rows, 4,900 non-missing checkpoints, CC BY 4.0, SHA-256 `cae50d5b754cf8e035b381352f300410b953195ed8d0ec732a9cf5b1cf58f495`. Brier 0.08113, log loss 0.25585, reliability gap 0.01925. Evidence: `reports/resolved-calibration.json`.
- Tests: 16 passed, including unit, integration, invalid-input, ingestion/storage, property-based, and regression-style algorithm checks; coverage is 87% total statements (617 statements).
- Quality gate: PASS on 2026-12-12. Ruff, Gitleaks, Trivy, and Semgrep passed with zero findings.
- Benchmark: deterministic single-process workload on macOS 27 arm64, Mac16,8, 12 CPUs, 24 GiB RAM, Python 3.15.3. Throughput was 1.07M rows/s at 1,000 rows, 1.33M rows/s at 10,000 rows, and 1.23M rows/s at 100,000 rows; max RSS was approximately 20.9/24.0/53.9 MiB. Evidence: `reports/benchmark.json` and `benchmarks/run_benchmark.py`.

## Remaining review items

- Confirm the scope and wording of the README and generated dashboard.
- Decide whether a longer resolved historical snapshot with redistribution rights is required before release; current public v2 API coverage for active markets is short-window and the resolved snapshot is a separate CC BY research sample.
- Review API terms and rate limits before any scheduled collection.
- Public repository: https://github.com/ikrrispatel/prediction-market-research-terminal
- GitHub Actions CI passed on the publication commit; v1.0.0 release is available at the public repository.
- Remaining limitations are methodological: active-market API coverage is short-window, the resolved sample is a separate CC BY calibration dataset, and historical L2 depth is unavailable for realistic order-book replay.

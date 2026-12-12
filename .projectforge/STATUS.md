# Project status

- Phase: published-v1.0.0
- Current objective: maintain the public research and simulation platform
- Last validation: strict ProjectForge gate passed locally; GitHub Actions CI passed on dabe30d; v1.0.0 published
- Open limitations: public API history is short-window for active markets; resolved calibration uses a separate CC BY sample; no live trading or historical L2 replay
- Next action: future improvements require a new scoped change and fresh evidence

## Validation evidence

- `scripts/validate_vaults.sh`: PASS (all five curated collections schema-valid; IDs unique)
- Serena: reference symbol overviews for market-universe state, fill model, fee model, and report pipeline
- Repomix v1.19.0: selective snapshots of both user-specified reference repositories; no suspicious files detected
- `uv run pytest`: 16 passed after the final dashboard regression test
- `uv run coverage report`: 87% total statement coverage across 617 statements
- `ruff check .`: PASS
- `gitleaks dir --redact`: PASS, no leaks
- `trivy fs --scanners vuln,secret,misconfig`: PASS, 0 vulnerabilities
- `semgrep scan --config semgrep.yml`: PASS, 0 findings
- `benchmarks/run_benchmark.py`: measured 1,000 / 10,000 / 100,000 row workloads; see `reports/benchmark.json`

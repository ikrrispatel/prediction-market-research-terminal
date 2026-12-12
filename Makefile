.PHONY: test lint demo benchmark collect resolved-snapshot dashboard

UV_CACHE_DIR ?= /tmp/projectforge-uv-cache

test:
	UV_CACHE_DIR=$(UV_CACHE_DIR) uv run pytest

lint:
	ruff check .

demo:
	PYTHONPATH=. python3 -m pmrt.cli data/demo.csv --output reports/demo-backtest.json

benchmark:
	PYTHONPATH=. python3 -m timeit -s 'from pmrt.ingest import load_observations; from pmrt.report import build_report; x=load_observations("data/demo.csv")' 'build_report(x)'
	PYTHONPATH=. UV_CACHE_DIR=$(UV_CACHE_DIR) uv run python benchmarks/run_benchmark.py --output reports/benchmark.json

collect:
	UV_CACHE_DIR=$(UV_CACHE_DIR) uv run python -m pmrt.collector_cli --max-markets=1000

resolved-snapshot:
	PYTHONPATH=. python3 -m pmrt.public_dataset_cli

dashboard:
	PYTHONPATH=. python3 -m pmrt.dashboard data/demo.csv --output reports/research-dashboard.html

.PHONY: test lint demo benchmark

UV_CACHE_DIR ?= /tmp/projectforge-uv-cache

test:
	UV_CACHE_DIR=$(UV_CACHE_DIR) uv run pytest

lint:
	ruff check .

demo:
	PYTHONPATH=. python3 -m pmrt.cli data/demo.csv --output reports/demo-backtest.json

benchmark:
	PYTHONPATH=. python3 -m timeit -s 'from pmrt.ingest import load_observations; from pmrt.report import build_report; x=load_observations("data/demo.csv")' 'build_report(x)'

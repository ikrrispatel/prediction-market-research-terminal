.PHONY: test lint demo benchmark

test:
	PYTHONPATH=. python -m pytest

lint:
	ruff check .

demo:
	PYTHONPATH=. python -m pmrt.cli data/demo.csv --output reports/demo-backtest.json

benchmark:
	PYTHONPATH=. python -m timeit -s 'from pmrt.ingest import load_observations; from pmrt.report import build_report; x=load_observations("data/demo.csv")' 'build_report(x)'

from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from .data import collect_public_data


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect public Polymarket price histories into DuckDB and Parquet")
    parser.add_argument("--cache-dir", default=".data/http-cache")
    parser.add_argument("--database", default=".data/polymarket.duckdb")
    parser.add_argument("--max-markets", type=int, default=1000)
    parser.add_argument("--interval", default="1d", choices=["1d", "1h", "6h", "1w"])
    parser.add_argument("--closed", action="store_true", help="collect closed markets; default collects active markets")
    args = parser.parse_args()
    stats = collect_public_data(args.cache_dir, args.database, max_markets=args.max_markets, interval=args.interval, closed=args.closed)
    print(json.dumps({"database": args.database, **asdict(stats)}, indent=2))


if __name__ == "__main__":
    main()

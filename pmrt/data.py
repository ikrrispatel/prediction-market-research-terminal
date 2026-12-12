"""Public-data collection and local analytical storage.

The collector is deliberately explicit about provenance: every response is cached by
request hash, every normalized row has a source URL, and missing/invalid rows are
counted instead of silently replaced.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import duckdb

GAMMA_URL = "https://gamma-api.polymarket.com/markets"
HISTORY_URL = "https://data-api.polymarket.com/v2/prices-history"


@dataclass(frozen=True, slots=True)
class MarketMetadata:
    market_id: str
    condition_id: str
    question: str
    token_id: str
    outcome: int | None
    start_time: str | None
    end_time: str | None
    source_url: str


@dataclass(frozen=True, slots=True)
class PriceObservation:
    market_id: str
    token_id: str
    timestamp: str
    price: float
    resolution_seconds: int | None
    source_url: str


@dataclass(slots=True)
class CollectionStats:
    market_pages: int = 0
    markets_seen: int = 0
    markets_kept: int = 0
    history_requests: int = 0
    observations_seen: int = 0
    observations_kept: int = 0
    invalid_rows: int = 0
    duplicates: int = 0
    request_errors: int = 0


class CachedJsonClient:
    def __init__(self, cache_dir: str | Path, timeout: float = 30.0, retries: int = 3) -> None:
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout
        self.retries = retries

    def get(self, url: str, params: dict[str, Any]) -> tuple[dict | list, str]:
        query = urlencode(sorted((key, value) for key, value in params.items() if value is not None))
        full_url = f"{url}?{query}" if query else url
        digest = hashlib.sha256(full_url.encode()).hexdigest()
        cache_path = self.cache_dir / f"{digest}.json"
        if cache_path.exists():
            return json.loads(cache_path.read_text()), full_url
        request = Request(full_url, headers={"Accept": "application/json", "User-Agent": "pmrt-research/0.2"})
        last_error: Exception | None = None
        for attempt in range(self.retries):
            try:
                with urlopen(request, timeout=self.timeout) as response:
                    payload = json.loads(response.read())
                cache_path.write_text(json.dumps(payload, separators=(",", ":")))
                return payload, full_url
            except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
                last_error = error
                if attempt + 1 < self.retries:
                    time.sleep(0.5 * 2**attempt)
        raise RuntimeError(f"request failed after {self.retries} attempts: {full_url}") from last_error


def _json_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        try:
            decoded = json.loads(value)
            return decoded if isinstance(decoded, list) else []
        except json.JSONDecodeError:
            return []
    return []


def _resolved_outcome(record: dict[str, Any]) -> int | None:
    prices = _json_list(record.get("outcomePrices"))
    if len(prices) >= 2:
        try:
            values = [float(prices[0]), float(prices[1])]
            if max(values) >= 0.99 and min(values) <= 0.01:
                return int(values[0] >= values[1])
        except (TypeError, ValueError):
            pass
    return None


def normalize_markets(payload: list[dict[str, Any]], stats: CollectionStats, limit: int | None = None) -> list[MarketMetadata]:
    result: list[MarketMetadata] = []
    seen: set[tuple[str, str]] = set()
    for record in payload[:limit]:
        stats.markets_seen += 1
        tokens = _json_list(record.get("clobTokenIds"))
        condition_id = str(record.get("conditionId", ""))
        market_id = str(record.get("id", ""))
        if not market_id or not condition_id or not tokens:
            stats.invalid_rows += 1
            continue
        key = (condition_id, str(tokens[0]))
        if key in seen:
            stats.duplicates += 1
            continue
        seen.add(key)
        result.append(MarketMetadata(market_id, condition_id, str(record.get("question", "")), str(tokens[0]), _resolved_outcome(record), record.get("startDate"), record.get("endDate"), GAMMA_URL))
    stats.markets_kept += len(result)
    return result


def normalize_history(market: MarketMetadata, payload: dict[str, Any], stats: CollectionStats, source_url: str) -> list[PriceObservation]:
    rows = payload.get("data", []) if isinstance(payload, dict) else []
    if not isinstance(rows, list):
        stats.invalid_rows += 1
        return []
    result: list[PriceObservation] = []
    seen: set[tuple[str, int]] = set()
    for row in rows:
        stats.observations_seen += 1
        try:
            timestamp = int(row["timestamp"])
            price = float(row["price"])
            if not 0 <= price <= 1:
                raise ValueError("price out of range")
            key = (market.token_id, timestamp)
            if key in seen:
                stats.duplicates += 1
                continue
            seen.add(key)
            result.append(PriceObservation(market.market_id, market.token_id, datetime.fromtimestamp(timestamp, tz=UTC).isoformat(), price, int(row["resolution_seconds"]) if row.get("resolution_seconds") is not None else None, source_url))
        except (KeyError, TypeError, ValueError, OverflowError):
            stats.invalid_rows += 1
    stats.observations_kept += len(result)
    return result


def collect_public_data(cache_dir: str | Path, database_path: str | Path, max_markets: int = 1000, market_page_size: int = 100, interval: str = "1d", closed: bool = False) -> CollectionStats:
    """Fetch closed markets and their public token histories into DuckDB/Parquet."""
    client = CachedJsonClient(cache_dir)
    stats = CollectionStats()
    markets: list[MarketMetadata] = []
    offset = 0
    while len(markets) < max_markets:
        payload, _ = client.get(GAMMA_URL, {"closed": str(closed).lower(), "active": str(not closed).lower(), "limit": market_page_size, "offset": offset})
        if not isinstance(payload, list) or not payload:
            break
        stats.market_pages += 1
        markets.extend(normalize_markets(payload, stats, max_markets - len(markets)))
        offset += len(payload)
    observations: list[PriceObservation] = []
    for market in markets:
        try:
            cursor: str | None = None
            while True:
                payload, source_url = client.get(HISTORY_URL, {"token_id": market.token_id, "interval": interval, "limit": 1000, "cursor": cursor})
                stats.history_requests += 1
                observations.extend(normalize_history(market, payload, stats, source_url))
                pagination = payload.get("pagination", {}) if isinstance(payload, dict) else {}
                next_cursor = pagination.get("next_cursor") if isinstance(pagination, dict) else None
                if not pagination.get("has_more") or not next_cursor or next_cursor == cursor:
                    break
                cursor = str(next_cursor)
        except RuntimeError:
            stats.request_errors += 1
    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(str(database_path))
    connection.execute("CREATE OR REPLACE TABLE market_metadata (market_id VARCHAR, condition_id VARCHAR, question VARCHAR, token_id VARCHAR, outcome INTEGER, start_time VARCHAR, end_time VARCHAR, source_url VARCHAR)")
    connection.execute("CREATE OR REPLACE TABLE price_observations (market_id VARCHAR, token_id VARCHAR, timestamp VARCHAR, price DOUBLE, resolution_seconds INTEGER, source_url VARCHAR)")
    if markets:
        connection.executemany("INSERT INTO market_metadata VALUES (?, ?, ?, ?, ?, ?, ?, ?)", [tuple(asdict(item).values()) for item in markets])
    if observations:
        connection.executemany("INSERT INTO price_observations VALUES (?, ?, ?, ?, ?, ?)", [tuple(asdict(item).values()) for item in observations])
    connection.execute(f"COPY market_metadata TO '{database_path.with_suffix('.markets.parquet')}' (FORMAT PARQUET)")
    connection.execute(f"COPY price_observations TO '{database_path.with_suffix('.observations.parquet')}' (FORMAT PARQUET)")
    connection.execute("CREATE OR REPLACE TABLE collection_manifest AS SELECT ? AS collected_at, ? AS stats_json", [datetime.now(UTC).isoformat(), json.dumps(asdict(stats), sort_keys=True)])
    connection.close()
    return stats

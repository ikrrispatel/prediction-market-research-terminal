from __future__ import annotations

import csv
import json
from datetime import UTC, datetime
from pathlib import Path

from .domain import MarketObservation


def _parse_row(row: dict[str, str | float | int | None]) -> MarketObservation:
    timestamp = datetime.fromisoformat(str(row["timestamp"]))
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=UTC)
    return MarketObservation(
        market_id=str(row["market_id"]),
        timestamp=timestamp,
        probability=float(row["probability"]),
        outcome=None if row.get("outcome") in (None, "", "null") else int(row["outcome"]),
        spread=float(row.get("spread", 0.02)),
        volume=float(row.get("volume", 100.0)),
    )


def load_observations(path: str | Path) -> list[MarketObservation]:
    path = Path(path)
    if path.suffix == ".jsonl":
        rows = (json.loads(line) for line in path.read_text().splitlines() if line.strip())
    elif path.suffix == ".csv":
        rows = csv.DictReader(path.open(newline=""))
    else:
        raise ValueError("supported formats are .csv and .jsonl")
    observations = [_parse_row(row) for row in rows]
    return sorted(observations, key=lambda item: (item.timestamp, item.market_id))

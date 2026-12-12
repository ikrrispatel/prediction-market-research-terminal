"""Adapters for openly published resolved-market research snapshots."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

POLYMARKET_VIEW_ACCURACY_URL = "https://polymarkettrader.com/api/v1/accuracy.csv"


@dataclass(frozen=True, slots=True)
class ResolvedCheckpoint:
    event_slug: str
    question: str
    category: str
    checkpoint_days: int
    timestamp: datetime
    probability: float
    outcome: int
    volume: float


def download_resolved_snapshot(path: str | Path, url: str = POLYMARKET_VIEW_ACCURACY_URL) -> int:
    """Download the CC BY 4.0 snapshot without transforming or fabricating rows."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(urlopen(Request(url, headers={"User-Agent": "pmrt-research/0.2", "Accept": "text/csv"}), timeout=30).read())
    return sum(1 for _ in csv.DictReader(path.open()))


def load_resolved_checkpoints(path: str | Path) -> list[ResolvedCheckpoint]:
    checkpoints: list[ResolvedCheckpoint] = []
    fields = ((30, "price_30d_before_close"), (7, "price_7d_before_close"), (1, "price_1d_before_close"))
    with Path(path).open() as handle:
        for row in csv.DictReader(handle):
            try:
                closed = datetime.fromisoformat(row["closed"])
                outcome = int(row["first_outcome_won"])
            except (KeyError, TypeError, ValueError):
                continue
            for days, field in fields:
                try:
                    price = float(row[field])
                    if 0 <= price <= 1:
                        checkpoints.append(ResolvedCheckpoint(row["event_slug"], row["question"], row["category"], days, closed - timedelta(days=days), price, outcome, float(row["volume"])))
                except (KeyError, TypeError, ValueError):
                    continue
    return checkpoints

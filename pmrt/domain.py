from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


def _check_probability(value: float, label: str) -> None:
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{label} must be in [0, 1], got {value}")


@dataclass(frozen=True, slots=True)
class MarketObservation:
    market_id: str
    timestamp: datetime
    probability: float
    outcome: int | None
    spread: float = 0.02
    volume: float = 100.0

    def __post_init__(self) -> None:
        _check_probability(self.probability, "probability")
        if self.outcome not in (None, 0, 1):
            raise ValueError("outcome must be None, 0, or 1")
        if self.spread < 0 or self.volume < 0:
            raise ValueError("spread and volume must be non-negative")


@dataclass(frozen=True, slots=True)
class Fill:
    market_id: str
    timestamp: datetime
    side: str
    quantity: float
    price: float
    fee: float
    slippage: float


@dataclass(frozen=True, slots=True)
class BacktestResult:
    split: str
    initial_cash: float
    final_cash: float
    settled_pnl: float
    fees: float
    slippage: float
    fills: tuple[Fill, ...]
    equity_curve: tuple[float, ...]
    position_curve: tuple[float, ...]

    @property
    def return_pct(self) -> float:
        return (self.final_cash / self.initial_cash - 1.0) * 100.0

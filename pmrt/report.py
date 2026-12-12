from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .backtest import ExecutionConfig, run_threshold_backtest
from .domain import MarketObservation
from .metrics import calibration_summary, shrink_to_base_rate

DEFAULT_CONFIG = ExecutionConfig()


def chronological_split(observations: list[MarketObservation], train_fraction: float = 0.7) -> tuple[list[MarketObservation], list[MarketObservation]]:
    if not 0 < train_fraction < 1:
        raise ValueError("train_fraction must be between 0 and 1")
    ordered = sorted(observations, key=lambda x: (x.timestamp, x.market_id))
    cut = max(1, min(len(ordered) - 1, int(len(ordered) * train_fraction)))
    return ordered[:cut], ordered[cut:]


def build_report(observations: list[MarketObservation], config: ExecutionConfig | None = None) -> dict:
    config = config or DEFAULT_CONFIG
    train, test = chronological_split(observations)
    train_y = [x.outcome for x in train if x.outcome is not None]
    test_y = [x.outcome for x in test if x.outcome is not None]
    test_p = [x.probability for x in test if x.outcome is not None]
    calibrated_test_p = shrink_to_base_rate(test_p, train_y, strength=10.0) if train_y else test_p
    train_result = run_threshold_backtest(train, "train", config=config)
    test_result = run_threshold_backtest(test, "test", config=config)
    return {"observations": len(observations), "split": {"train": len(train), "test": len(test)}, "calibration": {"raw_test": calibration_summary(test_p, test_y), "shrunk_test": calibration_summary(calibrated_test_p, test_y)}, "backtest": {"train": asdict(train_result), "test": asdict(test_result)}}


def write_report(report: dict, path: str | Path) -> None:
    Path(path).write_text(json.dumps(report, indent=2, default=str) + "\n")

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CalibrationBin:
    lower: float
    upper: float
    count: int
    mean_probability: float
    empirical_frequency: float

    @property
    def gap(self) -> float:
        return self.mean_probability - self.empirical_frequency


def _validated(probabilities: Iterable[float], outcomes: Iterable[int]) -> tuple[list[float], list[int]]:
    probs, ys = list(probabilities), list(outcomes)
    if len(probs) != len(ys) or not probs:
        raise ValueError("probabilities and outcomes must be non-empty and equally sized")
    if any(not 0 <= p <= 1 for p in probs) or any(y not in (0, 1) for y in ys):
        raise ValueError("probabilities must be in [0, 1] and outcomes must be binary")
    return probs, ys


def brier_score(probabilities: Iterable[float], outcomes: Iterable[int]) -> float:
    probs, ys = _validated(probabilities, outcomes)
    return sum((p - y) ** 2 for p, y in zip(probs, ys)) / len(probs)


def log_loss(probabilities: Iterable[float], outcomes: Iterable[int], epsilon: float = 1e-12) -> float:
    probs, ys = _validated(probabilities, outcomes)
    return -sum(y * math.log(max(p, epsilon)) + (1 - y) * math.log(max(1 - p, epsilon)) for p, y in zip(probs, ys)) / len(probs)


def calibration_bins(probabilities: Iterable[float], outcomes: Iterable[int], bins: int = 10) -> list[CalibrationBin]:
    if bins < 2:
        raise ValueError("bins must be at least 2")
    probs, ys = _validated(probabilities, outcomes)
    result = []
    for index in range(bins):
        lower, upper = index / bins, (index + 1) / bins
        members = [(p, y) for p, y in zip(probs, ys) if lower <= p < upper or (index == bins - 1 and p == upper)]
        if members:
            result.append(CalibrationBin(lower, upper, len(members), sum(p for p, _ in members) / len(members), sum(y for _, y in members) / len(members)))
    return result


def calibration_summary(probabilities: Iterable[float], outcomes: Iterable[int], bins: int = 10) -> dict[str, float | int]:
    probs, ys = _validated(probabilities, outcomes)
    calibration = calibration_bins(probs, ys, bins)
    return {
        "count": len(probs),
        "brier": brier_score(probs, ys),
        "log_loss": log_loss(probs, ys),
        "reliability_gap": sum(abs(item.gap) * item.count for item in calibration) / len(probs),
        "max_bin_gap": max((abs(item.gap) for item in calibration), default=0.0),
    }


def shrink_to_base_rate(probabilities: Iterable[float], outcomes: Iterable[int], strength: float = 10.0) -> list[float]:
    """A leakage-safe empirical-Bayes shrinkage calibrator fitted on the supplied sample."""
    probs, ys = list(probabilities), list(outcomes)
    if not probs or not ys or any(not 0 <= p <= 1 for p in probs) or any(y not in (0, 1) for y in ys):
        raise ValueError("probabilities and outcomes must be non-empty and valid")
    if strength < 0:
        raise ValueError("strength must be non-negative")
    base = sum(ys) / len(ys)
    return [(p * len(ys) + base * strength) / (len(ys) + strength) for p in probs]

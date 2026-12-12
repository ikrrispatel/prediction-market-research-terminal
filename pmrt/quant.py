"""Pure quantitative research functions with explicit assumptions."""

from __future__ import annotations

import itertools
import math
import random
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from statistics import mean, pstdev

from .metrics import calibration_bins


@dataclass(frozen=True, slots=True)
class BrierDecomposition:
    score: float
    uncertainty: float
    resolution: float
    reliability: float
    within_bin_variance: float


def brier_decomposition(probabilities: Sequence[float], outcomes: Sequence[int], bins: int = 10) -> BrierDecomposition:
    if len(probabilities) != len(outcomes) or not probabilities:
        raise ValueError("probabilities and outcomes must have equal non-zero length")
    base = sum(outcomes) / len(outcomes)
    score = sum((p - y) ** 2 for p, y in zip(probabilities, outcomes)) / len(outcomes)
    uncertainty = base * (1 - base)
    resolution = sum(item.count / len(outcomes) * (item.empirical_frequency - base) ** 2 for item in calibration_bins(probabilities, outcomes, bins))
    reliability = sum(item.count / len(outcomes) * item.gap**2 for item in calibration_bins(probabilities, outcomes, bins))
    within_bin_variance = sum(item.count / len(outcomes) * sum((probabilities[index] - item.mean_probability) ** 2 for index in range(len(probabilities)) if item.lower <= probabilities[index] < item.upper or (item.upper == 1 and probabilities[index] == 1)) / item.count for item in calibration_bins(probabilities, outcomes, bins))
    return BrierDecomposition(score, uncertainty, resolution, reliability, within_bin_variance)


def expected_value(probability: float, entry_price: float, fee_rate: float = 0.0, slippage: float = 0.0, payout: float = 1.0) -> float:
    if not 0 <= probability <= 1 or not 0 <= entry_price <= payout or fee_rate < 0 or slippage < 0:
        raise ValueError("invalid probability, price, fee, or slippage")
    effective = entry_price + slippage
    cost = effective * (1 + fee_rate)
    return probability * payout - cost


def fractional_kelly(probability: float, price: float, fraction: float = 0.25, max_fraction: float = 0.10) -> float:
    """Return a capped fraction of bankroll for a binary YES contract."""
    if not 0 <= probability <= 1 or not 0 < price < 1 or not 0 <= fraction <= 1 or not 0 < max_fraction <= 1:
        raise ValueError("invalid Kelly inputs")
    odds = (1 - price) / price
    full_kelly = (probability * odds - (1 - probability)) / odds
    return max(0.0, min(max_fraction, fraction * full_kelly))


def drawdown(equity: Sequence[float]) -> tuple[list[float], float]:
    if not equity or any(value <= 0 for value in equity):
        raise ValueError("equity must be positive and non-empty")
    peak = equity[0]
    series: list[float] = []
    for value in equity:
        peak = max(peak, value)
        series.append(value / peak - 1)
    return series, min(series)


def risk_summary(equity: Sequence[float], periods_per_year: float = 365.0) -> dict[str, float]:
    dd, maximum = drawdown(equity)
    returns = [b / a - 1 for a, b in itertools.pairwise(equity) if a > 0]
    volatility = pstdev(returns) if len(returns) > 1 else 0.0
    annualized = mean(returns) * periods_per_year if returns else 0.0
    return {"max_drawdown": maximum, "volatility": volatility, "annualized_mean_return": annualized, "sharpe_like": annualized / (volatility * math.sqrt(periods_per_year)) if volatility else 0.0, "last_drawdown": dd[-1]}


def bootstrap_mean_ci(values: Iterable[float], iterations: int = 2000, seed: int = 7, confidence: float = 0.95) -> tuple[float, float]:
    sample = list(values)
    if not sample or iterations < 100 or not 0 < confidence < 1:
        raise ValueError("invalid bootstrap inputs")
    rng = random.Random(seed)
    means = [mean(rng.choice(sample) for _ in sample) for _ in range(iterations)]
    means.sort()
    tail = (1 - confidence) / 2
    return means[math.floor(tail * iterations)], means[math.floor((1 - tail) * iterations) - 1]


def walk_forward_splits(observations: Sequence, train_size: int, test_size: int, step: int | None = None) -> list[tuple[Sequence, Sequence]]:
    if train_size <= 0 or test_size <= 0:
        raise ValueError("train_size and test_size must be positive")
    step = step or test_size
    if step <= 0:
        raise ValueError("step must be positive")
    return [(observations[start : start + train_size], observations[start + train_size : start + train_size + test_size]) for start in range(0, max(0, len(observations) - train_size - test_size + 1), step)]


def pairwise_correlation(series_a: Sequence[float], series_b: Sequence[float]) -> float:
    if len(series_a) != len(series_b) or len(series_a) < 2:
        raise ValueError("correlation inputs must have equal length >= 2")
    ma, mb = mean(series_a), mean(series_b)
    numerator = sum((a - ma) * (b - mb) for a, b in zip(series_a, series_b))
    denominator = math.sqrt(sum((a - ma) ** 2 for a in series_a) * sum((b - mb) ** 2 for b in series_b))
    return numerator / denominator if denominator else 0.0

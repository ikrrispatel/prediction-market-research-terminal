from datetime import UTC, datetime, timedelta

import pytest

from pmrt.backtest import ExecutionConfig, run_threshold_backtest
from pmrt.domain import MarketObservation
from pmrt.report import chronological_split


def obs(i, p, outcome):
    return MarketObservation("m", datetime(2025, 1, 1, tzinfo=UTC) + timedelta(days=i), p, outcome, spread=0.04, volume=10)


def test_costs_are_recorded_and_reduce_cash():
    result = run_threshold_backtest([obs(0, 0.7, None), obs(1, 0.9, 1)], "test", config=ExecutionConfig(fee_rate=0.1, entry_threshold=0.1))
    assert result.fills and result.fees > 0 and result.slippage > 0
    assert result.final_cash > result.initial_cash


def test_split_is_chronological_and_non_empty():
    train, test = chronological_split([obs(2, .5, 0), obs(0, .5, 1), obs(1, .5, 0)])
    assert len(train) == 2 and len(test) == 1
    assert train[-1].timestamp < test[0].timestamp


def test_invalid_observation_is_rejected():
    with pytest.raises(ValueError):
        MarketObservation("bad", datetime.now(UTC), 1.2, 0)

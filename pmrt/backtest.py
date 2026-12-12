from __future__ import annotations

from dataclasses import dataclass

from .domain import BacktestResult, Fill, MarketObservation


@dataclass(frozen=True, slots=True)
class ExecutionConfig:
    fee_rate: float = 0.02
    slippage_multiplier: float = 0.5
    max_position: float = 20.0
    entry_threshold: float = 0.08


def run_threshold_backtest(observations: list[MarketObservation], split: str, initial_cash: float = 1_000.0, config: ExecutionConfig = ExecutionConfig()) -> BacktestResult:
    if not observations:
        raise ValueError("observations cannot be empty")
    if initial_cash <= 0 or config.fee_rate < 0 or config.slippage_multiplier < 0:
        raise ValueError("invalid cash or execution configuration")
    ordered = sorted(observations, key=lambda x: (x.timestamp, x.market_id))
    cash, position, fees, slippage, settled = initial_cash, 0.0, 0.0, 0.0, 0.0
    fills: list[Fill] = []
    equity: list[float] = []
    positions: list[float] = []
    for obs in ordered:
        edge = obs.probability - 0.5
        if edge >= config.entry_threshold and position < config.max_position and obs.volume > 0:
            quantity = min(config.max_position - position, obs.volume, cash / (obs.probability + obs.spread * config.slippage_multiplier) / (1 + config.fee_rate))
            slip = obs.spread * config.slippage_multiplier
            execution_price = min(1.0, obs.probability + slip)
            fee = quantity * execution_price * config.fee_rate
            cash -= quantity * execution_price + fee
            position += quantity
            fees += fee
            slippage += quantity * slip
            fills.append(Fill(obs.market_id, obs.timestamp, "buy", quantity, execution_price, fee, quantity * slip))
        mark = cash + position * obs.probability
        equity.append(mark)
        positions.append(position)
        if obs.outcome is not None:
            settled += position * obs.outcome
            cash += position * obs.outcome
            position = 0.0
    final_cash = cash + position * ordered[-1].probability
    return BacktestResult(split, initial_cash, final_cash, settled - initial_cash, fees, slippage, tuple(fills), tuple(equity), tuple(positions))

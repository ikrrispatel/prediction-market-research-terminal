# Quantitative methodology

## Forecast quality

Prices are interpreted as YES-token probabilities in `[0, 1]`. Brier score is the mean squared probability error and log loss is the clipped Bernoulli negative log likelihood. Reliability diagrams bin forecasts and compare mean forecast to empirical frequency. The report includes a constant base-rate baseline and an empirical-Bayes shrinkage transform fitted on training outcomes only.

The Brier decomposition reports uncertainty, resolution, reliability, and within-bin forecast variance. With finite bins, within-bin variance is reported explicitly so the displayed components reconcile to the observed score instead of hiding binning error.

## Research design

Data is sorted by timestamp before splitting. Walk-forward utilities produce non-overlapping train/test windows; no outcome is used before its timestamp. Bootstrap intervals resample per-observation loss with a recorded seed. These are descriptive intervals, not guarantees of stationarity or independence.

## Position sizing and execution

Expected value is `p * payout - (price + slippage) * (1 + fee_rate)`. Fractional Kelly uses binary-contract odds and applies a fractional multiplier and hard bankroll cap. The simulator enforces cash, volume, and position limits; each fill records fee and spread-derived slippage. When order-book depth is unavailable, available market volume is treated as a conservative fill ceiling and spread is used as half-spread price impact.

## Risk

The report includes mark-to-market drawdown, periodic volatility, annualized mean return, and a Sharpe-like ratio. These measures are descriptive for a backtest and are not annualized performance claims.

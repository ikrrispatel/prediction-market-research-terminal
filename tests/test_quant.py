import pytest

from pmrt.quant import (
    bootstrap_mean_ci,
    brier_decomposition,
    drawdown,
    expected_value,
    fractional_kelly,
    pairwise_correlation,
    walk_forward_splits,
)


def test_brier_decomposition_reconciles():
    result = brier_decomposition([0.1, 0.9, 0.8, 0.2], [0, 1, 1, 0], bins=2)
    assert result.score == pytest.approx(result.uncertainty - result.resolution + result.reliability + result.within_bin_variance)


def test_kelly_is_fractional_and_capped():
    assert fractional_kelly(0.8, 0.5, fraction=0.25, max_fraction=0.1) == pytest.approx(0.1)
    assert fractional_kelly(0.4, 0.5) == 0
    assert expected_value(0.6, 0.5, fee_rate=0.02, slippage=0.01) == pytest.approx(0.0798)


def test_risk_and_relationship_boundaries():
    series, maximum = drawdown([100, 120, 90, 110])
    assert series[2] == pytest.approx(-0.25) and maximum == pytest.approx(-0.25)
    assert pairwise_correlation([1, 2, 3], [1, 2, 3]) == pytest.approx(1)
    assert len(walk_forward_splits(list(range(10)), 4, 2, 2)) == 3
    low, high = bootstrap_mean_ci([1, 2, 3], iterations=100, seed=1)
    assert low <= 2 <= high


def test_invalid_quant_inputs_fail_closed():
    with pytest.raises(ValueError):
        fractional_kelly(1.1, 0.5)
    with pytest.raises(ValueError):
        bootstrap_mean_ci([], iterations=100)

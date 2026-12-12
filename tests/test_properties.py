from hypothesis import given
from hypothesis import strategies as st

from pmrt.metrics import brier_score, calibration_bins


@given(st.lists(st.floats(min_value=0, max_value=1, allow_nan=False, allow_infinity=False), min_size=1, max_size=50))
def test_brier_score_is_bounded(probabilities):
    outcomes = [int(p >= 0.5) for p in probabilities]
    assert 0 <= brier_score(probabilities, outcomes) <= 1


@given(st.lists(st.floats(min_value=0, max_value=1, allow_nan=False, allow_infinity=False), min_size=1, max_size=50))
def test_calibration_bins_conserve_observations(probabilities):
    outcomes = [int(p >= 0.5) for p in probabilities]
    assert sum(item.count for item in calibration_bins(probabilities, outcomes, bins=10)) == len(probabilities)

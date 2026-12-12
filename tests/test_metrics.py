from pmrt.metrics import brier_score, calibration_bins, log_loss, shrink_to_base_rate


def test_metrics_are_known_for_two_observations():
    assert brier_score([0.9, 0.2], [1, 0]) == 0.025
    assert round(log_loss([0.9, 0.2], [1, 0]), 6) == 0.164252
    assert len(calibration_bins([0.9, 0.2], [1, 0], bins=2)) == 2


def test_shrinkage_moves_probabilities_toward_training_base_rate():
    result = shrink_to_base_rate([0.9, 0.8], [1, 0], strength=10)
    assert all(0.5 < p < raw for p, raw in zip(result, [0.9, 0.8]))

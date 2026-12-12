from datetime import UTC, datetime

from pmrt.dashboard import render
from pmrt.domain import MarketObservation
from pmrt.report import build_report


def test_dashboard_handles_single_checkpoint_markets():
    observations = [
        MarketObservation("a", datetime(2025, 1, 1, tzinfo=UTC), 0.6, 1),
        MarketObservation("b", datetime(2025, 1, 2, tzinfo=UTC), 0.4, 0),
    ]
    html = render(observations, build_report(observations))
    assert "Need two equal-length market series" in html

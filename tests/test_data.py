import pmrt.data as data
from pmrt.data import CollectionStats, MarketMetadata, normalize_history, normalize_markets


def test_market_normalization_deduplicates_and_counts_invalid_rows():
    stats = CollectionStats()
    markets = normalize_markets([{"id": "1", "conditionId": "c", "question": "Q", "clobTokenIds": '["t"]', "outcomePrices": '["1", "0"]'}, {"id": "1", "conditionId": "c", "question": "Q", "clobTokenIds": '["t"]'}, {"id": "bad", "conditionId": "", "clobTokenIds": []}], stats)
    assert len(markets) == 1 and markets[0].outcome == 1
    assert stats.duplicates == 1 and stats.invalid_rows == 1


def test_history_normalization_rejects_bad_prices_and_duplicate_timestamps():
    stats = CollectionStats()
    market = MarketMetadata("m", "c", "Q", "t", 1, None, None, "source")
    rows = {"data": [{"timestamp": 1, "price": 0.25, "resolution_seconds": 60}, {"timestamp": 1, "price": 0.25}, {"timestamp": 2, "price": 2.0}]}
    result = normalize_history(market, rows, stats, "source?page=1")
    assert len(result) == 1 and stats.duplicates == 1 and stats.invalid_rows == 1


def test_collection_writes_duckdb_and_parquet_with_history_pagination(tmp_path, monkeypatch):
    class FakeClient:
        def __init__(self, *_args, **_kwargs):
            self.history_calls = 0

        def get(self, url, params):
            if url == data.GAMMA_URL:
                return ([{"id": "1", "conditionId": "c", "question": "Q", "clobTokenIds": '["t"]'}] if params["offset"] == 0 else []), url
            self.history_calls += 1
            if self.history_calls == 1:
                return ({"data": [{"timestamp": 1, "price": 0.2}], "pagination": {"has_more": True, "next_cursor": "next"}}, url)
            return ({"data": [{"timestamp": 2, "price": 0.3}], "pagination": {"has_more": False}}, url)

    monkeypatch.setattr(data, "CachedJsonClient", FakeClient)
    stats = data.collect_public_data(tmp_path / "cache", tmp_path / "sample.duckdb", max_markets=1)
    assert stats.history_requests == 2 and stats.observations_kept == 2
    assert (tmp_path / "sample.observations.parquet").exists()

from pathlib import Path

from pmrt.public_dataset import load_resolved_checkpoints


def test_resolved_snapshot_skips_missing_checkpoints(tmp_path: Path):
    path = tmp_path / "accuracy.csv"
    path.write_text("event_slug,event,category,outcome,first_outcome,question,closed,price_30d_before_close,price_7d_before_close,price_1d_before_close,first_outcome_won,volume\ne,e,c,o,Yes,Q,2025-01-31T00:00:00+00:00,0.2,,0.4,1,10\n")
    rows = load_resolved_checkpoints(path)
    assert len(rows) == 2 and {row.checkpoint_days for row in rows} == {30, 1}

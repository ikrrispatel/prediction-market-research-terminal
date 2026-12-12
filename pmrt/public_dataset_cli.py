from __future__ import annotations

import argparse
import hashlib
import json

from .metrics import calibration_summary
from .public_dataset import download_resolved_snapshot, load_resolved_checkpoints


def main() -> None:
    parser = argparse.ArgumentParser(description="Download and summarize the Polymarket View resolved snapshot")
    parser.add_argument("--path", default=".data/polymarket-view-accuracy.csv")
    parser.add_argument("--output", default="reports/resolved-calibration.json")
    args = parser.parse_args()
    rows = download_resolved_snapshot(args.path)
    checkpoints = load_resolved_checkpoints(args.path)
    probabilities = [row.probability for row in checkpoints]
    outcomes = [row.outcome for row in checkpoints]
    with open(args.path, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    result = {"source": "Polymarket View", "license": "CC BY 4.0", "url": "https://polymarkettrader.com/data/", "sha256": digest, "source_rows": rows, "checkpoint_rows": len(checkpoints), "metrics": calibration_summary(probabilities, outcomes)}
    with open(args.output, "w") as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

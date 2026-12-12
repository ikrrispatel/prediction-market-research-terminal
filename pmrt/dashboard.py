"""Generate a research-oriented, dependency-free HTML report."""

from __future__ import annotations

import argparse
import itertools
import json
from collections import defaultdict
from pathlib import Path

from .ingest import load_observations
from .quant import drawdown, pairwise_correlation
from .report import build_report


def _line(values: list[float], width: int = 640, height: int = 180, color: str = "#0f766e") -> str:
    if not values:
        return ""
    lo, hi = min(values), max(values)
    scale = hi - lo or 1
    points = " ".join(f"{i * width / max(1, len(values) - 1):.1f},{height - (v - lo) / scale * (height - 20) - 10:.1f}" for i, v in enumerate(values))
    return f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2" />'


def render(observations, report: dict) -> str:
    equity = report["backtest"]["test"]["equity_curve"]
    positions = report["backtest"]["test"]["position_curve"]
    drawdowns, _ = drawdown(equity)
    probabilities = [item.probability for item in observations]
    outcomes = [item.outcome for item in observations if item.outcome is not None]
    calibration = report["calibration"]["raw_test"]
    by_market = defaultdict(list)
    for item in observations:
        by_market[item.market_id].append(item.probability)
    relationships = []
    market_ids = sorted(by_market)
    if len(market_ids) >= 2:
        for left, right in itertools.pairwise(market_ids):
            if len(by_market[left]) == len(by_market[right]) and len(by_market[left]) >= 2:
                relationships.append((left, right, pairwise_correlation(by_market[left], by_market[right])))
    relationship_rows = "".join(f"<tr><td>{left}</td><td>{right}</td><td>{value:.3f}</td></tr>" for left, right, value in relationships) or '<tr><td colspan="3">Need two equal-length market series for a pairwise estimate.</td></tr>'
    baseline = report["calibration"]["constant_baseline"]
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>PMRT research terminal</title>
<style>body{{margin:0;background:#f5f7f9;color:#17202a;font:14px system-ui,sans-serif}}main{{max-width:1100px;margin:32px auto;padding:0 24px}}header{{border-bottom:1px solid #cbd5e1;padding-bottom:20px}}h1{{font-size:28px;margin:0 0 6px}}.muted{{color:#64748b}}.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:20px 0}}.card,section{{background:white;border:1px solid #dbe3ea;border-radius:6px;padding:16px}}.metric{{font-size:24px;font-weight:650}}.plots{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}svg{{width:100%;height:210px;background:#fbfcfd;border:1px solid #edf1f4}}table{{width:100%;border-collapse:collapse}}td,th{{padding:8px;border-bottom:1px solid #edf1f4;text-align:left}}code{{background:#eef2f7;padding:2px 4px}}</style></head>
<body><main><header><div class="muted">RESEARCH / BINARY MARKETS / SIMULATION ONLY</div><h1>Prediction Market Research Terminal</h1><div class="muted">Chronological evaluation with explicit costs. No live orders or investment recommendation.</div></header>
<div class="grid"><div class="card"><div class="muted">Observations</div><div class="metric">{len(observations):,}</div></div><div class="card"><div class="muted">Test Brier</div><div class="metric">{calibration["brier"]:.4f}</div></div><div class="card"><div class="muted">Reliability gap</div><div class="metric">{calibration["reliability_gap"]:.4f}</div></div><div class="card"><div class="muted">Test return</div><div class="metric">{(report["backtest"]["test"]["final_cash"] / report["backtest"]["test"]["initial_cash"] - 1) * 100:.2f}%</div></div></div>
<div class="plots"><section><h2>Test equity</h2><svg viewBox="0 0 640 180" role="img" aria-label="test equity curve">{_line(equity)}</svg></section><section><h2>Drawdown</h2><svg viewBox="0 0 640 180" role="img" aria-label="drawdown curve">{_line(drawdowns, color="#b91c1c")}</svg></section><section><h2>Probability path</h2><svg viewBox="0 0 640 180" role="img" aria-label="probability observations">{_line(probabilities, color="#7c3aed")}</svg></section><section><h2>Position exposure</h2><svg viewBox="0 0 640 180" role="img" aria-label="position exposure">{_line(list(positions), color="#0369a1")}</svg></section></div>
<section style="margin-top:12px"><h2>Calibration, baseline, and execution</h2><table><tr><th>Measure</th><th>Value</th><th>Interpretation</th></tr><tr><td>Raw test Brier</td><td>{calibration["brier"]:.4f}</td><td>Lower is better.</td></tr><tr><td>Constant baseline Brier</td><td>{baseline["brier"]:.4f}</td><td>Training base-rate comparator.</td></tr><tr><td>Log loss</td><td>{calibration["log_loss"]:.4f}</td><td>Clipped Bernoulli negative log likelihood.</td></tr><tr><td>Max bin gap</td><td>{calibration["max_bin_gap"]:.4f}</td><td>Largest forecast-frequency difference in a populated bin.</td></tr><tr><td>Fees</td><td>{report["backtest"]["test"]["fees"]:.4f}</td><td>Explicit simulated proportional fees.</td></tr><tr><td>Slippage</td><td>{report["backtest"]["test"]["slippage"]:.4f}</td><td>Spread-derived execution cost.</td></tr></table></section>
<section style="margin-top:12px"><h2>Market relationships</h2><table><tr><th>Market A</th><th>Market B</th><th>Correlation</th></tr>{relationship_rows}</table></section>
<section style="margin-top:12px"><h2>Research notes</h2><p>Inputs: {len(probabilities):,} observations, {len(outcomes):,} resolved outcomes. The artifact is generated from the local input snapshot and keeps train/test separation in the JSON report.</p><p class="muted">Generated by PMRT; inspect <code>reports/demo-backtest.json</code> for machine-readable evidence.</p></section></main></body></html>'''


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("data")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    observations = load_observations(args.data)
    Path(args.output).write_text(render(observations, build_report(observations)))
    print(json.dumps({"output": args.output, "observations": len(observations)}))


if __name__ == "__main__":
    main()

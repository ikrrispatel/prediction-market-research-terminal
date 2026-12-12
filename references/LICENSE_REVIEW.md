# License and provenance review

Review date: 2026-12-12.

## Sources inspected

- `Ito-Markets/polymarket-universe`: public GitHub repository inspected at the user-provided URL. The shallow checkout contained no top-level `LICENSE` or `COPYING` file, so no code or assets were reused. The repository is cited as an architectural reference only.
- `evan-kolberg/prediction-market-backtesting`: public GitHub repository inspected at the user-provided URL. It includes `LICENSE` (GPL family), `COPYING`, `COPYING.LESSER`, and `NOTICE`; its license and dependency notices were read. No source code was copied or linked into this repository.
- Polymarket public API data: the collector uses the public Gamma and Data API v2 endpoints for read-only research. API terms and endpoint behavior should be rechecked before redistribution; this repository stores local derived artifacts and source URLs, not a public data mirror.
- Repomix v1.19.0 was run against both checkouts with generated outputs kept outside this repository. Serena symbol overviews were used for the typed market-universe store and the backtesting fill, fee, and reporting modules.
- The second review and improvement mapping are recorded in `references/REFERENCE_REVIEW.md`.

## Reuse decision

This project is independently authored and its source code is released under the repository MIT License. It reimplements generic concepts—market observations, chronological splits, calibration metrics, fee/slippage ledgers, and deterministic reports—from first principles. Generic ideas and APIs are not copied expression. The upstream repositories remain the correct attribution targets for their own implementations; their code, licenses, and notices are not relicensed here. The optional resolved snapshot remains separately attributed as CC BY 4.0 and is not redistributed in the repository.

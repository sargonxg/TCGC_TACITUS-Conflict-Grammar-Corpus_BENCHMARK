# Sample leaderboard receipt (not SOTA)

Frozen local receipt for the checked-in sample corpus `items/v0.1-sample` (5 items). This documents that `tcgc validate` is reproducible for the CLI path — **not** a claim of published leaderboard superiority or model quality.

## Command

```sh
bash scripts/demo_validate.sh
# or: tcgc validate items/v0.1-sample
```

## Receipt (captured in portfolio hygiene pass)

```
✓ items/v0.1-sample/tcgc-0001.json
✓ items/v0.1-sample/tcgc-0002.json
✓ items/v0.1-sample/tcgc-0003.json
✓ items/v0.1-sample/tcgc-0004.json
✓ items/v0.1-sample/tcgc-0005.json

ok=True  warnings=False
```

## Dependency boundary

- Supported claim: `pip install -e '.[dev]'` + `tcgc validate` / demo script.
- Optional `[baselines]` extras (sentence-transformers / provider SDKs) are **not** required for the sample validate path. Prefer isolating heavy ML stacks when triaging Dependabot on those extras.

See [GOLDEN_PATH.md](GOLDEN_PATH.md) and [ADVANTAGE.md](ADVANTAGE.md).

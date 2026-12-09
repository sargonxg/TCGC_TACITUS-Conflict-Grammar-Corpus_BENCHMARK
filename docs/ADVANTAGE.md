# Advantage: TCGC for a policy engineer

**What you get:** a schema, sample corpus, and scoring toolkit that grade structured conflict/policy analysis (actors, claims, chronology, provenance, contradictions) instead of rewarding fluent prose alone. You can refuse to trust an impressive paragraph that dropped the timeline or detached claims from spans.

**Concrete inspectable win today:** `tcgc validate` on checked-in `items/v0.1-sample/` fixtures — credential-free structural + semantic checks with `ok=True`.

**What you do not get:** a published model leaderboard or proof that typed pipelines beat general LLMs. Synthetic fixtures measure contract fitness, not expert analytical quality.

## Verify in under 10 minutes

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
bash scripts/demo_validate.sh
```

The demo script validates `items/v0.1-sample/` (must stay green), refuses the
intentional orphan-provenance fixture under `fixtures/demo-invalid/`, runs
`tests/test_schema.py` and `tests/test_validate.py`, and prints a success
receipt (`ok=true`, item count, `invalid_refused=true`).

Manual equivalent:

```sh
tcgc validate items/v0.1-sample/
# expect ok=True  warnings=False
tcgc validate fixtures/demo-invalid/; echo "exit=$?"
# expect non-zero + orphan-provenance
pytest -q tests/test_schema.py tests/test_validate.py
```

Expected sample validate footer: `ok=True  warnings=False`.

See also: [TOUR.md](TOUR.md), [quickstart.md](quickstart.md), [Results](https://github.com/sargonxg/TCGC_TACITUS-Conflict-Grammar-Corpus_BENCHMARK/blob/main/RESULTS.md).

## Optional ML extras

Full torch/transformers stacks via `[baselines]` are **optional**. The inspectable claim is `tcgc validate` on `items/v0.1-sample` (see [SAMPLE_LEADERBOARD.md](SAMPLE_LEADERBOARD.md)).

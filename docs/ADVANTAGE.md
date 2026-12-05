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

The demo script validates `items/v0.1-sample/`, runs `tests/test_schema.py` and `tests/test_validate.py`, and prints a success receipt (`ok=true`, item count).

Manual equivalent:

```sh
tcgc validate items/v0.1-sample/
pytest -q tests/test_schema.py tests/test_validate.py
```

Expected validate footer: `ok=True  warnings=False`.

See also: [TOUR.md](TOUR.md), [quickstart.md](quickstart.md), [../RESULTS.md](../RESULTS.md).

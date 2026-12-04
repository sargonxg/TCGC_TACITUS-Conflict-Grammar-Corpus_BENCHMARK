# Tour: TCGC conflict-grammar corpus

Credential-free orientation for engineers evaluating the benchmark package.

## 1. Install and validate the sample items

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
pytest -q
tcgc validate items/v0.1-sample/
```

## 2. Read next

- `README.md` — scope, non-claims, and corpus boundaries
- `CITATION.cff` — citation metadata
- `RESULTS.md` — recorded experiment notes (not a general quality claim)

Sample validation should report `ok=True` for the checked-in `items/v0.1-sample/` fixtures.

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

Expected validate output ends with `ok=True  warnings=False` for the five checked-in
`items/v0.1-sample/tcgc-000*.json` fixtures. Exit code is `0` on success.

`tcgc validate` now fails clearly when:

- the path does not exist (message, exit `1`, no traceback); or
- the directory contains no `tcgc-*.json` items (`no-items` error, exit `1`).

See `tcgc --help` and `tcgc validate --help` for the command surface.

## 2. One-button validate demo

```sh
bash scripts/demo_validate.sh
```

Wraps sample validate (green), an intentional `fixtures/demo-invalid/` refusal,
and a pytest subset, then prints a clear success receipt. Read [ADVANTAGE.md](ADVANTAGE.md)
for the policy-engineer framing (typed structure over fluent prose).

## 3. Read next

- `README.md` — scope, non-claims, and corpus boundaries
- `CITATION.cff` — citation metadata
- `RESULTS.md` — recorded experiment notes (not a general quality claim)

Sample validation should report `ok=True` for the checked-in `items/v0.1-sample/` fixtures.

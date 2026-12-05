# Demo-invalid fixture

Intentional fail-closed sample for auditors. `tcgc-9999.json` points a primitive
at a non-existent message id (`msg-missing`), so `tcgc validate` must exit
non-zero with an `orphan-provenance` error.

Not part of the scored sample corpus (`items/v0.1-sample/`). Used by
`scripts/demo_validate.sh` to show refusal next to a green sample validate.

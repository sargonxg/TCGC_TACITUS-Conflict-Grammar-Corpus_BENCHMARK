#!/usr/bin/env bash
# Sample validate (green) + intentional invalid fixture refusal + pytest subset.
# Usage: bash scripts/demo_validate.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

SAMPLE="${SAMPLE:-items/v0.1-sample}"
INVALID="${INVALID:-fixtures/demo-invalid}"

echo "=== TCGC demo_validate ==="
echo "repository: $ROOT"
echo "sample: $SAMPLE"
echo "invalid_fixture: $INVALID"
echo

if [[ ! -d "$SAMPLE" ]]; then
  echo "FAIL: missing sample directory: $SAMPLE"
  exit 1
fi
if [[ ! -d "$INVALID" ]]; then
  echo "FAIL: missing invalid demo directory: $INVALID"
  exit 1
fi

if [[ -d .venv ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
elif [[ -x "$(command -v python3)" ]]; then
  echo "Note: no .venv found; using system python3. Prefer: python3 -m venv .venv && pip install -e '.[dev]'"
fi

if ! command -v tcgc >/dev/null 2>&1; then
  echo "Installing editable package with [dev] extras…"
  python3 -m pip install -e '.[dev]'
fi

echo "Validating sample items (must stay green)…"
VALIDATE_OUT="$(tcgc validate "$SAMPLE")"
echo "$VALIDATE_OUT"
echo "$VALIDATE_OUT" | grep -q 'ok=True'

echo
echo "Intentional invalid fixture (must refuse / fail-closed)…"
set +e
INVALID_OUT="$(tcgc validate "$INVALID" 2>&1)"
INVALID_STATUS=$?
set -e
echo "$INVALID_OUT"
if [[ "$INVALID_STATUS" -eq 0 ]]; then
  echo "FAIL: expected non-zero exit for $INVALID"
  exit 1
fi
echo "$INVALID_OUT" | grep -Eqi 'orphan-provenance|ok=False'
echo "refuse_ok=true (exit=$INVALID_STATUS)"

echo
echo "Pytest subset: schema + validate…"
pytest -q tests/test_schema.py tests/test_validate.py
echo

ITEM_COUNT="$(find "$SAMPLE" -maxdepth 1 -name 'tcgc-*.json' | wc -l | tr -d ' ')"

echo "=== success receipt ==="
echo "ok=true"
echo "warnings=false"
echo "sample=$SAMPLE"
echo "item_count=$ITEM_COUNT"
echo "invalid_fixture=$INVALID"
echo "invalid_refused=true"
echo "advantage=typed conflict/policy items validate against schema+semantics before you trust fluent model prose"
echo "next: tcgc schema --version v0.1 | head; pytest -q"
exit 0

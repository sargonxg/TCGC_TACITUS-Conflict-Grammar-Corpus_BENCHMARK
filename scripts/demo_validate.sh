#!/usr/bin/env bash
# Sample validate + pytest subset with a clear success receipt.
# Usage: bash scripts/demo_validate.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

SAMPLE="${SAMPLE:-items/v0.1-sample}"

echo "=== TCGC demo_validate ==="
echo "repository: $ROOT"
echo "sample: $SAMPLE"
echo

if [[ ! -d "$SAMPLE" ]]; then
  echo "FAIL: missing sample directory: $SAMPLE"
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

echo "Validating sample items…"
VALIDATE_OUT="$(tcgc validate "$SAMPLE")"
echo "$VALIDATE_OUT"
echo "$VALIDATE_OUT" | grep -q 'ok=True'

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
echo "advantage=typed conflict/policy items validate against schema+semantics before you trust fluent model prose"
echo "next: tcgc schema --version v0.1 | head; pytest -q"
exit 0

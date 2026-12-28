#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT="${1:-$ROOT/out}"

if [[ -e "$OUTPUT" ]]; then
  echo "Output already exists: $OUTPUT" >&2
  exit 2
fi

if [[ -n "${TDA_PYTHON:-}" ]]; then
  CLI=("$TDA_PYTHON" -m test_data_agent.cli)
  PYTHON=("$TDA_PYTHON")
else
  CLI=(test-data-agent)
  PYTHON=(python)
fi

"${CLI[@]}" profile-example "$ROOT/input" \
  --no-cache \
  --output "$OUTPUT/profile.json"

"${CLI[@]}" infer-spec "$OUTPUT/profile.json" \
  --count 12 \
  --decimal-fields "$ROOT/decimal-fields.yaml" \
  --output "$OUTPUT/inferred_dataset_spec.yaml"

"${PYTHON[@]}" "$ROOT/configure_spec.py" \
  "$OUTPUT/inferred_dataset_spec.yaml" "$OUTPUT/dataset_spec.yaml"

"${CLI[@]}" generate "$OUTPUT/dataset_spec.yaml" \
  --seed 24680 \
  --format csv \
  --business-rules "$ROOT/rules.yaml" \
  --output "$OUTPUT/generated"

"${CLI[@]}" validate "$OUTPUT/dataset_spec.yaml" "$OUTPUT/generated" \
  --business-rules "$ROOT/rules.yaml" \
  --output "$OUTPUT/revalidation_report.json"

echo "Relational CSV example complete: $OUTPUT"

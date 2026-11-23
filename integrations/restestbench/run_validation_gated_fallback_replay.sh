#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 4 ]]; then
  echo "Usage: $0 <reqtest-root> <restestbench-root> <selection-json-relative-to-reqtest> <output-relative-to-reqtest>" >&2
  exit 2
fi

ROOT="$(realpath "$1")"
RESTEST="$(realpath "$2")"
SELECTION="$ROOT/$3"
OUTPUT="$ROOT/$4"
PY="${REQTEST_RESTESTBENCH_PYTHON:-/tmp/reqtest-fastapi-venv/bin/python}"
CONFIG="$ROOT/results/restestbench-fastapi-unscored-40/reqtest_traceable20/fastapi/config.json"

[[ -f "$SELECTION" ]] || { echo "Missing selection: $SELECTION" >&2; exit 2; }
[[ -f "$CONFIG" ]] || { echo "Missing frozen RESTestBench config: $CONFIG" >&2; exit 2; }
[[ -x "$PY" ]] || { echo "Missing RESTestBench Python environment: $PY" >&2; exit 2; }
[[ ! -e "$OUTPUT" ]] || { echo "Output already exists: $OUTPUT" >&2; exit 2; }

install -m 0644 "$ROOT/integrations/restestbench/reqtest_fallback_selected.py" \
  "$RESTEST/tools/reqtest_fallback_selected.py"
REQUIREMENTS="$("$PY" -c 'import json,sys; print(" ".join(map(str,json.load(open(sys.argv[1], encoding="utf-8"))["requirements"])))' "$CONFIG")"

export REQTEST_FALLBACK_SELECTION="$SELECTION"
export PYTHONPATH="$ROOT:$RESTEST${PYTHONPATH:+:$PYTHONPATH}"
cd "$RESTEST"
"$PY" scripts/run_mutation_benchmark.py \
  --tool reqtest_fallback_selected \
  --service fastapi \
  --requirements $REQUIREMENTS \
  --phase all \
  --timeout 60 \
  --output "$OUTPUT"

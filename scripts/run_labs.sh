#!/usr/bin/env bash
# Run several scenarios one after another: scripts/run_labs.sh SCENARIO:RUN_ID:DURATION ...
set -u
cd "$(dirname "$0")/.."
for spec in "$@"; do
  IFS=: read -r sc id dur <<< "$spec"
  echo "=== $id ($sc, ${dur}s) $(date -u +%T)"
  ./lab up --scenario "scenarios/$sc.json" --duration "$dur" --wait --run-id "$id" 2>&1 | tail -7
done
echo "=== all done $(date -u +%T)"

#!/usr/bin/env bash
# Prints the examples as a JSON array for the nightly matrix: [{"path": "...", "known_issue": bool}].
set -euo pipefail
cd "$(dirname "$0")/.."
known=$(grep -v '^#' known-issues.txt | awk 'NF {print $1}' || true)
find basics templates agents use-cases -mindepth 2 -maxdepth 2 -name test.sh | sort | while read -r f; do
  path=$(dirname "$f")
  if grep -qx "$path" <<<"$known"; then k=true; else k=false; fi
  jq -nc --arg path "$path" --argjson k "$k" '{path: $path, known_issue: $k}'
done | jq -sc .

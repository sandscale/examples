#!/usr/bin/env bash
# Runs every example (or the ones named) one after another and prints a summary.
# Examples run serially so a plan's concurrent sandbox limit is never the reason one fails.
set -uo pipefail
cd "$(dirname "$0")/.."
: "${SANDSCALE_API_KEY:?set SANDSCALE_API_KEY}"

if [ $# -gt 0 ]; then
  examples=("$@")
else
  mapfile -t examples < <(find basics templates agents use-cases -mindepth 2 -maxdepth 2 -name test.sh | sort | xargs -n1 dirname)
fi

# A pause between examples keeps a run within an API key's request rate (300 a minute, bursts of 100).
pause=${PAUSE_SECONDS:-15}
pass=0 fail=0 failed=()
for i in "${!examples[@]}"; do
  ex=${examples[$i]}
  [ "$i" -gt 0 ] && sleep "$pause"
  echo "=== $ex"
  start=$SECONDS
  if "./$ex/test.sh"; then
    echo "PASS $ex $((SECONDS - start))s"; pass=$((pass + 1))
  else
    echo "FAIL $ex $((SECONDS - start))s"; fail=$((fail + 1)); failed+=("$ex")
  fi
done

echo
echo "$pass passed, $fail failed"
for ex in "${failed[@]}"; do
  if grep -q "^$ex " known-issues.txt; then echo "  $ex (known issue: $(grep "^$ex " known-issues.txt | cut -d' ' -f2-))"; else echo "  $ex"; fi
done
[ "$fail" -eq 0 ]

#!/usr/bin/env bash
# Runs the bench aggregate of the workflow again, locally, over the per-job artifacts of one vxaccept-bench run, so a run
# that was cancelled or failed before its aggregate still gets the same checks (findings fingerprints, workload, release,
# peer traces) before any of its lines is imported.
# Usage: scripts/vxaccept/reaggregate.sh <run id> <folder with the run's vxbench-* artifacts> <out folder> [parity run id]
# Uses the plan's parity summary when available. The optional run ID is for older plans only.
# Writes <out>/all-records.json and <out>/bench-report.md; import with baseline_import.py --bench-dir <out> --run-id <run id>.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
run=${1:?usage: $0 <run id> <artifacts folder> <out folder>}
src=${2:?usage: $0 <run id> <artifacts folder> <out folder>}
out=${3:?usage: $0 <run id> <artifacts folder> <out folder>}
parity_run=${4:-}
repo=versatile-labs/acceptance
plan="$src/vxbench-plan/plan.json"
[ -f "$plan" ] || { echo "reaggregate: no vxbench-plan/plan.json in $src" >&2; exit 2; }
first=$(find "$src" -path '*/vxbench-r*' -name record.json -print -quit)
[ -n "$first" ] || { echo "reaggregate: no record.json in $src" >&2; exit 2; }
tag=$(jq -r '.tag' "$first")
preset=$(jq -r '.preset // ""' "$plan")
mkdir -p "$out/meta" "$out/parity" "$out/tools"
gh release download "$tag" -R "$repo" -p META.json -D "$out/meta" --clobber
parity=(--preset "$preset")
if [ -z "$preset" ]; then
  if jq -e '.paritySource' "$plan" >/dev/null; then
    parity=(--parity "$src/vxbench-plan/parity/summary.json")
  elif GH_TOKEN=${GH_TOKEN:-$(gh auth token)} "$here/bench-fetch-parity.sh" "$repo" "$tag" "$plan" "$out/tools" "$out/parity" ${parity_run:+"$parity_run"} >"$out/parity.log" 2>&1; then
    parity=(--parity "$out/parity/summary.json" --parity-source "$(cat "$out/parity/source.txt")")
  else
    echo "reaggregate: no parity reference for $tag; see $out/parity.log" >&2
    exit 3
  fi
fi
python3 "$here/bench-aggregate.py" --records "$src" --plan "$plan" "${parity[@]}" --meta "$out/meta/META.json" \
  --out "$out" --run-url "https://github.com/$repo/actions/runs/$run"
python3 "$here/bench_stored.py" report "$src" "$out" --plan "$plan" "${parity[@]}"

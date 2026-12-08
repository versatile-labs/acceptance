#!/usr/bin/env bash
# Measures one pair inside one job, so both sides share the runner: golangci-lint against vxc, or one tool
# against itself for the A/A noise band. The repository is cloned and its modules downloaded once; each side
# then runs scripts/vxaccept/bench.sh with its own work root, its own empty caches and its own output.
# Order is counterbalanced by wave: odd runs measure golangci (or main) first, even runs vxc (or aa) first.
# With BENCH_PRESET=staticcheck the job measures standalone staticcheck as a third side (kind tools), and the extra control
# kind aa-staticcheck runs it against itself. VXBENCH_JOB_ORDER stays the order of golangci-lint and vxc relative to each other
# (1 or 2, as the aggregate expects) and 3 for staticcheck; VXBENCH_JOB_POSITION is the real position in the job. Staticcheck
# rotates through the last, first and middle position by wave so it is not always measured on the warmest or coldest runner.
# Usage: scripts/vxaccept/bench-pair.sh <owner/name> <run_num> <tools|aa-golangci|aa-vxc|aa-staticcheck>
# Env: as bench.sh, with OUT and WORK_ROOT holding one subdirectory per side.
#   BENCH_SH  bench script to call (default: bench.sh next to this file)
set -uo pipefail
[ -n "${DEBUG:-}" ] && set -x

repo=${1:?usage: $0 <owner/name> <run_num> <tools|aa-golangci|aa-vxc>}
run_num=${2:?run number}
kind=${3:?pair kind}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
bench=${BENCH_SH:-$here/bench.sh}
out=${OUT:?set OUT}
work=${WORK_ROOT:-${RUNNER_TEMP:?set RUNNER_TEMP or WORK_ROOT}/vxbench-work}

[[ "$run_num" =~ ^[1-9][0-9]*$ ]] || { echo "bench-pair: invalid run number: $run_num" >&2; exit 2; }
case "$kind" in
  tools) sides=("golangci main" "vxc main"); job_kind=tools ;;
  aa-golangci) sides=("golangci main" "golangci aa"); job_kind=aa ;;
  aa-vxc) sides=("vxc main" "vxc aa"); job_kind=aa ;;
  aa-staticcheck)
    [ "${BENCH_PRESET:-}" = staticcheck ] || { echo "bench-pair: aa-staticcheck needs BENCH_PRESET=staticcheck" >&2; exit 2; }
    sides=("staticcheck main" "staticcheck aa"); job_kind=aa ;;
  *) echo "bench-pair: unknown pair kind: $kind" >&2; exit 2 ;;
esac
(( run_num % 2 )) || sides=("${sides[1]}" "${sides[0]}")
rel=(1 2)
if [ "$kind" = tools ] && [ "${BENCH_PRESET:-}" = staticcheck ]; then
  case $((run_num % 3)) in
    1) sides=("${sides[0]}" "${sides[1]}" "staticcheck main"); ;;
    2) sides=("staticcheck main" "${sides[0]}" "${sides[1]}"); ;;
    0) sides=("${sides[0]}" "staticcheck main" "${sides[1]}"); ;;
  esac
  rel=()
  gv=0
  for side in "${sides[@]}"; do
    if [ "${side%% *}" = staticcheck ]; then rel+=(3); else gv=$((gv + 1)); rel+=("$gv"); fi
  done
fi

job_id="${GITHUB_RUN_ID:-local}-${GITHUB_RUN_ATTEMPT:-1}-r$run_num-${repo//\//__}-$kind"
seed="$work/seed"
rm -rf "$work"
mkdir -p "$out" "$seed" || exit 1

status=0
order=0
for side in "${sides[@]}"; do
  read -r tool slot <<<"$side"
  order=$((order + 1))
  side_work="$work/$order-$tool-$slot"
  echo "== bench-pair $repo run=$run_num job=$job_id position=$order order=${rel[$((order - 1))]}: $tool ($slot)"
  OUT="$out/$tool-$slot" WORK_ROOT="$side_work" VXBENCH_SEED="$seed" \
    VXBENCH_JOB_ID="$job_id" VXBENCH_JOB_KIND="$job_kind" VXBENCH_JOB_ORDER="${rel[$((order - 1))]}" VXBENCH_JOB_POSITION="$order" \
    "$bench" "$repo" "$tool" "$run_num" "$slot" || status=1
  chmod -R u+w "$side_work" 2>/dev/null || true
  rm -rf "$side_work"
done

chmod -R u+w "$seed" 2>/dev/null || true
rm -rf "$seed"
exit "$status"

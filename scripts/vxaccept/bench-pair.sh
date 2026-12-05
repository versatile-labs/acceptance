#!/usr/bin/env bash
# Measures one pair inside one job, so both sides share the runner: golangci-lint against vxc, or one tool
# against itself for the A/A noise band. The repository is cloned and its modules downloaded once; each side
# then runs scripts/vxaccept/bench.sh with its own work root, its own empty caches and its own output.
# Order is counterbalanced by wave: odd runs measure golangci (or main) first, even runs vxc (or aa) first.
# Usage: scripts/vxaccept/bench-pair.sh <owner/name> <run_num> <tools|aa-golangci|aa-vxc>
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
  *) echo "bench-pair: unknown pair kind: $kind" >&2; exit 2 ;;
esac
(( run_num % 2 )) || sides=("${sides[1]}" "${sides[0]}")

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
  echo "== bench-pair $repo run=$run_num job=$job_id order=$order: $tool ($slot)"
  OUT="$out/$tool-$slot" WORK_ROOT="$side_work" VXBENCH_SEED="$seed" \
    VXBENCH_JOB_ID="$job_id" VXBENCH_JOB_KIND="$job_kind" VXBENCH_JOB_ORDER="$order" \
    "$bench" "$repo" "$tool" "$run_num" "$slot" || status=1
  chmod -R u+w "$side_work" 2>/dev/null || true
  rm -rf "$side_work"
done

chmod -R u+w "$seed" 2>/dev/null || true
rm -rf "$seed"
exit "$status"

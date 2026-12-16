#!/usr/bin/env bash
# Measures a vxc commit before its release: builds (or reuses) the vxaccept-<shortsha> release of the commit, runs
# the parity workflow on it, waits, then runs the bench against that parity run. Once the release is tagged and the
# data branches are merged, result_promote.py names the result after the release.
# Usage: VXC_SRC=<vxc checkout> scripts/vxaccept/rc.sh <vxc commit or ref> [release tag to promote to, e.g. v0.5.0]
# Env: REF (workflow branch, default main), RUNS (bench waves, default 3), REPOS and EXCLUDE (regexes for both
#      workflows), REUSE_GOLANGCI (true or false, default true), PRESETS (bench presets after the own-config one,
#      space-separated, default none), SENTINELS (comma-separated owner/name), PREFILTER_PARITY (true or false),
#      PARITY_REUSE (off, verify or on), PARITY_REUSE_AUDIT_PCT (integer 0 through 100),
#      TMPDIR for release.sh (default ~/.cache/vxaccept).
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
rev=${1:?usage: VXC_SRC=<vxc checkout> $0 <vxc commit or ref> [release tag]}
release_tag=${2:-}
src=${VXC_SRC:?set VXC_SRC to a vxc git checkout that has the commit}
repo=versatile-labs/acceptance
ref=${REF:-main}

if [[ -n ${PARITY_REUSE_AUDIT_PCT:-} && ! $PARITY_REUSE_AUDIT_PCT =~ ^([0-9]|[1-9][0-9]|100)$ ]]; then
  echo "rc: PARITY_REUSE_AUDIT_PCT must be an integer from 0 through 100" >&2
  exit 2
fi

git -C "$src" fetch -q origin
commit=$(git -C "$src" rev-parse --verify "$rev^{commit}")
tag=vxaccept-${commit:0:8}
echo "rc: vxc $commit ($tag), workflows from $ref"

if gh release view "$tag" -R "$repo" >/dev/null 2>&1; then
  echo "rc: release $tag exists; reusing it"
else
  export TMPDIR=${TMPDIR:-$HOME/.cache/vxaccept}
  mkdir -p "$TMPDIR"
  VXC_SRC="$src" "$here/release.sh" "$commit"
fi

dispatch() {
  local wf=$1 before run dispatched
  shift
  before=$(gh run list -R "$repo" -w "$wf" -L 1 --json databaseId -q '.[0].databaseId // 0')
  dispatched=$(date +%s) || return 1
  gh workflow run "$wf" -R "$repo" --ref "$ref" "$@" >/dev/null || return 1
  for _ in $(seq 1 60); do
    run=$(gh run list -R "$repo" -w "$wf" -L 1 --json databaseId -q '.[0].databaseId // 0')
    if [ "$run" != "$before" ] && [[ "$run" =~ ^[1-9][0-9]*$ ]]; then
      if [ "${RC_LAND:-1}" != 0 ] && ! gh api "repos/$repo/actions/runs/$run" |
        jq -e --arg path ".github/workflows/$wf" --argjson dispatched "$dispatched" '
          .path == $path and .head_branch == "main" and (.created_at | fromdateiso8601) > $dispatched
        ' >/dev/null; then
        echo "rc: refusing run $run: expected $wf on main created after dispatch" >&2
        return 1
      fi
      echo "$run"
      return 0
    fi
    sleep 5
  done
  echo "rc: the dispatched $wf run did not appear" >&2
  return 1
}

wait_for_run() {
  local run=$1 failure_message=$2 conclusion
  if gh run watch "$run" -R "$repo" --exit-status >/dev/null; then
    return 0
  fi
  if ! conclusion=$(gh run view "$run" -R "$repo" --json status,conclusion \
    -q 'select(.status == "completed") | .conclusion') || [ -z "$conclusion" ]; then
    echo "rc: could not confirm run $run completed; stopping before any further dispatch" >&2
    return 1
  fi
  if [ "$conclusion" = cancelled ]; then
    echo "rc: run $run was cancelled; stopping before any further dispatch" >&2
    return 1
  fi
  if [ "$conclusion" != success ]; then
    echo "$failure_message" >&2
  fi
}

parity_inputs=()
if [ -n "${PARITY_REUSE:-}" ]; then parity_inputs+=(-f reuse_golangci="$PARITY_REUSE"); fi
if [ -n "${PARITY_REUSE_AUDIT_PCT:-}" ]; then parity_inputs+=(-f parity_reuse_audit_pct="$PARITY_REUSE_AUDIT_PCT"); fi
parity=$(dispatch vxaccept.yml -f vxc_tag="$tag" -f repos="${REPOS:-}" -f exclude="${EXCLUDE:-}" "${parity_inputs[@]}")
echo "rc: parity https://github.com/$repo/actions/runs/$parity (waiting)"
wait_for_run "$parity" "rc: parity run $parity did not succeed; the bench compares with what it recorded"

benches=()
bench_inputs=()
if [ -n "${SENTINELS:-}" ]; then bench_inputs+=(-f sentinels="$SENTINELS"); fi
if [ -n "${PREFILTER_PARITY:-}" ]; then bench_inputs+=(-f prefilter_parity="$PREFILTER_PARITY"); fi
for preset in "" ${PRESETS:-}; do
  b=$(dispatch vxaccept-bench.yml -f vxc_tag="$tag" -f repos="${REPOS:-}" -f exclude="${EXCLUDE:-}" -f runs="${RUNS:-3}" \
    -f parity_run_id="$parity" -f config_preset="$preset" -f reuse_golangci="${REUSE_GOLANGCI:-true}" "${bench_inputs[@]}")
  echo "rc: bench ${preset:-own config} https://github.com/$repo/actions/runs/$b"
  benches+=("$b")
  wait_for_run "$b" "rc: bench run $b did not succeed"
done

if [ "${RC_LAND:-1}" != 0 ]; then
  (cd "$here/../.." && "$here/data-land.sh" "$parity" "${benches[@]}")
else
  echo "rc: to land the measurements: scripts/vxaccept/data-land.sh $parity ${benches[*]}"
fi
short=${commit:0:8}
if [ -n "$release_tag" ]; then
  echo "rc: after landing the measurements and tagging $release_tag in vxc:"
  echo "  python3 scripts/vxaccept/result_promote.py results/vxc-$short/<go>/<repo set> $release_tag"
else
  echo "rc: once the release is tagged: python3 scripts/vxaccept/result_promote.py results/vxc-$short/<go>/<repo set> <tag>"
fi

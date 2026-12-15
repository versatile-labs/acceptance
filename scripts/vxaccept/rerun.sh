#!/usr/bin/env bash
# Reruns one stored measurement on GitHub Actions and checks the new golangci-lint lines against the stored lines of the same machine.
# Usage: scripts/vxaccept/rerun.sh <baselines/<tool>-<version>/<go>/<repo set>> <owner/name> [preset] [vxc_tag]
# Env: MAX_DEVIATION (default 0.13, the 90th percentile of the same-CPU spread between days), WORK (download folder).
# Dispatches the target and SENTINELS (comma-separated owner/name) with live measurements. Optional PREFILTER_PARITY
# enables own-config filtering when true (default false). Sentinels must qualify in either mode.
# Only the target's qualified pairs in paired-golangci.json with
# positive finite wall times in all three phases are compared with the baseline.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
base=${1:?usage: $0 <baseline folder> <owner/name> [preset] [vxc_tag]}
repo=${2:?usage: $0 <baseline folder> <owner/name> [preset] [vxc_tag]}
preset=${3:-}
ls "$base"/timings/*.jsonl >/dev/null 2>&1 || { echo "rerun: no stored lines under $base/timings" >&2; exit 2; }
tag=${4:-$(cat "$base"/timings/*.jsonl | jq -r --arg r "$repo" --arg p "$preset" 'select(.repo == $r and (.preset // "") == $p) | .tag' | tail -1)}
[ -n "$tag" ] && [ "$tag" != null ] || { echo "rerun: no stored line of $repo; pass a vxc tag" >&2; exit 2; }
work=${WORK:-$(mktemp -d -p "${XDG_CACHE_HOME:-$HOME/.cache}" rerun.XXXXXX)}
max=${MAX_DEVIATION:-0.13}
sentinels=${SENTINELS:-gohugoio/hugo,spf13/cobra}
repo_re=$(python3 -c 'import re, sys
names = [sys.argv[1], *sys.argv[2].split(",")]
print("^(" + "|".join(re.escape(name.strip()) for name in names) + ")$")' "$repo" "$sentinels")
bench_inputs=(-f sentinels="$sentinels" -f reuse_golangci=false -f prefilter_parity="${PREFILTER_PARITY:-false}")

before=$(gh run list -R versatile-labs/acceptance -w vxaccept-bench.yml -L 1 --json databaseId -q '.[0].databaseId // 0')
gh workflow run vxaccept-bench.yml -R versatile-labs/acceptance -f vxc_tag="$tag" -f repos="$repo_re" -f runs=2 -f config_preset="$preset" "${bench_inputs[@]}" >/dev/null
run=""
for _ in $(seq 1 30); do
  run=$(gh run list -R versatile-labs/acceptance -w vxaccept-bench.yml -L 1 --json databaseId -q '.[0].databaseId // 0')
  [ "$run" != "$before" ] && break
  sleep 5
done
[ "$run" != "$before" ] || { echo "rerun: the dispatched run did not appear" >&2; exit 1; }
echo "rerun: https://github.com/versatile-labs/acceptance/actions/runs/$run (tag $tag, preset ${preset:-own config})"
gh run watch "$run" -R versatile-labs/acceptance --exit-status >/dev/null || echo "rerun: the run did not succeed; comparing what it recorded" >&2
gh run download "$run" -R versatile-labs/acceptance -n vxbench-results -D "$work/$run"

if ! jq -ec --arg r "$repo" --arg p "$preset" --arg tag "$tag" '
  .[] | select(.repo == $r and .tag == $tag and .jobKind == "tools" and .tool == "golangci"
               and .slot == "main" and (.preset // "") == $p and (.stored | not))
  | select(all(.cold, .edit, .noop; .status == "ok" and (.wallS | type == "number" and isfinite and . > 0)))
' "$work/$run/paired-golangci.json" >"$work/$run/target.jsonl"; then
  echo "rerun: no live golangci-lint measurement for $repo passed all checks; see plan exclusions and job logs" >&2
  exit 1
fi

while read -r rec; do
  printf '%s' "$rec" >"$work/record.json"
  cpu=$(jq -r '.machine.cpuModel' "$work/record.json")
  status=0
  python3 "$here/baseline_lookup.py" "$base" "$repo" --preset "$preset" --record "$work/record.json" --min 1 >"$work/stored.json" || status=$?
  if [ "$status" = 3 ]; then
    echo "new machine: $cpu has no stored line for this workload and toolchain; add this run with baseline_import.py --bench-run $run"
    continue
  elif [ "$status" != 0 ]; then
    echo "rerun: baseline lookup failed for $repo (exit $status)" >&2
    exit "$status"
  fi
  if ! jq -e 'all(.phases.cold, .phases.edit, .phases.noop; .wallS.median | type == "number" and isfinite and . > 0)' "$work/stored.json" >/dev/null; then
    echo "rerun: invalid stored wall time for $repo on $cpu" >&2
    exit 1
  fi
  printf '%s' "$rec" | jq -r --slurpfile s "$work/stored.json" --argjson max "$max" --arg cpu "$cpu" '
    . as $r | ["cold","edit","noop"][] as $p |
    ($s[0].phases[$p].wallS.median) as $m | ($r[$p].wallS) as $v |
    ($v / $m - 1) as $d |
    "\($cpu) \($p): stored median \($m)s (n=\($s[0].n)), now \($v)s, " +
    (if ($d | fabs) <= $max then "within \($max * 100)%: OK" else "off by \($d * 100 | round)%: CHECK" end)'
done <"$work/$run/target.jsonl"

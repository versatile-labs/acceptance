#!/usr/bin/env bash
# Measures plain cold, warm and changed-warm runs of go test, vxtest at the base ref and vxtest at the change under test, on one repository in one job.
# changed-warm appends a comment to one root source file after a primed run. Tool order rotates by repetition.
# Usage: changed-cell.sh <owner/name> <commit> <rep>
# Env: VX_BASE VX_CHANGE OUT WORK SHORT(1|0) CMD_TIMEOUT_MIN
set -uo pipefail
[ -n "${DEBUG:-}" ] && set -x
repo=${1:?}; commit=${2:?}; rep=${3:?}
out=${OUT:?}; work=${WORK:?}
bins=(go "${VX_BASE:?}" "${VX_CHANGE:?}")
names=(go base change)
short=${SHORT:-1}; tmo=${CMD_TIMEOUT_MIN:-45}
tree=$work/tree
mkdir -p "$out/raw" "$work" || exit 1
cells=$out/cells.jsonl
: >"$cells"
export GOTOOLCHAIN=local GOFLAGS= GOMAXPROCS= CGO_ENABLED=1
export GOMODCACHE=$work/modcache
sflag=(); [ "$short" = 1 ] && sflag=(-short)
log() { echo "[$(date +%T)] $*"; }

git init -q "$tree" || exit 1
git -C "$tree" remote add origin "https://github.com/$repo.git"
ok=0
for a in 1 2 3; do
  git -C "$tree" fetch -q --depth 1 origin "$commit" && ok=1 && break
  sleep $((a * 5))
done
[ $ok = 1 ] || { echo "clone failed" >&2; exit 1; }
git -C "$tree" checkout -q -f FETCH_HEAD || exit 1
for a in 1 2 3; do (cd "$tree" && go mod download >/dev/null 2>&1) && break; sleep 3; done
export GOPROXY=off

fresh() {
  rm -rf "$work/gocache-$1" "$work/vxcache-$1"
  mkdir -p "$work/gocache-$1" "$work/vxcache-$1"
}

run() { # scenario tool-index tag flags...
  local sc=$1 ti=$2 tag=$3; shift 3
  local name=${names[$ti]} bin=${bins[$ti]}
  local base=$out/raw/$sc-$name.$tag tf=$work/time.out
  rm -f "$tf"
  sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1
  local cmd
  if [ "$name" = go ]; then
    cmd=(go test "${sflag[@]}" "$@" ./...)
  else
    cmd=("$bin" --all -build native -- "${sflag[@]}" "$@")
  fi
  (cd "$tree" && env "PATH=$PATH" "HOME=$HOME" "GOCACHE=$work/gocache-$name" "VXTEST_CACHE=$work/vxcache-$name" "GOMODCACHE=$GOMODCACHE" GOPROXY=off GOTOOLCHAIN=local GOFLAGS= CGO_ENABLED=1 \
    /usr/bin/time -f '%e %U %S %M' -o "$tf" timeout --signal=KILL "${tmo}m" "${cmd[@]}" >"$base.out" 2>"$base.err")
  local rc=$?
  local wall user sys rss
  read -r wall user sys rss < <(tail -n1 "$tf" 2>/dev/null) || true
  jq -nc --arg sc "$sc" --arg tool "$name" --arg tag "$tag" --arg repo "$repo" --argjson rep "$rep" --argjson rc "$rc" \
    --argjson wall "${wall:-0}" --argjson user "${user:-0}" --argjson sys "${sys:-0}" --argjson rss "${rss:-0}" \
    --arg fell "$(grep -c 'running go test' "$base.err" 2>/dev/null)" \
    '{repo:$repo,rep:$rep,scenario:$sc,tool:$tool,tag:$tag,rc:$rc,wall:$wall,cpu:($user+$sys),rss_kb:$rss,fell_back:($fell|tonumber>0)}' >>"$cells"
  log "$sc $name $tag rc=$rc wall=${wall:-?}"
}

order=()
for k in 0 1 2; do order+=($(( (k + rep) % 3 ))); done

edit=$(cd "$tree" && ls *.go 2>/dev/null | grep -v _test.go | head -1)

for ti in "${order[@]}"; do
  fresh "${names[$ti]}"
  run cold "$ti" t
done
for ti in "${order[@]}"; do
  fresh "${names[$ti]}"
  run warm "$ti" p
  run warm "$ti" t
done
for ti in "${order[@]}"; do
  fresh "${names[$ti]}"
  run changed-warm "$ti" p
  if [ -n "$edit" ]; then printf '\n// bench edit %s\n' "$rep" >>"$tree/$edit"; fi
  run changed-warm "$ti" t
  git -C "$tree" checkout -q -f -- .
done

log done
exit 0

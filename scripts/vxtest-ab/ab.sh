#!/usr/bin/env bash
# Interleaved A/B of the pr-warm scenario: go test, vxtest (tracer on, auto), vxtest (tracer off), vxtest (ptrace forced).
# Usage: ab.sh <owner/name> <commit> <rounds>
# Env: VXTEST_BIN OUT WORK
set -uo pipefail
repo=${1:?}; commit=${2:?}; rounds=${3:?}
out=${OUT:?}; work=${WORK:?}; vx=${VXTEST_BIN:?}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
tree=$work/tree
mkdir -p "$out/raw" "$work"
cells=$out/cells.jsonl; : >"$cells"
export GOTOOLCHAIN=local GOFLAGS= GOMAXPROCS= CGO_ENABLED=1 GOMODCACHE=$work/modcache
t0=$(date +%s)
log() { echo "[$(( $(date +%s) - t0 ))s] $*"; }

git init -q "$tree"; git -C "$tree" remote add origin "https://github.com/$repo.git"
for a in 1 2 3; do git -C "$tree" fetch -q --depth 200 origin "$commit" && break; sleep $((a * 5)); done
git -C "$tree" checkout -q -f FETCH_HEAD || exit 1
child=""; parent=""
while read -r c; do
  p=$(git -C "$tree" rev-parse -q --verify "$c^" 2>/dev/null) || continue
  n=$(git -C "$tree" diff --name-only "$p" "$c" | wc -l)
  [ "$n" -le 60 ] || continue
  child=$c; parent=$p; break
done < <(git -C "$tree" log --first-parent --format=%H -n 80 -- '*.go')
[ -n "$child" ] || { echo "no go commit" >&2; exit 1; }
log "child=$child parent=$parent kernel=$(uname -r) cpus=$(nproc)"
co() { git -C "$tree" checkout -q -f "$1" && git -C "$tree" clean -fdxq; }
for r in "$parent" "$commit"; do co "$r"; (cd "$tree" && go mod download >/dev/null 2>&1); done
export GOPROXY=off

scope=()
probe() { local p=$work/probe.peak e=$work/probe.ev; rm -f "$p" "$e"; "$@" "$here/../vxtest-bench/cgrun.sh" "$p" "$e" -- true >/dev/null 2>&1 && [ -s "$p" ]; }
if [ "$(stat -fc %T /sys/fs/cgroup 2>/dev/null)" = cgroup2fs ] && command -v systemd-run >/dev/null; then
  sys=(sudo -n systemd-run --scope --quiet --collect --uid="$(id -u)" --gid="$(id -g)" -p MemoryAccounting=yes --)
  probe "${sys[@]}" && scope=("${sys[@]}")
fi
log "memory accounting: ${#scope[@]}"

variants=(go on off ptrace)
envs() { # variant -> extra env words
  case $1 in
    go) echo "NOP=1" ;;
    on) echo "VXTEST_SPAWNTRACE_LOG=1" ;;
    off) echo "VXTEST_SPAWNTRACE=off" ;;
    ptrace) echo "VXTEST_SPAWNTRACE=ptrace VXTEST_SPAWNTRACE_LOG=1" ;;
  esac
}

run() { # round variant tag cmd...
  local rnd=$1 v=$2 tag=$3; shift 3
  local base=$out/raw/r$rnd-$v tf=$work/time.out peak=$work/m.peak ev=$work/m.ev
  rm -f "$tf" "$peak" "$ev"
  sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1
  local s; s=$(date +%s.%N)
  (cd "$tree" && "${scope[@]}" "$here/../vxtest-bench/cgrun.sh" "$peak" "$ev" -- env "PATH=$PATH" "HOME=$HOME" "GOCACHE=$work/gc-$v" "VXTEST_CACHE=$work/vc-$v" "GOMODCACHE=$GOMODCACHE" GOPROXY=off GOTOOLCHAIN=local GOFLAGS= CGO_ENABLED=1 $(envs "$v") /usr/bin/time -f '%e %U %S %M' -o "$tf" timeout --signal=KILL 30m "$@" >"$base.$tag.out" 2>"$base.$tag.err")
  local rc=$?
  local wall user sys rss
  read -r wall user sys rss < <(tail -n1 "$tf" 2>/dev/null) || true
  local cg=0; [ -s "$peak" ] && cg=$(( $(cat "$peak") / 1024 ))
  local mode; mode=$(grep -h 'spawn tracer:' "$base.$tag.err" | head -1 | sed 's/.*spawn tracer: //')
  jq -nc --arg v "$v" --arg tag "$tag" --argjson rnd "$rnd" --argjson rc "$rc" --arg mode "${mode:-none}" \
    --argjson wall "${wall:-0}" --argjson cpu "$(echo "${user:-0} ${sys:-0}" | awk '{print $1+$2}')" --argjson rss "${rss:-0}" --argjson cg "$cg" \
    '{round:$rnd,variant:$v,tag:$tag,rc:$rc,wall:$wall,cpu:$cpu,rss_kb:$rss,cg_peak_kb:$cg,tracer:$mode}' >>"$cells"
  gzip -f "$base.$tag.out" 2>/dev/null
  log "r$rnd $v $tag rc=$rc wall=${wall:-?} cg=${cg}KiB tracer=${mode:-none}"
}

for ((rnd = 1; rnd <= rounds; rnd++)); do
  k=$(( (rnd - 1) % ${#variants[@]} ))
  order=("${variants[@]:k}" "${variants[@]:0:k}")
  if (( rnd % 2 == 0 )); then order=("${order[3]}" "${order[2]}" "${order[1]}" "${order[0]}"); fi
  for v in "${order[@]}"; do
    rm -rf "$work/gc-$v" "$work/vc-$v"; mkdir -p "$work/gc-$v" "$work/vc-$v"
    co "$parent"
    if [ "$v" = go ]; then run "$rnd" "$v" p go test -short -json ./...
    else run "$rnd" "$v" p "$vx" --all -- -short -json; fi
    co "$child"
    if [ "$v" = go ]; then run "$rnd" "$v" t go test -short -json ./...
    else run "$rnd" "$v" t "$vx" --trace "$out/raw/r$rnd-$v.trace.json" --since "$parent" -- -short -json; fi
  done
done
python3 -I "$here/summary.py" "$cells" | tee "$out/summary.md"

#!/usr/bin/env bash
# Deep telemetry of cold and empty-cache runs: per-process census (argv, start, end, user and sys CPU, VmHWM), VXTEST_PHASES, vxtest trace and pprof.
# Usage: telemetry.sh <owner/name> <commit> <rounds>
# Env: VXTEST_BIN OUT WORK
set -uo pipefail
repo=${1:?}; commit=${2:?}; rounds=${3:?}
out=${OUT:?}; work=${WORK:?}; vx=${VXTEST_BIN:?}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
tree=$work/tree
mkdir -p "$out/raw" "$work"
export GOTOOLCHAIN=local GOFLAGS= GOMAXPROCS= CGO_ENABLED=1 GOMODCACHE=$work/modcache
t0=$(date +%s)
log() { echo "[$(( $(date +%s) - t0 ))s] $*"; }
git init -q "$tree"; git -C "$tree" remote add origin "https://github.com/$repo.git"
for a in 1 2 3; do git -C "$tree" fetch -q --depth 50 origin "$commit" && break; sleep $((a * 5)); done
git -C "$tree" checkout -q -f FETCH_HEAD || exit 1
(cd "$tree" && for a in 1 2 3; do go mod download >/dev/null 2>&1 && break; sleep 3; done)
export GOPROXY=off
(cd "$here/acctwatch" && go build -o "$work/acctwatch" .) || exit 1
log "repo=$repo kernel=$(uname -r) cpus=$(nproc) go=$(go env GOVERSION)"

rm -rf "$work/gc-warm"; mkdir -p "$work/gc-warm"
(cd "$tree" && GOCACHE=$work/gc-warm go test -short ./... >/dev/null 2>&1)
log "go-warm GOCACHE prepared: $(du -sm "$work/gc-warm" | cut -f1) MiB"

arms=(go vxgo vxnat vxnlx)
mode() { case $1 in vxgo) echo go ;; vxnat) echo native ;; vxnlx) echo "native -vet-engine vxlint" ;; esac; }

one() { # round arm scenario
  local rnd=$1 a=$2 sc=$3 b=$out/raw/r$rnd-$a-$sc
  local gc=$work/gc-run vc=$work/vc-run
  rm -rf "$gc" "$vc"; mkdir -p "$vc"
  if [ "$sc" = empty ]; then cp -a "$work/gc-warm" "$gc"; rm -rf "$gc/vxtest"; else mkdir -p "$gc"; fi
  sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1
  local cmdv
  if [ "$a" = go ]; then cmdv=(go test -short -json ./...); else cmdv=("$vx" -build $(mode "$a") --trace "$b.trace.json" --all -- -short -json); fi
  mkdir -p "$b.debug"
  local s e
  sudo -n "$work/acctwatch" "$b.pacct" "$b.acct.jsonl" 2>"$b.acct.err" &
  local aw=$!
  sleep 0.4
  s=$(date +%s.%N)
  (cd "$tree" && env "PATH=$PATH" "HOME=$HOME" "GOCACHE=$gc" "VXTEST_CACHE=$vc" "GOMODCACHE=$GOMODCACHE" "VXTEST_VXLINT=$(dirname "$vx")/vxlint" "VXTEST_PHASES=$b.phases.tsv" "VXTEST_SPAWNTRACE_LOG=1" "VXC_DEBUG=cpu,heap" "VXC_DEBUG_DIR=$b.debug" GOPROXY=off GOTOOLCHAIN=local GOFLAGS= CGO_ENABLED=1 bash -c 'echo $$ >"$0"; exec "$@"' "$b.rootpid" "${cmdv[@]}" >"$b.out" 2>"$b.err")
  local rc=$?
  e=$(date +%s.%N)
  sleep 0.4
  sudo -n kill -TERM "$aw" 2>/dev/null; wait "$aw" 2>/dev/null
  sudo -n chmod 644 "$b.acct.jsonl" "$b.pacct" 2>/dev/null
  echo "$(echo "$e - $s" | bc) $rc" >"$b.wall"
  grep -hiE 'spawn tracer|trace incomplete|incomplete' "$b.err" | sort | uniq -c >"$b.tracer"
  gzip -f "$b.out" 2>/dev/null
  log "r$rnd $a $sc rc=$rc wall=$(cut -d' ' -f1 "$b.wall")"
}

for ((rnd = 1; rnd <= rounds; rnd++)); do
  k=$(( (rnd - 1) % ${#arms[@]} ))
  order=("${arms[@]:k}" "${arms[@]:0:k}")
  for sc in cold empty; do
    for a in "${order[@]}"; do one "$rnd" "$a" "$sc"; done
  done
done

for d in "$out"/raw/*.debug; do
  for k in cpu heap; do
    f=$(find "$d" -name "$k.pprof" | head -1)
    [ -n "$f" ] && go tool pprof -top -nodecount=25 "$vx" "$f" >"${d%.debug}.$k.top.txt" 2>&1
  done
done
python3 -I "$here/telemetry.py" "$out" | tee "$out/telemetry.md"

#!/usr/bin/env bash
# Interleaved 4-arm bench: go test, vxtest -build go, -build native, -build scheduled.
# Scenarios per arm and round: cold, warm, empty-cache (go build cache kept, result and vx caches dropped), edit-run (child commit after a parent warm-up).
# Usage: run.sh <owner/name> <commit> <rounds>   (rounds 0 = only the untimed go-test spawn probe)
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
if [ -n "${CHILD_OVERRIDE:-}" ]; then
  git -C "$tree" fetch -q --depth 5 origin "$CHILD_OVERRIDE" || exit 1
  child=$CHILD_OVERRIDE; parent=$commit
else
while read -r c; do
  p=$(git -C "$tree" rev-parse -q --verify "$c^" 2>/dev/null) || continue
  n=$(git -C "$tree" diff --name-only "$p" "$c" | wc -l)
  [ "$n" -le 60 ] || continue
  child=$c; parent=$p; break
done < <(git -C "$tree" log --first-parent --format=%H -n 80 -- '*.go')
fi
log "repo=$repo child=$child parent=$parent kernel=$(uname -r) cpus=$(nproc) go=$(go env GOVERSION)"
co() { git -C "$tree" checkout -q -f "$1" && git -C "$tree" clean -fdxq; }
for r in "$parent" "$commit"; do [ -n "$r" ] || continue; co "$r"; for a in 1 2 3; do (cd "$tree" && go mod download >/dev/null 2>&1) && break; sleep 3; done; done
co "$commit"
export GOPROXY=off

scope=()
probe() { local p=$work/probe.peak e=$work/probe.ev; rm -f "$p" "$e"; "$@" "$here/../vxtest-bench/cgrun.sh" "$p" "$e" -- true >/dev/null 2>&1 && [ -s "$p" ]; }
if [ "$(stat -fc %T /sys/fs/cgroup 2>/dev/null)" = cgroup2fs ] && command -v systemd-run >/dev/null; then
  sys=(sudo -n systemd-run --scope --quiet --collect --uid="$(id -u)" --gid="$(id -g)" -p MemoryAccounting=yes --)
  probe "${sys[@]}" && scope=("${sys[@]}")
fi
log "memory accounting: ${#scope[@]}"

realgo=$(command -v go)
shim=$work/shim; mkdir -p "$shim"
cat >"$shim/go" <<SH
#!/bin/sh
if [ "\$1" = test ]; then echo "go \$*" >>"\$GOTEST_SPAWNS"; fi
exec $realgo "\$@"
SH
chmod +x "$shim/go"

read -r -a arms <<<"${ARMS:-go vxgo vxnat vxsch vxnlx}"
buildmode() { case $1 in vxgo) echo go ;; vxnat) echo native ;; vxsch) echo scheduled ;; vxnlx) echo "native -vet-engine vxlint" ;; esac; }

run() { # round arm scenario cmd...
  local rnd=$1 a=$2 sc=$3; shift 3
  local base=$out/raw/r$rnd-$a-$sc tf=$work/time.out peak=$work/m.peak ev=$work/m.ev
  rm -f "$tf" "$peak" "$ev"
  sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1
  (cd "$tree" && "${scope[@]}" "$here/../vxtest-bench/cgrun.sh" "$peak" "$ev" -- env "PATH=$PATH" "HOME=$HOME" "GOCACHE=$work/gc-$a" "VXTEST_CACHE=$work/vc-$a" "GOMODCACHE=$GOMODCACHE" "VXTEST_VXLINT=$(dirname "$vx")/vxlint" GOPROXY=off GOTOOLCHAIN=local GOFLAGS= CGO_ENABLED=1 /usr/bin/time -f '%e %U %S %M' -o "$tf" timeout --signal=KILL 30m "$@" >"$base.out" 2>"$base.err")
  local rc=$?
  local wall user sys rss
  read -r wall user sys rss < <(tail -n1 "$tf" 2>/dev/null) || true
  local cg=0; [ -s "$peak" ] && cg=$(( $(cat "$peak") / 1024 ))
  local vd; vd=$(jq -r 'select(.Test != null and (.Action=="pass" or .Action=="fail" or .Action=="skip")) | "\(.Package) \(.Test) \(.Action)"' "$base.out" 2>/dev/null | sort -u | sha256sum | cut -c1-16)
  local nv; nv=$(jq -r 'select(.Test != null and (.Action=="pass" or .Action=="fail" or .Action=="skip")) | "\(.Package) \(.Test) \(.Action)"' "$base.out" 2>/dev/null | sort -u >"$base.verdicts"; wc -l <"$base.verdicts")
  jq -nc --arg a "$a" --arg sc "$sc" --arg vd "$vd" --argjson nv "${nv:-0}" --argjson rnd "$rnd" --argjson rc "$rc" \
    --argjson wall "${wall:-0}" --argjson cpu "$(echo "${user:-0} ${sys:-0}" | awk '{print $1+$2}')" --argjson rss "${rss:-0}" --argjson cg "$cg" \
    '{round:$rnd,arm:$a,scenario:$sc,rc:$rc,wall:$wall,cpu:$cpu,rss_kb:$rss,cg_peak_kb:$cg,verdict:$vd,tests:$nv}' >>"$cells"
  gzip -f "$base.out" 2>/dev/null
  log "r$rnd $a $sc rc=$rc wall=${wall:-?} cpu=$(echo "${user:-0} ${sys:-0}" | awk '{print $1+$2}') cg=${cg}KiB tests=${nv:-0}"
}

cmd() { # arm selection(all|since) [scenario]
  local a=$1 sel=$2 sc=${3:-x}
  if [ "$a" = go ]; then echo "go test -short -json ./..."; return; fi
  if [ "$sel" = since ]; then echo "$vx -build $(buildmode "$a") --trace $out/raw/trace-$a-edit.json --since $parent -- -short -json"; else echo "$vx -build $(buildmode "$a") --trace $out/raw/trace-$a-$sc.json --all -- -short -json"; fi
}

for ((rnd = 1; rnd <= rounds; rnd++)); do
  k=$(( (rnd - 1) % ${#arms[@]} ))
  order=("${arms[@]:k}" "${arms[@]:0:k}")
  if (( rnd % 2 == 0 )); then rev=(); for ((i = ${#order[@]} - 1; i >= 0; i--)); do rev+=("${order[i]}"); done; order=("${rev[@]}"); fi
  for a in "${order[@]}"; do
    rm -rf "$work/gc-$a" "$work/vc-$a"; mkdir -p "$work/gc-$a" "$work/vc-$a"
    co "$commit"
    run "$rnd" "$a" cold $(cmd "$a" all cold)
    run "$rnd" "$a" warm $(cmd "$a" all warm)
    if [ "${EMPTY:-0}" = 1 ]; then
      if [ "$a" = go ]; then (cd "$tree" && GOCACHE=$work/gc-$a go clean -testcache); else rm -rf "$work/vc-$a" "$work/gc-$a/vxtest"; mkdir -p "$work/vc-$a"; fi
      run "$rnd" "$a" empty $(cmd "$a" all empty)
    fi
    if [ -n "$child" ]; then
      co "$parent"; run "$rnd" "$a" prep $(cmd "$a" all)
      co "$child"; run "$rnd" "$a" edit $(cmd "$a" since)
    fi
  done
done

if [ "${SEQ:-1}" = 1 ] && [ "$rounds" != 0 ]; then
  for a in vxnat vxsch vxnlx; do
    for r in 1 2; do
      rm -rf "$work/gc-seq" "$work/vc-seq"; mkdir -p "$work/gc-seq" "$work/vc-seq"
      co "$commit"
      GOCACHE=$work/gc-seq
      seqrun() { local n=$1 arm=$2; shift 2
        local base=$out/raw/seq$r-$arm-$n tf=$work/time.out peak=$work/m.peak ev=$work/m.ev
        rm -f "$tf" "$peak" "$ev"; sync
        (cd "$tree" && "${scope[@]}" "$here/../vxtest-bench/cgrun.sh" "$peak" "$ev" -- env "PATH=$PATH" "HOME=$HOME" "GOCACHE=$work/gc-seq" "VXTEST_CACHE=$work/vc-seq" "GOMODCACHE=$GOMODCACHE" "VXTEST_VXLINT=$(dirname "$vx")/vxlint" GOPROXY=off GOTOOLCHAIN=local GOFLAGS= CGO_ENABLED=1 /usr/bin/time -f '%e %U %S %M' -o "$tf" timeout --signal=KILL 30m "$@" >"$base.out" 2>"$base.err")
        local rc=$?; local wall user sys rss; read -r wall user sys rss < <(tail -n1 "$tf" 2>/dev/null) || true
        local cg=0; [ -s "$peak" ] && cg=$(( $(cat "$peak") / 1024 ))
        jq -nc --arg a "$arm" --arg sc "seq$n" --argjson rnd "$r" --argjson rc "$rc" --argjson wall "${wall:-0}" --argjson cpu "$(echo "${user:-0} ${sys:-0}" | awk '{print $1+$2}')" --argjson rss "${rss:-0}" --argjson cg "$cg" '{round:$rnd,arm:$a,scenario:$sc,rc:$rc,wall:$wall,cpu:$cpu,rss_kb:$rss,cg_peak_kb:$cg,verdict:"",tests:0}' >>"$cells"
        log "seq$r $arm run$n rc=$rc wall=${wall:-?} cg=${cg}KiB"; gzip -f "$base.out" 2>/dev/null; }
      seqrun 1 go go test -short -json ./...
      seqrun 2 go go test -short -json ./...
      seqrun 2 "$a" $vx -build $(buildmode "$a") --trace "$out/raw/trace-seq-$a.json" --all -- -short -json
      seqrun 3 "$a" $vx -build $(buildmode "$a") --all -- -short -json
      seqrun 4 "$a" $vx -build $(buildmode "$a") --all -- -short -json
    done
  done
fi

if [ -n "$parent" ]; then
  for pa in vxnat:go vxnat:vxlint vxsch:go; do
    a=${pa%%:*}; eng=${pa##*:}; tag=$a-$eng
    [ "$eng" = vxlint ] && [ ! -x "$(dirname "$vx")/vxlint" ] && { log "probe $tag skipped: no vxlint binary"; continue; }
    for sc in cold edit; do
      rm -rf "$work/gc-$a" "$work/vc-$a"; mkdir -p "$work/gc-$a" "$work/vc-$a"
      sp=$out/raw/spawns-$tag-$sc.txt; : >"$sp"
      pe=(env "PATH=$PATH" "GOCACHE=$work/gc-$a" "VXTEST_CACHE=$work/vc-$a" "VXTEST_VET_ENGINE=$eng" "VXTEST_VXLINT=$(dirname "$vx")/vxlint")
      if [ "$sc" = cold ]; then co "$commit"; c=$(cmd "$a" all); else co "$parent"; (cd "$tree" && "${pe[@]}" $(cmd "$a" all) >/dev/null 2>&1); co "$child"; c=$(cmd "$a" since); fi
      (cd "$tree" && env "PATH=$shim:$PATH" "GOTEST_SPAWNS=$sp" "GOCACHE=$work/gc-$a" "VXTEST_CACHE=$work/vc-$a" "VXTEST_VET_ENGINE=$eng" "VXTEST_VXLINT=$(dirname "$vx")/vxlint" $c >"$out/raw/probe-$tag-$sc.out" 2>"$out/raw/probe-$tag-$sc.err")
      log "probe $tag $sc vet-engine=$eng go-test spawns=$(wc -l <"$sp")"
      jq -nc --arg a "$a" --arg eng "$eng" --arg sc "$sc" --argjson n "$(wc -l <"$sp")" --arg first "$(head -c 600 "$sp" | tr '\n' ';')" '{probe:true,arm:$a,vet_engine:$eng,scenario:$sc,go_test_spawns:$n,first:$first}' >>"$cells"
      grep -hi 'running go test\|falling back\|fell back\|fallback\|warning' "$out/raw/probe-$tag-$sc.err" | sort | uniq -c | head -20 >"$out/raw/reasons-$tag-$sc.txt"
    done
  done
fi
python3 -I "$here/summary.py" "$cells" | tee "$out/summary.md"

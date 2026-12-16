#!/usr/bin/env bash
# Measures vxtest against go test on one repository in one job (one wave = one repetition).
# Scenarios per tool: full-cold, pr-cold, pr-warm, rerun. Tool order alternates by repetition.
# Usage: cell.sh <owner/name> <commit> <rep>
# Env: VXTEST_BIN OUT WORK SHORT(1|0) CMD_TIMEOUT_MIN JOB_BUDGET_MIN
set -uo pipefail
[ -n "${DEBUG:-}" ] && set -x
repo=${1:?}; commit=${2:?}; rep=${3:?}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
out=${OUT:?}; work=${WORK:?}; vx=${VXTEST_BIN:?}
short=${SHORT:-1}; tmo=${CMD_TIMEOUT_MIN:-45}; budget=${JOB_BUDGET_MIN:-270}
t0=$(date +%s)
tree=$work/tree
mkdir -p "$out/raw" "$work" || exit 1
cells=$out/cells.jsonl
: >"$cells"
export GOTOOLCHAIN=local GOFLAGS= GOMAXPROCS= CGO_ENABLED=1
export GOMODCACHE=$work/modcache
sflag=(); [ "$short" = 1 ] && sflag=(-short)
test_args=("${sflag[@]}" -json)
full_args=(-count=1 "${test_args[@]}")
go_test=(go test "${test_args[@]}" ./...)
go_full=(go test "${full_args[@]}" ./...)

log() { echo "[$(( $(date +%s) - t0 ))s] $*"; }
note() { jq -nc --arg s "$1" --arg t "$2" --arg m "$3" --argjson rep "$rep" --arg repo "$repo" \
  '{repo:$repo,rep:$rep,scenario:$s,tool:$t,status:"skipped",reason:$m}' >>"$cells"; }

git init -q "$tree" || exit 1
git -C "$tree" remote add origin "https://github.com/$repo.git"
ok=0
for a in 1 2 3; do
  git -C "$tree" fetch -q --depth 200 origin "$commit" && ok=1 && break
  sleep $((a * 5))
done
[ $ok = 1 ] || { echo "clone failed" >&2; note all all "clone failed"; exit 1; }
git -C "$tree" checkout -q -f FETCH_HEAD || exit 1
child=""; parent=""
while read -r c; do
  p=$(git -C "$tree" rev-parse -q --verify "$c^" 2>/dev/null) || continue
  n=$(git -C "$tree" diff --name-only "$p" "$c" | wc -l)
  [ "$n" -le 60 ] || continue
  child=$c; parent=$p; break
done < <(git -C "$tree" log --first-parent --format=%H -n 80 -- '*.go')
jq -nc --arg repo "$repo" --arg pin "$commit" --arg child "$child" --arg parent "$parent" --arg rep "$rep" \
  --arg files "$( [ -n "$child" ] && git -C "$tree" diff --name-only "$parent" "$child" | tr '\n' ' ')" \
  --arg subject "$( [ -n "$child" ] && git -C "$tree" log -1 --format=%s "$child")" \
  '{repo:$repo,pin:$pin,child:$child,parent:$parent,rep:($rep|tonumber),files:$files,subject:$subject}' >"$out/meta.json"
log "child=$child parent=$parent"

co() { git -C "$tree" checkout -q -f "$1" && git -C "$tree" clean -fdxq; }
for r in "$parent" "$commit"; do
  [ -n "$r" ] || continue
  co "$r"
  for a in 1 2 3; do (cd "$tree" && go mod download -x >/dev/null 2>&1) && break; sleep 3; done
done
co "$commit"
export GOPROXY=off

scope=()
probe() { local p=$work/probe.peak e=$work/probe.ev; rm -f "$p" "$e"; "$@" "$here/cgrun.sh" "$p" "$e" -- true >/dev/null 2>&1 && [ -s "$p" ]; }
if [ "$(stat -fc %T /sys/fs/cgroup 2>/dev/null)" = cgroup2fs ] && command -v systemd-run >/dev/null; then
  sys=(sudo -n systemd-run --scope --quiet --collect --uid="$(id -u)" --gid="$(id -g)" -p MemoryAccounting=yes --)
  probe "${sys[@]}" && scope=("${sys[@]}")
fi
memsrc=none; [ ${#scope[@]} -gt 0 ] && memsrc=cgroup
log "memory accounting: $memsrc"

fresh() { # tool
  case $1 in
    go) rm -rf "$work/gocache-go"; mkdir -p "$work/gocache-go" ;;
    vx) rm -rf "$work/gocache-vx" "$work/vxcache"; mkdir -p "$work/gocache-vx" "$work/vxcache" ;;
  esac
}
envfor() { # tool -> exports
  case $1 in
    go) export GOCACHE=$work/gocache-go ;;
    vx) export GOCACHE=$work/gocache-vx VXTEST_CACHE=$work/vxcache ;;
  esac
}

# measure <scenario> <tool> <tag> -- cmd...   ; tag "t" is timed, "p" is a preparation run (still recorded as prep)
measure() {
  local sc=$1 tool=$2 tag=$3; shift 4
  local base=$out/raw/$sc-$tool tf=$work/time.out peak=$work/m.peak ev=$work/m.ev
  rm -f "$tf" "$peak" "$ev"
  sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1
  envfor "$tool"
  [ "$tool" = go ] && unset VXTEST_CACHE
  local s e
  s=$(date +%s.%N)
  (cd "$tree" && "${scope[@]}" "$here/cgrun.sh" "$peak" "$ev" -- env "PATH=$PATH" "HOME=$HOME" "GOCACHE=$GOCACHE" "VXTEST_CACHE=${VXTEST_CACHE:-}" "GOMODCACHE=$GOMODCACHE" GOPROXY=off GOTOOLCHAIN=local GOFLAGS= CGO_ENABLED=1 /usr/bin/time -f '%e %U %S %M' -o "$tf" timeout --signal=KILL "${tmo}m" "$@" >"$base.$tag.out" 2>"$base.$tag.err")
  local rc=$?
  e=$(date +%s.%N)
  local wall user sys rss
  read -r wall user sys rss < <(tail -n1 "$tf" 2>/dev/null) || true
  local cg=0; [ -s "$peak" ] && cg=$(( $(cat "$peak") / 1024 ))
  local oom=0; grep -q '^oom_kill [1-9]' "$ev" 2>/dev/null && oom=1
  jq -nc --arg sc "$sc" --arg tool "$tool" --arg tag "$tag" --arg repo "$repo" --argjson rep "$rep" --argjson rc "$rc" \
    --argjson wall "${wall:-0}" --argjson user "${user:-0}" --argjson sys "${sys:-0}" --argjson rss "${rss:-0}" --argjson cg "$cg" --argjson oom "$oom" \
    --arg tail "$(tail -n 4 "$base.$tag.err" | cut -c1-400)" \
    '{repo:$repo,rep:$rep,scenario:$sc,tool:$tool,tag:$tag,status:"ok",rc:$rc,wall:$wall,cpu:($user+$sys),rss_kb:$rss,cg_peak_kb:$cg,oom:($oom==1),timeout:($rc==137 or $rc==124),stderr_tail:$tail}' >>"$cells"
  gzip -f "$base.$tag.out" 2>/dev/null
  log "$sc $tool $tag rc=$rc wall=${wall:-?}"
  return 0
}

over() { [ $(( $(date +%s) - t0 )) -gt $(( budget * 60 )) ]; }


if (( rep % 2 )); then tools=(go vx); else tools=(vx go); fi

for t in "${tools[@]}"; do
  if over; then note full-cold "$t" "job budget"; else
    co "$commit"; fresh "$t"
    if [ "$t" = go ]; then measure full-cold go t -- "${go_full[@]}"
    else measure full-cold vx t -- "$vx" --trace "$out/raw/trace-full-cold.json" --all -- "${full_args[@]}"; fi
  fi
done

if [ -z "$child" ]; then
  for t in "${tools[@]}"; do for s in pr-cold pr-warm rerun; do note $s "$t" "no .go commit in history"; done; done
else
  export GOCACHE=$work/gocache-sel VXTEST_CACHE=$work/vxcache-sel; mkdir -p "$GOCACHE" "$VXTEST_CACHE"
  co "$child"
  (cd "$tree" && "$vx" --since "$parent" --dry-run --explain >"$out/raw/selection.explain.txt" 2>&1; "$vx" --since "$parent" --dry-run --format json >"$out/raw/selection.json" 2>/dev/null)
  for t in "${tools[@]}"; do
    if over; then note pr-cold "$t" "job budget"; else
      co "$child"; fresh "$t"
      if [ "$t" = go ]; then measure pr-cold go t -- "${go_test[@]}"
      else measure pr-cold vx t -- "$vx" --trace "$out/raw/trace-pr-cold.json" --since "$parent" -- "${test_args[@]}"; fi
    fi
  done
  for t in "${tools[@]}"; do
    if over; then note pr-warm "$t" "job budget"; note rerun "$t" "job budget"; continue; fi
    co "$parent"; fresh "$t"
    if [ "$t" = go ]; then measure pr-warm go p -- "${go_test[@]}"
    else measure pr-warm vx p -- "$vx" --all -- "${test_args[@]}"; fi
    co "$child"
    if [ "$t" = go ]; then measure pr-warm go t -- "${go_test[@]}"
    else measure pr-warm vx t -- "$vx" --trace "$out/raw/trace-pr-warm.json" --since "$parent" -- "${test_args[@]}"; fi
    if over; then note rerun "$t" "job budget"; continue; fi
    if [ "$t" = go ]; then measure rerun go t -- "${go_test[@]}"
    else measure rerun vx t -- "$vx" --trace "$out/raw/trace-rerun.json" --all -- "${test_args[@]}"; fi
  done
fi

python3 -I "$here/parity.py" "$out" || echo "parity script failed" >&2
python3 -E -s "$here/records.py" "$out" "$(go env GOVERSION)" \
  "$(jq -nc --args '$ARGS.positional' -- "${go_full[@]}")" \
  "$(jq -nc --args '$ARGS.positional' -- "${go_test[@]}")" || echo "::warning::vxtest timing records could not be written" >&2
log done
exit 0

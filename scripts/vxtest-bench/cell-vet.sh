#!/usr/bin/env bash
# Vet-engine matrix of vxtest on one repository in one job (one repetition), plus the parity runs.
# Variants: go test with vet on and off (reference), vxtest -build go|native x -vet off|go|vxlint.
# Scenarios: cold, empty-vx-go-warm, after-vxlint, warm. The warm vxtest arms pass no -count=1: it forces a rerun and bypasses the result cache the arm is meant to measure.
# Usage: cell-vet.sh <owner/name> <commit> <rep>
# Env: VXTEST_BIN OUT WORK SHORT(1|0) CMD_TIMEOUT_MIN VXLINT_BIN (optional)
# Optional: VARIANTS ("vet build" pairs separated by ;), REFS (vet on/off reference rows of go test), PARITY=0 skips the parity runs.
set -uo pipefail
[ -n "${DEBUG:-}" ] && set -x
repo=${1:?}; commit=${2:?}; rep=${3:?}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
out=${OUT:?}; work=${WORK:?}; vx=${VXTEST_BIN:?}
vxlint=${VXLINT_BIN:-$(dirname "$vx")/vxlint}
short=${SHORT:-1}; tmo=${CMD_TIMEOUT_MIN:-45}
tree=$work/tree
mkdir -p "$out/raw" "$work" || exit 1
cells=$out/cells.jsonl
: >"$cells"
export GOTOOLCHAIN=local GOFLAGS= GOMAXPROCS= CGO_ENABLED=1
export GOMODCACHE=$work/modcache
sflag=(); [ "$short" = 1 ] && sflag=(-short)
t0=$(date +%s)
log() { echo "[$(( $(date +%s) - t0 ))s] $*"; }

IFS=$'\t' read -r _ _ wdir pkgs seedpkg < <(awk -F'\t' -v r="$repo" '$1==r' "$here/vet-repos.tsv")
[ -n "${pkgs:-}" ] || { echo "no entry for $repo in vet-repos.tsv" >&2; exit 1; }
read -r -a pk <<<"$pkgs"

note() { jq -nc --arg v "$1" --arg s "$2" --arg b "$3" --arg vet "$4" --arg m "$5" --argjson rep "$rep" --arg repo "$repo" \
  '{repo:$repo,rep:$rep,scenario:$s,variant:$v,build:$b,vet:$vet,status:"skipped",reason:$m}' >>"$cells"; }

git init -q "$tree" || exit 1
git -C "$tree" remote add origin "https://github.com/$repo.git"
ok=0
for a in 1 2 3; do
  git -C "$tree" fetch -q --depth 1 origin "$commit" && ok=1 && break
  sleep $((a * 5))
done
[ $ok = 1 ] || { echo "clone failed" >&2; exit 1; }
git -C "$tree" checkout -q -f FETCH_HEAD || exit 1
for a in 1 2 3; do (cd "$tree/$wdir" && go mod download >/dev/null 2>&1) && break; sleep 3; done
export GOPROXY=off
jq -nc --arg repo "$repo" --arg pin "$commit" --arg rep "$rep" --arg wdir "$wdir" --arg pkgs "$pkgs" --arg go "$(go version)" \
  '{repo:$repo,pin:$pin,rep:($rep|tonumber),workdir:$wdir,pkgs:$pkgs,go:$go}' >"$out/meta.json"

scope=()
probe() { local p=$work/probe.peak e=$work/probe.ev; rm -f "$p" "$e"; "$@" "$here/cgrun.sh" "$p" "$e" -- true >/dev/null 2>&1 && [ -s "$p" ]; }
if [ "$(stat -fc %T /sys/fs/cgroup 2>/dev/null)" = cgroup2fs ] && command -v systemd-run >/dev/null; then
  sys=(sudo -n systemd-run --scope --quiet --collect --uid="$(id -u)" --gid="$(id -g)" -p MemoryAccounting=yes --)
  probe "${sys[@]}" && scope=("${sys[@]}")
fi
memsrc=none; [ ${#scope[@]} -gt 0 ] && memsrc=cgroup
log "memory accounting: $memsrc"

fresh() { rm -rf "$work/gocache" "$work/vxcache" "$tree/$wdir/.vxtest" 2>/dev/null; mkdir -p "$work/gocache" "$work/vxcache"; }
export GOCACHE=$work/gocache VXTEST_CACHE=$work/vxcache

lockon() { :; }
lockoff() { :; }
foreign() { # prints the foreign busy processes: go/vxtest/vxlint/compiler/test binaries not started by this script
  ps -eo pid,ppid,comm | awk -v me=$$ 'NR>1{par[$1]=$2; comm[$1]=$3} END{for(p in comm){ if(comm[p] !~ /^(go|vxtest|vxlint|compile|link|asm|cgo|gcc|cc1|ld|collect2|.*\.test|vxlint-typed)$/) continue; a=p; own=0; while(a>1 && a in par){ if(a==me){own=1;break} a=par[a]} if(!own) printf "%s:%s ", p, comm[p]}}'
}
# measure <scenario> <variant> <build> <vet> <tag> -- cmd...  (cwd is the work directory of the repository)
measure() {
  local sc=$1 variant=$2 build=$3 vet=$4 tag=$5; shift 6
  local base=$out/raw/$sc-$variant-$build-$vet tf=$work/time.out peak=$work/m.peak ev=$work/m.ev
  lockon
  rm -f "$tf" "$peak" "$ev"
  sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1
  local busy_pre busy_post w
  for w in 1 2 3 4 5 6; do busy_pre=$(foreign); [ -z "$busy_pre" ] && break; sleep 10; done
  log "pgrep before $sc $variant $tag: ${busy_pre:-none}"
  (cd "$tree/$wdir" && "${scope[@]}" "$here/cgrun.sh" "$peak" "$ev" -- env "PATH=$PATH" "HOME=$HOME" "GOCACHE=$GOCACHE" "VXTEST_CACHE=$VXTEST_CACHE" "GOMODCACHE=$GOMODCACHE" GOPROXY=off GOTOOLCHAIN=local GOFLAGS= CGO_ENABLED=1 /usr/bin/time -f '%e %U %S %M' -o "$tf" timeout --signal=KILL "${tmo}m" "$@" >"$base.$tag.out" 2>"$base.$tag.err")
  local rc=$?
  busy_post=$(foreign)
  local busy=0; [ -n "$busy_pre$busy_post" ] && busy=1
  local wall user sys rss
  read -r wall user sys rss < <(tail -n1 "$tf" 2>/dev/null) || true
  local cg=0; [ -s "$peak" ] && cg=$(( $(cat "$peak") / 1024 ))
  jq -nc --arg sc "$sc" --arg variant "$variant" --arg build "$build" --arg vet "$vet" --arg tag "$tag" --arg repo "$repo" --argjson rep "$rep" --argjson rc "$rc" \
    --argjson wall "${wall:-0}" --argjson user "${user:-0}" --argjson sys "${sys:-0}" --argjson rss "${rss:-0}" --argjson cg "$cg" --arg mem "$memsrc" --argjson busy "$busy" --arg bp "$busy_pre" --arg bq "$busy_post" \
    --arg tail "$(tail -n 4 "$base.$tag.err" | cut -c1-400)" \
    '{repo:$repo,rep:$rep,scenario:$sc,variant:$variant,build:$build,vet:$vet,tag:$tag,status:"ok",rc:$rc,wall:$wall,cpu:($user+$sys),rss_kb:$rss,cg_peak_kb:$cg,mem_method:$mem,busy:$busy,busy_pre:$bp,busy_post:$bq,timeout:($rc==137 or $rc==124),stderr_tail:$tail}' >>"$cells"
  gzip -f "$base.$tag.out" 2>/dev/null
  log "$sc $variant build=$build vet=$vet $tag rc=$rc wall=${wall:-?}"
  lockoff
  return 0
}

gocmd() { # vet -> command words
  if [ "$1" = off ]; then echo "go test -vet=off"; else echo "go test"; fi
}
vxcmd() { # build vet -> command words up to the package list; the callers append "${pk[@]}" -- -count=1 ...
  case $2 in
    default) echo "$vx --all" ;;
    off) echo "$vx --all -build $1 -vet off" ;;
    go) echo "$vx --all -build $1 -vet on -vet-engine go" ;;
    vxlint) echo "$vx --all -build $1 -vet on -vet-engine vxlint" ;;
  esac
}

engine=unavailable
engine_go=unavailable
reason=""
reason_go=""
if [ ! -x "$vxlint" ]; then reason="no vxlint binary built at this ref"; reason_go=$reason
else
  for b in native go; do
    pr=$("$vx" --all --dry-run -build $b -vet on -vet-engine vxlint "${pk[@]}" -- 2>&1 >/dev/null); prc=$?
    why=""
    if [ $prc -ne 0 ] && grep -qiE 'not available|unknown -vet-engine|flag provided but not defined' <<<"$pr"; then why="vxtest at this ref has no vxlint vet engine"
    elif [ $prc -ne 0 ] && [ "$b" = go ] && grep -qiE 'requires -build native|-build native' <<<"$pr"; then why="the vxlint engine needs -build native until #460 merges"
    elif [ $prc -ne 0 ]; then why="probe exit $prc: $(head -c 200 <<<"$pr" | tr '\n' ' ')"; fi
    if [ "$b" = native ]; then reason=$why; [ -z "$why" ] && engine=ok
    else reason_go=$why; [ -z "$why" ] && engine_go=ok; fi
  done
fi
export PATH="$(dirname "$vxlint"):$PATH"
log "vxlint engine: native=$engine $reason; go=$engine_go $reason_go"

IFS=';' read -r -a variants <<<"${VARIANTS:-off go;go go;vxlint go;off native;go native;vxlint native}"
read -r -a refs <<<"${REFS:-on off}"

shimdir=$work/shim
mkdir -p "$shimdir"
realgo=$(command -v go)
printf '#!/bin/sh\necho "go $*" >>"$VXSHIM_LOG"\nexec %s "$@"\n' "$realgo" >"$shimdir/go"
[ -x "$vxlint" ] && printf '#!/bin/sh\necho "vxlint $*" >>"$VXSHIM_LOG"\nexec %s "$@"\n' "$vxlint" >"$shimdir/vxlint"
chmod +x "$shimdir"/* 2>/dev/null
proof() { # build vet : one untimed run with logging shims on go and vxlint, to prove which engine ran
  local build=$1 vet=$2 log=$out/raw/proof-$build-$vet.log
  fresh; : >"$log"; lockon
  (cd "$tree/$wdir" && env VXSHIM_LOG="$log" VXTEST_VXLINT="$shimdir/vxlint" PATH="$shimdir:$PATH" $(vxcmd "$build" "$vet") "${pk[@]}" -- -count=1 -run '^$' >/dev/null 2>"$log.err"); local rc=$?
  lockoff
  local gv wk
  gv=$(grep -c '^go vet' "$log"); wk=$(grep -c '^vxlint .*typed-worker' "$log")
  jq -nc --arg b "$build" --arg v "$vet" --arg repo "$repo" --argjson rc "$rc" --argjson gv "${gv:-0}" --argjson wk "${wk:-0}" \
    '{repo:$repo,build:$b,vet:$v,rc:$rc,go_vet_calls:$gv,vxlint_worker_calls:$wk}' >>"$out/proof.jsonl"
  log "proof build=$build vet=$vet rc=$rc go_vet_calls=${gv:-0} vxlint_worker_calls=${wk:-0}"
}
skipv() { [ "$2" = vxlint ] || return 1; if [ "$1" = go ]; then [ "$engine_go" != ok ]; else [ "$engine" != ok ]; fi; }
whyv() { if [ "$1" = go ]; then echo "$reason_go"; else echo "$reason"; fi; }

# reference rows
for vet in "${refs[@]}"; do
  fresh; measure cold go-test go "$vet" t -- $(gocmd "$vet") -count=1 "${sflag[@]}" -json "${pk[@]}"
  fresh
  measure warm go-test go "$vet" p -- $(gocmd "$vet") "${sflag[@]}" -json "${pk[@]}"
  measure warm go-test go "$vet" t -- $(gocmd "$vet") "${sflag[@]}" -json "${pk[@]}"
done

# go test baselines for the two scenarios that prime a cache first
fresh
measure empty-vx-go-warm go-test go on p -- go test -count=1 -run '^$' "${sflag[@]}" "${pk[@]}"
measure empty-vx-go-warm go-test go on t -- go test -count=1 "${sflag[@]}" -json "${pk[@]}"
fresh
[ -x "$vxlint" ] && measure after-vxlint vxlint go on p -- "$vxlint" ./...
measure after-vxlint go-test go on t -- go test -count=1 "${sflag[@]}" -json "${pk[@]}"

fresh
measure gocache-restored go-test go on p -- go test -count=1 -run '^$' "${sflag[@]}" "${pk[@]}"
measure gocache-restored go-test go on t -- go test -count=1 "${sflag[@]}" -json "${pk[@]}"

for bv in "${variants[@]}"; do
  read -r vet build <<<"$bv"
  if skipv "$build" "$vet"; then for sc in cold empty-vx-go-warm gocache-restored after-vxlint warm; do note vxtest $sc "$build" "$vet" "engine unavailable: $(whyv "$build")"; done; continue; fi
  [ "$vet" != off ] && [ "$vet" != default ] && proof "$build" "$vet"
  fresh
  measure cold vxtest "$build" "$vet" t -- $(vxcmd "$build" "$vet") "${pk[@]}" -- -count=1 "${sflag[@]}" -json
  fresh
  measure empty-vx-go-warm go-test go on p -- go test -count=1 -run '^$' "${sflag[@]}" "${pk[@]}"
  rm -rf "$work/vxcache"; mkdir -p "$work/vxcache"
  measure empty-vx-go-warm vxtest "$build" "$vet" t -- $(vxcmd "$build" "$vet") "${pk[@]}" -- -count=1 "${sflag[@]}" -json
  if [ ! -x "$vxlint" ]; then note vxtest after-vxlint "$build" "$vet" "engine unavailable: $reason"
  else
    fresh
    measure after-vxlint vxlint "$build" "$vet" p -- "$vxlint" ./...
    measure after-vxlint vxtest "$build" "$vet" t -- $(vxcmd "$build" "$vet") "${pk[@]}" -- -count=1 "${sflag[@]}" -json
  fi
  fresh
  measure gocache-restored vxtest "$build" "$vet" p -- $(vxcmd "$build" "$vet") "${pk[@]}" -- -count=1 -run '^$' "${sflag[@]}" -json
  rm -rf "$work/vxcache"; mkdir -p "$work/vxcache"
  measure gocache-restored vxtest "$build" "$vet" t -- $(vxcmd "$build" "$vet") "${pk[@]}" -- -count=1 "${sflag[@]}" -json
  fresh
  measure warm vxtest "$build" "$vet" p -- $(vxcmd "$build" "$vet") "${pk[@]}" -- "${sflag[@]}" -json
  measure warm vxtest "$build" "$vet" t -- $(vxcmd "$build" "$vet") "${pk[@]}" -- "${sflag[@]}" -json
done

# parity runs: clean tree, then a tree with a seeded vet failure
par=$out/parity-raw
mkdir -p "$par"
pruns() { # label
  local l=$1 w=$par
  fresh
  (cd "$tree/$wdir" && go test -count=1 "${sflag[@]}" -json "${pk[@]}" >"$w/$l-go.out" 2>"$w/$l-go.err"; echo $? >"$w/$l-go.rc")
  fresh
  (cd "$tree/$wdir" && "$vx" --all -build go -vet on -vet-engine go "${pk[@]}" -- -count=1 "${sflag[@]}" -json >"$w/$l-vxgo.out" 2>"$w/$l-vxgo.err"; echo $? >"$w/$l-vxgo.rc")
  if [ "$engine" = ok ]; then
    fresh
    (cd "$tree/$wdir" && "$vx" --all -build native -vet on -vet-engine vxlint "${pk[@]}" -- -count=1 "${sflag[@]}" -json >"$w/$l-vxlint.out" 2>"$w/$l-vxlint.err"; echo $? >"$w/$l-vxlint.rc")
  else
    echo "engine unavailable: $reason" >"$w/$l-vxlint.unavailable"
  fi
  if [ "$engine_go" = ok ]; then
    fresh
    (cd "$tree/$wdir" && "$vx" --all -build go -vet on -vet-engine vxlint "${pk[@]}" -- -count=1 "${sflag[@]}" -json >"$w/$l-vxlintgo.out" 2>"$w/$l-vxlintgo.err"; echo $? >"$w/$l-vxlintgo.rc")
  else
    echo "engine unavailable: $reason_go" >"$w/$l-vxlintgo.unavailable"
  fi
  gzip -f "$w"/$l-*.out 2>/dev/null
  log "parity $l done"
}
[ "${PARITY:-1}" = 0 ] && { log done; exit 0; }
pruns clean
name=$(cd "$tree/$wdir" && go list -f '{{.Name}}' "$seedpkg" 2>/dev/null)
if [ -n "$name" ]; then
  seed=$tree/$wdir/$seedpkg/zzvetseed.go
  printf 'package %s\n\nimport "fmt"\n\nfunc zzVetSeed() string { return fmt.Sprintf("%%d", "x") }\n' "$name" >"$seed"
  pruns seeded
  rm -f "$seed"
else
  echo "no seed package name for $repo" >"$par/seeded-go.unavailable"
fi

python3 -I "$here/parity-vet.py" "$out" || echo "parity script failed" >&2
log done
exit 0

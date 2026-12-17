#!/usr/bin/env bash
# Remote-cache proof for one repository. Usage: rc.sh seed|read
# Env: REPEAT (extra edit-scenario repetitions, read phase) VXTEST_BIN OUT WORK REPO SHA DIRSUB PKGS FLAGS TARGET EXTRAS SEEDDIR CMD_TIMEOUT_MIN
set -uo pipefail
[ -n "${DEBUG:-}" ] && set -x
phase=${1:?seed|read}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
out=${OUT:?}; work=${WORK:?}; vx=${VXTEST_BIN:?}
repo=${REPO:?}; sha=${SHA:?}; dirsub=${DIRSUB:-.}; pkgs=${PKGS:-./...}; flags=${FLAGS:-}; target=${TARGET:?}
tmo=${CMD_TIMEOUT_MIN:-40}
t0=$(date +%s)
tree=$work/tree
mkdir -p "$out/raw" "$work" || exit 1
cells=$out/cells.jsonl; parity=$out/parity.jsonl; : >"$cells"; : >"$parity"
export GOTOOLCHAIN=local GOFLAGS= GOMAXPROCS= CGO_ENABLED=1 GOMODCACHE=$work/modcache
log() { echo "[$(( $(date +%s) - t0 ))s] $*"; }

fetch_tree() {
  git init -q "$tree" || exit 1
  git -C "$tree" remote add origin "https://github.com/$repo.git"
  local ok=0 a
  for a in 1 2 3; do git -C "$tree" fetch -q --depth 1 origin "$sha" && ok=1 && break; sleep $((a * 5)); done
  [ $ok = 1 ] || { echo "clone failed" >&2; exit 1; }
  git -C "$tree" checkout -q -f FETCH_HEAD || exit 1
  for a in 1 2 3; do (cd "$tree/$dirsub" && go mod download >/dev/null 2>&1 && go list -deps -test $pkgs >/dev/null 2>&1) && break; sleep 3; done
  export GOPROXY=off
}
revert() { git -C "$tree" checkout -q -f "$sha" && git -C "$tree" clean -fdxq; }

scope=()
probe() { local p=$work/probe.peak e=$work/probe.ev; rm -f "$p" "$e"; "$@" "$here/cgrun.sh" "$p" "$e" -- true >/dev/null 2>&1 && [ -s "$p" ]; }
if [ "$(stat -fc %T /sys/fs/cgroup 2>/dev/null)" = cgroup2fs ] && command -v systemd-run >/dev/null; then
  sys=(sudo -n systemd-run --scope --quiet --collect --uid="$(id -u)" --gid="$(id -g)" -p MemoryAccounting=yes --)
  probe "${sys[@]}" && scope=("${sys[@]}")
fi
log "memory accounting: $([ ${#scope[@]} -gt 0 ] && echo cgroup || echo none)"

srv_pid=""; srv_port=""
srv_start() { # dir [token]
  rm -f "$work/port"
  RC_TOKEN=${2:-} "$work/server" -delay "${RC_DELAY:-0}" -dir "$1" -port-file "$work/port" 2>>"$out/server.log" &
  srv_pid=$!
  local i; for i in $(seq 100); do [ -s "$work/port" ] && break; sleep 0.1; done
  srv_port=$(cat "$work/port")
  log "server on $srv_port dir $1"
}
srv_stop() { [ -n "$srv_pid" ] && kill "$srv_pid" 2>/dev/null; wait "$srv_pid" 2>/dev/null; srv_pid=""; }
srv_stats() { curl -fsS "http://127.0.0.1:$srv_port/_stats" 2>/dev/null || echo '{}'; }
trap srv_stop EXIT

# measure <scenario> <tool go|vx|vxr> <rc-var> -- cmd...   (cmd runs inside the tree directory)
measure() {
  local sc=$1 tool=$2; shift 3
  local base=$out/raw/$sc tf=$work/time.out peak=$work/m.peak ev=$work/m.ev
  rm -f "$tf" "$peak" "$ev"
  sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1
  local before after; before=$( [ -n "$srv_pid" ] && srv_stats || echo '{}')
  local s e; s=$(date +%s.%N)
  (cd "$tree/$dirsub" && "${scope[@]}" "$here/cgrun.sh" "$peak" "$ev" -- env "PATH=$PATH" "HOME=$HOME" \
     "GOCACHE=$work/s-${SCDIR:-$sc}/gocache" "VXTEST_CACHE=$work/s-${SCDIR:-$sc}/test" "GOMODCACHE=$GOMODCACHE" GOPROXY=off GOTOOLCHAIN=local GOFLAGS= CGO_ENABLED=1 \
     "VXC_CACHE_TOKEN=${RC_CLIENT_TOKEN:-}" /usr/bin/time -f '%e %U %S %M' -o "$tf" timeout --signal=KILL "${tmo}m" "$@" >"$base.out" 2>"$base.err")
  local rc=$?
  e=$(date +%s.%N)
  after=$( [ -n "$srv_pid" ] && srv_stats || echo '{}')
  local wall user sys rss; read -r wall user sys rss < <(tail -n1 "$tf" 2>/dev/null) || true
  local cg=0; [ -s "$peak" ] && cg=$(( $(cat "$peak") / 1024 ))
  local delta; delta=$(jq -nc --argjson a "$after" --argjson b "$before" 'if ($a|length)==0 then {} else ($a|with_entries(.value -= ($b[.key] // 0))) end')
  jq -nc --arg sc "$sc" --arg tool "$tool" --arg repo "$repo" --argjson rc "$rc" --argjson wall "${wall:-0}" --argjson user "${user:-0}" --argjson sys "${sys:-0}" \
    --argjson rss "${rss:-0}" --argjson cg "$cg" --argjson srv "$delta" --arg tail "$(tail -n 3 "$base.err" | cut -c1-300)" \
    '{repo:$repo,scenario:$sc,tool:$tool,rc:$rc,wall:$wall,cpu:($user+$sys),rss_kb:$rss,cg_peak_kb:$cg,server:$srv,stderr_tail:$tail}' >>"$cells"
  gzip -f "$base.out" 2>/dev/null
  log "$sc $tool rc=$rc wall=${wall:-?} cpu=$(awk -v u="${user:-0}" -v s="${sys:-0}" 'BEGIN{print u+s}')"
  return 0
}

gotest() { # scenario
  rm -rf "$work/s-$1"; mkdir -p "$work/s-$1/gocache"
  measure "$1" go x -- go test -count=1 $flags -json $pkgs
}
vxrun() { # scenario tool(vx|vxr) [extra vxtest flags]
  local sc=$1 tool=$2; shift 2
  if [ -z "${SCDIR:-}" ]; then rm -rf "$work/s-$sc"; fi
  mkdir -p "$work/s-${SCDIR:-$sc}/gocache" "$work/s-${SCDIR:-$sc}/test"
  local r=(); [ "$tool" = vxr ] && r=(--remote "http://127.0.0.1:$srv_port/vx")
  measure "$sc" "$tool" x -- "$vx" --no-tui --trace "$out/raw/$sc.trace.json" "${r[@]}" "$@" --all $pkgs -- $flags -json
}
cmp_parity() { # name go-scenario vx-scenario
  python3 -I "$here/parity.py" "$1" "$out/raw/$2.out.gz" "$out/raw/$3.out.gz" "$cells" "$2" "$3" >>"$parity"
}

apply_benign() { printf '\nvar vxtestRemoteCacheProbe = 1\n' >>"$tree/$dirsub/$target"; }
apply_mutant() { printf '\nfunc init() { panic("vxtest-remote-cache-mutant") }\n' >>"$tree/$dirsub/$target"; }

go build -o "$work/server" "$here/server.go" || exit 1
fetch_tree
{ echo "repo $repo @ $sha dir=$dirsub pkgs=$pkgs flags=$flags target=$target"; go version; nproc; "$vx" -version 2>&1 | head -1; } | tee "$out/info.txt"

case $phase in
seed)
  mkdir -p "$work/srv"
  gotest go-cold
  vxrun vx-cold vx
  srv_start "$work/srv"
  vxrun vxr-write vxr
  srv_stop
  cmp_parity seed-vx-cold-vs-go go-cold vx-cold
  cmp_parity seed-vxr-write-vs-go go-cold vxr-write
  du -sk "$work/srv" | awk '{print $1}' >"$out/server_kb.txt"
  find "$work/srv" -type f ! -name '.tmp-*' | wc -l >"$out/server_entries.txt"
  tar -C "$work" -cf "$out/server.tar" srv
  if [ "${EXTRAS:-0}" = 1 ]; then
    # two writers on one empty server at once, each with its own checkout, local caches and Go cache
    mkdir -p "$work/srv2"; cp -r "$tree" "$work/tree2"
    srv_start "$work/srv2"
    rm -rf "$work/s-conc1" "$work/s-conc2"; mkdir -p "$work/s-conc1/gocache" "$work/s-conc2/gocache"
    cpids=()
    for k in 1 2; do
      t=$tree; [ $k = 2 ] && t=$work/tree2
      (cd "$t/$dirsub" && GOCACHE=$work/s-conc$k/gocache VXTEST_CACHE=$work/s-conc$k/test GOPROXY=off "$vx" --no-tui --trace "$out/raw/conc$k.trace.json" --remote "http://127.0.0.1:$srv_port/vx" --all $pkgs -- $flags -json >"$out/raw/conc$k.out" 2>"$out/raw/conc$k.err"; echo $? >"$out/raw/conc$k.rc") &
      cpids+=($!)
    done
    wait "${cpids[@]}"
    gzip -f "$out/raw/conc1.out" "$out/raw/conc2.out"
    jq -nc --arg rc1 "$(cat "$out/raw/conc1.rc")" --arg rc2 "$(cat "$out/raw/conc2.rc")" --argjson srv "$(srv_stats)" '{scenario:"conc-write",tool:"vxr",rc1:$rc1,rc2:$rc2,server:$srv}' >>"$cells"
    # a third, fresh client reads what the two wrote: every entry must verify and the results must equal go test
    vxrun conc-read vxr
    cmp_parity conc-write1-vs-go go-cold conc1
    cmp_parity conc-write2-vs-go go-cold conc2
    cmp_parity conc-read-vs-go go-cold conc-read
    srv_stop
  fi
  ;;
read)
  tar -C "$work" -xf "$SEEDDIR/server.tar"
  cp "$SEEDDIR/raw/go-cold.out.gz" "$out/raw/go-cold.out.gz"
  cp "$SEEDDIR/cells.jsonl" "$out/seed-cells.jsonl"
  jq -r "select(.scenario==\"go-cold\")|.rc" "$SEEDDIR/cells.jsonl" >"$out/raw/go-cold.rc"
  srv_start "$work/srv"
  vxrun vxr-read vxr
  cmp_parity read-vxr-vs-go go-cold vxr-read
  SCDIR=vxr-read vxrun vxr-read-local-warm-repeat vxr
  cmp_parity read-repeat-vs-go go-cold vxr-read-local-warm-repeat
  # one benign change: the touched package and its dependents must miss, the rest must hit
  apply_benign
  gotest edit-go
  vxrun edit-vxr vxr
  cmp_parity edit-vxr-vs-go edit-go edit-vxr
  srv_stop
  for i in $(seq 1 "${REPEAT:-0}"); do
    rm -rf "$work/srv"; tar -C "$work" -xf "$SEEDDIR/server.tar"
    srv_start "$work/srv"
    gotest "edit-go-r$i"
    vxrun "edit-vxr-r$i" vxr
    cmp_parity "edit-r$i-vs-go" "edit-go-r$i" "edit-vxr-r$i"
    srv_stop
  done
  for d in 5ms 20ms 50ms; do
    rm -rf "$work/srv"; tar -C "$work" -xf "$SEEDDIR/server.tar"
    RC_DELAY=$d srv_start "$work/srv"
    vxrun edit-vxr-rtt$d vxr
    cmp_parity edit-rtt$d-vs-go edit-go edit-vxr-rtt$d
    srv_stop
  done
  rm -rf "$work/srv"; tar -C "$work" -xf "$SEEDDIR/server.tar"
  srv_start "$work/srv"
  revert
  # a behaviour change: a stale hit would pass where go test fails
  apply_mutant
  gotest mutant-go
  vxrun mutant-vxr vxr
  cmp_parity mutant-vxr-vs-go mutant-go mutant-vxr
  revert
  # the untouched tree again must still hit (the failed mutant run must not have poisoned the remote)
  vxrun after-mutant-vxr vxr
  cmp_parity after-mutant-vs-go go-cold after-mutant-vxr
  gotest go-cold-read
  srv_stop
  if [ "${EXTRAS:-0}" = 1 ]; then
    # unreachable remote: one failure, never the run
    rm -rf "$work/s-down-vxr"; mkdir -p "$work/s-down-vxr/gocache" "$work/s-down-vxr/test"
    measure down-vxr vxr x -- "$vx" --no-tui --remote "http://127.0.0.1:1/vx" --all $pkgs -- $flags -json
    cmp_parity unreachable-vs-go go-cold down-vxr
    # token required, client sends none: every request is 401
    tar -C "$work" -xf "$SEEDDIR/server.tar"
    srv_start "$work/srv" secret
    vxrun noauth-vxr vxr
    cmp_parity noauth-vs-go go-cold noauth-vxr
    jq -nc --argjson srv "$(srv_stats)" '{scenario:"noauth-server",server:$srv}' >>"$cells"
    RC_CLIENT_TOKEN=secret vxrun auth-vxr vxr
    cmp_parity auth-vs-go go-cold auth-vxr
    srv_stop
    # corrupted entries: every fourth entry is overwritten with garbage of its own size
    tar -C "$work" -xf "$SEEDDIR/server.tar"
    n=0; while read -r f; do n=$((n + 1)); [ $((n % 4)) = 0 ] && head -c "$(stat -c %s "$f")" /dev/urandom >"$f"; done < <(find "$work/srv" -type f ! -name '.tmp-*' | sort)
    srv_start "$work/srv"
    vxrun corrupt-vxr vxr
    cmp_parity corrupt-vs-go go-cold corrupt-vxr
    srv_stop
  fi
  ;;
esac
log done
exit 0

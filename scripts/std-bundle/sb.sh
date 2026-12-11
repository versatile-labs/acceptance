#!/usr/bin/env bash
# Standard library bundle proof for one repository. Usage: sb.sh seed|read
# Env: VXTEST_BIN OUT WORK REPO SHA DIRSUB PKGS FLAGS ROUNDS SEEDDIR
set -uo pipefail
phase=${1:?seed|read}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
rc=$(cd "$here/../remote-cache" && pwd)
out=${OUT:?}; work=${WORK:?}; vx=${VXTEST_BIN:?}
t0=$(date +%s)
mkdir -p "$out/raw" "$work" || exit 1
cells=$out/cells.jsonl; parity=$out/parity.jsonl; : >"$cells"; : >"$parity"
export GOTOOLCHAIN=local GOFLAGS= GOMAXPROCS= CGO_ENABLED=1 GOMODCACHE=$work/modcache
log() { echo "[$(( $(date +%s) - t0 ))s] $*"; }

srv_pid=""; srv_port=""
srv_start() {
  rm -f "$work/port"
  "$work/server" -dir "$1" -port-file "$work/port" 2>>"$out/server.log" &
  srv_pid=$!
  local i; for i in $(seq 100); do [ -s "$work/port" ] && break; sleep 0.1; done
  srv_port=$(cat "$work/port")
  log "server on $srv_port dir $1"
}
srv_stop() { [ -n "$srv_pid" ] && kill "$srv_pid" 2>/dev/null; wait "$srv_pid" 2>/dev/null; srv_pid=""; }
srv_stats() { curl -fsS "http://127.0.0.1:$srv_port/_stats" 2>/dev/null || echo '{}'; }
trap srv_stop EXIT

go build -o "$work/server" "$rc/server.go" || exit 1

probe() { # file
  { echo "uname: $(uname -srm) nproc $(nproc)"; echo "go: $(command -v go) GOROOT=$(go env GOROOT)"; go env | grep -E '^(GOAMD64|GOFLAGS|GOEXPERIMENT|CGO_ENABLED|CC|CGO_CFLAGS|GOGCCFLAGS|GOHOSTARCH|GOTOOLDIR|GOCACHEPROG)='
    echo "gcc: $(gcc --version 2>&1 | head -1) $(command -v gcc)"; env | grep -E '^(GO|CGO|CC|CXX|TMP|HOME|PATH)=' | sed 's/^PATH=.*/PATH=<set>/'; } >"$1" 2>&1
  local hc; hc=$(mktemp -d)
  (cd "$work" && GOCACHE=$hc GODEBUG=gocachehash=1 go build fmt os/user net/http 2>&1 | grep -v moduleIndex | sed 's/^HASH\[[^]]*\]: //' | grep -v 'cgo compile' | sort >"$1.hash")
  rm -rf "$hc"
}
probe "$out/probe.txt"

if [ "$phase" = seed ]; then
  mkdir -p "$work/srv"
  srv_start "$work/srv"
  s=$(date +%s.%N)
  VXTEST_REMOTE="http://127.0.0.1:$srv_port/vx" "$vx" cache seed-std 2>&1 | tee "$out/seed.txt"
  e=$(date +%s.%N)
  srv_stop
  echo "seed wall $(awk -v a="$s" -v b="$e" 'BEGIN{print b-a}') s" | tee -a "$out/seed.txt"
  find "$work/srv" -type f ! -name '.tmp-*' -printf '%s %p\n' | tee -a "$out/seed.txt"
  tar -C "$work" -cf "$out/server.tar" srv
  exit 0
fi

repo=${REPO:?}; sha=${SHA:?}; dirsub=${DIRSUB:-.}; pkgs=${PKGS:-./...}; flags=${FLAGS:-}; rounds=${ROUNDS:-3}
tree=$work/tree
git init -q "$tree" || exit 1
git -C "$tree" remote add origin "https://github.com/$repo.git"
ok=0; for a in 1 2 3; do git -C "$tree" fetch -q --depth 1 origin "$sha" && ok=1 && break; sleep $((a * 5)); done
[ $ok = 1 ] || { echo "clone failed" >&2; exit 1; }
git -C "$tree" checkout -q -f FETCH_HEAD || exit 1
for a in 1 2 3; do (cd "$tree/$dirsub" && go mod download >/dev/null 2>&1 && go list -deps -test $pkgs >/dev/null 2>&1) && break; sleep 3; done
export GOPROXY=off
{ echo "repo $repo @ $sha dir=$dirsub pkgs=$pkgs flags=$flags"; go version; nproc; } | tee "$out/info.txt"

cp "$SEEDDIR/probe.txt" "$out/seed-probe.txt"; diff "$SEEDDIR/probe.txt" "$out/probe.txt" >"$out/probe.diff"; diff "$SEEDDIR/probe.txt.hash" "$out/probe.txt.hash" >"$out/probe-hash.diff"; wc -l "$out/probe.diff" "$out/probe-hash.diff"
tar -C "$work" -xf "$SEEDDIR/server.tar"
srv_start "$work/srv"
files_before=$(find "$work/srv" -type f ! -name '.tmp-*' | wc -l)

measure() { # scenario round -- cmd...
  local sc=$1 round=$2; shift 3
  local base=$out/raw/$sc-$round tf=$work/time.out
  rm -rf "$work/s"; mkdir -p "$work/s/gocache" "$work/s/test"
  sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1
  vmstat 1 >"$base.vmstat" 2>&1 & local vm=$!
  local before after; before=$(srv_stats)
  (cd "$tree/$dirsub" && env "GOCACHE=$work/s/gocache" "VXTEST_CACHE=$work/s/test" GOPROXY=off \
     /usr/bin/time -f '%e %U %S %M' -o "$tf" "$@" >"$base.out" 2>"$base.err")
  local code=$?
  kill $vm 2>/dev/null
  after=$(srv_stats)
  local wall user sys rss; read -r wall user sys rss < <(tail -n1 "$tf" 2>/dev/null) || true
  local delta; delta=$(jq -nc --argjson a "$after" --argjson b "$before" 'if ($a|length)==0 then {} else ($a|with_entries(.value -= ($b[.key] // 0))) end')
  local note; note=$(grep -h 'std bundle' "$base.err" | head -1 | cut -c1-300)
  local sum; sum=$(grep -h '^vxtest:.*wall' "$base.err" | tail -1 | cut -c1-400)
  jq -nc --arg sc "$sc-$round" --arg kind "$sc" --argjson round "$round" --arg repo "$repo" --argjson rc "$code" --argjson wall "${wall:-0}" --argjson user "${user:-0}" --argjson sys "${sys:-0}" \
    --argjson rss "${rss:-0}" --argjson srv "$delta" --arg note "$note" --arg sum "$sum" \
    '{repo:$repo,scenario:$sc,kind:$kind,round:$round,rc:$rc,wall:$wall,cpu:($user+$sys),rss_kb:$rss,server:$srv,bundle_note:$note,summary:$sum}' >>"$cells"
  gzip -f "$base.out" 2>/dev/null
  log "$sc $round rc=$code wall=${wall:-?} $note"
}
cmp_parity() { python3 -I "$rc/parity.py" "$1" "$out/raw/$2.out.gz" "$out/raw/$3.out.gz" "$cells" "$2" "$3" >>"$parity"; }

for r in $(seq "$rounds"); do
  measure go-cold "$r" -- go test -count=1 $flags -json $pkgs
  measure vx-cold "$r" -- "$vx" --no-tui --trace "$out/raw/vx-cold-$r.trace.json" --all $pkgs -- $flags -json
  measure vx-std "$r" -- env VXC_CACHE_READONLY=1 VXTEST_STD_BUNDLE=verbose "$vx" --no-tui --trace "$out/raw/vx-std-$r.trace.json" --remote "http://127.0.0.1:$srv_port/vx" --all $pkgs -- $flags -json
  measure vx-rem "$r" -- env VXC_CACHE_READONLY=1 VXTEST_STD_BUNDLE=off "$vx" --no-tui --trace "$out/raw/vx-rem-$r.trace.json" --remote "http://127.0.0.1:$srv_port/vx" --all $pkgs -- $flags -json
  if [ "$r" = 1 ]; then
    measure vx-std-text "$r" -- env VXC_CACHE_READONLY=1 VXTEST_STD_BUNDLE=verbose "$vx" --no-tui --remote "http://127.0.0.1:$srv_port/vx" --all $pkgs -- $flags
    measure vx-cold-text "$r" -- "$vx" --no-tui --all $pkgs -- $flags
    tail -3 "$out/raw/vx-std-text-$r.err" | cut -c1-500; tail -3 "$out/raw/vx-cold-text-$r.err" | cut -c1-500
  fi
  cmp_parity "vx-cold-vs-go-$r" "go-cold-$r" "vx-cold-$r"
  cmp_parity "vx-std-vs-go-$r" "go-cold-$r" "vx-std-$r"
done
files_after=$(find "$work/srv" -type f ! -name '.tmp-*' | wc -l)
echo "remote objects before $files_before after $files_after (readers never write)" | tee -a "$out/info.txt"
srv_stop

python3 -I - "$cells" "$parity" "$repo" <<'PY' | tee "$out/summary.md"
import json, statistics, sys
cells = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
par = [json.loads(l) for l in open(sys.argv[2]) if l.strip()]
print(f"### {sys.argv[3]}\n\n| scenario | wall s (runs) | median | cpu s median | rc |\n|---|---|---|---|---|")
for k in ("go-cold", "vx-cold", "vx-rem", "vx-std"):
    rs = [c for c in cells if c["kind"] == k]
    w = [c["wall"] for c in rs]
    print(f"| {k} | {', '.join(f'{x:.2f}' for x in w)} | {statistics.median(w):.2f} | {statistics.median(c['cpu'] for c in rs):.1f} | {','.join(str(c['rc']) for c in rs)} |")
print()
for c in cells:
    if c["kind"] == "vx-std":
        print(f"- round {c['round']}: {c['bundle_note']} | {c['summary'][:200]} | server gets {c['server'].get('gets')} bytes_out {c['server'].get('bytes_out')} puts {c['server'].get('puts')}")
print()
bad = [p for p in par if not p.get("ok")]
print(f"parity: {len(par) - len(bad)}/{len(par)} ok" + ("" if not bad else " BAD: " + json.dumps(bad)[:600]))
PY
log done

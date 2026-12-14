#!/usr/bin/env bash
# Edit-and-run: for the last N real commits of a repository, the time to rerun after the change with warm caches, go test against vxtest builds.
# Usage: run.sh <owner/name> <commits> <rounds>
# Env: VX_ARMS ("name=path name=path"), OUT, WORK
set -uo pipefail
repo=${1:?}; ncommits=${2:?}; rounds=${3:?}
out=${OUT:?}; work=${WORK:?}; arms_spec=${VX_ARMS:?}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
tree=$work/tree
mkdir -p "$out/raw" "$work"
cells=$out/cells.jsonl; : >"$cells"
export GOTOOLCHAIN=local GOFLAGS= GOMAXPROCS= CGO_ENABLED=1 GOMODCACHE=$work/modcache
t0=$(date +%s)
log() { echo "[$(( $(date +%s) - t0 ))s] $*"; }

git clone -q --depth 400 "https://github.com/$repo.git" "$tree" || exit 1
head=$(git -C "$tree" rev-parse HEAD)
log "head=$head kernel=$(uname -r) cpus=$(nproc)"
declare -A bin
names=(go)
for kv in $arms_spec; do bin[${kv%%=*}]=${kv#*=}; names+=("${kv%%=*}"); done

pairs=(); skipped=0
while read -r c; do
  p=$(git -C "$tree" rev-parse -q --verify "$c^" 2>/dev/null) || continue
  n=$(git -C "$tree" diff --name-only "$p" "$c" | wc -l)
  [ "$n" -le 60 ] || continue
  git -C "$tree" diff --name-only "$p" "$c" | grep -qE '\.go$' && git -C "$tree" diff --name-only "$p" "$c" | grep -vE '_test\.go$' | grep -qE '\.go$' || continue
  if [ "$skipped" -lt "${OFFSET:-0}" ]; then skipped=$((skipped + 1)); continue; fi
  pairs+=("$c:$p")
  [ ${#pairs[@]} -ge "$ncommits" ] && break
done < <(git -C "$tree" log --first-parent --no-merges --format=%H -n 200)
[ ${#pairs[@]} -gt 0 ] || { echo "no commits" >&2; exit 1; }
log "commits: ${#pairs[@]}"

co() { git -C "$tree" checkout -q -f "$1" && git -C "$tree" clean -fdxq; }
for pr in "${pairs[@]}"; do co "${pr#*:}"; (cd "$tree" && go mod download >/dev/null 2>&1); co "${pr%%:*}"; (cd "$tree" && go mod download >/dev/null 2>&1); done
export GOPROXY=off

scope=()
probe() { local p=$work/probe.peak e=$work/probe.ev; rm -f "$p" "$e"; "$@" "$here/../vxtest-bench/cgrun.sh" "$p" "$e" -- true >/dev/null 2>&1 && [ -s "$p" ]; }
if [ "$(stat -fc %T /sys/fs/cgroup 2>/dev/null)" = cgroup2fs ] && command -v systemd-run >/dev/null; then
  sys=(sudo -n systemd-run --scope --quiet --collect --uid="$(id -u)" --gid="$(id -g)" -p MemoryAccounting=yes --)
  probe "${sys[@]}" && scope=("${sys[@]}")
fi

armenv() { case $1 in dynsrc) echo VXTEST_REACH_SOURCE=1 VXTEST_TIER=off;; dynexp) echo VXTEST_TIER=off;; *) echo VXTEST_ARM=$1;; esac; }

run() { # commit round arm tag cmd...
  local c=$1 rnd=$2 v=$3 tag=$4; shift 4
  local base=$out/raw/${c:0:8}-r$rnd-$v tf=$work/time.out peak=$work/m.peak ev=$work/m.ev
  rm -f "$tf" "$peak" "$ev"
  sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1
  (cd "$tree" && "${scope[@]}" "$here/../vxtest-bench/cgrun.sh" "$peak" "$ev" -- env $(armenv "$v") "PATH=$PATH" "HOME=$HOME" "GOCACHE=$work/gc-$v" "VXTEST_CACHE=$work/vc-$v" "GOMODCACHE=$GOMODCACHE" GOPROXY=off GOTOOLCHAIN=local GOFLAGS= CGO_ENABLED=1 /usr/bin/time -f '%e %U %S %M' -o "$tf" timeout --signal=KILL 30m "$@" >"$base.$tag.out" 2>"$base.$tag.err")
  local rc=$?
  local wall user sys rss
  read -r wall user sys rss < <(tail -n1 "$tf" 2>/dev/null) || true
  local cg=0; [ -s "$peak" ] && cg=$(( $(cat "$peak") / 1024 ))
  if [ "$tag" = t ]; then
    local ran failed
    ran=$(jq -r 'select(.Action=="run" and .Test != null and (.Test|contains("/")|not)) | .Package + " " + .Test' "$base.$tag.out" 2>/dev/null | sort -u | wc -l)
    jq -r 'select(.Action=="fail" and .Test != null and (.Test|contains("/")|not)) | .Package + " " + .Test' "$base.$tag.out" 2>/dev/null | LC_ALL=C sort -u >"$base.failed"
    failed=$(wc -l <"$base.failed")
    jq -nc --arg c "${c:0:8}" --arg v "$v" --argjson rnd "$rnd" --argjson rc "$rc" --argjson wall "${wall:-0}" \
      --argjson cpu "$(echo "${user:-0} ${sys:-0}" | awk '{print $1+$2}')" --argjson rss "${rss:-0}" --argjson cg "$cg" --argjson ran "${ran:-0}" --argjson failed "${failed:-0}" \
      '{commit:$c,round:$rnd,arm:$v,rc:$rc,wall:$wall,cpu:$cpu,rss_kb:$rss,cg_peak_kb:$cg,ran:$ran,failed:$failed}' >>"$cells"
    log "${c:0:8} r$rnd $v wall=${wall:-?} cpu=$(echo "${user:-0} ${sys:-0}" | awk '{print $1+$2}') ran=$ran failed=$failed"
  fi
  if [ "$tag" = l ]; then
    jq -nc --arg c "${c:0:8}" --arg v "$v" --argjson rnd "$rnd" --argjson wall "${wall:-0}" --argjson cpu "$(echo "${user:-0} ${sys:-0}" | awk '{print $1+$2}')" \
      '{commit:$c,round:$rnd,arm:$v,learn_wall:$wall,learn_cpu:$cpu}' >>"$out/learn.jsonl"
    log "${c:0:8} r$rnd $v learn wall=${wall:-?} cpu=$(echo "${user:-0} ${sys:-0}" | awk '{print $1+$2}')"
  fi
  gzip -f "$base.$tag.out" 2>/dev/null
}

for pr in "${pairs[@]}"; do
  c=${pr%%:*}; p=${pr#*:}
  for ((rnd = 1; rnd <= rounds; rnd++)); do
    k=$(( (rnd - 1) % ${#names[@]} ))
    order=("${names[@]:k}" "${names[@]:0:k}")
    for v in "${order[@]}"; do
      rm -rf "$work/gc-$v" "$work/vc-$v"; mkdir -p "$work/gc-$v" "$work/vc-$v"
      co "$p"
      if [ "$v" = go ]; then run "$c" "$rnd" "$v" p go test -short -json ./...
      else run "$c" "$rnd" "$v" p "${bin[$v]}" --all -- -short -json; fi
      case $v in dyn*) co "$p"; run "$c" "$rnd" "$v" l "${bin[$v]}" -learn -- -short ;; esac
      co "$c"
      if [ "$v" = go ]; then run "$c" "$rnd" "$v" t go test -count=1 -short -json ./...
      else
        case $v in dyn*) gran=(-granularity test) ;; *) gran=() ;; esac
        run "$c" "$rnd" "$v" t "${bin[$v]}" --since "$p" -no-cache -trace "$out/raw/${c:0:8}-r$rnd-$v.trace.json" "${gran[@]}" -- -short -json
        (cd "$tree" && env $(armenv "$v") GOCACHE="$work/gc-$v" VXTEST_CACHE="$work/vc-$v" GOMODCACHE="$GOMODCACHE" GOPROXY=off "${bin[$v]}" --since "$p" "${gran[@]}" -dry-run -- -short >"$out/raw/${c:0:8}-r$rnd-$v.plan.txt" 2>&1)
      fi
    done
  done
done
python3 -I "$here/summary.py" "$cells" >"$out/summary.md"; rc=$?
echo "head $head" >>"$out/summary.md"
cat "$out/summary.md"
exit $rc

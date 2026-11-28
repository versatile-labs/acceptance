#!/usr/bin/env bash
# usage: sweep-one.sh <owner/repo> <out-dir>
# env: REPOS_TSV, WORK (scratch dir), RUNS (default 5), UNIT_TIMEOUT (seconds per tool run, 2700), DEADLINE_S (seconds budget for the whole unit, 19000)
# Measures vxc lint against golangci-lint, and vxc fmt against golangci-lint fmt, on one fork of repos.tsv: cold, warm, hot.
# Needs on PATH: go, gcc, git, jq, golangci-lint 2.15.0, vxc (+ vxc-typed beside it), GNU time at /usr/bin/time.
# Writes <out-dir>/record.json, samples.tsv, and trimmed outputs. Never runs repo code (no generate/test/make).
set -uo pipefail
export GOFLAGS=${GOFLAGS:--buildvcs=false} GOTELEMETRY=off CGO_ENABLED=${CGO_ENABLED:-1} GIT_TERMINAL_PROMPT=0
repo=${1:?owner/repo}; OUT=$(mkdir -p "${2:?out dir}" && cd "$2" && pwd)
TSV=${REPOS_TSV:?REPOS_TSV}; WORK=${WORK:-${TMPDIR:-/tmp}/sweep}; N=${RUNS:-5}; TO=${UNIT_TIMEOUT:-2700}
T0=$(date +%s); DEADLINE=$((T0 + ${DEADLINE_S:-19000}))
u=${repo//\//__}; W=$WORK/repo; C=$WORK/cache; X=$OUT/raw
rm -rf "$WORK"; mkdir -p "$W" "$C" "$X"; : >"$OUT/samples.tsv"
SKIPPED=(); NOTES=()

row=$(awk -F'\t' -v r="$repo" '$1==r{print; exit}' "$TSV"); [[ -n $row ]] || { echo "$repo not in $TSV" >&2; exit 2; }
want=$(cut -f2 <<<"$row"); cfgs=$(cut -f3 <<<"$row"); lintlist=$(cut -f5 <<<"$row")
cfg=${cfgs%%,*}; cfg=${cfg#*:}; [[ $cfgs == - ]] && cfg=-

fail() { # reason
  jq -nc --arg repo "$repo" --arg unit "$u" --arg r "$1" '{repo:$repo,unit:$unit,status:"ERROR",reason:$r}' >"$OUT/record.json"; echo "$u: ERROR $1"; exit 0; }

name=${repo#*/}; owner=${repo%%/*}; [[ $repo == v2fly/v2ray-core ]] && name=v2ray-core-1
src=""
for s in "versatile-labs/$name" "versatile-labs/$owner-$name" "versatile-labs/$owner--$name" "versatile-labs/${owner}__$name"; do
  rm -rf "$W"; git clone -q --single-branch --no-tags --depth 1 "https://github.com/$s.git" "$W" 2>"$X/clone.err" && { src=$s; break; }
done
[[ -n $src ]] || fail "clone failed: $(head -c 200 "$X/clone.err" | tr '"\n' "' ")"
pinned=false
if [[ $(git -C "$W" rev-parse HEAD) == "$want"* ]]; then pinned=true
else
  git -C "$W" fetch -q --no-tags --depth 400 origin 2>>"$X/clone.err" || git -C "$W" fetch -q --no-tags --unshallow origin 2>>"$X/clone.err"
  if full=$(git -C "$W" rev-parse --verify -q "$want^{commit}") && git -C "$W" checkout -q --detach "$full"; then pinned=true; else NOTES+=("recorded commit $want not reachable, measured the fork head"); fi
fi
sha=$(git -C "$W" rev-parse HEAD)

if [[ $cfg == - ]]; then
  md=$W; [[ -f $W/go.mod ]] || md=$(dirname "$(find "$W" -maxdepth 4 -name go.mod -not -path '*/vendor/*' -not -path '*/testdata/*' | head -1)")
  cfgabs=$md/.golangci.sweep.yml
  ls=$(tr ',' '\n' <<<"$lintlist" | sed 's/^ *//;s/ *$//' | grep -vE '^(gofmt|gofumpt|goimports|gci|golines|swaggo)$' | sed 's/.*/"&"/' | paste -sd, -)
  fs=$(tr ',' '\n' <<<"$lintlist" | sed 's/^ *//;s/ *$//' | grep -E '^(gofmt|gofumpt|goimports|gci|golines|swaggo)$' | sed 's/.*/"&"/' | paste -sd, -)
  { echo 'version: "2"'; echo 'linters:'; echo '  default: none'; echo "  enable: [${ls}]"; [[ -n $fs ]] && { echo 'formatters:'; echo "  enable: [${fs}]"; }; } >"$cfgabs"
else
  cfgabs=$W/$cfg; md=$(dirname "$cfgabs")
  [[ -f $cfgabs ]] || fail "config $cfg not found at $sha"
  while [[ ! -f $md/go.mod && $md != "$W" ]]; do md=$(dirname "$md"); done
  [[ -f $md/go.mod ]] || md=$W
  if ! grep -qE '^version:[[:space:]]*["'"'"']?2' "$cfgabs"; then
    cp "$cfgabs" "$(dirname "$cfgabs")/.golangci.sweep-v2.yml"; cfgabs=$(dirname "$cfgabs")/.golangci.sweep-v2.yml
    golangci-lint migrate -c "$cfgabs" --skip-validation >"$X/migrate.out" 2>&1 || fail "v1 config migrate failed: $(tail -1 "$X/migrate.out" | cut -c1-160)"
  fi
fi
gofiles=$(git -C "$W" ls-files '*.go' | wc -l)
modfiles=$(cd "$md" && find . -name '*.go' -not -path './vendor/*' | wc -l)
(cd "$md" && go mod download >"$X/modhttp.out" 2>&1) || NOTES+=("go mod download failed: $(tail -1 "$X/modhttp.out" | cut -c1-120)")
git -C "$W" status --porcelain >/dev/null

tm() { # name timeout cmd...  -> $X/name.{time,out,err,rc}
  local name=$1 to=$2; shift 2
  /usr/bin/time -f '%e %U %S %M' -o "$X/$name.time" timeout -k 30 "$to" "$@" </dev/null >"$X/$name.out" 2>"$X/$name.err"
  echo $? >"$X/$name.rc"; }
norm() { # file moddir  -> sorted unique findings, one line each
  sed -E 's/\x1b\[[0-9;]*m//g' "$1" | grep -E '^[^[:space:]:]+\.go:[0-9]+(:[0-9]+)?: ' | sed -E 's#^(\./|'"$2"'/)##' | LC_ALL=C sort -u; }
left() { echo $((DEADLINE - $(date +%s))); }

lintenv() { # tool
  if [[ $1 == gl ]]; then export GOCACHE=$C/go-gl GOLANGCI_LINT_CACHE=$C/gl; else export GOCACHE=$C/go-vx GOLANGCI_LINT_CACHE=$C/glvx; fi; }
GLRUN=(golangci-lint run -c "$cfgabs" --show-stats=false --output.text.print-issued-lines=false --output.text.colors=false --max-issues-per-linter=0 --max-same-issues=0 ./...)
VXCAPS=(); vxc lint -h 2>&1 | grep -q -- '-max-same-issues' && VXCAPS=(-max-same-issues=0 -max-issues-per-linter=0)
VXRUN=(vxc lint "${VXCAPS[@]}" -config "$cfgabs" -cache-dir "$C/vx" ./...)
prep() { # kind(lint|fmt) tool phase
  local k=$1 t=$2 p=$3
  if [[ $k == lint ]]; then lintenv "$t"; else
    if [[ $t == gl ]]; then export GOCACHE=$C/go-gl GOLANGCI_LINT_CACHE=$C/gl; else export GOCACHE=$C/go-vx GOLANGCI_LINT_CACHE=$C/glvx; fi; fi
  case $p in
    cold) if [[ $t == gl ]]; then rm -rf "$C/go-gl" "$C/gl"; mkdir -p "$C/go-gl" "$C/gl"; else rm -rf "$C/go-vx" "$C/glvx" "$C/vx" "$C/vxfmt"; mkdir -p "$C/go-vx" "$C/glvx"; fi ;;
    warm) if [[ $t == gl ]]; then (cd "$md" && golangci-lint cache clean) >/dev/null 2>&1; else (cd "$md" && golangci-lint cache clean && vxc lint cache clean -results -cache-dir "$C/vx") >/dev/null 2>&1; fi ;;
    hot) ;;
  esac; }
sample() { # kind phase tool idx name
  local k=$1 p=$2 t=$3 i=$4 n=$5 w us sy rss rc h load
  read -r w us sy rss < <(tail -1 "$X/$n.time" 2>/dev/null || echo "0 0 0 0"); rc=$(cat "$X/$n.rc")
  if [[ $k == lint ]]; then h=$(norm "$X/$n.out" "$md" | sha256sum | cut -c1-16); else h=$(sha256sum <"$X/$n.out" | cut -c1-16); fi
  load=$(cut -d' ' -f1 /proc/loadavg)
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$k" "$p" "$t" "$i" "$rc" "$w" "$us" "$sy" "$rss" "$h:$load" >>"$OUT/samples.tsv"; }

cell() { # kind phase  (interleaved pairs; both tool orders alternate)
  local k=$1 p=$2 n=$N i=1 order t first_pair=0
  while (( i <= n )); do
    if (( $(left) < 120 )); then SKIPPED+=("$k-$p from run $i: unit deadline"); return 1; fi
    order=(gl vx); (( i % 2 == 0 )) && order=(vx gl)
    first_pair=0
    for t in "${order[@]}"; do
      prep "$k" "$t" "$p"
      local cmd; local lim=$(( $(left) < TO ? $(left) : TO ))
      if [[ $k == lint ]]; then [[ $t == gl ]] && cmd=("${GLRUN[@]}") || cmd=("${VXRUN[@]}")
      else [[ $t == gl ]] && cmd=(golangci-lint fmt -c "$cfgabs" -d ./...) || cmd=(vxc fmt -config "$X/fmtcfg/.vxfmt.yml" -cache-dir "$C/vxfmt" -d .); fi
      (cd "$md" && tm "$k-$p-$t-$i" "$lim" "${cmd[@]}")
      sample "$k" "$p" "$t" "$i" "$k-$p-$t-$i"
      first_pair=$(( first_pair + $(tail -1 "$X/$k-$p-$t-$i.time" 2>/dev/null | awk '{printf "%d", $1}') ))
      if (( i == 1 )); then mv "$X/$k-$p-$t-$i.out" "$X/$k-$p-$t.out"; mv "$X/$k-$p-$t-$i.err" "$X/$k-$p-$t.err"; tail -n 40 "$X/$k-$p-$t.err" >"$X/$k-$p-$t.err.tail"; rm -f "$X/$k-$p-$t.err"
      else rm -f "$X/$k-$p-$t-$i".out "$X/$k-$p-$t-$i".err; fi
    done
    if (( i == 1 )); then
      if (( first_pair > 900 )); then n=1; elif (( first_pair > 240 && n > 3 )); then n=3; fi
      (( n < N )) && NOTES+=("$k-$p: $n runs per side (first pair took ${first_pair}s)")
    fi
    i=$((i+1))
  done; return 0; }
rcok() { [[ $(cat "$1" 2>/dev/null) == [01] ]]; }

echo "[$(date +%T)] $u: $gofiles go files, cfg ${cfgabs#"$W"/}, dir ${md#"$W"}, pinned=$pinned"
lint_equal=null lint_equal_nn=null lint_status=skipped glfind=0 vxfind=0 deleg="" mode=native notcov=""
cd "$md" || fail "no module dir"
if cell lint cold; then
  norm "$X/lint-cold-gl.out" "$md" >"$X/gl.norm"; norm "$X/lint-cold-vx.out" "$md" >"$X/vx.norm"
  sed -E 's/ \([a-z0-9_-]+\)$//' "$X/gl.norm" | LC_ALL=C sort -u >"$X/gl.nn"; sed -E 's/ \([a-z0-9_-]+\)$//' "$X/vx.norm" | LC_ALL=C sort -u >"$X/vx.nn"
  diff "$X/gl.norm" "$X/vx.norm" >"$X/lint.diff"; diff "$X/gl.nn" "$X/vx.nn" >"$X/lint.diff.nn"
  glfind=$(wc -l <"$X/gl.norm"); vxfind=$(wc -l <"$X/vx.norm")
  if rcok "$X/lint-cold-gl-1.rc" && rcok "$X/lint-cold-vx-1.rc"; then
    lint_status=ok
    [[ ! -s $X/lint.diff && $(cat "$X/lint-cold-gl-1.rc") == "$(cat "$X/lint-cold-vx-1.rc")" ]] && lint_equal=true || lint_equal=false
    [[ ! -s $X/lint.diff.nn ]] && lint_equal_nn=true || lint_equal_nn=false
  else lint_status=error; fi
  deleg=$(grep -ho 'delegated to golangci-lint: .*' "$X/lint-cold-vx.err.tail" 2>/dev/null | head -1 | sed 's/^delegated to golangci-lint: //')
  [[ -n $deleg ]] && mode=delegated
  head -c 20000 "$X/lint.diff" >"$X/lint.diff.trim"; rm -f "$X/lint.diff"
  if [[ $lint_status == ok ]]; then cell lint warm; cell lint hot; else SKIPPED+=("lint-warm, lint-hot: a tool failed in the cold run"); fi
fi
rm -f "$X"/lint-*.out

fmt_equal=null fmt_status=skipped fmt_files=0
if grep -qE '(^|, )(gofmt|gofumpt|goimports|gci|golines)(,|$)' <<<"$lintlist" || grep -qE 'formatters: .*(gofmt|goimports|gofumpt)' <<<"$lintlist"; then
  mkdir -p "$X/fmtcfg"; cp "$cfgabs" "$X/fmtcfg/.golangci.yml"
  if vxc fmt migrate -write -force "$X/fmtcfg" >"$X/fmtmigrate.out" 2>&1; then
    export GOCACHE=$C/go-gl GOLANGCI_LINT_CACHE=$C/gl
    (cd "$md" && tm fmtw-gl "$TO" golangci-lint fmt -c "$cfgabs" ./...); git -C "$W" diff --no-ext-diff --no-color >"$X/fgl.patch"; git -C "$W" checkout -q -- .
    (cd "$md" && tm fmtw-vx "$TO" vxc fmt -config "$X/fmtcfg/.vxfmt.yml" -cache-dir "$C/vxfmt" -w .); git -C "$W" diff --no-ext-diff --no-color >"$X/fvx.patch"; git -C "$W" checkout -q -- .
    fmt_files=$(grep -c '^diff --git' "$X/fgl.patch" || true)
    if rcok "$X/fmtw-gl.rc" && rcok "$X/fmtw-vx.rc"; then
      fmt_status=ok; cmp -s "$X/fgl.patch" "$X/fvx.patch" && fmt_equal=true || fmt_equal=false
      diff "$X/fgl.patch" "$X/fvx.patch" | head -n 3000 >"$X/fmt.diff"
      if cell fmt cold; then cell fmt hot; fi
    else fmt_status=error; NOTES+=("fmt: golangci rc=$(cat "$X/fmtw-gl.rc") vxfmt rc=$(cat "$X/fmtw-vx.rc")"); fi
  else fmt_status=error; NOTES+=("vxfmt migrate failed: $(tail -1 "$X/fmtmigrate.out" | cut -c1-160)"); fi
else fmt_status=none; fi
rm -f "$X"/fgl.patch "$X"/fvx.patch "$X"/*.norm "$X"/*.nn "$X"/fmt-*.out "$X"/fmtw-*.out "$X"/fmtw-*.err
cd /

cpu_model=$(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2- | sed 's/^ *//')
jq -Rsc --arg repo "$repo" --arg unit "$u" --arg src "$src" --arg sha "$sha" --argjson pinned "$pinned" --arg cfg "$cfg" --arg moddir "${md#"$W"}" \
  --argjson gofiles "$gofiles" --argjson modfiles "$modfiles" --arg mode "$mode" --arg deleg "$deleg" \
  --arg lint_status "$lint_status" --argjson lint_equal "$lint_equal" --argjson lint_equal_nn "$lint_equal_nn" --argjson glfind "$glfind" --argjson vxfind "$vxfind" \
  --arg fmt_status "$fmt_status" --argjson fmt_equal "$fmt_equal" --argjson fmt_files "$fmt_files" \
  --arg nproc "$(nproc)" --arg cpu "$cpu_model" --arg mem "$(awk '/MemTotal/{print $2}' /proc/meminfo)" --arg image "${ImageOS:-}/${ImageVersion:-}" \
  --arg load "$(cut -d' ' -f1-3 /proc/loadavg)" --arg elapsed "$(( $(date +%s) - T0 ))" --arg skipped "$(printf '%s\n' "${SKIPPED[@]:-}")" --arg notes "$(printf '%s\n' "${NOTES[@]:-}")" '
  (split("\n") | map(select(length>0) | split("\t") | {k:.[0],p:.[1],t:.[2],i:(.[3]|tonumber),rc:(.[4]|tonumber),wall:(.[5]|tonumber),cpu:((.[6]|tonumber)+(.[7]|tonumber)),rss_kb:(.[8]|tonumber),hash:(.[9]|split(":")[0]),load:(.[9]|split(":")[1]|tonumber)})) as $s
  | def cells($k): [$s[]|select(.k==$k)] | group_by(.p) | map({key:.[0].p, value:(group_by(.t)|map({key:.[0].t,value:map({i,rc,wall,cpu,rss_kb,hash,load})})|from_entries)})|from_entries;
  {repo:$repo,unit:$unit,source:$src,sha:$sha,pinned:$pinned,config:$cfg,moddir:$moddir,go_files:$gofiles,module_go_files:$modfiles,
   status:(if $lint_status=="error" or $fmt_status=="error" then "ERROR" elif $lint_equal==false or $fmt_equal==false then "DIFF" else "OK" end),
   mode:$mode,delegated:$deleg,
   lint:{status:$lint_status,equal:$lint_equal,equal_ignoring_linter_names:$lint_equal_nn,golangci_findings:$glfind,vxc_findings:$vxfind,cells:cells("lint")},
   fmt:{status:$fmt_status,equal:$fmt_equal,changed_files:$fmt_files,cells:cells("fmt")},
   runner:{nproc:($nproc|tonumber),cpu:$cpu,mem_kb:($mem|tonumber),image:$image,load_end:$load},
   elapsed_s:($elapsed|tonumber),skipped:($skipped|split("\n")|map(select(length>0))),notes:($notes|split("\n")|map(select(length>0)))}' "$OUT/samples.tsv" >"$OUT/record.json" || fail "record assembly failed"
echo "[$(date +%T)] $u: $(jq -r '[.status,.mode,"lint="+.lint.status,"equal="+(.lint.equal|tostring),"fmt="+.fmt.status,"equal="+(.fmt.equal|tostring)]|join(" ")' "$OUT/record.json") in $(( $(date +%s) - T0 ))s"
rm -rf "$WORK"

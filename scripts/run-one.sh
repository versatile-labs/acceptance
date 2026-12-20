#!/usr/bin/env bash
# usage: run-one.sh <checkout-dir> <out-dir>
# env: REPO=owner/name  CFG=<golangci config path relative to checkout, or - for none>  LINTLIST="gofmt, govet, ..." (used when CFG=-)
#      UNIT=<name, default REPO with / as __>  CACHE=<scratch dir for linter caches>  UNIT_TIMEOUT=<seconds per tool run, 2700>
# Needs on PATH: go, gcc, git, jq, golangci-lint 2.16.0, vxc (+ vxc-typed beside it), GNU time at /usr/bin/time.
# Writes <out-dir>/result.json, lint.diff (normalized golangci vs vxc), fmt patches, raw outputs. Never runs repo code (no generate/test/make).
# The checkout is modified (config copies, formatter writes are reverted with git checkout); give it a throwaway clone.
set -uo pipefail
export GOFLAGS=${GOFLAGS:--buildvcs=false} GOTELEMETRY=off CGO_ENABLED=${CGO_ENABLED:-1} GIT_TERMINAL_PROMPT=0
TO=${UNIT_TIMEOUT:-2700}
W=$(cd "${1:?checkout dir}" && pwd); R=$(mkdir -p "${2:?out dir}" && cd "$2" && pwd)
repo=${REPO:?REPO}; cfg=${CFG:--}; u=${UNIT:-${repo//\//__}}; CACHE=${CACHE:-${TMPDIR:-/tmp}/vxcacc-cache}; mkdir -p "$CACHE"
tm() { local R=$1 name=$2; shift 2
  /usr/bin/time -f '%e %U %S %M' -o "$R/$name.time" timeout -k 30 "$TO" "$@" </dev/null >"$R/$name.out" 2>"$R/$name.err"
  echo $? >"$R/$name.rc"; }

norm() { # normalized findings: relative path:line:col: message (linter), sorted unique; $3=nonames drops the linter name
  local x='s#^(\./|'"$2"'/)##'; [[ ${3:-} == nonames ]] && x="$x; s/ \([a-z0-9_-]+\)\$//"
  sed -E 's/\x1b\[[0-9;]*m//g' "$1" | grep -E '^[^[:space:]:]+\.go:[0-9]+(:[0-9]+)?: ' | sed -E "$x" | LC_ALL=C sort -u; }

reason() { # $1 = stderr/stdout file prefix
  local f
  if grep -qhE 'fatal error: [^ ]+\.h: No such file' "$1".err "$1".out 2>/dev/null; then
    echo "cgo: $(grep -hoE 'fatal error: [^ ]+\.h: No such file' "$1".err "$1".out | head -1)"; return; fi
  if grep -qhE 'requires go >= |toolchain' "$1".err "$1".out 2>/dev/null; then
    echo "go version: $(grep -hE 'requires go >= |toolchain' "$1".err "$1".out | head -1 | cut -c1-160)"; return; fi
  grep -hvE '^\s*$' "$1".err "$1".out 2>/dev/null | grep -iE 'error|fatal|panic|cannot|unknown|failed|killed' | head -1 | cut -c1-200
}

# golangci-lint ranges over a map to build its revive rules, so when two revive rules report one line the survivor of
# uniq-by-line changes between runs (vxc#1104). A line both tools report as revive compares as the line, not the rule.
revive_line() { # $1 $2 = gl.norm vx.norm, rewritten in place
  local k; k=$(mktemp)
  for f in "$1" "$2"; do grep -E '\(revive\)$' "$f" | sed -E 's/^([^:]+:[0-9]+):.*/\1/' | LC_ALL=C sort -u; done | LC_ALL=C sort | uniq -d >"$k"
  for f in "$1" "$2"; do
    awk -F: 'NR==FNR{k[$0]=1;next} /\(revive\)$/ && ($1":"$2) in k {print $1":"$2": revive (rule order within a line is random in golangci-lint)";next} {print}' "$k" "$f" | LC_ALL=C sort -u >"$f.n"; mv "$f.n" "$f"
  done; rm -f "$k"; }

compare_lint() { # R moddir
  local R=$1 md=$2
  norm "$R/gl.out" "$md" >"$R/gl.norm"; norm "$R/vx.out" "$md" >"$R/vx.norm"
  revive_line "$R/gl.norm" "$R/vx.norm"
  diff "$R/gl.norm" "$R/vx.norm" >"$R/lint.diff"
  norm "$R/gl.out" "$md" nonames >"$R/gl.nn"; norm "$R/vx.out" "$md" nonames >"$R/vx.nn"
  diff "$R/gl.nn" "$R/vx.nn" >"$R/lint.diff.nonames"; true
}

cfgerr() { sed -E 's/^(The command is terminated due to an error|Error): //' "$1" 2>/dev/null | grep -m1 -E "^(unknown|invalid|failed)" ; }

# golangci-lint drops every finding of the run when a package fails to type-check, then reports one failing package (a race). Same exit code, at least one vxc finding, only typecheck findings, and each vxc finding in a package golangci-lint also names (a file directory of its findings or of its "could not import" chain) or importing a package golangci-lint names in that chain; anything else is a DIFF.
typecheck_agree() { local R=$1 g v f d ok
  g=$(cat "$R/gl.rc"); v=$(cat "$R/vx.rc")
  [[ $g == "$v" ]] || return 1
  local tc='\(typecheck\)$|: : # '
  if [[ $g == 7 ]]; then
    grep -q 'typechecking error' "$R/gl.err" "$R/gl.out" 2>/dev/null && grep -q 'typechecking error' "$R/vx.err" "$R/vx.out" 2>/dev/null && [[ ! -s $R/vx.norm ]] && echo "typecheck: both tools log a typechecking error and exit 7" >"$R/verdict.note" && return 0
    return 1
  fi
  [[ $g == 1 && -s $R/gl.norm && -s $R/vx.norm ]] || return 1
  grep -qvE "$tc" "$R/gl.norm" && return 1
  grep -qvE "$tc" "$R/vx.norm" && return 1
  local dirs; dirs=$( { cut -d: -f1 "$R/gl.norm"; sed -E 's/\x1b\[[0-9;]*m//g' "$R/gl.out" | grep -oE '[^[:space:](]+\.go:[0-9]+' | cut -d: -f1; } | sed -E 's#^\./##' | xargs -r -n1 dirname | sort -u)
  local imps; imps=$(sed -E 's/\x1b\[[0-9;]*m//g' "$R/gl.out" | grep -oE 'could not import [^ ]+' | cut -d' ' -f4 | sort -u)
  while IFS= read -r f; do
    f=${f%%:*}; d=$(dirname "$f"); ok=
    grep -qxF -- "$d" <<<"$dirs" && ok=1
    [[ -z $ok && -n $imps ]] && grep -qE "could not import ($(paste -sd'|' <<<"$imps" | sed 's/\./\\./g'))" "$R/vx.norm" && ok=1
    [[ -n $ok ]] || return 1
  done < <(grep -E '^[^[:space:]:]+\.go:' "$R/vx.norm")
  echo "typecheck: golangci-lint reports one failing package per run (a race); every vxc finding is a typecheck finding in a package golangci-lint also names, and vxc reports nothing else" >"$R/verdict.note"; return 0
}

verdict_lint() { local R=$1 g v e
  g=$(cat "$R/gl.rc"); v=$(cat "$R/vx.rc")
  rm -f "$R/verdict.note"
  if [[ -s $R/lint.diff || $g == 7 ]] && typecheck_agree "$R"; then echo SAME; return; fi
  if [[ $g == "$v" && $g != 0 && $g != 1 ]]; then
    e=$(cfgerr "$R/gl.err"); [[ -n $e && $e == "$(cfgerr "$R/vx.err")" ]] && { echo SAME; return; }
  fi
  if [[ $g != 0 && $g != 1 ]] || [[ $v != 0 && $v != 1 ]]; then echo ERROR; return; fi
  if [[ -s $R/lint.diff ]] || [[ $g != "$v" ]]; then echo DIFF; else echo SAME; fi; }

emit() { # R repo unit sha cfg moddir lintverdict fmtverdict reason
  local R=$1 verdict=ERROR
  local lv=$7 fv=$8
  if [[ $lv == LIMIT ]]; then verdict=LIMIT
  elif [[ $lv == ERROR || $fv == ERROR ]]; then verdict=ERROR
  elif [[ $lv == DIFF || $fv == DIFF ]]; then verdict=DIFF
  else verdict=SAME; fi
  [[ $lv == N/A && $fv == N/A ]] && verdict=ERROR
  t() { tail -1 "$R/$1.time" 2>/dev/null | awk '{printf "%s %s %s", $1, $2+$3, $4}'  || echo "0 0 0"; }
  read -r gw gc gm < <(t gl); read -r vw vc vm < <(t vx); read -r fgw fgc fgm < <(t fgl); read -r fvw fvc fvm < <(t fvx)
  local deleg notcov dn=0 dl
  deleg=$(grep -ho 'delegated to golangci-lint: .*' "$R/vx.err" 2>/dev/null | head -1 | sed 's/^delegated to golangci-lint: //')
  notcov=$(grep -ho 'not covered in full: .*' "$R/vx.err" 2>/dev/null | head -1 | sed 's/^not covered in full: //; s/ (vxlint migrate.*//')
  if [[ -n $deleg ]]; then dl=$(tr -d ' ' <<<"$deleg" | tr ',' '|'); dn=$(grep -cE " \\(($dl)\\)\$" "$R/vx.norm" 2>/dev/null || true); fi
  local nfiles; nfiles=$(grep -sc '^diff --git' "$R/fgl.patch" || true)
  jq -nc --arg repo "$2" --arg unit "$3" --arg sha "$4" --arg cfg "$5" --arg moddir "$6" --arg lint "$lv" --arg fmt "$fv" \
    --arg verdict "$verdict" --arg reason "${9:-}" --arg deleg "$deleg" --arg notcov "$notcov" --argjson delegfinds "${dn:-0}" \
    --argjson attrib "$([[ -s $R/lint.diff && ! -s $R/lint.diff.nonames ]] && echo true || echo false)" \
    --argjson glrc "$(cat "$R/gl.rc" 2>/dev/null || echo null)" --argjson vxrc "$(cat "$R/vx.rc" 2>/dev/null || echo null)" \
    --argjson fglrc "$(cat "$R/fgl.rc" 2>/dev/null || echo null)" --argjson fvxrc "$(cat "$R/fvx.rc" 2>/dev/null || echo null)" \
    --argjson glfind "$(cat "$R/gl.norm" 2>/dev/null | wc -l)" --argjson vxfind "$(cat "$R/vx.norm" 2>/dev/null | wc -l)" \
    --argjson diffb "$(cat "$R/lint.diff" 2>/dev/null | wc -c)" --argjson fmtfiles "${nfiles:-0}" \
    --argjson fmtdiffb "$(cat "$R/fmt.diffbytes" 2>/dev/null || echo 0)" \
    --arg glw "$gw" --arg glc "$gc" --arg glm "$gm" --arg vxw "$vw" --arg vxc "$vc" --arg vxm "$vm" \
    --arg fglw "$fgw" --arg fglc "$fgc" --arg fglm "$fgm" --arg fvxw "$fvw" --arg fvxc "$fvc" --arg fvxm "$fvm" \
    '{repo:$repo,unit:$unit,sha:$sha,config:$cfg,moddir:$moddir,verdict:$verdict,lint:$lint,fmt:$fmt,reason:$reason,mode:(if $deleg=="" then "native" else "delegated" end),delegated:$deleg,not_covered:$notcov,vxc_findings_delegated:$delegfinds,attribution_only:$attrib,
      golangci:{rc:$glrc,findings:$glfind,wall:($glw|tonumber),cpu:($glc|tonumber),rss_kb:($glm|tonumber)},
      vxc:{rc:$vxrc,findings:$vxfind,wall:($vxw|tonumber),cpu:($vxc|tonumber),rss_kb:($vxm|tonumber)},lint_diff_bytes:$diffb,
      fmt_golangci:{rc:$fglrc,files:$fmtfiles,wall:($fglw|tonumber),cpu:($fglc|tonumber),rss_kb:($fglm|tonumber)},
      fmt_vxfmt:{rc:$fvxrc,wall:($fvxw|tonumber),cpu:($fvxc|tonumber),rss_kb:($fvxm|tonumber)},fmt_diff_bytes:$fmtdiffb,
      at:(now|todate)}' >"$R/result.json.tmp" && mv "$R/result.json.tmp" "$R/result.json"
}


unit_main() {
  local sha cfgabs md lv=N/A fv=N/A why=""
  sha=$(git -C "$W" rev-parse HEAD)
  local lintlist=${LINTLIST:-}
  if [[ $cfg == - ]]; then
    md=$W; [[ -f $W/go.mod ]] || md=$(dirname "$(find "$W" -maxdepth 4 -name go.mod -not -path '*/vendor/*' -not -path '*/testdata/*' | head -1)")
    cfgabs=$md/.golangci.vxcacc.yml
    local ls fs
    ls=$(tr ',' '\n' <<<"$lintlist" | sed 's/^ *//;s/ *$//' | grep -vE '^(gofmt|gofumpt|goimports|gci|golines|swaggo)$' | sed 's/.*/"&"/' | paste -sd, -)
    fs=$(tr ',' '\n' <<<"$lintlist" | sed 's/^ *//;s/ *$//' | grep -E '^(gofmt|gofumpt|goimports|gci|golines|swaggo)$' | sed 's/.*/"&"/' | paste -sd, -)
    { echo 'version: "2"'; echo 'linters:'; echo '  default: none'; echo "  enable: [${ls}]"; [[ -n $fs ]] && { echo 'formatters:'; echo "  enable: [${fs}]"; }; } >"$cfgabs"
  else
    cfgabs=$W/$cfg; md=$(dirname "$cfgabs")
    if [[ ! -f $cfgabs ]]; then emit "$R" "$repo" "$u" "$sha" "$cfg" "" ERROR N/A "config $cfg not found at HEAD"; return; fi
    while [[ ! -f $md/go.mod && $md != "$W" ]]; do md=$(dirname "$md"); done
    [[ -f $md/go.mod ]] || md=$W
    if ! grep -qE '^version:[[:space:]]*["'"'"']?2' "$cfgabs"; then
      cp "$cfgabs" "$(dirname "$cfgabs")/.golangci.vxcacc-v2.yml"; cfgabs=$(dirname "$cfgabs")/.golangci.vxcacc-v2.yml
      if ! golangci-lint migrate -c "$cfgabs" --skip-validation >"$R/migrate.out" 2>&1; then
        emit "$R" "$repo" "$u" "$sha" "$cfg" "${md#"$W"}" ERROR N/A "v1 config migrate failed: $(tail -1 "$R/migrate.out" | cut -c1-160)"; return; fi
    fi
  fi
  echo "[$(date +%T)] $u: golangci-lint run (cfg ${cfgabs#"$W"/}, dir ${md#"$W"})"
  cd "$md" || return
  export GOLANGCI_LINT_CACHE="$CACHE/$u"
  tm "$R" gl golangci-lint run -c "$cfgabs" --show-stats=false --output.text.print-issued-lines=false --output.text.colors=false --max-issues-per-linter=0 --max-same-issues=0 ./...
  echo "[$(date +%T)] $u: vxc lint"
  local caps=(); vxc lint -h 2>&1 | grep -q -- '-max-same-issues' && caps=(-max-same-issues=0 -max-issues-per-linter=0)
  tm "$R" vx vxc lint "${caps[@]}" -config "$cfgabs" -cache-dir "$CACHE/$u-vx" ./...
  compare_lint "$R" "$md"
  lv=$(verdict_lint "$R")
  if grep -qE '^[[:space:]]+custom:[[:space:]]*$' "$cfgabs" && grep -qE 'type:[[:space:]]*(module|goplugin)' "$cfgabs"; then
    lv=LIMIT; why="known limit: the config enables a golangci-lint custom plugin, which vxc cannot load (not counted); vxc says: $(grep -hE 'custom plugin' "$R/vx.err" | head -1 | cut -c1-200)"
  elif [[ $lv == ERROR ]]; then
    why="lint: golangci rc=$(cat "$R/gl.rc") vxc rc=$(cat "$R/vx.rc"): $(if [[ $(cat "$R/gl.rc") != [01] ]]; then reason "$R/gl"; else reason "$R/vx"; fi)"
  fi
  [[ $lv == SAME && -s $R/verdict.note ]] && why=$(cat "$R/verdict.note")
  if [[ $lv != LIMIT ]] && { grep -qE '(^|, )(gofmt|gofumpt|goimports|gci|golines)(,|$)' <<<"$lintlist" || grep -qE 'formatters: .*(gofmt|goimports|gofumpt)' <<<"$lintlist"; }; then
    echo "[$(date +%T)] $u: fmt"
    tm "$R" fgl golangci-lint fmt -c "$cfgabs" ./...
    git -C "$W" diff --no-ext-diff --no-color >"$R/fgl.patch"; git -C "$W" checkout -q -- .
    # The vxfmt config sits beside the golangci-lint config: exclusions.paths is read relative to its directory
    # and the Go version for gofumpt comes from the module around it, exactly as for golangci-lint fmt.
    local mig vcfg mrc
    mig=$md/.vxcacc-mig; vcfg=$(dirname "$cfgabs")/.vxfmt.vxcacc.yml
    rm -rf "$mig"; mkdir -p "$mig"; cp "$cfgabs" "$mig/.golangci.${cfgabs##*.}"
    vxc fmt migrate -format json "$mig" >"$R/fmtmigrate.json" 2>"$R/fmtmigrate.err"; mrc=$?
    rm -rf "$mig"
    if [[ $mrc == 0 ]] && jq -er .config "$R/fmtmigrate.json" >"$vcfg" 2>>"$R/fmtmigrate.err"; then
      tm "$R" fvx vxc fmt -config "$vcfg" -cache-dir "$CACHE/$u-fmt" -w .
      git -C "$W" diff --no-ext-diff --no-color >"$R/fvx.patch"; git -C "$W" checkout -q -- .
      if [[ $(cat "$R/fgl.rc") == 0 && $(cat "$R/fvx.rc") == 0 ]]; then
        if cmp -s "$R/fgl.patch" "$R/fvx.patch"; then fv=SAME; echo 0 >"$R/fmt.diffbytes"; else fv=DIFF; diff "$R/fgl.patch" "$R/fvx.patch" | wc -c >"$R/fmt.diffbytes"; fi
      else fv=ERROR; why="$why; fmt: golangci rc=$(cat "$R/fgl.rc") vxfmt rc=$(cat "$R/fvx.rc"): $(reason "$R/fgl")"; fi
    elif [[ $mrc == 1 ]]; then
      if [[ $(cat "$R/fgl.rc") == 0 && ! -s $R/fgl.patch ]]; then echo 0 >"$R/fmt.diffbytes"; fv=N/A
      else fv=ERROR; why="$why; fmt: the config enables no formatter but golangci-lint fmt rc=$(cat "$R/fgl.rc") changed files"; fi
    else fv=ERROR; why="$why; vxfmt migrate failed (rc $mrc): $(tail -1 "$R/fmtmigrate.err" | cut -c1-160)"; fi
  fi
  cd /
  emit "$R" "$repo" "$u" "$sha" "$cfg" "${md#"$W"}" "$lv" "$fv" "${why#; }"
  rm -rf "${CACHE:?}/${u:?}" "$CACHE/$u-vx" "$CACHE/$u-fmt"
  echo "[$(date +%T)] $u: $(jq -r '[.verdict,.lint,.fmt]|join(" ")' "$R/result.json")"
}
unit_main

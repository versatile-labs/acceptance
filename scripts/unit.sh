#!/usr/bin/env bash
# usage: unit.sh <owner/repo>   env: ACC_ROOT (work dir), REPOS_TSV, UNIT_TIMEOUT (seconds per tool run), FORCE
# Runs every golangci config of one repo through run-one.sh (shared with the local harness). Unit logic copied from the harness inner.sh.
set -uo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ACC=${ACC_ROOT:?ACC_ROOT}; TSV=${REPOS_TSV:?REPOS_TSV}; RES=$ACC/results
mkdir -p "$RES" "$ACC/repos" "$ACC/glcache"
repo=${1:?usage: unit.sh <owner/repo>}

unit() {
  local repo=$1 cfg=$2 idx=${3:-} u R W sha cfgabs md lv=N/A fv=N/A why=""
  u=${repo//\//__}${idx:+~$idx}; R=$RES/$u; W=$ACC/repos/$u
  if [[ -f $R/result.json && -z ${FORCE:-} ]]; then echo "skip $u (done)"; return; fi
  rm -rf "$R" "$W"; mkdir -p "$R"
  echo "[$(date +%T)] $u: clone"
  local name=${repo#*/} owner=${repo%/}; owner=${repo%%/*} src=""
  [[ $repo == v2fly/v2ray-core ]] && name=v2ray-core-1
  for src in "versatile-labs/$name" "versatile-labs/$owner-$name" "versatile-labs/$owner--$name" "versatile-labs/${owner}__$name"; do
    rm -rf "$W"; git clone -q --depth 1 --single-branch --no-tags "https://github.com/$src.git" "$W" 2>"$R/clone.err" && break; src=""
  done
  if [[ -z $src && -n ${ALLOW_UPSTREAM:-} ]]; then rm -rf "$W"; git clone -q --depth 1 --single-branch --no-tags "https://github.com/$repo.git" "$W" 2>"$R/clone.err" && src=$repo; fi
  echo "$src" >"$R/source"
  if [[ -z $src ]]; then
    echo 3 >"$R/gl.rc"; jq -nc --arg repo "$repo" --arg unit "$u" --arg r "clone failed: $(head -c 200 "$R/clone.err" | tr '"' "'")" '{repo:$repo,unit:$unit,sha:"",config:"",verdict:"ERROR",lint:"ERROR",fmt:"N/A",reason:$r,golangci:{rc:null,findings:0,wall:0,cpu:0,rss_kb:0},vxc:{rc:null,findings:0,wall:0,cpu:0,rss_kb:0},lint_diff_bytes:0,fmt_golangci:{rc:null,files:0,wall:0,cpu:0,rss_kb:0},fmt_vxfmt:{rc:null,wall:0,cpu:0,rss_kb:0},fmt_diff_bytes:0}' >"$R/result.json"; return; fi
  local lintlist; lintlist=$(awk -F'\t' -v r="$repo" '$1==r{print $5; exit}' "$TSV")
  REPO=$repo CFG=$cfg UNIT=$u LINTLIST=$lintlist CACHE=$ACC/glcache "$HERE/run-one.sh" "$W" "$R"
  rm -rf "$W"
}


cfgs=$(awk -F'\t' -v r="$repo" '$1==r{print $3; exit}' "$TSV")
[[ -n $cfgs ]] || { echo "$repo not in $TSV" >&2; exit 2; }
if [[ $cfgs == - ]]; then unit "$repo" - ""; else
  IFS=, read -ra arr <<<"$cfgs"; n=0
  for c in "${arr[@]}"; do c=${c#*:}; [[ ${#arr[@]} -gt 1 ]] && unit "$repo" "$c" "$n" || unit "$repo" "$c" ""; n=$((n+1)); done
fi

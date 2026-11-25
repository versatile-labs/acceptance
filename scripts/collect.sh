#!/usr/bin/env bash
# usage: collect.sh <results-dir> <out-dir>   keeps what the report needs from each unit, trimmed; prints one summary line per unit
set -uo pipefail
src=$1; out=$2; mkdir -p "$out"
for R in "$src"/*/; do
  u=$(basename "$R"); o=$out/$u; mkdir -p "$o"
  cp "$R"/result.json "$R"/lint.diff "$R"/source "$o"/ 2>/dev/null
  cp "$R"/*.rc "$R"/*.time "$o"/ 2>/dev/null
  if [[ -f $R/fgl.patch && -f $R/fvx.patch ]]; then diff "$R/fgl.patch" "$R/fvx.patch" | head -n 3000 >"$o/fmt.diff"; fi
  for e in gl vx fgl fvx; do [[ -f $R/$e.err ]] && tail -n 40 "$R/$e.err" >"$o/$e.err.tail"; done
  [[ -f $R/clone.err ]] && head -c 2000 "$R/clone.err" >"$o/clone.err"
  jq -r '"\(.verdict) \(.repo) \(.unit) lint=\(.lint) fmt=\(.fmt) gl=\(.golangci.findings) vx=\(.vxc.findings) lintdiffB=\(.lint_diff_bytes) fmtdiffB=\(.fmt_diff_bytes) \(.reason // "")"' "$o/result.json"
done

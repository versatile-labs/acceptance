#!/usr/bin/env bash
# usage: aggregate.sh <artifacts-dir> <report.md> <summary.md>   report.md lists every DIFF and ERROR in full; summary.md is the size-capped copy
set -uo pipefail
in=$1; rep=$2; sum=$3
mapfile -t files < <(find "$in" -name result.json | LC_ALL=C sort)
((${#files[@]})) || { echo "no results" | tee "$rep" >"$sum"; exit 0; }
all=$(jq -s . "${files[@]}")
{
echo "# vxc acceptance report"; echo
jq -r '"SAME-native \([.[]|select(.verdict=="SAME" and .mode=="native")]|length), SAME-via-delegation \([.[]|select(.verdict=="SAME" and .mode=="delegated")]|length), SAME \([.[]|select(.verdict=="SAME")]|length), DIFF \([.[]|select(.verdict=="DIFF")]|length), ERROR \([.[]|select(.verdict=="ERROR")]|length), LIMIT (known limit, not counted) \([.[]|select(.verdict=="LIMIT")]|length), units \(length)"' <<<"$all"; echo
echo "| unit | commit | verdict | lint | fmt | golangci rc/finds | vxc rc/finds | lint diff B | fmt diff B | golangci wall s | vxc wall s | vxc mode | delegated linters (findings via them) | attribution only | reason |"
echo "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"
jq -r '.[]|"| \(.unit) | \(.sha[0:8]) | \(.verdict) | \(.lint) | \(.fmt) | \(.golangci.rc)/\(.golangci.findings) | \(.vxc.rc)/\(.vxc.findings) | \(.lint_diff_bytes) | \(.fmt_diff_bytes) | \(.golangci.wall) | \(.vxc.wall) | \(.mode) | \(.delegated)\(if .delegated!="" then " (\(.vxc_findings_delegated))" else "" end) | \(.attribution_only) | \((.reason//"")|gsub("\\|";"/")|.[0:160]) |"' <<<"$all"
echo
} >"$rep"
for f in "${files[@]}"; do
  d=$(dirname "$f"); v=$(jq -r .verdict "$f"); [[ $v == SAME ]] && continue
  {
    echo "## $v $(jq -r '.unit+" ("+.repo+")"' "$f")"; echo
    jq -r '"reason: \(.reason // "-")\nmode: \(.mode) delegated: \(.delegated) not covered in full: \(.not_covered) attribution_only: \(.attribution_only)\nconfig: \(.config) moddir: \(.moddir) commit: \(.sha)"' "$f"; echo
    if [[ -s $d/lint.diff ]]; then echo "lint diff, linter names compared (< golangci-lint, > vxc lint):"; echo '```diff'; cat "$d/lint.diff"; echo '```'; fi
    if [[ -s $d/fmt.diff ]]; then echo "fmt diff (< golangci-lint fmt, > vxc fmt):"; echo '```diff'; cat "$d/fmt.diff"; echo '```'; fi
    for e in gl vx fgl fvx; do [[ -s $d/$e.err.tail ]] && [[ $v == ERROR ]] && { echo "$e stderr tail:"; echo '```'; tail -n 15 "$d/$e.err.tail"; echo '```'; }; done
    [[ -s $d/clone.err ]] && { echo "clone error:"; echo '```'; cat "$d/clone.err"; echo '```'; }
  } >>"$rep"
done
head -c 900000 "$rep" >"$sum"
[[ $(wc -c <"$rep") -gt 900000 ]] && echo -e "\n... truncated, full report in the artifact" >>"$sum"
exit 0

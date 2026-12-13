#!/usr/bin/env bash
# Usage: plan.sh <repos.jsonl> <repos.txt> <regex> <exclude> <reps> [mode]
# mode vet takes the repositories and pins from vet-repos.tsv (the repos.txt argument).
# Prints {count, reps, matrix:{include:[{r,s,c,rep}]}}; waves (reps) first so wave 1 completes before wave 2 matters.
set -euo pipefail
jsonl=${1:?}; list=${2:?}; re=${3:-.}; ex=${4:-}; reps=${5:-3}
[[ "$reps" =~ ^[1-9]$ ]] || { echo "plan: reps must be 1..9" >&2; exit 1; }
mode=${6:-}
if [ "$mode" = vet ] || [ "$mode" = parity ]; then
  jq -sRc --arg re "${re:-.}" --arg ex "$ex" --argjson reps "$reps" '
    [split("\n")[] | select(length > 0) | split("\t") | {r: .[0], c: .[1]} | select(.r | test($re)) | select(($ex == "") or (.r | test($ex) | not))] as $repos
    | [range(1; $reps + 1) as $k | $repos[] | {r: .r, s: (.r | gsub("/"; "__")), c: .c, rep: $k}] as $inc
    | {count: ($repos | length), reps: $reps, matrix: {include: $inc}}' "$list"
  exit 0
fi
jq -sRc --slurpfile pins <(jq -c '{(.repo): .commit}' "$jsonl") --arg re "${re:-.}" --arg ex "$ex" --argjson reps "$reps" '
  ($pins | add) as $p
  | [split("\n")[] | select(length > 0) | select(test($re)) | select(($ex == "") or (test($ex) | not))] as $repos
  | [range(1; $reps + 1) as $k | $repos[] | {r: ., s: (. | gsub("/"; "__")), c: $p[.], rep: $k}] as $inc
  | if ($inc | map(select(.c == null)) | length) > 0 then error("repository without a pin in repos.jsonl") else . end
  | {count: ($repos | length), reps: $reps, matrix: {include: $inc}}' "$list"

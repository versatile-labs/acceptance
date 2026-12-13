#!/usr/bin/env bash
# Edit-and-run plan (bench branch bench/325-edit-and-run): one job per repository, plus fault-corpus jobs.
# Usage: plan.sh <repos.jsonl> <repos.txt> <regex> <exclude> <reps>
set -euo pipefail
re=${3:-.}
edit='["spf13/cobra","gorilla/mux","go-chi/chi","uber-go/zap","labstack/echo","spf13/viper","go-playground/validator","restic/restic"]'
faults='["spf13/cobra","gorilla/mux","go-chi/chi","uber-go/zap"]'
jq -nc --argjson edit "$edit" --argjson faults "$faults" --arg re "$re" '
  ([$edit[] | select(test($re)) | {r: ., s: (. | gsub("/"; "__")), c: "head", rep: 1}]
   + [$faults[] | select(test($re)) | {r: ("faults:" + .), s: ("faults__" + (. | gsub("/"; "__"))), c: "head", rep: 1}]) as $inc
  | {count: ($inc | length), reps: 1, matrix: {include: $inc}}'

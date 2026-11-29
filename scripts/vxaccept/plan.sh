#!/usr/bin/env bash
# Prints the matrix of one vxaccept run: every repository of accept/repos.jsonl that is not excluded and matches the regex.
# Usage: scripts/vxaccept/plan.sh <dir holding accept/> [regex]
# Large repositories (by goFiles, or named here) come first and get the disk cleanup.
set -euo pipefail
root=${1:?}; re=${2:-}
jq -sc --arg re "${re:-.}" '
  ["kubernetes/kubernetes", "cockroachdb/cockroach", "netdata/netdata", "k3s-io/k3s", "moby/moby"] as $named
  | [ .[] | select((.exclude // "") == "") | select(.repo | test($re))
      | {repo, slug: (.repo | gsub("/"; "__")), commit, big: ((.goFiles // 0) >= 2500 or (.repo as $r | $named | index($r) != null))} ]
  | sort_by(if .big then 0 else 1 end)
  | {include: .}' "$root/accept/repos.jsonl"

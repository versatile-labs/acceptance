#!/usr/bin/env bash
# Finds and downloads the parity summary.json for a vxaccept-<shortsha> release, checking the tag of each run.
# Usage: scripts/vxaccept/bench-fetch-parity.sh <owner/repo> <tag> <plan.json> <tools dir> <out dir> [parity_run_id]
# Automatic selection requires at least one selected repository with a vxc-readthrough entry.
# Writes summary.json, source.txt and source.json with the source kind and any verified workflow tag.
set -euo pipefail

repo=${1:?}
tag=${2:?}
plan=${3:?}
tools=${4:?}
out=${5:?}
explicit_id=${6:-}

mkdir -p "$out"
scratch="$out/_candidates"
rm -rf "$scratch"
mkdir -p "$scratch"

planned_repos=$(jq -r '.repos[].repo' "$plan" | sort)
planned_n=$(jq '.repos | length' "$plan")

coverage_of() {
  local sum_file=$1
  [ -f "$sum_file" ] || { echo 0; return; }
  local have
  have=$(jq -r '.repos[]? | select(.path == "vxc-readthrough") | .repo' "$sum_file" | sort -u)
  comm -12 <(printf '%s\n' "$planned_repos") <(printf '%s\n' "$have") | grep -c . || true
}

run_tag() {
  jq -er '[.[] | .tag | select(. != null)] | unique | select(length == 1) | .[0]' "$1/runs.json" 2>/dev/null
}

save_summary() {
  local file=$1 source=$2 kind=$3 verified_tag=${4:-}
  cp "$file" "$out/summary.json"
  printf '%s\n' "$source" >"$out/source.txt"
  jq -n --arg kind "$kind" --arg tag "$verified_tag" '{kind: $kind, tag: $tag}' >"$out/source.json"
  rm -rf "$scratch"
}

if [ -n "$explicit_id" ]; then
  [[ "$explicit_id" =~ ^[0-9]+$ ]] || { echo "bench-fetch-parity: invalid parity_run_id: $explicit_id" >&2; exit 1; }
  cand="$scratch/run-$explicit_id"
  mkdir -p "$cand"
  gh run download "$explicit_id" -R "$repo" -n vxaccept-results -D "$cand"
  [ -f "$cand/summary.json" ] || { echo "bench-fetch-parity: run $explicit_id has no summary.json" >&2; exit 1; }
  if ! rtag=$(run_tag "$cand") || [ "$rtag" != "$tag" ]; then
    echo "bench-fetch-parity: run $explicit_id must be for $tag (found ${rtag:-no verifiable tag})" >&2
    exit 1
  fi
  save_summary "$cand/summary.json" "https://github.com/$repo/actions/runs/$explicit_id" workflow-run "$tag"
  echo "bench-fetch-parity: using explicit parity run $explicit_id"
  exit 0
fi

best_cov=0
best_file=""
best_source=""

if [ -n "${GH_TOKEN:-}" ]; then
  run_ids=$(gh run list -R "$repo" -w vxaccept.yml --status completed --limit 25 --json databaseId --jq '.[].databaseId' 2>/dev/null || true)
  for rid in $run_ids; do
    cand="$scratch/run-$rid"
    mkdir -p "$cand"
    if ! gh run download "$rid" -R "$repo" -n vxaccept-results -D "$cand" >/dev/null 2>&1; then
      rm -rf "$cand"
      continue
    fi
    if [ ! -f "$cand/runs.json" ] || [ ! -f "$cand/summary.json" ]; then
      rm -rf "$cand"
      continue
    fi
    if ! rtag=$(run_tag "$cand") || [ "$rtag" != "$tag" ]; then
      rm -rf "$cand"
      continue
    fi
    cov=$(coverage_of "$cand/summary.json")
    echo "bench-fetch-parity: candidate run $rid tag=$rtag coverage=$cov/$planned_n"
    if [ "$cov" -gt "$best_cov" ]; then
      best_cov=$cov
      best_file="$cand/summary.json"
      best_source="https://github.com/$repo/actions/runs/$rid"
    fi
    if [ "$cov" -ge "$planned_n" ]; then
      break
    fi
  done
fi

if [ -n "$best_file" ]; then
  save_summary "$best_file" "$best_source" workflow-run "$tag"
  echo "bench-fetch-parity: selected $best_source (coverage $best_cov/$planned_n)"
  exit 0
fi

# Fallback: latest committed results/<dir>/summary.json in accept.tar.gz of this release.
for f in $(ls -1r "$tools"/root/vxc/accept/results/*/summary.json 2>/dev/null || true); do
  cov=$(coverage_of "$f")
  if [ "$cov" -gt "$best_cov" ]; then
    best_cov=$cov
    best_file="$f"
    best_source="accept/results/$(basename "$(dirname "$f")")/summary.json ($tag)"
  fi
done

if [ -n "$best_file" ]; then
  save_summary "$best_file" "$best_source" release
  echo "bench-fetch-parity: fallback to $best_source (coverage $best_cov/$planned_n)"
  exit 0
fi

echo "bench-fetch-parity: no parity summary found for $tag; run parity for $tag" >&2
exit 1

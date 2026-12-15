#!/usr/bin/env bash
# Plans the matrices of one vxaccept-bench run from accept/repos.jsonl.
# Usage: scripts/vxaccept/bench-plan.sh <dir holding accept/> [regex] [exclude regex] [runs] [config preset]
# A config preset (staticcheck, govet or revive) replaces every repository's own configuration with scripts/vxaccept/presets/<preset>.golangci.yml
# and adds the standalone tool of the preset as a third side of every pair job, plus an "aa-<preset>" control.
# Produces chunked matrices (at most 120 jobs per chunk, well below the 256 matrix job limit
# and 21,000-character expression limit). Every wave runs one job per repository that measures
# both tools on the same runner (scripts/vxaccept/bench-pair.sh, kind "tools"); odd waves run
# golangci-lint first and even waves vxc first. The A/A controls gohugoio/hugo (big) and
# spf13/cobra (small), whenever selected, add one job per tool that runs the tool twice
# (kinds "aa-golangci" and "aa-vxc"), main first on odd waves and aa first on even waves.
# With reuse=1 every other repository's tools job may take golangci-lint from stored lines (matrix key u,
# scripts/vxaccept/bench_stored.py); the A/A repositories are the sentinels and always measure both tools.
set -euo pipefail

root=${1:?usage: $0 <dir holding accept/> [regex] [exclude regex] [runs] [preset] [reuse 0|1]}
re=${2:-}
ex=${3:-}
runs=${4:-3}
preset=${5:-}
reuse=${6:-0}

case "$preset" in
  ""|staticcheck|govet|revive) ;;
  *) echo "bench-plan: unknown config preset: $preset" >&2; exit 1 ;;
esac

if ! [[ "$runs" =~ ^[0-9]+$ ]] || [ "$runs" -lt 2 ] || [ "$runs" -gt 5 ]; then
  echo "bench-plan: runs must be an integer between 2 and 5 (got: $runs)" >&2
  exit 1
fi

jq -sc --argjson aa '["gohugoio/hugo", "spf13/cobra"]' --arg re "${re:-.}" --arg ex "$ex" --argjson runs "$runs" --arg preset "$preset" --argjson reuse "$([ "$reuse" = 1 ] && echo true || echo false)" '
  def chunk3($arr; $n):
    {
      c1: {include: ($arr[0:$n])},
      c2: {include: ($arr[$n:(2*$n)])},
      c3: {include: ($arr[(2*$n):(3*$n)])}
    };
  def wave_items($repos):
    [
      $repos[] as $r
      | {r: $r.repo, s: $r.slug, k: "tools", b: $r.big, u: ($reuse and ($aa | index($r.repo)) == null)},
        (if ($aa | index($r.repo)) != null then
          ((["aa-golangci", "aa-vxc"] + (if $preset != "" then ["aa-" + $preset] else [] end))[] | {r: $r.repo, s: $r.slug, k: ., b: $r.big})
         else empty end)
    ];
  [
    "pingcap/tidb",
    "traefik/traefik",
    "gohugoio/hugo",
    "tailscale/tailscale",
    "kubernetes/kubernetes",
    "hashicorp/vault",
    "istio/istio",
    "k3s-io/k3s",
    "cockroachdb/cockroach",
    "netdata/netdata",
    "moby/moby",
    "milvus-io/milvus",
    "aquasecurity/trivy",
    "go-gitea/gitea"
  ] as $heavy
  | [ .[]
      | select((.exclude // "") == "")
      | select(.repo | test($re))
      | select($ex == "" or (.repo | test($ex) | not))
      | .repo as $rn
      | ($heavy | index($rn)) as $hi
      | {
          repo,
          slug: (.repo | gsub("/"; "__")),
          commit,
          dir: (.dir // ""),
          config: (if $preset != "" then "preset:" + $preset else (.config // "none") end),
          configVersion: (if $preset != "" then "2" else (.configVersion // "none") end),
          goFiles: (.goFiles // 0),
          big: ((.goFiles // 0) >= 2500 or $hi != null),
          rank: (if $hi != null then $hi else (1000000 - (.goFiles // 0)) end)
        }
    ]
  | sort_by(.rank, .repo)
  | map(del(.rank)) as $repos
  | wave_items($repos) as $wave
  | if ($wave | length) > 360 then
      error("bench-plan: wave has \($wave | length) jobs, exceeds 3-chunk capacity of 360")
    else
      {
        runs: $runs,
        preset: $preset,
        reuseGolangci: $reuse,
        sentinels: (if $reuse then [$repos[] | select(.repo as $n | $aa | index($n) != null) | .repo] else null end),
        count: ($repos | length),
        waveSize: ($wave | length),
        aaIncluded: [$repos[] | select(.repo as $n | $aa | index($n) != null) | .repo],
        order: {
          odd: {tools: ["golangci", "vxc"], aa: ["main", "aa"]},
          even: {tools: ["vxc", "golangci"], aa: ["aa", "main"]}
        },
        standaloneSide: (if $preset != "" then $preset else null end),
        repos: $repos,
        wave: chunk3($wave; 120)
      }
    end
' "$root/accept/repos.jsonl"

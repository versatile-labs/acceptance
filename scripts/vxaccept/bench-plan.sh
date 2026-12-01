#!/usr/bin/env bash
# Plans the matrices of one vxaccept-bench run from accept/repos.jsonl.
# Usage: scripts/vxaccept/bench-plan.sh <dir holding accept/> [regex] [exclude regex] [runs]
# Produces chunked matrices (at most 120 jobs per chunk, well below the 256 matrix job limit
# and 21,000-character expression limit). Every wave runs each repository once per tool; the
# odd and even arrays only differ in item order, which has no effect (separate runners).
# Includes an A/A partner pair on gohugoio/hugo (big) and spf13/cobra (small) whenever selected.
set -euo pipefail

root=${1:?usage: $0 <dir holding accept/> [regex] [exclude regex] [runs]}
re=${2:-}
ex=${3:-}
runs=${4:-3}

if ! [[ "$runs" =~ ^[0-9]+$ ]] || [ "$runs" -lt 2 ] || [ "$runs" -gt 5 ]; then
  echo "bench-plan: runs must be an integer between 2 and 5 (got: $runs)" >&2
  exit 1
fi

jq -sc --argjson aa '["gohugoio/hugo", "spf13/cobra"]' --arg re "${re:-.}" --arg ex "$ex" --argjson runs "$runs" '
  def chunk3($arr; $n):
    {
      c1: {include: ($arr[0:$n])},
      c2: {include: ($arr[$n:(2*$n)])},
      c3: {include: ($arr[(2*$n):(3*$n)])}
    };
  def wave_items($repos; $tools):
    [
      $repos[] as $r
      | ($tools[] | {r: $r.repo, s: $r.slug, t: ., l: "main", b: $r.big}),
        (if ($aa | index($r.repo)) != null then
          ($tools[] | {r: $r.repo, s: $r.slug, t: ., l: "aa", b: $r.big})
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
          config: (.config // "none"),
          configVersion: (.configVersion // "none"),
          goFiles: (.goFiles // 0),
          big: ((.goFiles // 0) >= 2500 or $hi != null),
          rank: (if $hi != null then $hi else (1000000 - (.goFiles // 0)) end)
        }
    ]
  | sort_by(.rank, .repo)
  | map(del(.rank)) as $repos
  | wave_items($repos; ["golangci", "vxc"]) as $odd
  | wave_items($repos; ["vxc", "golangci"]) as $even
  | if ($odd | length) > 360 then
      error("bench-plan: wave has \($odd | length) jobs, exceeds 3-chunk capacity of 360")
    else
      {
        runs: $runs,
        count: ($repos | length),
        waveSize: ($odd | length),
        aaIncluded: [$repos[] | select(.repo as $n | $aa | index($n) != null) | .repo],
        repos: $repos,
        odd: chunk3($odd; 120),
        even: chunk3($even; 120)
      }
    end
' "$root/accept/repos.jsonl"

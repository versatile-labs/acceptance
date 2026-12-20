#!/usr/bin/env bash
# Downloads and verifies the tools of one vxaccept release, and adds the pinned golangci-lint built from source with the
# run's Go (scripts/vxaccept/golangci.sh), or copied from GOLANGCI_BIN when a job already built it. STATICCHECK_BIN, when
# set, is the standalone staticcheck built by scripts/vxaccept/staticcheck.sh; REVIVE_BIN likewise for revive (scripts/vxaccept/revive.sh).
# Each must match the version golangci-lint embeds.
# Usage: scripts/vxaccept/tools.sh <owner/repo of the release> <tag> <dest> [accept]
# With "accept", only the accept/ folder and META.json are fetched (enough to plan a run).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)

repo=${1:?}; tag=${2:?}; dest=${3:?}; mode=${4:-all}
source "$here/versions.env"
mkdir -p "$dest"
cd "$dest"

fetch() { curl -fsSL --retry 5 --retry-all-errors -o "$2" "$1"; }

assets=(accept.tar.gz META.json SHA256SUMS)
[ "$mode" = accept ] || assets+=(vxc vxc-typed vxlint vxfmt vxaccept)
for a in "${assets[@]}"; do fetch "https://github.com/$repo/releases/download/$tag/$a" "$a"; done
if [ "$mode" = accept ]; then sha256sum -c --ignore-missing SHA256SUMS; else sha256sum -c SHA256SUMS; fi
[ "$(jq -r .tag META.json)" = "$tag" ] || { echo "tools: META.json is for $(jq -r .tag META.json), not $tag" >&2; exit 1; }
rm -rf root && mkdir root && tar -xzf accept.tar.gz -C root
[ "$mode" = accept ] && exit 0

chmod +x vxc vxc-typed vxlint vxfmt vxaccept
if [ -n "${GOLANGCI_BIN:-}" ]; then
  cp "$GOLANGCI_BIN" golangci-lint && chmod +x golangci-lint
else
  "$here/golangci.sh" .
fi
./golangci-lint version | grep -Fq " version $golangci_version built with go$go_version " || {
  echo "tools: expected golangci-lint $golangci_version built with go$go_version" >&2
  exit 1
}
if [ -n "${STATICCHECK_BIN:-}" ]; then
  cp "$STATICCHECK_BIN" staticcheck && chmod +x staticcheck
  want=$(go version -m ./golangci-lint | awk '$1 == "dep" && $2 == "honnef.co/go/tools" { print $3 }')
  go version -m ./staticcheck | grep -q "mod.*honnef.co/go/tools.*$want" || { echo "tools: staticcheck is not the $want embedded in golangci-lint" >&2; exit 1; }
fi
if [ -n "${REVIVE_BIN:-}" ]; then
  cp "$REVIVE_BIN" revive && chmod +x revive
  want=$(go version -m ./golangci-lint | awk '$1 == "dep" && $2 == "github.com/mgechev/revive" { print $3 }')
  go version -m ./revive | grep -q "mod.*github.com/mgechev/revive.*$want" || { echo "tools: revive is not the $want embedded in golangci-lint" >&2; exit 1; }
fi

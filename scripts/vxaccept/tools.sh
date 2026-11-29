#!/usr/bin/env bash
# Downloads and verifies the tools of one vxaccept release, and golangci-lint 2.15.0 from its official release.
# Usage: scripts/vxaccept/tools.sh <owner/repo of the release> <tag> <dest> [accept]
# With "accept", only the accept/ folder and META.json are fetched (enough to plan a run).
set -euo pipefail

repo=${1:?}; tag=${2:?}; dest=${3:?}; mode=${4:-all}
gl=2.15.0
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
base=https://github.com/golangci/golangci-lint/releases/download/v$gl
tgz=golangci-lint-$gl-linux-amd64.tar.gz
fetch "$base/$tgz" "$tgz"
fetch "$base/golangci-lint-$gl-checksums.txt" golangci-lint-checksums.txt
grep " $tgz\$" golangci-lint-checksums.txt | sha256sum -c -
tar -xzf "$tgz" --strip-components=1 "golangci-lint-$gl-linux-amd64/golangci-lint"
rm -f "$tgz"
./golangci-lint version | grep -q " $gl " || { echo "tools: golangci-lint is not $gl" >&2; exit 1; }

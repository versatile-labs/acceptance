#!/usr/bin/env bash
# Puts the pinned golangci-lint at <dest>/golangci-lint: the release asset when its sha256 matches the pin, else a build from source.
# Use the same Go as vxc for type-aware checks. The upstream release binary uses a different Go patch version.
# Usage: scripts/vxaccept/golangci.sh <dest>
set -euo pipefail
dest=${1:?usage: $0 <dest>}
source "$(dirname "$0")/versions.env"
want_go=go$go_version
gl=$golangci_version
pin=5a3bb10bc4d42f7632e93688e04fceff6618a89baae95f54031c6843fce624e0
url="https://github.com/versatile-labs/acceptance/releases/download/golangci-lint-v$gl-$want_go/golangci-lint"
mkdir -p "$dest"
dest=$(cd "$dest" && pwd)
if curl -fsSL --retry 3 -o "$dest/golangci-lint" "$url" && [ "$(sha256sum "$dest/golangci-lint" | cut -d' ' -f1)" = "$pin" ]; then
  chmod +x "$dest/golangci-lint"
  echo "golangci: $dest/golangci-lint v$gl from the release asset, sha256 $pin"
  exit 0
fi
echo "golangci: release asset missing or not the pinned sha256; building from source" >&2
rm -f "$dest/golangci-lint"
[ "$(go env GOVERSION)" = "$want_go" ] || { echo "golangci: go is $(go env GOVERSION), want $want_go" >&2; exit 1; }
GOBIN=$dest CGO_ENABLED=0 GOTOOLCHAIN=local GOFLAGS=-trimpath GOPROXY=https://proxy.golang.org GOSUMDB=sum.golang.org \
  go install "github.com/golangci/golangci-lint/v2/cmd/golangci-lint@v$gl"
built=$(go version "$dest/golangci-lint" | awk '{print $2}')
[ "$built" = "$want_go" ] || { echo "golangci: built with $built, want $want_go" >&2; exit 1; }
version=$(go version -m "$dest/golangci-lint" | awk '$1 == "mod" && $2 == "github.com/golangci/golangci-lint/v2" { print $3 }')
[ "$version" = "v$gl" ] || { echo "golangci: not v$gl" >&2; exit 1; }
sum=$(sha256sum "$dest/golangci-lint" | cut -d' ' -f1)
[ "$sum" = "$pin" ] || echo "::warning::golangci: the build's sha256 $sum is not the pinned $pin; stored baselines of $pin do not apply"
echo "golangci: $dest/golangci-lint v$gl built with $built, sha256 $sum"

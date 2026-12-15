#!/usr/bin/env bash
# Puts golangci-lint 2.15.0 built with go1.27.3 at <dest>/golangci-lint: the release asset when its sha256 matches the pin, else a build from source.
# The upstream release binary is built with go1.27.0, which cannot read go1.27.3 export data, so its type-aware checks go silent.
# Usage: scripts/vxaccept/golangci.sh <dest>
set -euo pipefail
dest=${1:?usage: $0 <dest>}
gl=2.15.0 want_go=go1.27.3
pin=4c3d751538401771362f3b9ae0be09346b550007bbf21ee473cfa9f1a6a585fb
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
go version -m "$dest/golangci-lint" | grep -q "mod.*github.com/golangci/golangci-lint/v2.*v$gl" || { echo "golangci: not v$gl" >&2; exit 1; }
sum=$(sha256sum "$dest/golangci-lint" | cut -d' ' -f1)
[ "$sum" = "$pin" ] || echo "::warning::golangci: the build's sha256 $sum is not the pinned $pin; stored baselines of $pin do not apply"
echo "golangci: $dest/golangci-lint v$gl built with $built, sha256 $sum"

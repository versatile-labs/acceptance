#!/usr/bin/env bash
# Builds golangci-lint 2.15.0 from source with the Go on PATH (it must be the run's go1.27.3), into <dest>/golangci-lint.
# The release binary is built with go1.27.0, which cannot read go1.27.3 export data, so its type-aware checks go silent.
# Usage: scripts/vxaccept/golangci.sh <dest>
set -euo pipefail
dest=${1:?usage: $0 <dest>}
gl=2.15.0 want_go=go1.27.3
[ "$(go env GOVERSION)" = "$want_go" ] || { echo "golangci: go is $(go env GOVERSION), want $want_go" >&2; exit 1; }
mkdir -p "$dest"
dest=$(cd "$dest" && pwd)
GOBIN=$dest CGO_ENABLED=0 GOTOOLCHAIN=local GOFLAGS=-trimpath GOPROXY=https://proxy.golang.org GOSUMDB=sum.golang.org \
  go install "github.com/golangci/golangci-lint/v2/cmd/golangci-lint@v$gl"
built=$(go version "$dest/golangci-lint" | awk '{print $2}')
[ "$built" = "$want_go" ] || { echo "golangci: built with $built, want $want_go" >&2; exit 1; }
go version -m "$dest/golangci-lint" | grep -q "mod.*github.com/golangci/golangci-lint/v2.*v$gl" || { echo "golangci: not v$gl" >&2; exit 1; }
echo "golangci: $dest/golangci-lint v$gl built with $built, sha256 $(sha256sum "$dest/golangci-lint" | cut -d' ' -f1)"

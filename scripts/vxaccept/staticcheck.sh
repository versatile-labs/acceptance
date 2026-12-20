#!/usr/bin/env bash
# Builds standalone staticcheck from source with the Go on PATH (it must be the run's Go), into <dest>/staticcheck.
# The version is the one embedded in the golangci-lint binary given as <golangci-lint>, so the standalone tool and
# golangci-lint's staticcheck linter run the same analyzers (golangci-lint 2.16.0 embeds honnef.co/go/tools v0.8.2,
# release 2026.2.2).
# Usage: scripts/vxaccept/staticcheck.sh <dest> <golangci-lint binary>
set -euo pipefail
dest=${1:?usage: $0 <dest> <golangci-lint binary>}
gl=${2:?usage: $0 <dest> <golangci-lint binary>}
source "$(dirname "$0")/versions.env"
want_go=go$go_version
[ "$(go env GOVERSION)" = "$want_go" ] || { echo "staticcheck: go is $(go env GOVERSION), want $want_go" >&2; exit 1; }
ver=$(go version -m "$gl" | awk '$1 == "dep" && $2 == "honnef.co/go/tools" { print $3 }')
[[ "$ver" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "staticcheck: cannot read the embedded honnef.co/go/tools version from $gl (got: ${ver:-none})" >&2; exit 1; }
mkdir -p "$dest"
dest=$(cd "$dest" && pwd)
GOBIN=$dest CGO_ENABLED=0 GOTOOLCHAIN=local GOFLAGS=-trimpath GOPROXY=https://proxy.golang.org GOSUMDB=sum.golang.org \
  go install "honnef.co/go/tools/cmd/staticcheck@$ver"
built=$(go version "$dest/staticcheck" | awk '{print $2}')
[ "$built" = "$want_go" ] || { echo "staticcheck: built with $built, want $want_go" >&2; exit 1; }
go version -m "$dest/staticcheck" | grep -q "mod.*honnef.co/go/tools.*$ver" || { echo "staticcheck: not $ver" >&2; exit 1; }
echo "staticcheck: $dest/staticcheck $ver ($("$dest/staticcheck" -version)) built with $built, sha256 $(sha256sum "$dest/staticcheck" | cut -d' ' -f1)"

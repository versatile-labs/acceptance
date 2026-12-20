#!/usr/bin/env bash
# Builds standalone revive from source with the Go on PATH (it must be the run's Go), into <dest>/revive.
# The version is the one embedded in the golangci-lint binary given as <golangci-lint>, so the standalone tool and
# golangci-lint's revive linter run the same rules (golangci-lint 2.16.0 embeds github.com/mgechev/revive v1.17.1).
# Usage: scripts/vxaccept/revive.sh <dest> <golangci-lint binary>
set -euo pipefail
dest=${1:?usage: $0 <dest> <golangci-lint binary>}
gl=${2:?usage: $0 <dest> <golangci-lint binary>}
source "$(dirname "$0")/versions.env"
want_go=go$go_version
[ "$(go env GOVERSION)" = "$want_go" ] || { echo "revive: go is $(go env GOVERSION), want $want_go" >&2; exit 1; }
ver=$(go version -m "$gl" | awk '$1 == "dep" && $2 == "github.com/mgechev/revive" { print $3 }')
[[ "$ver" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "revive: cannot read the embedded github.com/mgechev/revive version from $gl (got: ${ver:-none})" >&2; exit 1; }
mkdir -p "$dest"
dest=$(cd "$dest" && pwd)
GOBIN=$dest CGO_ENABLED=0 GOTOOLCHAIN=local GOFLAGS=-trimpath GOPROXY=https://proxy.golang.org GOSUMDB=sum.golang.org \
  go install "github.com/mgechev/revive@$ver"
built=$(go version "$dest/revive" | awk '{print $2}')
[ "$built" = "$want_go" ] || { echo "revive: built with $built, want $want_go" >&2; exit 1; }
go version -m "$dest/revive" | grep -q "mod.*github.com/mgechev/revive.*$ver" || { echo "revive: not $ver" >&2; exit 1; }
echo "revive: $dest/revive $ver ($("$dest/revive" -version | head -1)) built with $built, sha256 $(sha256sum "$dest/revive" | cut -d' ' -f1)"

#!/usr/bin/env bash
# Builds the vxaccept tools from one vxc commit and publishes them as the pre-release vxaccept-<shortsha>.
# Usage: VXC_SRC=<vxc git checkout> scripts/vxaccept/release.sh <vxc commit>
# Needs Go 1.27.3, git, jq, sha256sum and gh (logged in with write access to the release repository).
# With DIST=<dir>, the assets are written there and nothing is published.
set -euo pipefail

want_go=go1.27.3
rev=${1:?usage: VXC_SRC=<vxc checkout> $0 <vxc commit>}
src=${VXC_SRC:?set VXC_SRC to a vxc git checkout that has the commit}
repo=${RELEASE_REPO:-versatile-labs/acceptance}

die() { echo "release: $*" >&2; exit 1; }

[ "$(go env GOVERSION)" = "$want_go" ] || die "go is $(go env GOVERSION), want $want_go"
commit=$(git -C "$src" rev-parse --verify "$rev^{commit}") || die "$rev is not a commit of $src (fetch it first)"
short=${commit:0:8}
tag=vxaccept-$short
if [ -z "${DIST:-}" ] && gh release view "$tag" -R "$repo" >/dev/null 2>&1; then die "$tag already exists in $repo"; fi

work=$(mktemp -d "${TMPDIR:?set TMPDIR}/vxaccept-release.XXXXXX")
cleanup() { git -C "$src" worktree remove --force "$work/src" >/dev/null 2>&1 || true; rm -rf "$work"; }
trap cleanup EXIT
git -C "$src" worktree add -q --detach "$work/src" "$commit"
mkdir -p "$work/dist"

bins=(vxc vxc-typed vxlint vxfmt vxaccept)
(
  cd "$work/src"
  CGO_ENABLED=0 GOOS=linux GOARCH=amd64 GOTOOLCHAIN=local GOFLAGS='' \
    go build -trimpath -buildvcs=true -o "$work/dist/" \
    ./cmd/vxc ./cmd/vxc/vxc-typed ./lint/cmd/vxlint ./fmt/cmd/vxfmt ./bench/cmd/vxaccept
)
for b in "${bins[@]}"; do
  info=$(go version -m "$work/dist/$b")
  grep -q "vcs.revision=$commit" <<<"$info" || die "$b does not carry vcs.revision=$commit"
  grep -q "vcs.modified=false" <<<"$info" || die "$b was built from a modified tree"
done

git -C "$work/src" archive --format=tar.gz --prefix=vxc/ -o "$work/dist/accept.tar.gz" "$commit" accept

jq -n --arg commit "$commit" --arg short "$short" --arg tag "$tag" --arg go "$want_go" \
  --arg built "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --arg golangci "2.15.0" \
  --argjson binaries "$(printf '%s\n' "${bins[@]}" | jq -R . | jq -sc .)" \
  '{commit: $commit, short: $short, tag: $tag, go: $go, cgo: false, platform: "linux/amd64", built: $built,
    binaries: $binaries, accept: "accept.tar.gz (vxc/accept/ of the commit)", golangciLint: $golangci}' >"$work/dist/META.json"

(cd "$work/dist" && sha256sum -- * >SHA256SUMS && cat SHA256SUMS)

if [ -n "${DIST:-}" ]; then
  mkdir -p "$DIST" && cp "$work"/dist/* "$DIST"/
  echo "release: wrote $tag to $DIST"
  exit 0
fi
gh release create "$tag" -R "$repo" --prerelease --title "$tag" \
  --notes "vxaccept tools built from vxc commit $commit with $want_go (CGO_ENABLED=0, -trimpath -buildvcs=true): ${bins[*]}, the commit's accept/ folder (accept.tar.gz), META.json and SHA256SUMS." \
  "$work"/dist/*
echo "release: published $tag"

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

root_bins=(vxc vxc-typed vxlint vxfmt)
bins=("${root_bins[@]}" vxaccept)
build_env=(CGO_ENABLED=0 GOOS=linux GOARCH=amd64 GOTOOLCHAIN=local GOFLAGS='')

check_clean_tree() {
  local dirty
  dirty=$(git -C "$work/src" status --porcelain --untracked-files=all | grep -vE '^\?\? (.*/)?go\.work\.sum$' || true)
  [ -z "$dirty" ] || die "worktree was modified during build: $dirty"
}

check_bin() {
  local b=$1 allow_go_work_sum=${2:-0} info sums
  info=$(go version -m "$work/dist/$b")
  grep -q "vcs.revision=$commit" <<<"$info" || die "$b does not carry vcs.revision=$commit"
  if grep -q "vcs.modified=false" <<<"$info"; then
    return 0
  fi
  if [ "$allow_go_work_sum" = 1 ]; then
    check_clean_tree
    sums=$(git -C "$work/src" status --porcelain --untracked-files=all | grep -E '^\?\? (.*/)?go\.work\.sum$' || true)
    [ -n "$sums" ] && return 0
  fi
  die "$b was built from a modified tree"
}

if [ -f "$work/src/bench/go.work" ]; then
  (
    cd "$work/src"
    env "${build_env[@]}" \
      go build -trimpath -buildvcs=true -o "$work/dist/" \
      ./cmd/vxc ./cmd/vxc/vxc-typed ./lint/cmd/vxlint ./fmt/cmd/vxfmt
  )
  for b in "${root_bins[@]}"; do check_bin "$b"; done
  (
    cd "$work/src"
    env "${build_env[@]}" GOWORK="$work/src/bench/go.work" \
      go build -trimpath -buildvcs=true -o "$work/dist/" \
      ./bench/cmd/vxaccept
  )
  check_bin vxaccept 1
else
  (
    cd "$work/src"
    env "${build_env[@]}" \
      go build -trimpath -buildvcs=true -o "$work/dist/" \
      ./cmd/vxc ./cmd/vxc/vxc-typed ./lint/cmd/vxlint ./fmt/cmd/vxfmt ./bench/cmd/vxaccept
  )
  for b in "${bins[@]}"; do check_bin "$b"; done
fi
check_clean_tree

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

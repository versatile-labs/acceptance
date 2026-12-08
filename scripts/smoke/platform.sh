#!/usr/bin/env bash
# Platform smoke: golangci-lint 2.15.0 and vxlint on a few repositories of accept/repos.jsonl, on the runner's OS and
# architecture. Each repository is cloned at its pinned commit; both tools run in the same tree with the same Go.
#   lint: `golangci-lint run ./...` and `vxlint run ./...`, standard output and exit code compared byte for byte; on a
#         version 1 config golangci-lint runs on a copy after `golangci-lint migrate --skip-validation`, as anyone moving
#         to 2.15.0 must do, and vxlint reads the config as it is (lint/DIVERGENCES.md of vxc)
#   lint-uncapped: the same with max-same-issues and max-issues-per-linter 0, so the order-dependent choice of the capped
#         findings (vxc #1313, #1455) does not hide or cause a difference; a capped DIFF is CAPPED, and passes, when the
#         uncapped outputs are SAME, the capped exit codes, line counts and stats footers match and every other capped line is in the uncapped output
#   fmt:  `gofmt -l .` and `vxfmt -no-config -l .`, standard output and exit code compared byte for byte
# Usage: scripts/smoke/platform.sh <bin dir with vxlint, vxfmt, vxc-typed, golangci-lint> <accept/repos.jsonl> <out dir> <owner/name>...
# Writes <out>/<owner>__<name>/{golangci,vxlint,golangci-uncapped,vxlint-uncapped,gofmt,vxfmt}.{out,err,exit} and appends one line per check to
# <out>/results.tsv: platform, repository, check, SAME, CAPPED or DIFF. Exit 1 when any check is DIFF or a clone fails.
set -uo pipefail
bin=${1:?usage: $0 <bin dir> <repos.jsonl> <out dir> <owner/name>...}
repos=${2:?}; out=${3:?}
shift 3
[ $# -gt 0 ] || { echo "smoke: no repository" >&2; exit 2; }
bin=$(cd "$bin" && pwd)
repos=$(cd "$(dirname "$repos")" && pwd)/$(basename "$repos")
mkdir -p "$out"
out=$(cd "$out" && pwd)
export PATH=$bin:$PATH
platform="$(go env GOOS)/$(go env GOARCH)"
work=${RUNNER_TEMP:-${TMPDIR:-/tmp}}/smoke-trees
mkdir -p "$work"
fail=0

run() {
  local name=$1; shift
  "$@" >"$dir/$name.out" 2>"$dir/$name.err"
  echo $? >"$dir/$name.exit"
}

capped() {
  cmp -s "$dir/golangci-uncapped.out" "$dir/vxlint-uncapped.out" && cmp -s "$dir/golangci.exit" "$dir/vxlint.exit" || return 1
  [ "$(wc -l <"$dir/golangci.out")" = "$(wc -l <"$dir/vxlint.out")" ] || return 1
  local stats='^([0-9]+ issues:|\* [^ ]+: [0-9]+)$'
  cmp -s <(grep -E "$stats" "$dir/golangci.out") <(grep -E "$stats" "$dir/vxlint.out") || return 1
  ! grep -vE "$stats" "$dir/golangci.out" | grep -qvxF -f "$dir/golangci-uncapped.out" &&
    ! grep -vE "$stats" "$dir/vxlint.out" | grep -qvxF -f "$dir/vxlint-uncapped.out"
}

verdict() {
  local check=$1 a=$2 b=$3 v=SAME
  cmp -s "$dir/$a.out" "$dir/$b.out" && cmp -s "$dir/$a.exit" "$dir/$b.exit" || v=DIFF
  if [ "$v" = DIFF ] && [ "$check" = lint ] && capped; then
    v=CAPPED
    echo "--- $repo lint: the capped choice differs and the uncapped output is SAME (vxc #1313, #1455)"
  fi
  [ "$v" != DIFF ] || fail=1
  printf '%s\t%s\t%s\t%s\t%s=%s\t%s=%s\n' "$platform" "$repo" "$check" "$v" "$a" "$(cat "$dir/$a.exit")" "$b" "$(cat "$dir/$b.exit")" | tee -a "$out/results.tsv"
  if [ "$v" = DIFF ]; then
    echo "--- $repo $check: diff of standard output ($a vs $b)"
    diff "$dir/$a.out" "$dir/$b.out" | head -40
  fi
}

for repo in "$@"; do
  slug=${repo%%/*}__${repo#*/}
  dir=$out/$slug
  mkdir -p "$dir"
  line=$(jq -c --arg r "$repo" 'select(.repo == $r)' "$repos")
  [ -n "$line" ] || { echo "smoke: $repo is not in $repos" >&2; fail=1; continue; }
  commit=$(jq -r .commit <<<"$line")
  sub=$(jq -r '.dir // ""' <<<"$line")
  cv=$(jq -r '.configVersion // ""' <<<"$line")
  tree=$work/$slug
  rm -rf "$tree" && mkdir -p "$tree"
  if ! { git -C "$tree" init -q && git -C "$tree" fetch -q --depth 1 "https://github.com/$repo.git" "$commit" && git -C "$tree" -c advice.detachedHead=false checkout -q FETCH_HEAD; }; then
    printf '%s\t%s\tclone\tDIFF\t\t\n' "$platform" "$repo" | tee -a "$out/results.tsv"
    fail=1
    continue
  fi
  gltree=$tree
  if [ "$cv" = 1 ]; then
    gltree=$work/$slug.migrated
    rm -rf "$gltree" && cp -R "$tree" "$gltree"
    (cd "$gltree/$sub" && golangci-lint migrate --skip-validation >"$dir/migrate.log" 2>&1)
  fi
  cd "$gltree/$sub" || { fail=1; continue; }
  go mod download >/dev/null 2>&1 || true
  run golangci golangci-lint run ./...
  run golangci-uncapped golangci-lint run --max-same-issues=0 --max-issues-per-linter=0 ./...
  cd "$tree/$sub" || { fail=1; continue; }
  run vxlint vxlint run ./...
  run vxlint-uncapped vxlint -max-same-issues=0 -max-issues-per-linter=0 ./...
  verdict lint golangci vxlint
  verdict lint-uncapped golangci-uncapped vxlint-uncapped
  run gofmt gofmt -l .
  run vxfmt vxfmt -no-config -l .
  verdict fmt gofmt vxfmt
  cd - >/dev/null || true
done
exit $fail

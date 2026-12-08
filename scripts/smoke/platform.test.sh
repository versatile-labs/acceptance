#!/usr/bin/env bash
# Tests of the CAPPED verdict of scripts/smoke/platform.sh: a capped lint DIFF passes only when the uncapped outputs are
# the same, the capped exit codes, line counts and stats footers match, and every other capped line is an uncapped one.
set -u
eval "$(sed -n '/^capped() {/,/^}/p' "$(dirname "$0")/platform.sh")"
fails=0
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT

setup() {
  printf 'a.go:1:1: x (revive)\nb.go:1:1: x (revive)\nc.go:1:1: x (revive)\n2 issues:\n* revive: 3\n' >"$dir/golangci-uncapped.out"
  cp "$dir/golangci-uncapped.out" "$dir/vxlint-uncapped.out"
  printf 'a.go:1:1: x (revive)\nb.go:1:1: x (revive)\n2 issues:\n* revive: 2\n' >"$dir/golangci.out"
  printf 'a.go:1:1: x (revive)\nc.go:1:1: x (revive)\n2 issues:\n* revive: 2\n' >"$dir/vxlint.out"
  echo 1 >"$dir/golangci.exit"
  echo 1 >"$dir/vxlint.exit"
}

expect() {
  local want=$1 name=$2 got=refused
  capped && got=passed
  [ "$got" = "$want" ] || { echo "FAIL $name: $got, want $want"; fails=1; }
}

setup; expect passed "another choice of the same findings"
setup; echo 'd.go:1:1: x (revive)' >>"$dir/vxlint-uncapped.out"; expect refused "uncapped outputs differ"
setup; echo 0 >"$dir/vxlint.exit"; expect refused "exit codes differ"
setup; sed -i.bak 's/c.go/z.go/' "$dir/vxlint.out"; expect refused "a capped line that is not in the uncapped output"
setup; sed -i.bak 's/revive: 2/revive: 1/' "$dir/vxlint.out"; expect refused "stats footers differ"
setup; echo 'c.go:1:1: x (revive)' >>"$dir/vxlint.out"; expect refused "line counts differ"

[ "$fails" = 0 ] && echo "platform.test.sh: ok"
exit "$fails"

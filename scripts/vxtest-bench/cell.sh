#!/usr/bin/env bash
# Edit-and-run cell (bench branch bench/325-edit-and-run): old = vxc main, new = VXTEST_BIN, against go test.
# Usage: cell.sh <owner/name | faults:owner/name> <commit> <rep>
set -uo pipefail
r=${1:?}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
out=${OUT:?}; work=${WORK:?}
mkdir -p "$out" "$work"
export GOTOOLCHAIN=local
if [[ $r == faults:* ]]; then
  repo=${r#faults:}
  sha=$(git ls-remote https://github.com/versatile-sh/vxc.git refs/heads/chore/544-tier-spike | awk 'NR==1{print $1}')
  git clone -q https://github.com/versatile-sh/vxc.git "$work/vxc"
  git -C "$work/vxc" checkout -q "$sha"
  dir=$work/real/${repo#*/}
  git clone -q "https://github.com/$repo" "$dir"
  (cd "$dir" && go mod download)
  cd "$work/vxc/test"
  VXTEST_REAL_REPOS="$dir" VXTEST_REAL_CLASSES=1 VXTEST_REAL_LEARN=1 VXTEST_REAL_FAULTS="${FAULTS:-16}" GOMAXPROCS=2 \
    go test -tags realcorpus ./app -run TestTestGranularityHasNoFalseNegativeOnRealRepositories -count=1 -v -timeout 330m 2>&1 | tee "$out/real.log"
  { echo "vxc $sha"; grep -E 'class |faults detected|false negative|discarded|^(---|ok|FAIL)' "$out/real.log" | sed 's/^ *//'; } >"$out/summary.md"
  exit 0
fi
old=$work/vxtest-old
GOBIN=$work/oldbin go install "github.com/versatile-sh/vxc/test/cmd/vxtest@main" && cp "$work/oldbin/vxtest" "$old"
cp "${VXTEST_BIN:?}" "$work/vxtest-new"
VX_ARMS="pkg=$work/vxtest-new dynsrc=$work/vxtest-new dynexp=$work/vxtest-new dyntier=$work/vxtest-new" "$here/../vxtest-edit/run.sh" "$r" "${COMMITS:-6}" "${ROUNDS:-5}"

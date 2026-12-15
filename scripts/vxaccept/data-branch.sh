#!/usr/bin/env bash
# Imports this run into baselines/ and results/ and pushes the change to the branch data/<kind>-<run id>, with a link to open the pull request.
# Usage (in an aggregate job, from the checkout): scripts/vxaccept/data-branch.sh bench <dir with all-records.json>
#                                                scripts/vxaccept/data-branch.sh parity <dir with vxaccept-<slug>/ cells> <report.md>
# A failed import (a repository outside every registered repo set, a second binary for one tool version), commit or push warns
# and leaves the run green. A rerun of the workflow pushes data/<kind>-<run id>-<attempt>.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
kind=${1:?usage: $0 bench|parity <dir> [report]}
dir=${2:?usage: $0 bench|parity <dir> [report]}
run=${GITHUB_RUN_ID:?GITHUB_RUN_ID}
summary=${GITHUB_STEP_SUMMARY:-/dev/stdout}
case "$kind" in
  bench) args=(--bench-dir "$dir") ;;
  parity) args=(--parity-dir "$dir" --parity-report "${3:?parity needs the report path}") ;;
  *) echo "data-branch: unknown kind $kind" >&2; exit 2 ;;
esac
if ! python3 "$here/baseline_import.py" "${args[@]}" --run-id "$run"; then
  echo "::warning::data-branch: the import refused this run; nothing was committed (see the message above)"
  exit 0
fi
if [ -z "$(git status --porcelain -- baselines results repo-sets)" ]; then
  echo "data-branch: nothing new to commit" | tee -a "$summary"
  exit 0
fi
attempt=${GITHUB_RUN_ATTEMPT:-1}
branch="data/$kind-$run"
[ "$attempt" = 1 ] || branch="$branch-$attempt"
publish() {
  git lfs install --local >/dev/null &&
    git config user.name "github-actions[bot]" &&
    git config user.email "41898282+github-actions[bot]@users.noreply.github.com" &&
    git switch -q -c "$branch" &&
    git add baselines results repo-sets &&
    git commit -q -m "data: $kind run $run" -m "Imported by scripts/vxaccept/data-branch.sh from ${GITHUB_SERVER_URL:-https://github.com}/${GITHUB_REPOSITORY:-versatile-labs/acceptance}/actions/runs/$run" &&
    git push -q origin "$branch"
}
if ! publish; then
  echo "::warning::data-branch: could not commit or push $branch; the measurements are in the run's artifacts"
  exit 0
fi
compare="${GITHUB_SERVER_URL:-https://github.com}/${GITHUB_REPOSITORY:-versatile-labs/acceptance}/compare/main...$branch?expand=1"
{
  echo "### Measurements committed to \`$branch\`"
  echo
  git show --stat --format= HEAD | tail -1
  echo
  echo "Open the pull request: $compare"
} >>"$summary"

#!/usr/bin/env bash
# Imports this run into baselines/ and results/ and pushes the change to the branch data/<kind>-<run id>, with a link to open the pull request.
# Usage (in an aggregate job, from the checkout): scripts/vxaccept/data-branch.sh bench <dir with all-records.json>
#                                                scripts/vxaccept/data-branch.sh parity <dir with vxaccept-<slug>/ cells> <report.md>
# A refused import warns and leaves the run green. Retry a failed push on origin/main only if it contains the run head.
# Regenerate results/HISTORY.md if it is the only cherry-pick conflict.
# A commit failure or failed retry fails the job. A rerun of the workflow pushes data/<kind>-<run id>-<attempt>.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
kind=${1:?usage: $0 bench|parity|vxtest <dir> [report]}
dir=${2:?usage: $0 bench|parity|vxtest <dir> [report]}
run=${GITHUB_RUN_ID:?GITHUB_RUN_ID}
summary=${GITHUB_STEP_SUMMARY:-/dev/stdout}
paths=(baselines results repo-sets)
case "$kind" in
  bench) args=(--bench-dir "$dir") ;;
  parity) args=(--parity-dir "$dir" --parity-report "${3:?parity needs the report path}") ;;
  vxtest) args=(--vxtest-dir "$dir"); paths=(baselines/go-test) ;;
  *) echo "data-branch: unknown kind $kind" >&2; exit 2 ;;
esac
if ! python3 "$here/baseline_import.py" "${args[@]}" --run-id "$run"; then
  echo "::warning::data-branch: the import refused this run; nothing was committed (see the message above)"
  exit 0
fi
if [ -z "$(git status --porcelain -- "${paths[@]}")" ]; then
  echo "data-branch: nothing new to commit" | tee -a "$summary"
  exit 0
fi
attempt=${GITHUB_RUN_ATTEMPT:-1}
branch="data/$kind-$run"
[ "$attempt" = 1 ] || branch="$branch-$attempt"
run_head=$(git rev-parse HEAD)
commit_data() {
  git lfs install --local >/dev/null &&
    git config user.name "github-actions[bot]" &&
    git config user.email "41898282+github-actions[bot]@users.noreply.github.com" &&
    git switch -q -c "$branch" &&
    git add -- "${paths[@]}" &&
    git commit -q -m "data: $kind run $run" -m "Imported by scripts/vxaccept/data-branch.sh from ${GITHUB_SERVER_URL:-https://github.com}/${GITHUB_REPOSITORY:-versatile-labs/acceptance}/actions/runs/$run"
}
resolve_history() (
  conflicts=$(git diff --name-only --diff-filter=U) || exit 1
  [ "$conflicts" = results/HISTORY.md ] || exit 1
  scratch=$(mktemp -d) || exit 1
  trap 'rm -rf -- "$scratch"' EXIT
  echo "data-branch: regenerating results/HISTORY.md"
  git archive origin/main scripts/vxaccept | tar -xf - -C "$scratch" &&
    python3 -E -s "$scratch/scripts/vxaccept/baseline_import.py" --root "$PWD" --history-only &&
    git add results/HISTORY.md &&
    GIT_EDITOR=true GIT_LFS_SKIP_SMUDGE=1 git cherry-pick --continue
)
retry_push() {
  git fetch -q --no-tags origin refs/heads/main:refs/remotes/origin/main || return 1
  if ! git merge-base --is-ancestor "$run_head" origin/main; then
    echo "data-branch: run head $run_head is not an ancestor of origin/main"
    return 1
  fi
  GIT_LFS_SKIP_SMUDGE=1 git switch -q --detach origin/main || return 1
  if ! GIT_LFS_SKIP_SMUDGE=1 git -c rerere.enabled=false cherry-pick "$branch"; then
    resolve_history || return 1
  fi
  git push -q origin "HEAD:refs/heads/$branch"
}
if ! commit_data; then
  echo "::error::data-branch: could not commit $branch; the measurements are in the run's artifacts"
  exit 1
fi
push_status=0
git push -q origin "$branch" || push_status=$?
if [ "$push_status" -ne 0 ]; then
  echo "data-branch: first push of $branch failed (exit $push_status); checking whether to retry on origin/main"
  if ! retry_push; then
    echo "::error::data-branch: could not publish $branch on origin/main; the measurements are in the run's artifacts"
    exit 1
  fi
fi
compare="${GITHUB_SERVER_URL:-https://github.com}/${GITHUB_REPOSITORY:-versatile-labs/acceptance}/compare/main...$branch?expand=1"
{
  echo "### Measurements committed to \`$branch\`"
  echo
  git show --stat --format= HEAD | tail -1
  echo
  echo "Open the pull request: $compare"
} >>"$summary"

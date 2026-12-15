#!/usr/bin/env bash
# Usage: scripts/vxaccept/data-land.sh [--dry-run] [run-id ...]
set -euo pipefail

repo=versatile-labs/acceptance
dry_run=0
runs=()
for arg in "$@"; do
  if [ "$arg" = --dry-run ]; then
    dry_run=1
  elif [[ "$arg" =~ ^[0-9]+$ ]]; then
    runs+=("$arg")
  else
    echo "usage: $0 [--dry-run] [run-id ...]" >&2
    exit 2
  fi
done

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
root=$(git rev-parse --show-toplevel)
cd "$root"

fetch_main() {
  git fetch -q --no-tags origin refs/heads/main:refs/remotes/origin/main
}

refuse() {
  echo "data-land: refusing $branch: $*" >&2
  exit 1
}

changed_files() {
  local file
  git diff --no-renames --name-only -z "$@" >"$scratch/files"
  mapfile -d '' -t files <"$scratch/files"
  for file in "${files[@]}"; do
    case "$file" in
      baselines/*|results/*|repo-sets/*) ;;
      *) refuse "unexpected path $file" ;;
    esac
  done
}

land() {
  fetch_main
  local base parent author conflicts title target body sha pr how
  local -a files
  base=$(git rev-parse origin/main)
  if git merge-base --is-ancestor "$head" "$base"; then
    echo "data-land: skipping $branch (already landed)"
    return
  fi
  parent=$(git show -s --format=%P "$head")
  [[ -n "$parent" && "$parent" != *" "* ]] || refuse "expected a single parent"
  git merge-base --is-ancestor "$parent" "$base" || refuse "expected one commit with a parent on origin/main"
  author=$(git show -s --format=%an "$head")
  [ "$author" = 'github-actions[bot]' ] || refuse "unexpected author $author"

  scratch=$(mktemp -d)
  trap '
    if [ -d "$scratch/tree" ]; then
      git -C "$root" worktree remove --force "$scratch/tree"
    fi
    rm -rf "$scratch"
  ' EXIT
  changed_files "$parent" "$head"
  if (( ! ${#files[@]} )) || git --literal-pathspecs diff --quiet "$base" "$head" -- "${files[@]}"; then
    echo "data-land: skipping $branch (files already landed)"
    return
  fi

  target="data-land/$run"
  title="data: land $kind run $run"
  echo "data-land: landing $branch ($head) on a scratch copy of origin/main ($base)"
  git worktree add -q --detach "$scratch/tree" "$base"
  cd "$scratch/tree"
  if [ "${DATA_LAND_REIMPORT:-1}" != 0 ] &&
    python3 "$here/baseline_import.py" --root "$scratch/tree" --cache "$scratch/cache" "--$kind-run" "$run"; then
    how="re-imported from the run artifacts with the current importer"
    git add -A baselines results repo-sets
  else
    how="merged from $branch"
    git reset -q --hard "$base"
    if ! git -c rerere.enabled=false merge --no-ff --no-commit "$head"; then
      conflicts=$(git diff --name-only --diff-filter=U)
      [ "$conflicts" = results/HISTORY.md ] || refuse "merge failed: ${conflicts:-no resolvable conflict}"
      echo "data-land: regenerating results/HISTORY.md"
      python3 "$here/baseline_import.py" --root "$scratch/tree" --history-only
      git add results/HISTORY.md
    fi
  fi
  changed_files --cached "$base"
  if (( ! ${#files[@]} )); then
    echo "data-land: skipping $branch (no changes after merge)"
    return
  fi
  body=$(
    echo "Run: https://github.com/$repo/actions/runs/$run ($how)"
    printf '\nFiles:\n'
    printf -- '- %s\n' "${files[@]}"
    printf '\nChecks: test_baseline (import and lookup), test_parity_reuse.\n'
  )
  if (( dry_run )); then
    echo "data-land: dry-run: would run checks, push $target, open and merge '$title' and delete $target and $branch"
    echo "$body"
    return
  fi

  git commit -q -m "$title"
  sha=$(git rev-parse HEAD)
  (cd scripts/vxaccept && python3 -m unittest test_baseline test_parity_reuse)
  git push origin "$sha:refs/heads/$target"
  pr=$(gh pr create -R "$repo" --base main --head "$target" --title "$title" --body "$body")
  gh pr merge "$pr" -R "$repo" --merge --delete-branch --match-head-commit "$sha"
  fetch_main
  git merge-base --is-ancestor "$sha" origin/main || refuse "merge not confirmed on origin/main, keeping source branch"
  git push --force-with-lease="refs/heads/$branch:$head" origin ":refs/heads/$branch"
  echo "data-land: landed $branch via $pr"
}

git fetch -q --no-tags --prune origin '+refs/heads/data/*:refs/remotes/origin/data/*'
branches=$(git for-each-ref --sort=version:refname --format='%(objectname) %(refname:strip=3)' refs/remotes/origin/data/)
status=0
set +e
while read -r head branch; do
  [ -n "$branch" ] || continue
  if ! [[ "$branch" =~ ^data/(bench|parity)-([0-9]+)(-[0-9]+)?$ ]]; then
    if (( ! ${#runs[@]} )); then
      echo "data-land: refusing $branch: unexpected branch name" >&2
      status=1
    fi
    continue
  fi
  kind=${BASH_REMATCH[1]}
  run=${BASH_REMATCH[2]}
  if (( ${#runs[@]} )) && [[ " ${runs[*]} " != *" $run "* ]]; then continue; fi
  (set -e; land) </dev/null
  result=$?
  if (( result )); then status=1; fi
done <<<"$branches"
exit "$status"

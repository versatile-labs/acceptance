#!/usr/bin/env bash
# Assembles one vxaccept run from the per-repository artifacts: the harness's own summary.json and report.md (with the
# vxc commit's known-differences.jsonl and causes.jsonl), runs.json with the class of every job, and vs-baseline.md,
# the verdicts against a committed local run. Keeps the release metadata for shadow checks and imports.
# Usage: TOOLS=<tools dir> scripts/vxaccept/aggregate.sh <records dir> <plan.json> <out dir> [baseline results folder]
set -euo pipefail
[ -n "${DEBUG:-}" ] && set -x

records=${1:?}; plan=${2:?}; out=${3:?}; baseline=${4:-2026-11-28-rerun2}
tools=${TOOLS:?}
root=$tools/root/vxc
label=${LABEL:-$(date -u +%F)-gha}
export ACCEPT_CACHE=${ACCEPT_CACHE:-${RUNNER_TEMP:-$PWD}/accept-cache}
ACCEPT_VXC_COMMIT=$(jq -r .commit "$tools/META.json")
export ACCEPT_VXC_BIN=$tools ACCEPT_VXC_COMMIT ACCEPT_GOLANGCI=$tools/golangci-lint
export PATH=$tools:$PATH
mkdir -p "$out" "$ACCEPT_CACHE/out"
cp "$tools/META.json" "$tools/SHA256SUMS" "$out/"

links='{}'
if [ -n "${GITHUB_RUN_ID:-}" ] && [ -n "${GH_TOKEN:-}" ]; then
  links=$(gh api --paginate "repos/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID/artifacts?per_page=100" \
    --jq '.artifacts[] | {(.name): .id}' | jq -sc 'add // {}') || links='{}'
fi
started=""
if [ -n "${GITHUB_RUN_ID:-}" ] && [ -n "${GH_TOKEN:-}" ]; then
  started=$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID" --jq .run_started_at) || started=""
fi
run_url="${GITHUB_SERVER_URL:-https://github.com}/${GITHUB_REPOSITORY:-}/actions/runs/${GITHUB_RUN_ID:-}"

rows=()
ok=()
while IFS=$'\t' read -r repo slug; do
  st="$records/vxaccept-$slug/$slug/status.json"
  if [ ! -f "$st" ]; then
    rows+=("$(jq -nc --arg repo "$repo" --arg slug "$slug" '{repo: $repo, slug: $slug, class: "environment", infraFailed: true,
      reason: "the job left no status.json (cancelled, or the runner was lost)", verdicts: {}, wallS: null}')")
    continue
  fi
  rows+=("$(jq -c . "$st")")
  if [ "$(jq -r .infraFailed "$st")" = false ]; then
    mkdir -p "$ACCEPT_CACHE/out/$slug"
    for s in golangci vxc-readthrough vxc-migrate; do cp "$records/vxaccept-$slug/$slug/out/$s.json" "$ACCEPT_CACHE/out/$slug/"; done
    ok+=("$repo")
  fi
done < <(jq -r '.include[] | [.repo, .slug] | @tsv' "$plan")

printf '%s\n' "${rows[@]}" | jq -sc --argjson links "$links" --arg run "$run_url" \
  'map(. + {artifact: ("vxaccept-" + .slug), artifactUrl: (if $links["vxaccept-" + .slug] then "\($run)/artifacts/\($links["vxaccept-" + .slug])" else $run end)})' >"$out/runs.json"

all=$(jq -r 'select((.exclude // "") == "") | .repo' "$root/accept/repos.jsonl" | sort)
mine=$(printf '%s\n' "${ok[@]}" | sort)
code=0
args=(all -root "$root" -replay -date "$label")
[ "$all" = "$mine" ] || args+=(-only "$(printf '%s\n' "${ok[@]}" | paste -sd, -)")
if [ ${#ok[@]} -gt 0 ]; then
  set +e
  vxaccept "${args[@]}" >"$out/aggregate.stdout" 2>"$out/aggregate.stderr"
  code=$?
  set -e
  echo "aggregate: vxaccept ${args[*]} exited $code"
  if grep -E ': running (golangci|vxc-)' "$out/aggregate.stderr"; then
    echo "aggregate: a side output was not reusable and was run again here; the summary is not the matrix's" >&2
    exit 1
  fi
  [ "$code" -le 1 ] || { cat "$out/aggregate.stderr" >&2; exit 1; }
  cp "$root/accept/results/$label/summary.json" "$root/accept/results/$label/report.md" "$out/"
else
  echo '{}' >"$out/summary.json"; echo "No repository gave a verdict." >"$out/report.md"
fi

base="$root/accept/results/$baseline/summary.json"
{
  echo "# vxaccept on GitHub-hosted runners"
  echo
  echo "Run: $run_url. vxc \`$ACCEPT_VXC_COMMIT\`, release \`$(jq -r .tag "$tools/META.json")\`, $(jq length "$out/runs.json") repositories.${started:+ Started $started, aggregated $(date -u +%Y-%m-%dT%H:%M:%SZ) ($(( ($(date -u +%s) - $(date -u -d "$started" +%s)) / 60 )) min wall).}"
  echo
  echo "Live sides run sequentially. Reused golangci-lint timings and memory belong to the source run. Use \`vxaccept-bench.yml\` for speed and memory measurements."
  echo
  if [ "$(jq '[.[] | select(.ranOn == "local")] | length' "$out/runs.json")" -gt 0 ]; then
    echo "Ran locally with the same release and golangci-lint binary, not on a runner: $(jq -r '[.[] | select(.ranOn == "local") | .repo] | join(", ")' "$out/runs.json")."
    echo
  fi
  echo "## Headline"
  echo
  echo "| Path | Identical | Known | Different | Failed |"
  echo "| --- | --- | --- | --- | --- |"
  jq -r '.headline[]? | "| \(.path) | \(.identical) | \(.known // 0) | \(.different) | \(.failed) |"' "$out/summary.json"
  echo
  echo "## Classes"
  echo
  echo "| Class | Repositories |"
  echo "| --- | --- |"
  jq -r 'group_by(.class) | map({c: .[0].class, n: length}) | sort_by(-.n)[] | "| \(.c) | \(.n) |"' "$out/runs.json"
  echo
  echo "## Robustness per tool"
  echo
  echo "How each live side ended on each repository, whatever the verdict. Reused sides are excluded."
  echo
  echo "| Tool | ok | crash | timeout | OOM | environment |"
  echo "| --- | --- | --- | --- | --- | --- |"
  jq -r '["golangci", "vxc-readthrough", "vxc-migrate"][] as $t
    | [.[] | select(.sides[$t].reused == null) | (.sides[$t].class // "environment")] as $c
    | "| \($t) | \([$c[] | select(. == "ok")] | length) | \([$c[] | select(. == "crash")] | length) | \([$c[] | select(. == "timeout")] | length) | \([$c[] | select(. == "OOM")] | length) | \([$c[] | select(. == "environment")] | length) |"' "$out/runs.json"
  echo
  echo "## One tool completes, the other fails"
  echo
  echo "| Repository | golangci-lint | vxc side | vxc | Who completes | Reason of the failing side |"
  echo "| --- | --- | --- | --- | --- | --- |"
  jq -r '.[] as $r | ["vxc-readthrough", "vxc-migrate"][] as $p
    | ($r.sides.golangci // {class: "environment", reason: "did not run"}) as $g
    | ($r.sides[$p] // {class: "environment", reason: "did not run"}) as $v
    | select(($g.class == "ok") != ($v.class == "ok"))
    | "| \($r.repo) | \(if $g.reused then "ok (reused)" else $g.class end) | \($p) | \($v.class) | \(if $g.class == "ok" then "golangci-lint only" else "vxc only" end) | \((if $g.class == "ok" then $v.reason else $g.reason end) // "" | gsub("\\|"; "/") | .[:200]) |"' "$out/runs.json"
  if [ -f "$base" ]; then
    echo
    echo "## Against local \`$baseline\`"
    echo
    echo "A verdict is \`failed\` when the comparison has a failed side; \`known\` counts as \`identical\` here, because the local run is older than the known verdict. Only the cells that differ are listed."
    echo
    echo "| Repository | Path | Local | Actions | Class | Reason |"
    echo "| --- | --- | --- | --- | --- | --- |"
    jq -rn --slurpfile b "$base" --slurpfile n "$out/summary.json" --slurpfile r "$out/runs.json" '
      def v: if .verdict == "known" then "identical" elif (.failed // []) | length > 0 then "failed" else .verdict end;
      ($b[0].repos // [] | map({key: "\(.repo) \(.path)", value: v}) | from_entries) as $local
      | ($n[0].repos // [] | map({key: "\(.repo) \(.path)", value: v}) | from_entries) as $gha
      | $r[0][] as $row
      | ["vxc-readthrough", "vxc-migrate"][] as $p
      | ($local["\($row.repo) \($p)"] // "not run") as $l
      | ($gha["\($row.repo) \($p)"] // (if $row.infraFailed then "infra-failed" else "none" end)) as $g
      | select($l != $g)
      | "| \($row.repo) | \($p) | \($l) | \($g) | \($row.class) | \(($row.reason // "") | gsub("\\|"; "/") | .[:200]) |"'
    echo
    jq -rn --slurpfile b "$base" --slurpfile n "$out/summary.json" --slurpfile r "$out/runs.json" '
      def v: if .verdict == "known" then "identical" elif (.failed // []) | length > 0 then "failed" else .verdict end;
      ($b[0].repos // [] | map({key: "\(.repo) \(.path)", value: v}) | from_entries) as $local
      | ($n[0].repos // [] | map({key: "\(.repo) \(.path)", value: v}) | from_entries) as $gha
      | [$r[0][] as $row | ["vxc-readthrough", "vxc-migrate"][] as $p
         | (($local["\($row.repo) \($p)"] // "not run") == ($gha["\($row.repo) \($p)"] // "infra-failed"))] as $same
      | "Same verdict as local in \($same | map(select(.)) | length) of \($same | length) cells."'
  fi
  echo
  echo "## Every repository"
  echo
  echo "| Repository | vxc-readthrough | vxc-migrate | Class | Ran on | Sides (golangci / readthrough / migrate) | Cell wall (same runner, sequential: not a speed comparison) | Artifact |"
  echo "| --- | --- | --- | --- | --- | --- | --- | --- |"
  jq -r 'sort_by(.repo | ascii_downcase)[] | "| \(.repo) | \(.verdicts["vxc-readthrough"] // "-") | \(.verdicts["vxc-migrate"] // "-") | \(.class) | \(.ranOn // "actions") | \([.sides.golangci, .sides["vxc-readthrough"], .sides["vxc-migrate"]] | map(if .reused then "reused" else .class // "-" end) | join(" / ")) | \(if .wallS then "\(.wallS / 60 | floor)m\(.wallS % 60)s" else "-" end) | [\(.artifact)](\(.artifactUrl)) |"' "$out/runs.json"
} >"$out/vs-baseline.md"

jq '[.[] | select(.infraFailed)]' "$out/runs.json" >"$out/infra-failed.json"
if [ "$(jq length "$out/infra-failed.json")" -gt 0 ]; then
  {
    echo
    echo "## Infra-failed on GitHub-hosted runners"
    echo
    echo "These repositories gave no verdict on a runner (no false verdict is recorded for them):"
    echo
    jq -r '.[] | "- \(.repo): \(.class), \(.reason)"' "$out/infra-failed.json"
  } >>"$out/report.md"
fi
[ -n "${GITHUB_STEP_SUMMARY:-}" ] && cat "$out/vs-baseline.md" >>"$GITHUB_STEP_SUMMARY"
echo "aggregate: wrote $out"
if [ "$code" -ne 0 ]; then echo "aggregate: vxaccept exited $code, a repository has a difference no known or accepted cause explains" >&2; exit 1; fi

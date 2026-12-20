#!/usr/bin/env bash
# One cell of a vxaccept run (one repository), in steps so each side gets its own status and metrics:
#   cell.sh header <owner/name>        what ran where: release, commits, binary hashes, versions, runner
#   cell.sh side <side> <owner/name>   one side (golangci, vxc-readthrough or vxc-migrate) with `vxaccept side`
#   cell.sh compare <owner/name>       the comparisons, the verdict, the class, status.json, repro.sh, job summary
# Env: TOOLS (scripts/vxaccept/tools.sh output), TAG, OUT (artifact dir), BUDGET_MIN (whole cell, default 330), DEBUG.
# Exit: side always 0 unless the script itself breaks (its status is in its JSON); compare 0 when the cell gave a
# verdict (identical, known or real difference), 1 otherwise.
set -uo pipefail
[ -n "${DEBUG:-}" ] && set -x

mode=${1:?usage: $0 header|side <side>|compare <owner/name>}
shift
side_name=""
if [ "$mode" = side ]; then side_name=${1:?side name}; shift; fi
repo=${1:?owner/name}
slug=${repo//\//__}
tools=${TOOLS:?}; tag=${TAG:?}; budget=${BUDGET_MIN:-330}
root=$tools/root/vxc
release_repo=${RELEASE_REPO:-${GITHUB_REPOSITORY:-versatile-labs/acceptance}}
scripts_sha=${GITHUB_SHA:-main}
out=${OUT:?}/$slug
mkdir -p "$out/out" "$out/logs" "$out/sides"
sides=(golangci vxc-readthrough vxc-migrate)

vxc_commit=$(jq -r .commit "$tools/META.json")
line=$(jq -c --arg r "$repo" 'select(.repo == $r)' "$root/accept/repos.jsonl")
[ -n "$line" ] || { echo "cell: $repo is not in accept/repos.jsonl of $tag" >&2; exit 1; }
pin=$(jq -r .commit <<<"$line")
subdir=$(jq -r '.dir // ""' <<<"$line")

export ACCEPT_CACHE=${ACCEPT_CACHE:-${RUNNER_TEMP:-$PWD}/accept-cache}
export ACCEPT_VXC_BIN=$tools ACCEPT_VXC_COMMIT=$vxc_commit ACCEPT_GOLANGCI=$tools/golangci-lint
export PATH=$tools:$PATH
envline="ACCEPT_CACHE=$ACCEPT_CACHE ACCEPT_VXC_BIN=$tools ACCEPT_VXC_COMMIT=$vxc_commit ACCEPT_GOLANGCI=$tools/golangci-lint"
start_file=$out/.start
[ -f "$start_file" ] || date +%s >"$start_file"

summary() { [ -n "${GITHUB_STEP_SUMMARY:-}" ] && cat >>"$GITHUB_STEP_SUMMARY"; return 0; }
dmesg_lines() { (sudo -n dmesg 2>/dev/null || true) | wc -l; }
dmesg_since() {
  if sudo -n true 2>/dev/null; then sudo -n dmesg -T | tail -n +"$(($1 + 1))"; else echo "dmesg: not readable without sudo on this machine"; fi
}
c_header_re="fatal error: [^ ]+\.h: No such file or directory|Package '?[^ ]+'? was not found in the pkg-config search path|pkg-config: exec: \"pkg-config\": executable file not found"
env_re="no space left on device|go: [^ ]+ requires go >= ?[0-9.]+[^ ]*|dial tcp [^ ]+: [^;]+|TLS handshake timeout"
crash_re="^(panic: |fatal error: |runtime: |SIGSEGV|unexpected fault address)"

cmd_header() {
  {
    echo "== vxaccept $repo"
    echo "release:        $tag ($release_repo)"
    echo "vxc commit:     $vxc_commit"
    echo "repository:     $repo @ $pin${subdir:+ (module dir $subdir)}"
    for s in "${sides[@]}"; do echo "command $s: $envline ACCEPT_SIDE=$s $tools/vxaccept side -root $root $repo"; done
    echo "compare:        $tools/vxaccept compare -root $root <golangci.json> <vxc side.json>"
    echo "budget:         ${budget} min for the cell"
    echo "== SHA256SUMS"; cat "$tools/SHA256SUMS"
    for b in vxc vxc-typed; do
      echo "== go version -m $b"; go version -m "$tools/$b" | grep -E '^\S|vcs\.|-trimpath|CGO_ENABLED'
    done
    echo "== golangci-lint"; "$tools/golangci-lint" version
    echo "golangci-lint build: $(go version "$tools/golangci-lint" | cut -d' ' -f2-) sha256 $(sha256sum "$tools/golangci-lint" | cut -d' ' -f1)"
    echo "== go"; go version; go env
    echo "== runner"
    echo "os: $(. /etc/os-release && echo "$PRETTY_NAME") image: ${ImageOS:-?} ${ImageVersion:-?} kernel: $(uname -r)"
    echo "cpus: $(nproc) $(lscpu | sed -n 's/^Model name: *//p')"
    free -m | head -2
    df -h / "${RUNNER_TEMP:-/}" | uniq
  } 2>&1 | tee "$out/header.txt"
}

lookup_golangci() {
  local inputs="$out/sides/golangci.inputs.json" code
  ACCEPT_SIDE=golangci timeout --signal=INT --kill-after=30 10m "$tools/vxaccept" inputs -root "$root" "$repo" \
    >"$inputs" 2>"$out/sides/golangci.inputs.stderr"
  code=$?
  if [ "$code" != 0 ]; then
    jq -nc --arg reason "vxaccept inputs exited $code" '{status:"miss", reason:$reason}'
    return
  fi
  python3 "$reuse_script" lookup "$inputs" "$repo" --commit "$pin" --tools "$tools" --cell "$out" \
    --native "$native" --audit-seed "${GITHUB_RUN_ID:-local}" \
    --mode "$PARITY_REUSE" --audit-pct "${PARITY_REUSE_AUDIT_PCT:-10}" --stored "$1"
}

cmd_side() {
  local s=$side_name after=0 found=false x
  for x in "${sides[@]}"; do
    $found && after=$((after + 1))
    [ "$x" = "$s" ] && found=true
  done
  $found || { echo "cell: unknown side $s" >&2; exit 1; }
  local elapsed=$(( ($(date +%s) - $(cat "$start_file")) / 60 ))
  local cap=$(( budget - elapsed - 20 * after ))
  [ "$cap" -gt 180 ] && cap=180
  [ "$cap" -lt 10 ] && cap=10
  local json="$ACCEPT_CACHE/out/$slug/$s.json"
  rm -f "$json" "$out/out/$s.json" "$out/sides/$s.status.json"
  local lookup="" action="" reuse_script stored="$json.stored" note=""
  local native=""
  if [ "$s" = golangci ]; then
    native=$(python3 "$(dirname "${BASH_SOURCE[0]}")/native.py") || native=""
  fi
  if [[ "$s" == golangci && ( ${PARITY_REUSE:-} == on || ${PARITY_REUSE:-} == verify ) ]]; then
    reuse_script="$(dirname "${BASH_SOURCE[0]}")/parity_reuse.py"
    lookup=$(lookup_golangci "$stored") || lookup='{"status":"miss","reason":"lookup failed"}'
    action=$(jq -r '.action // ""' <<<"$lookup")
    if [ "$action" = reuse ]; then
      if mv "$stored" "$json" && cp "$json" "$out/out/$s.json" && jq -e '.ci' "$json" >"$out/sides/$s.status.json"; then
        note="$s reused from run $(jq -r .source.fromRun <<<"$lookup")"
        echo "cell: $note"
        echo "#### $note" | summary
        return 0
      fi
      rm -f "$json" "$out/out/$s.json" "$out/sides/$s.status.json"
      lookup='{"status":"miss","reason":"could not install stored side"}'
      action=""
    fi
    note="Reuse lookup: $(jq -r '.status + " (" + .reason + ")"' <<<"$lookup")"
    echo "cell: $note"
  fi
  local d0; d0=$(dmesg_lines)
  local t0; t0=$(date +%s)
  echo "cell: $s on $repo, budget ${cap} min: $envline ACCEPT_SIDE=$s vxaccept side -root $root $repo"
  ACCEPT_SIDE=$s timeout --signal=INT --kill-after=120 "${cap}m" "$tools/vxaccept" side -root "$root" "$repo" \
    > >(tee "$out/sides/$s.stdout") 2> >(tee "$out/sides/$s.stderr" >&2)
  local code=$?
  local wall=$(( $(date +%s) - t0 ))
  sleep 1
  cp -a "$ACCEPT_CACHE/logs/$slug/." "$out/logs/" 2>/dev/null || true
  dmesg_since "$d0" >"$out/sides/$s.dmesg.txt"
  grep -iE 'out of memory|oom-kill|oom_reaper|killed process' "$out/sides/$s.dmesg.txt" >"$out/sides/$s.oom.txt" || true
  if [ "$s" = vxc-migrate ]; then
    local yml="$ACCEPT_CACHE/work/$slug/vxc-migrate/tree${subdir:+/$subdir}/vxc.yml"
    [ -f "$yml" ] && cp "$yml" "$out/vxc.yml"
  fi

  local class=ok reason="" steps_tsv="$out/sides/$s.steps.tsv" logs
  printf 'side\tstep\texit\twall_ms\tcpu_ms\tmax_rss_kib\ttree_rss_kib\terror\n' >"$steps_tsv"
  [ -f "$json" ] && jq -r '.side as $s | .steps[]? | [$s, .name, .exit, .wallMs, .cpuMs, .maxRssKiB, .treeRssKiB, (.error // "")] | @tsv' "$json" >>"$steps_tsv"
  [ -f "$json" ] && jq -r '(.lint.errors // [])[]' "$json" >"$out/sides/$s.errors.txt"
  touch "$out/sides/$s.errors.txt"
  logs=$(cat "$out/logs/$s"-*.log "$out/sides/$s.stderr" "$out/sides/$s.errors.txt" 2>/dev/null)
  local step_timeout step_killed m
  step_timeout=$(awk -F'\t' 'NR > 1 && $3 == -1 && $4 >= 5390000 { print $2; exit }' "$steps_tsv")
  step_killed=$(awk -F'\t' 'NR > 1 && ($3 == -1 || $3 == 137) { print $2; exit }' "$steps_tsv")
  if [ "$code" = 124 ] || [ "$code" = 137 ]; then
    class=timeout; reason="did not finish within ${cap} min"
  elif [ -n "$step_timeout" ]; then
    class=timeout; reason="step $step_timeout hit the harness's 90 min step limit"
  elif [ -s "$out/sides/$s.oom.txt" ]; then
    class=OOM; reason="kernel OOM killer: $(head -1 "$out/sides/$s.oom.txt" | cut -c1-200)"
  elif [ -n "$step_killed" ]; then
    class=OOM; reason="step $step_killed was killed by a signal with no timeout (no OOM line in dmesg)"
  elif [ "$code" = 0 ]; then
    class=ok
  elif m=$(grep -oE "$c_header_re" <<<"$logs" | sort -u | head -3 | paste -sd';' -) && [ -n "$m" ]; then
    class=environment; reason="missing C header: $m"
  elif m=$(grep -oE "$env_re" <<<"$logs" | sort -u | head -3 | paste -sd';' -) && [ -n "$m" ]; then
    class=environment; reason=$m
  elif [ "$code" = 2 ] || [ ! -f "$json" ]; then
    class=environment; reason="vxaccept side exited $code: $(grep -v '^$' "$out/sides/$s.stderr" | tail -1 | cut -c1-300)"
  elif m=$(cat "$out/logs/$s"-*.log 2>/dev/null | grep -E "$crash_re" | head -2 | paste -sd';' -) && [ -n "$m" ]; then
    class=crash; reason=$m
  else
    class=crash; reason=$(grep -m1 'failed:' "$out/sides/$s.stderr" | sed 's/^vxaccept: //' | cut -c1-300)
  fi

  local metrics='{"cpuMs": null, "peakRssKiB": null, "findings": null, "lintExit": null}'
  if [ -f "$json" ]; then
    metrics=$(jq -ec '{cpuMs: ([.steps[]?.cpuMs // 0] | add // 0), peakRssKiB: ([.steps[]? | (.treeRssKiB // .maxRssKiB // 0)] | max // 0),
      findings: (.lint.findings | length), formatterFindings: (.lint.formatterFindings | length), fmtChanged: (.fmt.changed | length), lintExit: .lint.exit}' "$json") || metrics='{}'
  fi
  local ci next
  ci=$(jq -nc --arg side "$s" --argjson exit "$code" --arg class "$class" --arg reason "$reason" --argjson wall "$wall" \
    --argjson budget "$cap" --argjson m "$metrics" '{side: $side, exit: $exit, class: $class, reason: $reason, wallS: $wall, budgetMin: $budget} + $m')
  if [ "$s" = golangci ] && next=$(jq -ec --arg native "$native" '. + {native: $native}' <<<"$ci"); then
    ci=$next
  fi
  if [ -n "$lookup" ]; then
    local verification='{}'
    if [ "$action" = verify ] || [ "$action" = audit ]; then
      verification=$(python3 "$reuse_script" verify "$json" "$stored" "$(jq -c .source <<<"$lookup")" "$class") ||
        verification='{"verificationError":"comparison failed"}'
      if jq -e '.verified == "equal"' <<<"$verification" >/dev/null; then
        note="golangci-lint reuse verified: equal"
      else
        note="golangci-lint reuse $action for $repo: $(jq -r '.verificationError // ("verified: differs in " + (.difference.fields | join(", ")))' <<<"$verification")"
        echo "::error::$note"
        note="**Error** $note"
      fi
    fi
    if next=$(jq -ec --argjson lookup "$lookup" --argjson verification "$verification" \
      '. + {lookup: $lookup} + $verification + (if $lookup.action == "audit" then {audited:true} else {} end)' <<<"$ci"); then
      ci=$next
    fi
  fi
  echo "$ci" | jq . >"$out/sides/$s.status.json"
  if [ -f "$json" ]; then
    jq --argjson ci "$ci" '. + {ci: $ci}
      | if .side == "golangci" and (.lint | has("presets") | not) then .lint.presets = [] else . end' "$json" >"$out/out/$s.json"
  fi

  {
    echo "#### $s: $class"
    echo
    [ -n "$note" ] && echo "$note" && echo
    echo "| Exit | Wall (same runner, sequential: not a speed comparison) | CPU (same runner, sequential: not a speed comparison) | Peak RSS (same runner, sequential: not a speed comparison) | Findings | Lint exit |"
    echo "| --- | --- | --- | --- | --- | --- |"
    jq -r '"| \(.exit) | \(.wallS)s | \(if .cpuMs then "\(.cpuMs / 1000 | floor)s" else "-" end) | \(if .peakRssKiB then "\(.peakRssKiB / 1024 | floor) MiB" else "-" end) | \(.findings // "-") | \(.lintExit // "-") |"' <<<"$ci"
    [ -n "$reason" ] && echo && echo "Reason: $reason"
    echo
  } | summary
  echo "cell: $s class=$class exit=$code wall=${wall}s${reason:+ reason=$reason}"
  return 0
}

cmd_compare() {
  local p f code=0
  declare -A verdict
  for p in vxc-readthrough vxc-migrate; do
    verdict[$p]=none
    if [ -f "$out/out/golangci.json" ] && [ -f "$out/out/$p.json" ]; then
      "$tools/vxaccept" compare -root "$root" "$out/out/golangci.json" "$out/out/$p.json" >"$out/out/comparison-$p.json" 2>"$out/sides/compare-$p.stderr"
      code=$?
      if [ "$code" -le 1 ]; then verdict[$p]=$(jq -r .verdict "$out/out/comparison-$p.json"); else rm -f "$out/out/comparison-$p.json"; fi
    fi
  done
  local v_read=${verdict[vxc-readthrough]} v_mig=${verdict[vxc-migrate]}
  local wall=$(( $(date +%s) - $(cat "$start_file") ))
  local sc='{}'
  for p in "${sides[@]}"; do
    f="$out/sides/$p.status.json"
    if [ -f "$f" ]; then sc=$(jq -c --arg p "$p" --slurpfile s "$f" '. + {($p): $s[0]}' <<<"$sc")
    else sc=$(jq -c --arg p "$p" '. + {($p): {side: $p, class: "environment", reason: "the side step did not run"}}' <<<"$sc"); fi
  done
  cat "$out"/sides/*.oom.txt >"$out/oom.txt" 2>/dev/null || true
  cat "$out"/sides/*.steps.tsv 2>/dev/null | awk 'NR == 1 || !/^side\t/' >"$out/steps.tsv"
  cat "$out"/sides/*.errors.txt >"$out/errors.txt" 2>/dev/null || true

  local class reason="" m worst
  worst=$(jq -r '[.[] | .class] | if index("timeout") then "timeout" elif index("OOM") then "OOM" else "" end' <<<"$sc")
  if [ -n "$worst" ]; then
    class=$worst; reason=$(jq -r --arg c "$worst" '[.[] | select(.class == $c) | "\(.side): \(.reason)"] | join("; ")' <<<"$sc")
  elif [ "$v_read" = none ] || [ "$v_mig" = none ]; then
    class=environment; reason=$(jq -r '[.[] | select(.class != "ok") | "\(.side): \(.reason)"] | join("; ")' <<<"$sc")
    [ -n "$reason" ] || reason="no comparison"
  elif [ "$v_read" = identical ] && [ "$v_mig" = identical ]; then
    class=identical
  elif [ "$v_read" != different ] && [ "$v_mig" != different ]; then
    class=known
    reason=$(jq -r '"\(.path): " + ([.differences[] | select(.class == "known")] | length | tostring) + " known"' "$out"/out/comparison-*.json 2>/dev/null | paste -sd';' -)
  elif m=$(jq -r '[.[] | select(.reason | test("missing C header")) | "\(.side): \(.reason)"] | join("; ")' <<<"$sc") && [ -n "$m" ]; then
    class="missing C header"; reason=$m
  elif m=$(jq -r '[.[] | select(.class == "environment") | "\(.side): \(.reason)"] | join("; ")' <<<"$sc") && [ -n "$m" ]; then
    class=environment; reason=$m
  elif m=$(jq -r '[.[] | select(.class == "crash") | "\(.side): \(.reason)"] | join("; ")' <<<"$sc") && [ -n "$m" ]; then
    class="tool crash"; reason=$m
  else
    class="real difference"
    reason=$(jq -r '"\(.path): " + ([.classes | to_entries[] | select(.key != "known") | "\(.key) \(.value)"] | join(", "))' "$out"/out/comparison-*.json 2>/dev/null | paste -sd';' -)
  fi
  local infra=false
  case "$class" in timeout|OOM) infra=true ;; environment) { [ "$v_read" = none ] || [ "$v_mig" = none ]; } && infra=true ;; esac

  jq -n --arg repo "$repo" --arg slug "$slug" --arg commit "$pin" --arg vxc "$vxc_commit" --arg tag "$tag" \
    --arg class "$class" --arg reason "$reason" --argjson infra "$infra" --argjson wall "$wall" \
    --arg read "$v_read" --arg mig "$v_mig" --argjson sides "$sc" --arg ranOn "${RAN_ON:-$([ -n "${GITHUB_ACTIONS:-}" ] && echo actions || echo local)}" \
    '{repo: $repo, slug: $slug, commit: $commit, vxcCommit: $vxc, tag: $tag, class: $class, reason: $reason,
      infraFailed: $infra, ranOn: $ranOn, wallS: $wall, verdicts: {"vxc-readthrough": $read, "vxc-migrate": $mig}, sides: $sides}' >"$out/status.json"

  source "$(dirname "$0")/versions.env" || return 1
  cat >"$out/repro.sh" <<REPRO
#!/usr/bin/env bash
# Reruns this cell locally: $repo @ $pin with the tools of $tag (vxc $vxc_commit), golangci-lint $golangci_version, Go $go_version.
# Usage: bash repro.sh [work dir] [golangci|vxc-readthrough|vxc-migrate]   (no side: all three and the comparisons)
# linux/amd64; needs curl, jq, git and Go $go_version on PATH.
set -euo pipefail
dir=\$(mkdir -p "\${1:-vxaccept-repro-$slug}" && cd "\${1:-vxaccept-repro-$slug}" && pwd)
side=\${2:-}
[ "\$(go env GOVERSION)" = go$go_version ] || echo "repro: warning: go is \$(go env GOVERSION), the job used go$go_version" >&2
for f in tools.sh golangci.sh versions.env; do
  curl -fsSL "https://raw.githubusercontent.com/$release_repo/$scripts_sha/scripts/vxaccept/\$f" -o "\$dir/\$f"
done
chmod +x "\$dir/golangci.sh"
bash "\$dir/tools.sh" "$release_repo" "$tag" "\$dir/tools"
export ACCEPT_CACHE="\$dir/cache" ACCEPT_VXC_BIN="\$dir/tools" ACCEPT_VXC_COMMIT=$vxc_commit ACCEPT_GOLANGCI="\$dir/tools/golangci-lint"
export PATH="\$dir/tools:\$PATH"
if [ -n "\$side" ]; then
  ACCEPT_SIDE="\$side" "\$dir/tools/vxaccept" side -root "\$dir/tools/root/vxc" "$repo"
else
  "\$dir/tools/vxaccept" one -root "\$dir/tools/root/vxc" "$repo"
fi
echo "repro: outputs in \$ACCEPT_CACHE/out/$slug, logs in \$ACCEPT_CACHE/logs/$slug"
REPRO
  chmod +x "$out/repro.sh"

  {
    echo "### $repo: $class"
    echo
    echo "| Side | Class | Exit | Wall (same runner, sequential: not a speed comparison) | CPU (same runner, sequential: not a speed comparison) | Peak RSS (same runner, sequential: not a speed comparison) | Findings |"
    echo "| --- | --- | --- | --- | --- | --- | --- |"
    jq -r '.[] | "| \(.side) | \(.class) | \(.exit // "-") | \(if .wallS then "\(.wallS)s" else "-" end) | \(if .cpuMs then "\(.cpuMs / 1000 | floor)s" else "-" end) | \(if .peakRssKiB then "\(.peakRssKiB / 1024 | floor) MiB" else "-" end) | \(.findings // "-") |"' <<<"$sc"
    echo
    echo "| Path | Verdict |"
    echo "| --- | --- |"
    echo "| vxc-readthrough | $v_read |"
    echo "| vxc-migrate | $v_mig |"
    echo
    echo "- vxc \`${vxc_commit:0:12}\` from \`$tag\`, repository at \`${pin:0:12}\`, cell wall ${wall}s (same runner, sequential: not a speed comparison; use \`vxaccept-bench.yml\` for speed and memory)"
    [ -n "$reason" ] && echo "- reason: $reason"
    for p in vxc-readthrough vxc-migrate; do
      f="$out/out/comparison-$p.json"
      [ -f "$f" ] || continue
      local top
      top=$(jq -r '[.differences[]? | select(.class != "known")][:5][] | "  - `\(.class)` \(.file // "")\(if .finding then " \(.finding.linter): \(.finding.message | .[:140])" else "" end)\(if .detail then " \(.detail | .[:140])" else "" end)"' "$f")
      [ -n "$top" ] && { echo "- top differences, $p:"; echo "$top"; }
    done
    echo "- repro: download the artifact \`vxaccept-$slug\`, then \`bash $slug/repro.sh work [side]\`"
  } | summary

  if [ -n "${DEBUG:-}" ]; then
    for f in "$out"/logs/*.log; do echo "::group::$(basename "$f")"; cat "$f"; echo "::endgroup::"; done
  fi
  rm -f "$start_file"
  echo "cell: $repo class=$class readthrough=$v_read migrate=$v_mig wall=${wall}s${reason:+ reason=$reason}"
  case "$class" in identical|known|"real difference") return 0 ;; *) return 1 ;; esac
}

case "$mode" in
  header) cmd_header ;;
  side) cmd_side ;;
  compare) cmd_compare ;;
  *) echo "usage: $0 header|side <side>|compare <owner/name>" >&2; exit 2 ;;
esac

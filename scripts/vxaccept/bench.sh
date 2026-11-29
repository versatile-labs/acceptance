#!/usr/bin/env bash
# Measures one repository x one tool x one run (cold and warm) in complete isolation.
# Usage: scripts/vxaccept/bench.sh <owner/name> <golangci|vxc> <run_num> <main|aa>
# Env:
#   TOOLS             scripts/vxaccept/tools.sh output dir
#   TAG               release tag (vxaccept-<shortsha>)
#   OUT               artifact output directory
#   WORK_ROOT         scratch workspace root (default: $RUNNER_TEMP/vxbench-work)
#   RUNNER_LABEL      runner label recorded in record.json (default: ubuntu-latest)
#   PHASE_TIMEOUT_MIN timeout per measured lint run in minutes (default: 150)
#   DEBUG             set non-empty to trace
set -uo pipefail
[ -n "${DEBUG:-}" ] && set -x

repo=${1:?usage: $0 <owner/name> <golangci|vxc> <run_num> <main|aa>}
tool=${2:?tool must be golangci or vxc}
run_num=${3:?run number}
slot=${4:-main}

case "$tool" in
  golangci|vxc) ;;
  *) echo "bench: unknown tool: $tool" >&2; exit 2 ;;
esac
case "$slot" in
  main|aa) ;;
  *) echo "bench: unknown slot: $slot" >&2; exit 2 ;;
esac

tools=${TOOLS:?set TOOLS}
tag=${TAG:?set TAG}
out=${OUT:?set OUT}
work_root=${WORK_ROOT:-${RUNNER_TEMP:?set RUNNER_TEMP or WORK_ROOT}/vxbench-work}
runner_label=${RUNNER_LABEL:-ubuntu-latest}
timeout_min=${PHASE_TIMEOUT_MIN:-150}
slug=${repo//\//__}
root=$tools/root/vxc

mkdir -p "$out" "$work_root"

# Ensure GNU /usr/bin/time is installed.
if [ ! -x /usr/bin/time ]; then
  echo "bench: installing GNU time"
  sudo apt-get update -qq && sudo apt-get install -y -qq time
fi
[ -x /usr/bin/time ] || { echo "bench: /usr/bin/time not available" >&2; exit 1; }

vxc_commit=$(jq -r .commit "$tools/META.json")
line=$(jq -c --arg r "$repo" 'select(.repo == $r)' "$root/accept/repos.jsonl")
[ -n "$line" ] || { echo "bench: $repo not found in accept/repos.jsonl of $tag" >&2; exit 1; }

commit=$(jq -r .commit <<<"$line")
subdir=$(jq -r '.dir // ""' <<<"$line")
config=$(jq -r '.config // "none"' <<<"$line")
config_ver=$(jq -r '.configVersion // "none"' <<<"$line")
env_json=$(jq -c '.env // {}' <<<"$line")

export PATH="$tools:$PATH"

# Record machine info before doing anything heavy.
cpu_model=$(lscpu 2>/dev/null | sed -n 's/^Model name: *//p' | head -1)
if [ -z "$cpu_model" ]; then
  cpu_model=$(awk -F': *' '/^model name/ { print $2; exit }' /proc/cpuinfo 2>/dev/null || echo "unknown")
fi
vcpus=$(nproc)
ram_mib=$(awk '/^MemTotal:/ { printf "%d", $2/1024 }' /proc/meminfo)
os_pretty=$(. /etc/os-release 2>/dev/null && echo "${PRETTY_NAME:-unknown}" || echo "unknown")
kernel=$(uname -r)
runner_go=$(go version)
golangci_ver=$("$tools/golangci-lint" version 2>&1 | head -1)
vxlint_sha=$(sha256sum "$tools/vxlint" | cut -d' ' -f1)
golangci_sha=$(sha256sum "$tools/golangci-lint" | cut -d' ' -f1)

{
  echo "== vxaccept-bench $repo tool=$tool run=$run_num slot=$slot"
  echo "release:        $tag"
  echo "vxc commit:     $vxc_commit"
  echo "repository:     $repo @ $commit${subdir:+ (dir $subdir)}"
  echo "config:         $config (version $config_ver)"
  echo "repo env:       $env_json"
  echo "runner label:   $runner_label"
  echo "os:             $os_pretty | image: ${ImageOS:-?} ${ImageVersion:-?} | kernel: $kernel"
  echo "cpu:            $vcpus x $cpu_model"
  echo "ram:            ${ram_mib} MiB"
  echo "go (runner):    $runner_go"
  echo "golangci-lint:  $golangci_ver (sha256 $golangci_sha)"
  echo "vxlint sha256:  $vxlint_sha"
  df -h / "$work_root" | uniq
} 2>&1 | tee "$out/header.txt"

# Clone at pinned commit (outside timing).
tree="$work_root/repo"
rm -rf "$tree"
t_clone0=$(date +%s)
clone_ok=0
for attempt in 1 2 3; do
  rm -rf "$tree"
  mkdir -p "$tree"
  if git init -q "$tree" \
    && git -C "$tree" remote add origin "https://github.com/$repo.git" \
    && git -C "$tree" fetch -q --depth 1 origin "$commit" \
    && git -C "$tree" checkout -q --detach FETCH_HEAD; then
    clone_ok=1
    break
  fi
  echo "bench: shallow fetch attempt $attempt failed, trying blobless clone" >&2
  rm -rf "$tree"
  if git clone -q --filter=blob:none --no-checkout "https://github.com/$repo.git" "$tree" \
    && git -C "$tree" checkout -q --detach "$commit"; then
    clone_ok=1
    break
  fi
  sleep 5
done
[ "$clone_ok" = 1 ] || { echo "bench: failed to clone $repo @ $commit" >&2; exit 1; }
head_sha=$(git -C "$tree" rev-parse HEAD)
[ "$head_sha" = "$commit" ] || { echo "bench: checked out $head_sha, expected $commit" >&2; exit 1; }
clone_wall=$(( $(date +%s) - t_clone0 ))

workdir="$tree${subdir:+/$subdir}"
[ -d "$workdir" ] || { echo "bench: workdir $workdir does not exist" >&2; exit 1; }

# Apply repository-specific env overrides identically on both sides.
while IFS=$'\t' read -r k v; do
  [ -n "$k" ] || continue
  export "$k=$v"
done < <(jq -r 'to_entries[] | [.key, (.value | tostring)] | @tsv' <<<"$env_json")

# Isolate GOPATH / GOMODCACHE and pre-download modules & any GOTOOLCHAIN outside timing.
export GOPATH="$work_root/gopath"
export GOMODCACHE="$work_root/gomodcache"
pre_cache="$work_root/pre-cache"
rm -rf "$pre_cache"
mkdir -p "$GOPATH" "$GOMODCACHE" "$pre_cache/gocache" "$pre_cache/golangci" "$pre_cache/xdg" "$pre_cache/tmp"
export GOCACHE="$pre_cache/gocache"
export GOLANGCI_LINT_CACHE="$pre_cache/golangci"
export XDG_CACHE_HOME="$pre_cache/xdg"
export TMPDIR="$pre_cache/tmp"

effective_go=$(cd "$workdir" && go version)
echo "bench: effective go: $effective_go" | tee -a "$out/header.txt"

t_mod0=$(date +%s)
mod_exit=0
if [ -f "$workdir/go.mod" ] || [ -f "$workdir/go.work" ]; then
  for attempt in 1 2 3; do
    if (cd "$workdir" && go mod download) >"$out/mod-download.log" 2>&1; then
      mod_exit=0
      break
    else
      mod_exit=$?
      echo "bench: go mod download attempt $attempt exited $mod_exit" >&2
      sleep 5
    fi
  done
fi
mod_wall=$(( $(date +%s) - t_mod0 ))
echo "bench: go mod download exit=$mod_exit wall=${mod_wall}s"

# Migrate v1 config on golangci side outside timing (same setup as parity).
migrate_exit=0
if [ "$tool" = golangci ] && [ "$config" != none ] && [ "$config_ver" = 1 ]; then
  if (cd "$workdir" && golangci-lint migrate --skip-validation -c "$config") >"$out/migrate.log" 2>&1; then
    migrate_exit=0
  else
    migrate_exit=$?
    echo "bench: golangci-lint migrate exited $migrate_exit" >&2
  fi
fi

# Wipe pre-download caches and create completely empty caches for the cold run.
rm -rf "$pre_cache"
bench_cache="$work_root/bench-cache"
bench_tmp="$work_root/bench-tmp"
rm -rf "$bench_cache" "$bench_tmp"
mkdir -p "$bench_cache/gocache" "$bench_cache/golangci" "$bench_cache/xdg" "$bench_tmp"

export GOCACHE="$bench_cache/gocache"
export GOLANGCI_LINT_CACHE="$bench_cache/golangci"
export XDG_CACHE_HOME="$bench_cache/xdg"
export TMPDIR="$bench_tmp"

# Assert all measured caches start empty.
for d in "$GOCACHE" "$GOLANGCI_LINT_CACHE" "$XDG_CACHE_HOME"; do
  if [ -n "$(ls -A "$d")" ]; then
    echo "bench: cache dir $d is not empty before cold run" >&2
    exit 1
  fi
done

dmesg_lines() { (sudo -n dmesg 2>/dev/null || true) | wc -l; }
dmesg_since() {
  if sudo -n true 2>/dev/null; then
    sudo -n dmesg -T | tail -n +"$(($1 + 1))"
  else
    true
  fi
}

run_phase() {
  local phase=$1
  local raw_json="$work_root/${phase}.raw.json"
  local time_file="$out/${phase}.time"
  local stdout_file="$out/${phase}.stdout"
  local stderr_file="$out/${phase}.stderr"
  local dmesg_file="$out/${phase}.dmesg.txt"
  local oom_file="$out/${phase}.oom.txt"
  local metrics_file="$out/${phase}.metrics.json"

  rm -f "$raw_json" "$time_file" "$stdout_file" "$stderr_file" "$dmesg_file" "$oom_file" "$metrics_file"
  local d0; d0=$(dmesg_lines)
  local code=0

  if [ "$tool" = golangci ]; then
    local gl_args=(run)
    if [ "$config" = none ]; then
      gl_args+=(--no-config)
    else
      gl_args+=(-c "$config")
    fi
    gl_args+=(
      "--output.json.path=$raw_json"
      --show-stats=false
      --issues-exit-code=1
      --max-issues-per-linter=0
      --max-same-issues=0
      --timeout=0
      ./...
    )
    echo "bench: [$phase] golangci-lint ${gl_args[*]}"
    (cd "$workdir" && /usr/bin/time -v -o "$time_file" timeout --signal=INT --kill-after=120 "${timeout_min}m" golangci-lint "${gl_args[@]}") \
      >"$stdout_file" 2>"$stderr_file"
    code=$?
  else
    local vx_args=(-format json)
    if [ "$config" = none ]; then
      vx_args+=(-no-config)
    fi
    vx_args+=(
      -max-issues-per-linter=0
      -max-same-issues=0
      -timeout=0
      .
    )
    echo "bench: [$phase] vxlint ${vx_args[*]}"
    (cd "$workdir" && /usr/bin/time -v -o "$time_file" timeout --signal=INT --kill-after=120 "${timeout_min}m" vxlint "${vx_args[@]}") \
      >"$raw_json" 2>"$stderr_file"
    code=$?
    : >"$stdout_file"
  fi

  dmesg_since "$d0" >"$dmesg_file"
  grep -iE 'out of memory|oom-kill|oom_reaper|killed process' "$dmesg_file" >"$oom_file" || true
  local oom=false
  [ -s "$oom_file" ] && oom=true

  python3 - "$tool" "$code" "$oom" "$time_file" "$raw_json" "$metrics_file" <<'PY'
import hashlib
import json
import os
import re
import sys

tool, exit_str, oom_str, time_path, raw_path, out_path = sys.argv[1:7]
exit_code = int(exit_str)
oom = oom_str == "true"

FORMATTERS = {"gofmt", "gofumpt", "goimports", "gci", "golines"}

def parse_time(path):
    res = {"wallS": None, "userS": None, "sysS": None, "cpuS": None, "maxRssKiB": None, "rssMiB": None}
    if not os.path.exists(path):
        return res
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    m = re.search(r"User time \(seconds\):\s*([0-9.]+)", text)
    if m:
        res["userS"] = float(m.group(1))
    m = re.search(r"System time \(seconds\):\s*([0-9.]+)", text)
    if m:
        res["sysS"] = float(m.group(1))
    if res["userS"] is not None and res["sysS"] is not None:
        res["cpuS"] = round(res["userS"] + res["sysS"], 4)
    m = re.search(r"Elapsed \(wall clock\) time \(h:mm:ss or m:ss\):\s*([0-9:.]+)", text)
    if m:
        parts = m.group(1).split(":")
        if len(parts) == 2:
            res["wallS"] = round(int(parts[0]) * 60 + float(parts[1]), 4)
        elif len(parts) == 3:
            res["wallS"] = round(int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2]), 4)
    m = re.search(r"Maximum resident set size \(kbytes\):\s*([0-9]+)", text)
    if m:
        kib = int(m.group(1))
        res["maxRssKiB"] = kib
        res["rssMiB"] = round(kib / 1024.0, 2)
    return res

def parse_findings(path, tool_name):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return {"jsonValid": False, "findings": None, "formatterFindings": None, "totalFindings": None, "findingsSha256": None, "byLinter": {}}
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            data = json.load(f)
    except Exception:
        return {"jsonValid": False, "findings": None, "formatterFindings": None, "totalFindings": None, "findingsSha256": None, "byLinter": {}}

    items = []
    if tool_name == "golangci":
        if not isinstance(data, dict):
            return {"jsonValid": False, "findings": None, "formatterFindings": None, "totalFindings": None, "findingsSha256": None, "byLinter": {}}
        raw_issues = data.get("Issues") or []
        for iss in raw_issues:
            pos = iss.get("Pos") or {}
            linter = str(iss.get("FromLinter") or "")
            items.append((
                str(pos.get("Filename") or ""),
                int(pos.get("Line") or 0),
                int(pos.get("Column") or 0),
                linter,
                str(iss.get("Text") or ""),
            ))
    else:
        if data is None:
            raw_issues = []
        elif isinstance(data, list):
            raw_issues = data
        else:
            return {"jsonValid": False, "findings": None, "formatterFindings": None, "totalFindings": None, "findingsSha256": None, "byLinter": {}}
        for iss in raw_issues:
            rule = str(iss.get("rule") or "")
            items.append((
                str(iss.get("file") or ""),
                int(iss.get("line") or 0),
                int(iss.get("col") or 0),
                rule,
                str(iss.get("message") or ""),
            ))

    findings_n = 0
    fmt_n = 0
    by_linter = {}
    canonical = []
    for fn, ln, col, linter, msg in items:
        base = linter.split("/", 1)[0]
        if linter in FORMATTERS or base in FORMATTERS or (linter.startswith("fmt/") and linter[4:] in FORMATTERS):
            fmt_n += 1
        else:
            findings_n += 1
        by_linter[linter] = by_linter.get(linter, 0) + 1
        canonical.append(json.dumps([fn, ln, col, linter, msg], separators=(",", ":"), ensure_ascii=True))

    canonical.sort()
    h = hashlib.sha256("\n".join(canonical).encode("utf-8")).hexdigest()
    return {
        "jsonValid": True,
        "findings": findings_n,
        "formatterFindings": fmt_n,
        "totalFindings": findings_n + fmt_n,
        "findingsSha256": h,
        "byLinter": dict(sorted(by_linter.items())),
    }

tm = parse_time(time_path)
fm = parse_findings(raw_path, tool)

if exit_code in (124, 137):
    status = "timeout"
elif oom:
    status = "OOM"
elif exit_code in (0, 1) and fm["jsonValid"]:
    status = "ok"
else:
    status = "error"

out = {"exit": exit_code, "status": status, "oom": oom}
out.update(tm)
out.update(fm)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
    f.write("\n")
PY

  rm -f "$raw_json"
  echo "bench: [$phase] $(jq -c '{status, exit, wallS, cpuS, rssMiB, findings, formatterFindings}' "$metrics_file")"
}

# Cold run (empty GOCACHE, GOLANGCI_LINT_CACHE, XDG_CACHE_HOME).
run_phase cold

cold_status=$(jq -r .status "$out/cold.metrics.json")
if [ "$cold_status" = timeout ] || [ "$cold_status" = OOM ]; then
  jq -n --arg r "cold run status was $cold_status" \
    '{exit: null, status: "skipped", reason: $r, oom: false, wallS: null, userS: null, sysS: null, cpuS: null, maxRssKiB: null, rssMiB: null, jsonValid: false, findings: null, formatterFindings: null, totalFindings: null, findingsSha256: null, byLinter: {}}' \
    >"$out/warm.metrics.json"
else
  # Immediately repeat on THIS tool's own warm caches.
  run_phase warm
fi

run_url=""
if [ -n "${GITHUB_SERVER_URL:-}" ] && [ -n "${GITHUB_REPOSITORY:-}" ] && [ -n "${GITHUB_RUN_ID:-}" ]; then
  run_url="$GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID"
fi

jq -n \
  --arg repo "$repo" \
  --arg slug "$slug" \
  --arg commit "$commit" \
  --arg dir "$subdir" \
  --arg config "$config" \
  --arg configVer "$config_ver" \
  --argjson env "$env_json" \
  --arg tool "$tool" \
  --argjson run "$run_num" \
  --arg slot "$slot" \
  --arg tag "$tag" \
  --arg vxcCommit "$vxc_commit" \
  --arg goVersion "$effective_go" \
  --arg runnerGoVersion "$runner_go" \
  --arg golangciVersion "$golangci_ver" \
  --arg golangciSha "$golangci_sha" \
  --arg vxlintSha "$vxlint_sha" \
  --arg runnerLabel "$runner_label" \
  --arg cpuModel "$cpu_model" \
  --argjson vcpus "$vcpus" \
  --argjson ramMiB "$ram_mib" \
  --arg os "$os_pretty" \
  --arg imageOS "${ImageOS:-}" \
  --arg imageVersion "${ImageVersion:-}" \
  --arg kernel "$kernel" \
  --argjson cloneWallS "$clone_wall" \
  --argjson modExit "$mod_exit" \
  --argjson modWallS "$mod_wall" \
  --argjson migrateExit "$migrate_exit" \
  --arg runUrl "$run_url" \
  --slurpfile cold "$out/cold.metrics.json" \
  --slurpfile warm "$out/warm.metrics.json" \
  '{
    schema: "vxaccept-bench/record/1",
    repo: $repo,
    slug: $slug,
    commit: $commit,
    dir: $dir,
    config: $config,
    configVersion: $configVer,
    env: $env,
    tool: $tool,
    run: $run,
    slot: $slot,
    tag: $tag,
    vxcCommit: $vxcCommit,
    goVersion: $goVersion,
    runnerGoVersion: $runnerGoVersion,
    golangciVersion: $golangciVersion,
    golangciSha256: $golangciSha,
    vxlintSha256: $vxlintSha,
    machine: {
      runnerLabel: $runnerLabel,
      cpuModel: $cpuModel,
      vcpus: $vcpus,
      ramMiB: $ramMiB,
      os: $os,
      imageOS: $imageOS,
      imageVersion: $imageVersion,
      kernel: $kernel
    },
    prep: {
      cloneWallS: $cloneWallS,
      modDownloadExit: $modExit,
      modDownloadWallS: $modWallS,
      migrateExit: $migrateExit
    },
    cold: $cold[0],
    warm: $warm[0],
    coldWarmFindingsMatch: (
      $cold[0].jsonValid == true
      and $warm[0].jsonValid == true
      and $cold[0].findingsSha256 == $warm[0].findingsSha256
      and $cold[0].totalFindings == $warm[0].totalFindings
      and $cold[0].exit == $warm[0].exit
    ),
    runUrl: $runUrl
  }' >"$out/record.json"

if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  {
    echo "### $repo — $tool (run $run_num, $slot)"
    echo
    echo "CPU: \`$vcpus x $cpu_model\` | RAM: \`${ram_mib} MiB\` | Runner: \`$runner_label\` | Go: \`$effective_go\`"
    echo
    echo "| Phase | Status | Exit | Wall (s) | CPU (s) | Peak RSS (MiB) | Findings | Formatter |"
    echo "| --- | --- | --- | --- | --- | --- | --- | --- |"
    jq -r '["cold", "warm"][] as $p | .[$p] | "| \($p) | \(.status) | \(.exit // "-") | \(.wallS // "-") | \(.cpuS // "-") | \(.rssMiB // "-") | \(.findings // "-") | \(.formatterFindings // "-") |"' "$out/record.json"
    echo
  } >>"$GITHUB_STEP_SUMMARY"
fi

# Clean up heavy workspace so runner disk stays free.
rm -rf "$work_root"

#!/usr/bin/env bash
# Measures one repository x one tool x one run (cold, edit and noop) in complete isolation.
# Usage: scripts/vxaccept/bench.sh <owner/name> <golangci|vxc|staticcheck|govet|revive> <run_num> <main|aa>
# Env:
#   TOOLS             scripts/vxaccept/tools.sh output dir
#   TAG               release tag (vxaccept-<shortsha>)
#   OUT               artifact output directory
#   WORK_ROOT         scratch workspace root (default: $RUNNER_TEMP/vxbench-work)
#   RUNNER_LABEL      runner label recorded in record.json (default: ubuntu-latest)
#   PHASE_TIMEOUT_MIN timeout per measured lint run in minutes (default: 140)
#   TOOL_BUDGET_MIN   optional cap in minutes on the sum of this tool's timed phases
#   VXBENCH_SEED      optional directory shared by the runs of one job: the pinned clone and module cache are
#                     prepared there once and copied or reused read-only (scripts/vxaccept/bench-pair.sh)
#   VXBENCH_REFERENCE  first side only, write a matching stored reference here before timing and skip a golangci side
#   VXBENCH_JOB_ID    job identity recorded so the aggregate pairs only records measured on one runner
#   VXBENCH_JOB_KIND  tools (golangci-lint against vxc) or aa (one tool against itself)
#   VXBENCH_JOB_ORDER position of this run inside its job (1 or 2; 3 for the standalone peer, which is not part of the pair)
#   VXBENCH_JOB_POSITION real position of this run inside its job (1 to 3)
#   VXBENCH_TIME      absolute path to GNU time for local runs (default: /usr/bin/time)
#   BENCH_PRESET      staticcheck: ignore the repository configuration and run every tool on scripts/vxaccept/presets/
#                     staticcheck.golangci.yml (linters.default none, only staticcheck, default checks). Standalone
#                     staticcheck (tool "staticcheck") exists only under a preset. It runs `staticcheck -f json ./...` with
#                     golangci-lint's default staticcheck check list (U1000 is the separate `unused` linter there, the
#                     QF quickfix checks do not exist in the standalone binary). Its own result cache is
#                     $XDG_CACHE_HOME/staticcheck (facts and results per package, keyed by the Go build cache), so cold =
#                     empty GOCACHE and XDG_CACHE_HOME, edit = same caches after the one-file edit (only the edited
#                     package and its importers are re-analysed), noop = unchanged tree (everything served from cache).
#                     govet: golangci-lint with only govet (default analyzers); the standalone peer (tool "govet") is
#                     `go vet -json ./...` of the selected Go toolchain, which keeps its results in the Go build cache (GOCACHE).
#                     revive: golangci-lint with only revive (default rules); the standalone peer (tool "revive") is
#                     `revive -formatter json -set_exit_status ./...` of the version golangci-lint embeds, with no result
#                     cache of its own (every phase analyses everything).
#   DEBUG             set non-empty to trace
set -uo pipefail
[ -n "${DEBUG:-}" ] && set -x

repo=${1:?usage: $0 <owner/name> <golangci|vxc|staticcheck|govet|revive> <run_num> <main|aa>}
tool=${2:?expected a benchmark tool or preflight-export/preflight-no-export}
preflight_check=false
case "$tool" in preflight-export|preflight-no-export) preflight_check=true ;; esac
run_num=${3:-}
[ "$preflight_check" = true ] || : "${run_num:?run number}"
slot=${4:-main}

preset=${BENCH_PRESET:-}
case "$preset" in
  ""|staticcheck|govet|revive) ;;
  *) echo "bench: unknown BENCH_PRESET: $preset" >&2; exit 2 ;;
esac
case "$tool" in
  golangci|vxc|preflight-export|preflight-no-export) ;;
  staticcheck|govet|revive) [ "$preset" = "$tool" ] || { echo "bench: $tool needs BENCH_PRESET=$tool" >&2; exit 2; } ;;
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
timeout_min=${PHASE_TIMEOUT_MIN:-140}
budget_min=${TOOL_BUDGET_MIN:-}
seed=${VXBENCH_SEED:-}
job_id=${VXBENCH_JOB_ID:-}
job_kind=${VXBENCH_JOB_KIND:-}
job_order=${VXBENCH_JOB_ORDER:-null}
job_position=${VXBENCH_JOB_POSITION:-null}
[[ "$timeout_min" =~ ^[1-9][0-9]{0,3}$ ]] || { echo "bench: invalid PHASE_TIMEOUT_MIN" >&2; exit 2; }
[ -z "$budget_min" ] || [[ "$budget_min" =~ ^[1-9][0-9]{0,3}$ ]] || { echo "bench: invalid TOOL_BUDGET_MIN" >&2; exit 2; }
[[ "$job_order" =~ ^(null|1|2|3)$ ]] || { echo "bench: invalid VXBENCH_JOB_ORDER" >&2; exit 2; }
[[ "$job_position" =~ ^(null|1|2|3)$ ]] || { echo "bench: invalid VXBENCH_JOB_POSITION" >&2; exit 2; }
case "$job_kind" in ""|tools|aa) ;; *) echo "bench: invalid VXBENCH_JOB_KIND" >&2; exit 2 ;; esac
slug=${repo//\//__}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
expected_vcpus=4

mkdir -p "$out" "$work_root" ${seed:+"$seed"} || exit 1
[ -z "$seed" ] || seed=$(cd "$seed" && pwd) || exit 1
out=$(cd "$out" && pwd) || exit 1
work_root=$(cd "$work_root" && pwd) || exit 1
tools=$(cd "$tools" && pwd) || exit 1
root=$tools/root/vxc

line=$(jq -c --arg r "$repo" 'select(.repo == $r)' "$root/accept/repos.jsonl")
[ -n "$line" ] || { echo "bench: $repo not found in accept/repos.jsonl of $tag" >&2; exit 1; }

commit=$(jq -r .commit <<<"$line")
subdir=$(jq -r '.dir // ""' <<<"$line")
config=$(jq -r '.config // "none"' <<<"$line")
config_ver=$(jq -r '.configVersion // "none"' <<<"$line")
env_json=$(jq -c '.env // {}' <<<"$line")
config_arg=$config
preset_file=""
if [ -n "$preset" ]; then
  preset_file="$here/presets/$preset.golangci.yml"
  [ -f "$preset_file" ] || { echo "bench: missing preset file $preset_file" >&2; exit 2; }
  config="preset:$preset"
  config_ver=2
  config_arg=$preset_file
fi

export PATH="$tools:$PATH"
vcpus=$(nproc)

if [ "$preflight_check" = false ]; then
  gnu_time=${VXBENCH_TIME:-/usr/bin/time}
  if [ "$gnu_time" = /usr/bin/time ] && [ ! -x "$gnu_time" ]; then
    echo "bench: installing GNU time"
    sudo apt-get update -qq && sudo apt-get install -y -qq time
  fi
  [[ "$gnu_time" = /* && -x "$gnu_time" ]] || { echo "bench: GNU time not available at $gnu_time" >&2; exit 1; }
  vxc_commit=$(jq -r .commit "$tools/META.json")
  if [ -n "$seed" ] && [ -f "$seed/native" ]; then
    native_fingerprint=$(cat "$seed/native") || native_fingerprint=""
  else
    native_fingerprint=$(python3 "$here/native.py") || native_fingerprint=""
    if [ -n "$seed" ]; then
      printf '%s\n' "$native_fingerprint" >"$seed/native" || true
    fi
  fi

  # Record machine info before doing anything heavy.
  cpu_model=$(lscpu 2>/dev/null | sed -n 's/^Model name: *//p' | head -1)
  if [ -z "$cpu_model" ]; then
    cpu_model=$(awk -F': *' '/^model name/ { print $2; exit }' /proc/cpuinfo 2>/dev/null || echo "unknown")
  fi
  if [ "$vcpus" != "$expected_vcpus" ]; then
    echo "::warning::bench: nproc=$vcpus, expected $expected_vcpus: this job is recorded and excluded from the medians"
  fi
  ram_mib=$(awk '/^MemTotal:/ { printf "%d", $2/1024 }' /proc/meminfo)
  os_pretty=$(. /etc/os-release 2>/dev/null && echo "${PRETTY_NAME:-unknown}" || echo "unknown")
  kernel=$(uname -r)
  runner_go=$(GOTOOLCHAIN=local go version) || exit 1
  golangci_ver=$("$tools/golangci-lint" version 2>&1 | head -1)
  vxlint_sha=$(sha256sum "$tools/vxlint" | cut -d' ' -f1)
  golangci_sha=$(sha256sum "$tools/golangci-lint" | cut -d' ' -f1)
  peer_ver=""
  peer_sha=""
  case "$tool" in
    staticcheck|revive)
      peer_ver=$("$tools/$tool" -version 2>&1 | head -1)
      peer_sha=$(sha256sum "$tools/$tool" | cut -d' ' -f1)
      ;;
  esac

  {
    echo "== vxaccept-bench $repo tool=$tool run=$run_num slot=$slot"
    echo "release:        $tag"
    echo "vxc commit:     $vxc_commit"
    echo "repository:     $repo @ $commit${subdir:+ (dir $subdir)}"
    echo "config:         $config (version $config_ver)"
    echo "repo env:       $env_json"
    echo "runner label:   $runner_label"
    echo "job:            ${job_id:-none} (${job_kind:-single}, order $job_order, position $job_position)"
    echo "os:             $os_pretty | image: ${ImageOS:-?} ${ImageVersion:-?} | kernel: $kernel"
    echo "cpu:            $vcpus x $cpu_model"
    echo "ram:            ${ram_mib} MiB"
    echo "go (runner):    $runner_go"
    echo "golangci-lint:  $golangci_ver (sha256 $golangci_sha)"
    echo "vxlint sha256:  $vxlint_sha"
    [ -z "$peer_ver" ] || echo "standalone peer: $tool: $peer_ver (sha256 $peer_sha)"
    [ -z "$preset" ] || echo "config preset:  $preset ($preset_file)"
    df -h / "$work_root" | uniq
  } 2>&1 | tee "$out/header.txt"
fi

# Clone at pinned commit (outside timing). With a seed, the first run of a job clones
# once and every run measures its own pristine copy.
clone_pinned() {
  local dest=$1 attempt
  for attempt in 1 2 3; do
    rm -rf "$dest"
    mkdir -p "$dest"
    if git init -q "$dest" \
      && git -C "$dest" remote add origin "https://github.com/$repo.git" \
      && git -C "$dest" fetch -q --depth 1 origin "$commit" \
      && git -C "$dest" checkout -q --detach FETCH_HEAD; then
      return 0
    fi
    echo "bench: shallow fetch attempt $attempt failed, trying blobless clone" >&2
    rm -rf "$dest"
    if git clone -q --filter=blob:none --no-checkout "https://github.com/$repo.git" "$dest" \
      && git -C "$dest" checkout -q --detach "$commit"; then
      return 0
    fi
    sleep 5
  done
  return 1
}
tree=${VXBENCH_TREE:-$work_root/repo}
if [ -d "$tree" ]; then chmod -R u+w "$tree" || exit 1; fi
rm -rf "$tree" || exit 1
t_clone0=$(date +%s)
if [ -n "$seed" ]; then
  seed_tree="$seed/repo"
  if [ "$(git -C "$seed_tree" rev-parse HEAD 2>/dev/null)" != "$commit" ] \
    || [ -n "$(git -C "$seed_tree" status --porcelain --untracked-files=all --ignored=matching 2>/dev/null)" ]; then
    clone_pinned "$seed_tree" || { echo "bench: failed to clone $repo @ $commit" >&2; exit 1; }
  fi
  cp -a "$seed_tree" "$tree" || { echo "bench: failed to copy the prepared clone" >&2; exit 1; }
else
  clone_pinned "$tree" || { echo "bench: failed to clone $repo @ $commit" >&2; exit 1; }
fi
head_sha=$(git -C "$tree" rev-parse HEAD)
[ "$head_sha" = "$commit" ] || { echo "bench: checked out $head_sha, expected $commit" >&2; exit 1; }
asset_dir=${VXBENCH_ASSETS_DIR:-}
asset_sha=${VXBENCH_ASSETS_SHA256:-}
assets_proof=()
if [ -n "$asset_dir$asset_sha" ]; then
  [ -n "$asset_dir" ] && [[ "$asset_sha" =~ ^[0-9a-f]{64}$ ]] || { echo "bench: invalid frozen asset inputs" >&2; exit 1; }
  assets_count=$(python3 -IB "$here/bench_assets.py" install "$tree" "$asset_dir" "$asset_sha" "$repo" "$commit")     || { echo "bench: rejected frozen asset archive" >&2; exit 1; }
  cp "$asset_dir/assets.json" "$out/assets.json" || exit 1
  assets_proof=("$asset_sha")
  echo "bench: installed $assets_count generated assets from $asset_sha outside timing"
fi
clone_wall=$(( $(date +%s) - t_clone0 ))

workdir="$tree${subdir:+/$subdir}"
[ -d "$workdir" ] || { echo "bench: workdir $workdir does not exist" >&2; exit 1; }

# Apply repository-specific env overrides identically on both sides.
while IFS=$'\t' read -r k v; do
  [ -n "$k" ] || continue
  export "$k=$v"
done < <(jq -r 'to_entries[] | [.key, (.value | tostring)] | @tsv' <<<"$env_json")

# Archive the same explicit launch setting used by both tools and the A/A controls.
gomaxprocs=${GOMAXPROCS:-$vcpus}
if ! [[ "$gomaxprocs" =~ ^[1-9][0-9]{0,9}$ ]] || (( 10#$gomaxprocs > 2147483647 )); then
  printf '%s\n' 'GOMAXPROCS must be a positive decimal integer for benchmarking' | tee "$out/setup-error.txt" >&2
  exit 1
fi
export GOMAXPROCS="$gomaxprocs"
echo "bench: GOMAXPROCS=$GOMAXPROCS"

# Isolate GOPATH / GOMODCACHE and pre-download modules & any GOTOOLCHAIN outside timing.
export GOPATH="$work_root/gopath"
export GOMODCACHE="${seed:-$work_root}/gomodcache"
pre_cache=${VXBENCH_PRE_CACHE:-$work_root/pre-cache}
[ -n "${VXBENCH_PRE_CACHE:-}" ] || rm -rf "$pre_cache"
mkdir -p "$GOPATH" "$GOMODCACHE" "$pre_cache/gocache" "$pre_cache/golangci" "$pre_cache/xdg" "$pre_cache/tmp" || exit 1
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
[ "$mod_exit" = 0 ] || { echo "bench: go mod download failed, refusing to time with an open network" >&2; exit 1; }

# Bound the preflight to the same Go settings as the measured commands.
# Migrating v1 on only one side can enable a different analyzer set.
prep_fail() {
  printf '%s\n' "$1" | tee "$out/setup-error.txt" >&2
  exit 1
}

effective_gover=$(cd "$workdir" && go env GOVERSION) || prep_fail "could not resolve effective Go version"
effective_goroot=$(cd "$workdir" && go env GOROOT) || prep_fail "could not resolve effective GOROOT"
# The repository override is already exported. Probe the runner binary itself.
runner_gover=$(GOTOOLCHAIN=local go env GOVERSION) || prep_fail "could not resolve runner Go version"
if [ "$effective_gover" != "$runner_gover" ]; then
  # Use the verified executable, not the download hand-off that requires GOSUMDB.
  [ -x "$effective_goroot/bin/go" ] || prep_fail "prepared Go executable is unavailable offline"
  export PATH="$effective_goroot/bin:$PATH"
fi
export GOPROXY=off GONOPROXY=none GOSUMDB=off GOTOOLCHAIN=local
offline_gover=$(cd "$workdir" && go env GOVERSION) || prep_fail "could not resolve offline Go version"
[ "$offline_gover" = "$effective_gover" ] || prep_fail "offline Go version differs from the project toolchain"
offline_compiler=$(cd "$workdir" && go tool compile -V=full) || prep_fail "could not identify the offline Go compiler"
case "$offline_compiler" in
  "compile version $offline_gover"|"compile version $offline_gover "*) ;;
  *) prep_fail "offline compiler differs from Go driver $offline_gover: $offline_compiler" ;;
esac
if [ "$tool" = govet ]; then
  vet_dir=$(cd "$workdir" && go env GOTOOLDIR) || prep_fail "could not locate the offline Go tools"
  vet_bin="$vet_dir/vet"
  [ -x "$vet_bin" ] || prep_fail "missing the vet tool of the selected Go: $vet_bin"
  effective_go=$(cd "$workdir" && go version) || prep_fail "could not identify the offline Go driver"
  peer_ver="go vet of $effective_go"
  peer_sha=$(sha256sum "$vet_bin" | cut -d' ' -f1) || prep_fail "could not hash the selected vet binary"
  echo "standalone peer: $tool: $peer_ver (sha256 $peer_sha)" | tee -a "$out/header.txt"
fi
# An empty GOCACHE directory is not a cold build if Go can read an external cache.
cache_program=$(cd "$workdir" && go env GOCACHEPROG) || prep_fail "could not verify Go build cache isolation"
[ -z "$cache_program" ] || prep_fail "external Go build cache (GOCACHEPROG) is incompatible with isolated benchmark caches"

config_sha=$(printf '%s\n' "no project config" | sha256sum | cut -d' ' -f1)
build_tags=""
test_packages=true
if [ "$config" != none ]; then
  [ "$config_ver" = 2 ] || prep_fail "v1 configuration requires a separate same-work migration gate"
  if [ -n "$preset" ]; then config_file=$preset_file; else config_file="$workdir/$config"; fi
  [ -f "$config_file" ] || prep_fail "missing project configuration: $config"
  config_json=$(yq -o=json '.' "$config_file") || prep_fail "could not read project config with yq v4"
  build_tags=$(jq -er '(.run."build-tags" // []) | join(",")' <<<"$config_json") || prep_fail "invalid build tags in project config"
  test_packages=$(jq -r '.run.tests != false' <<<"$config_json")
  download_mode=$(jq -r '.run."modules-download-mode" // ""' <<<"$config_json")
  case "$download_mode" in
    "") ;;
    mod|readonly|vendor) export GOFLAGS="${GOFLAGS:+$GOFLAGS }-mod=$download_mode";;
    *) prep_fail "invalid module download mode in project config";;
  esac
  config_sha=$(sha256sum "$config_file" | cut -d' ' -f1)
fi
export_flag=-export=false
case "$tool" in
  preflight-export) export_flag=-export ;;
  preflight-no-export) ;;
  *) [ -z "$preset" ] || export_flag=-export ;;
esac
go_list=(-deps "$export_flag" '-json=ImportPath,Dir,DepOnly,ForTest,Module,GoFiles,CgoFiles,CFiles,CXXFiles,MFiles,HFiles,FFiles,SFiles,SwigFiles,SwigCXXFiles,SysoFiles,TestGoFiles,XTestGoFiles,EmbedFiles,TestEmbedFiles,XTestEmbedFiles,Imports,ImportMap,Error,DepsErrors,Incomplete')
[ "$test_packages" = false ] || go_list+=(-test)
[ -z "$build_tags" ] || go_list+=("-tags=$build_tags")
(cd "$workdir" && go env -json GOVERSION GOOS GOARCH CGO_ENABLED GOFLAGS GOEXPERIMENT) >"$work_root/go-env.raw.json" \
  || prep_fail "could not capture the effective Go environment"
jq --arg compiler "$offline_compiler" '. + {compiler: $compiler}' "$work_root/go-env.raw.json" >"$work_root/go-env.json" \
  || prep_fail "could not capture the offline Go compiler identity"
list_packages() {
  (cd "$workdir" && go list "${go_list[@]}" ./...) >"$work_root/packages.json" 2>"$out/go-list.log"
}
list_exit=0
if [ "$preflight_check" = true ]; then
  TIMEFORMAT=%R
  { time list_packages || list_exit=$?; } 2>"$out/go-list.seconds"
  printf '%s\n' "$list_exit" >"$out/go-list.exit" || exit 1
else
  list_packages || list_exit=$?
fi
[ "$list_exit" = 0 ] || prep_fail "Go package preflight failed offline (go-list.log)"
package_errors=$(jq -c 'select(.Error or (.DepsErrors | length > 0) or .Incomplete) |
  {ImportPath, Error, DepsErrors, Incomplete}' "$work_root/packages.json" 2>>"$out/go-list.log") \
  || prep_fail "could not read Go package preflight output (go-list.log)"
if [ -n "$package_errors" ]; then
  printf '%s\n' "$package_errors" >>"$out/go-list.log"
  prep_fail "Go package preflight failed offline (go-list.log)"
fi
python3 -IB "$here/bench-workload.py" "$workdir" "$work_root/packages.json" "$work_root/go-env.json" \
  "$out/workload.json" "$work_root/edit-file" "$config_sha" "$test_packages" "${assets_proof[@]}" \
  || prep_fail "could not freeze the compiled workload or choose an edit file"
[ -z "$(git -C "$tree" status --porcelain)" ] || prep_fail "package preflight modified the pinned source tree"
[ "$preflight_check" = false ] || exit 0
preflight='"list"'
[ -z "$preset" ] || preflight=null
workload_sha=$(sha256sum "$out/workload.json" | cut -d' ' -f1)
edit_file=$(cat "$work_root/edit-file")

scope=()
mem_source=none
probe_scope() {
  local peak="$work_root/probe.peak" ev="$work_root/probe.events"
  rm -f "$peak" "$ev"
  "$@" "$here/cgrun.sh" "$peak" "$ev" -- true >/dev/null 2>&1 && [ -s "$peak" ] && [ -s "$ev" ]
}
if [ "$(stat -fc %T /sys/fs/cgroup 2>/dev/null)" = cgroup2fs ] && command -v systemd-run >/dev/null; then
  sys_scope=(sudo -n -E env "PATH=$PATH" systemd-run --scope --quiet --collect --uid="$(id -u)" --gid="$(id -g)" -p MemoryAccounting=yes --)
  usr_scope=(env "XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}" systemd-run --user --scope --quiet --collect -p MemoryAccounting=yes --)
  if probe_scope "${usr_scope[@]}"; then
    scope=("${usr_scope[@]}"); mem_source=cgroup-user
  elif probe_scope "${sys_scope[@]}"; then
    scope=("${sys_scope[@]}"); mem_source=cgroup-system
  fi
fi
echo "bench: memory accounting: $mem_source" | tee -a "$out/header.txt"
[ "$mem_source" != none ] || echo "::warning::bench: no cgroup v2 scope available, tree peak memory and OOM are not measured"

edit=$'\nconst _ = 0 // vxbench: one-file edit.\n'
if [ -n "${VXBENCH_REFERENCE:-}" ]; then
  planned_edit=$( { cat "$workdir/$edit_file" && printf '%s' "$edit"; } | sha256sum | cut -d' ' -f1) \
    || prep_fail "could not fingerprint the planned edit"
  jq -n --arg repo "$repo" --arg preset "$preset" --arg commit "$commit" --arg dir "$subdir" \
    --arg config "$config" --arg configVersion "$config_ver" --argjson env "$env_json" --argjson preflight "$preflight" \
    --arg configSha256 "$config_sha" --arg workloadSha256 "$workload_sha" --arg editFile "$edit_file" --arg editSha256 "$planned_edit" \
    --arg goVersion "$effective_go" --arg runnerGoVersion "$runner_go" --arg golangciSha256 "$golangci_sha" --arg memSource "$mem_source" \
    --arg cpuModel "$cpu_model" --argjson vcpus "$vcpus" --argjson ramMiB "$ram_mib" --arg kernel "$kernel" --argjson goMaxProcsEnv "$gomaxprocs" \
    '{$repo, $preset, $commit, $dir, $config, $configVersion, $env, $preflight, $goVersion, $runnerGoVersion, $golangciSha256, $memSource,
      prep: {$configSha256, $workloadSha256, $editFile, $editSha256},
      machine: {$cpuModel, $vcpus, $ramMiB, $kernel, $goMaxProcsEnv}}' >"$work_root/prepared.json" \
    || prep_fail "could not write the prepared workload"
  if python3 "$here/bench_stored.py" check "${BENCH_BASELINES:-$here/../..}" --record "$work_root/prepared.json" \
       --native "$native_fingerprint" >"$work_root/reference.json"; then
    mv "$work_root/reference.json" "$VXBENCH_REFERENCE" || prep_fail "could not save the stored reference"
    echo "bench: $repo using $(jq -r '.n' "$VXBENCH_REFERENCE") stored golangci-lint jobs on $cpu_model"
    if [ "$tool" = golangci ]; then exit 0; fi
  else
    echo "bench: $repo has no matching stored reference, measuring golangci-lint"
  fi
fi

# Wipe pre-download caches and create completely empty caches for the cold run.
if [[ -z ${VXBENCH_PRE_CACHE:-} || ${VXBENCH_LAST_PREFLIGHT:-} == 1 ||
      (${VXBENCH_LAST_PREFLIGHT:-} == if-stored && -s ${VXBENCH_REFERENCE:-}) ]]; then
  rm -rf "$pre_cache" || prep_fail "could not remove the preflight cache"
fi
unset VXBENCH_PRE_CACHE VXBENCH_LAST_PREFLIGHT pre_cache
bench_cache="$work_root/bench-cache"
bench_tmp="$work_root/bench-tmp"
rm -rf "$bench_cache" "$bench_tmp" || exit 1
mkdir -p "$bench_cache/gocache" "$bench_cache/golangci" "$bench_cache/xdg" "$bench_tmp" || exit 1

export GOCACHE="$bench_cache/gocache"
export GOLANGCI_LINT_CACHE="$bench_cache/golangci"
export XDG_CACHE_HOME="$bench_cache/xdg"
export TMPDIR="$bench_tmp"

# Assert all measured caches start empty.
for d in "$GOCACHE" "$GOLANGCI_LINT_CACHE" "$XDG_CACHE_HOME" "$TMPDIR"; do
  if [ -n "$(ls -A "$d")" ]; then
    echo "bench: cache dir $d is not empty before cold run" >&2
    exit 1
  fi
done

sync || prep_fail "could not flush preflight writes"
echo "bench: timed runs offline: GOPROXY=off GOTOOLCHAIN=$GOTOOLCHAIN" | tee -a "$out/header.txt"

tree_state() {
  (
    cd "$tree" || exit 1
    git --no-optional-locks status --porcelain --untracked-files=all --ignored=matching &&
      git diff --no-ext-diff --binary HEAD
  ) | sha256sum | cut -d' ' -f1
}

# vxlint resolves golangci-lint with PATH. Trace only that timed process's
# lookups, without sampling global process state or logging command arguments.
peer_probe="$work_root/peer-probe"
if [ "$tool" = vxc ]; then
  mkdir -p "$peer_probe" || exit 1
  cat >"$peer_probe/golangci-lint" <<'PEER_PROBE' || exit 1
#!/bin/sh
[ "${1:-}" = run ] && kind=lint || kind=other
printf '%s\n' "$kind" >>"${VXBENCH_PEER_LOG:?}" || exit 126
exec "${VXBENCH_PEER_REAL:?}" "$@"
PEER_PROBE
  chmod +x "$peer_probe/golangci-lint" || exit 1
fi

run_phase() {
  local phase=$1
  local raw_json="$work_root/${phase}.raw.json"
  local time_file="$out/${phase}.time"
  local stdout_file="$out/${phase}.stdout"
  local stderr_file="$out/${phase}.stderr"
  local peak_file="$out/${phase}.memory.peak"
  local events_file="$out/${phase}.memory.events"
  local peer_log="$out/${phase}.peer-executions"
  local metrics_file="$out/${phase}.metrics.json"
  local findings_archive="$out/${phase}.findings.json.gz"
  local before after limit_s=$((timeout_min * 60))
  if [ -n "$budget_min" ]; then
    local left=$((budget_min * 60 - timed_s))
    (( left < limit_s )) && limit_s=$left
    (( limit_s < 1 )) && limit_s=1
  fi
  before=$(tree_state) || return 1

  rm -f "$raw_json" "$time_file" "$stdout_file" "$stderr_file" "$peak_file" "$events_file" "$peer_log" "$metrics_file" "$findings_archive"
  local code=0
  local runner=()
  if [ "$mem_source" != none ]; then
    runner=("${scope[@]}" "$here/cgrun.sh" "$peak_file" "$events_file" --)
  fi

  if [ "$tool" = golangci ]; then
    local gl_args=(run)
    if [ "$config" = none ]; then
      gl_args+=(--no-config)
    else
      gl_args+=(-c "$config_arg")
    fi
    gl_args+=(
      "--output.json.path=$raw_json"
      --path-mode=abs
      --show-stats=false
      --issues-exit-code=1
      --max-issues-per-linter=0
      --max-same-issues=0
      --timeout=0
      ./...
    )
    echo "bench: [$phase] golangci-lint ${gl_args[*]}"
    (cd "$workdir" && "${runner[@]}" "$gnu_time" -v -o "$time_file" timeout --signal=INT --kill-after=120 "${limit_s}s" env "$tools/golangci-lint" "${gl_args[@]}") \
      >"$stdout_file" 2>"$stderr_file"
    code=$?
  elif [ "$tool" = staticcheck ]; then
    local sc_args=(-f json -checks 'all,-U1000,-ST1000,-ST1003,-ST1016,-ST1020,-ST1021,-ST1022' ./...)
    echo "bench: [$phase] staticcheck ${sc_args[*]}"
    (cd "$workdir" && "${runner[@]}" "$gnu_time" -v -o "$time_file" timeout --signal=INT --kill-after=120 "${limit_s}s" env "$tools/staticcheck" "${sc_args[@]}") \
      >"$raw_json" 2>"$stderr_file"
    code=$?
    : >"$stdout_file"
  elif [ "$tool" = govet ]; then
    local vet_args=(vet -json ./...)
    echo "bench: [$phase] go ${vet_args[*]}"
    (cd "$workdir" && "${runner[@]}" "$gnu_time" -v -o "$time_file" timeout --signal=INT --kill-after=120 "${limit_s}s" env go "${vet_args[@]}") \
      >"$raw_json" 2>&1
    code=$?
    : >"$stdout_file"
    : >"$stderr_file"
  elif [ "$tool" = revive ]; then
    local rv_args=(-formatter json -set_exit_status ./...)
    echo "bench: [$phase] revive ${rv_args[*]}"
    (cd "$workdir" && "${runner[@]}" "$gnu_time" -v -o "$time_file" timeout --signal=INT --kill-after=120 "${limit_s}s" env "$tools/revive" "${rv_args[@]}") \
      >"$raw_json" 2>"$stderr_file"
    code=$?
    : >"$stdout_file"
  else
    local vx_args=(-format json)
    if [ "$config" = none ]; then
      vx_args+=(-no-config)
    else
      # Measure the same configured workload even if vxlint would discover another config.
      vx_args+=(-config "$config_arg")
    fi
    vx_args+=(
      -max-issues-per-linter=0
      -max-same-issues=0
      -timeout=0
      .
    )
    : >"$peer_log" || return 1
    echo "bench: [$phase] vxlint ${vx_args[*]}"
    (cd "$workdir" && "${runner[@]}" "$gnu_time" -v -o "$time_file" timeout --signal=INT --kill-after=120 "${limit_s}s" \
      env "PATH=$peer_probe:$PATH" "VXBENCH_PEER_LOG=$peer_log" "VXBENCH_PEER_REAL=$tools/golangci-lint" \
      "$tools/vxlint" "${vx_args[@]}") \
      >"$raw_json" 2>"$stderr_file"
    code=$?
    : >"$stdout_file"
  fi

  after=$(tree_state) || return 1
  [ "$before" = "$after" ] || prep_fail "timed $phase command modified the checked-out tree"
  python3 -IB - "$tool" "$code" "$time_file" "$raw_json" "$metrics_file" "$findings_archive" "$peak_file" "$events_file" "$mem_source" "$peer_log" "$limit_s" \
    "$here" "$workdir" "$tree" "$work_root" "$GOMODCACHE" "$effective_goroot" "${HOME:-}" <<'PY'
import json
import os
import re
import sys

tool, exit_str, time_path, raw_path, out_path, archive, peak_path, events_path, mem_source, peer_log, limit_str = sys.argv[1:12]
exit_code = int(exit_str)
peer_events = None
if tool == "vxc":
    with open(peer_log, encoding="ascii") as log:
        peer_events = log.read().splitlines()
    if any(event not in {"lint", "other"} for event in peer_events):
        raise ValueError("invalid peer-execution evidence")
peer_execs = len(peer_events) if peer_events is not None else None
peer_lint_runs = peer_events.count("lint") if peer_events is not None else None
limit_s = int(limit_str)
helper_dir, workdir, *roots = sys.argv[12:]
sys.path.insert(0, helper_dir)
from bench_findings import parse_findings

root_roles = zip(("REPO", "BENCH", "MODCACHE", "GOROOT", "HOME"), roots)

def read_text(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""

def parse_cgroup(peak_file, events_file):
    res = {"treePeakMiB": None, "oomKills": None}
    peak = read_text(peak_file).strip()
    if peak.isdigit():
        res["treePeakMiB"] = round(int(peak) / 1048576.0, 2)
    m = re.search(r"^oom_kill\s+(\d+)", read_text(events_file), re.M)
    if m:
        res["oomKills"] = int(m.group(1))
    return res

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

tm = parse_time(time_path)
fm = parse_findings(raw_path, tool, workdir, root_roles, archive)
cg = parse_cgroup(peak_path, events_path)

oom = bool(cg["oomKills"])
timed_out = exit_code == 124 or (exit_code == 137 and tm["wallS"] is not None and tm["wallS"] >= limit_s - 5)

if oom:
    status, reason = "failed", "oom"
elif timed_out:
    status, reason = "failed", "timeout"
elif tool == "govet" and exit_code == 0 and fm["jsonValid"]:
    status, reason = "ok", None
elif tool == "govet":
    status, reason = "failed", "crash"
elif exit_code in (0, 1) and fm["jsonValid"] and (
        tool not in ("staticcheck", "revive")
        or (exit_code == 0 and fm["totalFindings"] == 0) or (exit_code == 1 and fm["totalFindings"] > 0)):
    status, reason = "ok", None
else:
    status, reason = "failed", "crash"

out = {"exit": exit_code, "status": status, "failReason": reason, "oom": oom, "memSource": mem_source,
       "delegated": peer_lint_runs > 0 if tool == "vxc" else None,
       "peerExecs": peer_execs, "peerLintRuns": peer_lint_runs}
out.update(tm)
out.update(cg)
out["memMiB"] = cg["treePeakMiB"]
out.update(fm)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
    f.write("\n")
PY
  local metrics_status=$?
  [ "$metrics_status" = 0 ] || return "$metrics_status"

  if [ "$tool" != golangci ] && [ "$tool" != vxc ] && [ "$phase" = cold ] && [ -s "$findings_archive" ]; then
    python3 -IB "$here/bench-nolint-near.py" "$findings_archive" "$tree" "$out/cold.nolint-near.json" \
      || echo "bench: nolint-near scan failed (informational)" >&2
  fi
  rm -f "$raw_json"
  timed_s=$((timed_s + $(jq -r '(.wallS // 0) | ceil' "$metrics_file")))
  echo "bench: [$phase] $(jq -c '{status, failReason, exit, wallS, cpuS, memMiB, rssMiB, delegated, findings, formatterFindings}' "$metrics_file")"
}

# Reuse the same tool's caches after one real Go source change, then on the
# unchanged edited tree. Failed prerequisite phases cannot produce a ratio.
edit_sha=""
timed_s=0
run_phase cold || exit 1
if [ "$(jq -r .status "$out/cold.metrics.json")" = ok ]; then
  printf '%s' "$edit" >>"$workdir/$edit_file" || prep_fail "could not apply controlled edit"
  edit_sha=$(sha256sum "$workdir/$edit_file" | cut -d' ' -f1)
  run_phase edit || exit 1
  if [ "$(jq -r .status "$out/edit.metrics.json")" = ok ]; then
    run_phase noop || exit 1
  fi
fi
for phase in edit noop; do
  [ -s "$out/$phase.metrics.json" ] ||
    printf '%s\n' '{"status":"skipped","reason":"prerequisite phase did not pass"}' >"$out/$phase.metrics.json"
done

if [ -n "$asset_sha" ]; then
  python3 -IB "$here/bench_assets.py" verify "$tree" "$asset_dir" "$asset_sha" "$repo" "$commit" >"$out/verified-assets-count.txt"     || prep_fail "generated assets changed during preflight or measurement"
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
  --arg preset "$preset" \
  --arg peerVersion "$peer_ver" \
  --arg peerSha "$peer_sha" \
  --arg peerTool "$tool" \
  --arg vxlintSha "$vxlint_sha" \
  --arg runnerLabel "$runner_label" \
  --arg cpuModel "$cpu_model" \
  --argjson vcpus "$vcpus" \
  --argjson goMaxProcsEnv "$gomaxprocs" \
  --argjson ramMiB "$ram_mib" \
  --arg os "$os_pretty" \
  --arg imageOS "${ImageOS:-}" \
  --arg imageVersion "${ImageVersion:-}" \
  --arg native "$native_fingerprint" \
  --argjson preflight "$preflight" \
  --arg kernel "$kernel" \
  --argjson cloneWallS "$clone_wall" \
  --argjson modExit "$mod_exit" \
  --argjson modWallS "$mod_wall" \
  --arg memSource "$mem_source" \
  --arg gotoolchain "$GOTOOLCHAIN" \
  --arg configSha256 "$config_sha" \
  --arg workloadSha256 "$workload_sha" \
  --arg editFile "$edit_file" \
  --arg editSha256 "$edit_sha" \
  --arg runUrl "$run_url" \
  --arg jobId "$job_id" \
  --arg jobKind "$job_kind" \
  --argjson jobOrder "$job_order" \
  --argjson jobPosition "$job_position" \
  --slurpfile cold "$out/cold.metrics.json" \
  --slurpfile edit "$out/edit.metrics.json" \
  --slurpfile noop "$out/noop.metrics.json" \
  '{
    schema: "vxaccept-bench/record/3",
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
    preset: (if $preset == "" then null else $preset end),
    peerVersion: (if $peerVersion == "" then null else $peerVersion end),
    peerSha256: (if $peerSha == "" then null else $peerSha end),
    staticcheckVersion: (if $peerTool == "staticcheck" and $peerVersion != "" then $peerVersion else null end),
    staticcheckSha256: (if $peerTool == "staticcheck" and $peerSha != "" then $peerSha else null end),
    machine: {
      runnerLabel: $runnerLabel,
      cpuModel: $cpuModel,
      vcpus: $vcpus,
      goMaxProcsEnv: $goMaxProcsEnv,
      ramMiB: $ramMiB,
      os: $os,
      imageOS: $imageOS,
      imageVersion: $imageVersion,
      kernel: $kernel
    },
    native: $native,
    preflight: $preflight,
    memSource: $memSource,
    vxlintDelegated: (if $tool == "vxc" then any([$cold[0], $edit[0], $noop[0]][]; .delegated == true) else null end),
    offline: {goproxy: "off", gotoolchain: $gotoolchain},
    prep: {
      cloneWallS: $cloneWallS,
      modDownloadExit: $modExit,
      modDownloadWallS: $modWallS,
      configSha256: $configSha256,
      workloadSha256: $workloadSha256,
      editFile: $editFile,
      editSha256: $editSha256
    },
    cold: $cold[0],
    edit: $edit[0],
    noop: $noop[0],
    editNoopFindingsMatch: (
      $edit[0].jsonValid == true
      and $noop[0].jsonValid == true
      and $edit[0].findingsSha256 == $noop[0].findingsSha256
      and $edit[0].totalFindings == $noop[0].totalFindings
      and $edit[0].exit == $noop[0].exit
    ),
    runUrl: $runUrl,
    jobId: (if $jobId == "" then null else $jobId end),
    jobKind: (if $jobKind == "" then null else $jobKind end),
    jobOrder: $jobOrder,
    jobPosition: $jobPosition
  }' >"$out/record.json" || rm -f "$out/record.json"
[ -s "$out/record.json" ] || { echo "bench: record.json was not written" >&2; exit 1; }

if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  {
    echo "### $repo — $tool (run $run_num, $slot)"
    echo
    echo "CPU: \`$vcpus x $cpu_model\` | RAM: \`${ram_mib} MiB\` | Runner: \`$runner_label\` | Go: \`$effective_go\`"
    echo
    echo "| Phase | Status | Exit | Wall (s) | CPU (s) | Tree peak (MiB) | Max RSS (MiB) | Delegated | Findings | Formatter |"
    echo "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"
    jq -r '["cold", "edit", "noop"][] as $p | .[$p] | "| \($p) | \(.status)\(if .failReason then " (" + .failReason + ")" else "" end) | \(.exit // "-") | \(.wallS // "-") | \(.cpuS // "-") | \(.memMiB // "-") | \(.rssMiB // "-") | \(.delegated // "-") | \(.findings // "-") | \(.formatterFindings // "-") |"' "$out/record.json"
    echo
  } >>"$GITHUB_STEP_SUMMARY"
fi

# Clean up heavy workspace so runner disk stays free; the module cache is read-only.
chmod -R u+w "$work_root" 2>/dev/null || true
rm -rf "$work_root"

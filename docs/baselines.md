# Committed baselines and results

Every golangci-lint measurement and every vxc result is committed here, with the run that produced it and the machine it ran on, so a stored measurement can be found, compared and rerun without depending on Actions artifacts (kept 30 days) or the Actions cache (evicted after 7 days unused).

Every `vxaccept` and `vxaccept-bench` run pushes its measurements to a `data/<kind>-<run id>` branch, and eligible bench jobs reuse golangci-lint measurements from at least three distinct jobs ([How a bench job decides](#how-a-bench-job-decides)). `scripts/vxaccept/rc.sh` measures a vxc commit before its release ([Before a release](#before-a-release)).

## Layout

```text
repo-sets/<name>.jsonl                                the repositories and their pinned commits
baselines/producers.json                              stamped vxaccept hashes and their reproducible producers
baselines/<tool>-<version>/<go>/<repo set>/
  BASELINE.json                                       tool, sha256, Go, repo set and methods
  timings/<run id>.jsonl                              the lines of one run (bench records, unchanged, plus machine.cloud and source)
  findings/<owner>__<name>.json.gz                    stored golangci-lint side output of vxaccept (Git LFS)
  findings/<owner>__<name>.provenance.json            source run, harness, native fingerprint, known producer and verifications
baselines/go-test/<go>/vxtest-bench/timings/<run id>.jsonl
                                                      one line per repository, repetition and tool side
results/vxc-<version or short commit>/<go>/<repo set>/
  RESULT.json                                         vxc commit measured, release tag, Go, repo set, the promotion
  runs/<run id>/bench-records.jsonl                   the vxc bench lines of one run
  runs/<run id>/parity.jsonl                          one line per repository: class, verdicts, machine
  runs/<run id>/parity-comparisons.jsonl              every vxaccept comparison (counts, exits, time, memory, differences)
  runs/<run id>/findings-conflicts.jsonl              repositories whose golangci-lint results disagreed, when any
  runs/<run id>/parity-report.md                      the parity report, including the shadow summary
  runs/<run id>/reuse-shadow.json                     lookup decisions, reuse sources, live verification and audit totals
results/HISTORY.md                                    generated: every result, its parity classes and its runs
```

- `<go>` is the Go the runner installed (`go1.27.5`). A repository whose `go.mod` asks for a newer Go runs it through `GOTOOLCHAIN=auto`; each line records the Go it used.
- vxaccept imports require each repository and commit to appear in a file under `repo-sets/`. `top100-2026-11-28` is the list surveyed on 2026-11-28 (vxc commit `9e1ed8f4`, `accept/repos.jsonl`, 105 repositories).
- A vxc result is named by its version when the commit is tagged in `versatile-sh/vxc` (`vxc-v0.4.0`), otherwise by its short commit, until it is [promoted](#from-a-measured-commit-to-a-release).
- Run files are written once. Imports also refresh the newest findings and their provenance, extend the producer map and regenerate `HISTORY.md`. Importing the same data twice leaves the files unchanged.
- Standalone tools have their own folders: `staticcheck-2026.2.2`, `revive-v1.17.1`, `govet-go1.27.5`.

## The machine is inside every line

Each timing line keeps the whole machine the bench recorded: CPU model, vCPUs, RAM, kernel, image, runner label, `GOMAXPROCS`, plus `cloud` (azure or aws, read from the kernel). A comparison uses only lines of the same machine: **CPU model, vCPUs, RAM in whole GiB, cloud and `GOMAXPROCS`**. A run that lands on a machine with no lines adds them, so each file grows one reference per machine.

GitHub-hosted runners cannot be pinned to a CPU. The imported data has seven CPU models; every Intel Xeon 6975P-C runner was on AWS, the rest on Azure. For the same repository and workload, golangci-lint's cold time:

| Compared | Median difference | 90% within |
|---|---|---|
| Different CPUs | 49% | 64% |
| Same CPU, image and binary, one workflow run | 3.5% | 20% |
| Same CPU, image and binary, days apart | 2.7% | 13% |
| Paired in one job (vxc / golangci-lint ratio) | 3.1% | 12.5% |

The image version and the exact kernel are recorded but are not part of the machine key: the image changes weekly, and the data does not yet show whether that moves timings (two comparable cases). The sentinels below answer it over time.

Bench records capture the runner's native fingerprint in shadow mode, outside the machine key. The report tracks how often reused sides have at least three jobs with the live fingerprint to measure how often an image change would make a reference unusable.

Timing lookups require the same preflight kind. Own-config runs record `preflight: "list"` and can only reuse timings of that kind. Preset runs keep `go list -deps -export` as a compile gate and record `preflight: null`, which matches legacy lines that omit the field. Live same-job pairs share the same preflight kind. The first benches after merge measure the cold-time change. Reseeding needs at least three distinct eligible jobs of the new kind per repository, machine key and toolchain, so it can take more than one bench. See [benchmark preflight](bench.md#preflight) for the load and typecheck gates.

## What may become reference data

A line is imported only from a run whose aggregate checked it, and only when it passed: schema `vxaccept-bench/record/3`, no `findingsProblems`, `workloadProblem`, `releaseProblem` or `peerTraceProblems`, and not itself a stored reference. A run cancelled before its aggregate is checked by running the same aggregate locally over its job artifacts (`reaggregate.sh`); on run 47586773509, which has both, the local records are identical to the workflow's. A run whose vxaccept tag has no parity summary cannot be checked and is not imported. A parity run whose golangci-lint binary is not recorded is refused, because it cannot be shown to be the stored binary.

For go vet, the importer requires the vet binary SHA-256 and a peer version identifying exactly the effective Go recorded in `goVersion`. It refuses historical rows with missing or conflicting evidence and logs the reason. The tool folder uses the effective Go version, while the next directory still names the runner Go.

## Findings

Eight repositories have produced different golangci-lint findings across runs. Some differences occurred with the **same harness**. Run `47895631199` records `sameHarness: true` against `47890459893` for Tencent/WeKnora and photoprism/photoprism. Run `47579182711` records it for photoprism/photoprism and sipeed/picoclaw. The newest measured side normally wins. Equal verifications preserve the stored side, and lint errors or failed steps cannot displace a clean side. Each run records disagreements in `findings-conflicts.jsonl`.

## Parity reuse

The `reuse_golangci` input of `vxaccept.yml` defaults to `on` after `verify` run `49694977028` reported `ready: true` in [`reuse-shadow.json`](../results/vxc-ce102a48/go1.27.3/top100-2026-11-28/runs/49694977028/reuse-shadow.json). The run accounted for all 100 planned repositories, with 71 equal live verifications, 29 misses, zero differences and zero verification errors. The readiness flag requires `accounted == planned`, `verified >= 50`, `different == 0` and `verificationErrors == 0`. Only equal live verifications count toward 50. Audits have a separate count. Choose `verify` or `off` per dispatch. `ready` is the gate of a `verify` run: an `on` run does not count reused sides as verified, so its `ready` can be false. A release with another producer finds no matching side and runs every golangci-lint side live until a run verifies them again.

| Mode | Action on a matching stored side |
|---|---|
| `off` | Skip lookup and run live. The aggregate still checks for possible matches. |
| `verify` | Run live, compare against the stored side and use the live result for both vxc comparisons. |
| `on` | Reuse only sides an earlier live run verified equal with the same producer and native fingerprint, and audit 10% of them live by default. A matching side without that proof runs live and is verified, which adds the proof. |

Both vxc sides always run. For `verify` and `on`, the cell runs `ACCEPT_SIDE=golangci vxaccept inputs -root <vxc> <owner/name>` in the side's environment. Lookup checks both `vxaccept` and `META.json` against `SHA256SUMS` and requires the harness hash to match `inputs.harness`. It checks the live key and stored provenance before fetching findings. Misses and older releases without `inputs` run live and record the reason in `sides/golangci.status.json`.

Before each golangci-lint side, `native.py` computes a SHA-256 fingerprint from these inputs.

- Sorted package name, architecture and version lines from `dpkg-query` for installed (held included) `*-dev`, `libc6`, `gcc*`, `g++*`, `cpp*`, `binutils*`, `pkgconf*`, `pkg-config`, `clang*` and `llvm*`.
- Sorted paths, sizes and SHA-256 hashes of files under `/usr/local/include`, `/usr/local/lib/pkgconfig` and `/usr/local/share/pkgconfig`; a symbolic link is recorded with its target, not followed.
- The machine architecture from `uname -m`.

Each live side records `native` in its CI and status records. Import copies it to provenance. Missing `dpkg-query`, an empty fingerprint or a missing or different stored fingerprint yields a `native` miss. Existing baselines need a live measurement before verification can begin.

Known limit: headers under `/usr/include` or `/opt` that no package owns, and environment such as `CGO_CFLAGS` or `PKG_CONFIG_PATH` that `vxaccept inputs` does not hash, are outside the fingerprint. Hosted runners do not change them between jobs of one image; the rotating audit is the check for the rest.

Lookup, shadow checks and import use the same baseline folder. They read the golangci-lint version from the tools in the inputs or side and the runner Go version from `header.txt`, falling back to `inputs.go`. If several registered sets pin the repository to that commit, the last set in alphabetical order wins. Lookup ignores all other folders.

When a verification or audit matches the stored result, key and native fingerprint, import appends `{run, producer, native}` to the stored side's `verified` list in provenance. Reimporting the same run adds no duplicate. The original findings and source run stay in place. In `on` mode a matching producer and native fingerprint in that list permit reuse. Reused sides carry `reused: {fromRun, producer, key}` in CI and status records. Import records the source under `golangciSide.stored` in results and comparisons and leaves findings and provenance unchanged.

Audits rotate by workflow run. The cell hashes `<key>:<GITHUB_RUN_ID>` with SHA-256, using `local` when the run ID is absent. It interprets the digest as an integer modulo 100 and audits buckets below `parity_reuse_audit_pct` (integer 0 through 100, default 10). Zero disables audits. Retries within a run select the same keys.

Before import, `parity_reuse.py shadow records run-out` reconciles the embedded CI, side status and cell status. It writes one row per planned repository in `reuse-shadow.json` and appends totals, reused repositories, source runs and errors to the report and Actions summary. A live shadow match includes `semanticEqual`. A miss includes a reason. A reused side supplies no independent comparison.

Both verification and audit use the live side. A disagreement (`verified: differs`) or a verification error fails the aggregate. Contradictory or unreadable status records count as verification errors. Upload and import still run. Import records the observed source run, key, producer, changed fields and both semantic hashes in `findings-conflicts.jsonl` even if the destination has changed. It also compares with the current destination. Once the conflict lands, quarantine forces live runs for that repository across all sets and producers.

Measured before this change: parity run `49431022517` (vxc `f8b51309`) against the stored sides of run `48100708524` (vxc `9ccb1ec9`, another producer). Comparing them as if the producers matched, the 71 eligible repositories outside quarantine had identical inputs and identical results; the one repository whose result differed, Tencent/WeKnora, is quarantined; the other 28 were not eligible or quarantined.

The released vxaccept binary carries the vxc commit, so its SHA256 (`inputs.harness`) changes even when the harness code stays the same. The **producer** is the SHA256 of the same build with `-buildvcs=false`. The release records it in `META.json` as `vxacceptProducerSha256`. The importer pairs it with the stamped vxaccept hash in `SHA256SUMS` and saves that mapping in `baselines/producers.json`. Shadow checks use the release producer only when the live side's `inputs.harness` matches the `vxaccept` entry in `SHA256SUMS`. They use provenance for stored sides. Shadow checks can fall back to the mapping by harness for either side. Preflight lookup allows that fallback only for the stored side.

The importer validates and stages producer updates before replacing any of those files. It replaces `producers.json` first, so an interrupted backfill can resume using the saved mapping.

The reuse key is the SHA256 of canonical JSON with sorted keys and compact separators. It contains the domain `vxaccept/golangci-reuse/1`, the producer and every field of `inputs` except `harness` and `digest`. The digest uses a random salt per cache. A missing policy, empty digest, nonempty `inputs.unidentified` or unknown producer prevents a match.

Both sides must use schema `vxc-accept/side/1`, name the `golangci` side and report `ci.class` as `ok`. A failed step under vxaccept's `Failures` rules, a lint error or a typecheck finding disqualifies the side. Stored sides must include all comparison and report fields, including the steps list and a `goVersion` matching `inputs.go`. The cell records an empty presets list when the harness omits it. The value of `lint.exit` must be 0 or 1 and `fmt.exit` must be 0 when `fmt.ran` is true. Every repository in any `results/**/findings-conflicts.jsonl` is quarantined, regardless of the harness. A missing LFS object counts as a shadow miss and stops an import that needs those findings.

Shadow checks for matching keys and import conflict detection use the same semantic fingerprint. It covers the lint exit, findings, formatter findings, presets, formatter execution, exit, changed files, diff hash and overrides. Two booleans record whether lint reported errors and whether any step failed. Finding order and changed-file order do not matter. Duplicate findings count. The fingerprint ignores timing, memory and raw error text.

## How a bench job decides

`vxaccept-bench.yml` has the input `reuse_golangci` (default on). The [A/A sentinels](bench.md#planning-the-waves) (`gohugoio/hugo` and `spf13/cobra` by default) always measure both tools. For every other repository, the job decides during the first side’s offline preflight, before timing any tool, which preserves the planned order on both odd and even waves.

1. `bench_stored.py check <checkout> --record <prepared.json>` checks the repository and preset, machine key, golangci-lint SHA-256, runner and effective Go versions, memory accounting and preflight kind. The workload includes the commit, working directory, configuration name, version and SHA-256, repository environment, compiled workload SHA-256, edit file and edited file SHA-256. The job hashes the planned edit without changing the cold source.
2. At least three distinct measured jobs must match. Copies of a line count once. Conflicting records for one job and lines without job identity cannot supply a measurement. All matching jobs must agree on the findings fingerprint, exit code and counts for each phase. Each job must also confirm that the unchanged run reproduced the edited run’s diagnostics. If any check fails, the job measures both tools and the data branch can add the new lines.
3. On a match the job skips golangci-lint. After vxc runs, `bench_stored.py confirm` checks the actual workload, machine, toolchain and preflight kind against the exact lines selected. Each line identifies the workflow run, attempt when present, job, wave, tool and repository. The job writes these pointers, the expected identities and confirmation status to `golangci-stored/stored.json`. If vxc leaves no readable record, confirmation still writes the planned wave and job ID, a `mismatch` status and the reason. A stored reference never becomes a measurement.

### Reading the historical comparison

The headline counts only same-job pairs. For the separate historical section, `bench_stored.py report` checks the repository, pin, preset and wave against the frozen plan. It repeats the preflight lookup on the checked-out `baselines/` tree using the checked vxc record. The pointer must name every matching line exactly once, in any order. The report recomputes counts, findings identities, medians and spreads from that full set. It gives a reason for each wave that fails these checks or the same-work, native execution or findings checks.

For each phase, the ratio is the stored golangci-lint wall-time median on that wave’s machine divided by the measured vxc wall time. A repository median needs at least three distinct waves with valid stored references. Every planned wave must pass, including waves that measured both tools live. All waves must share the same workload, edit and diagnostic identities for each phase. A missing, failed, mismatched, delegated or refused wave blocks the median. Live pairs contribute no ratios to the stored median.

The report also withholds the median whenever `bench-summary.json` marks the repository as non-comparable. This includes `missing` when every wave reused golangci-lint and `too-few-runs` when too few live pairs remain. The report keeps valid per-wave ratios and lists the reasons for exclusion. In `bench-stored.json` (schema `vxaccept-bench/stored/2`), each phase has a `waves` list with `ratio` and `range` per wave. The phase itself gets `ratio` and `range` only when the median is available.

With [run 48100731112](https://github.com/versatile-labs/acceptance/actions/runs/48100731112) excluded from the stored data through run 49393617525, 53 of its 207 jobs had timing matches. Calibration includes all 53, including two that fail the findings check for reuse. The absolute relative error was `abs(live golangci-lint / stored median - 1)`. The median cold error was 2.1% and the cold 90th percentile was 18.8%. The report rounds each phase’s largest observed error up to two decimal places in percent. JSON and Markdown round the lower bound down and the upper bound up to four decimal places.

| Phase | Largest error | Range for ratio R |
|---|---|---|
| Cold | 28.97% | 0.7103 R to 1.2897 R |
| Edit | 32.26% | 0.6774 R to 1.3226 R |
| Noop | 36.85% | 0.6315 R to 1.3685 R |

These ranges describe observed variation. They give no statistical guarantee or directional verdict.

## Before a release

```sh
VXC_SRC=~/Projects/versatile-sh/vxc scripts/vxaccept/rc.sh <vxc commit> v0.5.0
```

Set `PARITY_REUSE` and `PARITY_REUSE_AUDIT_PCT` to override the parity workflow defaults. `REUSE_GOLANGCI` controls bench reuse separately.

The script builds or reuses the `vxaccept-<shortsha>` release and waits for `vxaccept.yml` to finish. It dispatches `vxaccept-bench.yml` against that parity run. Set `PRESETS="staticcheck govet revive"` to add the preset benches. After all benches finish, `rc.sh` calls `data-land.sh` for the parity and bench run IDs and prints the promotion command. With automatic landing enabled, each run must match the dispatched workflow on `main` and have a creation timestamp later than dispatch. A concurrent dispatch of the same workflow can still match. Set `RC_LAND=0` to skip landing. Update the vxc docs and release notes, tag the release, then promote the result from an up-to-date checkout of `main`.

`vxaccept`, `vxaccept-bench`, and `vxtest-bench` share the `heavy-ci` concurrency group, so GitHub runs one at a time and replaces any older pending run when a new one queues. This includes benches dispatched by `scripts/vxaccept/rerun.sh`. Wait for the previous run to start or finish before dispatching manually or running `rerun.sh`. Within one invocation, `rc.sh` waits for completion before each successive dispatch and stops if a run is cancelled.

## From a measured commit to a release

The data for a release is collected before the release (`rc.sh`), then promoted once the tag exists:

```sh
scripts/vxaccept/result_promote.py results/vxc-<short commit>/go1.27.5/top100-2026-11-28 v0.5.0
```

It asks GitHub to compare the measured commit with the tag and refuses unless the tag descends from it and every changed file is under `docs/` or `changes/`, a `*.md`, or a `go.mod`, `go.sum` or `go.work` change whose every line names one of vxc's own modules (the release bumps them; `go.work` builds them from the local folders, so the code is the same). Anything else, a third-party dependency included, is refused, because the numbers would no longer describe the tag. The folder becomes `results/vxc-v0.5.0/…`, `RESULT.json` gains `release` (tag, its commit, the measured commit, the commits and files in between), later imports of that commit go to the release folder, and `HISTORY.md` shows the measured commit. Checked against v0.4.0: from its parent, 2 commits and 24 files, accepted.

## vxtest timing records

The `vxtest-bench` cohort uses the pins selected for each run from `accept/repos.jsonl`. Each line identifies the repository pin, repetition, tool, Go version, image OS and version, and the machine fields read by `machine_key`. It also carries the native fingerprint from `native.py`. The `harness` field is the SHA-256 of the sorted, compact JSON array of filename and SHA-256 pairs for `scripts/vxtest-bench/cell.sh`, `cgrun.sh`, `plan.sh` and `records.py`. The `acceptanceCommit` field records `GITHUB_SHA` for provenance, or null outside CI. Existing rows with an acceptance commit in `harness` remain readable and require fresh jobs to establish a reference under the file-based hash. The vxtest side records the vxc commit that built it.

Each measured phase includes its checkout commit, wall and CPU seconds, exit status, and hashes of the package and outcome sets observed in that side's Go JSON stream. The Go side stores its command in `goTest`, and the vxtest side stores its command in `vxTest`. Both are argument arrays. The phase also stores `cg_peak_kb`, `rss_kb` and `memsrc` (`cgroup` or `none`). The report uses the cgroup peak when available and falls back to RSS.

The package set includes packages from valid events. The outcome set contains package, test and action triples for test passes and failures. As in the parity check, sequences of six or more digits in test names become `N` before hashing. Package-level passes, failures and skips use an empty test name. Both hashes use SHA-256 over sorted, compact JSON arrays. A missing or unreadable stream yields null hashes. The record includes the parent checkout for PR-warm preparation, the selection base for vxtest PR phases and reasons for skipped phases. The workflow report uses the live measurements and existing parity checks.

The aggregate reads landed Go timing files from a separate sparse checkout of `main`. If that checkout fails, aggregation and the data push can proceed. The shadow visits timing files in numeric run order and considers only IDs smaller than the current run ID, so reruns exclude all stored attempts of their own run. Within a repository, the run ID and repetition identify a measurement job. Identical duplicates count once and conflicting phase measurements for a job are discarded. The shadow skips and counts malformed live and stored rows.

For each live Go phase, the shadow matches the repository, pin, phase name and checkout commit, Go version, normalized machine key, native fingerprint, runner image OS and version, exact `goTest` argument array, exit code, memory source and harness hash. Eligible phases have positive wall time, nonnegative CPU time and neither timeout nor OOM. For PR-warm and rerun, the preceding preparation or PR-warm Go phase in the same job must exit with code 0 and have neither timeout nor OOM.

After at least three matching jobs across at least two earlier runs, the shadow compares live wall time, CPU time and memory with their stored medians. It uses cgroup peak memory when available and RSS otherwise, as the live report does. The JSON reports matching job and run counts, uses integers for run IDs and marks whether the live measurement falls within the observed stored minimum and maximum. It expresses that range relative to the stored median. A zero median leaves the ratio and ratio range null. Hash comparisons check all selected jobs and record missing values and disagreements independently, including disagreements between stored jobs when the live hash is missing.

## How the runs record themselves

The aggregate jobs of `vxaccept.yml`, `vxaccept-bench.yml` and `vxtest-bench.yml` run `scripts/vxaccept/data-branch.sh`. It imports the run and pushes one commit by `github-actions[bot]` to `data/parity-<run id>`, `data/bench-<run id>` or `data/vxtest-<run id>`. Reruns append `-<attempt>`. A refused import leaves a warning and the run stays green. The job log lists [refused lines](#what-may-become-reference-data).

If the push from the run’s head fails and current `origin/main` contains that head, the script cherry-picks the data commit and retries the same branch. It regenerates `results/HISTORY.md` if that file is the only conflict. A commit failure, blocked retry, or failed retry fails the job.

Actions cannot open pull requests in this repository. From a local acceptance checkout with Git LFS installed and `gh` authenticated, preview pending branches or land selected runs with the same script that `rc.sh` uses.

```sh
scripts/vxaccept/data-land.sh --dry-run
scripts/vxaccept/data-land.sh <parity run id> <bench run id> <vxtest run id>
```

The fetch and push URLs for `origin` must point to `versatile-labs/acceptance` on GitHub. Omit the IDs to consider all remote data branches. A requested ID with no branch fails. For each kind and run ID, only the highest attempt with a branch is eligible. The script reports older attempts as superseded and keeps their branches even if it refuses the latest attempt. A merged landing pull request for a newer attempt keeps older attempts superseded after the newer branch is deleted.

The script checks the completed workflow, both bot email addresses, the run URL and the changed paths and modes, and requires a single parent on `origin/main` at or descended from the attempt’s head commit. It skips a branch if its head is already on `origin/main` or its landing pull request has merged.
For `data/vxtest-*` branches, the allowed files are the matching run's timing files under `baselines/go-test/`.

Each eligible attempt starts from a fresh `origin/main` in a temporary worktree. The importer, its dependencies and the checks run from that worktree. The script merges the source branch and regenerates `results/HISTORY.md` if that is the only conflict. For other conflicts it can re-import artifacts only for a single-attempt run. Missing artifacts, a refused import or a mismatch in the original measurements or provenance stops publication and keeps the source branch. A dry run previews the result without committing or publishing.

After the import, lookup and parity reuse tests pass, the script publishes `data-land/<kind>-<run id>-<attempt>` and merges its pull request at the tested commit. A retry reuses an existing target and any open pull request only if the tree matches. The script deletes a source branch only after confirming its head is on `origin/main`. It keeps re-imported branches. Your local checkout stays unchanged.

The workflows write reports to `run-out/` and upload them as `vxaccept-results`, `vxbench-results` or `vxtbench-results`.

## golangci-lint binary

[`versions.env`](../scripts/vxaccept/versions.env) pins golangci-lint 2.16.0 and Go 1.27.5. On Linux/amd64, [`golangci.sh`](../scripts/vxaccept/golangci.sh) first tries the `golangci-lint` asset under tag `golangci-lint-v2.16.0-go1.27.5`. It accepts only SHA-256 `5a3bb10bc4d42f7632e93688e04fceff6618a89baae95f54031c6843fce624e0`.

If the asset is missing or fails verification, the script builds from source with `CGO_ENABLED=0 GOTOOLCHAIN=local GOFLAGS=-trimpath go install github.com/golangci/golangci-lint/v2/cmd/golangci-lint@v2.16.0`. The Go checksum database verifies the modules. A different build hash produces a warning. Bench reuse requires the actual binary hash, and parity lookup also selects the version-specific findings folder. Runs with a new binary measure live until matching baselines exist.

## Why not the Actions cache

The Actions cache evicts entries unused for seven days, cannot be reviewed in a pull request, and a person cannot rerun what it holds. It may speed up steps that are not measured (module downloads before the timed runs), never hold the reference.

## Scripts

| Command | Does |
|---|---|
| `scripts/vxaccept/baseline_import.py --cache <dir> --bench-run <id> --parity-run <id>` | Downloads the runs' artifacts and appends them; idempotent (a run imported twice adds nothing). `--bench-dir`, `--parity-dir` and `--run-id` import a run already on disk. `--repo-set <name> <vxaccept tag>` registers a repository list from a release |
| `scripts/vxaccept/baseline_lookup.py <baseline folder> <owner/name> [--preset P] [--machine m.json] [--record r.json] [--preflight {list,legacy}]` | Median and spread per phase of the same-machine lines. `--record` matches the machine, workload, toolchain and preflight of a measured record. Without `--record`, lookup defaults to this machine and `--preflight list`. Use `--preflight legacy` for `-export` timings. Exit 3 when fewer than `--min` (3) lines match. |
| `scripts/vxaccept/bench_stored.py check`, `confirm`, `report` | The bench job's reuse of stored golangci-lint lines, and the report section that keeps them apart from same-job pairs |
| `scripts/vxaccept/reaggregate.sh <run id> <artifacts> <out> [parity run id]` | Runs the bench aggregate locally over a run's job artifacts, for a run cancelled before its aggregate |
| `scripts/vxaccept/rc.sh <vxc commit> [tag]` | Runs parity and benchmarks, lands their data unless `RC_LAND=0`, and prints the promotion command |
| `scripts/vxaccept/result_promote.py <result folder> <tag> [--allow <glob>]` | Renames a result measured at a commit after its release, when only docs, release notes or vxc module versions changed in between |
| `scripts/vxaccept/data-branch.sh bench <dir>`, `parity <dir> <report>` or `vxtest <dir>` | Imports the run and pushes it to a data branch |
| `scripts/vxaccept/data-land.sh [--dry-run] [run-id ...]` | Checks and merges pending data branches, optionally limited to selected runs |
| `scripts/vxaccept/rerun.sh <baseline folder> <owner/name> [preset] [vxc tag]` | Dispatches `vxaccept-bench.yml` for the target and the A/A sentinels with reuse off, then compares the target's golangci-lint measurements with stored lines from the same machine (`MAX_DEVIATION`, default 0.13) |

The data comes from every run whose artifacts were still kept on 2026-12-14:

| Source | Imported | Not imported, and why |
|---|---|---|
| `vxaccept-bench` runs with their workflow aggregate | 49393617525, 48573858593, 48573852560, 48572586290, 48100731112, 47983968215, 47916430849, 47907593179, 47851385722, 47586773509, 47452349223, 47448822264 | 46676957889, 46668133189: schema `record/1`, from before the findings fingerprint |
| `vxaccept-bench` runs cancelled before their aggregate, aggregated again with `reaggregate.sh` | 47890490511, 47890417646, 47565342802 | 46715102766: schema `record/1`; 47876233703: its vxaccept tag has no parity summary to check findings against |
| `vxaccept` parity runs | 31 runs from 46219735628 to 49411462957 | 46216656095, 46217184595, 46217500391: no golangci-lint sha256 recorded, so not shown to be the stored binary |

2,328 bench lines and 3,450 parity comparisons; every line and comparison of the first layout is in it.

## Git LFS

`*.gz` under `baselines/` and `results/` is stored in Git LFS (`.gitattributes`); today that is the golangci-lint findings, one file per repository, so one repository can be fetched alone. The aggregate job of `vxaccept.yml` checks out with LFS (about 1 MB). A run job uses `git lfs fetch --include=<path> --exclude=` only when the selected object is missing locally. Readers verify compressed size and SHA-256 against the pointer before decoding. For a smudged working copy they use the pointer at `HEAD`. A mismatch yields an `lfs` miss and stops any import or landing check that needs those bytes. This avoids downloading every repository’s findings for each cell. Locally, `git lfs install` once and `git lfs pull --include='baselines/**'` fetches the findings. The `.jsonl` lines stay in Git, so a pull request that adds measurements shows them as a diff.

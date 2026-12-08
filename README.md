# acceptance

Private. Runs `golangci-lint` v2.15.0 and `vxc lint` / `vxc fmt` over the 90 forked Go repositories in `versatile-labs` and compares them.

- Run: `gh workflow run acceptance.yml -R versatile-labs/acceptance -f repos='^(spf13|ollama)/' -f vxc_tag=vxc-72848924` (empty `repos` = all 90).
- Tools come from the release `vxc-<shortsha>` (vxc, vxc-typed, golangci-lint built with go1.27.3, SHA256SUMS). Go 1.27.3 with `GOTOOLCHAIN=auto` for every repository, so a go.mod that needs a newer Go gets the same toolchain for both tools. The vxfmt config is written beside the golangci-lint config. A config with no formatter gives fmt `N/A`; a config with a custom plugin gives `LIMIT` (known limit, not counted).
- Jobs run on `[self-hosted, vxc-accept]` ephemeral runners; `scripts/runner-loop.sh` mints a JIT config per job.
- Per-repo logic: `scripts/run-one.sh`; the report: `scripts/aggregate.sh` (every DIFF and ERROR listed).

## vxaccept

A second, separate workflow, `vxaccept.yml`, runs vxc's own acceptance harness (`vxaccept`, from vxc's `bench/cmd/vxaccept` and `accept/`) on GitHub-hosted `ubuntu-latest` runners: golangci-lint 2.15.0 against vxc reading the `.golangci.yml` (`vxc-readthrough`) and vxc after `vxc migrate` (`vxc-migrate`), on the repositories pinned in that vxc commit's `accept/repos.jsonl`. It changes none of the workflows, scripts or releases above; its files are `.github/workflows/vxaccept.yml` and `scripts/vxaccept/`, and its releases are tagged `vxaccept-<shortsha>`.

- Release: `VXC_SRC=<vxc checkout> TMPDIR=<dir> scripts/vxaccept/release.sh <vxc commit>` (Go 1.27.3) builds `vxc`, `vxc-typed`, `vxlint`, `vxfmt` and `vxaccept` with `CGO_ENABLED=0 -trimpath -buildvcs=true` (so `go version -m` shows the commit; when the commit has `bench/go.work`, `vxaccept` is built separately with `GOWORK=<src>/bench/go.work` and untracked `go.work.sum` files created by `go` are ignored by the clean-tree check), packs the commit's `accept/` folder as `accept.tar.gz`, writes `META.json` and `SHA256SUMS`, and publishes the pre-release `vxaccept-<shortsha>`. golangci-lint is not in the release: the `plan` job builds 2.15.0 from source with go1.27.3 (`scripts/vxaccept/golangci.sh`, `go install github.com/golangci/golangci-lint/v2/cmd/golangci-lint@v2.15.0`, checked by the Go checksum database) and hands the same binary to every job as the artifact `golangci-lint-go1.27.3`. The upstream release binary is built with go1.27.0, which cannot read go1.27.3 export data (go.dev/issue/81188), so its type-aware revive rules report nothing. The job header records the Go version it was built with.
- Run: `gh workflow run vxaccept.yml -R versatile-labs/acceptance -f vxc_tag=vxaccept-<shortsha> -f repos='^(junegunn/fzf|labstack/echo|spf13/cobra)$'` (empty `repos` = every repository that is not excluded). `baseline` names a local run under `accept/results/` of that commit to compare with. `exclude` leaves out the repositories that match its regex, for example the slowest ones run on another machine at the same time: run `scripts/vxaccept/cell.sh header|side <side>|compare <repo>` there with the same release (`scripts/vxaccept/tools.sh`) and `GOLANGCI_BIN` set to the run's `golangci-lint-go1.27.3` artifact, put each cell's folder next to the downloaded artifacts as `vxaccept-<owner>__<name>/`, and run `scripts/vxaccept/aggregate.sh` over all of them with a plan of every repository. Such cells carry `ranOn: local` and the summary lists them.
- Jobs: `plan` builds the matrix from `accept/repos.jsonl` of the release (large repositories first, with a disk cleanup); one job per repository, 15 at a time (the org shares 20 hosted jobs with the other workflows), runs `scripts/vxaccept/cell.sh` as separate steps: `header`, then one step per side with `vxaccept side` (`golangci`, `vxc-readthrough`, `vxc-migrate`, each `continue-on-error`, so a failing side never stops the others), then `compare`, the only step that decides the verdict; `aggregate` runs `vxaccept all -reuse -reuse-failed` over the downloaded side outputs (`scripts/vxaccept/aggregate.sh`), so `summary.json` and `report.md` are the harness's own, with that commit's `known-differences.jsonl` and `causes.jsonl`.
- Results: the artifact `vxaccept-results` holds `summary.json`, `report.md`, `runs.json` (one entry per job: class, reason, wall time, artifact link), `infra-failed.json` and `vs-baseline.md` (verdicts against the local run); `vs-baseline.md` is also the run's summary page.

### Classes

Each side gets its own class in `sides/<side>.status.json` (also under `ci` in its side JSON and in the job summary): `ok`, `crash` (the tool exited with a failure or panicked), `timeout`, `OOM` or `environment` (missing C header, network, disk, a clone that failed, a side that did not run), with its exit code, wall time, CPU time, peak RSS and number of findings. The cell then gets one class in its `status.json`: `identical`, `known`, `real difference`, `missing C header`, `environment`, `tool crash`, `timeout` or `OOM`. `timeout` (the cell's 330 minute budget, a side's share of it, or the harness's 90 minute step limit), `OOM` (the kernel OOM killer, or a step killed by a signal) and an `environment` failure with no comparison are infra-failed: they are left out of `summary.json`, listed in `infra-failed.json` and at the end of `report.md`, and never counted as a verdict. `known` is a cell whose every difference is a known one or an accepted cause of the vxc commit's `accept/causes.jsonl` (the same failure on both sides, a package the runner cannot load, a linter v1 never had); it is its own class, never `identical`. A job is red for every cell class except `identical`, `known` and `real difference`. The aggregate exits 1 when any repository has a difference nothing explains (verdict `different`).

The aggregate adds a robustness table per tool (how many repositories each side ran clean, crashed, timed out, went OOM or failed on the environment) and a table of the repositories where one tool completes and the other fails, in both directions (for example golangci-lint failing to type-check where vxc completes).

Timings in `vxaccept.yml` are from the same runner, run sequentially (`golangci` first, then `vxc` with warm caches): they are not a speed comparison. Use `vxaccept-bench.yml` for fair speed and memory measurements.

### Fair speed and memory benchmark (`vxaccept-bench.yml`)

`vxaccept-bench.yml` measures wall time, CPU time and peak memory of the whole process tree (cgroup v2 `memory.peak`, page cache included; the largest single-process RSS from `/usr/bin/time -v` is kept next to it) with separate GitHub-hosted `ubuntu-latest` jobs per repository × tool × run, reusing the same `vxaccept-<shortsha>` release assets and building `golangci-lint` 2.15.0 from source with Go 1.27.3:

- **Inputs:** `vxc_tag` (required), `repos` (regex, empty = all), `exclude` (regex), `runs` (2 to 5, default 3), `parity_run_id` (optional `vxaccept.yml` run ID to validate findings against; auto-discovered if omitted), `debug`.
- **Isolation and caches:** `go mod download` (and any `GOTOOLCHAIN` download) runs identically outside the timing on both sides; the timed runs then use `GOPROXY=off` and a pinned `GOTOOLCHAIN` (`local`, or the exact toolchain already downloaded), so a missing module fails on the spot instead of costing one side network time. An offline package-graph preflight runs outside timing, using a disposable build cache and the pinned config. The cold phase starts with empty build and result caches. The edited phase adds one deterministic Go declaration to a compiled, tracked file. The unchanged phase immediately repeats the edited run on that tool's caches. The archive contains the workload fingerprint and edit identity; a measured command must not change the tree. V2 configs use yq v4 for settings. A v1 configuration needs a separate equivalence gate.
- **Process tree and delegation:** every timed command runs in its own cgroup v2 scope (`systemd-run --scope`), so memory covers `vxlint` plus the `golangci-lint` it spawns when it delegates. Each timed VXC command uses a scoped executable probe. The record and archived trace count peer invocations and distinguish `run` from version and inventory calls. Native results have zero peer calls. Fallback includes at least one peer lint run and is summarized separately. A probe-only or mixed phase has no ratio.
- **Tool failures:** a timeout, OOM (from the scope's `memory.events`, not `dmesg`) or crash of one tool is a result: the repository becomes `tool-failed`, and per-tool counts by phase and reason are in the headline of the report.
- **Waves and matrix limits:** runs execute in waves (`run_1`, `run_2`, …, `run_N`; every job is its own runner, so job order has no effect) via `_vxaccept-bench-wave.yml`, chunked to stay well under the 256-job matrix cap, with `max-parallel: 15`. At least three unique pairs from the same planned waves are required for a ratio. A missing, out-of-plan, or duplicated result cannot be paired. The reported ratio is the median of the per-wave ratios.
- **Diagnostic equivalence:** the parity reference must pass, but a parity verdict alone is not sufficient. Cold runs must reproduce the reference counts and exit code. Both tools must emit the same diagnostic multiset and exit for each phase, and the unchanged run must reproduce the edited run. Every accepted fingerprint is recomputed from the archived normalized findings. The fingerprint preserves file, line, column, rule, message and duplicates. Only paths that vary between runners and equivalent rule names are normalized. Known parity differences do not waive benchmark output differences. Mismatched or missing fingerprints and typecheck diagnostics make a repository `not comparable`, with no speed ratio. Older benchmark records must be rerun to produce the new fingerprint.
- **Hardware and noise checks:** pair only records for the same planned wave, repository pin, configuration, toolchain, binary hashes, runner hardware, image and memory mode. The largest cohort is selected by unique pair count, and a tie emits no ratio. Native and fallback use separate A/A noise bands per cohort, phase and metric. A band needs at least three pairs from at least two repositories for each tool. A ratio outside the band is directional only if all its pairs agree.
- **Results:** `vxbench-results` holds `bench-summary.json`, `bench-report.md` (also written to the step summary) and `all-records.json`.

### When a job fails

Each job prints a header first (release, vxc commit, the SHA256 of each binary, `go version -m` of vxc and vxc-typed, golangci-lint and Go versions, `go env`, the repository and its pinned commit, the runner image, CPUs, RAM and disk, and the exact `vxaccept` command line) and writes a job summary with the verdicts, the class and reason, the top differences and the repro command. Its artifact `vxaccept-<owner>__<name>` is uploaded even when the job fails or is cancelled, and kept 30 days:

| File | Holds |
| --- | --- |
| `header.txt` | The header above |
| `status.json` | Cell class, reason, wall time, verdicts, and the status of each side |
| `sides/` | Per side: `status.json` (class, exit, wall, CPU, peak RSS, findings), `steps.tsv`, `errors.txt`, stdout, stderr, dmesg and OOM lines |
| `out/` | The side outputs (`golangci.json`, `vxc-readthrough.json`, `vxc-migrate.json`) and the comparisons, every difference included |
| `logs/` | stdout and stderr of every step: golangci-lint lint, fmt and migrate, vxlint on both vxc sides, vxc migrate, vxlint migrate and vxfmt migrate, vxfmt |
| `vxc.yml` | The config `vxc migrate` wrote |
| `errors.txt` | The lint errors of each side, `go list` and loader errors included |
| `steps.tsv` | Exit code, wall time, CPU time and peak RSS of every step of every side, as the harness measured them |
| `dmesg.txt`, `oom.txt` | The kernel log of the job, and its OOM killer lines |
| `repro.sh` | Reruns that cell, or one side of it, locally with the same release and commits |

To continue locally (linux/amd64, with curl, jq, git and Go 1.27.3 on PATH):

```sh
gh run download <run id> -R versatile-labs/acceptance -n vxaccept-<owner>__<name> -D cell
bash cell/<owner>__<name>/repro.sh work                  # the three sides and the comparisons
bash cell/<owner>__<name>/repro.sh work vxc-migrate      # one side only
```

`repro.sh` downloads `scripts/vxaccept/tools.sh` at the commit the job ran, fetches and verifies the same release, builds golangci-lint 2.15.0 the same way (so the binary hash can differ from the job's), and runs the same `vxaccept one` (or `vxaccept side` for one side); the outputs land in `work/cache/out/<owner>__<name>/`. The `debug` input traces the scripts and prints every log in the job log; for the runner's own debug log, use "Re-run jobs" with "Enable debug logging".

## Platform smoke (`platform-smoke.yml`)

Builds vxc from a commit of `versatile-sh/vxc` (`vxc_ref`, default `main`) and golangci-lint 2.15.0 with go1.27.3 on `macos-latest` (darwin/arm64), `ubuntu-24.04-arm` (linux/arm64) and `ubuntu-latest` (linux/amd64, the control), then runs `scripts/smoke/platform.sh` on a few small repositories of that commit's `accept/repos.jsonl`, cloned at their pinned commits. Per repository it compares standard output and exit code byte for byte: `golangci-lint run ./...` against `vxlint run ./...` (`lint`), the same with both caps at 0 (`lint-uncapped`), and `gofmt -l .` against `vxfmt -no-config -l .` (`fmt`). On a version 1 config, golangci-lint runs on a copy after `golangci-lint migrate --skip-validation`. The job summary has one row per platform, repository and check (SAME or DIFF); the artifact `smoke-<runner>` holds every output. A pull request that changes the workflow or the script runs it on vxc `main`.

- Run: `gh workflow run platform-smoke.yml -R versatile-labs/acceptance -f vxc_ref=<sha>` (optional `-f repos='spf13/cobra spf13/viper'`).

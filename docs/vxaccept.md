# vxaccept.yml: parity of findings

A separate workflow, `vxaccept.yml`, runs vxc's own acceptance harness (`vxaccept`, from vxc's `bench/cmd/vxaccept` and `accept/`) on GitHub-hosted `ubuntu-latest` runners: golangci-lint 2.15.0 against vxc reading the `.golangci.yml` (`vxc-readthrough`) and vxc after `vxc migrate` (`vxc-migrate`), on the repositories pinned in that vxc commit's `accept/repos.jsonl`. It changes none of the workflows, scripts or releases of [acceptance.yml](acceptance.md); its files are `.github/workflows/vxaccept.yml` and `scripts/vxaccept/`, and its releases are tagged `vxaccept-<shortsha>`.

## Release

`VXC_SRC=<vxc checkout> TMPDIR=<dir> scripts/vxaccept/release.sh <vxc commit>` (Go 1.27.3) builds `vxc`, `vxc-typed`, `vxlint`, `vxfmt` and `vxaccept` with `CGO_ENABLED=0 -trimpath -buildvcs=true` (so `go version -m` shows the commit; when the commit has `bench/go.work`, `vxaccept` is built separately with `GOWORK=<src>/bench/go.work` and untracked `go.work.sum` files created by `go` are ignored by the clean-tree check), packs the commit's `accept/` folder as `accept.tar.gz`, writes `META.json` and `SHA256SUMS`, and publishes the pre-release `vxaccept-<shortsha>`.

The release also builds vxaccept with `-buildvcs=false` in scratch space. Only its SHA256 goes into `META.json` as `vxacceptProducerSha256` for [parity reuse checks](baselines.md#parity-reuse).

golangci-lint is not in the release: the `plan` job builds 2.15.0 from source with go1.27.3 (`scripts/vxaccept/golangci.sh`, `go install github.com/golangci/golangci-lint/v2/cmd/golangci-lint@v2.15.0`, checked by the Go checksum database) and hands the same binary to every job as the artifact `golangci-lint-go1.27.3`. The upstream release binary is built with go1.27.0, which cannot read go1.27.3 export data (go.dev/issue/81188), so its type-aware revive rules report nothing. The job header records the Go version it was built with.

## Run

`gh workflow run vxaccept.yml -R versatile-labs/acceptance -f vxc_tag=vxaccept-<shortsha> -f repos='^(junegunn/fzf|labstack/echo|spf13/cobra)$'` (empty `repos` = every repository that is not excluded).

- `reuse_golangci` defaults to `verify`. It checks matching [stored sides](baselines.md#parity-reuse) against live results. Set `off` to skip lookup. In `on` mode, a matching side runs live until its provenance has a `verified` entry for the current producer and native fingerprint. Equal verifications and audits append `{run, producer, native}` to that list and preserve the original side. Misses always run live, including releases without `vxaccept inputs`.
- **Switch the default to `on` only after a `verify` run reports `ready: true` in `reuse-shadow.json`.** This requires all planned repositories accounted for, at least 50 equal verifications, zero differences and zero verification errors.
- `parity_reuse_audit_pct` selects live audits of reusable sides in `on` mode (integer 0 through 100, default 10). Zero disables audits. Sampling hashes the key with the workflow run ID (`local` outside Actions), so it rotates across runs and repeats within a run. For `rc.sh`, use `PARITY_REUSE` and `PARITY_REUSE_AUDIT_PCT`. Unset variables leave workflow defaults in effect.
- `baseline` names a local run under `accept/results/` of that commit to compare with.
- `exclude` leaves out the repositories that match its regex, for example the slowest ones run on another machine at the same time: run `scripts/vxaccept/cell.sh header|side <side>|compare <repo>` there with the same release (`scripts/vxaccept/tools.sh`) and `GOLANGCI_BIN` set to the run's `golangci-lint-go1.27.3` artifact, put each cell's folder next to the downloaded artifacts as `vxaccept-<owner>__<name>/`, and run `scripts/vxaccept/aggregate.sh` over all of them with a plan of every repository. Such cells carry `ranOn: local` and the summary lists them.

## Jobs

`plan` builds the matrix from `accept/repos.jsonl` of the release (large repositories first, with a disk cleanup); one job per repository, 15 at a time (the org shares 20 hosted jobs with the other workflows), runs `scripts/vxaccept/cell.sh` as separate steps:

1. `header`.
2. One step per side with `vxaccept side` or a stored golangci-lint result (`golangci`, `vxc-readthrough`, `vxc-migrate`), each `continue-on-error`, so a failing side never stops the others.
3. `compare`, the only step that decides the verdict.

`aggregate` runs `vxaccept all -replay` over the downloaded side outputs (`scripts/vxaccept/aggregate.sh`), so `summary.json` and `report.md` are the harness's own, with that commit's `known-differences.jsonl` and `causes.jsonl`.

Each live golangci-lint side records `native` in its CI and status records. Import stores this fingerprint in provenance. It covers native development and toolchain package versions, local headers and pkg-config files, and machine architecture. An unavailable `dpkg-query`, absent fingerprint or mismatch forces a live run.

The aggregate saves the release's `META.json` and `SHA256SUMS` beside the report. The golangci-lint reuse step reports matches, equal verifications, audits, errors and each reused repository with its source run. Verification and audit disagreements or errors fail the aggregate. Import records observed disagreements even if the destination has changed. A landed conflict quarantines the repository from future reuse.

## Results

The artifact `vxaccept-results` holds `META.json`, `SHA256SUMS`, `summary.json`, `report.md`, `reuse-shadow.json` (per-repository decisions and totals), `runs.json` (one entry per job: class, reason, wall time, artifact link), `infra-failed.json` and `vs-baseline.md` (verdicts against the local run). The summary page includes `vs-baseline.md` and the reuse report.

## Classes

Each side gets its own class in `sides/<side>.status.json` (also under `ci` in its side JSON and in the job summary): `ok`, `crash` (the tool exited with a failure or panicked), `timeout`, `OOM` or `environment` (missing C header, network, disk, a clone that failed, a side that did not run), with its exit code, wall time, CPU time, peak RSS and number of findings. The cell then gets one class in its `status.json`: `identical`, `known`, `real difference`, `missing C header`, `environment`, `tool crash`, `timeout` or `OOM`.

- `timeout` (the cell's 330 minute budget, a side's share of it, or the harness's 90 minute step limit), `OOM` (the kernel OOM killer, or a step killed by a signal) and an `environment` failure with no comparison are infra-failed: they are left out of `summary.json`, listed in `infra-failed.json` and at the end of `report.md`, and never counted as a verdict.
- `known` is a cell whose every difference is a known one or an accepted cause of the vxc commit's `accept/causes.jsonl` (the same failure on both sides, a package the runner cannot load, a linter v1 never had); it is its own class, never `identical`.
- A job is red for every cell class except `identical`, `known` and `real difference`. The aggregate exits 1 when any repository has a difference nothing explains (verdict `different`).

The aggregate adds a robustness table per tool for live sides (how many repositories each side ran clean, crashed, timed out, went OOM or failed on the environment) and a table of the repositories where one tool completes and the other fails, in both directions (for example golangci-lint failing to type-check where vxc completes). This second table labels reused sides `ok (reused)` so vxc failures remain visible.

Live sides run sequentially on one runner. Reused golangci-lint timings and memory in the harness report belong to the source run. The cell omits live metrics for those sides and records `reused: {fromRun, producer, key}` in the side status and `ci` block. Use [`vxaccept-bench.yml`](bench.md) for fair speed and memory measurements.

## When a job fails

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

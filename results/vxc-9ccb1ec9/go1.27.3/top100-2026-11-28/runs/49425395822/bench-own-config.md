# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 2 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-9ccb1ec9` (vxc `9ccb1ec9131f`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/49425395822
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/48100708524
- **Runner label:** `ubuntu-26.04` | **Total jobs collected:** 20 | **Global modal CPU:** `AMD EPYC 7763 64-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 7763 64-Core Processor | 4 | 8 | 15983 / 15983 |
| AMD EPYC 9V74 80-Core Processor | 4 | 5 | 15983 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 5 | 15700 / 15700 |
| AMD EPYC 9V45 96-Core Processor | 4 | 2 | 15983 / 15983 |

> **Noise band not measured, verdicts not assessed.** No A/A pair produced a usable band, so no ratio is classified as faster, slower or tie; the ratios below are raw medians.

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| spf13/cobra | golangci | cold | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 2 | 1.012x (1.006..1.019) | 1.016x (1.016..1.016) | 0.973x (0.938..1.008) |
| spf13/cobra | golangci | edit | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 2 | 1.026x (1.024..1.029) | 1.014x (1.011..1.018) | 1.034x (1.024..1.044) |
| spf13/cobra | golangci | noop | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 2 | 1.010x (1.000..1.024) | 1.016x (1.000..1.035) | 1.004x (0.994..1.015) |
| spf13/cobra | vxc | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 2 | 1.010x (0.954..1.052) | 0.994x (0.968..1.012) | 0.959x (0.946..0.973) |
| spf13/cobra | vxc | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 2 | 1.138x (1.000..1.239) | 1.005x (0.971..1.031) | 1.052x (0.993..1.113) |
| spf13/cobra | vxc | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 2 | 1.000x (0.889..1.083) | 1.000x (0.938..1.046) | 1.003x (0.981..1.025) |


## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **0 / 4** (not comparable: 4 — tool failed: 0, same-work: 0, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 3, missing: 1). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | - | - | - | 0 | 0 | 0 | 0 |
| cold | cpu | - | - | - | 0 | 0 | 0 | 0 |
| cold | mem | - | - | - | 0 | 0 | 0 | 0 |
| edit | wall | - | - | - | 0 | 0 | 0 | 0 |
| edit | cpu | - | - | - | 0 | 0 | 0 | 0 |
| edit | mem | - | - | - | 0 | 0 | 0 | 0 |
| noop | wall | - | - | - | 0 | 0 | 0 | 0 |
| noop | cpu | - | - | - | 0 | 0 | 0 | 0 |
| noop | mem | - | - | - | 0 | 0 | 0 | 0 |

## Fallback only (separate from native)

- cold: no comparable fallback pairs.
- edit: no comparable fallback pairs.
- noop: no comparable fallback pairs.

## Repositories where vxc is slower (wall time, outside A/A noise)

Not assessed: noise band not measured.

### Cold (0)

None.

### Edit (0)

None.

### Noop (0)

None.

## Per-repository results — cold

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=2) |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2) |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=2) |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2) |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=2) |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2) |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |

## Not comparable repositories (4)

| Repository | Kind | Reason |
| --- | --- | --- |
| labstack/echo | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | missing | missing records (golangci=0, vxc=2) |
| spf13/cobra | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2) |
| spf13/viper | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

## vxc against stored golangci-lint lines (not same-job pairs)

golangci-lint was not run again for 3 repositories: their reference is the median of at least 3 golangci-lint lines measured earlier on the same machine (CPU model, vCPUs, RAM, cloud, GOMAXPROCS) with the same golangci-lint binary, Go and workload. Checked against golangci-lint measured live in the same jobs (run 48100731112, its own lines left out), the stored median was 2.1% off at the median and within 19% for 90% of 53 jobs, so a speedup within that margin is marked a tie; the headline above counts only same-job pairs.

| Repository | Waves | Stored lines | Machine | cold vxc / stored golangci | Speedup | Problem |
|---|---|---|---|---|---|---|
| junegunn/fzf | 2 | 5 | AMD EPYC 7763 64-Core Processor | 9.36s / 15.89s | 1.7x | - |
| labstack/echo | 1 | 3 | AMD EPYC 9V74 80-Core Processor | 2.81s / 19.41s | 6.91x | - |
| spf13/viper | 1 | 4 | AMD EPYC 7763 64-Core Processor | 4.40s / 24.41s | 5.55x | - |

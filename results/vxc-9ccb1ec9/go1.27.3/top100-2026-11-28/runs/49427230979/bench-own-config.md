# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 2 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-9ccb1ec9` (vxc `9ccb1ec9131f`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/49427230979
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/48100708524
- **Runner label:** `ubuntu-26.04` | **Total jobs collected:** 21 | **Global modal CPU:** `AMD EPYC 9V45 96-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V45 96-Core Processor | 4 | 8 | 15983 / 15983 |
| AMD EPYC 9V74 80-Core Processor | 4 | 5 | 15983 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 4 | 15700 / 15700 |
| AMD EPYC 7763 64-Core Processor | 4 | 2 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 2 | 15982 / 15982 |

> **Noise band not measured, verdicts not assessed.** No A/A pair produced a usable band, so no ratio is classified as faster, slower or tie; the ratios below are raw medians.

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| spf13/cobra | golangci | cold | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 2 | 0.957x (0.928..0.994) | 1.010x (1.007..1.012) | 1.010x (1.000..1.022) |
| spf13/cobra | golangci | edit | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 2 | 1.013x (0.942..1.108) | 1.038x (0.989..1.100) | 1.017x (0.968..1.068) |
| spf13/cobra | golangci | noop | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 2 | 0.923x (0.855..1.024) | 1.022x (1.010..1.037) | 0.972x (0.949..0.996) |
| spf13/cobra | vxc | cold | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 2 | 1.006x (1.003..1.011) | 1.013x (1.007..1.023) | 0.981x (0.971..0.991) |
| spf13/cobra | vxc | edit | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 2 | 1.063x (1.023..1.127) | 1.039x (1.008..1.088) | 1.041x (0.973..1.119) |
| spf13/cobra | vxc | noop | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 2 | 1.053x (1.000..1.143) | 1.056x (1.000..1.091) | 1.010x (1.002..1.017) |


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
| labstack/echo | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=2) |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2) |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2) |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| labstack/echo | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=2) |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2) |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2) |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| labstack/echo | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=2) |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2) |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2) |

## Not comparable repositories (4)

| Repository | Kind | Reason |
| --- | --- | --- |
| labstack/echo | missing | missing records (golangci=0, vxc=2) |
| junegunn/fzf | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2) |
| spf13/viper | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2) |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

## vxc against stored golangci-lint lines (not same-job pairs)

golangci-lint was not run again for 2 repositories: their reference is the median of at least 3 golangci-lint lines measured earlier on the same machine (CPU model, vCPUs, RAM, cloud, GOMAXPROCS) with the same golangci-lint binary, Go and workload. Checked against golangci-lint measured live in the same jobs (run 48100731112, its own lines left out), the stored median was 2.1% off at the median and within 19% for 90% of 53 jobs, so a speedup within that margin is marked a tie; the headline above counts only same-job pairs.

Each wave is compared with the stored lines of the machine it ran on; the speedup is the median of the per-wave ratios.

| Repository | Wave: machine, cold vxc / stored golangci | Stored lines (fewest) | Cold speedup | Problem |
|---|---|---|---|---|
| junegunn/fzf | 2: AMD EPYC 9V74 80-Core Processor, 11.57s / 12.59s | 4 | 1.09x tie, within margin | - |
| labstack/echo | 1: AMD EPYC 9V74 80-Core Processor, 2.78s / 19.41s<br>2: AMD EPYC 9V74 80-Core Processor, 2.99s / 19.41s | 3 | 6.74x (6.49 to 6.98) | - |

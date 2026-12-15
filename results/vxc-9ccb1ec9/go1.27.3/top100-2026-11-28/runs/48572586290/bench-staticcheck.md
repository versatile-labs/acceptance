# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-9ccb1ec9` (vxc `9ccb1ec9131f`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/48572586290
- **Parity reference:** none: preset staticcheck; golangci-lint and vxc must produce identical normalized findings on every measured run (a difference makes the repository not comparable)
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 6 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 4 | 15983 / 15983 |
| AMD EPYC 7763 64-Core Processor | 4 | 2 | 15983 / 15983 |

> **Noise band not measured, verdicts not assessed.** No A/A pair produced a usable band, so no ratio is classified as faster, slower or tie; the ratios below are raw medians.

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Noise band not measured: no A/A repository was included in this run.

## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **1 / 1** (not comparable: 0 — tool failed: 0, same-work: 0, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 0, missing: 0). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **21.65x** | 21.65x | 21.65x / 21.65x | 0 | 0 | 0 | 1 |
| cold | cpu | **23.90x** | 23.90x | 23.90x / 23.90x | 0 | 0 | 0 | 1 |
| cold | mem | **7.43x** | 7.43x | 7.43x / 7.43x | 0 | 0 | 0 | 1 |
| edit | wall | **3.93x** | 3.93x | 3.93x / 3.93x | 0 | 0 | 0 | 1 |
| edit | cpu | **4.00x** | 4.00x | 4.00x / 4.00x | 0 | 0 | 0 | 1 |
| edit | mem | **9.51x** | 9.51x | 9.51x / 9.51x | 0 | 0 | 0 | 1 |
| noop | wall | **1.57x** | 1.57x | 1.57x / 1.57x | 0 | 0 | 0 | 1 |
| noop | cpu | **1.79x** | 1.79x | 1.79x / 1.79x | 0 | 0 | 0 | 1 |
| noop | mem | **0.91x** | 0.91x | 0.91x / 0.91x | 0 | 0 | 0 | 1 |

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
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 647.84 / **654.04** / 833.80 | 29.73 / **30.24** / 38.51 | 21.65x (not assessed) | 23.90x (not assessed) | 7.43x (not assessed) | native |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 28.24 / **29.87** / 37.19 | 7.47 / **7.53** / 9.46 | 3.93x (not assessed) | 4.00x (not assessed) | 9.51x (not assessed) | native |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 5.94 / **6.04** / 7.52 | 3.83 / **3.88** / 4.78 | 1.57x (not assessed) | 1.79x (not assessed) | 0.91x (not assessed) | native |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

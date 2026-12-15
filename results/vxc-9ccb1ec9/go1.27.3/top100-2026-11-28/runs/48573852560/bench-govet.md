# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-9ccb1ec9` (vxc `9ccb1ec9131f`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/48573852560
- **Parity reference:** none: preset govet; golangci-lint and vxc must produce identical normalized findings on every measured run (a difference makes the repository not comparable)
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 6 | **Global modal CPU:** `AMD EPYC 7763 64-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 7763 64-Core Processor | 4 | 4 | 15983 / 15983 |
| AMD EPYC 9V45 96-Core Processor | 4 | 2 | 15983 / 15983 |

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
| cold | wall | **29.63x** | 29.63x | 29.63x / 29.63x | 0 | 0 | 0 | 1 |
| cold | cpu | **33.78x** | 33.78x | 33.78x / 33.78x | 0 | 0 | 0 | 1 |
| cold | mem | **7.42x** | 7.42x | 7.42x / 7.42x | 0 | 0 | 0 | 1 |
| edit | wall | **1.81x** | 1.81x | 1.81x / 1.81x | 0 | 0 | 0 | 1 |
| edit | cpu | **1.77x** | 1.77x | 1.77x / 1.77x | 0 | 0 | 0 | 1 |
| edit | mem | **4.11x** | 4.11x | 4.11x / 4.11x | 0 | 0 | 0 | 1 |
| noop | wall | **1.44x** | 1.44x | 1.44x / 1.44x | 0 | 0 | 0 | 1 |
| noop | cpu | **1.72x** | 1.72x | 1.72x / 1.72x | 0 | 0 | 0 | 1 |
| noop | mem | **1.00x** | 1.00x | 1.00x / 1.00x | 0 | 0 | 0 | 1 |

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
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 533.10 / **773.31** / 800.96 | 17.62 / **26.60** / 27.03 | 29.63x (not assessed) | 33.78x (not assessed) | 7.42x (not assessed) | native |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 9.44 / **13.12** / 13.57 | 5.21 / **7.36** / 7.43 | 1.81x (not assessed) | 1.77x (not assessed) | 4.11x (not assessed) | native |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 4.70 / **6.68** / 6.77 | 3.27 / **4.67** / 4.71 | 1.44x (not assessed) | 1.72x (not assessed) | 1.00x (not assessed) | native |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

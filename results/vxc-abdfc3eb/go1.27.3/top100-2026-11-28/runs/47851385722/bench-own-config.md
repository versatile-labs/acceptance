# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-abdfc3eb` (vxc `abdfc3eb5e44`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/47851385722
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/47851363991
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 12 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 6 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 2 | 15982 / 15982 |
| AMD EPYC 7763 64-Core Processor | 4 | 2 | 15983 / 15983 |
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

Comparable repositories: **2 / 2** (not comparable: 0 — tool failed: 0, same-work: 0, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 0, missing: 0). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **2.14x** | 2.06x | 1.56x / 2.73x | 0 | 0 | 0 | 2 |
| cold | cpu | **2.65x** | 2.55x | 1.93x / 3.37x | 0 | 0 | 0 | 2 |
| cold | mem | **2.63x** | 2.36x | 1.47x / 3.79x | 0 | 0 | 0 | 2 |
| edit | wall | **2.61x** | 2.35x | 1.47x / 3.75x | 0 | 0 | 0 | 2 |
| edit | cpu | **3.73x** | 3.22x | 1.84x / 5.62x | 0 | 0 | 0 | 2 |
| edit | mem | **2.23x** | 1.94x | 1.13x / 3.33x | 0 | 0 | 0 | 2 |
| noop | wall | **1.45x** | 1.40x | 1.06x / 1.85x | 0 | 0 | 0 | 2 |
| noop | cpu | **1.71x** | 1.67x | 1.35x / 2.08x | 0 | 0 | 0 | 2 |
| noop | mem | **1.01x** | 0.97x | 0.71x / 1.32x | 0 | 0 | 0 | 2 |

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
| ethereum/go-ethereum | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 121.61 / **144.09** / 144.78 | 44.53 / **51.75** / 55.01 | 2.73x (not assessed) | 3.37x (not assessed) | 3.79x (not assessed) | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 67.09 / **75.48** / 83.72 | 43.50 / **48.43** / 53.39 | 1.56x (not assessed) | 1.93x (not assessed) | 1.47x (not assessed) | native |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ethereum/go-ethereum | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 4.20 / **4.54** / 4.56 | 1.07 / **1.21** / 1.29 | 3.75x (not assessed) | 5.62x (not assessed) | 3.33x (not assessed) | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.08 / **1.27** / 1.32 | 0.77 / **0.81** / 0.90 | 1.47x (not assessed) | 1.84x (not assessed) | 1.13x (not assessed) | native |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ethereum/go-ethereum | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.05 / **1.26** / 1.48 | 0.99 / **1.21** / 1.23 | 1.06x (not assessed) | 1.35x (not assessed) | 0.71x (not assessed) | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.96 / **1.04** / 1.08 | 0.52 / **0.53** / 0.61 | 1.85x (not assessed) | 2.08x (not assessed) | 1.32x (not assessed) | native |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

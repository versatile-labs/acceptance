# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-732305e6` (vxc `732305e61837`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/47907593179
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/47907560397
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 30 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 18 | 15983 / 15983 |
| AMD EPYC 7763 64-Core Processor | 4 | 4 | 15983 / 15983 |
| AMD EPYC 9V45 96-Core Processor | 4 | 4 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 2 | 15982 / 15982 |
| Intel(R) Xeon(R) 6975P-C | 4 | 2 | 15700 / 15700 |

> **Noise band not measured, verdicts not assessed.** No A/A pair produced a usable band, so no ratio is classified as faster, slower or tie; the ratios below are raw medians.

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| spf13/cobra | golangci | cold | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 0.997x (0.997..1.013) | 0.998x (0.998..1.008) | 1.031x (0.958..1.031) |
| spf13/cobra | golangci | edit | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 0.926x (0.926..1.042) | 0.987x (0.987..1.002) | 1.048x (1.033..1.125) |
| spf13/cobra | golangci | noop | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 1.000x (0.954..1.167) | 0.988x (0.952..1.038) | 1.015x (0.986..1.022) |
| spf13/cobra | vxc | cold | AMD EPYC 9V74 80-Core Processor | 3 | 0.935x (0.865..1.004) | 1.000x (1.000..1.022) | 1.058x (1.054..1.068) |
| spf13/cobra | vxc | edit | AMD EPYC 9V74 80-Core Processor | 3 | 0.907x (0.870..0.947) | 0.983x (0.972..1.006) | 0.979x (0.957..1.013) |
| spf13/cobra | vxc | noop | AMD EPYC 9V74 80-Core Processor | 3 | 0.818x (0.474..1.182) | 1.000x (0.944..1.000) | 0.990x (0.976..1.012) |


## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **3 / 3** (not comparable: 0 — tool failed: 0, same-work: 0, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 0, missing: 0). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **2.78x** | 2.68x | 1.51x / 4.59x | 0 | 0 | 0 | 3 |
| cold | cpu | **3.40x** | 3.35x | 1.90x / 5.79x | 0 | 0 | 0 | 3 |
| cold | mem | **1.62x** | 2.06x | 1.42x / 3.77x | 0 | 0 | 0 | 3 |
| edit | wall | **2.46x** | 2.44x | 1.42x / 4.17x | 0 | 0 | 0 | 3 |
| edit | cpu | **2.62x** | 3.02x | 1.82x / 5.77x | 0 | 0 | 0 | 3 |
| edit | mem | **1.18x** | 1.50x | 0.99x / 2.88x | 0 | 0 | 0 | 3 |
| noop | wall | **1.63x** | 2.19x | 1.07x / 6.00x | 0 | 0 | 0 | 3 |
| noop | cpu | **2.02x** | 2.51x | 1.37x / 5.74x | 0 | 0 | 0 | 3 |
| noop | mem | **1.30x** | 1.26x | 0.64x / 2.42x | 0 | 0 | 0 | 3 |

## Fallback only (separate from native)

- cold: no comparable fallback pairs.
- edit: no comparable fallback pairs.
- noop: no comparable fallback pairs.

**Single-CPU check** (`AMD EPYC 9V74 80-Core Processor`): 1 repositories.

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
| ethereum/go-ethereum | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 149.16 / **180.68** / 185.64 | 53.78 / **65.00** / 66.30 | 2.78x (not assessed) | 3.40x (not assessed) | 3.77x (not assessed) | native |
| JuliusBrussee/caveman | AMD EPYC 9V74 80-Core Processor | 3/3 | 63.38 / **64.90** / 78.23 | 41.11 / **43.18** / 51.93 | 1.51x (not assessed) | 1.90x (not assessed) | 1.42x (not assessed) | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 8.88 / **10.56** / 14.08 | 1.80 / **2.30** / 3.22 | 4.59x (not assessed) | 5.79x (not assessed) | 1.62x (not assessed) | native |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ethereum/go-ethereum | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 5.29 / **5.50** / 6.27 | 1.27 / **1.41** / 1.49 | 4.17x (not assessed) | 5.77x (not assessed) | 2.88x (not assessed) | native |
| JuliusBrussee/caveman | AMD EPYC 9V74 80-Core Processor | 3/3 | 1.03 / **1.07** / 1.31 | 0.74 / **0.74** / 0.92 | 1.42x (not assessed) | 1.82x (not assessed) | 1.18x (not assessed) | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.37 / **1.77** / 2.04 | 0.56 / **0.66** / 0.83 | 2.46x (not assessed) | 2.62x (not assessed) | 0.99x (not assessed) | native |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ethereum/go-ethereum | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.25 / **1.47** / 1.51 | 1.22 / **1.32** / 1.41 | 1.07x (not assessed) | 1.37x (not assessed) | 0.64x (not assessed) | native |
| JuliusBrussee/caveman | AMD EPYC 9V74 80-Core Processor | 3/3 | 0.84 / **0.92** / 1.06 | 0.51 / **0.54** / 0.65 | 1.63x (not assessed) | 2.02x (not assessed) | 1.30x (not assessed) | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.42 / **0.65** / 0.65 | 0.07 / **0.09** / 0.12 | 6.00x (not assessed) | 5.74x (not assessed) | 2.42x (not assessed) | native |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

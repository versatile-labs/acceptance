# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-e6e69687` (vxc `e6e6968774fc`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/47452349223
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/47448335782
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 30 | **Global modal CPU:** `AMD EPYC 7763 64-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 7763 64-Core Processor | 4 | 14 | 15983 / 15983 |
| AMD EPYC 9V74 80-Core Processor | 4 | 6 | 15983 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 4 | 15700 / 15700 |
| AMD EPYC 9V45 96-Core Processor | 4 | 4 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 2 | 15982 / 15982 |

> **Noise band not measured, verdicts not assessed.** No A/A pair produced a usable band, so no ratio is classified as faster, slower or tie; the ratios below are raw medians.

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| spf13/cobra | golangci | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 0.965x (0.965..1.035) | 0.976x (0.976..1.008) | 1.061x (1.000..1.091) |
| spf13/cobra | golangci | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 0.944x (0.944..1.071) | 0.983x (0.983..1.035) | 0.996x (0.950..1.024) |
| spf13/cobra | golangci | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 1.037x (0.978..1.037) | 1.019x (0.989..1.019) | 0.963x (0.953..1.030) |
| spf13/cobra | vxc | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.028x (0.904..1.028) | 1.012x (0.986..1.012) | 1.021x (0.917..1.171) |
| spf13/cobra | vxc | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.028x (0.842..1.211) | 0.994x (0.994..1.015) | 0.968x (0.928..1.045) |
| spf13/cobra | vxc | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 0.930x (0.887..1.032) | 1.000x (0.949..1.014) | 1.016x (1.015..1.039) |


## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **3 / 3** (not comparable: 0 — tool failed: 0, same-work: 0, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 0, missing: 0). vxlint delegated to golangci-lint in 2 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **1.41x** | 1.41x | 1.41x / 1.41x | 0 | 0 | 0 | 1 |
| cold | cpu | **1.53x** | 1.53x | 1.53x / 1.53x | 0 | 0 | 0 | 1 |
| cold | mem | **0.95x** | 0.95x | 0.95x / 0.95x | 0 | 0 | 0 | 1 |
| edit | wall | **5.09x** | 5.09x | 5.09x / 5.09x | 0 | 0 | 0 | 1 |
| edit | cpu | **6.61x** | 6.61x | 6.61x / 6.61x | 0 | 0 | 0 | 1 |
| edit | mem | **2.79x** | 2.79x | 2.79x / 2.79x | 0 | 0 | 0 | 1 |
| noop | wall | **1.73x** | 1.73x | 1.73x / 1.73x | 0 | 0 | 0 | 1 |
| noop | cpu | **1.93x** | 1.93x | 1.93x / 1.93x | 0 | 0 | 0 | 1 |
| noop | mem | **1.79x** | 1.79x | 1.79x / 1.79x | 0 | 0 | 0 | 1 |

## Fallback only (separate from native)

- cold: 2 repositories, median wall ratio 5.80x, 0 faster, 0 slower, 0 ties, 2 not assessed.
- edit: 2 repositories, median wall ratio 2.65x, 0 faster, 0 slower, 0 ties, 2 not assessed.
- noop: 2 repositories, median wall ratio 1.22x, 0 faster, 0 slower, 0 ties, 2 not assessed.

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
| gin-gonic/gin* | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 31.05 / **44.57** / 44.62 | 4.09 / **5.81** / 5.84 | 7.63x (not assessed) | 7.27x (not assessed) | 4.55x (not assessed) | fallback |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 10.66 / **15.63** / 16.43 | 7.56 / **11.19** / 11.65 | 1.41x (not assessed) | 1.53x (not assessed) | 0.95x (not assessed) | native |
| spf13/cobra* | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 10.59 / **13.66** / 14.12 | 2.67 / **3.47** / 3.50 | 3.97x (not assessed) | 4.09x (not assessed) | 1.99x (not assessed) | fallback |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gin-gonic/gin* | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.21 / **4.63** / 4.97 | 1.04 / **1.36** / 1.37 | 3.40x (not assessed) | 3.21x (not assessed) | 1.69x (not assessed) | fallback |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.62 / **3.64** / 3.77 | 0.49 / **0.72** / 0.74 | 5.09x (not assessed) | 6.61x (not assessed) | 2.79x (not assessed) | native |
| spf13/cobra* | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.55 / **2.08** / 2.16 | 0.82 / **1.11** / 1.13 | 1.89x (not assessed) | 1.75x (not assessed) | 0.80x (not assessed) | fallback |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gin-gonic/gin* | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.32 / **0.46** / 0.49 | 0.40 / **0.57** / 0.58 | 0.81x (not assessed) | 0.87x (not assessed) | 0.69x (not assessed) | fallback |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.28 / **0.36** / 0.38 | 0.14 / **0.21** / 0.22 | 1.73x (not assessed) | 1.93x (not assessed) | 1.79x (not assessed) | native |
| spf13/cobra* | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.49 / **0.67** / 0.68 | 0.29 / **0.41** / 0.43 | 1.63x (not assessed) | 1.74x (not assessed) | 1.33x (not assessed) | fallback |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

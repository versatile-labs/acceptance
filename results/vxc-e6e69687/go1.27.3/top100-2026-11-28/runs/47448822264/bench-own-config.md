# GitHub-hosted 4-vCPU runners, separate jobs per tool, 3 runs, median; indicative

- **Release:** `vxaccept-e6e69687` (vxc `e6e6968774fc`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/47448822264
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/47448335782
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 24 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 7 | 15983 / 15983 |
| AMD EPYC 7763 64-Core Processor | 4 | 7 | 15983 / 15983 |
| AMD EPYC 9V45 96-Core Processor | 4 | 4 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 3 | 15982 / 15982 |
| Intel(R) Xeon(R) 6975P-C | 4 | 3 | 15700 / 15700 |

> **Noise band not measured, verdicts not assessed.** No A/A pair produced a usable band, so no ratio is classified as faster, slower or tie; the ratios below are raw medians.

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) on separate runners in the same wave, matched by the runner and toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| spf13/cobra | golangci | - | - | 0 | no same-CPU A/A pairs | - | - |
| spf13/cobra | vxc | - | - | 0 | no same-CPU A/A pairs | - | - |


## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **0 / 3** (not comparable: 3 — tool failed: 0, same-work: 0, CPU mismatch: 2, fewer than 3 valid runs: 1, missing: 0). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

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
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | cpu-mismatch: ambiguous shared CPU cohorts (1 pairs on [('AMD EPYC 9V74 80-Core Processor', 4, 'ubuntu-latest', 'Ubuntu 26.04.1 LTS',  |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | cpu-mismatch: no unique same-wave pairs on a shared CPU model (golangci=['AMD EPYC 9V74 80-Core Processor', 'INTEL(R) XEON(R) PLATINUM |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-wave pairs on the shared CPU (golangci=1, vxc=1) |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | cpu-mismatch: ambiguous shared CPU cohorts (1 pairs on [('AMD EPYC 9V74 80-Core Processor', 4, 'ubuntu-latest', 'Ubuntu 26.04.1 LTS',  |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | cpu-mismatch: no unique same-wave pairs on a shared CPU model (golangci=['AMD EPYC 9V74 80-Core Processor', 'INTEL(R) XEON(R) PLATINUM |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-wave pairs on the shared CPU (golangci=1, vxc=1) |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | cpu-mismatch: ambiguous shared CPU cohorts (1 pairs on [('AMD EPYC 9V74 80-Core Processor', 4, 'ubuntu-latest', 'Ubuntu 26.04.1 LTS',  |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | cpu-mismatch: no unique same-wave pairs on a shared CPU model (golangci=['AMD EPYC 9V74 80-Core Processor', 'INTEL(R) XEON(R) PLATINUM |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-wave pairs on the shared CPU (golangci=1, vxc=1) |

## Not comparable repositories (3)

| Repository | Kind | Reason |
| --- | --- | --- |
| gin-gonic/gin | cpu-mismatch | ambiguous shared CPU cohorts (1 pairs on [('AMD EPYC 9V74 80-Core Processor', 4, 'ubuntu-latest', 'Ubuntu 26.04.1 LTS', 'ubuntu26', '20261129.15.1', '7.0.0-1020-azure', '15983', '4', 'go version go1.27.3 linux/amd64', 'go version go1.27.3 linux/amd64', '4c3d751538401771362f3b9ae0be09346b550007bbf21ee473cfa9f1a6a585fb', 'afae724f3158bb1fd5f0d7f1fcc73a8059108d76c2a7ab96c428850855bf90f2', 'cgroup-user'), ('INTEL(R) XEON(R) PLATINUM 8573C', 4, 'ubuntu-latest', 'Ubuntu 26.04.1 LTS', 'ubuntu26', '20261129.15.1', '7.0.0-1020-azure', '15982', '4', 'go version go1.27.3 linux/amd64', 'go version go1.27.3 linux/amd64', '4c3d751538401771362f3b9ae0be09346b550007bbf21ee473cfa9f1a6a585fb', 'afae724f3158bb1fd5f0d7f1fcc73a8059108d76c2a7ab96c428850855bf90f2', 'cgroup-user')]) (golangci=['AMD EPYC 9V45 96-Core Processor', 'AMD EPYC 9V74 80-Core Processor', 'INTEL(R) XEON(R) PLATINUM 8573C'], vxc=['AMD EPYC 7763 64-Core Processor', 'AMD EPYC 9V74 80-Core Processor', 'INTEL(R) XEON(R) PLATINUM 8573C']); CPU model or vCPU count differs |
| junegunn/fzf | cpu-mismatch | no unique same-wave pairs on a shared CPU model (golangci=['AMD EPYC 9V74 80-Core Processor', 'INTEL(R) XEON(R) PLATINUM 8573C'], vxc=['AMD EPYC 7763 64-Core Processor', 'Intel(R) Xeon(R) 6975P-C']); CPU model or vCPU count differs |
| spf13/cobra | too-few-runs | fewer than 3 valid same-wave pairs on the shared CPU (golangci=1, vxc=1) |

## Excluded jobs (different CPU model): 24

| Repository | Run | Tool | Slot | Job CPU model | Selected CPU model | vCPUs | RAM MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gin-gonic/gin | 1 | golangci | main | INTEL(R) XEON(R) PLATINUM 8573C | - | 4 | 15982 |
| gin-gonic/gin | 2 | golangci | main | AMD EPYC 9V45 96-Core Processor | - | 4 | 15983 |
| gin-gonic/gin | 3 | golangci | main | AMD EPYC 9V74 80-Core Processor | - | 4 | 15983 |
| gin-gonic/gin | 1 | vxc | main | INTEL(R) XEON(R) PLATINUM 8573C | - | 4 | 15982 |
| gin-gonic/gin | 2 | vxc | main | AMD EPYC 7763 64-Core Processor | - | 4 | 15983 |
| gin-gonic/gin | 3 | vxc | main | AMD EPYC 9V74 80-Core Processor | - | 4 | 15983 |
| junegunn/fzf | 1 | golangci | main | AMD EPYC 9V74 80-Core Processor | - | 4 | 15983 |
| junegunn/fzf | 2 | golangci | main | AMD EPYC 9V74 80-Core Processor | - | 4 | 15983 |
| junegunn/fzf | 3 | golangci | main | INTEL(R) XEON(R) PLATINUM 8573C | - | 4 | 15982 |
| junegunn/fzf | 1 | vxc | main | AMD EPYC 7763 64-Core Processor | - | 4 | 15983 |
| junegunn/fzf | 2 | vxc | main | AMD EPYC 7763 64-Core Processor | - | 4 | 15983 |
| junegunn/fzf | 3 | vxc | main | Intel(R) Xeon(R) 6975P-C | - | 4 | 15700 |
| spf13/cobra | 2 | vxc | main | AMD EPYC 9V74 80-Core Processor | AMD EPYC 7763 64-Core Processor | 4 | 15983 |
| spf13/cobra | 3 | vxc | main | AMD EPYC 9V45 96-Core Processor | AMD EPYC 7763 64-Core Processor | 4 | 15983 |
| spf13/cobra | 1 | golangci | main | AMD EPYC 7763 64-Core Processor | - | 4 | None |
| spf13/cobra | 2 | golangci | main | AMD EPYC 7763 64-Core Processor | - | 4 | None |
| spf13/cobra | 3 | golangci | main | AMD EPYC 7763 64-Core Processor | - | 4 | None |
| spf13/cobra | 1 | golangci | aa | Intel(R) Xeon(R) 6975P-C | - | 4 | None |
| spf13/cobra | 2 | golangci | aa | AMD EPYC 9V45 96-Core Processor | - | 4 | None |
| spf13/cobra | 3 | golangci | aa | AMD EPYC 9V74 80-Core Processor | - | 4 | None |
| spf13/cobra | 1 | vxc | main | AMD EPYC 7763 64-Core Processor | - | 4 | None |
| spf13/cobra | 1 | vxc | aa | Intel(R) Xeon(R) 6975P-C | - | 4 | None |
| spf13/cobra | 2 | vxc | aa | AMD EPYC 9V74 80-Core Processor | - | 4 | None |
| spf13/cobra | 3 | vxc | aa | AMD EPYC 9V45 96-Core Processor | - | 4 | None |

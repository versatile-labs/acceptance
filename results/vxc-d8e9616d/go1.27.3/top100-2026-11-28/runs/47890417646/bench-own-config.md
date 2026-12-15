# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-d8e9616d` (vxc `d8e9616df0a8`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/47890417646
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/47890385170
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 31 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 12 | 15983 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 6 | 15700 / 15700 |
| AMD EPYC 9V45 96-Core Processor | 4 | 4 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 4 | 15982 / 15982 |
| AMD EPYC 7763 64-Core Processor | 4 | 3 | 15983 / 15983 |
| Intel(R) Xeon(R) 6973P-C | 4 | 2 | 15982 / 15982 |

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | golangci | cold | AMD EPYC 9V45 96-Core Processor | 1 | 1.050x (1.050..1.050) | 1.049x (1.049..1.049) | 0.986x (0.986..0.986) |
| gohugoio/hugo | golangci | edit | AMD EPYC 9V45 96-Core Processor | 1 | 1.104x (1.104..1.104) | 1.122x (1.122..1.122) | 0.960x (0.960..0.960) |
| gohugoio/hugo | golangci | noop | AMD EPYC 9V45 96-Core Processor | 1 | 1.121x (1.121..1.121) | 1.129x (1.129..1.129) | 0.981x (0.981..0.981) |
| gohugoio/hugo | vxc | cold | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 2 | 1.080x (1.023..1.136) | 1.008x (0.975..1.040) | 1.040x (0.991..1.091) |
| gohugoio/hugo | vxc | edit | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 2 | 1.025x (1.014..1.037) | 1.011x (0.985..1.039) | 0.991x (0.988..0.993) |
| gohugoio/hugo | vxc | noop | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 2 | 1.029x (1.027..1.031) | 1.016x (1.006..1.027) | 0.990x (0.844..1.154) |
| spf13/cobra | golangci | cold | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 2 | 1.010x (0.997..1.018) | 1.010x (0.996..1.020) | 1.033x (1.008..1.061) |
| spf13/cobra | golangci | edit | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 2 | 1.017x (1.007..1.023) | 1.017x (0.998..1.030) | 1.051x (1.039..1.063) |
| spf13/cobra | golangci | noop | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 2 | 1.027x (0.977..1.058) | 0.996x (0.989..1.000) | 0.986x (0.965..1.007) |
| spf13/cobra | vxc | cold | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 2 | 0.869x (0.717..1.056) | 1.025x (1.011..1.041) | 1.058x (1.050..1.067) |
| spf13/cobra | vxc | edit | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 2 | 1.148x (1.029..1.253) | 1.018x (0.989..1.042) | 1.061x (0.983..1.137) |
| spf13/cobra | vxc | noop | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 2 | 1.091x (1.083..1.100) | 1.023x (1.000..1.044) | 1.025x (0.994..1.057) |

- 4 vCPU · ubuntu-latest · native · cold/cpu · ±5.0% (3/4 pairs)
- 4 vCPU · ubuntu-latest · native · cold/mem · ±9.1% (3/4 pairs)
- 4 vCPU · ubuntu-latest · native · cold/wall · ±39.5% (3/4 pairs)
- 4 vCPU · ubuntu-latest · native · edit/cpu · ±12.2% (3/4 pairs)
- 4 vCPU · ubuntu-latest · native · edit/mem · ±13.7% (3/4 pairs)
- 4 vCPU · ubuntu-latest · native · edit/wall · ±25.3% (3/4 pairs)
- 4 vCPU · ubuntu-latest · native · noop/cpu · ±12.9% (3/4 pairs)
- 4 vCPU · ubuntu-latest · native · noop/mem · ±18.5% (3/4 pairs)
- 4 vCPU · ubuntu-latest · native · noop/wall · ±12.1% (3/4 pairs)

## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **0 / 4** (not comparable: 4 — tool failed: 0, same-work: 0, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 4, missing: 0). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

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

### Cold (0)

None.

### Edit (0)

None.

### Noop (0)

None.

## Per-repository results — cold

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Not comparable repositories (4)

| Repository | Kind | Reason |
| --- | --- | --- |
| gohugoio/hugo | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ethereum/go-ethereum | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| spf13/cobra | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

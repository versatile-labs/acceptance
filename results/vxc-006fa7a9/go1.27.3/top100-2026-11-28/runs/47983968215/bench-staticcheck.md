# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-006fa7a9` (vxc `006fa7a96b7d`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/47983968215
- **Parity reference:** none: preset staticcheck; golangci-lint and vxc must produce identical normalized findings on every measured run (a difference makes the repository not comparable)
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 432 | **Global modal CPU:** `AMD EPYC 7763 64-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 7763 64-Core Processor | 4 | 150 | 15983 / 15983 |
| AMD EPYC 9V74 80-Core Processor | 4 | 128 | 15983 / 15983 |
| AMD EPYC 9V45 96-Core Processor | 4 | 62 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 40 | 15982 / 15982 |
| Intel(R) Xeon(R) 6975P-C | 4 | 36 | 15700 / 15700 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 4 | 12 | 15982 / 15982 |
| Intel(R) Xeon(R) 6973P-C | 4 | 4 | 15982 / 15982 |

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | golangci | cold | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.002x (0.994..1.002) | 1.002x (0.993..1.002) | 0.961x (0.951..1.030) |
| gohugoio/hugo | golangci | edit | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.006x (0.956..1.036) | 0.965x (0.953..1.008) | 1.138x (1.049..1.142) |
| gohugoio/hugo | golangci | noop | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 0.939x (0.939..0.981) | 0.990x (0.942..1.020) | 0.991x (0.986..1.015) |
| gohugoio/hugo | vxc | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 0.969x (0.969..1.071) | 1.002x (1.001..1.042) | 1.008x (0.962..1.104) |
| gohugoio/hugo | vxc | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 1.000x (0.912..1.046) | 1.000x (0.900..1.047) | 0.982x (0.982..1.060) |
| gohugoio/hugo | vxc | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 1.000x (0.907..1.037) | 1.020x (0.917..1.021) | 1.012x (0.987..1.036) |
| spf13/cobra | golangci | cold | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.030x (1.001..1.030) | 1.023x (0.981..1.023) | 1.008x (0.966..1.066) |
| spf13/cobra | golangci | edit | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.000x (0.948..1.085) | 0.975x (0.948..1.017) | 1.003x (0.985..1.010) |
| spf13/cobra | golangci | noop | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 0.963x (0.862..1.222) | 0.966x (0.964..0.983) | 0.996x (0.979..1.012) |
| spf13/cobra | vxc | cold | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.062x (0.957..1.062) | 1.050x (0.960..1.050) | 1.011x (0.978..1.048) |
| spf13/cobra | vxc | edit | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.136x (0.938..1.136) | 0.980x (0.960..1.022) | 0.994x (0.977..1.016) |
| spf13/cobra | vxc | noop | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.286x (0.900..1.286) | 1.000x (0.944..1.000) | 1.037x (1.016..1.037) |

- 4 vCPU · ubuntu-latest · native · cold/cpu · ±5.0% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · cold/mem · ±10.4% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · cold/wall · ±7.1% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · edit/cpu · ±11.0% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · edit/mem · ±14.2% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · edit/wall · ±13.6% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · noop/cpu · ±9.1% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · noop/mem · ±5.0% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · noop/wall · ±28.6% (6/6 pairs)

## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **68 / 69** (not comparable: 1 — tool failed: 0, same-work: 0, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 0, missing: 1). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **7.96x** | 6.77x | 1.26x / 43.86x | 52 | 0 | 0 | 16 |
| cold | cpu | **9.39x** | 8.17x | 1.27x / 48.05x | 52 | 0 | 0 | 16 |
| cold | mem | **3.60x** | 3.41x | 1.00x / 13.48x | 48 | 3 | 0 | 17 |
| edit | wall | **2.29x** | 2.75x | 1.32x / 8.38x | 52 | 0 | 0 | 16 |
| edit | cpu | **3.08x** | 3.59x | 1.49x / 13.58x | 52 | 0 | 0 | 16 |
| edit | mem | **2.06x** | 2.49x | 0.70x / 12.04x | 49 | 2 | 1 | 16 |
| noop | wall | **2.27x** | 2.17x | 1.11x / 3.86x | 47 | 4 | 0 | 17 |
| noop | cpu | **2.82x** | 2.68x | 1.23x / 5.20x | 52 | 0 | 0 | 16 |
| noop | mem | **1.29x** | 1.32x | 0.62x / 2.72x | 42 | 2 | 7 | 17 |

## Fallback only (separate from native)

- cold: no comparable fallback pairs.
- edit: no comparable fallback pairs.
- noop: no comparable fallback pairs.

**Single-CPU check** (`AMD EPYC 7763 64-Core Processor`): 5 repositories.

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
| traefik/traefik | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 257.54 / **288.65** / 309.86 | 18.30 / **20.29** / 22.22 | 14.07x | 16.21x | 3.65x | native |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 824.31 / **868.04** / 1119.22 | 18.88 / **18.94** / 25.52 | 43.86x | 48.05x | 13.48x | native |
| tailscale/tailscale | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 483.30 / **489.37** / 572.43 | 21.78 / **22.40** / 22.62 | 22.47x (not assessed) | 27.85x (not assessed) | 9.15x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 638.92 / **689.44** / 834.94 | 29.51 / **32.31** / 38.46 | 21.65x | 23.87x | 7.46x | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 425.88 / **432.67** / 544.16 | 35.31 / **35.99** / 44.58 | 12.06x (not assessed) | 15.09x (not assessed) | 4.13x (not assessed) | native |
| istio/istio | AMD EPYC 7763 64-Core Processor | 3/3 | 612.58 / **623.00** / 634.12 | 23.03 / **23.73** / 24.14 | 26.27x | 30.31x | 11.50x | native |
| k3s-io/k3s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 307.60 / **367.84** / 473.77 | 47.61 / **54.44** / 67.74 | 6.76x | 9.24x | 10.73x | native |
| moby/moby | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 117.36 / **129.84** / 178.36 | 11.56 / **12.75** / 16.41 | 10.18x | 11.42x | 5.03x | native |
| aquasecurity/trivy | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 220.50 / **344.50** / 348.01 | 27.71 / **42.36** / 42.55 | 8.10x | 9.38x | 6.63x | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 199.29 / **258.38** / 266.87 | 17.68 / **23.22** / 23.99 | 11.13x (not assessed) | 12.71x (not assessed) | 4.41x (not assessed) | native |
| Tencent/WeKnora | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 254.02 / **305.59** / 372.22 | 61.42 / **69.29** / 84.70 | 4.39x | 6.14x | 3.99x | native |
| Wei-Shaw/sub2api | AMD EPYC 7763 64-Core Processor | 3/3 | 228.19 / **233.27** / 237.03 | 31.52 / **31.66** / 31.89 | 7.31x (not assessed) | 9.40x (not assessed) | 2.93x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 135.48 / **198.87** / 205.51 | 14.57 / **21.12** / 21.57 | 9.42x | 11.54x | 3.69x | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 123.06 / **136.63** / 146.00 | 16.52 / **16.58** / 18.67 | 7.82x | 8.90x | 2.55x | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 296.08 / **322.33** / 323.04 | 22.28 / **23.75** / 24.73 | 13.29x | 14.93x | 6.26x | native |
| hashicorp/terraform | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 178.23 / **207.87** / 270.36 | 15.45 / **17.05** / 22.81 | 11.85x (not assessed) | 13.51x (not assessed) | 5.43x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 179.84 / **181.31** / 183.16 | 14.74 / **14.93** / 15.30 | 12.05x (not assessed) | 13.58x (not assessed) | 5.42x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 25.65 / **33.09** / 40.99 | 2.84 / **3.85** / 5.00 | 8.59x | 10.31x | 3.08x | native |
| ethereum/go-ethereum | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 130.28 / **196.68** / 209.72 | 49.74 / **71.54** / 75.88 | 2.75x | 3.37x | 2.10x | native |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 33.69 / **53.79** / 53.90 | 4.09 / **5.27** / 5.98 | 8.99x | 10.64x | 3.98x | native |
| v2fly/v2ray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 61.96 / **62.26** / 78.44 | 48.31 / **51.53** / 62.41 | 1.26x (not assessed) | 1.27x (not assessed) | 1.18x (not assessed) | native |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 84.11 / **106.02** / 109.84 | 24.45 / **31.77** / 32.69 | 3.36x | 3.76x | 2.19x | native |
| rclone/rclone | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 101.86 / **120.74** / 145.51 | 12.15 / **14.31** / 17.71 | 8.38x | 9.60x | 3.94x | native |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 93.16 / **99.39** / 121.36 | 44.48 / **47.93** / 56.48 | 2.09x | 3.77x | 3.16x | native |
| cli/cli | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 57.49 / **73.66** / 74.03 | 5.91 / **6.64** / 7.20 | 10.28x (not assessed) | 11.09x (not assessed) | 5.30x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 295.05 / **320.34** / 321.65 | 59.53 / **61.30** / 61.49 | 5.21x (not assessed) | 10.21x (not assessed) | 4.10x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 43.99 / **47.80** / 48.92 | 5.21 / **5.43** / 6.07 | 8.44x (not assessed) | 9.80x (not assessed) | 3.56x (not assessed) | native |
| authelia/authelia | AMD EPYC 9V74 80-Core Processor | 3/3 | 127.24 / **127.70** / 130.95 | 39.33 / **39.90** / 40.34 | 3.19x (not assessed) | 6.80x (not assessed) | 5.27x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 43.52 / **45.66** / 69.29 | 33.63 / **34.55** / 51.95 | 1.32x | 1.35x | 1.13x | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 82.33 / **107.72** / 142.58 | 6.45 / **8.31** / 11.01 | 12.95x | 14.61x | 5.30x | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 57.76 / **58.52** / 86.70 | 5.51 / **5.56** / 8.70 | 10.39x (not assessed) | 10.77x (not assessed) | 3.90x (not assessed) | native |
| grafana/k6 | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 59.64 / **73.62** / 75.18 | 45.18 / **54.58** / 57.21 | 1.32x | 1.37x | 1.11x (not assessed) | native |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 292.99 / **293.42** / 379.18 | 16.13 / **16.79** / 22.10 | 17.45x | 20.14x | 8.56x | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 99.52 / **150.23** / 152.47 | 33.16 / **47.02** / 47.84 | 3.19x | 6.68x | 3.12x | native |
| JuliusBrussee/caveman | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 56.78 / **60.80** / 62.25 | 33.60 / **39.24** / 39.96 | 1.56x | 1.95x | 1.38x | native |
| v2ray/v2ray-core | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 24.35 / **27.99** / 28.59 | 15.34 / **17.38** / 18.35 | 1.59x | 1.66x | 1.06x (tie) | native |
| alibaba/open-code-review | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 55.42 / **64.56** / 65.82 | 4.91 / **5.54** / 6.02 | 11.29x | 12.53x | 4.91x | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 127.89 / **146.93** / 148.74 | 9.77 / **11.25** / 11.55 | 13.06x (not assessed) | 14.59x (not assessed) | 4.10x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 66.00 / **66.42** / 90.37 | 6.23 / **6.60** / 9.19 | 10.06x | 11.33x | 3.79x | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 114.84 / **152.56** / 155.46 | 8.24 / **10.95** / 11.60 | 13.94x | 15.13x | 6.42x | native |
| derailed/k9s | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 166.16 / **186.73** / 198.83 | 26.40 / **31.01** / 32.19 | 6.18x | 7.04x | 4.46x | native |
| gogs/gogs | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 64.19 / **64.88** / 95.99 | 6.75 / **6.75** / 10.10 | 9.51x | 9.79x | 1.88x | native |
| juanfont/headscale | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 103.58 / **107.80** / 108.71 | 7.12 / **7.21** / 7.34 | 14.81x (not assessed) | 16.87x (not assessed) | 3.16x (not assessed) | native |
| docker/compose | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 57.73 / **62.02** / 62.98 | 5.92 / **6.25** / 6.73 | 9.75x | 10.37x | 3.47x | native |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor | 3/3 | 103.82 / **105.18** / 105.85 | 9.01 / **9.19** / 9.57 | 11.30x | 12.60x | 4.33x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 41.43 / **62.09** / 63.20 | 27.39 / **39.58** / 41.54 | 1.52x | 1.66x | 1.05x (tie) | native |
| beego/beego | AMD EPYC 7763 64-Core Processor | 3/3 | 83.56 / **83.64** / 84.78 | 41.69 / **42.62** / 42.68 | 1.99x | 4.06x | 4.00x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 44.18 / **56.81** / 58.40 | 4.93 / **5.99** / 6.42 | 9.10x (not assessed) | 11.15x (not assessed) | 4.15x (not assessed) | native |
| danielmiessler/Fabric | AMD EPYC 7763 64-Core Processor | 3/3 | 188.39 / **189.28** / 191.47 | 46.97 / **47.51** / 47.57 | 4.01x | 8.82x | 6.14x | native |
| schollz/croc | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 140.19 / **146.45** / 149.99 | 6.61 / **7.16** / 7.29 | 20.57x (not assessed) | 24.19x (not assessed) | 9.53x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 20.40 / **24.86** / 33.11 | 3.82 / **4.80** / 6.30 | 5.26x | 7.32x | 2.13x | native |
| go-gorm/gorm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 43.80 / **49.92** / 50.94 | 31.16 / **36.71** / 37.55 | 1.39x | 2.16x | 1.49x | native |
| evanw/esbuild | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 17.40 / **20.36** / 20.95 | 2.41 / **2.83** / 3.01 | 7.19x | 7.74x | 2.11x | native |
| nektos/act | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 37.86 / **38.48** / 39.28 | 4.58 / **4.60** / 4.62 | 8.37x | 8.69x | 2.60x | native |
| wagoodman/dive | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 38.70 / **48.00** / 48.92 | 4.36 / **5.29** / 5.46 | 8.96x | 9.43x | 3.49x | native |
| charmbracelet/bubbletea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 9.97 / **10.22** / 14.31 | 1.66 / **2.19** / 2.30 | 6.16x | 7.35x | 2.42x | native |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 16.98 / **18.18** / 22.15 | 2.36 / **2.48** / 3.08 | 7.19x | 7.98x | 2.83x | native |
| labstack/echo | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 15.30 / **18.01** / 19.80 | 2.07 / **2.57** / 3.00 | 7.01x | 8.18x | 2.52x | native |
| gin-gonic/gin | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 26.03 / **27.78** / 42.23 | 2.63 / **2.68** / 4.20 | 10.05x | 10.22x | 5.54x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 19.52 / **25.04** / 25.52 | 2.99 / **3.66** / 3.68 | 6.84x | 6.90x | 2.10x | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 12.14 / **15.68** / 15.99 | 9.69 / **11.35** / 11.69 | 1.37x | 1.52x | 1.00x (tie) | native |
| go-playground/validator | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 18.21 / **19.38** / 20.16 | 2.72 / **2.88** / 2.99 | 6.73x | 7.63x | 2.16x | native |
| glanceapp/glance | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 20.38 / **20.63** / 23.87 | 4.26 / **4.68** / 5.28 | 4.52x | 6.23x | 2.00x | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 8.35 / **12.85** / 13.12 | 1.34 / **2.09** / 2.13 | 6.16x | 7.42x | 2.84x | native |
| spf13/viper | AMD EPYC 9V74 80-Core Processor | 3/3 | 16.42 / **21.65** / 22.23 | 2.77 / **2.97** / 3.39 | 6.39x | 7.91x | 2.57x | native |
| avelino/awesome-go | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 12.50 / **13.61** / 18.84 | 1.80 / **1.94** / 2.76 | 6.94x | 7.64x | 2.90x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 10.37 / **12.32** / 13.22 | 1.68 / **1.86** / 2.00 | 6.61x | 7.22x | 2.38x | native |
| FiloSottile/mkcert | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 8.01 / **9.90** / 11.88 | 1.40 / **1.79** / 2.17 | 5.53x | 6.02x | 1.85x | native |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 6.95 / **7.27** / 9.44 | 1.22 / **1.37** / 1.48 | 5.70x | 8.14x | 6.82x | native |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 2.39 / **2.46** / 3.19 | 1.21 / **1.22** / 1.47 | 2.02x | 2.23x | 2.23x | native |
| tailscale/tailscale | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 3.40 / **3.44** / 3.85 | 1.90 / **1.91** / 1.94 | 1.80x (not assessed) | 2.02x (not assessed) | 1.02x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 29.00 / **35.01** / 36.83 | 7.52 / **7.62** / 9.39 | 3.92x | 4.02x | 12.04x | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 31.78 / **34.75** / 38.15 | 7.06 / **7.28** / 8.74 | 4.50x (not assessed) | 5.18x (not assessed) | 3.05x (not assessed) | native |
| istio/istio | AMD EPYC 7763 64-Core Processor | 3/3 | 6.57 / **6.90** / 7.00 | 2.34 / **2.38** / 2.41 | 2.94x | 3.58x | 3.50x | native |
| k3s-io/k3s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 7.74 / **8.72** / 11.33 | 1.94 / **2.24** / 2.67 | 3.99x | 5.27x | 7.56x | native |
| moby/moby | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 5.11 / **5.96** / 7.40 | 1.19 / **1.41** / 1.83 | 4.23x | 5.90x | 6.72x | native |
| aquasecurity/trivy | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 11.34 / **15.38** / 15.50 | 1.49 / **2.01** / 2.14 | 7.61x | 11.32x | 9.70x | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.07 / **2.57** / 2.59 | 1.38 / **1.74** / 1.78 | 1.48x (not assessed) | 2.04x (not assessed) | 0.86x (not assessed) | native |
| Tencent/WeKnora | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 12.84 / **15.09** / 18.22 | 1.55 / **1.91** / 2.26 | 8.06x | 12.68x | 10.75x | native |
| Wei-Shaw/sub2api | AMD EPYC 7763 64-Core Processor | 3/3 | 22.40 / **22.95** / 23.69 | 16.47 / **17.07** / 17.11 | 1.36x (not assessed) | 1.99x (not assessed) | 1.81x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 14.53 / **22.27** / 23.27 | 9.44 / **13.29** / 14.17 | 1.64x | 1.92x | 1.90x | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 16.56 / **18.77** / 19.62 | 9.52 / **9.75** / 10.66 | 1.84x | 1.98x | 1.49x | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 3.91 / **4.31** / 4.62 | 1.75 / **1.98** / 2.04 | 2.23x | 3.08x | 1.50x | native |
| hashicorp/terraform | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 4.39 / **4.76** / 6.21 | 1.36 / **1.48** / 2.05 | 3.22x (not assessed) | 4.70x (not assessed) | 3.85x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.88 / **1.92** / 1.95 | 1.17 / **1.17** / 1.20 | 1.62x (not assessed) | 2.25x (not assessed) | 0.70x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.78 / **1.19** / 1.41 | 0.57 / **0.94** / 1.07 | 1.32x | 1.66x | 0.96x (tie) | native |
| ethereum/go-ethereum | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 4.18 / **6.22** / 7.23 | 1.02 / **1.44** / 1.57 | 4.32x | 6.82x | 5.25x | native |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 2.65 / **4.01** / 4.06 | 1.35 / **1.88** / 1.91 | 2.13x | 2.22x | 1.72x | native |
| v2fly/v2ray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.77 / **2.84** / 3.77 | 1.54 / **1.64** / 2.02 | 1.80x (not assessed) | 2.01x (not assessed) | 1.85x (not assessed) | native |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.45 / **1.74** / 1.78 | 0.70 / **0.83** / 0.90 | 2.07x | 2.58x | 1.70x | native |
| rclone/rclone | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 4.24 / **4.80** / 5.79 | 1.82 / **2.11** / 2.35 | 2.33x | 2.97x | 3.03x | native |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 5.57 / **6.19** / 7.45 | 0.81 / **0.85** / 1.11 | 6.88x | 10.75x | 6.10x | native |
| cli/cli | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 4.65 / **6.57** / 6.84 | 0.61 / **0.74** / 0.84 | 8.14x (not assessed) | 13.01x (not assessed) | 6.85x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 8.00 / **8.41** / 9.71 | 2.58 / **2.92** / 2.97 | 3.10x (not assessed) | 4.21x (not assessed) | 3.36x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.75 / **0.82** / 0.84 | 0.41 / **0.46** / 0.55 | 1.78x (not assessed) | 2.45x (not assessed) | 1.86x (not assessed) | native |
| authelia/authelia | AMD EPYC 9V74 80-Core Processor | 3/3 | 4.57 / **5.11** / 5.15 | 2.34 / **2.34** / 2.39 | 2.18x (not assessed) | 2.24x (not assessed) | 1.60x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.68 / **2.81** / 3.97 | 1.47 / **1.52** / 2.16 | 1.84x | 2.02x | 1.64x | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.14 / **2.85** / 3.77 | 0.66 / **0.85** / 1.11 | 3.35x | 5.25x | 6.13x | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.17 / **1.27** / 1.78 | 0.52 / **0.56** / 0.88 | 2.25x (not assessed) | 3.39x (not assessed) | 2.48x (not assessed) | native |
| grafana/k6 | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.50 / **1.95** / 1.96 | 0.78 / **1.07** / 1.09 | 1.83x | 2.45x | 3.53x | native |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 8.56 / **8.66** / 10.69 | 1.65 / **1.71** / 2.15 | 5.06x | 8.07x | 3.11x | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 5.12 / **8.20** / 8.21 | 0.61 / **0.98** / 1.10 | 8.38x | 13.58x | 9.16x | native |
| JuliusBrussee/caveman | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.84 / **0.93** / 0.94 | 0.59 / **0.70** / 0.72 | 1.33x | 1.81x | 1.07x (tie) | native |
| v2ray/v2ray-core | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.14 / **1.35** / 1.69 | 0.58 / **0.73** / 0.78 | 1.97x | 2.11x | 1.91x | native |
| alibaba/open-code-review | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.51 / **1.84** / 1.85 | 0.87 / **1.04** / 1.16 | 1.74x | 2.43x | 1.91x | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 3.89 / **4.42** / 5.20 | 1.81 / **2.01** / 2.05 | 2.20x (not assessed) | 2.54x (not assessed) | 2.06x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.84 / **1.86** / 2.42 | 0.86 / **0.89** / 1.12 | 2.16x | 3.12x | 2.49x | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 5.01 / **6.44** / 6.49 | 0.84 / **0.91** / 0.97 | 6.64x | 10.75x | 10.26x | native |
| derailed/k9s | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 5.04 / **5.79** / 6.37 | 1.30 / **1.52** / 1.75 | 3.81x | 6.01x | 6.76x | native |
| gogs/gogs | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.63 / **2.81** / 4.73 | 1.22 / **1.37** / 2.65 | 1.92x | 2.29x | 1.71x | native |
| juanfont/headscale | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.82 / **0.89** / 0.89 | 0.48 / **0.48** / 0.51 | 1.75x (not assessed) | 2.43x (not assessed) | 1.02x (not assessed) | native |
| docker/compose | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.81 / **2.82** / 2.98 | 1.31 / **1.43** / 1.51 | 2.08x | 2.87x | 2.55x | native |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor | 3/3 | 5.43 / **5.64** / 5.85 | 2.01 / **2.07** / 2.22 | 2.70x | 3.08x | 2.27x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 8.65 / **12.38** / 12.62 | 6.74 / **8.88** / 9.19 | 1.35x | 1.49x | 0.72x (vxc slower) | native |
| beego/beego | AMD EPYC 7763 64-Core Processor | 3/3 | 0.88 / **0.88** / 0.89 | 0.51 / **0.52** / 0.53 | 1.69x | 2.20x | 1.37x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.78 / **0.95** / 0.98 | 0.38 / **0.52** / 0.56 | 1.88x (not assessed) | 2.45x (not assessed) | 1.70x (not assessed) | native |
| danielmiessler/Fabric | AMD EPYC 7763 64-Core Processor | 3/3 | 3.14 / **3.17** / 3.58 | 1.39 / **1.56** / 1.77 | 2.02x | 2.74x | 2.63x | native |
| schollz/croc | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.06 / **1.19** / 1.20 | 0.56 / **0.58** / 0.64 | 1.89x (not assessed) | 2.63x (not assessed) | 1.21x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.60 / **0.73** / 0.92 | 0.16 / **0.20** / 0.26 | 3.65x | 5.72x | 3.30x | native |
| go-gorm/gorm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.86 / **1.05** / 1.08 | 0.44 / **0.51** / 0.56 | 1.95x | 2.04x | 1.63x | native |
| evanw/esbuild | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.65 / **0.76** / 0.85 | 0.22 / **0.25** / 0.26 | 3.04x | 3.56x | 1.59x | native |
| nektos/act | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.67 / **0.68** / 0.70 | 0.34 / **0.35** / 0.35 | 2.00x | 2.57x | 1.31x | native |
| wagoodman/dive | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.25 / **1.40** / 1.50 | 0.39 / **0.43** / 0.44 | 3.21x | 4.94x | 4.13x | native |
| charmbracelet/bubbletea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.87 / **0.91** / 1.16 | 0.22 / **0.26** / 0.30 | 3.87x | 5.08x | 2.60x | native |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.68 / **0.73** / 0.83 | 0.31 / **0.31** / 0.45 | 2.19x | 2.87x | 1.92x | native |
| labstack/echo | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.12 / **2.47** / 2.63 | 0.44 / **0.58** / 0.64 | 4.53x | 5.21x | 2.07x | native |
| gin-gonic/gin | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.42 / **1.56** / 2.40 | 0.33 / **0.33** / 0.56 | 4.30x | 5.90x | 1.97x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.86 / **1.07** / 1.21 | 0.37 / **0.50** / 0.50 | 2.32x | 2.66x | 1.93x | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.80 / **3.63** / 3.84 | 0.52 / **0.62** / 0.63 | 5.76x | 7.70x | 2.87x | native |
| go-playground/validator | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.97 / **3.11** / 3.16 | 0.75 / **0.79** / 1.00 | 3.94x | 3.88x | 1.60x | native |
| glanceapp/glance | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.57 / **0.58** / 0.72 | 0.28 / **0.29** / 0.43 | 1.97x | 2.55x | 1.57x | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.89 / **1.33** / 1.39 | 0.21 / **0.31** / 0.31 | 4.29x | 5.70x | 2.41x | native |
| spf13/viper | AMD EPYC 9V74 80-Core Processor | 3/3 | 0.81 / **0.99** / 1.04 | 0.25 / **0.31** / 0.38 | 3.19x | 4.50x | 2.33x | native |
| avelino/awesome-go | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.32 / **0.39** / 0.48 | 0.12 / **0.13** / 0.17 | 2.82x | 3.63x | 2.30x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.32 / **0.39** / 0.42 | 0.15 / **0.15** / 0.16 | 2.60x | 3.38x | 1.98x | native |
| FiloSottile/mkcert | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.34 / **0.46** / 0.60 | 0.10 / **0.13** / 0.16 | 3.40x | 3.48x | 1.96x | native |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.86 / **1.96** / 2.24 | 0.70 / **0.70** / 0.79 | 2.80x | 3.71x | 1.23x | native |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.07 / **1.21** / 1.44 | 0.63 / **0.67** / 0.73 | 1.81x | 2.09x | 0.97x (tie) | native |
| tailscale/tailscale | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.38 / **2.43** / 2.70 | 1.14 / **1.17** / 1.17 | 2.08x (not assessed) | 2.55x (not assessed) | 1.29x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 5.92 / **5.93** / 7.72 | 3.60 / **3.84** / 4.73 | 1.63x | 1.83x | 0.89x (vxc slower) | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 3.13 / **3.47** / 4.03 | 1.41 / **1.43** / 1.74 | 2.32x (not assessed) | 2.97x (not assessed) | 1.20x (not assessed) | native |
| istio/istio | AMD EPYC 7763 64-Core Processor | 3/3 | 3.06 / **3.10** / 3.15 | 1.52 / **1.55** / 1.58 | 2.00x | 2.46x | 1.20x | native |
| k3s-io/k3s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.71 / **2.12** / 2.53 | 0.80 / **1.00** / 1.11 | 2.14x | 2.84x | 1.30x | native |
| moby/moby | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.41 / **1.63** / 2.12 | 1.17 / **1.38** / 1.80 | 1.18x (tie) | 1.42x | 0.81x (vxc slower) | native |
| aquasecurity/trivy | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.10 / **3.16** / 3.29 | 1.49 / **2.03** / 2.15 | 1.53x | 2.11x | 0.73x (vxc slower) | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.00 / **2.51** / 2.54 | 1.00 / **1.27** / 1.31 | 1.98x (not assessed) | 2.72x (not assessed) | 1.31x (not assessed) | native |
| Tencent/WeKnora | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.12 / **2.62** / 3.05 | 0.94 / **1.22** / 1.50 | 2.15x | 2.71x | 1.27x | native |
| Wei-Shaw/sub2api | AMD EPYC 7763 64-Core Processor | 3/3 | 2.37 / **2.41** / 2.42 | 0.91 / **0.93** / 0.93 | 2.60x (not assessed) | 3.37x (not assessed) | 1.24x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.42 / **2.14** / 2.19 | 0.57 / **0.92** / 0.94 | 2.33x | 2.70x | 1.20x | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.55 / **1.70** / 2.01 | 0.99 / **1.05** / 1.16 | 1.72x | 1.89x | 0.79x (vxc slower) | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 2.75 / **3.21** / 3.31 | 1.15 / **1.30** / 1.40 | 2.39x | 2.94x | 1.21x | native |
| hashicorp/terraform | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.48 / **1.75** / 2.35 | 1.01 / **1.03** / 1.47 | 1.60x (not assessed) | 2.05x (not assessed) | 0.62x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.85 / **1.88** / 1.88 | 1.06 / **1.15** / 1.15 | 1.63x (not assessed) | 2.24x (not assessed) | 0.65x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.73 / **1.10** / 1.32 | 0.51 / **0.86** / 1.00 | 1.32x (not assessed) | 1.71x | 1.13x | native |
| ethereum/go-ethereum | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.07 / **1.58** / 1.89 | 0.96 / **1.42** / 1.52 | 1.11x (tie) | 1.44x | 0.62x (vxc slower) | native |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.58 / **0.86** / 0.87 | 0.30 / **0.42** / 0.43 | 2.00x | 2.47x | 1.23x | native |
| v2fly/v2ray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.92 / **0.93** / 1.11 | 0.64 / **0.66** / 0.80 | 1.41x (not assessed) | 1.58x (not assessed) | 1.10x (not assessed) | native |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.77 / **0.91** / 0.93 | 0.44 / **0.51** / 0.55 | 1.75x | 2.15x | 1.33x | native |
| rclone/rclone | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.21 / **1.46** / 1.66 | 1.04 / **1.24** / 1.37 | 1.18x (tie) | 1.39x | 0.70x (vxc slower) | native |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.85 / **0.86** / 1.12 | 0.55 / **0.59** / 0.79 | 1.46x | 1.69x | 0.78x (vxc slower) | native |
| cli/cli | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.91 / **1.20** / 1.24 | 0.45 / **0.56** / 0.59 | 2.10x (not assessed) | 2.64x (not assessed) | 1.38x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.02 / **2.28** / 2.33 | 0.88 / **1.05** / 1.06 | 2.20x (not assessed) | 2.82x (not assessed) | 1.32x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.53 / **0.55** / 0.55 | 0.20 / **0.23** / 0.29 | 2.30x (not assessed) | 2.70x (not assessed) | 1.50x (not assessed) | native |
| authelia/authelia | AMD EPYC 9V74 80-Core Processor | 3/3 | 0.88 / **0.91** / 0.94 | 0.51 / **0.52** / 0.62 | 1.75x (not assessed) | 2.20x (not assessed) | 1.20x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.62 / **0.63** / 0.95 | 0.38 / **0.40** / 0.62 | 1.57x | 1.74x | 1.19x | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.66 / **0.91** / 1.35 | 0.27 / **0.37** / 0.48 | 2.46x | 3.08x | 1.32x | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.69 / **0.73** / 1.00 | 0.29 / **0.30** / 0.44 | 2.30x (not assessed) | 2.85x (not assessed) | 1.35x (not assessed) | native |
| grafana/k6 | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.62 / **0.87** / 0.87 | 0.57 / **0.71** / 0.74 | 1.18x (tie) | 1.23x | 1.09x | native |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.56 / **1.58** / 1.88 | 0.59 / **0.59** / 0.80 | 2.64x | 3.22x | 1.12x | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.87 / **1.30** / 1.36 | 0.42 / **0.65** / 0.66 | 2.06x | 2.58x | 1.02x (tie) | native |
| JuliusBrussee/caveman | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.68 / **0.78** / 0.82 | 0.41 / **0.49** / 0.50 | 1.66x | 2.04x | 1.35x | native |
| v2ray/v2ray-core | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.49 / **0.53** / 0.54 | 0.26 / **0.32** / 0.34 | 1.66x | 1.90x | 1.58x | native |
| alibaba/open-code-review | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.54 / **0.65** / 0.67 | 0.20 / **0.27** / 0.33 | 2.41x | 3.02x | 1.25x | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.87 / **0.99** / 1.02 | 0.35 / **0.41** / 0.41 | 2.49x (not assessed) | 3.30x (not assessed) | 1.25x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.71 / **0.72** / 0.91 | 0.30 / **0.30** / 0.38 | 2.39x | 3.00x | 1.32x | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.98 / **1.15** / 1.16 | 0.38 / **0.48** / 0.51 | 2.42x | 3.07x | 1.32x | native |
| derailed/k9s | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.29 / **1.42** / 1.54 | 0.44 / **0.57** / 0.58 | 2.66x | 3.52x | 1.40x | native |
| gogs/gogs | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.74 / **0.78** / 1.04 | 0.22 / **0.24** / 0.36 | 3.08x | 4.43x | 1.28x | native |
| juanfont/headscale | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.69 / **0.74** / 0.80 | 0.28 / **0.28** / 0.28 | 2.64x (not assessed) | 3.26x (not assessed) | 1.18x (not assessed) | native |
| docker/compose | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.74 / **0.81** / 0.81 | 0.35 / **0.36** / 0.37 | 2.25x | 2.92x | 1.34x | native |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor | 3/3 | 1.00 / **1.03** / 1.24 | 0.38 / **0.39** / 0.39 | 2.64x | 3.26x | 1.29x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.63 / **0.80** / 1.15 | 0.35 / **0.49** / 0.51 | 1.80x | 1.68x | 1.22x | native |
| beego/beego | AMD EPYC 7763 64-Core Processor | 3/3 | 0.65 / **0.66** / 0.67 | 0.34 / **0.34** / 0.35 | 1.94x | 2.37x | 1.47x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.55 / **0.69** / 0.72 | 0.23 / **0.29** / 0.36 | 2.39x (not assessed) | 2.83x (not assessed) | 1.65x (not assessed) | native |
| danielmiessler/Fabric | AMD EPYC 7763 64-Core Processor | 3/3 | 0.95 / **0.95** / 0.97 | 0.46 / **0.48** / 0.57 | 1.98x | 2.67x | 1.28x | native |
| schollz/croc | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.72 / **0.76** / 0.79 | 0.26 / **0.29** / 0.30 | 2.72x (not assessed) | 3.20x (not assessed) | 1.27x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.30 / **0.38** / 0.47 | 0.09 / **0.13** / 0.16 | 2.94x | 3.96x | 1.94x | native |
| go-gorm/gorm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.29 / **0.35** / 0.36 | 0.14 / **0.15** / 0.17 | 2.12x | 2.49x | 2.38x | native |
| evanw/esbuild | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.37 / **0.43** / 0.44 | 0.10 / **0.13** / 0.13 | 3.38x | 4.36x | 1.67x | native |
| nektos/act | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.51 / **0.51** / 0.52 | 0.18 / **0.19** / 0.19 | 2.74x | 3.36x | 1.51x | native |
| wagoodman/dive | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.64 / **0.74** / 0.74 | 0.21 / **0.25** / 0.26 | 2.96x | 3.12x | 1.50x | native |
| charmbracelet/bubbletea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.25 / **0.25** / 0.31 | 0.08 / **0.10** / 0.11 | 2.82x | 3.05x | 2.01x | native |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.34 / **0.35** / 0.40 | 0.11 / **0.12** / 0.17 | 2.92x | 3.95x | 2.16x | native |
| labstack/echo | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.27 / **0.33** / 0.33 | 0.09 / **0.12** / 0.14 | 2.75x | 3.50x | 2.03x | native |
| gin-gonic/gin | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.28 / **0.30** / 0.47 | 0.16 / **0.17** / 0.27 | 1.74x | 2.20x | 1.06x (not assessed) | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.36 / **0.44** / 0.51 | 0.11 / **0.14** / 0.15 | 3.27x | 4.07x | 2.13x | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.29 / **0.35** / 0.37 | 0.15 / **0.17** / 0.19 | 1.95x | 2.27x | 2.11x | native |
| go-playground/validator | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.40 / **0.40** / 0.41 | 0.12 / **0.15** / 0.17 | 2.67x | 3.47x | 1.93x | native |
| glanceapp/glance | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.27 / **0.28** / 0.32 | 0.08 / **0.08** / 0.13 | 3.38x | 4.25x | 2.12x | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.20 / **0.30** / 0.31 | 0.06 / **0.10** / 0.11 | 3.00x | 3.53x | 2.43x | native |
| spf13/viper | AMD EPYC 9V74 80-Core Processor | 3/3 | 0.29 / **0.37** / 0.38 | 0.09 / **0.12** / 0.13 | 3.08x | 4.04x | 2.21x | native |
| avelino/awesome-go | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.21 / **0.23** / 0.31 | 0.07 / **0.08** / 0.09 | 3.00x | 3.64x | 2.21x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.21 / **0.24** / 0.27 | 0.06 / **0.06** / 0.07 | 3.86x | 5.20x | 2.72x | native |
| FiloSottile/mkcert | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.21 / **0.23** / 0.26 | 0.05 / **0.07** / 0.08 | 3.29x | 3.50x | 2.30x | native |

## Not comparable repositories (1)

| Repository | Kind | Reason |
| --- | --- | --- |
| kubernetes/minikube | missing | missing records (golangci=0, vxc=0) |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

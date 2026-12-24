# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-eca62ad3` (vxc `eca62ad35e3d`) | **Go:** `go version go1.27.5 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.16.0 built with go1.27.5 from (unknown, modified: ?, mod sum: "h1:Er6YTUyprObczJMwYGBKo1VGQQL8SkVxeDUWCXrGnl8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/51501216091
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/51491756260
- **Runner label:** `ubuntu-26.04` | **Total jobs collected:** 219 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 55 | 15983 / 15983 |
| AMD EPYC 7763 64-Core Processor | 4 | 51 | 15982 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 42 | 15700 / 15700 |
| AMD EPYC 9V45 96-Core Processor | 4 | 33 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 23 | 15982 / 15982 |
| Intel(R) Xeon(R) 6973P-C | 4 | 10 | 15982 / 15982 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 4 | 5 | 15982 / 15982 |

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | golangci | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 0.985x (0.985..1.013) | 0.993x (0.993..1.011) | 1.009x (1.002..1.011) |
| gohugoio/hugo | golangci | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 1.004x (0.710..1.004) | 1.025x (1.013..1.025) | 1.034x (0.965..1.063) |
| gohugoio/hugo | golangci | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 0.919x (0.919..1.042) | 1.036x (1.012..1.036) | 0.991x (0.964..1.001) |
| gohugoio/hugo | vxc | cold | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 1.020x (0.971..1.052) | 1.005x (1.001..1.005) | 0.999x (0.931..1.047) |
| gohugoio/hugo | vxc | edit | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 1.000x (1.000..1.010) | 1.000x (0.974..1.029) | 0.885x (0.797..0.937) |
| gohugoio/hugo | vxc | noop | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 0.973x (0.967..0.973) | 1.000x (0.973..1.000) | 0.962x (0.933..1.003) |
| spf13/cobra | golangci | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 0.994x (0.994..1.054) | 0.996x (0.978..0.996) | 0.916x (0.864..1.010) |
| spf13/cobra | golangci | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 1.024x (1.014..1.024) | 1.018x (1.002..1.018) | 1.022x (0.994..1.050) |
| spf13/cobra | golangci | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 1.018x (0.977..1.167) | 1.000x (0.978..1.061) | 0.991x (0.980..0.994) |
| spf13/cobra | vxc | cold | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 1.219x (0.956..1.530) | 0.920x (0.920..0.973) | 1.143x (0.852..1.250) |
| spf13/cobra | vxc | edit | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 0.944x (0.944..1.028) | 0.979x (0.941..1.031) | 1.015x (1.015..1.100) |
| spf13/cobra | vxc | noop | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 1.000x (1.000..2.000) | 1.250x (1.000..2.000) | 1.017x (0.971..1.278) |

- 4 vCPU · ubuntu-26.04 · native · cold/cpu · ±8.7% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · cold/mem · ±25.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · cold/wall · ±53.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/cpu · ±6.3% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/mem · ±25.4% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/wall · ±40.9% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/cpu · ±100.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/mem · ±27.8% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/wall · ±100.0% (6/6 pairs)

## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **68 / 100** (not comparable: 32 — excluded before the waves: 31, tool failed: 0, same-work: 1, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 0, missing: 0). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **7.53x** | 6.77x | 1.28x / 43.95x | 50 | 5 | 0 | 13 |
| cold | cpu | **8.53x** | 7.81x | 1.28x / 47.17x | 57 | 0 | 0 | 11 |
| cold | mem | **3.96x** | 3.84x | 1.07x / 16.61x | 51 | 3 | 0 | 14 |
| edit | wall | **2.80x** | 3.06x | 1.44x / 13.37x | 57 | 0 | 0 | 11 |
| edit | cpu | **3.12x** | 3.67x | 1.61x / 20.63x | 57 | 0 | 0 | 11 |
| edit | mem | **2.05x** | 2.20x | 0.67x / 10.56x | 55 | 1 | 0 | 12 |
| noop | wall | **3.08x** | 3.85x | 1.11x / 26.50x | 43 | 14 | 0 | 11 |
| noop | cpu | **3.68x** | 4.76x | 1.39x / 48.67x | 47 | 9 | 0 | 12 |
| noop | mem | **1.61x** | 1.83x | 0.60x / 6.04x | 40 | 10 | 3 | 15 |

## Fallback only (separate from native)

- cold: no comparable fallback pairs.
- edit: no comparable fallback pairs.
- noop: no comparable fallback pairs.

**Single-CPU check** (`AMD EPYC 9V74 80-Core Processor`): 2 repositories.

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
| traefik/traefik | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 708.61 / **719.89** / 825.82 | 27.61 / **28.62** / 36.06 | 24.76x | 22.80x | 8.26x | native |
| gohugoio/hugo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 731.76 / **836.81** / 1100.52 | 16.65 / **20.07** / 24.58 | 43.95x | 47.17x | 16.61x | native |
| tailscale/tailscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 398.79 / **427.76** / 582.56 | 12.99 / **14.69** / 19.57 | 29.77x (not assessed) | 32.51x (not assessed) | 10.92x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 522.78 / **638.93** / 856.55 | 28.01 / **35.33** / 45.05 | 18.66x | 20.13x | 6.92x | native |
| hashicorp/vault | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 358.57 / **374.80** / 376.00 | 30.36 / **31.92** / 32.49 | 11.74x (not assessed) | 14.60x (not assessed) | 3.90x (not assessed) | native |
| istio/istio | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 595.27 / **619.79** / 632.82 | 23.66 / **24.55** / 24.92 | 25.16x | 27.90x | 13.15x | native |
| k3s-io/k3s | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 301.50 / **344.18** / 346.82 | 46.55 / **48.00** / 49.07 | 7.01x | 10.12x | 10.62x | native |
| moby/moby | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 141.92 / **197.52** / 207.64 | 19.75 / **25.93** / 26.20 | 7.62x | 8.20x | 4.95x | native |
| aquasecurity/trivy | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 237.30 / **276.59** / 281.61 | 36.68 / **43.14** / 45.56 | 6.41x | 7.31x | 6.21x | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 238.67 / **241.65** / 309.38 | 26.30 / **27.98** / 34.39 | 9.00x | 9.74x | 5.46x | native |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| Wei-Shaw/sub2api | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 228.58 / **252.22** / 256.05 | 31.69 / **33.90** / 33.98 | 7.42x (not assessed) | 6.98x (not assessed) | 2.70x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 220.35 / **226.18** / 228.71 | 23.64 / **23.75** / 23.76 | 9.52x | 10.54x | 3.59x | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 124.16 / **134.92** / 136.17 | 16.42 / **16.73** / 19.03 | 7.56x | 8.27x | 2.71x | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 255.90 / **297.06** / 327.20 | 22.04 / **25.65** / 28.01 | 11.61x | 12.52x | 6.35x | native |
| hashicorp/terraform | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 185.62 / **214.81** / 228.66 | 17.10 / **19.41** / 22.36 | 10.86x (not assessed) | 12.27x (not assessed) | 5.50x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 184.85 / **214.37** / 236.10 | 16.16 / **18.31** / 20.18 | 11.70x (not assessed) | 12.82x (not assessed) | 6.14x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 24.83 / **26.31** / 33.07 | 2.46 / **2.65** / 3.42 | 9.93x | 10.19x | 4.91x | native |
| ethereum/go-ethereum | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 123.04 / **143.28** / 148.73 | 41.54 / **51.50** / 51.95 | 2.86x | 3.50x | 4.03x | native |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor | 3/3 | 63.85 / **64.70** / 82.21 | 7.68 / **7.85** / 10.93 | 8.24x | 9.28x | 4.77x | native |
| v2fly/v2ray-core | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 51.43 / **58.80** / 62.72 | 39.34 / **45.96** / 49.23 | 1.28x (tie) | 1.28x | 1.29x (not assessed) | native |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 108.04 / **119.53** / 166.34 | 28.60 / **33.29** / 45.55 | 3.65x | 3.79x | 2.84x | native |
| rclone/rclone | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 133.27 / **158.87** / 175.74 | 19.38 / **21.39** / 23.86 | 7.37x | 8.07x | 6.26x | native |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 95.91 / **129.45** / 133.16 | 44.78 / **59.58** / 61.90 | 2.15x | 3.57x | 3.61x | native |
| cli/cli | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 55.68 / **60.57** / 71.45 | 5.90 / **6.04** / 6.43 | 10.27x | 11.70x | 5.87x | native |
| projectdiscovery/nuclei | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 228.58 / **245.95** / 305.30 | 43.69 / **51.11** / 62.21 | 4.91x (not assessed) | 9.68x (not assessed) | 4.22x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 33.71 / **40.05** / 47.91 | 3.72 / **4.29** / 4.92 | 9.34x | 9.97x | 4.51x | native |
| authelia/authelia | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 129.48 / **185.77** / 186.56 | 39.51 / **55.39** / 55.41 | 3.35x | 6.12x | 2.95x | native |
| XTLS/Xray-core | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 46.36 / **53.73** / 54.59 | 33.94 / **39.30** / 40.07 | 1.37x (tie) | 1.37x | 1.28x (not assessed) | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 110.28 / **142.70** / 144.05 | 8.59 / **11.01** / 11.25 | 12.84x | 14.00x | 5.43x | native |
| The-Vibe-Company/quivr | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 53.23 / **68.22** / 76.97 | 5.57 / **7.33** / 8.36 | 9.31x (not assessed) | 9.79x (not assessed) | 3.60x (not assessed) | native |
| grafana/k6 | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 61.75 / **72.86** / 74.52 | 44.51 / **51.87** / 52.90 | 1.40x (tie) | 1.42x | 1.12x (tie) | native |
| kubernetes/minikube | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 124.86 / **148.32** / 150.12 | 14.76 / **15.83** / 15.94 | 9.30x | 10.04x | 6.47x | native |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 237.70 / **277.07** / 393.98 | 17.16 / **20.49** / 28.94 | 13.61x | 15.63x | 8.93x | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 146.07 / **154.16** / 161.04 | 48.26 / **49.99** / 51.20 | 3.03x | 6.27x | 3.36x | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 56.35 / **83.22** / 83.42 | 37.13 / **51.74** / 52.31 | 1.59x (not assessed) | 1.94x | 1.27x (not assessed) | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 23.80 / **28.10** / 38.06 | 15.64 / **17.59** / 22.70 | 1.60x (not assessed) | 1.67x | 1.15x (tie) | native |
| alibaba/open-code-review | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 51.45 / **69.65** / 77.64 | 4.41 / **6.54** / 6.78 | 11.45x | 11.87x | 5.04x | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 106.65 / **157.32** / 165.97 | 9.09 / **13.39** / 14.02 | 11.75x (not assessed) | 12.73x (not assessed) | 4.11x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor | 3/3 | 89.98 / **91.92** / 93.20 | 7.54 / **7.76** / 8.33 | 11.85x | 11.98x | 5.76x | native |
| helm/helm | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 107.07 / **122.95** / 151.64 | 9.32 / **10.44** / 13.58 | 11.49x | 12.40x | 6.82x | native |
| derailed/k9s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 151.21 / **190.06** / 238.84 | 23.66 / **29.26** / 36.96 | 6.46x | 7.44x | 4.22x | native |
| gogs/gogs | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 69.83 / **77.18** / 81.44 | 7.69 / **8.49** / 9.29 | 9.08x | 9.23x | 2.07x | native |
| juanfont/headscale | AMD EPYC 9V74 80-Core Processor | 3/3 | 177.07 / **179.83** / 181.49 | 19.92 / **20.15** / 20.69 | 8.89x (not assessed) | 9.40x (not assessed) | 3.58x (not assessed) | native |
| docker/compose | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 52.14 / **71.60** / 72.09 | 7.00 / **9.04** / 9.27 | 7.72x | 9.49x | 4.94x | native |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 69.01 / **84.95** / 89.54 | 8.76 / **10.61** / 11.44 | 7.88x | 8.54x | 4.60x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 55.82 / **58.11** / 85.15 | 31.14 / **33.83** / 47.29 | 1.79x | 1.84x | 2.00x | native |
| beego/beego | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 67.46 / **77.68** / 81.54 | 34.85 / **40.26** / 42.50 | 1.93x | 3.88x | 4.24x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 47.08 / **55.42** / 67.90 | 6.38 / **7.69** / 9.12 | 7.38x (not assessed) | 8.73x (not assessed) | 3.08x (not assessed) | native |
| danielmiessler/Fabric | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 129.20 / **140.66** / 191.99 | 31.58 / **37.48** / 47.56 | 4.04x | 8.88x | 7.54x | native |
| schollz/croc | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 100.24 / **102.50** / 103.27 | 4.47 / **4.64** / 4.68 | 22.09x (not assessed) | 23.75x (not assessed) | 9.43x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 22.92 / **26.07** / 30.38 | 3.35 / **3.69** / 4.06 | 7.07x | 8.37x | 2.35x | native |
| go-gorm/gorm | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 37.97 / **39.68** / 43.44 | 29.33 / **29.99** / 31.47 | 1.35x (tie) | 2.11x | 1.58x | native |
| evanw/esbuild | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 18.58 / **21.49** / 28.74 | 2.49 / **3.14** / 3.90 | 7.37x | 7.53x | 2.45x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 30.22 / **30.60** / 46.03 | 3.52 / **3.82** / 5.91 | 8.01x | 8.48x | 3.02x | native |
| wagoodman/dive | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 33.97 / **37.85** / 40.05 | 4.03 / **4.29** / 4.35 | 9.21x | 9.60x | 4.12x | native |
| charmbracelet/bubbletea | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 8.98 / **10.04** / 12.08 | 1.33 / **1.77** / 2.48 | 5.67x | 6.86x | 2.59x | native |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 15.16 / **20.56** / 22.86 | 2.69 / **2.78** / 3.05 | 7.40x | 7.76x | 3.09x | native |
| labstack/echo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 17.27 / **20.24** / 25.07 | 2.35 / **2.78** / 3.48 | 7.28x | 7.98x | 2.79x | native |
| gin-gonic/gin | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 35.51 / **36.18** / 42.09 | 3.76 / **4.11** / 4.26 | 9.62x | 10.26x | 6.03x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 19.53 / **20.77** / 25.77 | 2.94 / **3.07** / 3.70 | 6.77x | 6.82x | 2.24x | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 10.93 / **16.06** / 16.23 | 7.35 / **11.48** / 12.63 | 1.40x (tie) | 1.55x | 1.07x (tie) | native |
| go-playground/validator | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 13.40 / **13.77** / 13.92 | 1.71 / **1.78** / 2.89 | 7.74x | 8.52x | 3.49x | native |
| glanceapp/glance | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 18.82 / **20.32** / 26.34 | 2.88 / **2.99** / 4.09 | 6.53x | 6.84x | 2.37x | native |
| spf13/cobra | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 8.48 / **9.52** / 12.50 | 1.39 / **1.47** / 2.08 | 6.10x | 6.95x | 2.42x | native |
| spf13/viper | AMD EPYC 9V74 80-Core Processor | 3/3 | 19.13 / **19.79** / 20.32 | 2.47 / **2.60** / 4.01 | 7.36x | 7.89x | 3.37x | native |
| avelino/awesome-go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 15.44 / **17.59** / 21.22 | 2.06 / **2.34** / 3.41 | 7.50x | 7.74x | 2.90x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 13.61 / **14.30** / 17.21 | 2.21 / **2.26** / 2.44 | 6.33x | 7.41x | 2.70x | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 9.13 / **9.24** / 14.04 | 1.43 / **1.57** / 2.83 | 5.82x | 6.48x | 2.49x | native |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 6.59 / **6.80** / 9.30 | 1.44 / **1.52** / 1.89 | 4.72x | 6.69x | 6.34x | native |
| gohugoio/hugo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.74 / **2.23** / 2.85 | 0.90 / **1.10** / 1.38 | 2.03x | 2.22x | 1.83x | native |
| tailscale/tailscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.27 / **2.83** / 3.78 | 1.43 / **1.61** / 2.01 | 1.76x (not assessed) | 2.07x (not assessed) | 0.82x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 14.40 / **18.52** / 24.72 | 7.09 / **8.37** / 11.43 | 2.16x | 2.12x | 5.13x | native |
| hashicorp/vault | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 23.82 / **25.76** / 25.80 | 6.70 / **6.88** / 6.91 | 3.73x (not assessed) | 4.32x (not assessed) | 2.14x (not assessed) | native |
| istio/istio | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 4.67 / **4.82** / 4.83 | 2.24 / **2.44** / 2.49 | 1.98x | 2.49x | 1.56x | native |
| k3s-io/k3s | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 4.84 / **5.87** / 6.91 | 1.90 / **1.94** / 1.95 | 3.09x | 4.14x | 3.57x | native |
| moby/moby | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 10.91 / **15.36** / 15.75 | 4.27 / **6.05** / 6.16 | 2.56x | 2.65x | 1.79x | native |
| aquasecurity/trivy | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 10.90 / **13.79** / 14.85 | 1.38 / **1.77** / 1.87 | 7.90x | 12.19x | 5.03x | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 2.64 / **2.75** / 3.44 | 1.39 / **1.48** / 1.89 | 1.86x | 2.22x | 0.72x (not assessed) | native |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| Wei-Shaw/sub2api | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 81.12 / **82.23** / 87.84 | 18.42 / **19.09** / 19.72 | 4.40x (not assessed) | 2.95x (not assessed) | 1.90x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 43.15 / **44.17** / 44.44 | 15.43 / **15.74** / 16.02 | 2.82x | 2.53x | 1.99x | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 21.99 / **23.61** / 24.79 | 10.27 / **10.41** / 10.82 | 2.27x | 2.14x | 1.43x | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 3.13 / **3.67** / 4.17 | 1.48 / **1.76** / 2.10 | 2.09x | 2.98x | 1.51x | native |
| hashicorp/terraform | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.82 / **3.45** / 3.73 | 1.42 / **1.70** / 1.86 | 2.01x (not assessed) | 3.12x (not assessed) | 1.89x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.90 / **2.07** / 2.35 | 1.16 / **1.20** / 1.38 | 1.70x (not assessed) | 2.30x (not assessed) | 0.67x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.74 / **0.77** / 1.15 | 0.18 / **0.19** / 0.27 | 4.11x | 5.03x | 2.33x | native |
| ethereum/go-ethereum | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 4.21 / **4.48** / 4.77 | 0.94 / **1.18** / 1.23 | 3.88x | 5.95x | 2.96x | native |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor | 3/3 | 11.38 / **11.54** / 15.42 | 3.21 / **3.24** / 4.40 | 3.55x | 3.81x | 3.21x | native |
| v2fly/v2ray-core | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.08 / **2.43** / 2.51 | 1.43 / **1.62** / 1.67 | 1.50x | 1.61x | 1.46x | native |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.80 / **2.05** / 2.94 | 0.63 / **0.76** / 1.02 | 2.86x | 3.93x | 3.99x | native |
| rclone/rclone | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 7.44 / **8.29** / 9.60 | 1.63 / **1.77** / 2.03 | 4.68x | 6.74x | 3.98x | native |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 10.72 / **14.21** / 14.31 | 0.77 / **1.07** / 1.13 | 13.37x | 20.63x | 10.44x | native |
| cli/cli | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.41 / **3.62** / 4.43 | 0.56 / **0.62** / 0.80 | 5.84x | 8.81x | 4.27x | native |
| projectdiscovery/nuclei | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 4.50 / **5.35** / 5.94 | 2.16 / **2.40** / 2.80 | 2.12x (not assessed) | 2.81x (not assessed) | 1.97x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.51 / **0.57** / 0.77 | 0.28 / **0.28** / 0.33 | 2.04x | 3.12x | 1.82x | native |
| authelia/authelia | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 9.51 / **14.29** / 15.02 | 4.24 / **6.04** / 6.13 | 2.33x | 2.41x | 1.38x | native |
| XTLS/Xray-core | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.80 / **3.42** / 3.65 | 1.73 / **1.91** / 1.94 | 1.76x | 1.74x | 1.52x | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.80 / **2.23** / 2.25 | 0.91 / **1.05** / 1.13 | 1.99x | 3.08x | 3.35x | native |
| The-Vibe-Company/quivr | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.94 / **1.16** / 1.36 | 0.50 / **0.64** / 0.75 | 1.81x (not assessed) | 2.67x (not assessed) | 1.70x (not assessed) | native |
| grafana/k6 | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.35 / **1.65** / 1.88 | 0.86 / **1.07** / 1.07 | 1.57x | 2.24x | 3.17x | native |
| kubernetes/minikube | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 5.57 / **6.95** / 7.25 | 0.73 / **0.96** / 1.02 | 7.55x | 12.03x | 5.08x | native |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 7.48 / **8.26** / 12.20 | 1.35 / **1.62** / 2.18 | 5.54x | 7.87x | 2.68x | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 8.49 / **8.60** / 8.82 | 0.83 / **0.89** / 0.98 | 9.91x | 16.29x | 10.56x | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.93 / **1.26** / 1.31 | 0.61 / **0.89** / 0.91 | 1.44x | 1.80x | 1.05x (tie) | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.11 / **1.44** / 1.66 | 0.66 / **0.77** / 0.98 | 1.69x | 1.85x | 1.71x | native |
| alibaba/open-code-review | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.48 / **2.12** / 2.36 | 0.85 / **1.15** / 1.28 | 1.84x | 2.28x | 1.80x | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 6.03 / **9.55** / 10.49 | 2.08 / **3.20** / 3.34 | 2.98x (not assessed) | 2.96x (not assessed) | 1.90x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor | 3/3 | 3.22 / **3.23** / 3.30 | 0.86 / **0.87** / 1.05 | 3.71x | 4.38x | 2.32x | native |
| helm/helm | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 5.14 / **6.01** / 7.06 | 1.09 / **1.27** / 1.60 | 4.72x | 5.56x | 3.36x | native |
| derailed/k9s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.70 / **3.51** / 4.05 | 1.56 / **1.74** / 2.12 | 1.91x | 2.66x | 3.29x | native |
| gogs/gogs | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 4.29 / **4.83** / 4.87 | 1.95 / **2.15** / 2.18 | 2.22x | 2.64x | 1.82x | native |
| juanfont/headscale | AMD EPYC 9V74 80-Core Processor | 3/3 | 1.95 / **1.98** / 1.98 | 0.90 / **0.92** / 0.94 | 2.12x (not assessed) | 2.41x (not assessed) | 0.76x (not assessed) | native |
| docker/compose | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 5.48 / **6.92** / 7.12 | 2.07 / **2.52** / 2.75 | 2.65x | 2.39x | 2.70x | native |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 6.04 / **7.52** / 7.63 | 2.61 / **3.21** / 3.73 | 2.31x | 2.73x | 1.80x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 20.83 / **20.91** / 30.80 | 11.43 / **12.20** / 15.86 | 1.82x | 1.90x | 1.35x | native |
| beego/beego | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.68 / **0.77** / 0.82 | 0.28 / **0.29** / 0.30 | 2.66x | 3.45x | 1.76x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.96 / **1.36** / 1.53 | 0.40 / **0.44** / 0.55 | 2.78x (not assessed) | 3.14x (not assessed) | 1.12x (not assessed) | native |
| danielmiessler/Fabric | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.96 / **2.21** / 2.96 | 0.97 / **1.11** / 1.46 | 2.02x | 2.35x | 2.12x | native |
| schollz/croc | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.75 / **0.80** / 0.82 | 0.37 / **0.38** / 0.40 | 2.00x (not assessed) | 2.72x (not assessed) | 1.40x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.65 / **0.80** / 0.88 | 0.17 / **0.22** / 0.22 | 3.82x | 5.16x | 2.73x | native |
| go-gorm/gorm | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.43 / **1.52** / 2.11 | 0.52 / **0.58** / 0.61 | 2.75x | 2.66x | 1.55x | native |
| evanw/esbuild | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.66 / **0.77** / 0.96 | 0.15 / **0.20** / 0.22 | 4.40x | 4.97x | 2.30x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.81 / **0.83** / 1.27 | 0.26 / **0.27** / 0.51 | 3.07x | 3.38x | 1.39x | native |
| wagoodman/dive | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.89 / **0.99** / 1.11 | 0.22 / **0.22** / 0.23 | 4.30x | 6.51x | 3.13x | native |
| charmbracelet/bubbletea | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.99 / **1.29** / 1.42 | 0.17 / **0.18** / 0.23 | 6.17x | 5.91x | 2.17x | native |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.79 / **1.07** / 1.32 | 0.25 / **0.33** / 0.36 | 3.24x | 3.29x | 2.11x | native |
| labstack/echo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.50 / **3.00** / 3.72 | 0.49 / **0.63** / 0.72 | 5.10x | 4.97x | 1.95x | native |
| gin-gonic/gin | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 3.69 / **3.89** / 4.40 | 0.72 / **0.72** / 0.80 | 5.40x | 6.10x | 2.76x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.85 / **1.04** / 1.12 | 0.38 / **0.43** / 0.50 | 2.24x | 2.45x | 1.90x | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.46 / **3.65** / 3.72 | 0.46 / **0.68** / 0.68 | 5.37x | 6.79x | 3.06x | native |
| go-playground/validator | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.00 / **3.09** / 3.11 | 0.67 / **0.71** / 0.74 | 4.23x | 4.02x | 2.24x | native |
| glanceapp/glance | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.61 / **0.64** / 0.72 | 0.26 / **0.26** / 0.35 | 2.35x | 2.40x | 1.81x | native |
| spf13/cobra | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.30 / **1.36** / 1.89 | 0.27 / **0.31** / 0.44 | 4.39x | 4.59x | 1.48x | native |
| spf13/viper | AMD EPYC 9V74 80-Core Processor | 3/3 | 2.35 / **2.59** / 2.61 | 0.27 / **0.28** / 0.30 | 8.70x | 8.47x | 2.29x | native |
| avelino/awesome-go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.35 / **0.41** / 0.49 | 0.12 / **0.14** / 0.21 | 2.92x | 3.68x | 2.11x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.40 / **0.41** / 0.48 | 0.11 / **0.11** / 0.14 | 3.64x | 4.86x | 2.45x | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.31 / **0.34** / 0.48 | 0.07 / **0.07** / 0.11 | 4.43x | 4.95x | 2.92x | native |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.23 / **2.28** / 3.31 | 0.66 / **0.70** / 0.97 | 3.38x | 3.58x | 1.02x (tie) | native |
| gohugoio/hugo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.00 / **1.21** / 1.53 | 0.35 / **0.47** / 0.60 | 2.57x | 3.66x | 1.27x (tie) | native |
| tailscale/tailscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.73 / **1.91** / 2.62 | 0.74 / **0.89** / 1.23 | 2.15x (not assessed) | 2.76x (not assessed) | 1.53x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 4.59 / **5.89** / 7.97 | 3.31 / **3.52** / 5.39 | 1.48x (tie) | 1.77x (tie) | 0.90x (tie) | native |
| hashicorp/vault | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.55 / **2.72** / 2.73 | 0.79 / **0.85** / 0.92 | 3.00x (not assessed) | 4.15x (not assessed) | 1.36x (not assessed) | native |
| istio/istio | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.98 / **3.15** / 3.20 | 1.17 / **1.39** / 1.39 | 2.30x | 2.90x | 1.27x (tie) | native |
| k3s-io/k3s | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.87 / **2.18** / 2.25 | 0.62 / **0.71** / 0.72 | 3.07x | 3.82x | 1.79x | native |
| moby/moby | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.59 / **2.23** / 2.28 | 1.26 / **1.69** / 1.78 | 1.28x (tie) | 1.47x (tie) | 0.77x (not assessed) | native |
| aquasecurity/trivy | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.34 / **2.90** / 2.96 | 1.38 / **1.72** / 1.86 | 1.69x (tie) | 2.22x | 0.75x (not assessed) | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 2.30 / **2.39** / 3.11 | 0.88 / **1.01** / 1.26 | 2.47x | 2.85x | 1.35x | native |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| Wei-Shaw/sub2api | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.62 / **1.92** / 1.92 | 0.58 / **0.72** / 0.74 | 2.67x (not assessed) | 3.40x (not assessed) | 1.35x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 2.53 / **2.54** / 2.57 | 0.81 / **0.90** / 0.92 | 2.86x | 3.20x | 1.19x (tie) | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.51 / **1.67** / 1.72 | 0.87 / **0.92** / 0.93 | 1.82x (tie) | 2.01x (not assessed) | 0.77x (not assessed) | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.24 / **2.62** / 3.00 | 0.89 / **1.04** / 1.33 | 2.52x | 3.08x | 1.35x | native |
| hashicorp/terraform | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.64 / **1.94** / 2.22 | 1.06 / **1.22** / 1.38 | 1.59x (not assessed) | 2.14x (not assessed) | 0.64x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.89 / **2.03** / 2.27 | 1.17 / **1.17** / 1.36 | 1.67x (not assessed) | 2.26x (not assessed) | 0.68x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.69 / **0.72** / 1.08 | 0.08 / **0.09** / 0.14 | 8.00x | 12.36x | 3.98x | native |
| ethereum/go-ethereum | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.02 / **1.23** / 1.35 | 0.92 / **1.12** / 1.18 | 1.11x (tie) | 1.44x (tie) | 0.64x (vxc slower) | native |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor | 3/3 | 0.72 / **0.75** / 1.01 | 0.39 / **0.39** / 0.51 | 1.92x (tie) | 2.20x | 1.72x | native |
| v2fly/v2ray-core | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.74 / **0.84** / 0.88 | 0.44 / **0.50** / 0.52 | 1.68x (tie) | 1.82x (tie) | 1.21x (tie) | native |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.67 / **0.76** / 1.07 | 0.33 / **0.40** / 0.57 | 1.90x (tie) | 2.28x | 1.57x | native |
| rclone/rclone | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.79 / **1.89** / 2.10 | 1.27 / **1.35** / 1.55 | 1.40x (tie) | 1.54x (tie) | 0.71x (vxc slower) | native |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.71 / **1.04** / 1.05 | 0.52 / **0.73** / 0.80 | 1.37x (tie) | 1.55x (tie) | 0.82x (tie) | native |
| cli/cli | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.07 / **1.15** / 1.55 | 0.37 / **0.38** / 0.54 | 2.89x | 3.16x | 1.61x | native |
| projectdiscovery/nuclei | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.65 / **1.75** / 2.34 | 0.58 / **0.59** / 0.72 | 2.97x (not assessed) | 3.78x (not assessed) | 1.62x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.38 / **0.42** / 0.53 | 0.04 / **0.05** / 0.05 | 9.50x | 19.60x | 5.11x | native |
| authelia/authelia | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.08 / **1.60** / 1.61 | 0.41 / **0.57** / 0.59 | 2.73x | 2.71x | 1.08x (tie) | native |
| XTLS/Xray-core | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.69 / **0.83** / 0.85 | 0.36 / **0.47** / 0.47 | 1.81x (tie) | 1.98x (tie) | 1.29x (not assessed) | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.92 / **1.14** / 1.15 | 0.32 / **0.40** / 0.45 | 2.88x | 3.70x | 1.62x | native |
| The-Vibe-Company/quivr | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.64 / **0.82** / 0.94 | 0.23 / **0.29** / 0.30 | 2.83x (not assessed) | 3.73x (not assessed) | 1.57x (not assessed) | native |
| grafana/k6 | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.67 / **0.83** / 0.86 | 0.50 / **0.66** / 0.67 | 1.28x (tie) | 1.39x (tie) | 1.25x (tie) | native |
| kubernetes/minikube | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.11 / **1.40** / 1.43 | 0.32 / **0.45** / 0.53 | 3.11x | 3.84x | 1.62x | native |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.33 / **1.50** / 2.21 | 0.41 / **0.45** / 0.70 | 3.24x | 3.59x | 1.16x (tie) | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.25 / **1.35** / 1.35 | 0.44 / **0.44** / 0.52 | 2.84x | 3.58x | 1.37x | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.78 / **1.06** / 1.08 | 0.28 / **0.45** / 0.46 | 2.36x | 2.86x | 1.50x | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.44 / **0.57** / 0.67 | 0.22 / **0.29** / 0.36 | 1.97x (tie) | 2.18x | 1.84x | native |
| alibaba/open-code-review | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.62 / **0.74** / 0.78 | 0.17 / **0.24** / 0.31 | 3.08x | 3.61x | 1.56x | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.89 / **1.34** / 1.39 | 0.22 / **0.33** / 0.38 | 4.05x (not assessed) | 4.68x (not assessed) | 1.65x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor | 3/3 | 0.87 / **0.90** / 1.05 | 0.08 / **0.08** / 0.09 | 10.88x | 13.26x | 4.32x | native |
| helm/helm | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.02 / **1.21** / 1.37 | 0.05 / **0.06** / 0.07 | 20.17x | 24.60x | 5.23x | native |
| derailed/k9s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.42 / **1.94** / 2.10 | 0.34 / **0.46** / 0.55 | 4.18x | 4.61x | 1.74x | native |
| gogs/gogs | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.85 / **0.88** / 0.89 | 0.21 / **0.22** / 0.26 | 4.00x | 4.87x | 1.58x | native |
| juanfont/headscale | AMD EPYC 9V74 80-Core Processor | 3/3 | 1.68 / **1.70** / 1.71 | 0.45 / **0.46** / 0.47 | 3.70x (not assessed) | 3.55x (not assessed) | 0.97x (not assessed) | native |
| docker/compose | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.94 / **1.29** / 1.44 | 0.06 / **0.08** / 0.09 | 15.67x | 12.25x | 3.72x | native |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.73 / **0.85** / 0.91 | 0.25 / **0.30** / 0.33 | 2.83x | 3.40x | 1.51x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.90 / **0.91** / 1.35 | 0.43 / **0.46** / 0.70 | 1.96x (tie) | 1.64x (tie) | 0.60x (vxc slower) | native |
| beego/beego | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.53 / **0.58** / 0.60 | 0.04 / **0.04** / 0.04 | 14.50x | 31.20x | 4.27x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.69 / **0.88** / 1.08 | 0.16 / **0.21** / 0.26 | 4.19x (not assessed) | 4.51x (not assessed) | 2.07x (not assessed) | native |
| danielmiessler/Fabric | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.72 / **0.73** / 0.98 | 0.21 / **0.22** / 0.32 | 3.27x | 4.03x | 1.73x | native |
| schollz/croc | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.52 / **0.55** / 0.56 | 0.15 / **0.15** / 0.16 | 3.50x (not assessed) | 4.16x (not assessed) | 1.65x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.37 / **0.42** / 0.43 | 0.09 / **0.11** / 0.11 | 3.91x | 5.06x | 2.58x | native |
| go-gorm/gorm | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.47 / **0.50** / 0.65 | 0.02 / **0.03** / 0.04 | 21.67x | 34.33x | 5.34x | native |
| evanw/esbuild | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.38 / **0.47** / 0.56 | 0.02 / **0.03** / 0.03 | 18.67x | 39.00x | 4.71x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.58 / **0.63** / 0.93 | 0.11 / **0.12** / 0.22 | 5.25x | 5.38x | 2.27x | native |
| wagoodman/dive | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.53 / **0.53** / 0.56 | 0.02 / **0.02** / 0.03 | 26.50x | 48.67x | 5.66x | native |
| charmbracelet/bubbletea | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.20 / **0.25** / 0.27 | 0.02 / **0.03** / 0.03 | 9.00x | 10.60x | 4.06x | native |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.50 / **0.67** / 0.89 | 0.06 / **0.09** / 0.11 | 8.09x | 8.50x | 3.57x | native |
| labstack/echo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.28 / **0.34** / 0.41 | 0.07 / **0.09** / 0.11 | 3.78x | 4.56x | 2.57x | native |
| gin-gonic/gin | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.38 / **0.38** / 0.43 | 0.12 / **0.13** / 0.13 | 3.17x | 3.48x | 1.48x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.37 / **0.41** / 0.45 | 0.09 / **0.09** / 0.11 | 4.11x | 5.65x | 2.78x | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.24 / **0.38** / 0.38 | 0.09 / **0.15** / 0.17 | 2.53x | 2.78x | 2.71x | native |
| go-playground/validator | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.27 / **0.27** / 0.27 | 0.02 / **0.02** / 0.03 | 13.50x | 16.50x | 3.81x | native |
| glanceapp/glance | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.26 / **0.27** / 0.35 | 0.06 / **0.06** / 0.07 | 4.50x | 5.50x | 3.00x | native |
| spf13/cobra | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.41 / **0.43** / 0.60 | 0.03 / **0.03** / 0.04 | 14.33x | 15.80x | 4.05x | native |
| spf13/viper | AMD EPYC 9V74 80-Core Processor | 3/3 | 0.62 / **0.66** / 0.74 | 0.03 / **0.03** / 0.03 | 22.00x | 26.20x | 6.01x | native |
| avelino/awesome-go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.24 / **0.28** / 0.35 | 0.05 / **0.06** / 0.10 | 4.67x | 4.85x | 3.00x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.27 / **0.32** / 0.32 | 0.02 / **0.02** / 0.02 | 16.00x | 33.00x | 6.04x | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.19 / **0.22** / 0.28 | 0.01 / **0.02** / 0.02 | 14.00x | 26.50x | 4.85x | native |

## Excluded before the waves (31)

| Repository | Reason |
| --- | --- |
| pingcap/tidb | acceptance reported typecheck diagnostics on golangci (1) |
| cockroachdb/cockroach | acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | acceptance reported typecheck diagnostics on golangci (1) |
| milvus-io/milvus | acceptance reported typecheck diagnostics on golangci (1) |
| yetone/magpie | acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | acceptance reported typecheck diagnostics on golangci (1) |
| infiniflow/ragflow | acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | acceptance reported typecheck diagnostics on golangci (1) |
| photoprism/photoprism | acceptance reported typecheck diagnostics on golangci (1) |
| netbirdio/netbird | acceptance reported typecheck diagnostics on golangci (2) |
| goharbor/harbor | acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | acceptance reported typecheck diagnostics on golangci (2) |
| QuantumNous/new-api | acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | acceptance reported typecheck diagnostics on golangci (1) |
| sipeed/picoclaw | acceptance reported typecheck diagnostics on golangci (1) |
| AlistGo/alist | acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | acceptance reported typecheck diagnostics on golangci (1) |
| syncthing/syncthing | acceptance reported typecheck diagnostics on golangci (1) |
| TheAlgorithms/Go | v1 configuration requires a separate same-work migration gate |
| wailsapp/wails | acceptance reported typecheck diagnostics on golangci (1) |
| fatedier/frp | acceptance reported typecheck diagnostics on golangci (1) |
| binwiederhier/ntfy | acceptance reported typecheck diagnostics on golangci (1) |
| segmentio/kafka-go | v1 configuration requires a separate same-work migration gate |
| IceWhaleTech/CasaOS | acceptance reported typecheck diagnostics on golangci (1) |
| robertkrimen/otto | v1 configuration requires a separate same-work migration gate |
| iawia002/lux | v1 configuration requires a separate same-work migration gate |
| chubin/wttr.in | acceptance reported typecheck diagnostics on golangci (1) |
| jesseduffield/lazydocker | v1 configuration requires a separate same-work migration gate |
| ehang-io/nps | acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | v1 configuration requires a separate same-work migration gate |

## Not comparable repositories (1)

| Repository | Kind | Reason |
| --- | --- | --- |
| Tencent/WeKnora | same-work | golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings differ across runs; edit normalized diagnostics differ between tools; golangci noop findings differ across runs; noop normalized diagnostics differ between tools |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

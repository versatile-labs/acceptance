# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-f8b51309` (vxc `f8b513090e29`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/49808080608
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/49431022517
- **Runner label:** `ubuntu-26.04` | **Total jobs collected:** 219 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 55 | 15983 / 15987 |
| AMD EPYC 7763 64-Core Processor | 4 | 52 | 15983 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 38 | 15700 / 15700 |
| AMD EPYC 9V45 96-Core Processor | 4 | 35 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 26 | 15982 / 15982 |
| Intel(R) Xeon(R) 6973P-C | 4 | 7 | 15982 / 15982 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 4 | 6 | 15982 / 15982 |

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | golangci | cold | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 1.000x (0.990..1.000) | 0.998x (0.990..0.998) | 0.990x (0.989..0.996) |
| gohugoio/hugo | golangci | edit | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 0.943x (0.894..1.029) | 1.031x (0.967..1.044) | 1.038x (0.853..1.061) |
| gohugoio/hugo | golangci | noop | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 0.909x (0.882..1.043) | 1.007x (0.989..1.040) | 0.975x (0.958..0.975) |
| gohugoio/hugo | vxc | cold | Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.040x (0.976..1.040) | 1.012x (0.985..1.012) | 1.037x (0.964..1.071) |
| gohugoio/hugo | vxc | edit | Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 0.990x (0.979..0.993) | 0.975x (0.975..1.009) | 1.107x (1.025..1.181) |
| gohugoio/hugo | vxc | noop | Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.000x (0.979..1.015) | 1.000x (1.000..1.024) | 0.973x (0.966..1.036) |
| spf13/cobra | golangci | cold | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3 | 1.000x (0.950..1.034) | 0.997x (0.947..1.008) | 1.002x (0.939..1.049) |
| spf13/cobra | golangci | edit | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3 | 1.005x (1.000..1.019) | 1.014x (0.978..1.022) | 0.969x (0.928..1.021) |
| spf13/cobra | golangci | noop | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3 | 1.000x (0.956..1.000) | 0.993x (0.935..0.993) | 0.995x (0.983..1.014) |
| spf13/cobra | vxc | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3 | 1.013x (0.957..1.263) | 1.019x (0.972..1.019) | 1.043x (0.928..1.075) |
| spf13/cobra | vxc | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3 | 1.062x (1.000..1.062) | 1.030x (1.021..1.030) | 1.009x (0.977..1.020) |
| spf13/cobra | vxc | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3 | 1.000x (1.000..1.000) | 0.947x (0.947..1.083) | 0.988x (0.967..1.033) |

- 4 vCPU · ubuntu-26.04 · native · cold/cpu · ±5.6% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · cold/mem · ±7.8% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · cold/wall · ±26.3% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/cpu · ±5.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/mem · ±18.1% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/wall · ±11.9% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/cpu · ±8.3% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/mem · ±5.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/wall · ±13.4% (6/6 pairs)

## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **66 / 100** (not comparable: 34 — excluded before the waves: 31, tool failed: 0, same-work: 3, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 0, missing: 0). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **7.44x** | 6.84x | 1.35x / 44.52x | 52 | 0 | 0 | 14 |
| cold | cpu | **8.35x** | 7.94x | 1.37x / 47.27x | 52 | 0 | 0 | 14 |
| cold | mem | **3.79x** | 3.70x | 0.96x / 15.86x | 51 | 1 | 0 | 14 |
| edit | wall | **3.11x** | 3.22x | 1.33x / 12.59x | 52 | 0 | 0 | 14 |
| edit | cpu | **3.49x** | 3.84x | 1.68x / 19.69x | 52 | 0 | 0 | 14 |
| edit | mem | **2.25x** | 2.53x | 0.71x / 11.83x | 50 | 1 | 0 | 15 |
| noop | wall | **2.48x** | 2.54x | 1.09x / 7.00x | 51 | 1 | 0 | 14 |
| noop | cpu | **2.92x** | 2.89x | 1.33x / 7.40x | 52 | 0 | 0 | 14 |
| noop | mem | **1.37x** | 1.43x | 0.60x / 3.34x | 43 | 1 | 8 | 14 |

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
| traefik/traefik | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 711.02 / **720.85** / 839.37 | 24.80 / **25.77** / 35.15 | 27.97x | 24.64x | 8.11x | native |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 736.48 / **767.98** / 771.94 | 16.30 / **16.58** / 17.34 | 44.52x | 47.27x | 15.86x | native |
| tailscale/tailscale | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 397.68 / **432.35** / 583.13 | 13.17 / **14.47** / 19.18 | 30.20x (not assessed) | 33.06x (not assessed) | 10.64x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 568.91 / **860.84** / 866.50 | 28.87 / **42.59** / 43.63 | 19.86x | 21.34x | 7.36x | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 508.71 / **559.90** / 563.42 | 41.81 / **45.43** / 48.24 | 12.17x (not assessed) | 14.99x (not assessed) | 4.13x (not assessed) | native |
| istio/istio | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 427.72 / **459.88** / 494.14 | 16.24 / **17.65** / 18.85 | 26.21x | 28.86x | 12.88x | native |
| k3s-io/k3s | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 305.02 / **345.78** / 354.78 | 42.25 / **49.87** / 50.48 | 7.03x | 10.02x | 10.63x | native |
| moby/moby | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 137.54 / **145.13** / 216.74 | 17.28 / **18.22** / 28.00 | 7.96x | 8.27x | 5.70x | native |
| aquasecurity/trivy | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 214.31 / **273.18** / 314.17 | 32.07 / **42.88** / 45.50 | 6.68x | 7.50x | 6.14x | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 248.26 / **301.87** / 322.61 | 26.52 / **32.87** / 36.21 | 9.18x (not assessed) | 9.84x (not assessed) | 5.08x (not assessed) | native |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| Wei-Shaw/sub2api | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 263.91 / **337.26** / 337.54 | 35.96 / **44.67** / 44.81 | 7.53x (not assessed) | 7.15x (not assessed) | 2.66x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 179.42 / **232.21** / 236.80 | 19.06 / **24.53** / 25.32 | 9.41x | 10.29x | 3.29x | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 136.04 / **141.23** / 206.28 | 17.56 / **18.44** / 26.61 | 7.75x | 8.20x | 2.53x | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 316.03 / **323.62** / 330.88 | 27.23 / **27.67** / 27.82 | 11.88x | 12.82x | 5.93x | native |
| hashicorp/terraform | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 190.71 / **208.06** / 263.75 | 16.79 / **18.53** / 23.17 | 11.36x (not assessed) | 12.75x (not assessed) | 4.98x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 162.44 / **237.39** / 241.43 | 15.19 / **19.69** / 19.92 | 11.92x (not assessed) | 13.17x (not assessed) | 5.87x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 40.08 / **41.30** / 41.95 | 4.88 / **5.24** / 5.36 | 7.88x | 9.69x | 3.68x | native |
| ethereum/go-ethereum | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 121.28 / **125.70** / 126.33 | 41.17 / **43.10** / 43.49 | 2.92x | 3.59x | 4.14x | native |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 48.85 / **59.86** / 63.62 | 5.80 / **6.83** / 7.09 | 8.76x | 9.05x | 5.34x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 126.17 / **131.22** / 150.24 | 34.25 / **36.34** / 40.84 | 3.68x | 3.84x | 2.90x | native |
| rclone/rclone | AMD EPYC 9V74 80-Core Processor | 3/3 | 132.35 / **133.96** / 171.48 | 17.70 / **18.31** / 22.95 | 7.47x | 8.18x | 5.54x | native |
| ollama/ollama | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 85.42 / **86.41** / 88.45 | 39.30 / **41.22** / 42.65 | 2.10x | 3.59x | 2.33x | native |
| cli/cli | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 57.80 / **69.00** / 88.45 | 5.31 / **6.73** / 8.80 | 10.25x (not assessed) | 11.78x (not assessed) | 5.66x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 213.17 / **260.73** / 305.41 | 40.95 / **48.89** / 60.25 | 5.21x (not assessed) | 10.36x (not assessed) | 4.29x (not assessed) | native |
| etcd-io/etcd | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 32.73 / **35.10** / 41.83 | 3.48 / **3.84** / 4.43 | 9.41x (not assessed) | 9.71x (not assessed) | 3.89x (not assessed) | native |
| authelia/authelia | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 135.32 / **146.62** / 190.55 | 42.32 / **43.36** / 56.50 | 3.37x (not assessed) | 6.08x (not assessed) | 2.30x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 53.23 / **69.88** / 78.25 | 38.63 / **51.34** / 58.81 | 1.36x | 1.37x | 1.28x | native |
| zeromicro/go-zero | AMD EPYC 9V74 80-Core Processor | 3/3 | 109.65 / **111.54** / 111.55 | 8.32 / **8.49** / 8.63 | 13.14x | 14.29x | 5.24x | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 62.17 / **80.42** / 91.60 | 6.83 / **8.72** / 9.87 | 9.22x (not assessed) | 10.06x (not assessed) | 3.53x (not assessed) | native |
| grafana/k6 | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 64.42 / **70.54** / 91.57 | 46.20 / **50.79** / 65.25 | 1.39x | 1.43x | 1.23x | native |
| kubernetes/minikube | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 125.98 / **129.82** / 134.22 | 13.29 / **13.58** / 15.03 | 9.28x | 10.12x | 7.26x | native |
| prometheus/prometheus | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 290.12 / **315.64** / 364.01 | 20.61 / **21.82** / 25.45 | 14.30x | 15.57x | 7.94x | native |
| vxcontrol/pentagi | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 103.23 / **120.97** / 121.12 | 36.67 / **38.87** / 39.01 | 3.10x | 6.43x | 3.14x | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 53.81 / **63.49** / 83.64 | 32.69 / **40.25** / 51.35 | 1.63x | 1.97x | 1.31x | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 24.79 / **31.47** / 36.91 | 15.08 / **19.67** / 23.20 | 1.60x | 1.71x | 1.16x | native |
| alibaba/open-code-review | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 57.80 / **82.59** / 85.47 | 5.14 / **7.67** / 7.81 | 10.94x | 12.08x | 5.09x | native |
| usememos/memos | - | 0/0 | - | - | - | - | - | same-work: run 2 golangci cold totalFindings=1 != parity 2 |
| restic/restic | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 68.77 / **71.23** / 91.87 | 6.72 / **6.72** / 8.46 | 10.60x | 11.39x | 4.83x | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 111.80 / **113.12** / 171.17 | 10.14 / **10.17** / 14.93 | 11.12x | 11.88x | 7.50x | native |
| derailed/k9s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 176.45 / **217.12** / 245.66 | 26.45 / **34.88** / 36.71 | 6.67x | 7.48x | 4.40x | native |
| gogs/gogs | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 77.76 / **94.00** / 101.70 | 8.96 / **10.67** / 11.27 | 8.81x | 9.29x | 1.75x | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 130.24 / **185.66** / 186.65 | 14.35 / **20.58** / 21.36 | 9.02x (not assessed) | 9.29x (not assessed) | 3.84x (not assessed) | native |
| docker/compose | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 48.36 / **65.63** / 70.56 | 6.62 / **9.35** / 9.44 | 7.31x | 8.24x | 3.95x | native |
| caddyserver/caddy | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 53.15 / **56.45** / 74.60 | 6.70 / **6.80** / 9.18 | 8.13x | 8.55x | 5.28x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 67.65 / **77.81** / 87.77 | 37.72 / **44.11** / 48.10 | 1.79x | 1.88x | 1.92x | native |
| beego/beego | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 62.20 / **68.45** / 87.84 | 33.69 / **34.30** / 43.55 | 2.00x | 3.95x | 4.11x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 46.02 / **53.05** / 71.33 | 6.65 / **6.93** / 9.65 | 7.39x (not assessed) | 8.46x (not assessed) | 2.63x (not assessed) | native |
| danielmiessler/Fabric | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 129.90 / **130.99** / 182.09 | 36.00 / **36.20** / 47.85 | 3.62x | 8.43x | 6.31x | native |
| schollz/croc | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 116.08 / **149.22** / 152.32 | 5.39 / **6.97** / 6.99 | 21.54x (not assessed) | 23.05x (not assessed) | 10.11x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 27.09 / **32.65** / 32.81 | 4.41 / **4.51** / 5.88 | 7.27x | 8.14x | 2.03x | native |
| go-gorm/gorm | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 39.21 / **39.45** / 52.06 | 29.26 / **30.39** / 37.00 | 1.35x | 2.06x | 1.53x | native |
| evanw/esbuild | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 18.93 / **22.79** / 23.82 | 2.66 / **3.34** / 3.36 | 7.09x | 7.46x | 1.92x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 32.18 / **35.20** / 46.71 | 3.89 / **4.66** / 5.59 | 8.27x | 8.52x | 2.73x | native |
| wagoodman/dive | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 37.42 / **38.50** / 44.54 | 4.08 / **4.69** / 5.34 | 8.34x | 9.35x | 3.75x | native |
| charmbracelet/bubbletea | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 9.73 / **10.44** / 11.29 | 1.61 / **1.80** / 2.57 | 5.80x | 6.66x | 2.77x | native |
| abiosoft/colima | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 14.62 / **14.67** / 16.88 | 1.98 / **2.39** / 2.53 | 7.06x | 7.87x | 3.23x | native |
| labstack/echo | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 16.94 / **16.95** / 20.43 | 2.27 / **2.47** / 2.76 | 7.40x | 7.99x | 3.14x | native |
| gin-gonic/gin | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 32.82 / **35.16** / 35.49 | 3.53 / **3.65** / 4.09 | 9.30x | 9.87x | 5.48x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 24.24 / **24.39** / 25.30 | 3.75 / **3.77** / 4.20 | 6.43x | 6.69x | 1.90x | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 10.03 / **15.61** / 15.90 | 7.23 / **11.29** / 11.52 | 1.38x | 1.53x | 0.96x (tie) | native |
| go-playground/validator | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 12.04 / **13.40** / 13.49 | 1.95 / **2.03** / 2.40 | 6.17x | 7.89x | 2.72x | native |
| glanceapp/glance | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 21.02 / **21.16** / 25.76 | 3.13 / **3.17** / 3.89 | 6.68x | 6.91x | 2.06x | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 10.66 / **13.66** / 13.97 | 1.88 / **2.68** / 3.05 | 5.10x | 6.67x | 2.26x | native |
| spf13/viper | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 18.23 / **18.92** / 23.95 | 2.52 / **3.00** / 3.35 | 7.15x | 7.81x | 3.57x | native |
| avelino/awesome-go | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 13.08 / **14.96** / 19.77 | 1.86 / **2.08** / 2.75 | 7.19x | 7.75x | 2.80x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 10.59 / **11.14** / 16.89 | 1.63 / **1.83** / 2.62 | 6.45x | 7.20x | 2.25x | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 8.19 / **9.63** / 12.79 | 1.50 / **1.79** / 2.23 | 5.46x | 6.02x | 2.22x | native |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 10.12 / **10.71** / 14.88 | 1.38 / **1.46** / 1.87 | 7.34x | 10.47x | 11.12x | native |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.03 / **2.17** / 2.23 | 0.96 / **1.00** / 1.00 | 2.17x | 2.38x | 2.72x | native |
| tailscale/tailscale | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.33 / **3.17** / 3.74 | 1.45 / **1.54** / 1.93 | 1.94x (not assessed) | 2.04x (not assessed) | 0.85x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 26.91 / **41.43** / 42.61 | 7.07 / **10.68** / 10.71 | 3.88x | 3.94x | 11.83x | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 39.20 / **42.48** / 43.60 | 8.98 / **10.17** / 10.65 | 4.18x (not assessed) | 4.92x (not assessed) | 2.72x (not assessed) | native |
| istio/istio | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 4.40 / **5.16** / 5.72 | 1.60 / **1.70** / 1.71 | 3.04x | 3.74x | 3.40x | native |
| k3s-io/k3s | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 4.90 / **6.14** / 6.91 | 1.76 / **1.95** / 2.01 | 3.15x | 4.21x | 3.87x | native |
| moby/moby | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 13.21 / **13.95** / 21.88 | 4.34 / **4.45** / 6.60 | 3.13x | 3.27x | 3.20x | native |
| aquasecurity/trivy | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 11.30 / **15.07** / 17.09 | 1.29 / **1.80** / 1.89 | 8.76x | 14.00x | 6.52x | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.78 / **3.31** / 3.53 | 1.58 / **1.78** / 1.98 | 1.78x (not assessed) | 2.03x (not assessed) | 0.74x (not assessed) | native |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| Wei-Shaw/sub2api | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 86.17 / **102.28** / 119.24 | 19.97 / **24.83** / 24.93 | 4.32x (not assessed) | 2.91x (not assessed) | 1.93x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 34.88 / **45.57** / 46.13 | 13.53 / **16.81** / 16.90 | 2.71x | 2.45x | 2.04x | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 24.53 / **24.99** / 37.29 | 11.50 / **12.00** / 16.80 | 2.13x | 2.07x | 1.75x | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 4.26 / **4.51** / 4.52 | 1.80 / **2.00** / 2.04 | 2.26x | 3.16x | 1.70x | native |
| hashicorp/terraform | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 4.53 / **4.93** / 6.84 | 1.45 / **1.60** / 2.04 | 3.12x (not assessed) | 4.70x (not assessed) | 3.85x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.66 / **2.37** / 2.62 | 1.05 / **1.35** / 1.38 | 1.72x (not assessed) | 2.28x (not assessed) | 0.71x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.38 / **1.40** / 1.42 | 1.04 / **1.04** / 1.13 | 1.33x | 1.68x | 1.17x (tie) | native |
| ethereum/go-ethereum | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.64 / **3.69** / 3.80 | 0.97 / **0.97** / 1.03 | 3.75x | 5.66x | 2.81x | native |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 8.97 / **10.63** / 11.20 | 2.42 / **3.12** / 4.05 | 3.41x | 3.49x | 2.75x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.38 / **2.72** / 3.04 | 0.80 / **0.83** / 0.86 | 3.28x | 4.23x | 4.97x | native |
| rclone/rclone | AMD EPYC 9V74 80-Core Processor | 3/3 | 7.70 / **7.75** / 9.86 | 1.58 / **1.64** / 2.04 | 4.83x | 6.88x | 4.40x | native |
| ollama/ollama | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 9.19 / **9.40** / 9.69 | 0.73 / **0.73** / 0.77 | 12.59x | 19.69x | 10.91x | native |
| cli/cli | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 4.03 / **4.14** / 5.35 | 0.73 / **0.81** / 0.96 | 5.52x (not assessed) | 8.29x (not assessed) | 4.16x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 5.95 / **7.60** / 9.02 | 1.97 / **2.46** / 2.85 | 3.09x (not assessed) | 4.18x (not assessed) | 3.25x (not assessed) | native |
| etcd-io/etcd | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.57 / **0.62** / 0.83 | 0.32 / **0.33** / 0.38 | 1.94x (not assessed) | 2.54x (not assessed) | 1.90x (not assessed) | native |
| authelia/authelia | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 10.13 / **11.22** / 14.49 | 3.92 / **4.68** / 5.75 | 2.52x (not assessed) | 2.57x (not assessed) | 1.42x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 3.56 / **4.61** / 5.17 | 1.93 / **2.54** / 2.84 | 1.82x | 1.94x | 2.01x | native |
| zeromicro/go-zero | AMD EPYC 9V74 80-Core Processor | 3/3 | 2.84 / **2.87** / 3.30 | 0.84 / **0.87** / 0.93 | 3.38x | 5.34x | 5.68x | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.31 / **1.89** / 1.96 | 0.58 / **0.70** / 0.82 | 2.39x (not assessed) | 3.25x (not assessed) | 2.38x (not assessed) | native |
| grafana/k6 | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.69 / **1.82** / 2.44 | 0.86 / **0.97** / 1.28 | 1.91x | 2.66x | 3.82x | native |
| kubernetes/minikube | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 6.94 / **7.82** / 8.25 | 0.80 / **0.87** / 0.87 | 8.99x | 14.54x | 8.56x | native |
| prometheus/prometheus | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 9.98 / **11.55** / 12.38 | 1.74 / **1.82** / 2.08 | 5.95x | 8.35x | 3.42x | native |
| vxcontrol/pentagi | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 5.86 / **7.60** / 7.63 | 0.68 / **0.73** / 0.74 | 10.27x | 16.82x | 9.69x | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.87 / **1.09** / 1.31 | 0.57 / **0.71** / 0.89 | 1.53x | 1.87x | 1.25x | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.52 / **1.62** / 1.88 | 0.66 / **0.83** / 0.98 | 1.95x | 2.12x | 2.05x | native |
| alibaba/open-code-review | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.87 / **2.62** / 2.87 | 1.00 / **1.37** / 1.39 | 1.91x | 2.50x | 2.10x | native |
| usememos/memos | - | 0/0 | - | - | - | - | - | same-work: run 2 golangci cold totalFindings=1 != parity 2 |
| restic/restic | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.71 / **2.99** / 3.75 | 0.84 / **0.96** / 1.16 | 3.23x | 4.20x | 2.33x | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 8.75 / **8.89** / 12.71 | 1.40 / **1.41** / 1.99 | 6.30x | 8.01x | 6.47x | native |
| derailed/k9s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 3.27 / **4.26** / 4.31 | 1.82 / **2.01** / 2.25 | 1.92x | 2.64x | 3.51x | native |
| gogs/gogs | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 5.26 / **5.71** / 6.12 | 1.99 / **2.16** / 2.49 | 2.64x | 2.65x | 1.94x | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.42 / **2.04** / 2.05 | 0.63 / **0.91** / 0.93 | 2.25x (not assessed) | 2.45x (not assessed) | 0.96x (not assessed) | native |
| docker/compose | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 5.10 / **7.03** / 7.84 | 1.63 / **2.31** / 2.33 | 3.13x | 2.03x | 2.20x | native |
| caddyserver/caddy | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 6.07 / **6.40** / 7.61 | 2.16 / **2.34** / 2.71 | 2.81x | 3.36x | 3.34x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 25.17 / **28.96** / 32.44 | 13.08 / **15.72** / 16.62 | 1.92x | 2.03x | 1.53x (not assessed) | native |
| beego/beego | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.62 / **0.80** / 0.95 | 0.34 / **0.41** / 0.53 | 1.82x | 2.34x | 1.34x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.09 / **1.49** / 1.68 | 0.36 / **0.41** / 0.57 | 3.03x (not assessed) | 3.34x (not assessed) | 1.42x (not assessed) | native |
| danielmiessler/Fabric | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.30 / **2.30** / 3.12 | 0.97 / **1.01** / 1.40 | 2.28x | 2.73x | 2.55x | native |
| schollz/croc | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.00 / **1.22** / 1.23 | 0.49 / **0.57** / 0.59 | 2.08x (not assessed) | 2.68x (not assessed) | 1.32x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.81 / **0.94** / 1.03 | 0.20 / **0.25** / 0.28 | 4.05x | 5.88x | 3.86x | native |
| go-gorm/gorm | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.46 / **1.49** / 2.20 | 0.55 / **0.56** / 0.84 | 2.62x | 2.55x | 1.54x | native |
| evanw/esbuild | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.69 / **0.83** / 1.01 | 0.25 / **0.27** / 0.28 | 3.07x | 3.54x | 1.77x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.86 / **1.05** / 1.28 | 0.30 / **0.31** / 0.39 | 3.28x | 3.48x | 1.48x | native |
| wagoodman/dive | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.20 / **1.35** / 1.41 | 0.33 / **0.36** / 0.44 | 3.33x | 5.44x | 4.30x | native |
| charmbracelet/bubbletea | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.28 / **1.42** / 1.45 | 0.22 / **0.25** / 0.25 | 5.80x | 5.33x | 2.00x | native |
| abiosoft/colima | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.80 / **0.86** / 1.00 | 0.25 / **0.25** / 0.29 | 3.44x | 3.65x | 2.27x | native |
| labstack/echo | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.55 / **2.61** / 3.11 | 0.54 / **0.63** / 0.64 | 4.83x | 4.92x | 2.05x | native |
| gin-gonic/gin | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 3.30 / **3.74** / 3.79 | 0.73 / **0.77** / 0.82 | 4.86x | 5.34x | 2.18x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.10 / **1.27** / 1.33 | 0.52 / **0.53** / 0.53 | 2.40x | 2.45x | 2.11x | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.71 / **3.67** / 3.95 | 0.43 / **0.67** / 0.68 | 5.81x | 7.02x | 2.58x | native |
| go-playground/validator | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.73 / **3.08** / 3.35 | 0.81 / **0.83** / 0.85 | 3.80x | 3.68x | 1.72x | native |
| glanceapp/glance | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.63 / **0.66** / 0.74 | 0.28 / **0.28** / 0.38 | 2.25x | 2.66x | 1.63x | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.66 / **2.15** / 2.19 | 0.39 / **0.51** / 0.60 | 4.22x | 4.20x | 1.48x | native |
| spf13/viper | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.49 / **2.59** / 2.94 | 0.32 / **0.35** / 0.43 | 7.40x | 6.88x | 2.49x | native |
| avelino/awesome-go | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.36 / **0.39** / 0.52 | 0.11 / **0.13** / 0.17 | 3.06x | 4.00x | 2.26x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.33 / **0.33** / 0.54 | 0.12 / **0.14** / 0.19 | 2.75x | 3.50x | 2.25x | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.33 / **0.40** / 0.48 | 0.09 / **0.12** / 0.15 | 3.33x | 3.79x | 2.24x | native |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.06 / **2.13** / 2.99 | 0.70 / **0.74** / 1.07 | 2.88x | 3.20x | 1.13x | native |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.96 / **0.99** / 1.03 | 0.46 / **0.47** / 0.52 | 2.09x | 2.33x | 1.01x (tie) | native |
| tailscale/tailscale | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.69 / **1.88** / 2.49 | 0.82 / **1.00** / 1.21 | 2.06x (not assessed) | 2.40x (not assessed) | 1.32x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 5.09 / **7.79** / 7.97 | 2.97 / **4.69** / 4.86 | 1.66x | 1.87x | 0.84x (vxc slower) | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 3.65 / **4.15** / 4.39 | 1.49 / **1.81** / 1.82 | 2.41x (not assessed) | 2.90x (not assessed) | 1.22x (not assessed) | native |
| istio/istio | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.04 / **2.21** / 2.36 | 0.96 / **0.98** / 1.09 | 2.17x | 2.53x | 1.10x | native |
| k3s-io/k3s | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.92 / **2.17** / 2.27 | 0.81 / **0.92** / 0.96 | 2.37x | 3.07x | 1.38x | native |
| moby/moby | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.58 / **1.60** / 2.71 | 1.21 / **1.23** / 1.90 | 1.32x | 1.44x | 0.76x (vxc slower) | native |
| aquasecurity/trivy | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.23 / **2.91** / 3.25 | 1.28 / **1.77** / 1.82 | 1.74x | 2.21x | 0.74x (vxc slower) | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.62 / **2.88** / 3.06 | 1.14 / **1.37** / 1.46 | 2.10x (not assessed) | 2.30x (not assessed) | 1.25x (not assessed) | native |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| Wei-Shaw/sub2api | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.91 / **2.41** / 2.45 | 0.77 / **0.99** / 1.01 | 2.43x (not assessed) | 2.94x (not assessed) | 1.18x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.97 / **2.59** / 2.59 | 0.74 / **0.96** / 0.97 | 2.67x | 2.89x | 1.08x | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.69 / **1.74** / 2.59 | 0.93 / **0.99** / 1.55 | 1.76x | 1.97x | 0.77x (vxc slower) | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.73 / **2.94** / 2.96 | 1.18 / **1.40** / 1.42 | 2.10x | 2.62x | 1.26x | native |
| hashicorp/terraform | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.68 / **2.13** / 2.42 | 1.00 / **1.15** / 1.43 | 1.69x (not assessed) | 2.18x (not assessed) | 0.60x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.57 / **2.30** / 2.30 | 1.00 / **1.34** / 1.34 | 1.72x (not assessed) | 2.22x (not assessed) | 0.67x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.30 / **1.30** / 1.36 | 0.94 / **0.95** / 0.99 | 1.37x | 1.79x | 1.35x | native |
| ethereum/go-ethereum | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.95 / **1.00** / 1.00 | 0.86 / **0.92** / 0.98 | 1.09x (tie) | 1.41x | 0.68x (vxc slower) | native |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.53 / **0.70** / 0.71 | 0.27 / **0.32** / 0.39 | 1.96x | 2.15x | 1.50x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.86 / **0.93** / 0.96 | 0.48 / **0.50** / 0.51 | 1.86x | 2.01x | 1.34x | native |
| rclone/rclone | AMD EPYC 9V74 80-Core Processor | 3/3 | 1.67 / **1.74** / 2.14 | 1.21 / **1.26** / 1.56 | 1.38x | 1.51x | 0.70x (vxc slower) | native |
| ollama/ollama | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.65 / **0.67** / 0.70 | 0.50 / **0.51** / 0.54 | 1.30x | 1.49x | 0.80x (vxc slower) | native |
| cli/cli | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.21 / **1.38** / 1.80 | 0.48 / **0.57** / 0.72 | 2.50x (not assessed) | 2.74x (not assessed) | 1.50x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.51 / **1.93** / 2.19 | 0.66 / **0.82** / 0.88 | 2.35x (not assessed) | 3.06x (not assessed) | 1.40x (not assessed) | native |
| etcd-io/etcd | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.41 / **0.42** / 0.54 | 0.15 / **0.16** / 0.17 | 2.73x (not assessed) | 3.19x (not assessed) | 1.80x (not assessed) | native |
| authelia/authelia | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.07 / **1.26** / 1.64 | 0.43 / **0.57** / 0.75 | 2.21x (not assessed) | 2.14x (not assessed) | 1.15x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.83 / **1.09** / 1.20 | 0.50 / **0.62** / 0.73 | 1.66x | 1.80x | 1.19x | native |
| zeromicro/go-zero | AMD EPYC 9V74 80-Core Processor | 3/3 | 0.90 / **0.93** / 0.96 | 0.35 / **0.37** / 0.46 | 2.51x | 3.16x | 1.35x | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.73 / **0.94** / 1.10 | 0.29 / **0.34** / 0.43 | 2.56x (not assessed) | 3.16x (not assessed) | 1.33x (not assessed) | native |
| grafana/k6 | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.72 / **0.75** / 1.03 | 0.56 / **0.60** / 0.84 | 1.23x | 1.33x | 1.14x | native |
| kubernetes/minikube | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.10 / **1.16** / 1.18 | 0.45 / **0.45** / 0.52 | 2.58x | 3.03x | 1.35x | native |
| prometheus/prometheus | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.56 / **1.82** / 2.03 | 0.53 / **0.63** / 0.68 | 2.94x | 3.13x | 1.13x | native |
| vxcontrol/pentagi | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.88 / **1.06** / 1.07 | 0.40 / **0.50** / 0.50 | 2.14x | 2.69x | 1.10x | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.70 / **0.88** / 1.06 | 0.39 / **0.49** / 0.60 | 1.79x | 2.14x | 1.36x | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.46 / **0.58** / 0.67 | 0.24 / **0.30** / 0.38 | 1.92x | 2.13x | 1.71x | native |
| alibaba/open-code-review | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.58 / **0.83** / 0.87 | 0.22 / **0.31** / 0.32 | 2.68x | 3.16x | 1.42x | native |
| usememos/memos | - | 0/0 | - | - | - | - | - | same-work: run 2 golangci cold totalFindings=1 != parity 2 |
| restic/restic | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.66 / **0.73** / 0.88 | 0.26 / **0.38** / 0.39 | 2.32x | 2.70x | 1.43x | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.96 / **0.98** / 1.52 | 0.31 / **0.32** / 0.51 | 3.06x | 3.27x | 1.33x | native |
| derailed/k9s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.70 / **2.07** / 2.11 | 0.61 / **0.63** / 0.81 | 2.79x | 3.42x | 1.49x | native |
| gogs/gogs | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.84 / **1.02** / 1.02 | 0.29 / **0.29** / 0.35 | 2.91x | 3.76x | 1.39x | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.15 / **1.65** / 1.65 | 0.37 / **0.53** / 0.54 | 3.11x (not assessed) | 2.84x (not assessed) | 0.81x (not assessed) | native |
| docker/compose | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.80 / **1.16** / 1.25 | 0.23 / **0.36** / 0.38 | 3.29x | 2.63x | 1.69x | native |
| caddyserver/caddy | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.54 / **0.56** / 0.73 | 0.20 / **0.20** / 0.26 | 2.80x | 3.47x | 1.42x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.09 / **1.23** / 1.35 | 0.57 / **0.64** / 0.74 | 1.91x | 1.57x | 0.67x (vxc slower) | native |
| beego/beego | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.45 / **0.57** / 0.80 | 0.21 / **0.26** / 0.33 | 2.19x | 2.56x | 1.69x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.71 / **0.85** / 1.13 | 0.19 / **0.22** / 0.28 | 3.86x (not assessed) | 4.00x (not assessed) | 1.88x (not assessed) | native |
| danielmiessler/Fabric | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.64 / **0.66** / 0.88 | 0.26 / **0.26** / 0.37 | 2.46x | 3.15x | 1.41x | native |
| schollz/croc | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.64 / **0.79** / 0.81 | 0.23 / **0.28** / 0.29 | 2.79x (not assessed) | 3.33x (not assessed) | 1.46x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.40 / **0.45** / 0.55 | 0.12 / **0.15** / 0.17 | 3.33x | 4.10x | 2.43x | native |
| go-gorm/gorm | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.46 / **0.48** / 0.71 | 0.10 / **0.11** / 0.17 | 4.18x | 4.39x | 3.24x | native |
| evanw/esbuild | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.38 / **0.46** / 0.46 | 0.11 / **0.12** / 0.13 | 3.54x | 4.72x | 2.07x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.60 / **0.74** / 0.92 | 0.14 / **0.16** / 0.21 | 4.38x | 4.52x | 2.03x | native |
| wagoodman/dive | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.54 / **0.54** / 0.58 | 0.18 / **0.19** / 0.19 | 3.00x | 3.60x | 1.65x | native |
| charmbracelet/bubbletea | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.24 / **0.26** / 0.29 | 0.07 / **0.07** / 0.07 | 3.71x | 3.67x | 2.55x | native |
| abiosoft/colima | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.49 / **0.57** / 0.60 | 0.07 / **0.08** / 0.10 | 7.00x | 7.40x | 3.34x | native |
| labstack/echo | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.27 / **0.29** / 0.34 | 0.08 / **0.09** / 0.10 | 3.40x | 4.06x | 2.41x | native |
| gin-gonic/gin | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.34 / **0.37** / 0.37 | 0.20 / **0.20** / 0.23 | 1.85x | 2.11x | 1.08x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.45 / **0.45** / 0.50 | 0.10 / **0.11** / 0.12 | 4.09x | 4.86x | 2.57x | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.24 / **0.37** / 0.37 | 0.09 / **0.16** / 0.16 | 2.31x | 2.57x | 2.57x | native |
| go-playground/validator | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.25 / **0.26** / 0.27 | 0.08 / **0.08** / 0.09 | 3.12x | 3.47x | 1.94x | native |
| glanceapp/glance | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.28 / **0.29** / 0.32 | 0.07 / **0.07** / 0.08 | 4.00x | 5.00x | 2.69x | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.56 / **0.68** / 0.69 | 0.07 / **0.10** / 0.10 | 6.90x | 7.16x | 3.06x | native |
| spf13/viper | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.58 / **0.63** / 0.73 | 0.09 / **0.09** / 0.11 | 6.64x | 6.53x | 3.30x | native |
| avelino/awesome-go | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.22 / **0.25** / 0.34 | 0.06 / **0.06** / 0.09 | 3.78x | 4.00x | 2.78x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.21 / **0.21** / 0.34 | 0.04 / **0.04** / 0.07 | 5.25x | 6.12x | 3.33x | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.19 / **0.23** / 0.28 | 0.04 / **0.05** / 0.06 | 4.67x | 4.67x | 2.78x | native |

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
| photoprism/photoprism | acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | acceptance reported typecheck diagnostics on golangci (2) |
| goharbor/harbor | acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | acceptance reported typecheck diagnostics on golangci (1) |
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

## Not comparable repositories (3)

| Repository | Kind | Reason |
| --- | --- | --- |
| Tencent/WeKnora | same-work | golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings differ across runs; edit normalized diagnostics differ between tools; golangci noop findings differ across runs; noop normalized diagnostics differ between tools |
| v2fly/v2ray-core | same-work | cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diagnostics differ between tools |
| usememos/memos | same-work | run 2 golangci cold totalFindings=1 != parity 2 |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

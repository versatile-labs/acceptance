# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-f8b51309` (vxc `f8b513090e29`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/49549551451
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/49431022517
- **Runner label:** `ubuntu-26.04` | **Total jobs collected:** 162 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 45 | 15983 / 15987 |
| AMD EPYC 9V45 96-Core Processor | 4 | 37 | 15983 / 15983 |
| AMD EPYC 7763 64-Core Processor | 4 | 36 | 15983 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 20 | 15700 / 15700 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 15 | 15982 / 15982 |
| Intel(R) Xeon(R) 6973P-C | 4 | 7 | 15982 / 15982 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 4 | 2 | 15982 / 15982 |

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | golangci | cold | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3 | 1.007x (1.000..1.008) | 1.007x (1.000..1.009) | 0.981x (0.976..1.052) |
| gohugoio/hugo | golangci | edit | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3 | 1.020x (1.020..1.053) | 1.019x (1.002..1.068) | 0.938x (0.911..1.012) |
| gohugoio/hugo | golangci | noop | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3 | 0.953x (0.925..1.097) | 0.979x (0.918..1.088) | 1.012x (0.976..1.014) |
| gohugoio/hugo | vxc | cold | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.017x (0.847..1.019) | 1.028x (0.822..1.032) | 1.039x (0.921..1.110) |
| gohugoio/hugo | vxc | edit | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 0.991x (0.979..1.000) | 1.017x (0.976..1.017) | 1.072x (0.955..1.076) |
| gohugoio/hugo | vxc | noop | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.033x (0.800..1.069) | 1.000x (0.787..1.044) | 1.024x (0.979..1.074) |
| spf13/cobra | golangci | cold | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 0.970x (0.970..1.014) | 1.002x (0.998..1.011) | 1.069x (0.939..1.107) |
| spf13/cobra | golangci | edit | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 1.018x (0.990..1.038) | 0.979x (0.979..1.033) | 0.989x (0.956..1.042) |
| spf13/cobra | golangci | noop | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 1.054x (0.976..1.054) | 0.981x (0.981..1.032) | 0.978x (0.978..0.985) |
| spf13/cobra | vxc | cold | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.009x (0.991..1.013) | 0.930x (0.930..1.007) | 0.989x (0.972..1.028) |
| spf13/cobra | vxc | edit | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.093x (1.000..1.372) | 0.926x (0.926..1.000) | 0.983x (0.943..1.029) |
| spf13/cobra | vxc | noop | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.000x (1.000..2.111) | 0.938x (0.882..1.182) | 0.990x (0.955..0.998) |

- 4 vCPU · ubuntu-26.04 · native · cold/cpu · ±21.7% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · cold/mem · ±11.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · cold/wall · ±18.1% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/cpu · ±8.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/mem · ±9.8% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/wall · ±37.2% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/cpu · ±27.1% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/mem · ±7.4% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/wall · ±111.1% (6/6 pairs)

## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **50 / 50** (not comparable: 0 — excluded before the waves: 0, tool failed: 0, same-work: 0, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 0, missing: 0). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **7.21x** | 6.71x | 1.33x / 42.58x | 39 | 0 | 0 | 11 |
| cold | cpu | **8.48x** | 7.67x | 1.38x / 46.89x | 39 | 0 | 0 | 11 |
| cold | mem | **3.73x** | 3.72x | 1.03x / 14.12x | 37 | 2 | 0 | 11 |
| edit | wall | **3.07x** | 3.17x | 1.50x / 10.37x | 39 | 0 | 0 | 11 |
| edit | cpu | **3.41x** | 3.73x | 1.91x / 16.97x | 39 | 0 | 0 | 11 |
| edit | mem | **2.17x** | 2.40x | 0.70x / 12.95x | 38 | 0 | 0 | 12 |
| noop | wall | **2.51x** | 2.60x | 1.09x / 7.71x | 23 | 14 | 0 | 13 |
| noop | cpu | **2.88x** | 2.91x | 1.25x / 7.00x | 38 | 1 | 0 | 11 |
| noop | mem | **1.41x** | 1.48x | 0.67x / 3.30x | 31 | 2 | 5 | 12 |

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
| traefik/traefik | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 712.48 / **855.18** / 878.39 | 24.57 / **37.17** / 37.25 | 23.63x | 22.71x | 8.15x | native |
| gohugoio/hugo | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 752.47 / **817.16** / 864.69 | 17.10 / **19.19** / 23.07 | 42.58x | 46.89x | 14.12x | native |
| tailscale/tailscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 464.69 / **570.65** / 605.30 | 18.26 / **20.86** / 21.80 | 27.36x (not assessed) | 32.19x (not assessed) | 10.79x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 618.17 / **655.82** / 867.07 | 32.15 / **33.17** / 46.25 | 19.23x | 20.35x | 7.65x | native |
| istio/istio | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 404.02 / **618.15** / 621.87 | 19.20 / **24.56** / 26.40 | 23.56x | 27.51x | 12.15x | native |
| k3s-io/k3s | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 290.97 / **350.45** / 351.87 | 41.79 / **48.77** / 49.41 | 7.09x | 10.17x | 10.89x | native |
| moby/moby | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 156.35 / **165.77** / 215.54 | 18.72 / **20.96** / 26.31 | 8.19x | 8.40x | 5.55x | native |
| aquasecurity/trivy | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 286.51 / **334.74** / 355.24 | 43.31 / **50.87** / 54.34 | 6.58x | 7.41x | 6.21x | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 226.38 / **291.25** / 316.49 | 26.05 / **32.94** / 34.44 | 8.84x (not assessed) | 9.45x (not assessed) | 4.57x (not assessed) | native |
| Wei-Shaw/sub2api | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 229.64 / **233.06** / 324.46 | 31.94 / **32.18** / 43.30 | 7.24x (not assessed) | 7.03x (not assessed) | 2.64x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 164.37 / **185.37** / 238.31 | 19.06 / **19.86** / 25.37 | 9.33x | 10.28x | 3.38x | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 263.82 / **298.76** / 346.94 | 22.85 / **26.05** / 29.56 | 11.55x | 12.66x | 5.55x | native |
| opentofu/opentofu | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 176.40 / **221.32** / 233.35 | 14.87 / **18.98** / 19.31 | 11.86x (not assessed) | 13.31x (not assessed) | 6.34x (not assessed) | native |
| ethereum/go-ethereum | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 121.93 / **145.68** / 171.29 | 43.90 / **51.11** / 59.57 | 2.85x | 3.50x | 3.93x | native |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 138.37 / **163.25** / 166.72 | 36.47 / **44.81** / 46.36 | 3.64x | 3.77x | 2.89x | native |
| cli/cli | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 54.08 / **68.70** / 88.16 | 4.95 / **6.72** / 8.09 | 10.90x (not assessed) | 11.58x (not assessed) | 5.57x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 252.11 / **321.94** / 334.41 | 50.98 / **60.89** / 64.97 | 5.15x (not assessed) | 10.12x (not assessed) | 4.21x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 32.82 / **38.43** / 39.55 | 3.38 / **4.12** / 4.66 | 9.33x (not assessed) | 9.93x (not assessed) | 3.68x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 41.37 / **46.45** / 56.51 | 30.28 / **33.80** / 41.35 | 1.37x | 1.38x | 1.23x | native |
| grafana/k6 | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 92.08 / **92.93** / 94.14 | 66.11 / **67.73** / 68.49 | 1.37x | 1.42x | 1.18x | native |
| kubernetes/minikube | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 126.34 / **128.68** / 145.87 | 13.81 / **13.86** / 14.36 | 9.32x | 10.15x | 7.31x | native |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 274.23 / **322.28** / 389.52 | 19.35 / **21.61** / 27.34 | 14.25x | 15.79x | 8.60x | native |
| vxcontrol/pentagi | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 123.16 / **125.64** / 151.19 | 40.09 / **41.01** / 49.56 | 3.05x | 6.28x | 3.15x | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 63.45 / **75.56** / 83.07 | 39.79 / **46.66** / 52.68 | 1.59x | 1.96x | 1.32x | native |
| v2ray/v2ray-core | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 24.97 / **28.22** / 28.38 | 15.11 / **17.48** / 17.70 | 1.61x | 1.70x | 1.10x (tie) | native |
| alibaba/open-code-review | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 57.18 / **81.57** / 82.91 | 5.60 / **7.35** / 7.64 | 10.85x | 12.06x | 4.78x | native |
| usememos/memos | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 112.05 / **119.07** / 121.63 | 9.63 / **9.85** / 10.70 | 11.64x (not assessed) | 12.72x (not assessed) | 4.30x (not assessed) | native |
| restic/restic | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 58.09 / **59.09** / 74.01 | 5.71 / **5.95** / 7.54 | 9.82x | 11.12x | 5.26x | native |
| derailed/k9s | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 150.49 / **155.96** / 185.09 | 24.69 / **24.88** / 28.40 | 6.32x | 7.37x | 4.33x | native |
| gogs/gogs | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 68.32 / **68.75** / 75.02 | 8.40 / **8.51** / 8.52 | 8.18x | 8.75x | 2.03x | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 124.02 / **142.21** / 184.80 | 14.03 / **16.16** / 20.51 | 8.84x (not assessed) | 9.22x (not assessed) | 3.78x (not assessed) | native |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 58.80 / **64.29** / 83.71 | 7.44 / **8.13** / 10.54 | 7.91x | 8.66x | 6.20x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 57.50 / **66.49** / 85.26 | 31.95 / **36.75** / 47.20 | 1.81x | 1.87x | 1.81x | native |
| beego/beego | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 60.27 / **69.40** / 83.83 | 31.59 / **37.40** / 44.13 | 1.90x | 3.91x | 4.09x | native |
| github/github-mcp-server | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 44.82 / **48.63** / 53.90 | 5.35 / **6.63** / 7.28 | 7.40x (not assessed) | 8.65x (not assessed) | 3.12x (not assessed) | native |
| schollz/croc | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 118.15 / **135.39** / 145.52 | 5.39 / **6.34** / 7.25 | 21.35x (not assessed) | 23.04x (not assessed) | 10.50x (not assessed) | native |
| go-gorm/gorm | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 38.73 / **38.76** / 53.55 | 29.24 / **29.69** / 38.37 | 1.33x | 2.04x | 1.49x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 30.41 / **31.05** / 46.09 | 3.81 / **3.84** / 5.84 | 7.98x | 8.55x | 2.63x | native |
| charmbracelet/bubbletea | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 8.05 / **10.20** / 11.48 | 1.35 / **1.66** / 1.85 | 6.14x | 6.69x | 2.59x | native |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 14.27 / **16.67** / 22.21 | 1.99 / **2.39** / 3.07 | 7.17x | 7.78x | 3.05x | native |
| labstack/echo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 20.59 / **20.69** / 27.00 | 2.99 / **3.00** / 4.21 | 6.86x | 7.60x | 2.52x | native |
| gin-gonic/gin | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 32.14 / **34.62** / 44.50 | 3.46 / **3.59** / 4.62 | 9.63x | 9.72x | 5.65x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 18.66 / **25.35** / 26.38 | 2.81 / **3.82** / 4.25 | 6.64x | 6.79x | 2.22x | native |
| junegunn/fzf | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 9.52 / **10.74** / 12.48 | 6.63 / **7.76** / 9.13 | 1.38x | 1.58x | 1.03x (tie) | native |
| go-playground/validator | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 13.40 / **16.48** / 17.55 | 1.91 / **2.54** / 2.69 | 6.91x | 7.98x | 2.54x | native |
| glanceapp/glance | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 23.84 / **30.64** / 32.35 | 3.58 / **4.40** / 4.56 | 6.96x | 7.08x | 2.17x | native |
| spf13/cobra | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 10.05 / **10.69** / 11.20 | 1.81 / **2.08** / 2.20 | 5.38x | 6.75x | 2.30x | native |
| spf13/viper | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 16.07 / **22.85** / 23.89 | 2.50 / **3.14** / 3.39 | 7.05x | 7.59x | 3.28x | native |
| avelino/awesome-go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 13.25 / **21.25** / 21.36 | 1.83 / **3.00** / 3.48 | 7.08x | 7.67x | 3.02x | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 7.78 / **9.86** / 12.53 | 1.36 / **1.74** / 2.53 | 5.67x | 6.17x | 2.05x | native |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 10.22 / **15.00** / 15.92 | 1.33 / **2.01** / 2.03 | 7.68x | 10.55x | 11.13x | native |
| gohugoio/hugo | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.05 / **2.51** / 2.79 | 0.96 / **1.14** / 1.21 | 2.20x | 2.34x | 2.59x | native |
| tailscale/tailscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 3.05 / **3.42** / 3.73 | 1.86 / **1.86** / 2.14 | 1.74x (not assessed) | 2.08x (not assessed) | 0.92x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 30.09 / **31.73** / 45.11 | 7.83 / **8.30** / 10.90 | 4.05x | 3.92x | 12.95x | native |
| istio/istio | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 4.16 / **6.61** / 7.09 | 1.84 / **2.36** / 2.45 | 2.70x | 3.50x | 3.37x | native |
| k3s-io/k3s | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 4.61 / **5.67** / 7.82 | 1.75 / **1.96** / 2.05 | 2.89x | 4.02x | 3.95x | native |
| moby/moby | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 15.33 / **16.78** / 20.64 | 4.57 / **5.23** / 6.50 | 3.21x | 3.37x | 3.35x | native |
| aquasecurity/trivy | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 16.37 / **17.55** / 20.59 | 1.85 / **1.87** / 2.19 | 9.38x | 13.58x | 6.36x | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.45 / **3.08** / 3.49 | 1.50 / **1.64** / 1.91 | 1.83x (not assessed) | 2.04x (not assessed) | 0.70x (not assessed) | native |
| Wei-Shaw/sub2api | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 80.53 / **83.88** / 100.58 | 17.85 / **18.33** / 23.12 | 4.39x (not assessed) | 3.06x (not assessed) | 2.05x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 33.27 / **35.70** / 48.92 | 12.98 / **14.16** / 17.33 | 2.56x | 2.30x | 1.87x | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 3.57 / **4.04** / 4.70 | 1.56 / **1.72** / 2.16 | 2.29x | 3.19x | 1.85x | native |
| opentofu/opentofu | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.06 / **2.13** / 2.37 | 1.07 / **1.25** / 1.38 | 1.72x (not assessed) | 2.31x (not assessed) | 0.70x (not assessed) | native |
| ethereum/go-ethereum | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.69 / **5.01** / 5.16 | 0.93 / **1.19** / 1.25 | 4.13x | 5.99x | 3.11x | native |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 2.56 / **3.13** / 3.15 | 0.82 / **0.98** / 0.99 | 3.18x | 4.21x | 4.89x | native |
| cli/cli | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.46 / **4.21** / 5.31 | 0.56 / **0.78** / 0.93 | 5.71x (not assessed) | 8.49x (not assessed) | 4.38x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 7.58 / **8.92** / 9.96 | 2.26 / **2.97** / 3.22 | 3.09x (not assessed) | 4.18x (not assessed) | 3.34x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.67 / **0.69** / 0.69 | 0.35 / **0.36** / 0.36 | 1.92x (not assessed) | 2.56x (not assessed) | 1.89x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 2.95 / **3.14** / 4.18 | 1.57 / **1.64** / 2.03 | 1.91x | 1.94x | 1.84x | native |
| grafana/k6 | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.49 / **2.53** / 2.76 | 1.25 / **1.25** / 1.30 | 2.02x | 2.67x | 3.81x | native |
| kubernetes/minikube | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 7.32 / **7.73** / 8.66 | 0.77 / **0.82** / 0.88 | 9.84x | 15.26x | 9.54x | native |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 9.73 / **11.75** / 13.98 | 1.59 / **1.82** / 2.18 | 6.41x | 8.79x | 3.31x | native |
| vxcontrol/pentagi | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 7.66 / **7.78** / 9.60 | 0.70 / **0.75** / 0.94 | 10.37x | 16.97x | 9.86x | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.05 / **1.25** / 1.31 | 0.70 / **0.77** / 0.88 | 1.50x | 1.91x | 1.18x (not assessed) | native |
| v2ray/v2ray-core | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.24 / **1.47** / 1.50 | 0.69 / **0.76** / 0.78 | 1.88x | 2.08x | 2.14x | native |
| alibaba/open-code-review | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.84 / **2.69** / 2.73 | 0.98 / **1.33** / 1.57 | 1.88x | 2.45x | 2.16x | native |
| usememos/memos | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 7.13 / **7.86** / 7.97 | 2.26 / **2.51** / 2.66 | 3.13x (not assessed) | 3.08x (not assessed) | 2.02x (not assessed) | native |
| restic/restic | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.40 / **2.43** / 3.28 | 0.77 / **0.97** / 0.99 | 3.12x | 3.97x | 2.45x | native |
| derailed/k9s | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.88 / **3.01** / 3.54 | 1.38 / **1.38** / 1.67 | 2.12x | 3.10x | 3.41x | native |
| gogs/gogs | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 4.15 / **4.81** / 5.10 | 1.82 / **1.83** / 1.90 | 2.63x | 2.62x | 1.85x | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.39 / **1.52** / 2.06 | 0.61 / **0.71** / 0.92 | 2.24x (not assessed) | 2.49x (not assessed) | 0.93x (not assessed) | native |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 5.95 / **6.59** / 9.67 | 2.15 / **2.51** / 2.99 | 2.77x | 3.44x | 3.11x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 21.07 / **24.67** / 31.34 | 12.06 / **12.93** / 16.51 | 1.90x | 2.02x | 1.49x | native |
| beego/beego | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.63 / **0.77** / 0.93 | 0.37 / **0.45** / 0.57 | 1.70x | 2.27x | 1.41x | native |
| github/github-mcp-server | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.19 / **1.22** / 1.28 | 0.34 / **0.37** / 0.44 | 3.30x (not assessed) | 3.30x (not assessed) | 1.40x (not assessed) | native |
| schollz/croc | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.99 / **1.04** / 1.19 | 0.46 / **0.57** / 0.61 | 2.09x (not assessed) | 2.64x (not assessed) | 1.40x (not assessed) | native |
| go-gorm/gorm | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.46 / **1.48** / 2.51 | 0.56 / **0.56** / 0.83 | 2.64x | 2.61x | 1.53x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.83 / **0.86** / 1.28 | 0.26 / **0.30** / 0.38 | 3.19x | 3.50x | 1.42x | native |
| charmbracelet/bubbletea | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.21 / **1.35** / 1.61 | 0.20 / **0.23** / 0.25 | 6.05x | 5.44x | 2.08x | native |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.82 / **0.96** / 1.25 | 0.24 / **0.28** / 0.38 | 3.42x | 3.56x | 2.24x | native |
| labstack/echo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 3.15 / **3.27** / 4.10 | 0.69 / **0.71** / 0.89 | 4.61x | 4.64x | 1.81x | native |
| gin-gonic/gin | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 3.48 / **3.67** / 4.65 | 0.66 / **0.76** / 0.98 | 4.83x | 5.72x | 2.41x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.89 / **1.14** / 1.17 | 0.36 / **0.51** / 0.63 | 2.24x | 2.62x | 2.19x | native |
| junegunn/fzf | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.25 / **2.46** / 2.97 | 0.41 / **0.46** / 0.57 | 5.35x | 6.77x | 2.75x | native |
| go-playground/validator | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.02 / **3.59** / 4.23 | 0.84 / **1.02** / 1.04 | 3.60x | 3.75x | 1.86x | native |
| glanceapp/glance | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.75 / **0.90** / 1.19 | 0.33 / **0.43** / 0.44 | 2.27x | 2.65x | 1.70x | native |
| spf13/cobra | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.56 / **1.64** / 1.83 | 0.39 / **0.42** / 0.47 | 4.00x | 4.17x | 1.49x | native |
| spf13/viper | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.21 / **2.94** / 3.31 | 0.34 / **0.42** / 0.45 | 6.53x | 6.83x | 2.64x | native |
| avelino/awesome-go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.35 / **0.55** / 0.55 | 0.12 / **0.18** / 0.18 | 3.06x | 3.89x | 2.50x | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.32 / **0.49** / 0.52 | 0.09 / **0.12** / 0.18 | 3.56x | 3.53x | 2.20x | native |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.03 / **3.10** / 3.37 | 0.69 / **1.12** / 1.15 | 2.93x | 3.06x | 1.17x | native |
| gohugoio/hugo | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.98 / **1.07** / 1.28 | 0.47 / **0.51** / 0.66 | 2.09x (tie) | 2.32x | 1.05x (tie) | native |
| tailscale/tailscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.04 / **2.39** / 2.69 | 1.18 / **1.20** / 1.42 | 1.89x (not assessed) | 2.21x (not assessed) | 1.35x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 5.43 / **6.08** / 8.00 | 3.36 / **3.84** / 4.46 | 1.62x (tie) | 1.84x | 0.86x (vxc slower) | native |
| istio/istio | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 2.08 / **3.14** / 3.18 | 1.15 / **1.58** / 1.63 | 1.95x (tie) | 2.36x | 1.12x | native |
| k3s-io/k3s | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.81 / **2.15** / 2.22 | 0.82 / **0.92** / 0.96 | 2.24x | 2.84x | 1.35x | native |
| moby/moby | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.78 / **1.89** / 2.42 | 1.25 / **1.51** / 2.01 | 1.25x (tie) | 1.38x | 0.78x (vxc slower) | native |
| aquasecurity/trivy | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.96 / **3.15** / 3.67 | 1.80 / **1.85** / 2.12 | 1.73x (tie) | 2.16x | 0.70x (vxc slower) | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.17 / **2.70** / 3.01 | 1.04 / **1.15** / 1.42 | 2.12x (not assessed) | 2.35x (not assessed) | 1.18x (not assessed) | native |
| Wei-Shaw/sub2api | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.61 / **1.66** / 2.32 | 0.59 / **0.62** / 0.95 | 2.60x (not assessed) | 3.14x (not assessed) | 1.22x (not assessed) | native |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.70 / **1.98** / 2.66 | 0.66 / **0.77** / 0.99 | 2.58x | 2.87x | 1.05x (tie) | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.35 / **2.63** / 3.07 | 1.00 / **1.14** / 1.52 | 2.31x (not assessed) | 2.74x | 1.26x | native |
| opentofu/opentofu | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.80 / **2.12** / 2.29 | 1.07 / **1.23** / 1.39 | 1.68x (not assessed) | 2.26x (not assessed) | 0.67x (not assessed) | native |
| ethereum/go-ethereum | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.97 / **1.23** / 1.37 | 0.89 / **1.15** / 1.18 | 1.09x (tie) | 1.38x | 0.67x (vxc slower) | native |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.91 / **1.25** / 1.27 | 0.47 / **0.62** / 0.63 | 1.98x (tie) | 1.81x | 1.43x | native |
| cli/cli | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.08 / **1.49** / 1.79 | 0.40 / **0.59** / 0.73 | 2.53x (not assessed) | 2.77x (not assessed) | 1.47x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.71 / **2.30** / 2.34 | 0.74 / **1.03** / 1.07 | 2.23x (not assessed) | 2.89x (not assessed) | 1.43x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.42 / **0.43** / 0.45 | 0.17 / **0.18** / 0.18 | 2.50x (not assessed) | 2.95x (not assessed) | 1.89x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.63 / **0.75** / 0.86 | 0.37 / **0.40** / 0.52 | 1.65x (tie) | 1.80x | 1.20x | native |
| grafana/k6 | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.04 / **1.21** / 1.25 | 0.85 / **0.87** / 0.88 | 1.42x (tie) | 1.25x (tie) | 1.13x | native |
| kubernetes/minikube | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.06 / **1.19** / 1.30 | 0.44 / **0.49** / 0.51 | 2.43x | 2.85x | 1.40x | native |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.55 / **1.84** / 2.23 | 0.53 / **0.64** / 0.79 | 2.88x | 3.07x | 1.19x | native |
| vxcontrol/pentagi | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.03 / **1.06** / 1.36 | 0.46 / **0.53** / 0.63 | 2.16x (not assessed) | 2.67x | 1.12x (not assessed) | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.85 / **1.04** / 1.06 | 0.49 / **0.54** / 0.62 | 1.73x (tie) | 2.13x | 1.36x | native |
| v2ray/v2ray-core | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.46 / **0.55** / 0.56 | 0.31 / **0.31** / 0.32 | 1.77x (tie) | 2.03x | 1.72x | native |
| alibaba/open-code-review | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.59 / **0.83** / 0.84 | 0.21 / **0.31** / 0.31 | 2.71x | 3.20x | 1.44x | native |
| usememos/memos | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.95 / **0.98** / 1.01 | 0.26 / **0.30** / 0.31 | 3.27x (not assessed) | 3.77x (not assessed) | 1.43x (not assessed) | native |
| restic/restic | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.57 / **0.58** / 0.75 | 0.25 / **0.25** / 0.32 | 2.32x | 2.74x | 1.43x | native |
| derailed/k9s | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.50 / **1.68** / 1.83 | 0.46 / **0.46** / 0.59 | 3.26x | 3.94x | 1.39x | native |
| gogs/gogs | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.70 / **0.80** / 0.96 | 0.24 / **0.25** / 0.28 | 3.33x | 3.81x | 1.40x | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.13 / **1.24** / 1.67 | 0.33 / **0.38** / 0.54 | 3.26x (not assessed) | 3.07x (not assessed) | 0.80x (not assessed) | native |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.57 / **0.68** / 0.86 | 0.22 / **0.25** / 0.32 | 2.69x | 3.43x | 1.43x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.91 / **1.19** / 1.34 | 0.48 / **0.57** / 0.74 | 1.90x (tie) | 1.55x | 0.67x (vxc slower) | native |
| beego/beego | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.46 / **0.56** / 0.68 | 0.24 / **0.28** / 0.43 | 1.92x (tie) | 2.48x | 1.63x | native |
| github/github-mcp-server | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.68 / **0.86** / 0.86 | 0.16 / **0.19** / 0.22 | 4.25x (not assessed) | 4.00x (not assessed) | 1.98x (not assessed) | native |
| schollz/croc | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.66 / **0.69** / 0.78 | 0.22 / **0.26** / 0.28 | 2.79x (not assessed) | 3.38x (not assessed) | 1.46x (not assessed) | native |
| go-gorm/gorm | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.46 / **0.46** / 0.88 | 0.11 / **0.11** / 0.18 | 4.18x | 4.08x | 3.27x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.60 / **0.62** / 1.01 | 0.13 / **0.14** / 0.21 | 4.77x | 4.80x | 2.09x | native |
| charmbracelet/bubbletea | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.19 / **0.24** / 0.26 | 0.06 / **0.07** / 0.07 | 3.43x | 3.89x | 2.56x | native |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.47 / **0.60** / 0.84 | 0.08 / **0.09** / 0.12 | 6.67x | 6.96x | 3.30x | native |
| labstack/echo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.35 / **0.40** / 0.44 | 0.10 / **0.11** / 0.14 | 3.18x | 3.91x | 2.39x | native |
| gin-gonic/gin | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.32 / **0.38** / 0.46 | 0.18 / **0.20** / 0.26 | 1.78x (tie) | 2.14x | 1.10x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.34 / **0.45** / 0.46 | 0.09 / **0.12** / 0.15 | 3.75x | 4.73x | 2.59x | native |
| junegunn/fzf | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.22 / **0.24** / 0.32 | 0.10 / **0.11** / 0.13 | 2.20x | 2.57x | 2.60x | native |
| go-playground/validator | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.26 / **0.34** / 0.40 | 0.10 / **0.11** / 0.12 | 2.83x | 3.28x | 1.89x | native |
| glanceapp/glance | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.32 / **0.39** / 0.42 | 0.08 / **0.10** / 0.11 | 3.90x | 4.47x | 2.74x | native |
| spf13/cobra | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.54 / **0.65** / 0.69 | 0.07 / **0.08** / 0.21 | 7.71x | 7.00x | 2.84x | native |
| spf13/viper | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.58 / **0.72** / 0.73 | 0.08 / **0.11** / 0.12 | 6.64x | 5.96x | 3.28x | native |
| avelino/awesome-go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.21 / **0.34** / 0.34 | 0.06 / **0.09** / 0.09 | 3.78x | 3.95x | 2.82x | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.18 / **0.29** / 0.30 | 0.04 / **0.05** / 0.08 | 4.50x | 4.50x | 2.82x | native |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

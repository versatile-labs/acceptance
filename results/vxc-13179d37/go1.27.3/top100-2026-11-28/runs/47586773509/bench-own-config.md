# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-13179d37` (vxc `13179d378a8e`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/47586773509
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/47579182711
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 438 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 142 | 15983 / 15987 |
| AMD EPYC 7763 64-Core Processor | 4 | 126 | 15983 / 15983 |
| AMD EPYC 9V45 96-Core Processor | 4 | 54 | 15983 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 52 | 15700 / 15700 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 36 | 15982 / 15982 |
| Intel(R) Xeon(R) 6973P-C | 4 | 16 | 15982 / 15982 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 4 | 12 | 15982 / 15982 |

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | golangci | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 1.034x (0.990..1.045) | 1.033x (0.989..1.044) | 0.981x (0.965..1.024) |
| gohugoio/hugo | golangci | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 0.926x (0.866..1.032) | 1.003x (0.985..1.054) | 1.062x (1.013..1.168) |
| gohugoio/hugo | golangci | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3 | 1.059x (0.884..1.059) | 0.988x (0.976..1.025) | 1.004x (0.952..1.017) |
| gohugoio/hugo | vxc | cold | AMD EPYC 9V74 80-Core Processor | 3 | 1.013x (1.013..1.026) | 1.042x (0.986..1.064) | 1.012x (0.980..1.019) |
| gohugoio/hugo | vxc | edit | AMD EPYC 9V74 80-Core Processor | 3 | 1.057x (0.992..1.066) | 1.043x (0.989..1.065) | 1.083x (1.022..1.139) |
| gohugoio/hugo | vxc | noop | AMD EPYC 9V74 80-Core Processor | 3 | 1.030x (0.985..1.030) | 1.033x (0.987..1.033) | 0.998x (0.965..1.004) |
| spf13/cobra | golangci | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 0.934x (0.934..1.026) | 0.988x (0.988..1.016) | 0.961x (0.948..1.024) |
| spf13/cobra | golangci | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.025x (1.006..1.095) | 1.025x (0.977..1.025) | 1.026x (1.005..1.075) |
| spf13/cobra | golangci | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 0.968x (0.968..1.000) | 0.984x (0.984..1.046) | 0.973x (0.953..1.063) |
| spf13/cobra | vxc | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 0.996x (0.996..1.004) | 0.988x (0.977..0.989) | 0.866x (0.866..1.008) |
| spf13/cobra | vxc | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 0.988x (0.957..1.014) | 1.009x (0.996..1.017) | 1.092x (1.022..1.233) |
| spf13/cobra | vxc | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.000x (0.786..1.000) | 1.000x (0.957..1.000) | 0.967x (0.928..0.978) |

- 4 vCPU · ubuntu-latest · native · cold/cpu · ±6.4% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · cold/mem · ±15.5% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · cold/wall · ±7.0% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · edit/cpu · ±6.5% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · edit/mem · ±23.3% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · edit/wall · ±15.5% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · noop/cpu · ±5.0% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · noop/mem · ±7.8% (6/6 pairs)
- 4 vCPU · ubuntu-latest · native · noop/wall · ±27.3% (6/6 pairs)

## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **67 / 100** (not comparable: 33 — tool failed: 0, same-work: 33, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 0, missing: 0). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **6.95x** | 6.32x | 1.33x / 41.30x | 52 | 0 | 0 | 15 |
| cold | cpu | **7.55x** | 7.40x | 1.36x / 45.69x | 52 | 0 | 0 | 15 |
| cold | mem | **3.49x** | 3.34x | 0.91x / 13.42x | 48 | 4 | 0 | 15 |
| edit | wall | **2.48x** | 2.64x | 0.14x / 12.34x | 49 | 1 | 1 | 16 |
| edit | cpu | **2.84x** | 3.22x | 0.17x / 19.29x | 51 | 0 | 1 | 15 |
| edit | mem | **2.03x** | 2.26x | 0.64x / 13.73x | 45 | 6 | 0 | 16 |
| noop | wall | **2.14x** | 2.19x | 1.09x / 6.57x | 45 | 5 | 0 | 17 |
| noop | cpu | **2.57x** | 2.55x | 1.21x / 6.54x | 52 | 0 | 0 | 15 |
| noop | mem | **1.24x** | 1.25x | 0.47x / 3.13x | 33 | 8 | 9 | 17 |

## Fallback only (separate from native)

- cold: no comparable fallback pairs.
- edit: no comparable fallback pairs.
- noop: no comparable fallback pairs.

**Single-CPU check** (`AMD EPYC 9V74 80-Core Processor`): 3 repositories.

## Repositories where vxc is slower (wall time, outside A/A noise)

### Cold (0)

None.

### Edit (1)

| Repository | CPU model | golangci med (s) | vxc med (s) | Wall ratio | CPU ratio | Mem ratio |
| --- | --- | --- | --- | --- | --- | --- |
| ethereum/go-ethereum | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 4.72 | 32.63 | 0.14x | 0.17x | 0.82x |

### Noop (0)

None.

## Per-repository results — cold

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 639.84 / **648.55** / 716.07 | 27.99 / **29.67** / 31.49 | 21.57x | 21.58x | 3.84x | native |
| gohugoio/hugo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 858.22 / **1140.45** / 1162.15 | 20.78 / **27.24** / 27.91 | 41.30x | 45.69x | 13.42x | native |
| tailscale/tailscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 407.84 / **428.57** / 579.30 | 15.73 / **17.69** / 23.15 | 25.02x (not assessed) | 29.33x (not assessed) | 10.43x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 690.30 / **810.89** / 854.53 | 36.56 / **42.01** / 44.34 | 19.27x | 20.59x | 7.28x | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 383.93 / **421.14** / 549.52 | 33.44 / **48.12** / 48.54 | 11.32x (not assessed) | 13.59x (not assessed) | 4.30x (not assessed) | native |
| istio/istio | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 458.04 / **485.73** / 523.94 | 18.58 / **21.78** / 23.57 | 22.30x | 28.53x | 11.61x | native |
| k3s-io/k3s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 340.54 / **423.83** / 449.68 | 48.67 / **63.20** / 63.85 | 7.00x | 9.74x | 10.44x | native |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 136.85 / **162.89** / 217.10 | 19.70 / **23.02** / 30.12 | 7.08x | 7.30x | 5.21x | native |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | AMD EPYC 9V74 80-Core Processor | 3/3 | 280.27 / **303.21** / 349.12 | 51.79 / **56.87** / 63.10 | 5.41x | 6.76x | 5.39x | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 218.85 / **235.26** / 304.84 | 26.85 / **28.66** / 37.49 | 8.15x (not assessed) | 8.85x (not assessed) | 4.22x (not assessed) | native |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 219.07 / **326.56** / 343.66 | 34.35 / **46.97** / 50.20 | 6.85x (not assessed) | 6.29x (not assessed) | 2.49x (not assessed) | native |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 215.18 / **226.02** / 226.06 | 23.05 / **24.54** / 25.39 | 9.21x | 10.24x | 3.30x | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 129.65 / **155.87** / 160.67 | 17.71 / **21.36** / 22.98 | 7.30x | 7.80x | 2.45x | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 217.50 / **222.93** / 345.01 | 19.82 / **20.69** / 31.49 | 10.96x | 11.84x | 5.39x | native |
| hashicorp/terraform | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 251.44 / **253.41** / 269.68 | 23.09 / **23.48** / 25.24 | 10.71x (not assessed) | 11.97x (not assessed) | 5.00x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 212.43 / **225.10** / 235.62 | 19.31 / **20.51** / 21.12 | 11.00x (not assessed) | 12.29x (not assessed) | 6.05x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 9V74 80-Core Processor | 3/3 | 31.27 / **32.19** / 32.48 | 3.93 / **4.37** / 4.69 | 7.37x | 9.49x | 3.50x | native |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 123.67 / **151.20** / 189.19 | 44.40 / **53.34** / 66.74 | 2.83x | 3.43x | 3.76x | native |
| jesseduffield/lazygit | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 43.12 / **48.98** / 49.99 | 4.79 / **5.85** / 6.14 | 8.55x | 8.85x | 3.34x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 111.55 / **116.56** / 174.04 | 30.62 / **32.43** / 49.68 | 3.59x | 3.76x | 2.49x | native |
| rclone/rclone | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 111.90 / **112.84** / 115.81 | 18.70 / **18.72** / 20.17 | 6.03x | 7.16x | 4.22x | native |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 88.07 / **110.68** / 135.03 | 44.67 / **55.05** / 62.33 | 2.01x | 3.44x | 2.53x | native |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 57.38 / **61.48** / 88.04 | 5.87 / **6.00** / 9.22 | 9.78x (not assessed) | 11.19x (not assessed) | 5.35x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 211.16 / **256.69** / 329.34 | 46.78 / **51.96** / 62.64 | 4.94x (not assessed) | 9.63x (not assessed) | 4.28x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 34.97 / **39.86** / 47.13 | 4.16 / **4.79** / 5.91 | 8.32x (not assessed) | 9.14x (not assessed) | 3.57x (not assessed) | native |
| authelia/authelia | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 131.93 / **158.98** / 176.77 | 50.10 / **56.59** / 66.47 | 2.66x (not assessed) | 4.90x (not assessed) | 2.27x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 46.84 / **52.46** / 66.07 | 35.36 / **39.45** / 49.22 | 1.33x | 1.36x | 1.13x (tie) | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 113.33 / **132.50** / 141.49 | 8.96 / **11.16** / 11.67 | 12.12x | 13.42x | 5.50x | native |
| The-Vibe-Company/quivr | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 52.22 / **67.86** / 69.80 | 5.80 / **7.97** / 8.04 | 8.68x (not assessed) | 9.35x (not assessed) | 3.27x (not assessed) | native |
| grafana/k6 | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 55.65 / **70.31** / 94.61 | 41.47 / **52.04** / 70.46 | 1.34x | 1.39x | 1.07x (tie) | native |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 118.49 / **122.93** / 131.94 | 14.33 / **14.38** / 15.78 | 8.36x | 9.39x | 5.98x | native |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 277.93 / **394.69** / 399.56 | 21.97 / **31.27** / 32.23 | 12.62x | 13.46x | 7.41x | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 120.65 / **146.27** / 155.79 | 39.15 / **48.89** / 49.17 | 3.08x | 6.30x | 3.20x | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 63.23 / **83.91** / 85.33 | 42.91 / **56.42** / 56.85 | 1.49x | 1.81x | 1.45x | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 24.02 / **36.11** / 36.64 | 15.61 / **23.03** / 23.44 | 1.56x | 1.66x | 1.15x (tie) | native |
| alibaba/open-code-review | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 58.01 / **60.07** / 81.53 | 5.46 / **6.73** / 7.39 | 10.62x | 10.97x | 4.76x | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 128.73 / **155.82** / 165.37 | 12.31 / **14.92** / 16.05 | 10.44x (not assessed) | 11.52x (not assessed) | 3.77x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor | 3/3 | 90.42 / **91.10** / 93.49 | 9.80 / **10.12** / 10.39 | 9.00x | 10.15x | 3.95x | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 106.67 / **131.48** / 166.19 | 10.45 / **12.66** / 15.85 | 10.39x | 11.15x | 6.54x | native |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 184.16 / **237.72** / 241.49 | 31.28 / **41.56** / 42.08 | 5.74x | 6.45x | 3.49x | native |
| gogs/gogs | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 74.50 / **100.71** / 102.04 | 9.37 / **12.66** / 12.87 | 7.95x | 8.52x | 1.95x | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 143.27 / **185.06** / 194.14 | 17.01 / **21.23** / 22.23 | 8.72x (not assessed) | 9.06x (not assessed) | 3.75x (not assessed) | native |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| docker/compose | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 49.17 / **56.09** / 70.11 | 7.25 / **7.89** / 9.95 | 7.05x | 6.57x | 2.23x | native |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 51.50 / **73.08** / 75.38 | 7.33 / **10.56** / 10.85 | 6.95x | 7.45x | 4.12x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 53.90 / **55.90** / 87.24 | 33.32 / **33.85** / 52.89 | 1.65x | 1.74x | 1.17x | native |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 54.07 / **61.69** / 84.50 | 28.21 / **34.29** / 42.06 | 1.92x | 3.87x | 4.06x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 52.67 / **53.05** / 66.20 | 7.85 / **8.02** / 9.95 | 6.65x (not assessed) | 7.55x (not assessed) | 2.37x (not assessed) | native |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 127.65 / **153.13** / 162.39 | 31.19 / **39.10** / 43.20 | 3.92x | 8.35x | 6.15x | native |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| schollz/croc | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 114.19 / **119.93** / 132.34 | 5.71 / **5.75** / 6.85 | 20.00x (not assessed) | 22.47x (not assessed) | 9.66x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 20.06 / **24.80** / 24.88 | 3.93 / **4.92** / 5.40 | 5.04x | 7.08x | 1.90x | native |
| go-gorm/gorm | AMD EPYC 9V74 80-Core Processor | 3/3 | 42.44 / **44.51** / 45.42 | 31.45 / **32.40** / 32.97 | 1.37x | 2.10x | 1.47x | native |
| evanw/esbuild | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 25.54 / **25.88** / 27.97 | 3.64 / **4.12** / 4.62 | 6.79x | 7.07x | 2.00x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 32.15 / **42.40** / 45.81 | 4.50 / **6.22** / 6.45 | 7.10x | 7.51x | 2.32x | native |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | AMD EPYC 7763 64-Core Processor | 3/3 | 48.71 / **48.79** / 49.43 | 5.74 / **5.85** / 6.44 | 8.33x | 8.88x | 3.68x | native |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| charmbracelet/bubbletea | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 8.03 / **9.06** / 10.38 | 1.40 / **1.55** / 1.85 | 5.74x | 5.92x | 2.63x | native |
| iawia002/lux | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 15.01 / **17.08** / 21.76 | 2.19 / **2.61** / 3.42 | 6.54x | 6.79x | 2.77x | native |
| labstack/echo | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 19.41 / **19.50** / 22.13 | 2.76 / **2.83** / 3.23 | 6.89x | 7.44x | 2.26x | native |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 30.75 / **30.99** / 34.28 | 3.76 / **3.88** / 3.95 | 8.18x | 8.92x | 4.50x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 15.04 / **16.65** / 25.35 | 2.31 / **3.15** / 4.34 | 5.84x | 6.41x | 1.94x | native |
| junegunn/fzf | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 9.89 / **12.53** / 12.77 | 7.14 / **8.55** / 9.43 | 1.39x | 1.53x | 0.91x (tie) | native |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| go-playground/validator | AMD EPYC 7763 64-Core Processor | 3/3 | 20.15 / **20.17** / 21.61 | 2.91 / **2.95** / 3.25 | 6.84x | 7.94x | 2.45x | native |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| glanceapp/glance | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 21.97 / **24.14** / 30.43 | 4.77 / **5.42** / 6.71 | 4.54x | 5.80x | 2.03x | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 9.34 / **10.47** / 13.89 | 1.90 / **2.19** / 2.78 | 4.92x | 5.87x | 1.62x | native |
| spf13/viper | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 15.13 / **15.43** / 20.81 | 2.61 / **3.01** / 3.63 | 5.73x | 6.32x | 2.42x | native |
| avelino/awesome-go | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 12.97 / **15.47** / 16.88 | 1.85 / **2.50** / 2.75 | 6.75x | 7.38x | 3.00x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 10.90 / **17.20** / 18.56 | 2.12 / **2.93** / 3.43 | 5.41x | 6.52x | 2.38x | native |
| FiloSottile/mkcert | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 8.26 / **8.70** / 9.34 | 1.68 / **1.76** / 1.79 | 5.18x | 5.69x | 2.00x | native |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 11.83 / **11.93** / 13.25 | 1.60 / **1.81** / 1.95 | 6.79x | 9.19x | 13.73x | native |
| gohugoio/hugo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.71 / **3.36** / 3.56 | 1.21 / **1.54** / 1.59 | 2.24x | 2.39x | 2.45x | native |
| tailscale/tailscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 2.48 / **2.95** / 3.67 | 1.28 / **1.65** / 2.03 | 1.81x (not assessed) | 2.06x (not assessed) | 0.90x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 35.82 / **40.01** / 40.13 | 8.69 / **9.61** / 10.75 | 4.12x | 3.94x | 11.45x | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 29.50 / **36.42** / 40.96 | 7.21 / **8.00** / 9.90 | 4.14x (not assessed) | 4.70x (not assessed) | 2.65x (not assessed) | native |
| istio/istio | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 5.00 / **5.74** / 6.57 | 1.54 / **1.98** / 2.00 | 3.25x | 3.62x | 3.53x | native |
| k3s-io/k3s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 5.44 / **6.21** / 7.41 | 1.93 / **2.28** / 2.43 | 2.82x | 4.13x | 3.95x | native |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 13.21 / **15.73** / 20.70 | 5.08 / **6.22** / 7.93 | 2.60x | 2.71x | 2.93x | native |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | AMD EPYC 9V74 80-Core Processor | 3/3 | 14.96 / **16.47** / 18.78 | 2.69 / **2.94** / 3.16 | 5.60x | 9.51x | 8.74x | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.31 / **2.71** / 3.36 | 1.40 / **1.80** / 2.19 | 1.53x (not assessed) | 1.84x (not assessed) | 0.67x (not assessed) | native |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 70.87 / **107.45** / 122.17 | 18.97 / **24.55** / 25.40 | 4.38x (not assessed) | 2.95x (not assessed) | 1.92x (not assessed) | native |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 42.90 / **43.01** / 43.33 | 15.84 / **16.39** / 16.76 | 2.62x | 2.38x | 2.03x | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 22.61 / **28.31** / 29.08 | 11.17 / **12.64** / 13.86 | 2.10x | 2.05x | 1.56x | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.00 / **3.16** / 4.74 | 1.29 / **1.44** / 2.13 | 2.23x | 3.27x | 1.73x | native |
| hashicorp/terraform | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 5.85 / **5.93** / 6.33 | 1.79 / **1.86** / 2.03 | 3.19x (not assessed) | 4.89x (not assessed) | 4.02x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.04 / **2.35** / 2.46 | 1.18 / **1.40** / 1.47 | 1.68x (not assessed) | 2.20x (not assessed) | 0.64x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 9V74 80-Core Processor | 3/3 | 1.13 / **1.17** / 1.19 | 0.92 / **0.95** / 1.05 | 1.25x (not assessed) | 1.54x | 1.00x (tie) | native |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 4.18 / **4.72** / 5.62 | 25.88 / **32.63** / 39.60 | 0.14x (vxc slower) | 0.17x (vxc slower) | 0.82x (tie) | native |
| jesseduffield/lazygit | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 7.75 / **8.79** / 8.96 | 2.45 / **2.59** / 2.59 | 3.39x | 3.45x | 2.05x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.06 / **2.13** / 3.24 | 0.68 / **0.73** / 1.05 | 3.03x | 4.30x | 4.98x | native |
| rclone/rclone | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 6.17 / **6.33** / 7.20 | 1.62 / **1.63** / 1.76 | 3.88x | 5.78x | 4.15x | native |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 10.50 / **12.17** / 14.31 | 0.76 / **0.99** / 1.16 | 12.34x | 19.29x | 10.84x | native |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 3.57 / **4.27** / 5.35 | 0.77 / **0.94** / 1.27 | 4.54x (not assessed) | 6.83x (not assessed) | 3.60x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 5.65 / **7.73** / 8.97 | 2.13 / **2.46** / 3.05 | 2.94x (not assessed) | 4.04x (not assessed) | 3.27x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.60 / **0.71** / 0.82 | 0.32 / **0.43** / 0.44 | 1.86x (not assessed) | 2.53x (not assessed) | 1.92x (not assessed) | native |
| authelia/authelia | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 9.65 / **12.31** / 13.23 | 4.73 / **5.54** / 6.36 | 2.08x (not assessed) | 2.07x (not assessed) | 1.26x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 3.29 / **3.53** / 4.74 | 1.78 / **1.94** / 2.47 | 1.85x | 1.99x | 1.84x | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.95 / **3.51** / 3.88 | 0.98 / **1.07** / 1.08 | 3.58x | 5.25x | 5.77x | native |
| The-Vibe-Company/quivr | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.10 / **1.48** / 1.48 | 0.49 / **0.66** / 0.67 | 2.24x (not assessed) | 3.27x (not assessed) | 2.44x (not assessed) | native |
| grafana/k6 | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.44 / **1.92** / 2.58 | 0.74 / **0.97** / 1.25 | 1.98x | 2.66x | 3.79x | native |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 7.06 / **7.18** / 7.94 | 0.93 / **1.06** / 1.06 | 7.49x | 13.03x | 8.67x | native |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 9.62 / **13.59** / 13.78 | 2.11 / **3.03** / 3.10 | 4.55x | 5.84x | 2.52x | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 7.19 / **8.40** / 9.02 | 0.74 / **0.98** / 1.03 | 8.76x | 17.01x | 10.56x | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.03 / **1.29** / 1.35 | 1.11 / **1.36** / 1.37 | 0.95x (tie) | 1.46x | 1.14x (tie) | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.26 / **1.83** / 1.87 | 0.68 / **1.00** / 1.01 | 1.85x | 2.08x | 1.97x | native |
| alibaba/open-code-review | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.84 / **1.87** / 2.69 | 0.99 / **1.14** / 1.37 | 1.89x | 2.46x | 2.08x | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 8.02 / **9.59** / 11.05 | 3.10 / **3.71** / 3.87 | 2.59x (not assessed) | 2.84x (not assessed) | 1.72x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor | 3/3 | 3.77 / **3.85** / 4.60 | 1.27 / **1.30** / 1.32 | 3.03x | 3.71x | 2.01x | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 8.34 / **9.81** / 13.07 | 2.12 / **2.60** / 3.21 | 3.93x | 5.50x | 4.65x | native |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 3.48 / **4.17** / 4.50 | 2.53 / **3.17** / 3.20 | 1.38x | 1.97x | 2.48x | native |
| gogs/gogs | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 4.64 / **6.23** / 6.27 | 1.91 / **2.52** / 2.81 | 2.43x | 2.66x | 1.87x | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.64 / **2.09** / 2.16 | 1.02 / **1.27** / 1.28 | 1.65x (not assessed) | 2.05x (not assessed) | 0.88x (not assessed) | native |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| docker/compose | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 5.50 / **6.16** / 7.40 | 2.35 / **3.15** / 3.55 | 2.08x | 1.36x | 1.47x | native |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 6.03 / **7.66** / 8.04 | 2.48 / **3.30** / 3.46 | 2.43x | 2.61x | 2.68x | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 20.43 / **20.85** / 32.38 | 12.41 / **12.76** / 19.06 | 1.68x | 1.72x | 0.98x (tie) | native |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.60 / **0.64** / 0.91 | 0.33 / **0.37** / 0.53 | 1.73x | 2.34x | 1.35x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.28 / **1.32** / 1.58 | 0.75 / **0.80** / 0.87 | 1.76x (not assessed) | 2.06x (not assessed) | 0.95x (not assessed) | native |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.53 / **2.72** / 2.73 | 0.97 / **1.21** / 1.28 | 2.25x | 2.75x | 2.38x | native |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| schollz/croc | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.99 / **1.01** / 1.06 | 0.48 / **0.49** / 0.49 | 2.06x (not assessed) | 2.65x (not assessed) | 1.34x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.63 / **0.74** / 0.89 | 0.16 / **0.19** / 0.20 | 3.94x | 5.97x | 3.13x | native |
| go-gorm/gorm | AMD EPYC 9V74 80-Core Processor | 3/3 | 1.77 / **1.85** / 1.88 | 1.00 / **1.02** / 1.23 | 1.77x | 1.90x | 1.27x (not assessed) | native |
| evanw/esbuild | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.92 / **0.96** / 1.00 | 0.29 / **0.33** / 0.35 | 3.03x | 3.46x | 1.62x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.88 / **1.16** / 1.50 | 0.50 / **0.73** / 0.77 | 1.76x | 2.18x | 1.01x (tie) | native |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | AMD EPYC 7763 64-Core Processor | 3/3 | 1.49 / **1.52** / 1.74 | 0.43 / **0.44** / 0.44 | 3.47x | 5.11x | 3.43x | native |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| charmbracelet/bubbletea | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.05 / **1.12** / 1.36 | 0.20 / **0.21** / 0.26 | 5.25x | 5.05x | 1.82x | native |
| iawia002/lux | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.01 / **1.02** / 1.22 | 0.47 / **0.58** / 0.74 | 1.76x | 2.01x | 1.73x | native |
| labstack/echo | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.92 / **3.00** / 3.38 | 0.64 / **0.65** / 0.73 | 4.62x | 4.59x | 1.69x | native |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.13 / **3.21** / 3.64 | 0.69 / **0.76** / 0.77 | 4.54x | 5.03x | 2.04x | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.70 / **0.78** / 1.15 | 0.31 / **0.38** / 0.64 | 2.05x | 2.45x | 1.92x | native |
| junegunn/fzf | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.34 / **2.93** / 2.96 | 0.45 / **0.59** / 0.59 | 5.02x | 6.67x | 2.71x | native |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| go-playground/validator | AMD EPYC 7763 64-Core Processor | 3/3 | 4.44 / **4.75** / 4.76 | 1.16 / **1.18** / 1.21 | 3.93x | 3.71x | 1.79x | native |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| glanceapp/glance | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.67 / **0.73** / 0.92 | 0.33 / **0.34** / 0.43 | 2.14x | 2.56x | 1.75x | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.42 / **1.73** / 2.06 | 0.59 / **0.77** / 0.85 | 2.41x | 2.62x | 0.99x (tie) | native |
| spf13/viper | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.84 / **1.89** / 2.46 | 0.99 / **1.01** / 1.31 | 1.88x | 2.57x | 1.54x | native |
| avelino/awesome-go | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.37 / **0.44** / 0.46 | 0.15 / **0.15** / 0.16 | 2.93x | 3.90x | 2.56x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.35 / **0.53** / 0.57 | 0.13 / **0.23** / 0.24 | 2.48x | 3.32x | 2.13x | native |
| FiloSottile/mkcert | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.32 / **0.35** / 0.47 | 0.11 / **0.12** / 0.13 | 3.18x | 3.48x | 2.05x | native |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 2.23 / **2.45** / 2.53 | 0.71 / **0.88** / 0.94 | 2.78x | 3.14x | 1.11x | native |
| gohugoio/hugo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.25 / **1.54** / 1.83 | 0.66 / **0.83** / 0.86 | 1.89x | 2.04x | 0.98x (tie) | native |
| tailscale/tailscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.96 / **1.99** / 2.58 | 0.84 / **1.01** / 1.38 | 1.97x (not assessed) | 2.28x (not assessed) | 1.36x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 6.38 / **7.12** / 7.72 | 3.71 / **3.99** / 4.62 | 1.72x | 1.95x | 0.83x (vxc slower) | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.81 / **3.26** / 3.98 | 1.07 / **1.39** / 1.68 | 2.37x (not assessed) | 3.05x (not assessed) | 1.24x (not assessed) | native |
| istio/istio | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 2.20 / **2.59** / 2.61 | 0.93 / **1.27** / 1.27 | 2.06x | 2.50x | 1.22x | native |
| k3s-io/k3s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 2.09 / **2.51** / 2.58 | 0.92 / **1.06** / 1.15 | 2.27x | 2.82x | 1.53x | native |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.48 / **1.92** / 2.44 | 1.35 / **1.90** / 2.23 | 1.09x (tie) | 1.23x | 0.76x (vxc slower) | native |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | AMD EPYC 9V74 80-Core Processor | 3/3 | 2.85 / **3.10** / 3.63 | 2.03 / **2.26** / 2.40 | 1.40x | 1.89x | 0.70x (vxc slower) | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.02 / **2.33** / 2.93 | 1.06 / **1.39** / 1.75 | 1.68x (not assessed) | 1.98x (not assessed) | 0.93x (not assessed) | native |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.54 / **2.32** / 2.53 | 0.65 / **0.86** / 0.90 | 2.70x (not assessed) | 3.24x (not assessed) | 1.21x (not assessed) | native |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.41 / **2.55** / 2.59 | 0.83 / **0.95** / 0.96 | 2.70x | 2.92x | 0.93x (tie) | native |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.57 / **2.02** / 2.03 | 0.87 / **1.10** / 1.14 | 1.80x | 2.03x | 0.73x (vxc slower) | native |
| hashicorp/consul | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.93 / **2.12** / 3.09 | 0.83 / **0.94** / 1.48 | 2.26x | 2.80x | 1.23x | native |
| hashicorp/terraform | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.20 / **2.20** / 2.42 | 1.25 / **1.33** / 1.62 | 1.65x (not assessed) | 2.08x (not assessed) | 0.59x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.03 / **2.28** / 2.29 | 1.15 / **1.37** / 1.37 | 1.67x (not assessed) | 2.21x (not assessed) | 0.67x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 9V74 80-Core Processor | 3/3 | 1.05 / **1.09** / 1.28 | 0.83 / **0.84** / 0.85 | 1.31x (not assessed) | 1.64x | 1.16x | native |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.96 / **1.26** / 1.51 | 0.82 / **1.10** / 1.34 | 1.15x (tie) | 1.49x | 0.69x (vxc slower) | native |
| jesseduffield/lazygit | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.49 / **0.59** / 0.60 | 0.31 / **0.33** / 0.33 | 1.79x | 1.94x | 1.42x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.71 / **0.75** / 1.12 | 0.39 / **0.42** / 0.65 | 1.79x | 2.07x | 1.32x | native |
| rclone/rclone | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.37 / **1.40** / 1.60 | 1.27 / **1.28** / 1.36 | 1.09x (tie) | 1.31x | 0.67x (vxc slower) | native |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.71 / **0.89** / 1.04 | 0.52 / **0.72** / 0.85 | 1.24x (tie) | 1.39x | 0.80x (vxc slower) | native |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.15 / **1.20** / 1.80 | 0.61 / **0.74** / 1.11 | 1.62x (not assessed) | 2.04x (not assessed) | 1.09x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.52 / **1.94** / 2.56 | 0.74 / **0.85** / 1.04 | 2.28x (not assessed) | 2.85x (not assessed) | 1.35x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.37 / **0.47** / 0.52 | 0.15 / **0.20** / 0.23 | 2.35x (not assessed) | 2.72x (not assessed) | 1.62x (not assessed) | native |
| authelia/authelia | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.03 / **1.34** / 1.39 | 0.43 / **0.59** / 0.60 | 2.32x (not assessed) | 2.23x (not assessed) | 1.10x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.70 / **0.85** / 0.99 | 0.40 / **0.51** / 0.54 | 1.75x | 1.91x | 1.11x | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.97 / **1.02** / 1.30 | 0.38 / **0.41** / 0.46 | 2.55x | 3.15x | 1.33x | native |
| The-Vibe-Company/quivr | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.64 / **0.86** / 0.86 | 0.26 / **0.35** / 0.35 | 2.46x (not assessed) | 3.07x (not assessed) | 1.30x (not assessed) | native |
| grafana/k6 | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.61 / **0.80** / 1.03 | 0.51 / **0.66** / 0.87 | 1.20x (tie) | 1.27x | 1.13x | native |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.06 / **1.09** / 1.18 | 0.62 / **0.69** / 0.72 | 1.64x | 2.15x | 1.12x (not assessed) | native |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.56 / **2.19** / 2.26 | 0.75 / **1.15** / 1.17 | 1.93x | 2.33x | 0.99x (tie) | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.09 / **1.23** / 1.31 | 0.50 / **0.54** / 0.74 | 2.18x | 2.60x | 1.01x (tie) | native |
| JuliusBrussee/caveman | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.84 / **1.07** / 1.11 | 0.44 / **0.56** / 0.57 | 1.91x | 2.29x | 1.27x | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.45 / **0.67** / 0.67 | 0.25 / **0.40** / 0.40 | 1.68x | 1.95x | 1.50x | native |
| alibaba/open-code-review | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.59 / **0.64** / 0.94 | 0.21 / **0.25** / 0.32 | 2.81x | 3.02x | 1.34x | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.14 / **1.33** / 1.39 | 0.61 / **0.67** / 0.77 | 1.87x (not assessed) | 2.58x (not assessed) | 0.93x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor | 3/3 | 0.86 / **0.88** / 0.90 | 0.40 / **0.40** / 0.40 | 2.20x | 2.58x | 1.34x | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.03 / **1.25** / 1.48 | 0.52 / **0.71** / 0.86 | 1.76x | 2.21x | 0.98x (tie) | native |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.88 / **2.12** / 2.22 | 0.86 / **1.05** / 1.09 | 2.11x | 2.68x | 1.32x | native |
| gogs/gogs | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.81 / **1.02** / 1.03 | 0.28 / **0.36** / 0.37 | 2.83x | 3.51x | 1.26x | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.32 / **1.71** / 1.72 | 0.71 / **0.89** / 0.90 | 1.91x (not assessed) | 2.22x (not assessed) | 0.78x (not assessed) | native |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| docker/compose | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.95 / **1.03** / 1.23 | 0.44 / **0.59** / 0.72 | 1.75x | 1.69x | 0.96x (tie) | native |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.53 / **0.73** / 0.74 | 0.24 / **0.34** / 0.34 | 2.18x | 2.36x | 0.97x (tie) | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.86 / **0.88** / 1.36 | 0.62 / **0.65** / 1.07 | 1.32x (not assessed) | 1.21x | 0.47x (vxc slower) | native |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.43 / **0.46** / 0.67 | 0.21 / **0.22** / 0.34 | 2.05x | 2.57x | 1.47x | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.86 / **0.87** / 1.06 | 0.23 / **0.23** / 0.29 | 3.74x (not assessed) | 3.89x (not assessed) | 1.77x (not assessed) | native |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.68 / **0.79** / 0.79 | 0.28 / **0.37** / 0.40 | 2.14x | 2.85x | 1.28x | native |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| schollz/croc | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.66 / **0.72** / 0.87 | 0.24 / **0.24** / 0.25 | 3.00x (not assessed) | 3.22x (not assessed) | 1.31x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.32 / **0.37** / 0.37 | 0.10 / **0.12** / 0.13 | 3.08x | 3.88x | 2.08x | native |
| go-gorm/gorm | AMD EPYC 9V74 80-Core Processor | 3/3 | 0.58 / **0.59** / 0.62 | 0.15 / **0.15** / 0.19 | 3.87x | 3.73x | 2.77x | native |
| evanw/esbuild | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.50 / **0.52** / 0.56 | 0.14 / **0.14** / 0.16 | 3.57x | 4.33x | 1.87x | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.62 / **0.84** / 0.90 | 0.37 / **0.55** / 0.57 | 1.58x | 2.06x | 0.86x (vxc slower) | native |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | AMD EPYC 7763 64-Core Processor | 3/3 | 0.64 / **0.65** / 0.66 | 0.24 / **0.24** / 0.25 | 2.67x | 3.33x | 1.57x | native |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| charmbracelet/bubbletea | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.20 / **0.21** / 0.25 | 0.06 / **0.07** / 0.08 | 3.12x | 2.85x | 2.05x | native |
| iawia002/lux | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| abiosoft/colima | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.58 / **0.69** / 0.75 | 0.08 / **0.11** / 0.13 | 6.27x | 6.54x | 2.79x | native |
| labstack/echo | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.33 / **0.33** / 0.36 | 0.11 / **0.11** / 0.12 | 3.00x | 3.57x | 2.09x | native |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.32 / **0.32** / 0.37 | 0.18 / **0.18** / 0.21 | 1.78x | 2.02x | 1.01x (tie) | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.28 / **0.32** / 0.46 | 0.08 / **0.08** / 0.13 | 3.54x | 4.44x | 2.20x | native |
| junegunn/fzf | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.27 / **0.30** / 0.32 | 0.11 / **0.14** / 0.14 | 2.29x | 2.45x | 2.21x | native |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| go-playground/validator | AMD EPYC 7763 64-Core Processor | 3/3 | 0.40 / **0.42** / 0.46 | 0.15 / **0.15** / 0.15 | 2.80x | 3.03x | 1.74x | native |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| glanceapp/glance | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.28 / **0.34** / 0.39 | 0.08 / **0.09** / 0.12 | 3.50x | 4.00x | 2.32x | native |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.46 / **0.58** / 0.65 | 0.07 / **0.08** / 0.11 | 6.57x | 6.35x | 2.62x | native |
| spf13/viper | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.47 / **0.53** / 0.60 | 0.28 / **0.30** / 0.38 | 1.68x | 2.08x | 0.89x (not assessed) | native |
| avelino/awesome-go | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.21 / **0.27** / 0.28 | 0.07 / **0.09** / 0.09 | 3.00x | 3.54x | 2.33x | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.21 / **0.33** / 0.35 | 0.05 / **0.09** / 0.09 | 3.89x | 5.00x | 3.13x | native |
| FiloSottile/mkcert | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.18 / **0.20** / 0.22 | 0.05 / **0.06** / 0.06 | 3.67x | 3.78x | 2.59x | native |

## Not comparable repositories (33)

| Repository | Kind | Reason |
| --- | --- | --- |
| pingcap/tidb | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| cockroachdb/cockroach | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| milvus-io/milvus | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| yetone/magpie | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | same-work | parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | same-work | parity verdict is known |
| infiniflow/ragflow | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| photoprism/photoprism | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| netbirdio/netbird | same-work | acceptance reported typecheck diagnostics on golangci (2) |
| goharbor/harbor | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| v2fly/v2ray-core | same-work | cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diagnostics differ between tools |
| QuantumNous/new-api | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| sipeed/picoclaw | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| AlistGo/alist | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| syncthing/syncthing | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| TheAlgorithms/Go | same-work | parity verdict is known |
| wailsapp/wails | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| fatedier/frp | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| binwiederhier/ntfy | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| segmentio/kafka-go | same-work | parity verdict is known |
| IceWhaleTech/CasaOS | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| robertkrimen/otto | same-work | parity verdict is known |
| iawia002/lux | same-work | parity verdict is known |
| chubin/wttr.in | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| jesseduffield/lazydocker | same-work | parity verdict is known |
| ehang-io/nps | same-work | acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | same-work | parity verdict is known |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-732305e6` (vxc `732305e61837`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/47916430849
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/47907626940
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 408 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 118 | 15983 / 15983 |
| AMD EPYC 7763 64-Core Processor | 4 | 96 | 15983 / 15983 |
| AMD EPYC 9V45 96-Core Processor | 4 | 76 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 50 | 15982 / 15982 |
| Intel(R) Xeon(R) 6975P-C | 4 | 48 | 15700 / 15700 |
| Intel(R) Xeon(R) 6973P-C | 4 | 14 | 15982 / 15982 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 4 | 6 | 15982 / 15982 |

> **Noise band not measured, verdicts not assessed.** No A/A pair produced a usable band, so no ratio is classified as faster, slower or tie; the ratios below are raw medians.

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | golangci | cold | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.000x (0.986..1.010) | 0.998x (0.991..1.008) | 0.985x (0.967..1.054) |
| gohugoio/hugo | golangci | edit | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.006x (0.813..1.262) | 0.986x (0.986..1.014) | 1.004x (0.906..1.006) |
| gohugoio/hugo | golangci | noop | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 0.992x (0.969..1.008) | 1.022x (1.009..1.025) | 1.006x (0.978..1.024) |
| gohugoio/hugo | vxc | cold | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 1.097x (0.986..1.097) | 1.013x (1.013..1.015) | 0.985x (0.938..1.013) |
| gohugoio/hugo | vxc | edit | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 1.008x (0.993..1.039) | 1.000x (0.972..1.012) | 0.979x (0.843..1.099) |
| gohugoio/hugo | vxc | noop | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 0.985x (0.980..1.015) | 0.987x (0.987..1.006) | 1.007x (0.977..1.022) |


## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **64 / 96** (not comparable: 32 — tool failed: 0, same-work: 26, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 0, missing: 6). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **6.98x** | 6.55x | 1.33x / 40.03x | 0 | 0 | 0 | 64 |
| cold | cpu | **7.99x** | 7.69x | 1.36x / 43.47x | 0 | 0 | 0 | 64 |
| cold | mem | **3.52x** | 3.46x | 0.96x / 13.21x | 0 | 0 | 0 | 64 |
| edit | wall | **2.56x** | 2.78x | 1.28x / 12.85x | 0 | 0 | 0 | 64 |
| edit | cpu | **2.95x** | 3.39x | 1.35x / 20.01x | 0 | 0 | 0 | 64 |
| edit | mem | **2.02x** | 2.33x | 0.63x / 13.25x | 0 | 0 | 0 | 64 |
| noop | wall | **2.01x** | 2.12x | 1.11x / 5.43x | 0 | 0 | 0 | 64 |
| noop | cpu | **2.49x** | 2.52x | 1.24x / 6.26x | 0 | 0 | 0 | 64 |
| noop | mem | **1.19x** | 1.21x | 0.50x / 2.72x | 0 | 0 | 0 | 64 |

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
| traefik/traefik | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 727.60 / **831.52** / 910.58 | 30.45 / **35.50** / 40.31 | 23.42x (not assessed) | 22.12x (not assessed) | 3.92x (not assessed) | native |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 729.40 / **874.51** / 1043.17 | 20.22 / **21.54** / 26.06 | 40.03x (not assessed) | 43.47x (not assessed) | 13.21x (not assessed) | native |
| tailscale/tailscale | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 392.85 / **473.67** / 486.15 | 15.29 / **18.60** / 20.95 | 25.47x (not assessed) | 30.61x (not assessed) | 10.46x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 550.67 / **661.03** / 684.41 | 29.51 / **35.04** / 37.85 | 18.66x (not assessed) | 20.25x (not assessed) | 7.26x (not assessed) | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 382.53 / **463.67** / 564.81 | 37.69 / **42.50** / 58.82 | 10.15x (not assessed) | 13.39x (not assessed) | 4.30x (not assessed) | native |
| istio/istio | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 424.82 / **508.45** / 650.23 | 17.22 / **23.05** / 27.60 | 23.56x (not assessed) | 27.81x (not assessed) | 11.28x (not assessed) | native |
| k3s-io/k3s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 337.13 / **344.79** / 452.99 | 49.01 / **52.32** / 64.25 | 6.88x (not assessed) | 9.72x (not assessed) | 10.37x (not assessed) | native |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 133.53 / **145.42** / 168.12 | 19.26 / **19.91** / 24.23 | 6.94x (not assessed) | 7.17x (not assessed) | 5.27x (not assessed) | native |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 228.91 / **236.40** / 286.46 | 42.55 / **43.53** / 52.30 | 5.43x (not assessed) | 6.73x (not assessed) | 5.94x (not assessed) | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 243.05 / **302.86** / 308.92 | 29.90 / **37.05** / 37.42 | 8.13x (not assessed) | 8.80x (not assessed) | 4.17x (not assessed) | native |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 211.07 / **238.60** / 272.88 | 34.06 / **35.77** / 38.51 | 6.67x (not assessed) | 6.43x (not assessed) | 2.45x (not assessed) | native |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 142.82 / **151.93** / 163.22 | 16.39 / **17.73** / 18.53 | 8.71x (not assessed) | 9.59x (not assessed) | 3.33x (not assessed) | native |
| router-for-me/CLIProxyAPI | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 162.04 / **193.15** / 204.66 | 21.66 / **27.20** / 28.01 | 7.31x (not assessed) | 7.76x (not assessed) | 2.19x (not assessed) | native |
| hashicorp/consul | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 209.50 / **258.75** / 272.78 | 19.77 / **23.20** / 25.03 | 10.90x (not assessed) | 11.92x (not assessed) | 5.91x (not assessed) | native |
| hashicorp/terraform | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 188.20 / **259.77** / 264.57 | 16.61 / **24.41** / 24.58 | 10.76x (not assessed) | 11.91x (not assessed) | 4.82x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 149.34 / **179.91** / 187.70 | 13.39 / **16.00** / 16.13 | 11.24x (not assessed) | 12.56x (not assessed) | 6.43x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 24.59 / **30.86** / 31.59 | 3.01 / **4.28** / 4.38 | 7.38x (not assessed) | 9.44x (not assessed) | 3.68x (not assessed) | native |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| jesseduffield/lazygit | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 41.38 / **43.70** / 50.58 | 4.93 / **5.25** / 6.28 | 8.05x (not assessed) | 8.89x (not assessed) | 3.23x (not assessed) | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 111.73 / **126.22** / 164.79 | 30.46 / **35.44** / 46.42 | 3.56x (not assessed) | 3.78x (not assessed) | 2.53x (not assessed) | native |
| rclone/rclone | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 114.29 / **128.95** / 172.53 | 18.00 / **20.81** / 28.03 | 6.20x (not assessed) | 7.37x (not assessed) | 4.34x (not assessed) | native |
| ollama/ollama | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 89.48 / **104.62** / 122.48 | 44.28 / **48.78** / 58.65 | 2.09x (not assessed) | 3.53x (not assessed) | 2.49x (not assessed) | native |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 51.36 / **57.70** / 86.70 | 4.96 / **5.88** / 8.94 | 9.81x (not assessed) | 11.22x (not assessed) | 5.28x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 207.71 / **244.33** / 300.04 | 42.25 / **52.03** / 62.87 | 4.77x (not assessed) | 9.29x (not assessed) | 4.13x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 36.58 / **36.86** / 43.63 | 4.38 / **4.39** / 5.53 | 8.33x (not assessed) | 9.16x (not assessed) | 3.61x (not assessed) | native |
| authelia/authelia | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 118.28 / **134.02** / 202.13 | 42.94 / **52.65** / 72.19 | 2.75x (not assessed) | 4.95x (not assessed) | 2.41x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 46.02 / **52.98** / 73.54 | 34.85 / **39.95** / 55.02 | 1.33x (not assessed) | 1.36x (not assessed) | 1.18x (not assessed) | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 89.32 / **140.20** / 143.58 | 7.74 / **11.83** / 11.90 | 11.85x (not assessed) | 13.19x (not assessed) | 5.89x (not assessed) | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 57.05 / **61.58** / 87.04 | 6.76 / **6.88** / 10.20 | 8.53x (not assessed) | 9.46x (not assessed) | 3.34x (not assessed) | native |
| grafana/k6 | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 59.21 / **70.79** / 92.87 | 43.37 / **51.58** / 68.79 | 1.37x (not assessed) | 1.42x (not assessed) | 1.07x (not assessed) | native |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 147.56 / **149.68** / 204.02 | 16.78 / **17.10** / 23.64 | 8.75x (not assessed) | 9.60x (not assessed) | 7.23x (not assessed) | native |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 266.20 / **276.51** / 365.53 | 21.01 / **22.63** / 28.84 | 12.67x (not assessed) | 13.53x (not assessed) | 7.26x (not assessed) | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 111.35 / **150.45** / 160.26 | 34.48 / **47.86** / 50.05 | 3.20x (not assessed) | 6.38x (not assessed) | 3.29x (not assessed) | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 22.64 / **28.69** / 36.69 | 13.96 / **18.03** / 23.55 | 1.59x (not assessed) | 1.68x (not assessed) | 1.11x (not assessed) | native |
| alibaba/open-code-review | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 55.79 / **65.12** / 82.10 | 4.82 / **6.57** / 7.92 | 10.37x (not assessed) | 11.20x (not assessed) | 4.66x (not assessed) | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 123.50 / **166.39** / 170.02 | 11.73 / **15.51** / 17.19 | 10.53x (not assessed) | 11.70x (not assessed) | 4.23x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 60.69 / **89.21** / 94.19 | 6.90 / **9.78** / 10.70 | 8.80x (not assessed) | 9.92x (not assessed) | 4.06x (not assessed) | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 127.37 / **170.50** / 171.74 | 12.18 / **16.21** / 16.25 | 10.52x (not assessed) | 11.18x (not assessed) | 6.66x (not assessed) | native |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 156.30 / **206.90** / 230.22 | 28.38 / **36.79** / 40.58 | 5.62x (not assessed) | 6.45x (not assessed) | 3.44x (not assessed) | native |
| gogs/gogs | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 66.02 / **92.03** / 95.19 | 8.26 / **11.52** / 12.07 | 7.99x (not assessed) | 8.42x (not assessed) | 1.96x (not assessed) | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 147.81 / **188.60** / 199.91 | 17.07 / **22.36** / 23.17 | 8.63x (not assessed) | 8.89x (not assessed) | 3.90x (not assessed) | native |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| docker/compose | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 46.71 / **47.95** / 59.58 | 6.57 / **6.63** / 7.84 | 7.30x (not assessed) | 6.49x (not assessed) | 2.37x (not assessed) | native |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 61.65 / **84.34** / 86.01 | 8.54 / **10.94** / 11.49 | 7.49x (not assessed) | 8.07x (not assessed) | 4.21x (not assessed) | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 67.34 / **68.15** / 86.01 | 40.14 / **41.64** / 51.74 | 1.66x (not assessed) | 1.74x (not assessed) | 1.18x (not assessed) | native |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 53.17 / **81.37** / 84.62 | 28.58 / **42.79** / 45.21 | 1.87x (not assessed) | 3.77x (not assessed) | 4.01x (not assessed) | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 43.42 / **47.51** / 68.07 | 6.29 / **6.85** / 9.53 | 6.94x (not assessed) | 7.59x (not assessed) | 2.50x (not assessed) | native |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 128.82 / **190.58** / 195.32 | 34.86 / **50.67** / 50.76 | 3.76x (not assessed) | 8.15x (not assessed) | 6.01x (not assessed) | native |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| schollz/croc | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 98.02 / **149.91** / 155.91 | 5.31 / **7.46** / 8.16 | 19.11x (not assessed) | 21.71x (not assessed) | 10.46x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 9V74 80-Core Processor | 3/3 | 25.10 / **25.68** / 32.44 | 4.95 / **5.17** / 6.42 | 5.05x (not assessed) | 7.12x (not assessed) | 1.97x (not assessed) | native |
| go-gorm/gorm | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 33.63 / **39.02** / 52.27 | 24.94 / **29.62** / 38.42 | 1.35x (not assessed) | 2.08x (not assessed) | 1.45x (not assessed) | native |
| evanw/esbuild | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 18.50 / **27.69** / 28.58 | 2.66 / **4.08** / 4.80 | 6.79x (not assessed) | 7.15x (not assessed) | 2.01x (not assessed) | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 28.76 / **41.77** / 45.56 | 4.07 / **6.45** / 7.37 | 6.48x (not assessed) | 7.48x (not assessed) | 2.50x (not assessed) | native |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 28.48 / **46.08** / 48.58 | 3.84 / **5.78** / 6.24 | 7.42x (not assessed) | 8.81x (not assessed) | 3.62x (not assessed) | native |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 8.31 / **8.34** / 12.73 | 1.38 / **1.42** / 2.10 | 6.02x (not assessed) | 6.56x (not assessed) | 2.74x (not assessed) | native |
| iawia002/lux | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| abiosoft/colima | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 15.35 / **20.85** / 21.70 | 2.46 / **3.27** / 3.37 | 6.38x (not assessed) | 6.75x (not assessed) | 2.72x (not assessed) | native |
| labstack/echo | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 16.66 / **23.87** / 25.79 | 2.73 / **3.77** / 4.05 | 6.33x (not assessed) | 7.26x (not assessed) | 2.21x (not assessed) | native |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 35.72 / **36.45** / 47.15 | 4.13 / **4.20** / 5.40 | 8.73x (not assessed) | 8.92x (not assessed) | 4.81x (not assessed) | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 19.03 / **19.38** / 24.81 | 3.07 / **3.16** / 3.89 | 6.31x (not assessed) | 6.37x (not assessed) | 2.32x (not assessed) | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 10.53 / **12.18** / 15.54 | 7.65 / **8.83** / 11.34 | 1.38x (not assessed) | 1.50x (not assessed) | 0.96x (not assessed) | native |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-playground/validator | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 15.48 / **15.89** / 21.49 | 2.57 / **2.72** / 3.06 | 6.18x (not assessed) | 7.92x (not assessed) | 2.36x (not assessed) | native |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| glanceapp/glance | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 19.85 / **20.90** / 23.45 | 4.18 / **4.50** / 5.57 | 4.64x (not assessed) | 6.03x (not assessed) | 1.92x (not assessed) | native |
| spf13/viper | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 18.44 / **23.07** / 25.53 | 3.15 / **4.11** / 4.87 | 5.61x (not assessed) | 6.19x (not assessed) | 2.25x (not assessed) | native |
| avelino/awesome-go | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 13.79 / **13.90** / 16.22 | 1.98 / **1.99** / 2.31 | 7.02x (not assessed) | 7.46x (not assessed) | 2.68x (not assessed) | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 11.21 / **15.23** / 15.99 | 1.91 / **2.56** / 3.11 | 5.87x (not assessed) | 6.45x (not assessed) | 2.25x (not assessed) | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 8.34 / **12.12** / 12.45 | 1.78 / **2.31** / 2.42 | 5.14x (not assessed) | 5.69x (not assessed) | 2.03x (not assessed) | native |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 11.59 / **14.19** / 16.68 | 1.64 / **2.00** / 2.36 | 7.07x (not assessed) | 9.42x (not assessed) | 13.25x (not assessed) | native |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.35 / **2.67** / 3.29 | 1.25 / **1.26** / 1.36 | 2.14x (not assessed) | 2.26x (not assessed) | 2.47x (not assessed) | native |
| tailscale/tailscale | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.67 / **3.70** / 4.79 | 1.47 / **1.78** / 1.81 | 2.04x (not assessed) | 2.08x (not assessed) | 0.88x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 27.41 / **32.68** / 35.62 | 7.13 / **8.57** / 9.05 | 3.84x (not assessed) | 3.50x (not assessed) | 10.07x (not assessed) | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 27.65 / **36.09** / 41.99 | 7.54 / **8.68** / 10.06 | 4.16x (not assessed) | 4.68x (not assessed) | 2.79x (not assessed) | native |
| istio/istio | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 4.42 / **7.05** / 9.04 | 1.52 / **2.02** / 2.52 | 2.91x (not assessed) | 3.64x (not assessed) | 3.42x (not assessed) | native |
| k3s-io/k3s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 4.98 / **5.14** / 6.67 | 1.86 / **2.12** / 2.43 | 2.68x (not assessed) | 4.01x (not assessed) | 3.76x (not assessed) | native |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 12.74 / **13.87** / 16.67 | 5.15 / **5.32** / 6.61 | 2.52x (not assessed) | 2.66x (not assessed) | 2.85x (not assessed) | native |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 12.01 / **12.06** / 15.78 | 2.13 / **2.15** / 2.67 | 5.64x (not assessed) | 9.40x (not assessed) | 7.80x (not assessed) | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.78 / **3.34** / 3.42 | 1.80 / **2.19** / 2.22 | 1.54x (not assessed) | 1.78x (not assessed) | 0.63x (not assessed) | native |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 74.69 / **76.83** / 102.76 | 18.65 / **20.04** / 20.79 | 4.00x (not assessed) | 2.74x (not assessed) | 1.93x (not assessed) | native |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 28.15 / **30.89** / 33.86 | 11.20 / **12.18** / 12.52 | 2.51x (not assessed) | 2.26x (not assessed) | 1.92x (not assessed) | native |
| router-for-me/CLIProxyAPI | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 27.66 / **34.25** / 35.85 | 13.52 / **16.54** / 17.06 | 2.07x (not assessed) | 2.02x (not assessed) | 1.84x (not assessed) | native |
| hashicorp/consul | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.97 / **3.60** / 3.75 | 1.37 / **1.67** / 1.83 | 2.16x (not assessed) | 3.10x (not assessed) | 1.68x (not assessed) | native |
| hashicorp/terraform | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 4.76 / **6.21** / 6.43 | 1.32 / **1.88** / 1.92 | 3.42x (not assessed) | 5.03x (not assessed) | 3.75x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.45 / **1.85** / 1.96 | 0.89 / **1.11** / 1.12 | 1.67x (not assessed) | 2.25x (not assessed) | 0.68x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.76 / **1.14** / 1.15 | 0.54 / **0.90** / 0.94 | 1.28x (not assessed) | 1.61x (not assessed) | 1.02x (not assessed) | native |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| jesseduffield/lazygit | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 7.29 / **7.81** / 9.13 | 2.17 / **2.30** / 2.61 | 3.40x (not assessed) | 3.38x (not assessed) | 2.06x (not assessed) | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.05 / **2.36** / 3.04 | 0.66 / **0.80** / 1.00 | 3.04x (not assessed) | 4.20x (not assessed) | 4.64x (not assessed) | native |
| rclone/rclone | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 6.21 / **7.00** / 10.11 | 1.57 / **1.75** / 2.40 | 4.00x (not assessed) | 5.91x (not assessed) | 4.27x (not assessed) | native |
| ollama/ollama | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 9.64 / **11.60** / 13.67 | 0.75 / **1.01** / 1.01 | 12.85x (not assessed) | 20.01x (not assessed) | 9.47x (not assessed) | native |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 3.18 / **3.45** / 5.31 | 0.78 / **0.88** / 1.25 | 4.08x (not assessed) | 6.86x (not assessed) | 3.73x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 5.82 / **7.40** / 8.63 | 1.97 / **2.48** / 2.79 | 2.98x (not assessed) | 4.15x (not assessed) | 3.37x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.67 / **0.69** / 0.92 | 0.37 / **0.40** / 0.42 | 1.86x (not assessed) | 2.54x (not assessed) | 1.89x (not assessed) | native |
| authelia/authelia | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 9.43 / **10.08** / 15.63 | 4.56 / **4.86** / 7.61 | 2.07x (not assessed) | 2.07x (not assessed) | 1.30x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.49 / **3.92** / 5.51 | 1.75 / **2.04** / 2.64 | 1.99x (not assessed) | 1.92x (not assessed) | 1.53x (not assessed) | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 2.32 / **3.88** / 3.94 | 0.74 / **1.09** / 1.11 | 3.50x (not assessed) | 5.07x (not assessed) | 5.68x (not assessed) | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.24 / **1.27** / 2.07 | 0.54 / **0.59** / 0.81 | 2.30x (not assessed) | 3.36x (not assessed) | 2.37x (not assessed) | native |
| grafana/k6 | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.56 / **1.92** / 2.44 | 0.81 / **1.04** / 1.24 | 1.93x (not assessed) | 2.66x (not assessed) | 3.75x (not assessed) | native |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 8.58 / **9.01** / 11.99 | 1.19 / **1.23** / 1.58 | 7.57x (not assessed) | 12.70x (not assessed) | 8.25x (not assessed) | native |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 9.13 / **9.39** / 12.45 | 1.98 / **2.18** / 2.76 | 4.51x (not assessed) | 5.87x (not assessed) | 2.51x (not assessed) | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 7.11 / **9.50** / 9.86 | 0.67 / **0.91** / 1.10 | 10.44x (not assessed) | 15.89x (not assessed) | 9.89x (not assessed) | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.13 / **1.65** / 1.90 | 0.61 / **0.79** / 1.02 | 1.86x (not assessed) | 2.08x (not assessed) | 1.98x (not assessed) | native |
| alibaba/open-code-review | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.73 / **2.19** / 2.71 | 0.87 / **1.14** / 1.58 | 1.92x (not assessed) | 2.52x (not assessed) | 2.01x (not assessed) | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 7.92 / **10.21** / 10.22 | 2.99 / **3.92** / 4.20 | 2.60x (not assessed) | 2.79x (not assessed) | 1.93x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 2.68 / **3.65** / 4.29 | 0.86 / **1.19** / 1.34 | 3.12x (not assessed) | 3.72x (not assessed) | 2.17x (not assessed) | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 9.67 / **12.72** / 12.76 | 2.53 / **3.31** / 3.43 | 3.82x (not assessed) | 5.37x (not assessed) | 4.60x (not assessed) | native |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 3.25 / **3.69** / 4.15 | 2.10 / **2.60** / 3.00 | 1.42x (not assessed) | 2.04x (not assessed) | 2.45x (not assessed) | native |
| gogs/gogs | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 4.00 / **5.54** / 5.77 | 1.73 / **2.30** / 2.31 | 2.40x (not assessed) | 2.74x (not assessed) | 1.78x (not assessed) | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.73 / **2.03** / 2.19 | 1.02 / **1.21** / 1.36 | 1.68x (not assessed) | 2.06x (not assessed) | 0.90x (not assessed) | native |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| docker/compose | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 5.02 / **5.15** / 6.33 | 2.41 / **2.56** / 3.46 | 1.96x (not assessed) | 1.35x (not assessed) | 1.40x (not assessed) | native |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 6.69 / **8.48** / 8.77 | 2.86 / **3.72** / 3.73 | 2.34x (not assessed) | 2.69x (not assessed) | 2.54x (not assessed) | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 25.20 / **26.13** / 30.78 | 14.92 / **15.50** / 18.60 | 1.65x (not assessed) | 1.72x (not assessed) | 1.04x (not assessed) | native |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.59 / **0.91** / 0.92 | 0.34 / **0.53** / 0.59 | 1.72x (not assessed) | 2.21x (not assessed) | 1.34x (not assessed) | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.03 / **1.03** / 1.73 | 0.56 / **0.58** / 1.05 | 1.78x (not assessed) | 2.01x (not assessed) | 0.93x (not assessed) | native |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.23 / **3.43** / 3.45 | 1.14 / **1.62** / 1.63 | 2.10x (not assessed) | 2.55x (not assessed) | 2.40x (not assessed) | native |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| schollz/croc | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.76 / **1.22** / 1.27 | 0.41 / **0.63** / 0.63 | 1.94x (not assessed) | 2.60x (not assessed) | 1.37x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 9V74 80-Core Processor | 3/3 | 0.75 / **0.78** / 0.96 | 0.20 / **0.25** / 0.32 | 3.12x (not assessed) | 5.52x (not assessed) | 3.25x (not assessed) | native |
| go-gorm/gorm | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.44 / **1.67** / 2.19 | 0.80 / **0.85** / 1.24 | 1.77x (not assessed) | 1.92x (not assessed) | 1.27x (not assessed) | native |
| evanw/esbuild | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.68 / **1.01** / 1.07 | 0.21 / **0.34** / 0.35 | 3.15x (not assessed) | 3.36x (not assessed) | 1.53x (not assessed) | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.82 / **1.15** / 1.26 | 0.47 / **0.66** / 0.75 | 1.74x (not assessed) | 2.18x (not assessed) | 1.03x (not assessed) | native |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.91 / **1.46** / 1.47 | 0.26 / **0.43** / 0.48 | 3.42x (not assessed) | 5.27x (not assessed) | 4.16x (not assessed) | native |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.01 / **1.02** / 1.61 | 0.21 / **0.22** / 0.32 | 4.86x (not assessed) | 4.78x (not assessed) | 1.95x (not assessed) | native |
| iawia002/lux | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| abiosoft/colima | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.09 / **1.23** / 1.23 | 0.54 / **0.74** / 0.75 | 1.66x (not assessed) | 2.00x (not assessed) | 1.88x (not assessed) | native |
| labstack/echo | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.74 / **3.62** / 3.87 | 0.72 / **0.84** / 1.01 | 3.83x (not assessed) | 4.59x (not assessed) | 1.84x (not assessed) | native |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 3.73 / **4.23** / 5.24 | 0.83 / **0.94** / 1.08 | 4.85x (not assessed) | 5.03x (not assessed) | 2.02x (not assessed) | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.90 / **1.01** / 1.14 | 0.42 / **0.49** / 0.52 | 2.19x (not assessed) | 2.53x (not assessed) | 2.23x (not assessed) | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.38 / **2.93** / 3.68 | 0.49 / **0.54** / 0.68 | 5.41x (not assessed) | 6.65x (not assessed) | 2.68x (not assessed) | native |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-playground/validator | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 3.56 / **3.72** / 4.65 | 0.93 / **1.13** / 1.22 | 3.81x (not assessed) | 3.79x (not assessed) | 1.71x (not assessed) | native |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| glanceapp/glance | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.60 / **0.73** / 0.79 | 0.30 / **0.30** / 0.35 | 2.09x (not assessed) | 2.51x (not assessed) | 1.79x (not assessed) | native |
| spf13/viper | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.48 / **2.89** / 3.10 | 1.22 / **1.53** / 1.74 | 1.89x (not assessed) | 2.63x (not assessed) | 1.59x (not assessed) | native |
| avelino/awesome-go | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.35 / **0.37** / 0.48 | 0.13 / **0.13** / 0.15 | 2.85x (not assessed) | 3.96x (not assessed) | 2.28x (not assessed) | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.35 / **0.47** / 0.52 | 0.13 / **0.19** / 0.19 | 2.69x (not assessed) | 3.24x (not assessed) | 2.01x (not assessed) | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.32 / **0.49** / 0.49 | 0.10 / **0.16** / 0.17 | 3.06x (not assessed) | 3.39x (not assessed) | 1.95x (not assessed) | native |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.26 / **2.69** / 3.23 | 0.86 / **0.96** / 1.17 | 2.76x (not assessed) | 3.04x (not assessed) | 1.16x (not assessed) | native |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.12 / **1.25** / 1.35 | 0.62 / **0.68** / 0.68 | 1.84x (not assessed) | 2.06x (not assessed) | 0.96x (not assessed) | native |
| tailscale/tailscale | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.91 / **2.15** / 2.33 | 0.91 / **1.16** / 1.18 | 1.97x (not assessed) | 2.30x (not assessed) | 1.31x (not assessed) | native |
| kubernetes/kubernetes | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 5.08 / **6.03** / 6.20 | 3.07 / **3.90** / 4.03 | 1.55x (not assessed) | 1.80x (not assessed) | 0.88x (not assessed) | native |
| hashicorp/vault | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.68 / **3.36** / 4.12 | 1.17 / **1.51** / 1.76 | 2.29x (not assessed) | 2.93x (not assessed) | 1.18x (not assessed) | native |
| istio/istio | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.08 / **2.59** / 3.33 | 0.93 / **1.31** / 1.61 | 2.07x (not assessed) | 2.48x (not assessed) | 1.17x (not assessed) | native |
| k3s-io/k3s | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.95 / **2.15** / 2.64 | 0.88 / **1.07** / 1.22 | 2.16x (not assessed) | 2.74x (not assessed) | 1.38x (not assessed) | native |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.53 / **1.60** / 2.18 | 1.44 / **1.46** / 1.96 | 1.11x (not assessed) | 1.24x (not assessed) | 0.78x (not assessed) | native |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.20 / **2.35** / 2.90 | 1.68 / **1.74** / 2.21 | 1.31x (not assessed) | 1.88x (not assessed) | 0.76x (not assessed) | native |
| go-gitea/gitea | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.47 / **2.92** / 2.97 | 1.52 / **1.74** / 1.83 | 1.62x (not assessed) | 1.94x (not assessed) | 0.85x (not assessed) | native |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.51 / **1.71** / 1.95 | 0.67 / **0.73** / 0.82 | 2.34x (not assessed) | 2.87x (not assessed) | 1.19x (not assessed) | native |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.53 / **1.62** / 1.75 | 0.58 / **0.61** / 0.63 | 2.64x (not assessed) | 2.92x (not assessed) | 0.89x (not assessed) | native |
| router-for-me/CLIProxyAPI | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.98 / **2.49** / 2.58 | 1.18 / **1.50** / 1.51 | 1.68x (not assessed) | 1.90x (not assessed) | 0.75x (not assessed) | native |
| hashicorp/consul | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.91 / **2.46** / 2.49 | 0.98 / **1.17** / 1.23 | 2.02x (not assessed) | 2.59x (not assessed) | 1.16x (not assessed) | native |
| hashicorp/terraform | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.76 / **2.32** / 2.34 | 0.96 / **1.29** / 1.35 | 1.81x (not assessed) | 2.24x (not assessed) | 0.60x (not assessed) | native |
| opentofu/opentofu | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.42 / **1.80** / 1.91 | 0.90 / **1.09** / 1.09 | 1.65x (not assessed) | 2.23x (not assessed) | 0.64x (not assessed) | native |
| halfrost/LeetCode-Go | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.71 / **1.05** / 1.12 | 0.49 / **0.80** / 0.84 | 1.33x (not assessed) | 1.76x (not assessed) | 1.15x (not assessed) | native |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| jesseduffield/lazygit | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.46 / **0.49** / 0.60 | 0.23 / **0.24** / 0.34 | 2.00x (not assessed) | 2.15x (not assessed) | 1.43x (not assessed) | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.83 / **0.85** / 1.06 | 0.38 / **0.51** / 0.63 | 1.68x (not assessed) | 1.92x (not assessed) | 1.30x (not assessed) | native |
| rclone/rclone | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.37 / **1.52** / 2.09 | 1.23 / **1.36** / 1.92 | 1.11x (not assessed) | 1.29x (not assessed) | 0.67x (not assessed) | native |
| ollama/ollama | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.69 / **0.84** / 0.95 | 0.53 / **0.69** / 0.70 | 1.30x (not assessed) | 1.49x (not assessed) | 0.79x (not assessed) | native |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 1.08 / **1.18** / 1.77 | 0.64 / **0.73** / 1.07 | 1.65x (not assessed) | 2.09x (not assessed) | 1.19x (not assessed) | native |
| projectdiscovery/nuclei | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.51 / **1.83** / 2.03 | 0.73 / **0.84** / 0.90 | 2.18x (not assessed) | 2.82x (not assessed) | 1.31x (not assessed) | native |
| etcd-io/etcd | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.44 / **0.44** / 0.55 | 0.19 / **0.20** / 0.20 | 2.32x (not assessed) | 2.76x (not assessed) | 1.49x (not assessed) | native |
| authelia/authelia | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.97 / **1.06** / 1.67 | 0.45 / **0.46** / 0.87 | 2.16x (not assessed) | 2.14x (not assessed) | 1.10x (not assessed) | native |
| XTLS/Xray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.76 / **0.87** / 1.09 | 0.40 / **0.51** / 0.65 | 1.71x (not assessed) | 1.83x (not assessed) | 1.10x (not assessed) | native |
| zeromicro/go-zero | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.72 / **1.13** / 1.17 | 0.31 / **0.47** / 0.47 | 2.40x (not assessed) | 3.01x (not assessed) | 1.29x (not assessed) | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.69 / **0.73** / 1.07 | 0.29 / **0.29** / 0.44 | 2.43x (not assessed) | 3.04x (not assessed) | 1.31x (not assessed) | native |
| grafana/k6 | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.64 / **0.78** / 1.01 | 0.54 / **0.65** / 0.85 | 1.19x (not assessed) | 1.26x (not assessed) | 1.03x (not assessed) | native |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.38 / **1.39** / 1.76 | 0.85 / **0.86** / 1.16 | 1.62x (not assessed) | 2.13x (not assessed) | 1.00x (not assessed) | native |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.43 / **1.52** / 1.99 | 0.74 / **0.77** / 1.00 | 1.97x (not assessed) | 2.42x (not assessed) | 0.97x (not assessed) | native |
| vxcontrol/pentagi | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.87 / **1.29** / 1.32 | 0.46 / **0.64** / 0.66 | 2.00x (not assessed) | 2.51x (not assessed) | 0.99x (not assessed) | native |
| v2ray/v2ray-core | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.42 / **0.54** / 0.69 | 0.24 / **0.33** / 0.42 | 1.64x (not assessed) | 1.94x (not assessed) | 1.49x (not assessed) | native |
| alibaba/open-code-review | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.56 / **0.69** / 0.86 | 0.20 / **0.27** / 0.34 | 2.56x (not assessed) | 3.06x (not assessed) | 1.25x (not assessed) | native |
| usememos/memos | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.10 / **1.43** / 1.44 | 0.62 / **0.74** / 0.78 | 1.85x (not assessed) | 2.48x (not assessed) | 0.84x (not assessed) | native |
| restic/restic | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.64 / **0.86** / 0.94 | 0.27 / **0.39** / 0.41 | 2.29x (not assessed) | 2.64x (not assessed) | 1.25x (not assessed) | native |
| helm/helm | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.22 / **1.48** / 1.53 | 0.69 / **0.88** / 0.98 | 1.74x (not assessed) | 2.23x (not assessed) | 0.83x (not assessed) | native |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.52 / **1.91** / 2.14 | 0.70 / **1.00** / 1.00 | 2.14x (not assessed) | 2.90x (not assessed) | 1.27x (not assessed) | native |
| gogs/gogs | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.73 / **1.01** / 1.04 | 0.23 / **0.31** / 0.32 | 3.25x (not assessed) | 4.17x (not assessed) | 1.22x (not assessed) | native |
| juanfont/headscale | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.40 / **1.64** / 1.77 | 0.71 / **0.82** / 0.95 | 1.97x (not assessed) | 2.23x (not assessed) | 0.77x (not assessed) | native |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| docker/compose | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.81 / **0.82** / 1.01 | 0.44 / **0.56** / 0.60 | 1.68x (not assessed) | 1.61x (not assessed) | 0.92x (not assessed) | native |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.61 / **0.82** / 0.88 | 0.27 / **0.39** / 0.40 | 2.20x (not assessed) | 2.58x (not assessed) | 1.05x (not assessed) | native |
| gofiber/fiber | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.13 / **1.14** / 1.36 | 0.81 / **0.82** / 1.02 | 1.38x (not assessed) | 1.24x (not assessed) | 0.50x (not assessed) | native |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.45 / **0.67** / 0.68 | 0.22 / **0.35** / 0.36 | 1.94x (not assessed) | 2.36x (not assessed) | 1.44x (not assessed) | native |
| github/github-mcp-server | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.68 / **0.70** / 1.22 | 0.19 / **0.19** / 0.34 | 3.59x (not assessed) | 3.85x (not assessed) | 1.78x (not assessed) | native |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.65 / **0.98** / 1.03 | 0.34 / **0.49** / 0.60 | 1.91x (not assessed) | 2.63x (not assessed) | 1.29x (not assessed) | native |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| schollz/croc | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3/3 | 0.49 / **0.80** / 0.82 | 0.20 / **0.31** / 0.31 | 2.58x (not assessed) | 3.06x (not assessed) | 1.27x (not assessed) | native |
| gitleaks/gitleaks | AMD EPYC 9V74 80-Core Processor | 3/3 | 0.39 / **0.41** / 0.49 | 0.13 / **0.16** / 0.21 | 2.44x (not assessed) | 3.71x (not assessed) | 1.90x (not assessed) | native |
| go-gorm/gorm | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.45 / **0.53** / 0.71 | 0.12 / **0.12** / 0.19 | 3.75x (not assessed) | 3.88x (not assessed) | 2.64x (not assessed) | native |
| evanw/esbuild | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.38 / **0.56** / 0.56 | 0.10 / **0.16** / 0.17 | 3.50x (not assessed) | 4.36x (not assessed) | 1.67x (not assessed) | native |
| nektos/act | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.56 / **0.83** / 0.90 | 0.36 / **0.49** / 0.58 | 1.56x (not assessed) | 2.05x (not assessed) | 0.85x (not assessed) | native |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.39 / **0.60** / 0.64 | 0.15 / **0.22** / 0.25 | 2.60x (not assessed) | 3.34x (not assessed) | 1.44x (not assessed) | native |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.19 / **0.20** / 0.29 | 0.06 / **0.07** / 0.10 | 2.90x (not assessed) | 3.27x (not assessed) | 2.20x (not assessed) | native |
| iawia002/lux | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| abiosoft/colima | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.55 / **0.76** / 0.76 | 0.10 / **0.14** / 0.14 | 5.43x (not assessed) | 6.26x (not assessed) | 2.62x (not assessed) | native |
| labstack/echo | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.28 / **0.37** / 0.41 | 0.10 / **0.13** / 0.15 | 2.80x (not assessed) | 3.50x (not assessed) | 1.97x (not assessed) | native |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.37 / **0.44** / 0.49 | 0.21 / **0.22** / 0.30 | 1.76x (not assessed) | 1.88x (not assessed) | 0.99x (not assessed) | native |
| micro-editor/micro | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.37 / **0.40** / 0.44 | 0.11 / **0.11** / 0.14 | 3.36x (not assessed) | 4.21x (not assessed) | 2.07x (not assessed) | native |
| junegunn/fzf | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.24 / **0.36** / 0.42 | 0.12 / **0.13** / 0.18 | 2.00x (not assessed) | 2.32x (not assessed) | 2.12x (not assessed) | native |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-playground/validator | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.32 / **0.32** / 0.42 | 0.12 / **0.14** / 0.16 | 2.62x (not assessed) | 3.00x (not assessed) | 1.66x (not assessed) | native |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| glanceapp/glance | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.27 / **0.31** / 0.32 | 0.07 / **0.08** / 0.10 | 3.86x (not assessed) | 4.06x (not assessed) | 2.14x (not assessed) | native |
| spf13/viper | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.58 / **0.71** / 0.74 | 0.39 / **0.47** / 0.58 | 1.49x (not assessed) | 1.93x (not assessed) | 0.88x (not assessed) | native |
| avelino/awesome-go | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.23 / **0.25** / 0.27 | 0.07 / **0.07** / 0.09 | 3.29x (not assessed) | 3.53x (not assessed) | 2.19x (not assessed) | native |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.21 / **0.30** / 0.30 | 0.06 / **0.07** / 0.08 | 3.75x (not assessed) | 5.07x (not assessed) | 2.72x (not assessed) | native |
| FiloSottile/mkcert | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.19 / **0.28** / 0.33 | 0.05 / **0.08** / 0.09 | 3.80x (not assessed) | 3.53x (not assessed) | 2.25x (not assessed) | native |

## Not comparable repositories (32)

| Repository | Kind | Reason |
| --- | --- | --- |
| cockroachdb/cockroach | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| milvus-io/milvus | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| yetone/magpie | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | same-work | parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | same-work | parity verdict is known |
| infiniflow/ragflow | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| photoprism/photoprism | same-work | acceptance reported typecheck diagnostics on golangci (3) |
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
| TheAlgorithms/Go | missing | missing records (golangci=0, vxc=0) |
| wailsapp/wails | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| fatedier/frp | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| binwiederhier/ntfy | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| segmentio/kafka-go | missing | missing records (golangci=0, vxc=0) |
| IceWhaleTech/CasaOS | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| robertkrimen/otto | missing | missing records (golangci=0, vxc=0) |
| iawia002/lux | missing | missing records (golangci=0, vxc=0) |
| chubin/wttr.in | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| jesseduffield/lazydocker | missing | missing records (golangci=0, vxc=0) |
| ehang-io/nps | same-work | acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | missing | missing records (golangci=0, vxc=0) |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

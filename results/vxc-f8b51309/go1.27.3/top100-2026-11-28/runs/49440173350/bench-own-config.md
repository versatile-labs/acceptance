# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-f8b51309` (vxc `f8b513090e29`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/49440173350
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/49431022517
- **Runner label:** `ubuntu-26.04` | **Total jobs collected:** 364 | **Global modal CPU:** `AMD EPYC 9V74 80-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V74 80-Core Processor | 4 | 87 | 15983 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 78 | 15700 / 15700 |
| AMD EPYC 9V45 96-Core Processor | 4 | 72 | 15983 / 15983 |
| AMD EPYC 7763 64-Core Processor | 4 | 54 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 40 | 15982 / 15982 |
| Intel(R) Xeon(R) 6973P-C | 4 | 25 | 15982 / 15982 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 4 | 8 | 15982 / 15982 |

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | golangci | cold | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.003x (0.923..1.003) | 1.004x (0.924..1.004) | 0.977x (0.962..1.034) |
| gohugoio/hugo | golangci | edit | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 0.832x (0.832..0.960) | 0.987x (0.929..0.987) | 1.026x (0.989..1.026) |
| gohugoio/hugo | golangci | noop | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3 | 1.008x (0.904..1.008) | 0.994x (0.928..0.994) | 0.982x (0.979..0.998) |
| gohugoio/hugo | vxc | cold | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 1.048x (0.994..1.048) | 1.016x (1.004..1.028) | 0.981x (0.970..0.997) |
| gohugoio/hugo | vxc | edit | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 1.020x (1.017..1.032) | 1.013x (1.004..1.031) | 0.936x (0.848..1.118) |
| gohugoio/hugo | vxc | noop | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 1.021x (1.016..1.022) | 1.027x (1.014..1.027) | 0.983x (0.950..1.016) |
| spf13/cobra | golangci | cold | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3 | 0.983x (0.983..1.036) | 0.990x (0.990..0.998) | 1.027x (0.964..1.040) |
| spf13/cobra | golangci | edit | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3 | 0.985x (0.985..1.014) | 0.990x (0.970..1.003) | 0.965x (0.910..0.994) |
| spf13/cobra | golangci | noop | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3 | 1.024x (1.000..1.024) | 1.012x (1.000..1.024) | 0.998x (0.977..1.028) |
| spf13/cobra | vxc | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3 | 0.984x (0.984..1.029) | 1.010x (1.008..1.013) | 1.003x (1.003..1.029) |
| spf13/cobra | vxc | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3 | 1.000x (1.000..1.250) | 1.000x (1.000..1.027) | 0.969x (0.952..0.989) |
| spf13/cobra | vxc | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor | 3 | 1.000x (1.000..1.333) | 0.923x (0.923..1.053) | 0.973x (0.964..1.042) |

- 4 vCPU · ubuntu-26.04 · native · cold/cpu · ±8.2% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · cold/mem · ±5.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · cold/wall · ±8.3% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/cpu · ±7.6% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/mem · ±17.9% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/wall · ±25.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/cpu · ±8.3% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/mem · ±5.2% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/wall · ±33.3% (6/6 pairs)

## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **19 / 100** (not comparable: 81 — tool failed: 0, same-work: 27, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 42, missing: 12). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **7.73x** | 7.83x | 2.14x / 43.00x | 15 | 0 | 0 | 4 |
| cold | cpu | **8.40x** | 9.45x | 3.56x / 46.97x | 15 | 0 | 0 | 4 |
| cold | mem | **3.86x** | 3.95x | 2.04x / 13.62x | 15 | 0 | 0 | 4 |
| edit | wall | **3.27x** | 3.31x | 1.25x / 12.19x | 14 | 1 | 0 | 4 |
| edit | cpu | **3.58x** | 4.04x | 1.66x / 19.27x | 15 | 0 | 0 | 4 |
| edit | mem | **2.63x** | 2.84x | 1.12x / 10.55x | 14 | 1 | 0 | 4 |
| noop | wall | **2.31x** | 2.47x | 1.26x / 7.00x | 12 | 1 | 0 | 6 |
| noop | cpu | **3.07x** | 2.87x | 1.44x / 7.00x | 15 | 0 | 0 | 4 |
| noop | mem | **1.35x** | 1.35x | 0.62x / 3.43x | 11 | 1 | 2 | 5 |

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
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 802.01 / **930.84** / 1002.77 | 19.07 / **21.00** / 23.32 | 43.00x | 46.97x | 13.62x | native |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/vault | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 342.96 / **358.25** / 384.28 | 27.42 / **31.05** / 37.27 | 12.38x (not assessed) | 15.20x (not assessed) | 3.93x (not assessed) | native |
| istio/istio | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 132.80 / **135.96** / 189.38 | 17.06 / **17.59** / 24.92 | 7.73x | 8.34x | 2.50x | native |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/terraform | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 184.21 / **184.45** / 264.86 | 16.43 / **18.15** / 23.66 | 11.19x (not assessed) | 12.33x (not assessed) | 5.16x (not assessed) | native |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| halfrost/LeetCode-Go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 27.82 / **28.92** / 41.86 | 3.38 / **3.57** / 5.43 | 7.79x | 9.23x | 3.72x | native |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| jesseduffield/lazygit | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 41.87 / **58.00** / 58.81 | 5.01 / **6.61** / 6.67 | 8.70x | 9.07x | 5.04x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| rclone/rclone | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 118.48 / **129.57** / 139.62 | 16.58 / **17.74** / 18.99 | 7.30x | 8.17x | 6.07x | native |
| ollama/ollama | AMD EPYC 9V45 96-Core Processor | 3/3 | 79.23 / **92.76** / 95.56 | 36.93 / **43.43** / 46.72 | 2.14x | 3.56x | 2.59x | native |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| etcd-io/etcd | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| authelia/authelia | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 146.69 / **156.65** / 187.92 | 43.52 / **46.03** / 54.12 | 3.40x (not assessed) | 6.13x (not assessed) | 2.62x (not assessed) | native |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 90.82 / **110.51** / 133.46 | 6.66 / **8.23** / 10.31 | 13.43x | 14.36x | 5.71x | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 59.05 / **82.39** / 90.99 | 6.64 / **8.69** / 10.03 | 9.07x (not assessed) | 9.76x (not assessed) | 3.68x (not assessed) | native |
| grafana/k6 | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| usememos/memos | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| helm/helm | Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 108.56 / **118.14** / 122.89 | 9.72 / **10.78** / 11.75 | 10.96x | 11.63x | 7.90x | native |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| docker/compose | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 45.52 / **46.61** / 69.78 | 5.98 / **6.22** / 9.41 | 7.49x | 8.24x | 3.94x | native |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 129.29 / **136.56** / 138.80 | 34.33 / **35.90** / 36.47 | 3.81x | 8.40x | 6.41x | native |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| schollz/croc | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| gitleaks/gitleaks | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 29.76 / **30.44** / 32.54 | 3.99 / **4.09** / 4.34 | 7.46x | 8.13x | 2.04x | native |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| evanw/esbuild | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 17.04 / **18.52** / 18.92 | 2.58 / **2.67** / 2.81 | 6.60x | 7.32x | 2.18x | native |
| nektos/act | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 31.77 / **32.12** / 45.30 | 3.55 / **3.84** / 5.94 | 8.36x | 9.47x | 3.86x | native |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| iawia002/lux | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| micro-editor/micro | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-playground/validator | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 10.15 / **11.36** / 12.72 | 2.04 / **2.13** / 2.23 | 5.57x | 6.67x | 2.18x | native |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 11.13 / **12.91** / 13.37 | 1.65 / **2.02** / 2.03 | 6.62x | 7.28x | 2.53x | native |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 2.41 / **2.62** / 3.56 | 1.05 / **1.21** / 1.22 | 2.30x | 2.41x | 2.44x | native |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/vault | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 25.41 / **27.84** / 28.40 | 6.47 / **6.53** / 6.87 | 4.05x (not assessed) | 4.96x (not assessed) | 2.94x (not assessed) | native |
| istio/istio | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 24.24 / **24.33** / 33.73 | 10.82 / **11.18** / 15.59 | 2.17x | 2.15x | 1.78x | native |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/terraform | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 4.13 / **4.65** / 6.71 | 1.42 / **1.48** / 1.92 | 3.27x (not assessed) | 4.64x (not assessed) | 4.01x (not assessed) | native |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| halfrost/LeetCode-Go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.86 / **1.01** / 1.41 | 0.69 / **0.86** / 1.06 | 1.25x (tie) | 1.66x | 1.12x (tie) | native |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| jesseduffield/lazygit | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 7.20 / **10.21** / 10.27 | 2.08 / **2.91** / 3.08 | 3.46x | 3.49x | 2.89x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| rclone/rclone | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 6.44 / **7.46** / 8.23 | 1.40 / **1.63** / 1.69 | 4.60x | 6.78x | 4.63x | native |
| ollama/ollama | AMD EPYC 9V45 96-Core Processor | 3/3 | 9.12 / **10.35** / 10.97 | 0.73 / **0.86** / 0.90 | 12.19x | 19.27x | 10.55x | native |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| etcd-io/etcd | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| authelia/authelia | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 11.27 / **11.76** / 14.85 | 4.47 / **5.07** / 5.91 | 2.51x (not assessed) | 2.49x (not assessed) | 1.36x (not assessed) | native |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 2.27 / **3.39** / 3.62 | 0.69 / **0.85** / 1.04 | 3.48x | 5.45x | 5.86x | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.28 / **1.75** / 1.93 | 0.55 / **0.86** / 0.87 | 2.22x (not assessed) | 3.33x (not assessed) | 2.63x (not assessed) | native |
| grafana/k6 | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| usememos/memos | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| helm/helm | Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 8.70 / **9.44** / 9.54 | 1.31 / **1.44** / 1.52 | 6.62x | 8.34x | 6.49x | native |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| docker/compose | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 5.13 / **5.15** / 7.63 | 1.52 / **1.63** / 2.33 | 3.27x | 2.07x | 2.34x | native |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.29 / **2.40** / 2.45 | 1.06 / **1.11** / 1.21 | 2.21x | 2.73x | 2.46x | native |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| schollz/croc | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| gitleaks/gitleaks | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.85 / **0.94** / 0.96 | 0.21 / **0.22** / 0.24 | 4.05x | 5.96x | 3.26x | native |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| evanw/esbuild | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.63 / **0.70** / 0.70 | 0.20 / **0.22** / 0.25 | 3.15x | 3.58x | 1.64x | native |
| nektos/act | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.00 / **1.05** / 1.45 | 0.28 / **0.32** / 0.39 | 3.57x | 5.51x | 4.13x | native |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| iawia002/lux | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| micro-editor/micro | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-playground/validator | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.53 / **1.71** / 1.92 | 0.41 / **0.48** / 0.51 | 3.73x | 4.12x | 1.39x | native |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.36 / **0.45** / 0.46 | 0.13 / **0.15** / 0.15 | 3.00x | 3.48x | 2.14x | native |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gohugoio/hugo | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 1.09 / **1.23** / 1.30 | 0.55 / **0.62** / 0.64 | 1.98x | 2.31x | 1.04x (tie) | native |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/vault | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 2.46 / **2.61** / 2.64 | 1.07 / **1.08** / 1.16 | 2.30x (not assessed) | 3.07x (not assessed) | 1.19x (not assessed) | native |
| istio/istio | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| router-for-me/CLIProxyAPI | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.63 / **1.72** / 2.41 | 0.90 / **0.97** / 1.33 | 1.81x | 1.96x | 0.65x (vxc slower) | native |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/terraform | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 1.55 / **1.60** / 2.40 | 1.02 / **1.11** / 1.31 | 1.57x (not assessed) | 2.09x (not assessed) | 0.62x (not assessed) | native |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| halfrost/LeetCode-Go | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.80 / **0.95** / 1.31 | 0.57 / **0.73** / 0.97 | 1.35x (not assessed) | 1.75x | 1.26x | native |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| jesseduffield/lazygit | INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.45 / **0.64** / 0.65 | 0.23 / **0.31** / 0.32 | 2.03x | 2.14x | 1.61x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| rclone/rclone | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3/3 | 1.43 / **1.66** / 1.77 | 1.06 / **1.25** / 1.30 | 1.35x (not assessed) | 1.50x | 0.73x (not assessed) | native |
| ollama/ollama | AMD EPYC 9V45 96-Core Processor | 3/3 | 0.68 / **0.72** / 0.78 | 0.48 / **0.60** / 0.62 | 1.26x (tie) | 1.44x | 0.86x (vxc slower) | native |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| etcd-io/etcd | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| authelia/authelia | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 1.29 / **1.35** / 1.57 | 0.57 / **0.63** / 0.73 | 2.15x (not assessed) | 2.03x (not assessed) | 1.13x (not assessed) | native |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.73 / **0.92** / 1.12 | 0.29 / **0.36** / 0.45 | 2.52x | 3.25x | 1.35x | native |
| The-Vibe-Company/quivr | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.70 / **0.98** / 1.10 | 0.26 / **0.41** / 0.45 | 2.44x (not assessed) | 3.26x (not assessed) | 1.37x (not assessed) | native |
| grafana/k6 | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| usememos/memos | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| helm/helm | Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.95 / **1.01** / 1.08 | 0.31 / **0.32** / 0.37 | 3.06x | 3.24x | 1.31x | native |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| docker/compose | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.81 / **0.83** / 1.23 | 0.23 / **0.24** / 0.38 | 3.46x | 2.74x | 1.62x | native |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.64 / **0.70** / 0.74 | 0.27 / **0.31** / 0.32 | 2.31x | 3.08x | 1.39x | native |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| schollz/croc | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| gitleaks/gitleaks | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3/3 | 0.42 / **0.43** / 0.45 | 0.12 / **0.12** / 0.15 | 3.50x | 4.26x | 2.42x | native |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| evanw/esbuild | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.34 / **0.38** / 0.39 | 0.09 / **0.10** / 0.11 | 3.55x | 4.95x | 1.94x | native |
| nektos/act | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.42 / **0.44** / 0.60 | 0.14 / **0.14** / 0.19 | 3.14x | 3.84x | 1.66x | native |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| iawia002/lux | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| micro-editor/micro | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-playground/validator | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | AMD EPYC 9V74 80-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6973P-C | 3/3 | 0.49 / **0.55** / 0.59 | 0.07 / **0.08** / 0.09 | 7.00x | 7.00x | 2.98x | native |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.22 / **0.26** / 0.28 | 0.04 / **0.05** / 0.05 | 5.50x | 6.50x | 3.43x | native |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Not comparable repositories (81)

| Repository | Kind | Reason |
| --- | --- | --- |
| pingcap/tidb | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| tailscale/tailscale | missing | missing records (golangci=0, vxc=3) |
| kubernetes/kubernetes | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| istio/istio | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| cockroachdb/cockroach | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | missing | missing records (golangci=0, vxc=3) |
| milvus-io/milvus | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| go-gitea/gitea | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| yetone/magpie | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | same-work | parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | same-work | golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings differ across runs; edit normalized diagnostics differ between tools; golangci noop findings differ across runs; noop normalized diagnostics differ between tools |
| infiniflow/ragflow | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| photoprism/photoprism | same-work | acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | same-work | acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/consul | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| opentofu/opentofu | missing | missing records (golangci=0, vxc=3) |
| goharbor/harbor | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| v2fly/v2ray-core | same-work | cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diagnostics differ between tools |
| SagerNet/sing-box | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| QuantumNous/new-api | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| projectdiscovery/nuclei | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| etcd-io/etcd | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XTLS/Xray-core | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| grafana/k6 | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| sipeed/picoclaw | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| AlistGo/alist | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| vxcontrol/pentagi | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| JuliusBrussee/caveman | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| v2ray/v2ray-core | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| usememos/memos | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| syncthing/syncthing | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| juanfont/headscale | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| TheAlgorithms/Go | missing | missing records (golangci=0, vxc=0) |
| wailsapp/wails | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gofiber/fiber | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| fatedier/frp | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| github/github-mcp-server | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| binwiederhier/ntfy | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| segmentio/kafka-go | missing | missing records (golangci=0, vxc=0) |
| schollz/croc | missing | missing records (golangci=0, vxc=3) |
| go-gorm/gorm | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| nektos/act | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| IceWhaleTech/CasaOS | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| robertkrimen/otto | missing | missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| iawia002/lux | missing | missing records (golangci=0, vxc=0) |
| abiosoft/colima | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| labstack/echo | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| chubin/wttr.in | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | missing | missing records (golangci=0, vxc=3) |
| micro-editor/micro | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | missing | missing records (golangci=0, vxc=3) |
| jesseduffield/lazydocker | missing | missing records (golangci=0, vxc=0) |
| go-playground/validator | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ehang-io/nps | same-work | acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | missing | missing records (golangci=0, vxc=0) |
| glanceapp/glance | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/viper | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| avelino/awesome-go | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| FiloSottile/mkcert | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

## vxc against stored golangci-lint lines (not same-job pairs)

golangci-lint was not run again for 48 repositories: their reference is the median of at least 3 golangci-lint lines measured earlier on the same machine (CPU model, vCPUs, RAM, cloud, GOMAXPROCS) with the same golangci-lint binary, Go and workload. Checked against golangci-lint measured live in the same jobs (run 48100731112, its own lines left out), the stored median was 2.1% off at the median and within 19% for 90% of 53 jobs, so a speedup within that margin is marked a tie; the headline above counts only same-job pairs.

Each wave is compared with the stored lines of the machine it ran on; the speedup is the median of the per-wave ratios.

| Repository | Wave: machine, cold vxc / stored golangci | Stored lines (fewest) | Cold speedup | Problem |
|---|---|---|---|---|
| FiloSottile/mkcert | 1: AMD EPYC 9V74 80-Core Processor, 1.73s / 9.50s | 3 | 5.49x | - |
| JuliusBrussee/caveman | 1: AMD EPYC 9V74 80-Core Processor, 40.90s / 63.79s<br>2: AMD EPYC 9V74 80-Core Processor, 49.88s / 63.79s | 7 | 1.42x (1.28 to 1.56) | - |
| SagerNet/sing-box | 1: Intel(R) Xeon(R) 6975P-C, 28.93s / 111.73s<br>3: AMD EPYC 7763 64-Core Processor, 47.94s / 164.79s | 3 | 3.65x (3.44 to 3.86) | - |
| Wei-Shaw/sub2api | 2: AMD EPYC 7763 64-Core Processor, 42.80s / 320.77s | 3 | 7.49x | - |
| XTLS/Xray-core | 2: AMD EPYC 7763 64-Core Processor, 51.09s / 71.07s | 3 | 1.39x | - |
| abiosoft/colima | 2: AMD EPYC 7763 64-Core Processor, 3.66s / 22.42s | 3 | 6.13x | - |
| alibaba/open-code-review | 3: AMD EPYC 9V45 96-Core Processor, 4.33s / 58.39s | 3 | 13.48x | - |
| aquasecurity/trivy | 1: AMD EPYC 9V45 96-Core Processor, 34.69s / 238.61s | 4 | 6.88x | - |
| avelino/awesome-go | 1: AMD EPYC 9V74 80-Core Processor, 2.45s / 16.75s<br>2: AMD EPYC 9V74 80-Core Processor, 2.30s / 16.75s | 6 | 7.06x (6.84 to 7.28) | - |
| beego/beego | 3: AMD EPYC 7763 64-Core Processor, 42.17s / 84.76s | 3 | 2.01x | - |
| caddyserver/caddy | 3: AMD EPYC 7763 64-Core Processor, 10.53s / 85.70s | 4 | 8.14x | - |
| charmbracelet/bubbletea | 1: AMD EPYC 7763 64-Core Processor, 2.15s / 12.73s | 3 | 5.92x | - |
| cli/cli | 2: AMD EPYC 7763 64-Core Processor, 8.92s / 88.04s<br>3: Intel(R) Xeon(R) 6973P-C, 6.09s / 61.48s | 3 | 9.98x (9.87 to 10.1) | - |
| derailed/k9s | 1: AMD EPYC 9V74 80-Core Processor, 34.86s / 184.47s<br>3: AMD EPYC 9V74 80-Core Processor, 26.89s / 184.47s | 4 | 6.08x (5.29 to 6.86) | - |
| etcd-io/etcd | 1: AMD EPYC 9V74 80-Core Processor, 4.01s / 37.00s<br>3: AMD EPYC 9V74 80-Core Processor, 3.92s / 37.00s | 4 | 9.33x (9.23 to 9.44) | - |
| ethereum/go-ethereum | 2: AMD EPYC 7763 64-Core Processor, 66.53s / 188.76s<br>3: AMD EPYC 9V74 80-Core Processor, 51.16s / 146.97s | 4 | 2.85x (2.84 to 2.87) | - |
| gin-gonic/gin | 1: AMD EPYC 9V74 80-Core Processor, 4.45s / 36.45s<br>2: AMD EPYC 7763 64-Core Processor, 5.41s / 44.57s<br>3: AMD EPYC 9V74 80-Core Processor, 3.98s / 36.45s | 3 | 8.24x (8.19 to 9.16) | - |
| github/github-mcp-server | 2: AMD EPYC 9V74 80-Core Processor, 7.00s / 52.67s | 3 | 7.52x | - |
| glanceapp/glance | 1: AMD EPYC 9V74 80-Core Processor, 3.61s / 23.45s<br>2: AMD EPYC 9V74 80-Core Processor, 4.19s / 23.45s | 5 | 6.05x (5.6 to 6.5) | - |
| go-gitea/gitea | 1: AMD EPYC 7763 64-Core Processor, 34.63s / 308.78s<br>3: Intel(R) Xeon(R) 6975P-C, 23.00s / 211.38s | 3 | 9.05x (8.92 to 9.19) | - |
| go-gorm/gorm | 2: AMD EPYC 9V74 80-Core Processor, 33.65s / 44.97s | 6 | 1.34x | - |
| go-playground/validator | 1: AMD EPYC 7763 64-Core Processor, 3.05s / 20.38s | 6 | 6.68x | - |
| gofiber/fiber | 1: AMD EPYC 9V74 80-Core Processor, 35.88s / 68.15s | 3 | 1.9x | - |
| gogs/gogs | 2: AMD EPYC 7763 64-Core Processor, 11.91s / 102.04s | 3 | 8.57x | - |
| grafana/k6 | 1: AMD EPYC 7763 64-Core Processor, 67.70s / 94.61s<br>3: AMD EPYC 9V74 80-Core Processor, 51.41s / 70.31s | 3 | 1.38x (1.37 to 1.4) | - |
| hashicorp/consul | 1: AMD EPYC 9V45 96-Core Processor, 17.10s / 219.69s | 4 | 12.85x | - |
| istio/istio | 3: AMD EPYC 7763 64-Core Processor, 25.88s / 650.23s | 3 | 25.12x | - |
| juanfont/headscale | 1: AMD EPYC 9V74 80-Core Processor, 16.02s / 147.81s | 3 | 9.23x | - |
| junegunn/fzf | 1: Intel(R) Xeon(R) 6975P-C, 7.63s / 10.66s<br>2: AMD EPYC 7763 64-Core Processor, 12.59s / 15.89s<br>3: Intel(R) Xeon(R) 6975P-C, 7.56s / 10.66s | 3 | 1.4x (1.26 to 1.41) | - |
| k3s-io/k3s | 3: INTEL(R) XEON(R) PLATINUM 8573C, 62.44s / 372.45s | 4 | 5.96x | - |
| kubernetes/kubernetes | 3: AMD EPYC 9V74 80-Core Processor, 36.75s / 687.20s | 4 | 18.7x | - |
| kubernetes/minikube | 1: AMD EPYC 9V45 96-Core Processor, 13.46s / 124.96s<br>3: AMD EPYC 7763 64-Core Processor, 21.50s / 206.31s | 3 | 9.44x (9.28 to 9.6) | - |
| labstack/echo | 1: AMD EPYC 9V74 80-Core Processor, 3.42s / 19.41s | 3 | 5.68x | - |
| micro-editor/micro | 1: AMD EPYC 9V74 80-Core Processor, 2.85s / 19.24s<br>2: AMD EPYC 9V74 80-Core Processor, 2.93s / 19.24s | 4 | 6.66x (6.57 to 6.75) | - |
| moby/moby | 1: AMD EPYC 7763 64-Core Processor, 25.64s / 213.18s<br>2: AMD EPYC 7763 64-Core Processor, 27.62s / 213.18s<br>3: Intel(R) Xeon(R) 6975P-C, 18.11s / 138.74s | 3 | 7.72x (7.66 to 8.31) | - |
| multica-ai/multica | 1: AMD EPYC 7763 64-Core Processor, 23.77s / 226.02s | 3 | 9.51x | - |
| nektos/act | 2: AMD EPYC 7763 64-Core Processor, 5.51s / 45.81s | 3 | 8.31x | - |
| opentofu/opentofu | 1: AMD EPYC 9V74 80-Core Processor, 15.00s / 187.70s<br>2: AMD EPYC 9V74 80-Core Processor, 15.18s / 187.70s<br>3: AMD EPYC 9V74 80-Core Processor, 17.49s / 187.70s | 3 | 12.36x (10.73 to 12.51) | - |
| projectdiscovery/nuclei | 3: AMD EPYC 9V74 80-Core Processor, 49.60s / 247.24s | 6 | 4.98x | - |
| prometheus/prometheus | 1: Intel(R) Xeon(R) 6975P-C, 19.33s / 275.39s | 4 | 14.25x | - |
| restic/restic | 2: AMD EPYC 7763 64-Core Processor, 8.84s / 90.42s | 7 | 10.23x | - |
| schollz/croc | 1: AMD EPYC 7763 64-Core Processor, 6.74s / 150.77s<br>2: AMD EPYC 9V74 80-Core Processor, 5.55s / 119.93s<br>3: AMD EPYC 7763 64-Core Processor, 7.35s / 150.77s | 3 | 21.61x (20.51 to 22.37) | - |
| spf13/viper | 3: INTEL(R) XEON(R) PLATINUM 8573C, 3.07s / 20.81s | 3 | 6.78x | - |
| tailscale/tailscale | 1: AMD EPYC 7763 64-Core Processor, 21.64s / 613.85s<br>2: AMD EPYC 7763 64-Core Processor, 21.31s / 613.85s<br>3: AMD EPYC 9V74 80-Core Processor, 20.84s / 472.10s | 3 | 28.37x (22.65 to 28.81) | - |
| traefik/traefik | 1: AMD EPYC 9V74 80-Core Processor, 28.83s / 648.55s<br>3: AMD EPYC 9V74 80-Core Processor, 27.39s / 648.55s | 3 | 23.09x (22.5 to 23.68) | - |
| usememos/memos | 1: AMD EPYC 9V74 80-Core Processor, 13.24s / 128.81s | 4 | 9.73x | - |
| v2ray/v2ray-core | 1: AMD EPYC 7763 64-Core Processor, 23.09s / 36.66s | 4 | 1.59x | - |
| vxcontrol/pentagi | 1: AMD EPYC 7763 64-Core Processor, 47.20s / 155.53s<br>2: AMD EPYC 9V74 80-Core Processor, 39.80s / 123.00s | 3 | 3.19x (3.09 to 3.3) | - |

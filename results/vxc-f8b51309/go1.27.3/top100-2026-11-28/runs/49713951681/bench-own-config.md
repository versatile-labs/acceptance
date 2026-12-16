# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-f8b51309` (vxc `f8b513090e29`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/49713951681
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/49431022517
- **Runner label:** `ubuntu-26.04` | **Total jobs collected:** 219 | **Global modal CPU:** `AMD EPYC 7763 64-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 7763 64-Core Processor | 4 | 50 | 15983 / 15983 |
| AMD EPYC 9V74 80-Core Processor | 4 | 50 | 15983 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 44 | 15700 / 15700 |
| AMD EPYC 9V45 96-Core Processor | 4 | 40 | 15983 / 15983 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 23 | 15982 / 15982 |
| Intel(R) Xeon(R) 6973P-C | 4 | 10 | 15982 / 15982 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 4 | 2 | 15982 / 15982 |

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | golangci | cold | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 1.010x (1.001..1.014) | 1.010x (1.000..1.014) | 0.999x (0.996..1.001) |
| gohugoio/hugo | golangci | edit | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 1.034x (0.952..1.114) | 1.032x (0.965..1.032) | 0.965x (0.947..1.145) |
| gohugoio/hugo | golangci | noop | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C, Intel(R) Xeon(R) 6975P-C | 3 | 1.229x (1.042..1.229) | 1.008x (0.989..1.049) | 1.064x (0.993..1.100) |
| gohugoio/hugo | vxc | cold | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 0.950x (0.950..1.084) | 0.997x (0.997..0.998) | 1.089x (0.935..1.104) |
| gohugoio/hugo | vxc | edit | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.067x (0.981..1.067) | 1.041x (0.953..1.041) | 0.961x (0.841..1.122) |
| gohugoio/hugo | vxc | noop | AMD EPYC 9V45 96-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 3 | 1.033x (0.963..1.050) | 1.044x (0.951..1.044) | 0.986x (0.964..0.995) |
| spf13/cobra | golangci | cold | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3 | 1.005x (0.974..1.013) | 0.989x (0.987..1.007) | 1.016x (0.974..1.075) |
| spf13/cobra | golangci | edit | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3 | 0.973x (0.969..1.042) | 1.000x (0.989..1.021) | 0.958x (0.919..1.053) |
| spf13/cobra | golangci | noop | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C | 3 | 1.034x (0.960..1.034) | 1.017x (0.933..1.017) | 1.018x (1.013..1.020) |
| spf13/cobra | vxc | cold | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 0.969x (0.899..1.000) | 1.000x (0.977..1.000) | 1.012x (1.010..1.028) |
| spf13/cobra | vxc | edit | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 1.171x (0.949..1.171) | 1.010x (0.990..1.013) | 1.027x (1.012..1.038) |
| spf13/cobra | vxc | noop | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3 | 1.000x (0.857..1.000) | 0.857x (0.857..1.000) | 0.895x (0.861..1.000) |

- 4 vCPU · ubuntu-26.04 · native · cold/cpu · ±5.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · cold/mem · ±10.4% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · cold/wall · ±11.2% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/cpu · ±5.0% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/mem · ±18.9% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · edit/wall · ±17.1% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/cpu · ±16.7% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/mem · ±16.1% (6/6 pairs)
- 4 vCPU · ubuntu-26.04 · native · noop/wall · ±22.9% (6/6 pairs)

## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **11 / 100** (not comparable: 89 — excluded before the waves: 31, tool failed: 0, same-work: 2, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 39, missing: 17). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | wall | **6.75x** | 7.54x | 2.00x / 42.43x | 10 | 0 | 0 | 1 |
| cold | cpu | **8.24x** | 8.69x | 3.48x / 45.51x | 10 | 0 | 0 | 1 |
| cold | mem | **2.62x** | 3.30x | 1.93x / 15.88x | 10 | 0 | 0 | 1 |
| edit | wall | **3.21x** | 3.32x | 1.90x / 12.92x | 10 | 0 | 0 | 1 |
| edit | cpu | **3.62x** | 4.04x | 2.13x / 19.77x | 10 | 0 | 0 | 1 |
| edit | mem | **2.15x** | 2.70x | 1.47x / 10.01x | 10 | 0 | 0 | 1 |
| noop | wall | **3.00x** | 2.91x | 1.30x / 6.75x | 10 | 0 | 0 | 1 |
| noop | cpu | **3.73x** | 3.42x | 1.50x / 7.57x | 10 | 0 | 0 | 1 |
| noop | mem | **1.81x** | 1.72x | 0.76x / 3.36x | 7 | 1 | 2 | 1 |

## Fallback only (separate from native)

- cold: no comparable fallback pairs.
- edit: no comparable fallback pairs.
- noop: no comparable fallback pairs.

**Single-CPU check** (`AMD EPYC 7763 64-Core Processor`): 1 repositories.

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
| traefik/traefik | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gohugoio/hugo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 787.40 / **1061.71** / 1099.91 | 16.54 / **25.50** / 25.92 | 42.43x | 45.51x | 15.88x | native |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| hashicorp/vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| istio/istio | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| moby/moby | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| router-for-me/CLIProxyAPI | Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 137.77 / **139.53** / 148.77 | 17.52 / **18.41** / 19.72 | 7.58x | 8.24x | 2.61x | native |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| hashicorp/terraform | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| halfrost/LeetCode-Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor | 3/3 | 63.36 / **63.69** / 64.54 | 7.02 / **7.70** / 7.78 | 8.38x | 9.20x | 4.82x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| rclone/rclone | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 86.95 / **89.55** / 128.68 | 44.00 / **44.69** / 61.04 | 2.00x | 3.48x | 2.62x | native |
| cli/cli | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| etcd-io/etcd | Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 30.32 / **31.76** / 36.71 | 3.20 / **3.43** / 4.59 | 9.26x (not assessed) | 9.78x (not assessed) | 3.95x (not assessed) | native |
| authelia/authelia | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| The-Vibe-Company/quivr | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| grafana/k6 | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| usememos/memos | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| helm/helm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| derailed/k9s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| docker/compose | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| beego/beego | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| danielmiessler/Fabric | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| schollz/croc | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| gitleaks/gitleaks | Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 20.41 / **21.32** / 29.42 | 3.14 / **3.36** / 4.05 | 6.50x | 8.24x | 2.70x | native |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| evanw/esbuild | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 16.78 / **21.33** / 22.46 | 2.44 / **3.16** / 3.80 | 6.75x | 7.15x | 2.13x | native |
| nektos/act | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| wagoodman/dive | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 30.72 / **32.78** / 54.40 | 3.81 / **3.94** / 5.93 | 8.60x | 9.56x | 3.76x | native |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| micro-editor/micro | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 14.73 / **16.13** / 17.18 | 2.23 / **2.34** / 2.75 | 6.61x | 6.80x | 1.93x | native |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| go-playground/validator | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 8.80 / **10.74** / 13.64 | 1.48 / **1.89** / 2.41 | 5.68x | 6.75x | 2.29x | native |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 10.54 / **12.44** / 16.04 | 1.89 / **1.98** / 2.55 | 6.28x | 6.99x | 2.56x | native |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gohugoio/hugo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 2.13 / **3.12** / 3.32 | 1.04 / **1.35** / 1.49 | 2.23x | 2.48x | 2.51x | native |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| hashicorp/vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| istio/istio | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| moby/moby | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| router-for-me/CLIProxyAPI | Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 24.91 / **25.27** / 27.53 | 11.15 / **11.74** / 12.42 | 2.22x | 2.13x | 1.82x | native |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| hashicorp/terraform | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| halfrost/LeetCode-Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor | 3/3 | 11.35 / **12.03** / 12.05 | 3.12 / **3.21** / 3.76 | 3.64x | 3.67x | 3.42x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| rclone/rclone | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 9.74 / **9.95** / 14.08 | 0.72 / **0.77** / 1.14 | 12.92x | 19.77x | 10.01x | native |
| cli/cli | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| etcd-io/etcd | Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.53 / **0.57** / 0.72 | 0.29 / **0.30** / 0.35 | 1.90x (not assessed) | 2.58x (not assessed) | 1.99x (not assessed) | native |
| authelia/authelia | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| The-Vibe-Company/quivr | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| grafana/k6 | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| usememos/memos | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| helm/helm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| derailed/k9s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| docker/compose | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| beego/beego | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| danielmiessler/Fabric | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| schollz/croc | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| gitleaks/gitleaks | Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.60 / **0.62** / 1.12 | 0.15 / **0.16** / 0.20 | 4.00x | 5.94x | 3.57x | native |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| evanw/esbuild | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.61 / **0.82** / 0.85 | 0.19 / **0.25** / 0.29 | 3.21x | 3.55x | 1.72x | native |
| nektos/act | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| wagoodman/dive | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.95 / **1.13** / 1.91 | 0.27 / **0.29** / 0.49 | 3.90x | 5.59x | 4.39x | native |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| micro-editor/micro | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.68 / **0.85** / 0.85 | 0.30 / **0.33** / 0.44 | 2.27x | 2.63x | 2.15x | native |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| go-playground/validator | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.29 / **1.67** / 2.08 | 0.33 / **0.42** / 0.49 | 3.98x | 4.28x | 1.47x | native |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.34 / **0.41** / 0.54 | 0.12 / **0.15** / 0.20 | 2.73x | 3.62x | 2.10x | native |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| traefik/traefik | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gohugoio/hugo | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.99 / **1.40** / 1.53 | 0.51 / **0.67** / 0.79 | 1.94x | 2.23x | 1.03x (tie) | native |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| hashicorp/vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| istio/istio | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| moby/moby | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings diff |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| router-for-me/CLIProxyAPI | Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 1.71 / **1.72** / 1.81 | 0.94 / **0.96** / 1.11 | 1.78x | 2.00x | 0.76x (vxc slower) | native |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| hashicorp/terraform | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| halfrost/LeetCode-Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| jesseduffield/lazygit | AMD EPYC 7763 64-Core Processor | 3/3 | 0.72 / **0.72** / 0.73 | 0.39 / **0.39** / 0.39 | 1.85x | 1.99x | 1.63x | native |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| rclone/rclone | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ollama/ollama | AMD EPYC 7763 64-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.68 / **0.69** / 1.04 | 0.51 / **0.53** / 0.80 | 1.30x | 1.50x | 0.80x (vxc slower) | native |
| cli/cli | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| etcd-io/etcd | Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.35 / **0.37** / 0.43 | 0.14 / **0.14** / 0.16 | 2.64x (not assessed) | 3.14x (not assessed) | 1.81x (not assessed) | native |
| authelia/authelia | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| The-Vibe-Company/quivr | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| grafana/k6 | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| usememos/memos | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| helm/helm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| derailed/k9s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| docker/compose | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| beego/beego | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| danielmiessler/Fabric | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| schollz/croc | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| gitleaks/gitleaks | Intel(R) Xeon(R) 6975P-C, Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 3/3 | 0.30 / **0.31** / 0.48 | 0.08 / **0.09** / 0.12 | 3.75x | 4.30x | 2.42x | native |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| evanw/esbuild | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.33 / **0.46** / 0.49 | 0.09 / **0.12** / 0.13 | 3.77x | 4.67x | 2.01x | native |
| nektos/act | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| wagoodman/dive | AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.42 / **0.47** / 0.73 | 0.14 / **0.15** / 0.26 | 3.00x | 3.73x | 1.71x | native |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| micro-editor/micro | AMD EPYC 9V45 96-Core Processor, Intel(R) Xeon(R) 6973P-C, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.27 / **0.30** / 0.34 | 0.07 / **0.07** / 0.09 | 3.86x | 5.27x | 2.53x | native |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=3) |
| go-playground/validator | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| spf13/cobra | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor, Intel(R) Xeon(R) 6975P-C | 3/3 | 0.41 / **0.54** / 0.67 | 0.06 / **0.08** / 0.10 | 6.75x | 7.57x | 3.05x | native |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XIU2/CloudflareSpeedTest | AMD EPYC 9V45 96-Core Processor, AMD EPYC 9V74 80-Core Processor | 3/3 | 0.21 / **0.26** / 0.34 | 0.04 / **0.05** / 0.07 | 5.20x | 6.00x | 3.36x | native |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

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

## Not comparable repositories (58)

| Repository | Kind | Reason |
| --- | --- | --- |
| traefik/traefik | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| tailscale/tailscale | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| kubernetes/kubernetes | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| hashicorp/vault | missing | missing records (golangci=0, vxc=3) |
| istio/istio | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| moby/moby | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| aquasecurity/trivy | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| go-gitea/gitea | missing | missing records (golangci=0, vxc=3) |
| Tencent/WeKnora | same-work | golangci cold findings differ across runs; cold normalized diagnostics differ between tools; golangci edit findings differ across runs; edit normalized diagnostics differ between tools; golangci noop findings differ across runs; noop normalized diagnostics differ between tools |
| Wei-Shaw/sub2api | missing | missing records (golangci=0, vxc=3) |
| multica-ai/multica | missing | missing records (golangci=0, vxc=3) |
| hashicorp/consul | missing | missing records (golangci=0, vxc=3) |
| hashicorp/terraform | missing | missing records (golangci=0, vxc=3) |
| opentofu/opentofu | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| halfrost/LeetCode-Go | missing | missing records (golangci=0, vxc=3) |
| ethereum/go-ethereum | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| v2fly/v2ray-core | same-work | cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diagnostics differ between tools |
| SagerNet/sing-box | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| rclone/rclone | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| cli/cli | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| projectdiscovery/nuclei | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| authelia/authelia | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XTLS/Xray-core | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | missing | missing records (golangci=0, vxc=3) |
| The-Vibe-Company/quivr | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| grafana/k6 | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| kubernetes/minikube | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| prometheus/prometheus | missing | missing records (golangci=0, vxc=3) |
| vxcontrol/pentagi | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2ray/v2ray-core | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| usememos/memos | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| helm/helm | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| derailed/k9s | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | missing | missing records (golangci=0, vxc=3) |
| juanfont/headscale | missing | missing records (golangci=0, vxc=3) |
| docker/compose | missing | missing records (golangci=0, vxc=3) |
| caddyserver/caddy | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gofiber/fiber | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| beego/beego | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| github/github-mcp-server | missing | missing records (golangci=0, vxc=3) |
| danielmiessler/Fabric | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| schollz/croc | missing | missing records (golangci=0, vxc=3) |
| go-gorm/gorm | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| nektos/act | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| charmbracelet/bubbletea | missing | missing records (golangci=0, vxc=3) |
| abiosoft/colima | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| labstack/echo | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gin-gonic/gin | missing | missing records (golangci=0, vxc=3) |
| junegunn/fzf | missing | missing records (golangci=0, vxc=3) |
| go-playground/validator | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| glanceapp/glance | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| spf13/viper | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| avelino/awesome-go | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| FiloSottile/mkcert | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

## vxc against stored golangci-lint lines (not same-job pairs)

Each ratio divides the stored golangci-lint wall median by live vxc wall time. Each wave uses at least 3 distinct jobs matching its machine, workload and toolchain. Repository medians require at least 3 valid stored waves. All planned waves must pass with the same workload and diagnostics. A non-comparable aggregate verdict excludes the median.

Calibration compared 53 jobs from run 48100731112 with stored data excluding that run. Ranges use the largest absolute relative error per phase, rounded up (cold 28.97%, edit 32.26%, noop 36.85%). They describe historical variation.

| Repository | Wave | Machine | Jobs | Cold vxc / stored (s) | Cold ratio | Edit ratio | Noop ratio |
|---|---|---|---|---|---|---|---|
| FiloSottile/mkcert | 2 | AMD EPYC 7763 64-Core Processor | 4 | 2.25 / 12.36 | 5.493x [3.9019, 7.0848] | 3.062x [2.0745, 4.0505] | 4.071x [2.5711, 5.5718] |
| FiloSottile/mkcert | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| JuliusBrussee/caveman | 1 | AMD EPYC 7763 64-Core Processor | 6 | 53.76 / 83.81 | 1.559x [1.1073, 2.0108] | 1.467x [0.9935, 1.9399] | 1.742x [1.1000, 2.3839] |
| JuliusBrussee/caveman | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| SagerNet/sing-box | 2 | Intel(R) Xeon(R) 6975P-C | 3 | 29.11 / 111.73 | 3.838x [2.7262, 4.9502] | 3.169x [2.1468, 4.1917] | 2.027x [1.2800, 2.7740] |
| SagerNet/sing-box | 3 | AMD EPYC 7763 64-Core Processor | 5 | 45.99 / 164.79 | 3.583x [2.5451, 4.6213] | 3.130x [2.1202, 4.1398] | 1.806x [1.1407, 2.4722] |
| SagerNet/sing-box | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| The-Vibe-Company/quivr | 1 | AMD EPYC 7763 64-Core Processor | 3 | 9.23 / 89.96 | 9.746x [6.9229, 12.5701] | 2.222x [1.5053, 2.9392] | 2.115x [1.3358, 2.8950] |
| The-Vibe-Company/quivr | 3 | AMD EPYC 9V74 80-Core Processor | 4 | 7.71 / 69.99 | 9.078x [6.4479, 11.7077] | 1.974x [1.3369, 2.6104] | 2.417x [1.5261, 3.3073] |
| The-Vibe-Company/quivr | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| Wei-Shaw/sub2api | 1 | AMD EPYC 9V45 96-Core Processor | 3 | 29.70 / 219.07 | 7.376x [5.2392, 9.5130] | 4.645x [3.1464, 6.1434] | 2.369x [1.4961, 3.2423] |
| Wei-Shaw/sub2api | 2 | Intel(R) Xeon(R) 6975P-C | 3 | 32.20 / 229.64 | 7.132x [5.0656, 9.1978] | 4.535x [3.0718, 5.9977] | 2.767x [1.7471, 3.7862] |
| Wei-Shaw/sub2api | 3 | AMD EPYC 7763 64-Core Processor | 4 | 43.08 / 322.62 | 7.489x [5.3192, 9.6583] | 4.219x [2.8580, 5.5803] | 2.144x [1.3540, 2.9343] |
| Wei-Shaw/sub2api | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| XTLS/Xray-core | 3 | AMD EPYC 7763 64-Core Processor | 3 | 51.23 / 71.07 | 1.387x [0.9853, 1.7892] | 2.000x [1.3548, 2.6452] | 1.710x [1.0796, 2.3397] |
| XTLS/Xray-core | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| abiosoft/colima | 1 | AMD EPYC 9V74 80-Core Processor | 4 | 2.54 / 18.96 | 7.466x [5.3034, 9.6296] | 3.750x [2.5402, 4.9598] | 8.056x [5.0870, 11.0241] |
| abiosoft/colima | 3 | AMD EPYC 9V74 80-Core Processor | 4 | 2.85 / 18.96 | 6.654x [4.7266, 8.5822] | 3.629x [2.4583, 4.7998] | 7.250x [4.5783, 9.9217] |
| abiosoft/colima | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| alibaba/open-code-review | 1 | Intel(R) Xeon(R) 6975P-C | 3 | 5.21 / 57.87 | 11.107x [7.8896, 14.3254] | 2.064x [1.3985, 2.7306] | 3.105x [1.9609, 4.2496] |
| alibaba/open-code-review | 3 | AMD EPYC 9V74 80-Core Processor | 3 | 5.95 / 65.12 | 10.944x [7.7739, 14.1152] | 2.009x [1.3610, 2.6574] | 3.040x [1.9197, 4.1603] |
| alibaba/open-code-review | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| aquasecurity/trivy | 1 | AMD EPYC 9V45 96-Core Processor | 4 | 36.62 / 238.61 | 6.516x [4.6281, 8.4035] | 8.825x [5.9782, 11.6724] | 1.606x [1.0142, 2.1981] |
| aquasecurity/trivy | 2 | AMD EPYC 9V45 96-Core Processor | 4 | 32.70 / 238.61 | 7.297x [5.1830, 9.4109] | 9.074x [6.1466, 12.0012] | 1.712x [1.0809, 2.3425] |
| aquasecurity/trivy | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| authelia/authelia | 2 | AMD EPYC 7763 64-Core Processor | 3 | 54.75 / 193.29 | 3.530x [2.5076, 4.5532] | 2.250x [1.5241, 2.9759] | 2.118x [1.3377, 2.8991] |
| authelia/authelia | 3 | AMD EPYC 9V74 80-Core Processor | 3 | 46.79 / 156.65 | 3.348x [2.3780, 4.3179] | 2.450x [1.6596, 3.2404] | 2.233x [1.4103, 3.0564] |
| authelia/authelia | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| avelino/awesome-go | 2 | AMD EPYC 9V74 80-Core Processor | 6 | 2.17 / 16.75 | 7.721x [5.4843, 9.9581] | 3.538x [2.3969, 4.6800] | 4.000x [2.5260, 5.4740] |
| avelino/awesome-go | 3 | AMD EPYC 9V74 80-Core Processor | 6 | 2.32 / 16.75 | 7.222x [5.1297, 9.3142] | 3.286x [2.2257, 4.3457] | 4.000x [2.5260, 5.4740] |
| avelino/awesome-go | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| beego/beego | 1 | AMD EPYC 9V45 96-Core Processor | 4 | 31.23 / 57.00 | 1.825x [1.2964, 2.3540] | 1.618x [1.0963, 2.1406] | 1.978x [1.2492, 2.7073] |
| beego/beego | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| caddyserver/caddy | 2 | AMD EPYC 7763 64-Core Processor | 5 | 10.35 / 85.39 | 8.250x [5.8601, 10.6404] | 2.879x [1.9503, 3.8081] | 2.158x [1.3627, 2.9531] |
| caddyserver/caddy | 3 | AMD EPYC 9V74 80-Core Processor | 3 | 7.57 / 64.38 | 8.505x [6.0408, 10.9685] | 2.679x [1.8146, 3.5431] | 2.345x [1.4807, 3.2089] |
| caddyserver/caddy | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| charmbracelet/bubbletea | 1 | Intel(R) Xeon(R) 6975P-C | 3 | 1.34 / 8.31 | 6.202x [4.4049, 7.9981] | 5.368x [3.6365, 7.1003] | 4.000x [2.5260, 5.4740] |
| charmbracelet/bubbletea | 2 | AMD EPYC 9V74 80-Core Processor | 4 | 1.60 / 10.29 | 6.431x [4.5681, 8.2944] | 6.159x [4.1721, 8.1461] | 3.500x [2.2102, 4.7898] |
| charmbracelet/bubbletea | 3 | AMD EPYC 7763 64-Core Processor | 3 | 2.03 / 12.73 | 6.271x [4.4542, 8.0877] | 5.821x [3.9434, 7.6995] | 3.625x [2.2891, 4.9609] |
| charmbracelet/bubbletea | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| cli/cli | 3 | AMD EPYC 7763 64-Core Processor | 4 | 7.84 / 88.10 | 11.237x [7.9818, 14.4927] | 5.857x [3.9676, 7.7467] | 2.564x [1.6193, 3.5093] |
| cli/cli | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| danielmiessler/Fabric | 1 | AMD EPYC 9V74 80-Core Processor | 3 | 40.02 / 186.64 | 4.664x [3.3126, 6.0148] | 2.722x [1.8440, 3.6005] | 2.784x [1.7579, 3.8097] |
| danielmiessler/Fabric | 3 | AMD EPYC 9V74 80-Core Processor | 3 | 37.75 / 186.64 | 4.944x [3.5117, 6.3765] | 2.957x [2.0030, 3.9108] | 2.943x [1.8584, 4.0274] |
| danielmiessler/Fabric | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| derailed/k9s | 2 | Intel(R) Xeon(R) 6975P-C | 3 | 24.93 / 155.96 | 6.256x [4.4435, 8.0683] | 2.135x [1.4460, 2.8235] | 3.234x [2.0422, 4.4258] |
| derailed/k9s | 3 | AMD EPYC 7763 64-Core Processor | 3 | 36.65 / 237.72 | 6.486x [4.6071, 8.3653] | 2.054x [1.3915, 2.7169] | 2.944x [1.8594, 4.0295] |
| derailed/k9s | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| docker/compose | 1 | AMD EPYC 9V74 80-Core Processor | 3 | 7.24 / 56.09 | 7.747x [5.5028, 9.9917] | 3.348x [2.2678, 4.4279] | 3.467x [2.1892, 4.7442] |
| docker/compose | 2 | AMD EPYC 9V45 96-Core Processor | 3 | 6.25 / 46.71 | 7.474x [5.3084, 9.6388] | 3.218x [2.1798, 4.2561] | 3.565x [2.2514, 4.8790] |
| docker/compose | 3 | AMD EPYC 7763 64-Core Processor | 3 | 9.95 / 70.11 | 7.046x [5.0049, 9.0876] | 3.033x [2.0544, 4.0112] | 2.617x [1.6526, 3.5814] |
| docker/compose | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| ethereum/go-ethereum | 2 | AMD EPYC 9V74 80-Core Processor | 7 | 54.50 / 145.68 | 2.673x [1.8986, 3.4475] | 3.688x [2.4979, 4.8771] | 1.024x [0.6469, 1.4019] |
| ethereum/go-ethereum | 3 | INTEL(R) XEON(R) PLATINUM 8573C | 3 | 63.36 / 171.29 | 2.703x [1.9202, 3.4867] | 3.766x [2.5513, 4.9815] | 1.054x [0.6655, 1.4422] |
| ethereum/go-ethereum | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| gin-gonic/gin | 1 | AMD EPYC 7763 64-Core Processor | 4 | 5.14 / 44.53 | 8.664x [6.1543, 11.1745] | 4.784x [3.2403, 6.3267] | 1.769x [1.1172, 2.4212] |
| gin-gonic/gin | 2 | Intel(R) Xeon(R) 6975P-C | 3 | 3.14 / 30.99 | 9.869x [7.0102, 12.7286] | 4.864x [3.2946, 6.4327] | 1.882x [1.1887, 2.5761] |
| gin-gonic/gin | 3 | Intel(R) Xeon(R) 6975P-C | 3 | 2.92 / 30.99 | 10.613x [7.5384, 13.6877] | 5.262x [3.5646, 6.9600] | 2.000x [1.2630, 2.7370] |
| gin-gonic/gin | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| github/github-mcp-server | 1 | AMD EPYC 9V74 80-Core Processor | 4 | 7.40 / 52.86 | 7.143x [5.0738, 9.2127] | 3.000x [2.0322, 3.9678] | 3.909x [2.4685, 5.3496] |
| github/github-mcp-server | 2 | AMD EPYC 9V74 80-Core Processor | 4 | 7.51 / 52.86 | 7.039x [4.9995, 9.0778] | 2.932x [1.9860, 3.8777] | 3.739x [2.3612, 5.1170] |
| github/github-mcp-server | 3 | AMD EPYC 7763 64-Core Processor | 4 | 9.00 / 68.11 | 7.568x [5.3757, 9.7609] | 2.746x [1.8599, 3.6316] | 3.724x [2.3517, 5.0965] |
| github/github-mcp-server | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| glanceapp/glance | 1 | AMD EPYC 9V74 80-Core Processor | 7 | 3.60 / 23.84 | 6.622x [4.7037, 8.5407] | 2.281x [1.5453, 3.0172] | 4.000x [2.5260, 5.4740] |
| glanceapp/glance | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| go-gitea/gitea | 1 | Intel(R) Xeon(R) 6975P-C | 3 | 23.48 / 211.38 | 9.003x [6.3945, 11.6106] | 1.782x [1.2073, 2.3573] | 2.321x [1.4659, 3.1769] |
| go-gitea/gitea | 2 | Intel(R) Xeon(R) 6975P-C | 3 | 22.22 / 211.38 | 9.513x [6.7571, 12.2690] | 1.956x [1.3248, 2.5867] | 2.500x [1.5787, 3.4213] |
| go-gitea/gitea | 3 | AMD EPYC 9V74 80-Core Processor | 3 | 26.02 / 240.14 | 9.229x [6.5553, 11.9028] | 1.878x [1.2724, 2.4844] | 2.135x [1.3483, 2.9220] |
| go-gitea/gitea | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| go-gorm/gorm | 1 | AMD EPYC 7763 64-Core Processor | 4 | 37.43 / 53.56 | 1.431x [1.0164, 1.8457] | 2.982x [2.0202, 3.9445] | 4.912x [3.1017, 6.7218] |
| go-gorm/gorm | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| go-playground/validator | 1 | AMD EPYC 7763 64-Core Processor | 6 | 3.24 / 20.38 | 6.290x [4.4678, 8.1124] | 4.009x [2.7154, 5.3020] | 3.231x [2.0402, 4.4214] |
| go-playground/validator | 3 | AMD EPYC 9V74 80-Core Processor | 4 | 2.27 / 15.86 | 6.985x [4.9611, 9.0081] | 3.250x [2.2015, 4.2985] | 2.462x [1.5544, 3.3687] |
| go-playground/validator | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| gofiber/fiber | 2 | AMD EPYC 9V74 80-Core Processor | 4 | 38.90 / 67.75 | 1.742x [1.2369, 2.2461] | 1.893x [1.2821, 2.5033] | 1.975x [1.2469, 2.7023] |
| gofiber/fiber | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| gogs/gogs | 1 | AMD EPYC 9V74 80-Core Processor | 3 | 8.39 / 75.02 | 8.942x [6.3512, 11.5320] | 2.073x [1.4040, 2.7413] | 2.893x [1.8268, 3.9589] |
| gogs/gogs | 2 | AMD EPYC 7763 64-Core Processor | 3 | 11.80 / 102.04 | 8.648x [6.1422, 11.1527] | 2.607x [1.7657, 3.4477] | 3.000x [1.8945, 4.1055] |
| gogs/gogs | 3 | AMD EPYC 9V74 80-Core Processor | 3 | 11.56 / 75.02 | 6.490x [4.6095, 8.3697] | 2.038x [1.3804, 2.6953] | 2.250x [1.4208, 3.0792] |
| gogs/gogs | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| grafana/k6 | 1 | AMD EPYC 9V45 96-Core Processor | 4 | 46.32 / 64.48 | 1.392x [0.9887, 1.7954] | 1.808x [1.2245, 2.3909] | 1.167x [0.7367, 1.5966] |
| grafana/k6 | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| halfrost/LeetCode-Go | 1 | AMD EPYC 9V45 96-Core Processor | 3 | 3.07 / 27.82 | 9.062x [6.4366, 11.6872] | 1.456x [0.9862, 1.9256] | 1.444x [0.9121, 1.9768] |
| halfrost/LeetCode-Go | 2 | AMD EPYC 7763 64-Core Processor | 3 | 4.96 / 41.12 | 8.290x [5.8886, 10.6921] | 1.151x [0.7798, 1.5227] | 1.354x [0.8551, 1.8532] |
| halfrost/LeetCode-Go | 3 | AMD EPYC 7763 64-Core Processor | 3 | 5.08 / 41.12 | 8.095x [5.7495, 10.4395] | 1.398x [0.9469, 1.8490] | 1.429x [0.9021, 1.9551] |
| halfrost/LeetCode-Go | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| hashicorp/consul | 1 | AMD EPYC 9V74 80-Core Processor | 4 | 22.86 / 266.37 | 11.652x [8.2764, 15.0277] | 2.137x [1.4473, 2.8260] | 2.098x [1.3245, 2.8704] |
| hashicorp/consul | 2 | AMD EPYC 9V45 96-Core Processor | 4 | 22.18 / 219.69 | 9.905x [7.0354, 12.7744] | 1.828x [1.2384, 2.4181] | 1.888x [1.1921, 2.5836] |
| hashicorp/consul | 3 | AMD EPYC 7763 64-Core Processor | 4 | 28.60 / 344.91 | 12.060x [8.5660, 15.5536] | 2.258x [1.5298, 2.9870] | 2.169x [1.3697, 2.9683] |
| hashicorp/consul | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| hashicorp/terraform | 1 | AMD EPYC 9V45 96-Core Processor | 4 | 16.42 / 186.32 | 11.347x [8.0600, 14.6348] | 3.241x [2.1957, 4.2871] | 1.732x [1.0937, 2.3702] |
| hashicorp/terraform | 2 | AMD EPYC 9V45 96-Core Processor | 4 | 17.51 / 186.32 | 10.641x [7.5583, 13.7238] | 3.264x [2.2109, 4.3169] | 1.388x [0.8767, 1.9001] |
| hashicorp/terraform | 3 | AMD EPYC 9V45 96-Core Processor | 4 | 19.40 / 186.32 | 9.604x [6.8219, 12.3868] | 3.013x [2.0408, 3.9848] | 1.424x [0.8990, 1.9484] |
| hashicorp/terraform | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| hashicorp/vault | 1 | AMD EPYC 9V74 80-Core Processor | 5 | 46.15 / 451.27 | 9.778x [6.9455, 12.6112] | 4.380x [2.9669, 5.7928] | 2.400x [1.5156, 3.2844] |
| hashicorp/vault | 2 | AMD EPYC 9V74 80-Core Processor | 5 | 49.46 / 451.27 | 9.124x [6.4807, 11.7672] | 3.401x [2.3041, 4.4989] | 1.806x [1.1407, 2.4722] |
| hashicorp/vault | 3 | AMD EPYC 7763 64-Core Processor | 3 | 53.53 / 564.81 | 10.551x [7.4945, 13.6080] | 4.329x [2.9323, 5.7254] | 2.341x [1.4782, 3.2036] |
| hashicorp/vault | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| helm/helm | 2 | AMD EPYC 7763 64-Core Processor | 5 | 14.50 / 171.74 | 11.844x [8.4128, 15.2754] | 6.601x [4.4715, 8.7305] | 2.980x [1.8821, 4.0787] |
| helm/helm | 3 | Intel(R) Xeon(R) 6975P-C | 3 | 9.94 / 112.85 | 11.353x [8.0641, 14.6422] | 6.471x [4.3837, 8.5592] | 3.323x [2.0982, 4.5470] |
| helm/helm | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| istio/istio | 1 | AMD EPYC 9V45 96-Core Processor | 3 | 16.74 / 404.02 | 24.135x [17.1430, 31.1270] | 2.694x [1.8247, 3.5628] | 1.926x [1.2162, 2.6357] |
| istio/istio | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| juanfont/headscale | 1 | AMD EPYC 9V45 96-Core Processor | 3 | 14.30 / 133.16 | 9.312x [6.6142, 12.0096] | 2.238x [1.5160, 2.9602] | 3.135x [1.9798, 4.2905] |
| juanfont/headscale | 2 | AMD EPYC 9V74 80-Core Processor | 3 | 16.90 / 147.81 | 8.746x [6.2123, 11.2800] | 2.218x [1.5024, 2.9335] | 3.182x [2.0093, 4.3544] |
| juanfont/headscale | 3 | AMD EPYC 9V45 96-Core Processor | 3 | 14.78 / 133.16 | 9.009x [6.3994, 11.6196] | 2.136x [1.4471, 2.8256] | 3.314x [2.0929, 4.5356] |
| juanfont/headscale | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| junegunn/fzf | 1 | AMD EPYC 9V74 80-Core Processor | 3 | 9.14 / 12.53 | 1.371x [0.9737, 1.7681] | 5.193x [3.5177, 6.8683] | 2.462x [1.5544, 3.3687] |
| junegunn/fzf | 2 | AMD EPYC 9V45 96-Core Processor | 4 | 6.83 / 10.21 | 1.495x [1.0618, 1.9280] | 5.900x [3.9966, 7.8034] | 2.400x [1.5156, 3.2844] |
| junegunn/fzf | 3 | AMD EPYC 7763 64-Core Processor | 5 | 11.77 / 15.89 | 1.350x [0.9589, 1.7412] | 5.492x [3.7206, 7.2645] | 2.400x [1.5156, 3.2844] |
| junegunn/fzf | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| k3s-io/k3s | 2 | INTEL(R) XEON(R) PLATINUM 8573C | 4 | 57.23 / 372.45 | 6.508x [4.6225, 8.3934] | 2.698x [1.8273, 3.5678] | 2.278x [1.4387, 3.1180] |
| k3s-io/k3s | 3 | AMD EPYC 9V74 80-Core Processor | 6 | 47.31 / 340.15 | 7.190x [5.1069, 9.2729] | 2.939x [1.9909, 3.8874] | 2.367x [1.4945, 3.2388] |
| k3s-io/k3s | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| kubernetes/kubernetes | 2 | AMD EPYC 7763 64-Core Processor | 6 | 45.09 / 860.67 | 19.088x [13.5580, 24.6176] | 3.645x [2.4691, 4.8210] | 1.597x [1.0083, 2.1852] |
| kubernetes/kubernetes | 3 | AMD EPYC 7763 64-Core Processor | 6 | 41.69 / 860.67 | 20.645x [14.6638, 26.6253] | 3.743x [2.5353, 4.9503] | 1.657x [1.0467, 2.2683] |
| kubernetes/kubernetes | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| kubernetes/minikube | 3 | AMD EPYC 9V45 96-Core Processor | 6 | 16.82 / 130.06 | 7.732x [5.4921, 9.9722] | 7.684x [5.2052, 10.1632] | 2.034x [1.2847, 2.7842] |
| kubernetes/minikube | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| labstack/echo | 1 | AMD EPYC 7763 64-Core Processor | 4 | 3.53 / 25.82 | 7.316x [5.1964, 9.4353] | 4.181x [2.8321, 5.5296] | 2.833x [1.7892, 3.8775] |
| labstack/echo | 2 | AMD EPYC 9V74 80-Core Processor | 5 | 3.06 / 19.50 | 6.372x [4.5264, 8.2187] | 5.241x [3.5505, 6.9323] | 3.500x [2.2102, 4.7898] |
| labstack/echo | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| moby/moby | 1 | AMD EPYC 9V45 96-Core Processor | 3 | 16.89 / 146.03 | 8.646x [6.1412, 11.1507] | 3.385x [2.2929, 4.4770] | 1.290x [0.8148, 1.7659] |
| moby/moby | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| multica-ai/multica | 1 | AMD EPYC 7763 64-Core Processor | 4 | 25.49 / 226.04 | 8.868x [6.2987, 11.4368] | 2.547x [1.7256, 3.3693] | 2.570x [1.6229, 3.5171] |
| multica-ai/multica | 2 | Intel(R) Xeon(R) 6975P-C | 4 | 15.38 / 161.64 | 10.510x [7.4650, 13.5545] | 3.121x [2.1139, 4.1274] | 3.107x [1.9621, 4.2522] |
| multica-ai/multica | 3 | Intel(R) Xeon(R) 6975P-C | 4 | 16.29 / 161.64 | 9.923x [7.0480, 12.7973] | 2.938x [1.9905, 3.8866] | 3.000x [1.8945, 4.1055] |
| multica-ai/multica | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| nektos/act | 1 | AMD EPYC 7763 64-Core Processor | 4 | 5.60 / 45.95 | 8.205x [5.8282, 10.5825] | 3.250x [2.2015, 4.2985] | 4.357x [2.7515, 5.9628] |
| nektos/act | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| opentofu/opentofu | 3 | AMD EPYC 9V74 80-Core Processor | 5 | 18.77 / 187.70 | 10.000x [7.1030, 12.8970] | 1.549x [1.0492, 2.0486] | 1.425x [0.9001, 1.9507] |
| opentofu/opentofu | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| projectdiscovery/nuclei | 2 | AMD EPYC 7763 64-Core Processor | 4 | 60.28 / 325.64 | 5.402x [3.8371, 6.9672] | 3.107x [2.1044, 4.1089] | 2.297x [1.4505, 3.1435] |
| projectdiscovery/nuclei | 3 | AMD EPYC 9V74 80-Core Processor | 6 | 61.57 / 247.24 | 4.016x [2.8522, 5.1790] | 2.474x [1.6757, 3.2719] | 1.783x [1.1259, 2.4401] |
| projectdiscovery/nuclei | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| prometheus/prometheus | 1 | AMD EPYC 7763 64-Core Processor | 3 | 27.48 / 394.69 | 14.363x [10.2019, 18.5238] | 6.071x [4.1121, 8.0289] | 2.823x [1.7825, 3.8630] |
| prometheus/prometheus | 2 | AMD EPYC 7763 64-Core Processor | 3 | 27.76 / 394.69 | 14.218x [10.0990, 18.3369] | 6.018x [4.0762, 7.9588] | 2.720x [1.7173, 3.7217] |
| prometheus/prometheus | 3 | AMD EPYC 9V74 80-Core Processor | 5 | 21.88 / 326.30 | 14.913x [10.5928, 19.2336] | 6.601x [4.4716, 8.7307] | 3.000x [1.8945, 4.1055] |
| prometheus/prometheus | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| rclone/rclone | 3 | Intel(R) Xeon(R) 6975P-C | 5 | 14.84 / 114.29 | 7.702x [5.4703, 9.9327] | 4.500x [3.0483, 5.9517] | 1.398x [0.8828, 1.9132] |
| rclone/rclone | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| restic/restic | 1 | AMD EPYC 9V45 96-Core Processor | 3 | 5.46 / 59.09 | 10.822x [7.6871, 13.9576] | 3.156x [2.1377, 4.1740] | 2.417x [1.5261, 3.3073] |
| restic/restic | 3 | AMD EPYC 7763 64-Core Processor | 7 | 8.69 / 90.42 | 10.405x [7.3907, 13.4195] | 3.396x [2.3007, 4.4921] | 2.351x [1.4848, 3.2179] |
| restic/restic | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| schollz/croc | 1 | AMD EPYC 9V74 80-Core Processor | 4 | 5.67 / 119.04 | 20.995x [14.9125, 27.0769] | 1.941x [1.3149, 2.5675] | 2.870x [1.8121, 3.9270] |
| schollz/croc | 2 | AMD EPYC 9V74 80-Core Processor | 4 | 6.03 / 119.04 | 19.741x [14.0222, 25.4604] | 2.106x [1.4268, 2.7860] | 2.870x [1.8121, 3.9270] |
| schollz/croc | 3 | AMD EPYC 7763 64-Core Processor | 5 | 6.75 / 149.91 | 22.209x [15.7749, 28.6429] | 2.103x [1.4248, 2.7821] | 2.857x [1.8042, 3.9100] |
| schollz/croc | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |
| spf13/viper | 1 | AMD EPYC 7763 64-Core Processor | 5 | 3.16 / 23.89 | 7.560x [5.3699, 9.7503] | 7.381x [4.9998, 9.7621] | 6.727x [4.2482, 9.2063] |
| spf13/viper | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| tailscale/tailscale | 2 | AMD EPYC 9V45 96-Core Processor | 4 | 15.10 / 410.71 | 27.199x [19.3196, 35.0790] | 1.899x [1.2861, 2.5112] | 2.097x [1.3241, 2.8695] |
| tailscale/tailscale | 3 | AMD EPYC 7763 64-Core Processor | 4 | 21.33 / 609.58 | 28.578x [20.2991, 36.8575] | 1.828x [1.2381, 2.4175] | 1.928x [1.2175, 2.6386] |
| tailscale/tailscale | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave | - | - | - | - | - |
| traefik/traefik | 1 | AMD EPYC 7763 64-Core Processor | 5 | 36.84 / 863.52 | 23.440x [16.6492, 30.2303] | 7.692x [5.2107, 10.1739] | 2.784x [1.7584, 3.8106] |
| traefik/traefik | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| usememos/memos | 2 | Intel(R) Xeon(R) 6975P-C | 3 | 8.75 / 112.05 | 12.806x [9.0958, 16.5156] | 2.764x [1.8720, 3.6551] | 3.654x [2.3074, 5.0003] |
| usememos/memos | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| v2fly/v2ray-core | Excluded | no repository median: aggregate same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diagnostics differ between tools | - | - | - | - | - |
| v2fly/v2ray-core | Excluded | wave 1: cold diagnostics differ between tools | - | - | - | - | - |
| v2fly/v2ray-core | Excluded | wave 1: edit diagnostics differ between tools | - | - | - | - | - |
| v2fly/v2ray-core | Excluded | wave 1: noop diagnostics differ between tools | - | - | - | - | - |
| v2fly/v2ray-core | Excluded | wave 2: vxc cold findings differ from the stored golangci-lint findings | - | - | - | - | - |
| v2fly/v2ray-core | Excluded | wave 2: vxc edit findings differ from the stored golangci-lint findings | - | - | - | - | - |
| v2fly/v2ray-core | Excluded | wave 2: vxc noop findings differ from the stored golangci-lint findings | - | - | - | - | - |
| v2fly/v2ray-core | Excluded | wave 3: vxc cold findings differ from the stored golangci-lint findings | - | - | - | - | - |
| v2fly/v2ray-core | Excluded | wave 3: vxc edit findings differ from the stored golangci-lint findings | - | - | - | - | - |
| v2fly/v2ray-core | Excluded | wave 3: vxc noop findings differ from the stored golangci-lint findings | - | - | - | - | - |
| v2ray/v2ray-core | 3 | AMD EPYC 7763 64-Core Processor | 4 | 23.45 / 36.66 | 1.563x [1.1105, 2.0165] | 1.847x [1.2508, 2.4423] | 1.731x [1.0929, 2.3686] |
| v2ray/v2ray-core | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| vxcontrol/pentagi | 3 | AMD EPYC 9V74 80-Core Processor | 5 | 48.71 / 125.64 | 2.579x [1.8321, 3.3266] | 8.120x [5.5001, 10.7390] | 1.730x [1.0925, 2.3678] |
| vxcontrol/pentagi | Excluded | no repository median: aggregate too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave | - | - | - | - | - |
| zeromicro/go-zero | 1 | AMD EPYC 9V74 80-Core Processor | 3 | 8.28 / 113.33 | 13.687x [9.7220, 17.6524] | 3.897x [2.6395, 5.1536] | 2.694x [1.7015, 3.6874] |
| zeromicro/go-zero | 2 | AMD EPYC 9V74 80-Core Processor | 3 | 8.66 / 113.33 | 13.087x [9.2954, 16.8778] | 3.988x [2.7016, 5.2749] | 2.694x [1.7015, 3.6874] |
| zeromicro/go-zero | 3 | AMD EPYC 7763 64-Core Processor | 5 | 11.40 / 141.49 | 12.411x [8.8158, 16.0070] | 3.695x [2.5031, 4.8874] | 2.600x [1.6418, 3.5581] |
| zeromicro/go-zero | Excluded | no repository median: aggregate missing: missing records (golangci=0, vxc=3) | - | - | - | - | - |

native shadow: 0 of 111 reused sides have >=3 stored jobs with the live native; 440 stored lines have no native

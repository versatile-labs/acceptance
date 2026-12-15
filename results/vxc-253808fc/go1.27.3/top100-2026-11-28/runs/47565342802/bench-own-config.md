# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-253808fc` (vxc `253808fccd66`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/47565342802
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/47557481871
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 232 | **Global modal CPU:** `AMD EPYC 7763 64-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 7763 64-Core Processor | 4 | 90 | 15983 / 15983 |
| AMD EPYC 9V74 80-Core Processor | 4 | 56 | 15983 / 15983 |
| AMD EPYC 9V45 96-Core Processor | 4 | 44 | 15983 / 15983 |
| Intel(R) Xeon(R) 6975P-C | 4 | 23 | 15700 / 15700 |
| INTEL(R) XEON(R) PLATINUM 8573C | 4 | 14 | 15982 / 15982 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 4 | 3 | 15982 / 15982 |
| Intel(R) Xeon(R) 6973P-C | 4 | 2 | 15982 / 15982 |

> **Noise band not measured, verdicts not assessed.** No A/A pair produced a usable band, so no ratio is classified as faster, slower or tie; the ratios below are raw medians.

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, matched by the toolchain cohort. Each band needs 3 pairs from at least 2 repositories per tool. The largest observed deviation has a 5% floor. Native and fallback have independent bands.

| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gohugoio/hugo | golangci | cold | AMD EPYC 9V45 96-Core Processor | 1 | 0.992x (0.992..0.992) | 0.992x (0.992..0.992) | 0.984x (0.984..0.984) |
| gohugoio/hugo | golangci | edit | AMD EPYC 9V45 96-Core Processor | 1 | 1.062x (1.062..1.062) | 1.043x (1.043..1.043) | 1.029x (1.029..1.029) |
| gohugoio/hugo | golangci | noop | AMD EPYC 9V45 96-Core Processor | 1 | 1.047x (1.047..1.047) | 1.052x (1.052..1.052) | 0.981x (0.981..0.981) |
| gohugoio/hugo | vxc | cold | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 2 | 1.032x (1.001..1.066) | 1.021x (1.020..1.022) | 1.027x (0.993..1.062) |
| gohugoio/hugo | vxc | edit | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 2 | 1.036x (1.011..1.064) | 1.020x (1.016..1.024) | 1.050x (1.040..1.061) |
| gohugoio/hugo | vxc | noop | AMD EPYC 7763 64-Core Processor, INTEL(R) XEON(R) PLATINUM 8573C | 2 | 1.036x (1.022..1.048) | 1.021x (1.014..1.027) | 1.148x (1.106..1.192) |
| spf13/cobra | golangci | cold | AMD EPYC 7763 64-Core Processor | 1 | 0.973x (0.973..0.973) | 0.991x (0.991..0.991) | 1.044x (1.044..1.044) |
| spf13/cobra | golangci | edit | AMD EPYC 7763 64-Core Processor | 1 | 1.010x (1.010..1.010) | 1.003x (1.003..1.003) | 1.007x (1.007..1.007) |
| spf13/cobra | golangci | noop | AMD EPYC 7763 64-Core Processor | 1 | 1.000x (1.000..1.000) | 0.971x (0.971..0.971) | 1.022x (1.022..1.022) |
| spf13/cobra | vxc | cold | AMD EPYC 7763 64-Core Processor | 1 | 0.897x (0.897..0.897) | 0.966x (0.966..0.966) | 1.007x (1.007..1.007) |
| spf13/cobra | vxc | edit | AMD EPYC 7763 64-Core Processor | 1 | 0.852x (0.852..0.852) | 0.992x (0.992..0.992) | 0.943x (0.943..0.943) |
| spf13/cobra | vxc | noop | AMD EPYC 7763 64-Core Processor | 1 | 0.929x (0.929..0.929) | 0.960x (0.960..0.960) | 0.991x (0.991..0.991) |


## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **0 / 100** (not comparable: 100 — tool failed: 0, same-work: 33, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 67, missing: 0). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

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
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gohugoio/hugo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/vault | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| istio/istio | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| router-for-me/CLIProxyAPI | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/terraform | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| halfrost/LeetCode-Go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| jesseduffield/lazygit | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| rclone/rclone | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ollama/ollama | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| etcd-io/etcd | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| authelia/authelia | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| The-Vibe-Company/quivr | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| grafana/k6 | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| usememos/memos | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| helm/helm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| docker/compose | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| schollz/croc | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gitleaks/gitleaks | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| evanw/esbuild | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| nektos/act | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| iawia002/lux | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| micro-editor/micro | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| go-playground/validator | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XIU2/CloudflareSpeedTest | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gohugoio/hugo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/vault | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| istio/istio | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| router-for-me/CLIProxyAPI | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/terraform | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| halfrost/LeetCode-Go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| jesseduffield/lazygit | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| rclone/rclone | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ollama/ollama | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| etcd-io/etcd | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| authelia/authelia | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| The-Vibe-Company/quivr | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| grafana/k6 | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| usememos/memos | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| helm/helm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| docker/compose | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| schollz/croc | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gitleaks/gitleaks | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| evanw/esbuild | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| nektos/act | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| iawia002/lux | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| micro-editor/micro | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| go-playground/validator | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XIU2/CloudflareSpeedTest | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gohugoio/hugo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/vault | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| istio/istio | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| router-for-me/CLIProxyAPI | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/terraform | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| halfrost/LeetCode-Go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| jesseduffield/lazygit | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | same-work: cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diag |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| rclone/rclone | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ollama/ollama | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| etcd-io/etcd | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| authelia/authelia | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| The-Vibe-Company/quivr | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| grafana/k6 | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| usememos/memos | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| helm/helm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| docker/compose | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| schollz/croc | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gitleaks/gitleaks | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| evanw/esbuild | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| nektos/act | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| iawia002/lux | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| labstack/echo | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| micro-editor/micro | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| go-playground/validator | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/viper | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XIU2/CloudflareSpeedTest | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |

## Not comparable repositories (100)

| Repository | Kind | Reason |
| --- | --- | --- |
| pingcap/tidb | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| traefik/traefik | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| gohugoio/hugo | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| tailscale/tailscale | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| kubernetes/kubernetes | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/vault | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| istio/istio | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| k3s-io/k3s | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| cockroachdb/cockroach | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| milvus-io/milvus | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| go-gitea/gitea | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| yetone/magpie | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | same-work | parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | same-work | parity verdict is known |
| infiniflow/ragflow | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| photoprism/photoprism | same-work | acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | same-work | acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| router-for-me/CLIProxyAPI | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/consul | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| hashicorp/terraform | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| opentofu/opentofu | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| halfrost/LeetCode-Go | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| goharbor/harbor | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| ethereum/go-ethereum | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| jesseduffield/lazygit | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2fly/v2ray-core | same-work | cold normalized diagnostics differ between tools; edit normalized diagnostics differ between tools; noop normalized diagnostics differ between tools |
| SagerNet/sing-box | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| rclone/rclone | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| ollama/ollama | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| QuantumNous/new-api | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| projectdiscovery/nuclei | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| etcd-io/etcd | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| authelia/authelia | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| XTLS/Xray-core | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| zeromicro/go-zero | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| The-Vibe-Company/quivr | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| grafana/k6 | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| sipeed/picoclaw | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| AlistGo/alist | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| vxcontrol/pentagi | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| JuliusBrussee/caveman | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| v2ray/v2ray-core | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| alibaba/open-code-review | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| usememos/memos | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| restic/restic | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| helm/helm | too-few-runs | fewer than 3 valid same-job pairs (golangci=2, vxc=2); missing partner in the same wave |
| syncthing/syncthing | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gogs/gogs | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| juanfont/headscale | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| TheAlgorithms/Go | same-work | parity verdict is known |
| docker/compose | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| wailsapp/wails | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gofiber/fiber | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| fatedier/frp | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| github/github-mcp-server | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| binwiederhier/ntfy | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| segmentio/kafka-go | same-work | parity verdict is known |
| schollz/croc | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| gitleaks/gitleaks | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| go-gorm/gorm | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| evanw/esbuild | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| nektos/act | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| IceWhaleTech/CasaOS | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| robertkrimen/otto | same-work | parity verdict is known |
| charmbracelet/bubbletea | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| iawia002/lux | same-work | parity verdict is known |
| abiosoft/colima | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| labstack/echo | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| chubin/wttr.in | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| micro-editor/micro | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| junegunn/fzf | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| jesseduffield/lazydocker | same-work | parity verdict is known |
| go-playground/validator | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| ehang-io/nps | same-work | acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | same-work | parity verdict is known |
| glanceapp/glance | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/cobra | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| spf13/viper | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| avelino/awesome-go | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| XIU2/CloudflareSpeedTest | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| FiloSottile/mkcert | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

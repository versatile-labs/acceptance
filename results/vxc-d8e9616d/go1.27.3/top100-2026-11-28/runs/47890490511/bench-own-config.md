# GitHub-hosted 4-vCPU runners, both tools in one job per repository and wave, 3 runs, median of same-job ratios; indicative

- **Release:** `vxaccept-d8e9616d` (vxc `d8e9616df0a8`) | **Go:** `go version go1.27.3 linux/amd64` | **golangci-lint:** `golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown)`
- **Benchmark run:** https://github.com/versatile-labs/acceptance/actions/runs/47890490511
- **Parity reference:** https://github.com/versatile-labs/acceptance/actions/runs/47895631199
- **Runner label:** `ubuntu-latest` | **Total jobs collected:** 4 | **Global modal CPU:** `AMD EPYC 9V45 96-Core Processor` (4 vCPU)

## Runner hardware distribution

| CPU model | vCPUs | Jobs | RAM MiB (min / max) |
| --- | --- | --- | --- |
| AMD EPYC 9V45 96-Core Processor | 4 | 2 | 15983 / 15983 |
| AMD EPYC 9V74 80-Core Processor | 4 | 1 | 15983 / 15983 |
| Intel(R) Xeon(R) 6973P-C | 4 | 1 | 15982 / 15982 |

> **Noise band not measured, verdicts not assessed.** No A/A pair produced a usable band, so no ratio is classified as faster, slower or tie; the ratios below are raw medians.

> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: their wall, CPU and memory include a full `golangci-lint` run next to the typed engine.

## A/A noise check

Noise band not measured: no A/A repository was included in this run.

## Tool failures

A timeout, OOM or crash of one tool is a result, not a missing data point. Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` and left out of the medians.

| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| golangci | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vxc | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Overall summary (native lint only)

Comparable repositories: **0 / 96** (not comparable: 96 — tool failed: 0, same-work: 26, machine or toolchain mismatch inside a job: 0, not paired in one job: 0, fewer than 3 valid runs: 1, missing: 69). vxlint delegated to golangci-lint in 0 comparable repositories (marked `*`).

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
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: repository missing from parity summary |
| traefik/traefik | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| hashicorp/vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| istio/istio | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=1, vxc=0) |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=1, vxc=0) |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| router-for-me/CLIProxyAPI | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| hashicorp/terraform | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| halfrost/LeetCode-Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| jesseduffield/lazygit | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| rclone/rclone | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| ollama/ollama | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| etcd-io/etcd | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| authelia/authelia | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| zeromicro/go-zero | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| The-Vibe-Company/quivr | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| grafana/k6 | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| usememos/memos | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| restic/restic | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| helm/helm | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| gogs/gogs | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| docker/compose | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| schollz/croc | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| gitleaks/gitleaks | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| evanw/esbuild | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| nektos/act | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| iawia002/lux | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| labstack/echo | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| micro-editor/micro | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-playground/validator | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| spf13/viper | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| XIU2/CloudflareSpeedTest | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |

## Per-repository results — edit

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: repository missing from parity summary |
| traefik/traefik | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| hashicorp/vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| istio/istio | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=1, vxc=0) |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=1, vxc=0) |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| router-for-me/CLIProxyAPI | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| hashicorp/terraform | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| halfrost/LeetCode-Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| jesseduffield/lazygit | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| rclone/rclone | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| ollama/ollama | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| etcd-io/etcd | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| authelia/authelia | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| zeromicro/go-zero | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| The-Vibe-Company/quivr | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| grafana/k6 | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| usememos/memos | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| restic/restic | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| helm/helm | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| gogs/gogs | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| docker/compose | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| schollz/croc | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| gitleaks/gitleaks | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| evanw/esbuild | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| nektos/act | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| iawia002/lux | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| labstack/echo | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| micro-editor/micro | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-playground/validator | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| spf13/viper | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| XIU2/CloudflareSpeedTest | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |

## Per-repository results — noop

| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | Wall ratio | CPU ratio | Mem ratio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pingcap/tidb | - | 0/0 | - | - | - | - | - | same-work: repository missing from parity summary |
| traefik/traefik | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| tailscale/tailscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| kubernetes/kubernetes | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| hashicorp/vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| istio/istio | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| k3s-io/k3s | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| cockroachdb/cockroach | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=1, vxc=0) |
| milvus-io/milvus | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=1, vxc=0) |
| go-gitea/gitea | - | 0/0 | - | - | - | - | - | too-few-runs: fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| yetone/magpie | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | - | 0/0 | - | - | - | - | - | same-work: parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | - | 0/0 | - | - | - | - | - | same-work: parity verdict is known |
| infiniflow/ragflow | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| photoprism/photoprism | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| router-for-me/CLIProxyAPI | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| hashicorp/consul | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| hashicorp/terraform | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| opentofu/opentofu | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| halfrost/LeetCode-Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| goharbor/harbor | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| jesseduffield/lazygit | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| v2fly/v2ray-core | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| SagerNet/sing-box | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| rclone/rclone | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| ollama/ollama | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| QuantumNous/new-api | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| projectdiscovery/nuclei | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| etcd-io/etcd | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| authelia/authelia | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| XTLS/Xray-core | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| zeromicro/go-zero | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| The-Vibe-Company/quivr | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| grafana/k6 | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| sipeed/picoclaw | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| AlistGo/alist | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| vxcontrol/pentagi | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| v2ray/v2ray-core | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| alibaba/open-code-review | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| usememos/memos | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| restic/restic | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| helm/helm | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| syncthing/syncthing | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| gogs/gogs | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| juanfont/headscale | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| TheAlgorithms/Go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| docker/compose | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| wailsapp/wails | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| gofiber/fiber | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| fatedier/frp | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| github/github-mcp-server | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| binwiederhier/ntfy | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| segmentio/kafka-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| schollz/croc | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| gitleaks/gitleaks | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-gorm/gorm | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| evanw/esbuild | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| nektos/act | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| IceWhaleTech/CasaOS | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| robertkrimen/otto | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| iawia002/lux | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| abiosoft/colima | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| labstack/echo | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| chubin/wttr.in | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| micro-editor/micro | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| junegunn/fzf | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| jesseduffield/lazydocker | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| go-playground/validator | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| ehang-io/nps | - | 0/0 | - | - | - | - | - | same-work: acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| glanceapp/glance | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| spf13/viper | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| avelino/awesome-go | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| XIU2/CloudflareSpeedTest | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |
| FiloSottile/mkcert | - | 0/0 | - | - | - | - | - | missing: missing records (golangci=0, vxc=0) |

## Not comparable repositories (96)

| Repository | Kind | Reason |
| --- | --- | --- |
| pingcap/tidb | same-work | repository missing from parity summary |
| traefik/traefik | missing | missing records (golangci=0, vxc=0) |
| tailscale/tailscale | missing | missing records (golangci=0, vxc=0) |
| kubernetes/kubernetes | missing | missing records (golangci=0, vxc=0) |
| hashicorp/vault | missing | missing records (golangci=0, vxc=0) |
| istio/istio | missing | missing records (golangci=0, vxc=0) |
| k3s-io/k3s | missing | missing records (golangci=0, vxc=0) |
| cockroachdb/cockroach | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| netdata/netdata | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| moby/moby | missing | missing records (golangci=1, vxc=0) |
| milvus-io/milvus | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| aquasecurity/trivy | missing | missing records (golangci=1, vxc=0) |
| go-gitea/gitea | too-few-runs | fewer than 3 valid same-job pairs (golangci=1, vxc=1); missing partner in the same wave |
| yetone/magpie | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| mudler/LocalAI | same-work | parity run failed: golangci, vxc-readthrough |
| seaweedfs/seaweedfs | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| Tencent/WeKnora | same-work | parity verdict is known |
| infiniflow/ragflow | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| harness/harness | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| Wei-Shaw/sub2api | missing | missing records (golangci=0, vxc=0) |
| photoprism/photoprism | same-work | acceptance reported typecheck diagnostics on golangci (3) |
| netbirdio/netbird | same-work | acceptance reported typecheck diagnostics on golangci (2) |
| multica-ai/multica | missing | missing records (golangci=0, vxc=0) |
| router-for-me/CLIProxyAPI | missing | missing records (golangci=0, vxc=0) |
| hashicorp/consul | missing | missing records (golangci=0, vxc=0) |
| hashicorp/terraform | missing | missing records (golangci=0, vxc=0) |
| opentofu/opentofu | missing | missing records (golangci=0, vxc=0) |
| halfrost/LeetCode-Go | missing | missing records (golangci=0, vxc=0) |
| goharbor/harbor | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| podman-container-tools/podman | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| jesseduffield/lazygit | missing | missing records (golangci=0, vxc=0) |
| v2fly/v2ray-core | missing | missing records (golangci=0, vxc=0) |
| SagerNet/sing-box | missing | missing records (golangci=0, vxc=0) |
| rclone/rclone | missing | missing records (golangci=0, vxc=0) |
| ollama/ollama | missing | missing records (golangci=0, vxc=0) |
| QuantumNous/new-api | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| MHSanaei/3x-ui | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| cli/cli | missing | missing records (golangci=0, vxc=0) |
| projectdiscovery/nuclei | missing | missing records (golangci=0, vxc=0) |
| etcd-io/etcd | missing | missing records (golangci=0, vxc=0) |
| authelia/authelia | missing | missing records (golangci=0, vxc=0) |
| XTLS/Xray-core | missing | missing records (golangci=0, vxc=0) |
| zeromicro/go-zero | missing | missing records (golangci=0, vxc=0) |
| The-Vibe-Company/quivr | missing | missing records (golangci=0, vxc=0) |
| grafana/k6 | missing | missing records (golangci=0, vxc=0) |
| sipeed/picoclaw | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| kubernetes/minikube | missing | missing records (golangci=0, vxc=0) |
| AlistGo/alist | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| 1Panel-dev/1Panel | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| prometheus/prometheus | missing | missing records (golangci=0, vxc=0) |
| vxcontrol/pentagi | missing | missing records (golangci=0, vxc=0) |
| v2ray/v2ray-core | missing | missing records (golangci=0, vxc=0) |
| alibaba/open-code-review | missing | missing records (golangci=0, vxc=0) |
| usememos/memos | missing | missing records (golangci=0, vxc=0) |
| restic/restic | missing | missing records (golangci=0, vxc=0) |
| helm/helm | missing | missing records (golangci=0, vxc=0) |
| syncthing/syncthing | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| derailed/k9s | missing | missing records (golangci=0, vxc=0) |
| gogs/gogs | missing | missing records (golangci=0, vxc=0) |
| juanfont/headscale | missing | missing records (golangci=0, vxc=0) |
| TheAlgorithms/Go | missing | missing records (golangci=0, vxc=0) |
| docker/compose | missing | missing records (golangci=0, vxc=0) |
| wailsapp/wails | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| caddyserver/caddy | missing | missing records (golangci=0, vxc=0) |
| gofiber/fiber | missing | missing records (golangci=0, vxc=0) |
| fatedier/frp | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| beego/beego | missing | missing records (golangci=0, vxc=0) |
| github/github-mcp-server | missing | missing records (golangci=0, vxc=0) |
| binwiederhier/ntfy | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| danielmiessler/Fabric | missing | missing records (golangci=0, vxc=0) |
| segmentio/kafka-go | missing | missing records (golangci=0, vxc=0) |
| schollz/croc | missing | missing records (golangci=0, vxc=0) |
| gitleaks/gitleaks | missing | missing records (golangci=0, vxc=0) |
| go-gorm/gorm | missing | missing records (golangci=0, vxc=0) |
| evanw/esbuild | missing | missing records (golangci=0, vxc=0) |
| nektos/act | missing | missing records (golangci=0, vxc=0) |
| IceWhaleTech/CasaOS | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| wagoodman/dive | missing | missing records (golangci=0, vxc=0) |
| robertkrimen/otto | missing | missing records (golangci=0, vxc=0) |
| charmbracelet/bubbletea | missing | missing records (golangci=0, vxc=0) |
| iawia002/lux | missing | missing records (golangci=0, vxc=0) |
| abiosoft/colima | missing | missing records (golangci=0, vxc=0) |
| labstack/echo | missing | missing records (golangci=0, vxc=0) |
| chubin/wttr.in | same-work | acceptance reported typecheck diagnostics on golangci (1) |
| gin-gonic/gin | missing | missing records (golangci=0, vxc=0) |
| micro-editor/micro | missing | missing records (golangci=0, vxc=0) |
| junegunn/fzf | missing | missing records (golangci=0, vxc=0) |
| jesseduffield/lazydocker | missing | missing records (golangci=0, vxc=0) |
| go-playground/validator | missing | missing records (golangci=0, vxc=0) |
| ehang-io/nps | same-work | acceptance reported typecheck diagnostics on golangci (2) |
| 99designs/aws-vault | missing | missing records (golangci=0, vxc=0) |
| glanceapp/glance | missing | missing records (golangci=0, vxc=0) |
| spf13/viper | missing | missing records (golangci=0, vxc=0) |
| avelino/awesome-go | missing | missing records (golangci=0, vxc=0) |
| XIU2/CloudflareSpeedTest | missing | missing records (golangci=0, vxc=0) |
| FiloSottile/mkcert | missing | missing records (golangci=0, vxc=0) |

## Excluded records (vCPU count, or CPU differs inside a job): 0

None — every record ran on the expected vCPU count and matched its job partner.

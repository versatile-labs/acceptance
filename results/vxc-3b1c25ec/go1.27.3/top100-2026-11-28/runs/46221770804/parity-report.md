# Acceptance run 2026-11-29-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept -- -only moby/moby,multica-ai/multica,mudler/LocalAI,Wei-Shaw/sub2api,yetone/magpie,photoprism/photoprism,harness/harness,hashicorp/vault,seaweedfs/seaweedfs,k3s-io/k3s,cockroachdb/cockroach,prometheus/prometheus,rclone/rclone,charmbracelet/bubbletea,authelia/authelia,go-playground/validator,jesseduffield/lazydocker,TheAlgorithms/Go,robertkrimen/otto,99designs/aws-vault,segmentio/kafka-go,avelino/awesome-go,ollama/ollama,JuliusBrussee/caveman,fatedier/frp,syncthing/syncthing,gin-gonic/gin,junegunn/fzf,jesseduffield/lazygit,caddyserver/caddy,nektos/act,usememos/memos,FiloSottile/mkcert,alibaba/open-code-review,wagoodman/dive,etcd-io/etcd,QuantumNous/new-api,ethereum/go-ethereum,MHSanaei/3x-ui,AlistGo/alist,hashicorp/terraform,gogs/gogs,cli/cli,v2ray/v2ray-core,juanfont/headscale,spf13/cobra,danielmiessler/Fabric,XTLS/Xray-core,schollz/croc,gofiber/fiber,SagerNet/sing-box,evanw/esbuild,go-gorm/gorm,aquasecurity/trivy,The-Vibe-Company/quivr,docker/compose,istio/istio,glanceapp/glance,IceWhaleTech/CasaOS,1Panel-dev/1Panel,restic/restic,wailsapp/wails,binwiederhier/ntfy,derailed/k9s,vxcontrol/pentagi,v2fly/v2ray-core,github/github-mcp-server,ehang-io/nps,halfrost/LeetCode-Go,zeromicro/go-zero,podman-container-tools/podman,projectdiscovery/nuclei,labstack/echo,beego/beego,grafana/k6,kubernetes/minikube,iawia002/lux,abiosoft/colima,gitleaks/gitleaks,opentofu/opentofu,chubin/wttr.in,spf13/viper,helm/helm,XIU2/CloudflareSpeedTest,sipeed/picoclaw,hashicorp/consul,micro-editor/micro,goharbor/harbor`. Go: go1.27.3.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown) | `4c3d751538401771362f3b9ae0be09346b550007bbf21ee473cfa9f1a6a585fb` |
| vxc | vxc (devel) (commit 3b1c25ecd329860c01678b29c6f673af659e6915) | `fed56b0f628eedc81b1e1304434702a798540feb4e592aa7797889ac7286a3e1` |
| vxlint | vxlint (devel) (commit 3b1c25ecd329860c01678b29c6f673af659e6915) | `4045aa3e0974963b6dc5edded0201fc3c2d318b32c77b6482dc73362001b3d78` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), gci v0.14.0 with the toolchain's standard packages, golines (github... | `7c7caed420e9fef7511f378b1fa0abecdadb5fbbd223cddbd6b985d787b0f774` |

Repositories: 88 run, 0 excluded. Verdicts: different 22, identical 154. Differences: known 305, missing-linter 1846, message 118, extra-finding 8, missing-finding 1846, exit-code 4.

| vxc path | identical | different | failed |
| --- | ---: | ---: | ---: |
| vxc-readthrough | 77 | 10 | 1 |
| vxc-migrate | 77 | 10 | 1 |

Failed: a side of the comparison failed (a step did not run, exited with an error, or left no output), so it is never identical; it is counted apart from different.

## Causes across repositories

Every difference that is not known, grouped by the first line of `accept/causes.jsonl` that matches it, or by class, linter and check when none does (`auto/...`), ranked by the repositories it hits. 7 causes; the first 7:

| # | Cause | Issue | Repos | readthrough / migrate | Differences | Example |
| ---: | --- | --- | ---: | --- | ---: | --- |
| 1 | `file-go-version`: typed analyzers ignore the file's Go version: govet inline and staticcheck SA1019 differ on modules with an older go directive | [#1048](https://github.com/versatile-sh/vxc/issues/1048) | 7 | 7 / 7 | 116 | segmentio/kafka-go (vxc-readthrough): `compress/compress_test.go:304:25` govet: golangci-lint "inline: cannot inline call to ioutil.NopCloser (declared using... |
| 2 | `typecheck-unloadable`: a package does not load at the pinned commit (embed pattern of a build output, cgo header, generated package missing): golangci-lint reports a typecheck find... | [#1083](https://github.com/versatile-sh/vxc/issues/1083) | 2 | 2 / 2 | 12 | photoprism/photoprism (vxc-readthrough): `internal/thumb/filter.go:4:2` typecheck (golangci only): "could not import github.com/davidbyttow/govips/v2/vips (-... |
| 3 | `migrate-not-ported`: vxc migrate drops linters it cannot port (no delegation from vxc.yml), so their findings are missing | [#1034](https://github.com/versatile-sh/vxc/issues/1034) | 1 | 0 / 1 | 1845 | robertkrimen/otto (vxc-migrate): `ast/comments.go:111:15` exhaustruct_v5 (golangci only): "ast.Comments is missing fields Comments, Current, future, wasLineB... |
| 4 | `auto/missing-finding/wsl_v5`: missing-finding/wsl_v5 (no cause line matched) |  | 1 | 1 / 0 | 1651 | robertkrimen/otto (vxc-readthrough): `ast/comments.go:183:2` wsl_v5 (golangci only): "missing whitespace above this line (invalid statement above range)" |
| 5 | `auto/missing-finding/exhaustruct_v5`: missing-finding/exhaustruct_v5 (no cause line matched) |  | 1 | 1 / 0 | 194 | robertkrimen/otto (vxc-readthrough): `ast/comments.go:111:15` exhaustruct_v5 (golangci only): "ast.Comments is missing fields Comments, Current, future, wasL... |
| 6 | `auto/exit-code`: exit-code: a side failed or the exit codes differ (no cause line matched) |  | 1 | 1 / 1 | 2 | mudler/LocalAI (vxc-readthrough): vxc-readthrough failed: lint exited 7 ; level=warning msg="Can't process result by diff processor: git merge-base origin/ma... |
| 7 | `base-fails`: golangci-lint itself fails on the tree (typecheck of generated sources that are not built): the base side failed, so the comparison cannot be identical | [#1061](https://github.com/versatile-sh/vxc/issues/1061) | 1 | 1 / 1 | 2 | mudler/LocalAI (vxc-readthrough): golangci failed: lint exited 7 ; level=error msg="[linters_context] typechecking error: no non-test Go files in $ACCEPT_CAC... |

## Repositories

| Repository | Stars | Config | Go files | vxc path | Verdict | Matched | golangci-lint | vxlint | Differences | fmt files (gl / vx) | lint wall s (gl / vx) | lint CPU s (gl / vx) | peak RSS MiB (gl / vx) |
| --- | ---: | --- | ---: | --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| prometheus/prometheus | 67907 | v2 | 769 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 326.7 / 24.5 | 1208.4 / 87.3 | 12851 / 2475 |
| prometheus/prometheus | 67907 | v2 | 769 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 326.7 / 9.1 | 1208.4 / 30.5 | 12851 / 2569 |
| rclone/rclone | 61331 | v2 | 1226 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 161.4 / 24.8 | 590.1 / 80.9 | 5417 / 3143 |
| rclone/rclone | 61331 | v2 | 1226 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 161.4 / 19.2 | 590.1 / 60.0 | 5417 / 2859 |
| charmbracelet/bubbletea | 45904 | v2 | 126 | vxc-readthrough | identical | 0 | 0 | 0 | none | 2 / no fmt step (formatter findings 0 / 0) | 9.4 / 1.6 | 27.8 / 5.1 | 326 / 568 |
| charmbracelet/bubbletea | 45904 | v2 | 126 | vxc-migrate | identical | 0 | 0 | 0 | none | 2 / 2 | 9.4 / 1.0 | 27.8 / 2.7 | 326 / 306 |
| authelia/authelia | 29756 | v2 | 1083 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 200.9 / 119.2 | 636.6 / 380.5 | 5592 / 2751 |
| authelia/authelia | 29756 | v2 | 1083 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 200.9 / 22.3 | 636.6 / 49.5 | 5592 / 2715 |
| go-playground/validator | 20250 | v2 | 86 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 22.5 / 2.9 | 76.1 / 8.4 | 546 / 479 |
| go-playground/validator | 20250 | v2 | 86 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 22.5 / 1.3 | 76.1 / 3.9 | 546 / 519 |
| jesseduffield/lazydocker | 53473 | v1 | 87 | vxc-readthrough | identical | 6 | 36 | 6 | known 30 | 0 / no fmt step (formatter findings 0 / 0) | 30.4 / 4.4 | 102.1 / 14.5 | 630 / 569 |
| jesseduffield/lazydocker | 53473 | v1 | 87 | vxc-migrate | identical | 6 | 36 | 6 | known 30 | 0 / 0 | 30.4 / 1.2 | 102.1 / 3.7 | 630 / 387 |
| TheAlgorithms/Go | 18278 | v1 | 494 | vxc-readthrough | identical | 0 | 32 | 0 | known 33 | 0 / no fmt step (formatter findings 0 / 0) | 9.2 / 1.0 | 31.2 / 2.8 | 320 / 371 |
| TheAlgorithms/Go | 18278 | v1 | 494 | vxc-migrate | identical | 0 | 32 | 0 | known 33 | 0 / 0 | 9.2 / 0.4 | 31.2 / 1.2 | 320 / 185 |
| robertkrimen/otto | 8464 | v1 | 135 | vxc-readthrough | different | 415 | 2265 | 416 | known 6, missing-finding 1845 | 1 / no fmt step (formatter findings 1 / 1) | 27.1 / 4.1 | 87.6 / 13.6 | 923 / 641 |
| robertkrimen/otto | 8464 | v1 | 135 | vxc-migrate | different | 415 | 2265 | 416 | known 6, missing-linter 1845 | 1 / 1 | 27.1 / 3.1 | 87.6 / 8.5 | 923 / 483 |
| 99designs/aws-vault | 8994 | v1 | 55 | vxc-readthrough | identical | 147 | 198 | 147 | known 51 | 0 / no fmt step (formatter findings 0 / 0) | 21.1 / 2.8 | 67.6 / 7.6 | 1488 / 539 |
| 99designs/aws-vault | 8994 | v1 | 55 | vxc-migrate | identical | 147 | 198 | 147 | known 51 | 0 / 0 | 21.1 / 1.5 | 67.6 / 4.3 | 1488 / 451 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-readthrough | different | 32 | 52 | 44 | known 8, message 12 | 6 / no fmt step (formatter findings 4 / 4) | 27.5 / 4.4 | 92.2 / 14.5 | 488 / 595 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-migrate | different | 32 | 52 | 44 | known 8, message 12 | 6 / 6 | 27.5 / 3.2 | 92.2 / 8.2 | 488 / 502 |
| avelino/awesome-go | 196388 | none | 19 | vxc-readthrough | identical | 8 | 8 | 8 | none | 1 / no fmt step (formatter findings 0 / 0) | 17.1 / 2.6 | 55.1 / 6.4 | 403 / 562 |
| avelino/awesome-go | 196388 | none | 19 | vxc-migrate | identical | 8 | 8 | 8 | none | 1 / 1 | 17.1 / 0.2 | 55.1 / 0.4 | 403 / 140 |
| ollama/ollama | 188337 | v2 | 1179 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 130.6 / 70.0 | 466.7 / 192.6 | 2056 / 2347 |
| ollama/ollama | 188337 | v2 | 1179 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 130.6 / 13.1 | 466.7 / 45.8 | 2056 / 2216 |
| JuliusBrussee/caveman | 123340 | none | 712 | vxc-readthrough | identical | 662 | 662 | 662 | none | 9 / no fmt step (formatter findings 0 / 0) | 68.0 / 13.6 | 241.6 / 37.0 | 2413 / 2582 |
| JuliusBrussee/caveman | 123340 | none | 712 | vxc-migrate | identical | 662 | 662 | 662 | none | 9 / 9 | 68.0 / 4.5 | 241.6 / 14.4 | 2413 / 1410 |
| fatedier/frp | 110838 | v2 | 383 | vxc-readthrough | identical | 1 | 1 | 2 | known 1 | 1 / no fmt step (formatter findings 0 / 0) | 51.7 / 8.5 | 183.0 / 29.9 | 742 / 1019 |
| fatedier/frp | 110838 | v2 | 383 | vxc-migrate | identical | 1 | 1 | 2 | known 1 | 1 / 1 | 51.7 / 2.8 | 183.0 / 8.4 | 742 / 790 |
| syncthing/syncthing | 90932 | v2 | 548 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 76.6 / 43.7 | 195.7 / 71.7 | 527 / 1648 |
| syncthing/syncthing | 90932 | v2 | 548 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 76.6 / 10.2 | 195.7 / 32.4 | 527 / 1947 |
| gin-gonic/gin | 89605 | v2 | 99 | vxc-readthrough | identical | 9 | 9 | 9 | none | 3 / no fmt step (formatter findings 1 / 1) | 34.3 / 3.8 | 116.7 / 12.2 | 1145 / 560 |
| gin-gonic/gin | 89605 | v2 | 99 | vxc-migrate | identical | 9 | 9 | 9 | none | 3 / 3 | 34.3 / 0.8 | 116.7 / 2.1 | 1145 / 420 |
| junegunn/fzf | 84522 | none | 91 | vxc-readthrough | identical | 132 | 132 | 132 | none | 0 / no fmt step (formatter findings 0 / 0) | 17.0 / 3.0 | 56.5 / 8.2 | 404 / 474 |
| junegunn/fzf | 84522 | none | 91 | vxc-migrate | identical | 132 | 132 | 132 | none | 0 / 0 | 17.0 / 1.1 | 56.5 / 2.8 | 404 / 338 |
| jesseduffield/lazygit | 84138 | v2 | 1366 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 54.4 / 9.0 | 191.2 / 30.1 | 2936 / 1628 |
| jesseduffield/lazygit | 84138 | v2 | 1366 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 54.4 / 3.6 | 191.2 / 12.1 | 2936 / 1241 |
| caddyserver/caddy | 79637 | v2 | 429 | vxc-readthrough | identical | 0 | 0 | 0 | none | 22 / no fmt step (formatter findings 0 / 0) | 91.8 / 30.6 | 321.5 / 103.0 | 2158 / 2278 |
| caddyserver/caddy | 79637 | v2 | 429 | vxc-migrate | identical | 0 | 0 | 0 | none | 22 / 22 | 91.8 / 8.5 | 321.5 / 27.6 | 2158 / 1480 |
| nektos/act | 72815 | v2 | 151 | vxc-readthrough | identical | 3 | 3 | 3 | none | 0 / no fmt step (formatter findings 0 / 0) | 49.6 / 6.0 | 169.8 / 20.5 | 921 / 808 |
| nektos/act | 72815 | v2 | 151 | vxc-migrate | identical | 3 | 3 | 3 | none | 0 / 0 | 49.6 / 4.4 | 169.8 / 14.4 | 921 / 723 |
| moby/moby | 72316 | v2 | 2384 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 227.8 / 34.6 | 805.0 / 119.9 | 9091 / 2431 |
| moby/moby | 72316 | v2 | 2384 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 227.8 / 23.0 | 805.0 / 78.7 | 9091 / 2414 |
| usememos/memos | 64751 | v2 | 576 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 183.4 / 18.0 | 653.9 / 59.6 | 4242 / 2837 |
| usememos/memos | 64751 | v2 | 576 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 183.4 / 5.3 | 653.9 / 16.9 | 4242 / 1315 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-readthrough | different | 7 | 18 | 18 | message 11 | 0 / no fmt step (formatter findings 0 / 0) | 10.5 / 1.8 | 32.8 / 4.9 | 334 / 435 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-migrate | different | 7 | 18 | 18 | message 11 | 0 / 0 | 10.5 / 0.1 | 32.8 / 0.2 | 334 / 100 |
| multica-ai/multica | 58217 | none | 2986 | vxc-readthrough | identical | 3907 | 3907 | 3907 | none | 13 / no fmt step (formatter findings 0 / 0) | 196.6 / 19.2 | 672.3 / 59.1 | 3126 / 2854 |
| multica-ai/multica | 58217 | none | 2986 | vxc-migrate | identical | 3907 | 3907 | 3907 | none | 13 / 13 | 196.6 / 15.6 | 672.3 / 47.1 | 3126 / 2739 |
| alibaba/open-code-review | 56934 | none | 593 | vxc-readthrough | identical | 464 | 464 | 464 | none | 0 / no fmt step (formatter findings 0 / 0) | 66.5 / 5.0 | 242.3 / 17.8 | 1569 / 1126 |
| alibaba/open-code-review | 56934 | none | 593 | vxc-migrate | identical | 464 | 464 | 464 | none | 0 / 0 | 66.5 / 1.8 | 242.3 / 5.7 | 1569 / 702 |
| wagoodman/dive | 54773 | v2 | 145 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 52.4 / 5.4 | 184.0 / 16.7 | 841 / 628 |
| wagoodman/dive | 54773 | v2 | 145 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 52.4 / 0.8 | 184.0 / 1.9 | 841 / 276 |
| etcd-io/etcd | 52661 | none | 1107 | vxc-readthrough | identical | 65 | 65 | 65 | none | 0 / no fmt step (formatter findings 0 / 0) | 33.9 / 3.3 | 120.6 / 10.9 | 692 / 588 |
| etcd-io/etcd | 52661 | none | 1107 | vxc-migrate | identical | 65 | 65 | 65 | none | 0 / 0 | 33.9 / 0.7 | 120.6 / 1.7 | 692 / 333 |
| QuantumNous/new-api | 52662 | none | 1152 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 111.0 / 11.3 | 397.3 / 34.6 | 2280 / 2363 |
| QuantumNous/new-api | 52662 | none | 1152 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 111.0 / 4.5 | 397.3 / 14.5 | 2280 / 1424 |
| ethereum/go-ethereum | 51489 | v2 | 1472 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 205.7 / 69.2 | 729.7 / 243.9 | 2053 / 1442 |
| ethereum/go-ethereum | 51489 | v2 | 1472 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 205.7 / 22.2 | 729.7 / 50.6 | 2053 / 856 |
| MHSanaei/3x-ui | 50819 | v2 | 1145 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 158.6 / 58.2 | 558.6 / 119.3 | 5054 / 2073 |
| MHSanaei/3x-ui | 50819 | v2 | 1145 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 158.6 / 8.1 | 558.6 / 22.6 | 5054 / 2116 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-readthrough | different | 0 | 0 | 0 | exit-code 2 | 59 / no fmt step (formatter findings 0 / 0) | 213.4 / 56.2 | 803.5 / 122.8 | 945 / 3096 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-migrate | different | 0 | 0 | 0 | exit-code 2 | 59 / 59 | 213.4 / 20.4 | 803.5 / 64.6 | 945 / 2490 |
| AlistGo/alist | 50495 | none | 804 | vxc-readthrough | identical | 1 | 1 | 1 | none | 24 / no fmt step (formatter findings 0 / 0) | 120.2 / 60.4 | 381.8 / 141.9 | 712 / 1900 |
| AlistGo/alist | 50495 | none | 804 | vxc-migrate | identical | 1 | 1 | 1 | none | 24 / 24 | 120.2 / 24.1 | 381.8 / 86.4 | 712 / 1318 |
| hashicorp/terraform | 50369 | none | 2094 | vxc-readthrough | identical | 1927 | 1927 | 1927 | none | 0 / no fmt step (formatter findings 0 / 0) | 232.7 / 15.8 | 832.2 / 52.2 | 3528 / 2183 |
| hashicorp/terraform | 50369 | none | 2094 | vxc-migrate | identical | 1927 | 1927 | 1927 | none | 0 / 0 | 232.7 / 7.2 | 832.2 / 23.4 | 3528 / 2570 |
| gogs/gogs | 48011 | v2 | 499 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 93.8 / 11.7 | 341.9 / 40.8 | 3222 / 2401 |
| gogs/gogs | 48011 | v2 | 499 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 93.8 / 2.7 | 341.9 / 9.2 | 3222 / 1046 |
| cli/cli | 47276 | v2 | 1130 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 77.0 / 8.0 | 283.1 / 26.9 | 840 / 729 |
| cli/cli | 47276 | v2 | 1130 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 77.0 / 3.5 | 283.1 / 11.3 | 840 / 648 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-readthrough | different | 592 | 606 | 606 | message 14 | 130 / no fmt step (formatter findings 0 / 0) | 27.6 / 4.0 | 95.7 / 12.3 | 592 / 608 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-migrate | different | 592 | 606 | 606 | message 14 | 130 / 130 | 27.6 / 2.0 | 95.7 / 5.2 | 592 / 469 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-readthrough | identical | 12 | 12 | 15 | known 3 | 0 / no fmt step (formatter findings 0 / 0) | 336.6 / 49.0 | 993.7 / 156.1 | 7192 / 3693 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-migrate | identical | 12 | 12 | 15 | known 3 | 0 / 0 | 336.6 / 31.7 | 993.7 / 89.1 | 7192 / 3665 |
| juanfont/headscale | 46173 | v2 | 499 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 204.5 / 25.5 | 731.4 / 87.6 | 8095 / 2455 |
| juanfont/headscale | 46173 | v2 | 499 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 204.5 / 16.6 | 731.4 / 57.6 | 8095 / 2666 |
| spf13/cobra | 44859 | v2 | 36 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 14.4 / 2.9 | 44.5 / 7.9 | 282 / 436 |
| spf13/cobra | 44859 | v2 | 36 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 14.4 / 1.9 | 44.5 / 4.4 | 282 / 447 |
| danielmiessler/Fabric | 44790 | none | 269 | vxc-readthrough | identical | 316 | 316 | 316 | none | 0 / no fmt step (formatter findings 0 / 0) | 162.1 / 40.0 | 527.1 / 59.0 | 2563 / 1581 |
| danielmiessler/Fabric | 44790 | none | 269 | vxc-migrate | identical | 316 | 316 | 316 | none | 0 / 0 | 162.1 / 1.4 | 527.1 / 3.5 | 2563 / 574 |
| XTLS/Xray-core | 43210 | none | 1080 | vxc-readthrough | identical | 1653 | 1653 | 1653 | none | 0 / no fmt step (formatter findings 0 / 0) | 46.3 / 12.8 | 171.5 / 42.6 | 1173 / 1619 |
| XTLS/Xray-core | 43210 | none | 1080 | vxc-migrate | identical | 1653 | 1653 | 1653 | none | 0 / 0 | 46.3 / 9.1 | 171.5 / 32.1 | 1173 / 1169 |
| schollz/croc | 41065 | none | 240 | vxc-readthrough | identical | 607 | 607 | 607 | none | 1 / no fmt step (formatter findings 0 / 0) | 118.2 / 4.5 | 442.3 / 15.6 | 1068 / 690 |
| schollz/croc | 41065 | none | 240 | vxc-migrate | identical | 607 | 607 | 607 | none | 1 / 1 | 118.2 / 1.1 | 442.3 / 3.3 | 1068 / 534 |
| yetone/magpie | 42585 | none | 7285 | vxc-readthrough | identical | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 60.1 / 13.4 | 210.3 / 36.8 | 775 / 604 |
| yetone/magpie | 42585 | none | 7285 | vxc-migrate | identical | 1 | 1 | 1 | none | 2 / 2 | 60.1 / 13.5 | 210.3 / 37.1 | 775 / 621 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-readthrough | different | 0 | 1 | 3 | extra-finding 3, missing-finding 1 | 0 / no fmt step (formatter findings 0 / 0) | 139.1 / 66.9 | 419.9 / 135.5 | 2454 / 2831 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-migrate | different | 0 | 1 | 3 | missing-linter 1, extra-finding 3 | 0 / 0 | 139.1 / 20.6 | 419.9 / 70.3 | 2454 / 2899 |
| gofiber/fiber | 40344 | v2 | 425 | vxc-readthrough | identical | 8 | 8 | 8 | none | 0 / no fmt step (formatter findings 0 / 0) | 74.3 / 50.8 | 261.1 / 179.8 | 3161 / 3835 |
| gofiber/fiber | 40344 | v2 | 425 | vxc-migrate | identical | 8 | 8 | 8 | none | 0 / 0 | 74.3 / 21.9 | 261.1 / 69.5 | 3161 / 3241 |
| SagerNet/sing-box | 40390 | v2 | 1235 | vxc-readthrough | identical | 0 | 0 | 2 | known 3 | 0 / no fmt step (formatter findings 0 / 0) | 130.1 / 14.7 | 461.4 / 46.0 | 1657 / 1807 |
| SagerNet/sing-box | 40390 | v2 | 1235 | vxc-migrate | identical | 0 | 0 | 2 | known 3 | 0 / 0 | 130.1 / 8.2 | 461.4 / 23.5 | 1657 / 1009 |
| evanw/esbuild | 40195 | none | 157 | vxc-readthrough | different | 136 | 151 | 151 | message 15 | 1 / no fmt step (formatter findings 0 / 0) | 24.6 / 3.8 | 83.1 / 10.4 | 708 / 575 |
| evanw/esbuild | 40195 | none | 157 | vxc-migrate | different | 136 | 151 | 151 | message 15 | 1 / 1 | 24.6 / 1.5 | 83.1 / 4.5 | 708 / 537 |
| go-gorm/gorm | 39999 | v2 | 162 | vxc-readthrough | identical | 510 | 510 | 510 | none | 10 / no fmt step (formatter findings 5 / 5) | 54.1 / 38.6 | 98.2 / 46.9 | 428 / 577 |
| go-gorm/gorm | 39999 | v2 | 162 | vxc-migrate | identical | 510 | 510 | 510 | none | 10 / 10 | 54.1 / 1.3 | 98.2 / 3.3 | 428 / 379 |
| aquasecurity/trivy | 39833 | v2 | 1657 | vxc-readthrough | identical | 0 | 0 | 0 | none | 5 / no fmt step (formatter findings 0 / 0) | 238.9 / 44.0 | 868.5 / 125.0 | 14076 / 4277 |
| aquasecurity/trivy | 39833 | v2 | 1657 | vxc-migrate | identical | 0 | 0 | 0 | none | 5 / 5 | 238.9 / 27.2 | 868.5 / 75.8 | 14076 / 4918 |
| The-Vibe-Company/quivr | 39669 | none | 957 | vxc-readthrough | identical | 536 | 536 | 536 | none | 4 / no fmt step (formatter findings 0 / 0) | 71.1 / 6.3 | 257.4 / 22.0 | 1630 / 1041 |
| The-Vibe-Company/quivr | 39669 | none | 957 | vxc-migrate | identical | 536 | 536 | 536 | none | 4 / 4 | 71.1 / 3.4 | 257.4 / 9.4 | 1630 / 1214 |
| docker/compose | 38977 | v2 | 460 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 58.5 / 7.4 | 181.3 / 25.7 | 1434 / 1211 |
| docker/compose | 38977 | v2 | 460 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 58.5 / 6.9 | 181.3 / 18.9 | 1434 / 1397 |
| harness/harness | 38988 | v2 | 3531 | vxc-readthrough | identical | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 160.4 / 114.1 | 571.3 / 411.0 | 3636 / 2767 |
| harness/harness | 38988 | v2 | 3531 | vxc-migrate | identical | 1 | 1 | 1 | none | 2 / 2 | 160.4 / 33.4 | 571.3 / 112.3 | 3636 / 3272 |
| istio/istio | 38539 | none | 2090 | vxc-readthrough | identical | 1254 | 1254 | 1254 | none | 0 / no fmt step (formatter findings 0 / 0) | 544.0 / 18.3 | 1956.1 / 58.9 | 6765 / 1790 |
| istio/istio | 38539 | none | 2090 | vxc-migrate | identical | 1254 | 1254 | 1254 | none | 0 / 0 | 544.0 / 8.4 | 1956.1 / 27.4 | 6765 / 1446 |
| glanceapp/glance | 38403 | none | 53 | vxc-readthrough | identical | 44 | 44 | 44 | none | 2 / no fmt step (formatter findings 0 / 0) | 25.0 / 5.1 | 76.9 / 10.6 | 659 / 931 |
| glanceapp/glance | 38403 | none | 53 | vxc-migrate | identical | 44 | 44 | 44 | none | 2 / 2 | 25.0 / 0.4 | 76.9 / 0.7 | 659 / 180 |
| IceWhaleTech/CasaOS | 37750 | none | 146 | vxc-readthrough | identical | 1 | 1 | 1 | none | 4 / no fmt step (formatter findings 0 / 0) | 37.0 / 1.1 | 133.0 / 3.4 | 534 / 262 |
| IceWhaleTech/CasaOS | 37750 | none | 146 | vxc-migrate | identical | 1 | 1 | 1 | none | 4 / 4 | 37.0 / 1.1 | 133.0 / 3.3 | 534 / 249 |
| 1Panel-dev/1Panel | 37537 | none | 769 | vxc-readthrough | identical | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 118.1 / 12.0 | 393.9 / 37.0 | 3607 / 2024 |
| 1Panel-dev/1Panel | 37537 | none | 769 | vxc-migrate | identical | 1 | 1 | 1 | none | 3 / 3 | 118.1 / 4.1 | 393.9 / 10.9 | 3607 / 1208 |
| restic/restic | 37515 | v2 | 560 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 72.6 / 6.2 | 260.5 / 22.2 | 1537 / 973 |
| restic/restic | 37515 | v2 | 560 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 72.6 / 1.9 | 260.5 / 5.5 | 1537 / 736 |
| wailsapp/wails | 37219 | v1 | 443 | vxc-readthrough | identical | 1 | 1 | 1 | none | 114 / no fmt step (formatter findings 0 / 0) | 44.9 / 4.1 | 136.2 / 9.5 | 424 / 252 |
| wailsapp/wails | 37219 | v1 | 443 | vxc-migrate | identical | 1 | 1 | 1 | none | 114 / 114 | 44.9 / 3.3 | 136.2 / 7.2 | 424 / 248 |
| hashicorp/vault | 36569 | v2 | 2642 | vxc-readthrough | identical | 4050 | 4050 | 4050 | none | 0 / no fmt step (formatter findings 0 / 0) | 440.9 / 33.0 | 1609.9 / 95.9 | 7914 / 2942 |
| hashicorp/vault | 36569 | v2 | 2642 | vxc-migrate | identical | 4050 | 4050 | 4050 | none | 0 / 0 | 440.9 / 9.3 | 1609.9 / 28.8 | 7914 / 2711 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-readthrough | identical | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 360.8 / 52.9 | 1307.3 / 175.2 | 3439 / 2585 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-migrate | identical | 1 | 1 | 1 | none | 3 / 3 | 360.8 / 38.2 | 1307.3 / 123.8 | 3439 / 2496 |
| binwiederhier/ntfy | 35794 | none | 302 | vxc-readthrough | identical | 0 | 1 | 1 | known 2 | 0 / no fmt step (formatter findings 0 / 0) | 93.7 / 39.9 | 253.2 / 55.1 | 1040 / 813 |
| binwiederhier/ntfy | 35794 | none | 302 | vxc-migrate | identical | 0 | 1 | 1 | known 2 | 0 / 0 | 93.7 / 1.8 | 253.2 / 4.9 | 1040 / 547 |
| derailed/k9s | 35094 | v2 | 536 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 196.6 / 31.7 | 712.9 / 102.7 | 7400 / 2399 |
| derailed/k9s | 35094 | v2 | 536 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 196.6 / 11.7 | 712.9 / 37.8 | 7400 / 2794 |
| vxcontrol/pentagi | 35188 | v2 | 761 | vxc-readthrough | identical | 4 | 4 | 4 | none | 6 / no fmt step (formatter findings 0 / 0) | 136.8 / 38.9 | 430.2 / 61.6 | 2067 / 2055 |
| vxcontrol/pentagi | 35188 | v2 | 761 | vxc-migrate | identical | 4 | 4 | 4 | none | 6 / 6 | 136.8 / 4.8 | 430.2 / 14.4 | 2067 / 1631 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-readthrough | different | 1097 | 1098 | 1098 | message 1 | 1 / no fmt step (formatter findings 0 / 0) | 85.3 / 21.2 | 300.1 / 67.4 | 1581 / 1577 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-migrate | different | 1097 | 1098 | 1098 | message 1 | 1 / 1 | 85.3 / 13.6 | 300.1 / 46.9 | 1581 / 951 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 48.5 / 5.7 | 165.2 / 17.7 | 1775 / 1631 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 48.5 / 4.7 | 165.2 / 12.3 | 1775 / 1985 |
| k3s-io/k3s | 34540 | v2 | 344 | vxc-readthrough | identical | 178 | 178 | 178 | none | 5 / no fmt step (formatter findings 0 / 0) | 359.9 / 49.0 | 1322.5 / 130.4 | 4337 / 1865 |
| k3s-io/k3s | 34540 | v2 | 344 | vxc-migrate | identical | 178 | 178 | 178 | none | 5 / 5 | 359.9 / 2.8 | 1322.5 / 6.3 | 4337 / 959 |
| ehang-io/nps | 34256 | none | 62 | vxc-readthrough | identical | 1 | 1 | 1 | none | 22 / no fmt step (formatter findings 0 / 0) | 23.9 / 4.2 | 81.2 / 12.7 | 591 / 763 |
| ehang-io/nps | 34256 | none | 62 | vxc-migrate | identical | 1 | 1 | 1 | none | 22 / 22 | 23.9 / 1.6 | 81.2 / 3.3 | 591 / 271 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-readthrough | different | 270 | 274 | 274 | message 4 | 0 / no fmt step (formatter findings 0 / 0) | 28.6 / 3.3 | 97.4 / 9.3 | 584 / 495 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-migrate | different | 270 | 274 | 274 | message 4 | 0 / 0 | 28.6 / 2.2 | 97.4 / 4.5 | 584 / 271 |
| zeromicro/go-zero | 33450 | none | 1026 | vxc-readthrough | identical | 808 | 808 | 808 | none | 7 / no fmt step (formatter findings 0 / 0) | 118.6 / 7.9 | 430.0 / 26.9 | 2203 / 1301 |
| zeromicro/go-zero | 33450 | none | 1026 | vxc-migrate | identical | 808 | 808 | 808 | none | 7 / 7 | 118.6 / 2.2 | 430.0 / 5.4 | 2203 / 620 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-readthrough | different | 0 | 1 | 2 | message 1, extra-finding 1 | 0 / no fmt step (formatter findings 0 / 0) | 110.3 / 128.4 | 328.2 / 321.7 | 1007 / 868 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-migrate | different | 0 | 1 | 2 | message 1, extra-finding 1 | 0 / 0 | 110.3 / 116.6 | 328.2 / 260.9 | 1007 / 833 |
| projectdiscovery/nuclei | 33386 | none | 1122 | vxc-readthrough | identical | 0 | 0 | 0 | none | 31 / no fmt step (formatter findings 0 / 0) | 272.5 / 50.4 | 984.0 / 90.4 | 3365 / 2451 |
| projectdiscovery/nuclei | 33386 | none | 1122 | vxc-migrate | identical | 0 | 0 | 0 | none | 31 / 31 | 272.5 / 4.2 | 984.0 / 12.1 | 3365 / 1558 |
| labstack/echo | 32849 | v2 | 115 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 20.3 / 2.6 | 64.9 / 7.4 | 493 / 499 |
| labstack/echo | 32849 | v2 | 115 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 20.3 / 0.7 | 64.9 / 1.7 | 493 / 329 |
| cockroachdb/cockroach | 32640 | none | 9439 | vxc-readthrough | identical | 1 | 1 | 3 | known 2 | 9 / no fmt step (formatter findings 0 / 0) | 240.4 / 38.5 | 859.5 / 82.3 | 2854 / 1487 |
| cockroachdb/cockroach | 32640 | none | 9439 | vxc-migrate | identical | 1 | 1 | 3 | known 2 | 9 / 9 | 240.4 / 38.3 | 859.5 / 82.1 | 2854 / 2206 |
| beego/beego | 32429 | none | 363 | vxc-readthrough | different | 709 | 710 | 710 | message 1 | 0 / no fmt step (formatter findings 0 / 0) | 90.2 / 42.9 | 263.2 / 64.2 | 973 / 1072 |
| beego/beego | 32429 | none | 363 | vxc-migrate | different | 709 | 710 | 710 | message 1 | 0 / 0 | 90.2 / 1.5 | 263.2 / 4.5 | 973 / 526 |
| grafana/k6 | 32427 | none | 913 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 100.9 / 58.0 | 361.7 / 198.9 | 1593 / 2489 |
| grafana/k6 | 32427 | none | 913 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 100.9 / 55.1 | 361.7 / 191.4 | 1593 / 2596 |
| kubernetes/minikube | 32278 | v2 | 819 | vxc-readthrough | identical | 0 | 0 | 0 | none | 8 / no fmt step (formatter findings 0 / 0) | 124.6 / 12.9 | 452.2 / 45.2 | 4587 / 1382 |
| kubernetes/minikube | 32278 | v2 | 819 | vxc-migrate | identical | 0 | 0 | 0 | none | 8 / 8 | 124.6 / 2.5 | 452.2 / 7.1 | 4587 / 1066 |
| iawia002/lux | 31860 | v1 | 122 | vxc-readthrough | identical | 58 | 70 | 58 | known 12 | 0 / no fmt step (formatter findings 0 / 0) | 34.5 / 4.5 | 107.4 / 15.7 | 976 / 1424 |
| iawia002/lux | 31860 | v1 | 122 | vxc-migrate | identical | 58 | 70 | 58 | known 12 | 0 / 0 | 34.5 / 3.9 | 107.4 / 11.2 | 976 / 1582 |
| abiosoft/colima | 31866 | v2 | 115 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 14.3 / 2.5 | 46.9 / 5.5 | 414 / 466 |
| abiosoft/colima | 31866 | v2 | 115 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 14.3 / 0.5 | 46.9 / 1.1 | 414 / 196 |
| gitleaks/gitleaks | 31395 | v2 | 214 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 26.8 / 4.6 | 85.1 / 10.2 | 663 / 687 |
| gitleaks/gitleaks | 31395 | v2 | 214 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 26.8 / 0.4 | 85.1 / 0.9 | 663 / 213 |
| opentofu/opentofu | 31025 | v2 | 1946 | vxc-readthrough | identical | 0 | 0 | 0 | none | 4 / no fmt step (formatter findings 0 / 0) | 166.3 / 12.4 | 602.7 / 41.7 | 3414 / 2240 |
| opentofu/opentofu | 31025 | v2 | 1946 | vxc-migrate | identical | 0 | 0 | 0 | none | 4 / 4 | 166.3 / 5.4 | 602.7 / 17.5 | 3414 / 1890 |
| chubin/wttr.in | 30827 | v1 | 101 | vxc-readthrough | identical | 1 | 1 | 1 | none | 12 / no fmt step (formatter findings 0 / 0) | 55.0 / 34.9 | 127.9 / 48.5 | 649 / 906 |
| chubin/wttr.in | 30827 | v1 | 101 | vxc-migrate | identical | 1 | 1 | 1 | none | 12 / 12 | 55.0 / 3.5 | 127.9 / 11.6 | 649 / 684 |
| spf13/viper | 30557 | v2 | 33 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 16.9 / 2.9 | 55.3 / 8.3 | 527 / 693 |
| spf13/viper | 30557 | v2 | 33 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 16.9 / 1.9 | 55.3 / 5.8 | 527 / 625 |
| helm/helm | 30505 | v2 | 559 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 179.9 / 16.1 | 642.0 / 54.3 | 8942 / 1809 |
| helm/helm | 30505 | v2 | 559 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 179.9 / 11.8 | 642.0 / 39.0 | 8942 / 1804 |
| XIU2/CloudflareSpeedTest | 30306 | none | 8 | vxc-readthrough | identical | 29 | 29 | 29 | none | 2 / no fmt step (formatter findings 0 / 0) | 16.2 / 2.4 | 51.2 / 6.6 | 414 / 390 |
| XIU2/CloudflareSpeedTest | 30306 | none | 8 | vxc-migrate | identical | 29 | 29 | 29 | none | 2 / 2 | 16.2 / 0.2 | 51.2 / 0.3 | 414 / 120 |
| sipeed/picoclaw | 30176 | v2 | 868 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 106.7 / 54.7 | 357.6 / 136.4 | 4792 / 3060 |
| sipeed/picoclaw | 30176 | v2 | 868 | vxc-migrate | identical | 0 | 1 | 1 | known 1 | 1 / 1 | 106.7 / 23.8 | 357.6 / 85.2 | 4792 / 3015 |
| hashicorp/consul | 30127 | v2 | 2481 | vxc-readthrough | identical | 33 | 33 | 33 | none | 1 / no fmt step (formatter findings 1 / 1) | 267.8 / 22.8 | 973.5 / 78.0 | 6295 / 2479 |
| hashicorp/consul | 30127 | v2 | 2481 | vxc-migrate | identical | 33 | 33 | 33 | none | 1 / 1 | 267.8 / 10.4 | 973.5 / 34.2 | 6295 / 2570 |
| micro-editor/micro | 29990 | none | 97 | vxc-readthrough | identical | 254 | 254 | 254 | none | 0 / no fmt step (formatter findings 0 / 0) | 16.5 / 2.3 | 55.3 / 7.3 | 714 / 847 |
| micro-editor/micro | 29990 | none | 97 | vxc-migrate | identical | 254 | 254 | 254 | none | 0 / 0 | 16.5 / 0.4 | 55.3 / 0.9 | 714 / 221 |
| goharbor/harbor | 29817 | v2 | 1617 | vxc-readthrough | identical | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 136.8 / 43.6 | 446.8 / 148.1 | 3247 / 703 |
| goharbor/harbor | 29817 | v2 | 1617 | vxc-migrate | identical | 1 | 1 | 2 | known 1 | 0 / 0 | 136.8 / 37.4 | 446.8 / 133.5 | 3247 / 591 |

Timings are one run each on a shared machine with warm caches where an earlier run left them: read them as orders of magnitude, not as a benchmark.

## prometheus/prometheus, vxc-readthrough

Commit `ccdfcea89903f5966d3f6b73631f1b37f907dbeb`, verdict **identical**, 1 findings matched exactly.

## prometheus/prometheus, vxc-migrate

Commit `ccdfcea89903f5966d3f6b73631f1b37f907dbeb`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## rclone/rclone, vxc-readthrough

Commit `311d5270607240dac5774f0a7dd727ca5c02f943`, verdict **identical**, 0 findings matched exactly.

## rclone/rclone, vxc-migrate

Commit `311d5270607240dac5774f0a7dd727ca5c02f943`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## charmbracelet/bubbletea, vxc-readthrough

Commit `f510168f189558d57c36ea990c4509c7ba9778f1`, verdict **identical**, 0 findings matched exactly.

## charmbracelet/bubbletea, vxc-migrate

Commit `f510168f189558d57c36ea990c4509c7ba9778f1`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: wrapcheck unsupported: keep running golangci-lint for it
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## authelia/authelia, vxc-readthrough

Commit `c1c01b7cfc2a10d9720e3cd9b5fc244519702f5e`, verdict **identical**, 0 findings matched exactly.

## authelia/authelia, vxc-migrate

Commit `c1c01b7cfc2a10d9720e3cd9b5fc244519702f5e`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: wsl_v5 unsupported: keep running golangci-lint for it
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## go-playground/validator, vxc-readthrough

Commit `5e29d8d3e539a4175fa1b7bc2d8826f0d0d5802f`, verdict **identical**, 0 findings matched exactly.

## go-playground/validator, vxc-migrate

Commit `5e29d8d3e539a4175fa1b7bc2d8826f0d0d5802f`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have

## jesseduffield/lazydocker, vxc-readthrough

Commit `596fd59df6b088bb1e38c5bb08cd4fbf28b3ebfb`, verdict **identical**, 6 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 30

Samples:

- known: `pkg/commands/image.go:60:14` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"
- known: `pkg/commands/os.go:223:9` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"
- known: `pkg/commands/ssh/ssh.go:47:7` staticcheck (golangci only): "ST1006: receiver name should be a reflection of its identity; don't use generic names such as \"...

## jesseduffield/lazydocker, vxc-migrate

Commit `596fd59df6b088bb1e38c5bb08cd4fbf28b3ebfb`, verdict **identical**, 6 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 30

Samples:

- known: `pkg/commands/image.go:60:14` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"
- known: `pkg/commands/os.go:223:9` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"
- known: `pkg/commands/ssh/ssh.go:47:7` staticcheck (golangci only): "ST1006: receiver name should be a reflection of its identity; don't use generic names such as \"...

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## TheAlgorithms/Go, vxc-readthrough

Commit `5ba447ec5ff3d1213de65b92e726ee74c5d5cc19`, verdict **identical**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 32
- known/fmt: 1

Samples:

- known: `conversion/binarytodecimal.go:34:19` staticcheck (golangci only): "ST1023: should omit type int from declaration; it will be inferred from the right-hand side"
- known: `conversion/decimaltobinary.go:41:13` staticcheck (golangci only): "ST1023: should omit type string from declaration; it will be inferred from the right-hand...
- known: `dynamic/wildcardmatching.go:25:4` staticcheck (golangci only): "QF1003: could use tagged switch on p[j-1]"

## TheAlgorithms/Go, vxc-migrate

Commit `5ba447ec5ff3d1213de65b92e726ee74c5d5cc19`, verdict **identical**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 32
- known/fmt: 1

Samples:

- known: `conversion/binarytodecimal.go:34:19` staticcheck (golangci only): "ST1023: should omit type int from declaration; it will be inferred from the right-hand side"
- known: `conversion/decimaltobinary.go:41:13` staticcheck (golangci only): "ST1023: should omit type string from declaration; it will be inferred from the right-hand...
- known: `dynamic/wildcardmatching.go:25:4` staticcheck (golangci only): "QF1003: could use tagged switch on p[j-1]"

## robertkrimen/otto, vxc-readthrough

Commit `c96866b0bbd17b9b3d06a06984c546bf6715b4b7`, verdict **different**, 415 findings matched exactly.

Largest differences (class/linter: count):

- missing-finding/wsl_v5: 1651
- missing-finding/exhaustruct_v5: 194
- known/staticcheck: 5
- known/modernize: 1

Samples:

- missing-finding: `ast/comments.go:111:15` exhaustruct_v5 (golangci only): "ast.Comments is missing fields Comments, Current, future, wasLineBreak, primary, afterBlock"
- missing-finding: `ast/comments.go:183:2` wsl_v5 (golangci only): "missing whitespace above this line (invalid statement above range)"
- missing-finding: `ast/comments.go:197:2` wsl_v5 (golangci only): "missing whitespace above this line (invalid statement above assign)"
- known: `cmpl_evaluate_statement.go:393:3` staticcheck (golangci only): "QF1006: could lift into loop condition"
- known: `parser/expression.go:980:4` staticcheck (golangci only): "QF1006: could lift into loop condition"
- known: `parser/statement.go:476:3` staticcheck (golangci only): "QF1006: could lift into loop condition"

## robertkrimen/otto, vxc-migrate

Commit `c96866b0bbd17b9b3d06a06984c546bf6715b4b7`, verdict **different**, 415 findings matched exactly.

Largest differences (class/linter: count):

- missing-linter/wsl_v5: 1651
- missing-linter/exhaustruct_v5: 194
- known/staticcheck: 5
- known/modernize: 1

Samples:

- missing-linter: `ast/comments.go:111:15` exhaustruct_v5 (golangci only): "ast.Comments is missing fields Comments, Current, future, wasLineBreak, primary, afterBlock"
- missing-linter: `ast/comments.go:183:2` wsl_v5 (golangci only): "missing whitespace above this line (invalid statement above range)"
- missing-linter: `ast/comments.go:197:2` wsl_v5 (golangci only): "missing whitespace above this line (invalid statement above assign)"
- known: `cmpl_evaluate_statement.go:393:3` staticcheck (golangci only): "QF1006: could lift into loop condition"
- known: `parser/expression.go:980:4` staticcheck (golangci only): "QF1006: could lift into loop condition"
- known: `parser/statement.go:476:3` staticcheck (golangci only): "QF1006: could lift into loop condition"

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have
- vxlint migrate: issues.exclude unsupported: message filters are not migrated
- golangci-lint run reports 1 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## 99designs/aws-vault, vxc-readthrough

Commit `74e2f7ac256f4da1efbc8a48a4c0c364e454acd4`, verdict **identical**, 147 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 51

Samples:

- known: `cli/add.go:57:10` staticcheck (golangci only): "ST1005: error strings should not be capitalized"
- known: `cli/add.go:63:11` staticcheck (golangci only): "ST1005: error strings should not be capitalized"
- known: `cli/add.go:66:11` staticcheck (golangci only): "ST1005: error strings should not be capitalized"

## 99designs/aws-vault, vxc-migrate

Commit `74e2f7ac256f4da1efbc8a48a4c0c364e454acd4`, verdict **identical**, 147 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 51

Samples:

- known: `cli/add.go:57:10` staticcheck (golangci only): "ST1005: error strings should not be capitalized"
- known: `cli/add.go:63:11` staticcheck (golangci only): "ST1005: error strings should not be capitalized"
- known: `cli/add.go:66:11` staticcheck (golangci only): "ST1005: error strings should not be capitalized"

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: exportloopref unsupported: keep running golangci-lint for it

## segmentio/kafka-go, vxc-readthrough

Commit `2e0b3968aa51b16beb4e221876499a6ff816cd91`, verdict **different**, 32 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 12
- known/staticcheck: 8

Samples:

- message: `compress/compress_test.go:304:25` govet: golangci-lint "inline: cannot inline call to ioutil.NopCloser (declared using go1.27.3) into a file using go1.23.0"...
- message: `compress/compress_test.go:353:32` govet: golangci-lint "inline: cannot inline call to ioutil.ReadAll (declared using go1.27.3) into a file using go1.23.0" a...
- message: `example_groupbalancer_test.go:60:28` govet: golangci-lint "inline: cannot inline call to ioutil.ReadFile (declared using go1.27.3) into a file using go1.23....
- known: `builder_test.go:233:6` staticcheck (golangci only): "QF1008: could remove embedded field \"writeBuffer\" from selector"
- known: `describegroups.go:220:14` staticcheck (golangci only): "ST1005: error strings should not be capitalized"
- known: `describegroups.go:278:14` staticcheck (golangci only): "ST1005: error strings should not be capitalized"

## segmentio/kafka-go, vxc-migrate

Commit `2e0b3968aa51b16beb4e221876499a6ff816cd91`, verdict **different**, 32 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 12
- known/staticcheck: 8

Samples:

- message: `compress/compress_test.go:304:25` govet: golangci-lint "inline: cannot inline call to ioutil.NopCloser (declared using go1.27.3) into a file using go1.23.0"...
- message: `compress/compress_test.go:353:32` govet: golangci-lint "inline: cannot inline call to ioutil.ReadAll (declared using go1.27.3) into a file using go1.23.0" a...
- message: `example_groupbalancer_test.go:60:28` govet: golangci-lint "inline: cannot inline call to ioutil.ReadFile (declared using go1.27.3) into a file using go1.23....
- known: `builder_test.go:233:6` staticcheck (golangci only): "QF1008: could remove embedded field \"writeBuffer\" from selector"
- known: `describegroups.go:220:14` staticcheck (golangci only): "ST1005: error strings should not be capitalized"
- known: `describegroups.go:278:14` staticcheck (golangci only): "ST1005: error strings should not be capitalized"

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- golangci-lint run reports 4 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## avelino/awesome-go, vxc-readthrough

Commit `f8e0300c4e039b76fdd19e7c388adb15fe72db3b`, verdict **identical**, 8 findings matched exactly.

## avelino/awesome-go, vxc-migrate

Commit `f8e0300c4e039b76fdd19e7c388adb15fe72db3b`, verdict **identical**, 8 findings matched exactly.

## ollama/ollama, vxc-readthrough

Commit `d227b7e210b569e9e01c6b4b0c40748e73dcd01a`, verdict **identical**, 0 findings matched exactly.

## ollama/ollama, vxc-migrate

Commit `d227b7e210b569e9e01c6b4b0c40748e73dcd01a`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it

## JuliusBrussee/caveman, vxc-readthrough

Commit `e74a11ccdb38b98d15c9f9545787c907dd15f0ab`, verdict **identical**, 662 findings matched exactly.

## JuliusBrussee/caveman, vxc-migrate

Commit `e74a11ccdb38b98d15c9f9545787c907dd15f0ab`, verdict **identical**, 662 findings matched exactly.

## fatedier/frp, vxc-readthrough

Commit `a2c975efb5e55102068065d61cfc17ffe34e939d`, verdict **identical**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `web/frps/embed.go:11:12` typecheck (vxc-readthrough only): "pattern dist: no matching files found"

## fatedier/frp, vxc-migrate

Commit `a2c975efb5e55102068065d61cfc17ffe34e939d`, verdict **identical**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `web/frps/embed.go:11:12` typecheck (vxc-migrate only): "pattern dist: no matching files found"

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## syncthing/syncthing, vxc-readthrough

Commit `1107b3cd11dbe267a8b80bbe1f89fb86a070b5c3`, verdict **identical**, 1 findings matched exactly.

## syncthing/syncthing, vxc-migrate

Commit `1107b3cd11dbe267a8b80bbe1f89fb86a070b5c3`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## gin-gonic/gin, vxc-readthrough

Commit `0f09c3a9b4626d9fe9979cf4d0521d6ae32ab646`, verdict **identical**, 9 findings matched exactly.

## gin-gonic/gin, vxc-migrate

Commit `0f09c3a9b4626d9fe9979cf4d0521d6ae32ab646`, verdict **identical**, 9 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- golangci-lint run reports 1 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## junegunn/fzf, vxc-readthrough

Commit `ed173e71e44b2a5fa6264ecf232a153dee6994d0`, verdict **identical**, 132 findings matched exactly.

## junegunn/fzf, vxc-migrate

Commit `ed173e71e44b2a5fa6264ecf232a153dee6994d0`, verdict **identical**, 132 findings matched exactly.

## jesseduffield/lazygit, vxc-readthrough

Commit `10f045b8f93232a03e8522f924e65681b0b210d8`, verdict **identical**, 0 findings matched exactly.

## jesseduffield/lazygit, vxc-migrate

Commit `10f045b8f93232a03e8522f924e65681b0b210d8`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## caddyserver/caddy, vxc-readthrough

Commit `679806f92d49e5b494200f2e90a93f228203a418`, verdict **identical**, 0 findings matched exactly.

## caddyserver/caddy, vxc-migrate

Commit `679806f92d49e5b494200f2e90a93f228203a418`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: zerologlint unsupported: keep running golangci-lint for it
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## nektos/act, vxc-readthrough

Commit `9ae6f10002ba61c3af7112d2a2df1458e22d872a`, verdict **identical**, 3 findings matched exactly.

## nektos/act, vxc-migrate

Commit `9ae6f10002ba61c3af7112d2a2df1458e22d872a`, verdict **identical**, 3 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## moby/moby, vxc-readthrough

Commit `645f1c4c50c2d98934d5b099d65811f0f0e71129`, verdict **identical**, 0 findings matched exactly.

## moby/moby, vxc-migrate

Commit `645f1c4c50c2d98934d5b099d65811f0f0e71129`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## usememos/memos, vxc-readthrough

Commit `08e22da2ebbf6c2dd4d9e8666dc5fc5973bcea8d`, verdict **identical**, 2 findings matched exactly.

## usememos/memos, vxc-migrate

Commit `08e22da2ebbf6c2dd4d9e8666dc5fc5973bcea8d`, verdict **identical**, 2 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## FiloSottile/mkcert, vxc-readthrough

Commit `1c1dc4ed27ed5936046b6398d39cab4d657a2d8e`, verdict **different**, 7 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 11

Samples:

- message: `cert.go:116:26` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.18" at 116:26, vxlint "...
- message: `cert.go:119:26` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.18" at 119:26, vxlint "...
- message: `cert.go:121:26` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.18" at 121:26, vxlint "...

## FiloSottile/mkcert, vxc-migrate

Commit `1c1dc4ed27ed5936046b6398d39cab4d657a2d8e`, verdict **different**, 7 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 11

Samples:

- message: `cert.go:116:26` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.18" at 116:26, vxlint "...
- message: `cert.go:119:26` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.18" at 119:26, vxlint "...
- message: `cert.go:121:26` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.18" at 121:26, vxlint "...

## multica-ai/multica, vxc-readthrough

Commit `105434734b00f89c5aa8846c6d49a7f2134f5a9d`, verdict **identical**, 3907 findings matched exactly.

## multica-ai/multica, vxc-migrate

Commit `105434734b00f89c5aa8846c6d49a7f2134f5a9d`, verdict **identical**, 3907 findings matched exactly.

## alibaba/open-code-review, vxc-readthrough

Commit `d4f568f71d3a9d5c5ec972791b1509e40cd31ad1`, verdict **identical**, 464 findings matched exactly.

## alibaba/open-code-review, vxc-migrate

Commit `d4f568f71d3a9d5c5ec972791b1509e40cd31ad1`, verdict **identical**, 464 findings matched exactly.

## wagoodman/dive, vxc-readthrough

Commit `75dea9077a4f0c0328cf0084d9b1e32f2f22df87`, verdict **identical**, 0 findings matched exactly.

## wagoodman/dive, vxc-migrate

Commit `75dea9077a4f0c0328cf0084d9b1e32f2f22df87`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## etcd-io/etcd, vxc-readthrough

Commit `4e090c033abc29636df2f844fbdd363adffcd90b`, verdict **identical**, 65 findings matched exactly.

## etcd-io/etcd, vxc-migrate

Commit `4e090c033abc29636df2f844fbdd363adffcd90b`, verdict **identical**, 65 findings matched exactly.

## QuantumNous/new-api, vxc-readthrough

Commit `04dfcbb7128982d78b63a2ecb15f6d20c7305f44`, verdict **identical**, 1 findings matched exactly.

## QuantumNous/new-api, vxc-migrate

Commit `04dfcbb7128982d78b63a2ecb15f6d20c7305f44`, verdict **identical**, 1 findings matched exactly.

## ethereum/go-ethereum, vxc-readthrough

Commit `6fe8b63d41be9218808adb9b25d6b21c55b37b54`, verdict **identical**, 0 findings matched exactly.

## ethereum/go-ethereum, vxc-migrate

Commit `6fe8b63d41be9218808adb9b25d6b21c55b37b54`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## MHSanaei/3x-ui, vxc-readthrough

Commit `88bda304d8b8e6275308945151466d0a139d7d3c`, verdict **identical**, 1 findings matched exactly.

## MHSanaei/3x-ui, vxc-migrate

Commit `88bda304d8b8e6275308945151466d0a139d7d3c`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## mudler/LocalAI, vxc-readthrough

Commit `8249bb94e7e75834a939f30749cbc26c973e2c6e`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- exit-code/exit: 2

Samples:

- exit-code: golangci failed: lint exited 7 ; level=error msg="[linters_context] typechecking error: no non-test Go files in $ACCEPT_CACHE/work/mudler__LocalAI/golangci/t...
- exit-code: vxc-readthrough failed: lint exited 7 ; level=warning msg="Can't process result by diff processor: git merge-base origin/master HEAD: exit status 128: fatal:...

Error: golangci: level=error msg="[linters_context] typechecking error: no non-test Go files in $ACCEPT_CACHE/work/mudler__LocalAI/golangci/tree/pkg/grpc/proto"

Error: vxc-readthrough: level=warning msg="Can't process result by diff processor: git merge-base origin/master HEAD: exit status 128: fatal: Not a valid object nam...

Error: vxc-readthrough: typechecking error: no non-test Go files in $ACCEPT_CACHE/work/mudler__LocalAI/vxc-readthrough/tree/pkg/grpc/proto

## mudler/LocalAI, vxc-migrate

Commit `8249bb94e7e75834a939f30749cbc26c973e2c6e`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- exit-code/exit: 2

Samples:

- exit-code: golangci failed: lint exited 7 ; level=error msg="[linters_context] typechecking error: no non-test Go files in $ACCEPT_CACHE/work/mudler__LocalAI/golangci/t...
- exit-code: vxc-migrate failed: lint exited 7 ; level=warning msg="Can't process result by diff processor: git merge-base origin/master HEAD: exit status 128: fatal: Not...

Error: golangci: level=error msg="[linters_context] typechecking error: no non-test Go files in $ACCEPT_CACHE/work/mudler__LocalAI/golangci/tree/pkg/grpc/proto"

Error: vxc-migrate: level=warning msg="Can't process result by diff processor: git merge-base origin/master HEAD: exit status 128: fatal: Not a valid object name or...

Error: vxc-migrate: typed: packages=3680 roots=791 checked=1087 cached=2593 prefiltered=0

Error: vxc-migrate: typechecking error: no non-test Go files in $ACCEPT_CACHE/work/mudler__LocalAI/vxc-migrate/tree/pkg/grpc/proto

Error: vxc-migrate: files=6255 excluded=0 bytes=0 findings=0 errors=0 warnings=0 cached=0

## AlistGo/alist, vxc-readthrough

Commit `92e745360766cce32564f94a468cb576f577d27e`, verdict **identical**, 1 findings matched exactly.

## AlistGo/alist, vxc-migrate

Commit `92e745360766cce32564f94a468cb576f577d27e`, verdict **identical**, 1 findings matched exactly.

## hashicorp/terraform, vxc-readthrough

Commit `8fe1401433006875e617dfc4b6a4ac37feae17a7`, verdict **identical**, 1927 findings matched exactly.

## hashicorp/terraform, vxc-migrate

Commit `8fe1401433006875e617dfc4b6a4ac37feae17a7`, verdict **identical**, 1927 findings matched exactly.

## gogs/gogs, vxc-readthrough

Commit `43bf2190ee540967c0564fddfd9ae8168a37d0c1`, verdict **identical**, 0 findings matched exactly.

## gogs/gogs, vxc-migrate

Commit `43bf2190ee540967c0564fddfd9ae8168a37d0c1`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## cli/cli, vxc-readthrough

Commit `aec38089147ae38264668843fa6126022c56a0e4`, verdict **identical**, 0 findings matched exactly.

## cli/cli, vxc-migrate

Commit `aec38089147ae38264668843fa6126022c56a0e4`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## v2ray/v2ray-core, vxc-readthrough

Commit `d80440f3d57b45c829dbf513306f7adf9a0f3f76`, verdict **different**, 592 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 14

Samples:

- message: `app/dns/dohdns.go:290:23` govet: golangci-lint "inline: cannot inline call to ioutil.ReadAll (declared using go1.27.3) into a file using go1.15" at 290:23, ...
- message: `common/buf/multi_buffer_test.go:124:30` govet: golangci-lint "inline: cannot inline call to ioutil.ReadFile (declared using go1.27.3) into a file using go1....
- message: `common/common.go:72:34` govet: golangci-lint "inline: cannot inline call to ioutil.ReadFile (declared using go1.27.3) into a file using go1.15" at 72:34, vx...

## v2ray/v2ray-core, vxc-migrate

Commit `d80440f3d57b45c829dbf513306f7adf9a0f3f76`, verdict **different**, 592 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 14

Samples:

- message: `app/dns/dohdns.go:290:23` govet: golangci-lint "inline: cannot inline call to ioutil.ReadAll (declared using go1.27.3) into a file using go1.15" at 290:23, ...
- message: `common/buf/multi_buffer_test.go:124:30` govet: golangci-lint "inline: cannot inline call to ioutil.ReadFile (declared using go1.27.3) into a file using go1....
- message: `common/common.go:72:34` govet: golangci-lint "inline: cannot inline call to ioutil.ReadFile (declared using go1.27.3) into a file using go1.15" at 72:34, vx...

## Wei-Shaw/sub2api, vxc-readthrough

Commit `4233cc3d8018bf2f399c4c366d94067c42eb697e`, verdict **identical**, 12 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 3

Samples:

- known: `internal/handler/dto/mappers.go:770:20` staticcheck (vxc-readthrough only): "ST1016: methods on the same type should have the same receiver name (seen 1x \"...
- known: `internal/service/gateway_usage_billing.go:1271:26` staticcheck (vxc-readthrough only): "ST1016: methods on the same type should have the same receiver name ...
- known: `internal/service/openai_images.go:192:31` staticcheck (vxc-readthrough only): "ST1016: methods on the same type should have the same receiver name (seen 1x ...

## Wei-Shaw/sub2api, vxc-migrate

Commit `4233cc3d8018bf2f399c4c366d94067c42eb697e`, verdict **identical**, 12 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 3

Samples:

- known: `internal/handler/dto/mappers.go:770:20` staticcheck (vxc-migrate only): "ST1016: methods on the same type should have the same receiver name (seen 1x \"l\",...
- known: `internal/service/gateway_usage_billing.go:1271:26` staticcheck (vxc-migrate only): "ST1016: methods on the same type should have the same receiver name (see...
- known: `internal/service/openai_images.go:192:31` staticcheck (vxc-migrate only): "ST1016: methods on the same type should have the same receiver name (seen 1x \"re...

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## juanfont/headscale, vxc-readthrough

Commit `00822e6361eb65d14ed0d24521693bb46dcfe985`, verdict **identical**, 0 findings matched exactly.

## juanfont/headscale, vxc-migrate

Commit `00822e6361eb65d14ed0d24521693bb46dcfe985`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## spf13/cobra, vxc-readthrough

Commit `adbc8813901bba65827259daa8e22ff94ec1f30e`, verdict **identical**, 0 findings matched exactly.

## spf13/cobra, vxc-migrate

Commit `adbc8813901bba65827259daa8e22ff94ec1f30e`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## danielmiessler/Fabric, vxc-readthrough

Commit `77d64dece8814f88d1371940a963d0e3b8d966bc`, verdict **identical**, 316 findings matched exactly.

## danielmiessler/Fabric, vxc-migrate

Commit `77d64dece8814f88d1371940a963d0e3b8d966bc`, verdict **identical**, 316 findings matched exactly.

## XTLS/Xray-core, vxc-readthrough

Commit `ded8443fee25bcaf5ae30f49d661199aef625cb8`, verdict **identical**, 1653 findings matched exactly.

## XTLS/Xray-core, vxc-migrate

Commit `ded8443fee25bcaf5ae30f49d661199aef625cb8`, verdict **identical**, 1653 findings matched exactly.

## schollz/croc, vxc-readthrough

Commit `be950002207550dcad237d0f45237ee8b90071be`, verdict **identical**, 607 findings matched exactly.

## schollz/croc, vxc-migrate

Commit `be950002207550dcad237d0f45237ee8b90071be`, verdict **identical**, 607 findings matched exactly.

## yetone/magpie, vxc-readthrough

Commit `0d310af00f2934b4331609251340e7336a1f9d0c`, verdict **identical**, 1 findings matched exactly.

## yetone/magpie, vxc-migrate

Commit `0d310af00f2934b4331609251340e7336a1f9d0c`, verdict **identical**, 1 findings matched exactly.

## photoprism/photoprism, vxc-readthrough

Commit `024443c4c8722459d9df484d8cfb40386ecc063a`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 3
- missing-finding/typecheck: 1

Samples:

- missing-finding: `internal/thumb/filter.go:4:2` typecheck (golangci only): "could not import github.com/davidbyttow/govips/v2/vips (-: # github.com/davidbyttow/govips/v2/vips...
- extra-finding: `internal/ai/tensorflow/image.go:9:5` typecheck (vxc-readthrough only): "could not import github.com/wamuir/graft/tensorflow (-: # github.com/wamuir/graft/te...
- extra-finding: `internal/ai/tensorflow/image.go:10:2` typecheck (vxc-readthrough only): "could not import github.com/wamuir/graft/tensorflow/op (~/go/pkg/mod/git...
- extra-finding: `internal/ai/tensorflow/image.go:84:2` typecheck (vxc-readthrough only): "declared and not used: tensor"

## photoprism/photoprism, vxc-migrate

Commit `024443c4c8722459d9df484d8cfb40386ecc063a`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 3
- missing-linter/typecheck: 1

Samples:

- missing-linter: `internal/thumb/filter.go:4:2` typecheck (golangci only): "could not import github.com/davidbyttow/govips/v2/vips (-: # github.com/davidbyttow/govips/v2/vips...
- extra-finding: `internal/ai/tensorflow/image.go:9:5` typecheck (vxc-migrate only): "could not import github.com/wamuir/graft/tensorflow (-: # github.com/wamuir/graft/tensor...
- extra-finding: `internal/ai/tensorflow/image.go:10:2` typecheck (vxc-migrate only): "could not import github.com/wamuir/graft/tensorflow/op (~/go/pkg/mod/github....
- extra-finding: `internal/ai/tensorflow/image.go:84:2` typecheck (vxc-migrate only): "declared and not used: tensor"

## gofiber/fiber, vxc-readthrough

Commit `0d4d872a29e844159a59b0b9f4cd7afab6ec624a`, verdict **identical**, 8 findings matched exactly.

## gofiber/fiber, vxc-migrate

Commit `0d4d872a29e844159a59b0b9f4cd7afab6ec624a`, verdict **identical**, 8 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: musttag unsupported: keep running golangci-lint for it
- vxlint migrate: tagliatelle unsupported: keep running golangci-lint for it
- vxlint migrate: wrapcheck unsupported: keep running golangci-lint for it
- vxlint migrate: zerologlint unsupported: keep running golangci-lint for it
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- vxlint migrate: run.modules-download-mode unsupported: vxlint does not set -mod; export GOFLAGS=-mod=<mode> for the packages it loads

## SagerNet/sing-box, vxc-readthrough

Commit `64417bc8e802367a2fb25edaddf6dee06bbed29c`, verdict **identical**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/modernize: 2
- known/fmt: 1

Samples:

- known: `cmd/internal/app_store_connect/main.go:652:58` modernize (vxc-readthrough only): "newexpr: call of Ptr(x) can be simplified to new(x)"
- known: `common/dialer/default.go:136:24` modernize (vxc-readthrough only): "newexpr: call of Ptr(x) can be simplified to new(x)"
- known: would be exit-code: open single-repository cause tracked in #1155: the lint exit follows from the finding it tracks

## SagerNet/sing-box, vxc-migrate

Commit `64417bc8e802367a2fb25edaddf6dee06bbed29c`, verdict **identical**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/modernize: 2
- known/fmt: 1

Samples:

- known: `cmd/internal/app_store_connect/main.go:652:58` modernize (vxc-migrate only): "newexpr: call of Ptr(x) can be simplified to new(x)"
- known: `common/dialer/default.go:136:24` modernize (vxc-migrate only): "newexpr: call of Ptr(x) can be simplified to new(x)"
- known: would be exit-code: open single-repository cause tracked in #1155: the lint exit follows from the finding it tracks

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it

## evanw/esbuild, vxc-readthrough

Commit `f6058f8364fe7ab91ca57a83e02577ed74c9cae4`, verdict **different**, 136 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 15

Samples:

- message: `cmd/esbuild/service.go:1173:32` govet: golangci-lint "inline: cannot inline call to ioutil.ReadFile (declared using go1.27.3) into a file using go1.13" at 1...
- message: `cmd/esbuild/service.go:1191:29` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.13" at ...
- message: `cmd/esbuild/service.go:1201:29` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.13" at ...

## evanw/esbuild, vxc-migrate

Commit `f6058f8364fe7ab91ca57a83e02577ed74c9cae4`, verdict **different**, 136 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 15

Samples:

- message: `cmd/esbuild/service.go:1173:32` govet: golangci-lint "inline: cannot inline call to ioutil.ReadFile (declared using go1.27.3) into a file using go1.13" at 1...
- message: `cmd/esbuild/service.go:1191:29` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.13" at ...
- message: `cmd/esbuild/service.go:1201:29` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.13" at ...

## go-gorm/gorm, vxc-readthrough

Commit `ead4e04ba7c6a49654649131e587133b1d9f3eca`, verdict **identical**, 510 findings matched exactly.

## go-gorm/gorm, vxc-migrate

Commit `ead4e04ba7c6a49654649131e587133b1d9f3eca`, verdict **identical**, 510 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- golangci-lint run reports 5 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## aquasecurity/trivy, vxc-readthrough

Commit `e7c7720564f96b2c53b9837c95f6431f3a5690a1`, verdict **identical**, 0 findings matched exactly.

## aquasecurity/trivy, vxc-migrate

Commit `e7c7720564f96b2c53b9837c95f6431f3a5690a1`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## The-Vibe-Company/quivr, vxc-readthrough

Commit `40794762ba9acbf9d460d6325f29c6bc5ac33211`, verdict **identical**, 536 findings matched exactly.

## The-Vibe-Company/quivr, vxc-migrate

Commit `40794762ba9acbf9d460d6325f29c6bc5ac33211`, verdict **identical**, 536 findings matched exactly.

## docker/compose, vxc-readthrough

Commit `60046ef6022f64924562cb01806aaee0353ea5a1`, verdict **identical**, 0 findings matched exactly.

## docker/compose, vxc-migrate

Commit `60046ef6022f64924562cb01806aaee0353ea5a1`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## harness/harness, vxc-readthrough

Commit `494686becbacbe1d78dd5e45d03d8639cd8dc0be`, verdict **identical**, 1 findings matched exactly.

## harness/harness, vxc-migrate

Commit `494686becbacbe1d78dd5e45d03d8639cd8dc0be`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: tagliatelle unsupported: keep running golangci-lint for it
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## istio/istio, vxc-readthrough

Commit `2692ea6e9eab87c513f5a105f106f9a18575d433`, verdict **identical**, 1254 findings matched exactly.

## istio/istio, vxc-migrate

Commit `2692ea6e9eab87c513f5a105f106f9a18575d433`, verdict **identical**, 1254 findings matched exactly.

## glanceapp/glance, vxc-readthrough

Commit `53aec7f392ca72143870dcb45526ec7c80a68f32`, verdict **identical**, 44 findings matched exactly.

## glanceapp/glance, vxc-migrate

Commit `53aec7f392ca72143870dcb45526ec7c80a68f32`, verdict **identical**, 44 findings matched exactly.

## IceWhaleTech/CasaOS, vxc-readthrough

Commit `e099dd6b4982a264663df2536a55bfea2ae5448a`, verdict **identical**, 1 findings matched exactly.

## IceWhaleTech/CasaOS, vxc-migrate

Commit `e099dd6b4982a264663df2536a55bfea2ae5448a`, verdict **identical**, 1 findings matched exactly.

## 1Panel-dev/1Panel, vxc-readthrough

Commit `f179365b812f7c9de96bbf4c3ee5a1cffdf5afea`, verdict **identical**, 1 findings matched exactly.

## 1Panel-dev/1Panel, vxc-migrate

Commit `f179365b812f7c9de96bbf4c3ee5a1cffdf5afea`, verdict **identical**, 1 findings matched exactly.

## restic/restic, vxc-readthrough

Commit `e63cb63ba646722feda730d44210b3361e6f9dcc`, verdict **identical**, 0 findings matched exactly.

## restic/restic, vxc-migrate

Commit `e63cb63ba646722feda730d44210b3361e6f9dcc`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## wailsapp/wails, vxc-readthrough

Commit `bb5f5a6f603f846719079d4d2ab71b8c6cb25632`, verdict **identical**, 1 findings matched exactly.

## wailsapp/wails, vxc-migrate

Commit `bb5f5a6f603f846719079d4d2ab71b8c6cb25632`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have
- vxlint migrate: run.modules-download-mode unsupported: vxlint does not set -mod; export GOFLAGS=-mod=<mode> for the packages it loads

## hashicorp/vault, vxc-readthrough

Commit `b996f58fa69463d5582d6924b4c68cb7c88c78d5`, verdict **identical**, 4050 findings matched exactly.

## hashicorp/vault, vxc-migrate

Commit `b996f58fa69463d5582d6924b4c68cb7c88c78d5`, verdict **identical**, 4050 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## seaweedfs/seaweedfs, vxc-readthrough

Commit `4cf028f6833763d56e25aa0c41daf60793c376f7`, verdict **identical**, 1 findings matched exactly.

## seaweedfs/seaweedfs, vxc-migrate

Commit `4cf028f6833763d56e25aa0c41daf60793c376f7`, verdict **identical**, 1 findings matched exactly.

## binwiederhier/ntfy, vxc-readthrough

Commit `f2a23b1d3838372b70a6cadb0f0c236775d11269`, verdict **identical**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `test/server.go:5:2` typecheck (golangci only): "could not import heckel.io/ntfy/v2/server (server/server.go:169:13: pattern docs: no matching files found)"
- known: `server/server.go:169:13` typecheck (vxc-readthrough only): "pattern docs: no matching files found"

## binwiederhier/ntfy, vxc-migrate

Commit `f2a23b1d3838372b70a6cadb0f0c236775d11269`, verdict **identical**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `test/server.go:5:2` typecheck (golangci only): "could not import heckel.io/ntfy/v2/server (server/server.go:169:13: pattern docs: no matching files found)"
- known: `server/server.go:169:13` typecheck (vxc-migrate only): "pattern docs: no matching files found"

## derailed/k9s, vxc-readthrough

Commit `c732946a6da348ad1b4fdabd6b9bd0f8cd2d3804`, verdict **identical**, 0 findings matched exactly.

## derailed/k9s, vxc-migrate

Commit `c732946a6da348ad1b4fdabd6b9bd0f8cd2d3804`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## vxcontrol/pentagi, vxc-readthrough

Commit `cffed9485aa1cca70762cd08a57ac62a80406258`, verdict **identical**, 4 findings matched exactly.

## vxcontrol/pentagi, vxc-migrate

Commit `cffed9485aa1cca70762cd08a57ac62a80406258`, verdict **identical**, 4 findings matched exactly.

## v2fly/v2ray-core, vxc-readthrough

Commit `1a3ef0d307ce17fddafda88be5f24cc8c4d1c009`, verdict **different**, 1097 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 1

Samples:

- message: `v2ray.go:312:52` govet: golangci-lint "inline: cannot inline call to reflect.PtrTo (declared using go1.27.3) into a file using go1.26.11" at 312:52, vxlint ...

## v2fly/v2ray-core, vxc-migrate

Commit `1a3ef0d307ce17fddafda88be5f24cc8c4d1c009`, verdict **different**, 1097 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 1

Samples:

- message: `v2ray.go:312:52` govet: golangci-lint "inline: cannot inline call to reflect.PtrTo (declared using go1.27.3) into a file using go1.26.11" at 312:52, vxlint ...

## github/github-mcp-server, vxc-readthrough

Commit `1a3b6a7a9151343200f3566ac24ea5db29f7319e`, verdict **identical**, 0 findings matched exactly.

## github/github-mcp-server, vxc-migrate

Commit `1a3b6a7a9151343200f3566ac24ea5db29f7319e`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## k3s-io/k3s, vxc-readthrough

Commit `9b575d910f0ac0052a199f8b86e0c6ccc7c22e47`, verdict **identical**, 178 findings matched exactly.

## k3s-io/k3s, vxc-migrate

Commit `9b575d910f0ac0052a199f8b86e0c6ccc7c22e47`, verdict **identical**, 178 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## ehang-io/nps, vxc-readthrough

Commit `ab648d6f0c618c690a7a79948a7ebd686e1cdafc`, verdict **identical**, 1 findings matched exactly.

## ehang-io/nps, vxc-migrate

Commit `ab648d6f0c618c690a7a79948a7ebd686e1cdafc`, verdict **identical**, 1 findings matched exactly.

## halfrost/LeetCode-Go, vxc-readthrough

Commit `1dde49c8ab37a08f21a4fb249d7bd90af4a9c58e`, verdict **different**, 270 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 4

Samples:

- message: `ctl/pdf.go:239:30` govet: golangci-lint "inline: cannot inline call to ioutil.ReadFile (declared using go1.27.3) into a file using go1.19" at 239:30, vxlint...
- message: `ctl/request.go:58:29` govet: golangci-lint "inline: cannot inline call to ioutil.ReadAll (declared using go1.27.3) into a file using go1.19" at 58:29, vxlin...
- message: `ctl/request.go:90:29` govet: golangci-lint "inline: cannot inline call to ioutil.ReadAll (declared using go1.27.3) into a file using go1.19" at 90:29, vxlin...

## halfrost/LeetCode-Go, vxc-migrate

Commit `1dde49c8ab37a08f21a4fb249d7bd90af4a9c58e`, verdict **different**, 270 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 4

Samples:

- message: `ctl/pdf.go:239:30` govet: golangci-lint "inline: cannot inline call to ioutil.ReadFile (declared using go1.27.3) into a file using go1.19" at 239:30, vxlint...
- message: `ctl/request.go:58:29` govet: golangci-lint "inline: cannot inline call to ioutil.ReadAll (declared using go1.27.3) into a file using go1.19" at 58:29, vxlin...
- message: `ctl/request.go:90:29` govet: golangci-lint "inline: cannot inline call to ioutil.ReadAll (declared using go1.27.3) into a file using go1.19" at 90:29, vxlin...

## zeromicro/go-zero, vxc-readthrough

Commit `c669688265c5d714e8f5a68e4ea5e3b45316a4a3`, verdict **identical**, 808 findings matched exactly.

## zeromicro/go-zero, vxc-migrate

Commit `c669688265c5d714e8f5a68e4ea5e3b45316a4a3`, verdict **identical**, 808 findings matched exactly.

## podman-container-tools/podman, vxc-readthrough

Commit `fb80e70998d721ce6f52ed150e0afc2b3d042776`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- message/typecheck: 1

Samples:

- message: `libpod/layers/layer.go:3:17` typecheck: golangci-lint "could not import go.podman.io/storage (~/go/pkg/mod/go.podman.io/storage@v1.65.2-0.2026111...
- extra-finding: `libpod/driver/driver.go:5:2` typecheck (vxc-readthrough only): "could not import go.podman.io/storage (vendor/go.podman.io/storage/store.go:20:4: could not ...

## podman-container-tools/podman, vxc-migrate

Commit `fb80e70998d721ce6f52ed150e0afc2b3d042776`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- message/typecheck: 1

Samples:

- message: `libpod/layers/layer.go:3:17` typecheck: golangci-lint "could not import go.podman.io/storage (~/go/pkg/mod/go.podman.io/storage@v1.65.2-0.2026111...
- extra-finding: `libpod/driver/driver.go:5:2` typecheck (vxc-migrate only): "could not import go.podman.io/storage (vendor/go.podman.io/storage/store.go:20:4: could not impo...

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- vxlint migrate: run.modules-download-mode unsupported: vxlint does not set -mod; export GOFLAGS=-mod=<mode> for the packages it loads

## projectdiscovery/nuclei, vxc-readthrough

Commit `f710b6d892235553e66395d6664ade6e743c20f2`, verdict **identical**, 0 findings matched exactly.

## projectdiscovery/nuclei, vxc-migrate

Commit `f710b6d892235553e66395d6664ade6e743c20f2`, verdict **identical**, 0 findings matched exactly.

## labstack/echo, vxc-readthrough

Commit `59aacddc4a13904b8a80a76f1ec838c495b5feca`, verdict **identical**, 1 findings matched exactly.

## labstack/echo, vxc-migrate

Commit `59aacddc4a13904b8a80a76f1ec838c495b5feca`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## cockroachdb/cockroach, vxc-readthrough

Commit `d30c905fff79ef825adc96bcc647f1872a90f2ff`, verdict **identical**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `pkg/cloud/cloudpb/external_storage.go:1:0` typecheck (vxc-readthrough only): ": # github.com/cockroachdb/cockroach/pkg/cloud/cloudpb\npkg/cloud/cloudpb/exte...
- known: `pkg/crosscluster/logical/txnpb/ldr_txn_id.go:1:0` typecheck (vxc-readthrough only): ": # github.com/cockroachdb/cockroach/pkg/crosscluster/logical/txnpb\npk...

## cockroachdb/cockroach, vxc-migrate

Commit `d30c905fff79ef825adc96bcc647f1872a90f2ff`, verdict **identical**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `pkg/cloud/cloudpb/external_storage.go:1:0` typecheck (vxc-migrate only): ": # github.com/cockroachdb/cockroach/pkg/cloud/cloudpb\npkg/cloud/cloudpb/external...
- known: `pkg/crosscluster/logical/txnpb/ldr_txn_id.go:1:0` typecheck (vxc-migrate only): ": # github.com/cockroachdb/cockroach/pkg/crosscluster/logical/txnpb\npkg/cr...

## beego/beego, vxc-readthrough

Commit `939cfde380bb9f15844ad633b84f037f7da21584`, verdict **different**, 709 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 1

Samples:

- message: `test/bindata.go:263:24` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.24.2" at 263:24...

## beego/beego, vxc-migrate

Commit `939cfde380bb9f15844ad633b84f037f7da21584`, verdict **different**, 709 findings matched exactly.

Largest differences (class/linter: count):

- message/govet: 1

Samples:

- message: `test/bindata.go:263:24` govet: golangci-lint "inline: cannot inline call to ioutil.WriteFile (declared using go1.27.3) into a file using go1.24.2" at 263:24...

## grafana/k6, vxc-readthrough

Commit `14c4018eb64d3f9f3a3d1bf16471ea40cb0f5027`, verdict **identical**, 1 findings matched exactly.

## grafana/k6, vxc-migrate

Commit `14c4018eb64d3f9f3a3d1bf16471ea40cb0f5027`, verdict **identical**, 1 findings matched exactly.

## kubernetes/minikube, vxc-readthrough

Commit `61e410233d20e551ff1ec58895ef3d09051300ad`, verdict **identical**, 0 findings matched exactly.

## kubernetes/minikube, vxc-migrate

Commit `61e410233d20e551ff1ec58895ef3d09051300ad`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## iawia002/lux, vxc-readthrough

Commit `dd00f6d258d80b6684a0b9402d7124e5c18ef42f`, verdict **identical**, 58 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 12

Samples:

- known: `extractors/bcy/bcy.go:60:11` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"
- known: `extractors/extractors.go:42:3` staticcheck (golangci only): "QF1003: could use tagged switch on u.Host"
- known: `extractors/haokan/haokan.go:49:13` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"

## iawia002/lux, vxc-migrate

Commit `dd00f6d258d80b6684a0b9402d7124e5c18ef42f`, verdict **identical**, 58 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 12

Samples:

- known: `extractors/bcy/bcy.go:60:11` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"
- known: `extractors/extractors.go:42:3` staticcheck (golangci only): "QF1003: could use tagged switch on u.Host"
- known: `extractors/haokan/haokan.go:49:13` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## abiosoft/colima, vxc-readthrough

Commit `49dfe87aecc1645905d0fb8a0e43ce29e12138f6`, verdict **identical**, 0 findings matched exactly.

## abiosoft/colima, vxc-migrate

Commit `49dfe87aecc1645905d0fb8a0e43ce29e12138f6`, verdict **identical**, 0 findings matched exactly.

## gitleaks/gitleaks, vxc-readthrough

Commit `5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c`, verdict **identical**, 2 findings matched exactly.

## gitleaks/gitleaks, vxc-migrate

Commit `5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c`, verdict **identical**, 2 findings matched exactly.

## opentofu/opentofu, vxc-readthrough

Commit `b71d43c2b4cbb781189feb3bd8d4df5aece1924d`, verdict **identical**, 0 findings matched exactly.

## opentofu/opentofu, vxc-migrate

Commit `b71d43c2b4cbb781189feb3bd8d4df5aece1924d`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## chubin/wttr.in, vxc-readthrough

Commit `8ff2ef6053ef3778acc88ae77a8d94eca17ec5bc`, verdict **identical**, 1 findings matched exactly.

## chubin/wttr.in, vxc-migrate

Commit `8ff2ef6053ef3778acc88ae77a8d94eca17ec5bc`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have

## spf13/viper, vxc-readthrough

Commit `528f7416c4b56a4948673984b190bf8713f0c3c4`, verdict **identical**, 1 findings matched exactly.

## spf13/viper, vxc-migrate

Commit `528f7416c4b56a4948673984b190bf8713f0c3c4`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## helm/helm, vxc-readthrough

Commit `2952f151ad7d0948282367907ddcec375cec1f32`, verdict **identical**, 0 findings matched exactly.

## helm/helm, vxc-migrate

Commit `2952f151ad7d0948282367907ddcec375cec1f32`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## XIU2/CloudflareSpeedTest, vxc-readthrough

Commit `50b42c7f95cfb06413740ce6e1967578ebe63380`, verdict **identical**, 29 findings matched exactly.

## XIU2/CloudflareSpeedTest, vxc-migrate

Commit `50b42c7f95cfb06413740ce6e1967578ebe63380`, verdict **identical**, 29 findings matched exactly.

## sipeed/picoclaw, vxc-readthrough

Commit `bbf6893ca7afad27f1d00a0f5a45982a549c6ed6`, verdict **identical**, 1 findings matched exactly.

## sipeed/picoclaw, vxc-migrate

Commit `bbf6893ca7afad27f1d00a0f5a45982a549c6ed6`, verdict **identical**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `pkg/channels/matrix/matrix.go:23:2` typecheck: golangci-lint "could not import maunium.net/go/mautrix/crypto/cryptohelper (~/go/pkg/mod/maunium.n...

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: golines unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have

## hashicorp/consul, vxc-readthrough

Commit `98fd79d3186d9f524bf5a413cab8703ba96cb8ba`, verdict **identical**, 33 findings matched exactly.

## hashicorp/consul, vxc-migrate

Commit `98fd79d3186d9f524bf5a413cab8703ba96cb8ba`, verdict **identical**, 33 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- golangci-lint run reports 1 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## micro-editor/micro, vxc-readthrough

Commit `fbbc7cc94e3ccea3b81035a89e5faf05ca6b129f`, verdict **identical**, 254 findings matched exactly.

## micro-editor/micro, vxc-migrate

Commit `fbbc7cc94e3ccea3b81035a89e5faf05ca6b129f`, verdict **identical**, 254 findings matched exactly.

## goharbor/harbor, vxc-readthrough

Commit `3cc8b5c161d34de16b27c17d1b2fc4bc5a7a046f`, verdict **identical**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `server/v2.0/handler/handler.go:29:2` typecheck (vxc-readthrough only): "could not import github.com/goharbor/harbor/src/server/v2.0/restapi (server/v2.0/han...

## goharbor/harbor, vxc-migrate

Commit `3cc8b5c161d34de16b27c17d1b2fc4bc5a7a046f`, verdict **identical**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `server/v2.0/handler/handler.go:29:2` typecheck (vxc-migrate only): "could not import github.com/goharbor/harbor/src/server/v2.0/restapi (server/v2.0/handler...

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

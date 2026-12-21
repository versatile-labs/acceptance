# Acceptance run 2026-12-21-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept`. Go: go1.27.5.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.16.0 built with go1.27.5 from (unknown, modified: ?, mod sum: "h1:Er6YTUyprObczJMwYGBKo1VGQQL8SkVxeDUWCXrGnl8=") on (unknown) | `5a3bb10bc4d42f7632e93688e04fceff6618a89baae95f54031c6843fce624e0` |
| vxc | vxc (devel) (commit 5a18f8eb1133d3beb6604128d19962f20af8a7eb) | `16b685c7271656aa71620da130cff0b30504377eebab7c7be407b4c002f78f17` |
| vxlint | vxlint (devel) (commit 5a18f8eb1133d3beb6604128d19962f20af8a7eb) | `8debe246693ab542dd604714f2716f859c6b629f9eabcf83d0f50a3e44baa043` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), swaggo (github.com/golangci/swaggoswag 77f2aca3143e), gci v0.14.0 w... | `bb9dfc45fb2ebfcd3c722f1d595794964d35b00ef32d4e5f17c8cfb79fc2cf4e` |

Repositories: 100 run, 5 excluded. Verdicts: different 2, identical 180, known 18. Differences: known 77, missing-linter 1, extra-finding 2, missing-finding 1.

| vxc path | identical | known | different | failed |
| --- | ---: | ---: | ---: | ---: |
| vxc-readthrough | 91 | 8 | 1 | 0 |
| vxc-migrate | 89 | 10 | 1 | 0 |

Failed: a side of the comparison failed (a step did not run, exited with an error, or left no output), so it is never identical; it is counted apart from different. Known: every difference is a known one or an accepted cause (accept/causes.jsonl), including the same failure on both sides.

## Causes across repositories

Every difference that is not known, grouped by the first line of `accept/causes.jsonl` that matches it, or by class, linter and check when none does (`auto/...`), ranked by the repositories it hits. 1 causes; the first 1:

| # | Cause | Issue | Repos | readthrough / migrate | Differences | Example |
| ---: | --- | --- | ---: | --- | ---: | --- |
| 1 | `typecheck-unloadable`: a package does not load at the pinned commit (embed pattern of a build output, cgo header, generated package missing): the two tools report different typeche... | [#](https://github.com/versatile-sh/vxc/issues/) | 1 | 1 / 1 | 4 | pingcap/tidb (vxc-readthrough): `pkg/util/tls/tls.go:1:0` typecheck (golangci only): ": mkdir $ACCEPT_CACHE/tmp/pingcap__tidb/go-build... |

## Excluded

| Repository | Stars | Commit | Reason |
| --- | ---: | --- | --- |
| golang/go | 139830 | `3fabb12ed431` | the Go project itself: no go.mod at the root, and src/go.mod is module std, the standard library, which the toolchain builds with its own bootstrap rather th... |
| microsoft/TypeScript | 111926 | `6327ae16673f` | no go.mod at the root (a go.work holds the modules), and its .golangci.yml loads the project plugin customlint, which only a custom golangci-lint build has, ... |
| astaxie/build-web-application-with-golang | 43840 | `c294b087b96d` | a book: no go.mod anywhere, its Go files are GOPATH-era samples, several main packages to a directory |
| unknwon/the-way-to-go_ZH_CN | 34983 | `7a54d34d3657` | a book: no go.mod anywhere, its Go files are GOPATH-era samples, several main packages to a directory |
| dokku/dokku | 32240 | `19bfb63334fe` | no go.mod at the root: a go.work holds 17 plugin modules, and neither tool lints ./... there (golangci-lint 2.15.0: "pattern ./...: directory prefix . does n... |

## Repositories

| Repository | Stars | Config | Go files | vxc path | Verdict | Matched | golangci-lint | vxlint | Differences | fmt files (gl / vx) | lint wall s (gl / vx) | lint CPU s (gl / vx) | peak RSS MiB (gl / vx) |
| --- | ---: | --- | ---: | --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| prometheus/prometheus | 67907 | v2 | 769 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 252.1 / 30.4 | 916.6 / 97.4 | 9530 / 2025 |
| prometheus/prometheus | 67907 | v2 | 769 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 252.1 / 28.1 | 916.6 / 91.2 | 9530 / 1965 |
| rclone/rclone | 61331 | v2 | 1226 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 138.4 / 29.6 | 463.7 / 103.3 | 5430 / 982 |
| rclone/rclone | 61331 | v2 | 1226 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 138.4 / 27.5 | 463.7 / 97.4 | 5430 / 935 |
| charmbracelet/bubbletea | 45904 | v2 | 126 | vxc-readthrough | identical | 0 | 0 | 0 | none | 2 / no fmt step (formatter findings 0 / 0) | 17.9 / 1.5 | 41.9 / 4.6 | 395 / 163 |
| charmbracelet/bubbletea | 45904 | v2 | 126 | vxc-migrate | identical | 0 | 0 | 0 | none | 2 / 2 | 17.9 / 1.5 | 41.9 / 4.2 | 395 / 153 |
| authelia/authelia | 29756 | v2 | 1083 | vxc-readthrough | identical | 9 | 9 | 9 | none | 1 / no fmt step (formatter findings 0 / 0) | 127.3 / 22.9 | 410.9 / 79.5 | 5146 / 1735 |
| authelia/authelia | 29756 | v2 | 1083 | vxc-migrate | identical | 9 | 9 | 9 | none | 1 / 1 | 127.3 / 21.7 | 410.9 / 76.8 | 5146 / 1831 |
| go-playground/validator | 20250 | v2 | 86 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 25.1 / 2.2 | 75.3 / 7.3 | 555 / 206 |
| go-playground/validator | 20250 | v2 | 86 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 25.1 / 1.2 | 75.3 / 4.0 | 555 / 189 |
| jesseduffield/lazydocker | 53473 | v1 | 87 | vxc-readthrough | identical | 36 | 36 | 36 | none | 0 / no fmt step (formatter findings 0 / 0) | 20.6 / 2.1 | 65.7 / 7.0 | 474 / 238 |
| jesseduffield/lazydocker | 53473 | v1 | 87 | vxc-migrate | identical | 36 | 36 | 36 | none | 0 / 0 | 20.6 / 0.9 | 65.7 / 2.5 | 474 / 183 |
| TheAlgorithms/Go | 18278 | v1 | 494 | vxc-readthrough | identical | 32 | 32 | 32 | none | 0 / no fmt step (formatter findings 0 / 0) | 10.3 / 1.0 | 32.5 / 3.1 | 322 / 153 |
| TheAlgorithms/Go | 18278 | v1 | 494 | vxc-migrate | identical | 32 | 32 | 32 | none | 0 / 0 | 10.3 / 0.4 | 32.5 / 1.4 | 322 / 141 |
| robertkrimen/otto | 8464 | v1 | 135 | vxc-readthrough | identical | 2267 | 2267 | 2267 | none | 1 / no fmt step (formatter findings 1 / 1) | 28.8 / 2.7 | 81.1 / 8.6 | 918 / 356 |
| robertkrimen/otto | 8464 | v1 | 135 | vxc-migrate | identical | 2267 | 2267 | 2267 | none | 1 / 1 | 28.8 / 3.0 | 81.1 / 8.3 | 918 / 400 |
| 99designs/aws-vault | 8994 | v1 | 55 | vxc-readthrough | identical | 198 | 198 | 198 | none | 0 / no fmt step (formatter findings 0 / 0) | 22.7 / 2.4 | 68.7 / 6.4 | 564 / 202 |
| 99designs/aws-vault | 8994 | v1 | 55 | vxc-migrate | identical | 198 | 198 | 198 | none | 0 / 0 | 22.7 / 1.9 | 68.7 / 5.8 | 564 / 210 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-readthrough | identical | 52 | 52 | 52 | none | 6 / no fmt step (formatter findings 4 / 4) | 23.7 / 2.4 | 71.7 / 7.8 | 456 / 281 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-migrate | identical | 52 | 52 | 52 | none | 6 / 6 | 23.7 / 2.3 | 71.7 / 7.2 | 456 / 238 |
| avelino/awesome-go | 196388 | none | 19 | vxc-readthrough | identical | 8 | 8 | 8 | none | 1 / no fmt step (formatter findings 0 / 0) | 24.1 / 2.5 | 68.4 / 7.4 | 404 / 357 |
| avelino/awesome-go | 196388 | none | 19 | vxc-migrate | identical | 8 | 8 | 8 | none | 1 / 1 | 24.1 / 0.6 | 68.4 / 1.4 | 404 / 204 |
| ollama/ollama | 188337 | v2 | 1179 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 126.6 / 23.3 | 451.2 / 79.0 | 1683 / 727 |
| ollama/ollama | 188337 | v2 | 1179 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 126.6 / 17.5 | 451.2 / 59.5 | 1683 / 817 |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-readthrough | identical | 7025 | 7025 | 7025 | none | 4 / no fmt step (formatter findings 0 / 0) | 564.2 / 156.4 | 2121.7 / 581.1 | 7001 / 1543 |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-migrate | identical | 7025 | 7025 | 7025 | none | 4 / 4 | 564.2 / 156.8 | 2121.7 / 581.6 | 7001 / 1388 |
| JuliusBrussee/caveman | 123340 | none | 712 | vxc-readthrough | identical | 662 | 662 | 662 | none | 9 / no fmt step (formatter findings 0 / 0) | 95.6 / 20.9 | 316.7 / 64.9 | 2561 / 1316 |
| JuliusBrussee/caveman | 123340 | none | 712 | vxc-migrate | identical | 662 | 662 | 662 | none | 9 / 9 | 95.6 / 13.3 | 316.7 / 44.3 | 2561 / 757 |
| fatedier/frp | 110838 | v2 | 383 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 1 / no fmt step (formatter findings 0 / 0) | 46.4 / 13.9 | 164.7 / 48.6 | 665 / 637 |
| fatedier/frp | 110838 | v2 | 383 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 1 / 1 | 46.4 / 12.9 | 164.7 / 46.7 | 665 / 687 |
| infiniflow/ragflow | 94840 | none | 3620 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 325.3 / 70.5 | 1212.9 / 254.6 | 3843 / 1998 |
| infiniflow/ragflow | 94840 | none | 3620 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / 0 | 325.3 / 48.1 | 1212.9 / 175.2 | 3843 / 1969 |
| syncthing/syncthing | 90932 | v2 | 548 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 92.1 / 7.1 | 224.7 / 24.3 | 626 / 400 |
| syncthing/syncthing | 90932 | v2 | 548 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / 1 | 92.1 / 6.6 | 224.7 / 22.5 | 626 / 497 |
| gohugoio/hugo | 90579 | none | 916 | vxc-readthrough | identical | 993 | 993 | 993 | none | 0 / no fmt step (formatter findings 0 / 0) | 841.5 / 110.3 | 3125.2 / 399.3 | 4581 / 1622 |
| gohugoio/hugo | 90579 | none | 916 | vxc-migrate | identical | 993 | 993 | 993 | none | 0 / 0 | 841.5 / 105.0 | 3125.2 / 382.2 | 4581 / 1540 |
| gin-gonic/gin | 89605 | v2 | 99 | vxc-readthrough | identical | 10 | 10 | 10 | none | 3 / no fmt step (formatter findings 1 / 1) | 53.4 / 4.6 | 156.4 / 13.3 | 1123 / 310 |
| gin-gonic/gin | 89605 | v2 | 99 | vxc-migrate | identical | 10 | 10 | 10 | none | 3 / 3 | 53.4 / 3.7 | 156.4 / 12.1 | 1123 / 349 |
| junegunn/fzf | 84522 | none | 91 | vxc-readthrough | identical | 132 | 132 | 132 | none | 0 / no fmt step (formatter findings 0 / 0) | 17.5 / 3.0 | 42.0 / 8.4 | 357 / 535 |
| junegunn/fzf | 84522 | none | 91 | vxc-migrate | identical | 132 | 132 | 132 | none | 0 / 0 | 17.5 / 2.5 | 42.0 / 5.7 | 357 / 471 |
| jesseduffield/lazygit | 84138 | v2 | 1366 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 50.4 / 6.8 | 177.0 / 22.9 | 2830 / 582 |
| jesseduffield/lazygit | 84138 | v2 | 1366 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 50.4 / 6.8 | 177.0 / 21.4 | 2830 / 572 |
| netdata/netdata | 81668 | none | 4644 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 332.4 / 9.2 | 1166.7 / 26.3 | 2547 / 538 |
| netdata/netdata | 81668 | none | 4644 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / 0 | 332.4 / 9.0 | 1166.7 / 25.9 | 2547 / 473 |
| caddyserver/caddy | 79637 | v2 | 429 | vxc-readthrough | identical | 4 | 4 | 4 | none | 22 / no fmt step (formatter findings 0 / 0) | 63.7 / 13.2 | 221.2 / 39.0 | 2053 / 802 |
| caddyserver/caddy | 79637 | v2 | 429 | vxc-migrate | identical | 4 | 4 | 4 | none | 22 / 22 | 63.7 / 12.3 | 221.2 / 36.3 | 2053 / 807 |
| nektos/act | 72815 | v2 | 151 | vxc-readthrough | identical | 7 | 7 | 7 | none | 0 / no fmt step (formatter findings 0 / 0) | 47.0 / 7.2 | 160.8 / 24.7 | 1497 / 669 |
| nektos/act | 72815 | v2 | 151 | vxc-migrate | identical | 7 | 7 | 7 | none | 0 / 0 | 47.0 / 7.0 | 160.8 / 24.0 | 1497 / 687 |
| moby/moby | 72316 | v2 | 2384 | vxc-readthrough | identical | 13 | 13 | 13 | none | 1 / no fmt step (formatter findings 0 / 0) | 212.1 / 103.8 | 758.0 / 379.2 | 4455 / 1517 |
| moby/moby | 72316 | v2 | 2384 | vxc-migrate | identical | 13 | 13 | 13 | none | 1 / 1 | 212.1 / 102.2 | 758.0 / 374.4 | 4455 / 1574 |
| traefik/traefik | 65764 | v2 | 809 | vxc-readthrough | identical | 4 | 4 | 4 | none | 0 / no fmt step (formatter findings 0 / 0) | 727.3 / 25.5 | 2277.8 / 91.4 | 7142 / 1138 |
| traefik/traefik | 65764 | v2 | 809 | vxc-migrate | identical | 4 | 4 | 4 | none | 0 / 0 | 727.3 / 23.1 | 2277.8 / 83.1 | 7142 / 1235 |
| usememos/memos | 64751 | v2 | 576 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 178.3 / 17.4 | 633.9 / 56.0 | 6499 / 1330 |
| usememos/memos | 64751 | v2 | 576 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 178.3 / 15.8 | 633.9 / 53.6 | 6499 / 1334 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-readthrough | identical | 18 | 18 | 18 | none | 0 / no fmt step (formatter findings 0 / 0) | 15.7 / 1.3 | 35.8 / 3.5 | 369 / 201 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-migrate | identical | 18 | 18 | 18 | none | 0 / 0 | 15.7 / 0.1 | 35.8 / 0.2 | 369 / 141 |
| router-for-me/CLIProxyAPI | 59628 | none | 2523 | vxc-readthrough | identical | 1563 | 1563 | 1563 | none | 2 / no fmt step (formatter findings 0 / 0) | 145.0 / 31.1 | 525.5 / 107.2 | 3323 / 1867 |
| router-for-me/CLIProxyAPI | 59628 | none | 2523 | vxc-migrate | identical | 1563 | 1563 | 1563 | none | 2 / 2 | 145.0 / 26.9 | 525.5 / 95.1 | 3323 / 2461 |
| go-gitea/gitea | 59321 | v2 | 3231 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 263.9 / 42.7 | 935.3 / 141.3 | 9990 / 1322 |
| go-gitea/gitea | 59321 | v2 | 3231 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 263.9 / 41.1 | 935.3 / 133.9 | 9990 / 1344 |
| multica-ai/multica | 58217 | none | 2986 | vxc-readthrough | identical | 3907 | 3907 | 3907 | none | 13 / no fmt step (formatter findings 0 / 0) | 167.3 / 54.9 | 576.2 / 173.8 | 3100 / 3440 |
| multica-ai/multica | 58217 | none | 2986 | vxc-migrate | identical | 3907 | 3907 | 3907 | none | 13 / 13 | 167.3 / 51.7 | 576.2 / 162.9 | 3100 / 4172 |
| alibaba/open-code-review | 56934 | none | 593 | vxc-readthrough | identical | 464 | 464 | 464 | none | 0 / no fmt step (formatter findings 0 / 0) | 64.0 / 9.5 | 222.8 / 32.1 | 1554 / 1217 |
| alibaba/open-code-review | 56934 | none | 593 | vxc-migrate | identical | 464 | 464 | 464 | none | 0 / 0 | 64.0 / 6.2 | 222.8 / 21.8 | 1554 / 979 |
| wagoodman/dive | 54773 | v2 | 145 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 46.4 / 3.9 | 141.3 / 12.0 | 644 / 280 |
| wagoodman/dive | 54773 | v2 | 145 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 46.4 / 0.5 | 141.3 / 1.4 | 644 / 154 |
| etcd-io/etcd | 52661 | none | 1107 | vxc-readthrough | identical | 65 | 65 | 65 | none | 0 / no fmt step (formatter findings 0 / 0) | 45.1 / 4.3 | 146.7 / 13.5 | 572 / 306 |
| etcd-io/etcd | 52661 | none | 1107 | vxc-migrate | identical | 65 | 65 | 65 | none | 0 / 0 | 45.1 / 0.8 | 146.7 / 2.3 | 572 / 183 |
| QuantumNous/new-api | 52662 | none | 1152 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 100.9 / 46.2 | 349.3 / 148.9 | 2006 / 2072 |
| QuantumNous/new-api | 52662 | none | 1152 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / 1 | 100.9 / 37.8 | 349.3 / 125.4 | 2006 / 1884 |
| ethereum/go-ethereum | 51489 | v2 | 1472 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 212.6 / 53.4 | 735.1 / 120.1 | 2138 / 949 |
| ethereum/go-ethereum | 51489 | v2 | 1472 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 212.6 / 51.9 | 735.1 / 115.8 | 2138 / 864 |
| MHSanaei/3x-ui | 50819 | v2 | 1145 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 155.1 / 43.0 | 539.0 / 150.3 | 4304 / 1760 |
| MHSanaei/3x-ui | 50819 | v2 | 1145 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / 0 | 155.1 / 35.2 | 539.0 / 122.1 | 4304 / 1794 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-readthrough | known | 0 | 0 | 0 | known 2 | 59 / no fmt step (formatter findings 0 / 0) | 380.9 / 47.9 | 1357.0 / 150.2 | 940 / 1682 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-migrate | known | 0 | 0 | 0 | known 2 | 59 / 59 | 380.9 / 40.9 | 1357.0 / 125.8 | 940 / 1632 |
| AlistGo/alist | 50495 | none | 804 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 24 / no fmt step (formatter findings 0 / 0) | 107.4 / 8.7 | 333.2 / 30.9 | 658 / 767 |
| AlistGo/alist | 50495 | none | 804 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 24 / 24 | 107.4 / 2.7 | 333.2 / 8.6 | 658 / 653 |
| hashicorp/terraform | 50369 | none | 2094 | vxc-readthrough | identical | 1927 | 1927 | 1927 | none | 0 / no fmt step (formatter findings 0 / 0) | 187.0 / 14.2 | 697.6 / 49.4 | 2904 / 1042 |
| hashicorp/terraform | 50369 | none | 2094 | vxc-migrate | identical | 1927 | 1927 | 1927 | none | 0 / 0 | 187.0 / 6.4 | 697.6 / 22.0 | 2904 / 1314 |
| gogs/gogs | 48011 | v2 | 499 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 90.7 / 9.1 | 293.5 / 31.0 | 2524 / 1254 |
| gogs/gogs | 48011 | v2 | 499 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 90.7 / 3.7 | 293.5 / 11.5 | 2524 / 770 |
| cli/cli | 47276 | v2 | 1130 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 62.4 / 6.7 | 218.6 / 23.1 | 856 / 605 |
| cli/cli | 47276 | v2 | 1130 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 62.4 / 4.4 | 218.6 / 14.8 | 856 / 604 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-readthrough | identical | 606 | 606 | 606 | none | 130 / no fmt step (formatter findings 0 / 0) | 33.3 / 4.8 | 106.2 / 13.3 | 521 / 370 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-migrate | identical | 606 | 606 | 606 | none | 130 / 130 | 33.3 / 2.4 | 106.2 / 6.1 | 521 / 310 |
| milvus-io/milvus | 46752 | v2 | 5681 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 65 / no fmt step (formatter findings 0 / 0) | 179.0 / 56.2 | 635.1 / 195.0 | 2566 / 1442 |
| milvus-io/milvus | 46752 | v2 | 5681 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 65 / 65 | 179.0 / 50.4 | 635.1 / 173.4 | 2566 / 1338 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-readthrough | identical | 12 | 12 | 12 | none | 0 / no fmt step (formatter findings 0 / 0) | 276.6 / 82.1 | 767.1 / 240.3 | 6530 / 6156 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-migrate | identical | 12 | 12 | 12 | none | 0 / 0 | 276.6 / 73.6 | 767.1 / 208.1 | 6530 / 6227 |
| juanfont/headscale | 46173 | v2 | 499 | vxc-readthrough | identical | 6 | 6 | 6 | none | 0 / no fmt step (formatter findings 0 / 0) | 201.0 / 29.7 | 716.5 / 92.8 | 4440 / 1153 |
| juanfont/headscale | 46173 | v2 | 499 | vxc-migrate | identical | 6 | 6 | 6 | none | 0 / 0 | 201.0 / 26.6 | 716.5 / 84.9 | 4440 / 1221 |
| spf13/cobra | 44859 | v2 | 36 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 15.6 / 1.6 | 46.8 / 4.8 | 423 / 211 |
| spf13/cobra | 44859 | v2 | 36 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 15.6 / 1.4 | 46.8 / 4.3 | 423 / 164 |
| danielmiessler/Fabric | 44790 | none | 269 | vxc-readthrough | identical | 316 | 316 | 316 | none | 0 / no fmt step (formatter findings 0 / 0) | 207.2 / 10.5 | 672.5 / 33.2 | 2624 / 771 |
| danielmiessler/Fabric | 44790 | none | 269 | vxc-migrate | identical | 316 | 316 | 316 | none | 0 / 0 | 207.2 / 2.1 | 672.5 / 5.6 | 2624 / 427 |
| XTLS/Xray-core | 43210 | none | 1080 | vxc-readthrough | identical | 1653 | 1653 | 1653 | none | 0 / no fmt step (formatter findings 0 / 0) | 54.5 / 12.7 | 180.5 / 42.9 | 1002 / 735 |
| XTLS/Xray-core | 43210 | none | 1080 | vxc-migrate | identical | 1653 | 1653 | 1653 | none | 0 / 0 | 54.5 / 10.0 | 180.5 / 34.8 | 1002 / 637 |
| schollz/croc | 41065 | none | 240 | vxc-readthrough | identical | 607 | 607 | 607 | none | 1 / no fmt step (formatter findings 0 / 0) | 119.4 / 5.3 | 435.1 / 16.3 | 885 / 425 |
| schollz/croc | 41065 | none | 240 | vxc-migrate | identical | 607 | 607 | 607 | none | 1 / 1 | 119.4 / 1.4 | 435.1 / 4.2 | 885 / 330 |
| yetone/magpie | 42585 | none | 7285 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 66.1 / 4.0 | 226.1 / 8.0 | 822 / 250 |
| yetone/magpie | 42585 | none | 7285 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / 2 | 66.1 / 3.9 | 226.1 / 7.8 | 822 / 187 |
| pingcap/tidb | 40782 | v2 | 4615 | vxc-readthrough | different (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | extra-finding 1, missing-finding 1 | 15 / no fmt step (formatter findings 0 / 0) | 2808.2 / 149.5 | 10710.8 / 503.2 | 3935 / 6384 |
| pingcap/tidb | 40782 | v2 | 4615 | vxc-migrate | different (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | missing-linter 1, extra-finding 1 | 15 / 15 | 2808.2 / 149.0 | 10710.8 / 500.1 | 3935 / 6279 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-readthrough | identical (typecheck 3 / 3, no benchmark) | 3 | 3 | 3 | none | 0 / no fmt step (formatter findings 0 / 0) | 89.4 / 16.1 | 269.3 / 56.4 | 2400 / 2128 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-migrate | known (typecheck 3 / 3, no benchmark) | 1 | 3 | 3 | known 2 | 0 / 0 | 89.4 / 15.7 | 269.3 / 56.7 | 2400 / 1819 |
| gofiber/fiber | 40344 | v2 | 425 | vxc-readthrough | identical | 9 | 9 | 9 | none | 0 / no fmt step (formatter findings 0 / 0) | 92.8 / 26.7 | 317.0 / 88.1 | 2882 / 1538 |
| gofiber/fiber | 40344 | v2 | 425 | vxc-migrate | identical | 9 | 9 | 9 | none | 0 / 0 | 92.8 / 25.4 | 317.0 / 82.9 | 2882 / 1258 |
| SagerNet/sing-box | 40390 | v2 | 1235 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 139.8 / 14.8 | 506.5 / 47.3 | 1594 / 925 |
| SagerNet/sing-box | 40390 | v2 | 1235 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 139.8 / 8.4 | 506.5 / 25.1 | 1594 / 771 |
| evanw/esbuild | 40195 | none | 157 | vxc-readthrough | identical | 151 | 151 | 151 | none | 1 / no fmt step (formatter findings 0 / 0) | 20.0 / 2.3 | 67.9 / 7.6 | 678 / 327 |
| evanw/esbuild | 40195 | none | 157 | vxc-migrate | identical | 151 | 151 | 151 | none | 1 / 1 | 20.0 / 1.2 | 67.9 / 4.0 | 678 / 273 |
| go-gorm/gorm | 39999 | v2 | 162 | vxc-readthrough | identical | 510 | 510 | 510 | none | 10 / no fmt step (formatter findings 5 / 5) | 42.7 / 1.4 | 68.7 / 4.3 | 408 / 293 |
| go-gorm/gorm | 39999 | v2 | 162 | vxc-migrate | identical | 510 | 510 | 510 | none | 10 / 10 | 42.7 / 0.6 | 68.7 / 1.8 | 408 / 213 |
| aquasecurity/trivy | 39833 | v2 | 1657 | vxc-readthrough | identical | 2 | 2 | 2 | none | 5 / no fmt step (formatter findings 0 / 0) | 398.0 / 42.6 | 1422.3 / 142.4 | 7854 / 1473 |
| aquasecurity/trivy | 39833 | v2 | 1657 | vxc-migrate | identical | 2 | 2 | 2 | none | 5 / 5 | 398.0 / 39.8 | 1422.3 / 135.0 | 7854 / 1471 |
| The-Vibe-Company/quivr | 39669 | none | 957 | vxc-readthrough | identical | 536 | 536 | 536 | none | 4 / no fmt step (formatter findings 0 / 0) | 71.1 / 17.9 | 259.6 / 59.5 | 1381 / 1028 |
| The-Vibe-Company/quivr | 39669 | none | 957 | vxc-migrate | identical | 536 | 536 | 536 | none | 4 / 4 | 71.1 / 14.0 | 259.6 / 46.3 | 1381 / 847 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-readthrough | identical | 56 | 56 | 56 | none | 13 / no fmt step (formatter findings 10 / 10) | 558.9 / 134.4 | 2101.2 / 502.4 | 5679 / 2421 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-migrate | identical | 56 | 56 | 56 | none | 13 / 13 | 558.9 / 130.5 | 2101.2 / 489.1 | 5679 / 2463 |
| docker/compose | 38977 | v2 | 460 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 71.0 / 8.5 | 215.6 / 21.7 | 1306 / 383 |
| docker/compose | 38977 | v2 | 460 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 71.0 / 6.3 | 215.6 / 21.6 | 1306 / 487 |
| harness/harness | 38988 | v2 | 3531 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 210.4 / 103.8 | 744.8 / 359.5 | 3041 / 1357 |
| harness/harness | 38988 | v2 | 3531 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / 2 | 210.4 / 101.7 | 744.8 / 354.8 | 3041 / 1372 |
| istio/istio | 38539 | none | 2090 | vxc-readthrough | identical | 1254 | 1254 | 1254 | none | 0 / no fmt step (formatter findings 0 / 0) | 617.4 / 73.5 | 2300.4 / 254.9 | 4826 / 2110 |
| istio/istio | 38539 | none | 2090 | vxc-migrate | identical | 1254 | 1254 | 1254 | none | 0 / 0 | 617.4 / 60.7 | 2300.4 / 210.1 | 4826 / 2018 |
| glanceapp/glance | 38403 | none | 53 | vxc-readthrough | identical | 44 | 44 | 44 | none | 2 / no fmt step (formatter findings 0 / 0) | 39.2 / 6.9 | 103.3 / 17.9 | 586 / 721 |
| glanceapp/glance | 38403 | none | 53 | vxc-migrate | identical | 44 | 44 | 44 | none | 2 / 2 | 39.2 / 2.3 | 103.3 / 6.5 | 586 / 513 |
| Tencent/WeKnora | 38386 | v2 | 3919 | vxc-readthrough | known | 5158 | 5185 | 5185 | known 27 | 87 / no fmt step (formatter findings 68 / 68) | 294.2 / 55.0 | 1048.1 / 182.4 | 6265 / 3467 |
| Tencent/WeKnora | 38386 | v2 | 3919 | vxc-migrate | known | 5158 | 5185 | 5185 | known 27 | 87 / 87 | 294.2 / 55.9 | 1048.1 / 182.9 | 6265 / 3399 |
| IceWhaleTech/CasaOS | 37750 | none | 146 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 4 / no fmt step (formatter findings 0 / 0) | 29.3 / 0.3 | 95.1 / 0.7 | 510 / 158 |
| IceWhaleTech/CasaOS | 37750 | none | 146 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 4 / 4 | 29.3 / 0.2 | 95.1 / 0.5 | 510 / 141 |
| 1Panel-dev/1Panel | 37537 | none | 769 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 97.6 / 15.3 | 331.9 / 50.4 | 3047 / 1522 |
| 1Panel-dev/1Panel | 37537 | none | 769 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / 3 | 97.6 / 9.0 | 331.9 / 28.6 | 3047 / 1315 |
| restic/restic | 37515 | v2 | 560 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 77.9 / 6.6 | 274.8 / 21.3 | 1389 / 392 |
| restic/restic | 37515 | v2 | 560 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 77.9 / 5.7 | 274.8 / 19.8 | 1389 / 361 |
| wailsapp/wails | 37219 | v1 | 443 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 114 / no fmt step (formatter findings 0 / 0) | 39.4 / 2.7 | 104.9 / 5.2 | 444 / 295 |
| wailsapp/wails | 37219 | v1 | 443 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 114 / 114 | 39.4 / 2.4 | 104.9 / 4.4 | 444 / 226 |
| hashicorp/vault | 36569 | v2 | 2642 | vxc-readthrough | identical | 4050 | 4050 | 4050 | none | 0 / no fmt step (formatter findings 0 / 0) | 581.2 / 57.9 | 2084.0 / 174.4 | 6344 / 2132 |
| hashicorp/vault | 36569 | v2 | 2642 | vxc-migrate | identical | 4050 | 4050 | 4050 | none | 0 / 0 | 581.2 / 28.0 | 2084.0 / 83.7 | 6344 / 2974 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 229.4 / 31.1 | 867.2 / 106.6 | 2728 / 2220 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / 3 | 229.4 / 21.6 | 867.2 / 72.0 | 2728 / 1556 |
| binwiederhier/ntfy | 35794 | none | 302 | vxc-readthrough | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 2 | 0 / no fmt step (formatter findings 0 / 0) | 112.4 / 12.8 | 306.3 / 40.7 | 932 / 859 |
| binwiederhier/ntfy | 35794 | none | 302 | vxc-migrate | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 2 | 0 / 0 | 112.4 / 7.7 | 306.3 / 24.5 | 932 / 681 |
| derailed/k9s | 35094 | v2 | 536 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 173.5 / 11.9 | 628.6 / 36.7 | 5913 / 1424 |
| derailed/k9s | 35094 | v2 | 536 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 173.5 / 11.0 | 628.6 / 35.1 | 5913 / 1332 |
| vxcontrol/pentagi | 35188 | v2 | 761 | vxc-readthrough | identical | 4 | 4 | 4 | none | 6 / no fmt step (formatter findings 0 / 0) | 114.2 / 24.0 | 355.0 / 79.6 | 1687 / 2044 |
| vxcontrol/pentagi | 35188 | v2 | 761 | vxc-migrate | identical | 4 | 4 | 4 | none | 6 / 6 | 114.2 / 19.7 | 355.0 / 66.1 | 1687 / 2029 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-readthrough | identical | 1098 | 1098 | 1098 | none | 1 / no fmt step (formatter findings 0 / 0) | 90.4 / 20.4 | 301.2 / 67.0 | 1365 / 733 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-migrate | identical | 1098 | 1098 | 1098 | none | 1 / 1 | 90.4 / 14.3 | 301.2 / 48.8 | 1365 / 640 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-readthrough | identical | 3 | 3 | 3 | none | 0 / no fmt step (formatter findings 0 / 0) | 48.5 / 21.5 | 165.8 / 73.0 | 1685 / 3203 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-migrate | identical | 3 | 3 | 3 | none | 0 / 0 | 48.5 / 20.9 | 165.8 / 73.3 | 1685 / 3068 |
| k3s-io/k3s | 34540 | v2 | 344 | vxc-readthrough | identical | 178 | 178 | 178 | none | 5 / no fmt step (formatter findings 0 / 0) | 498.0 / 18.3 | 1794.0 / 56.8 | 4254 / 1134 |
| k3s-io/k3s | 34540 | v2 | 344 | vxc-migrate | identical | 178 | 178 | 178 | none | 5 / 5 | 498.0 / 16.0 | 1794.0 / 51.2 | 4254 / 1099 |
| ehang-io/nps | 34256 | none | 62 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 22 / no fmt step (formatter findings 0 / 0) | 24.5 / 3.5 | 70.0 / 10.3 | 621 / 407 |
| ehang-io/nps | 34256 | none | 62 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 22 / 22 | 24.5 / 1.4 | 70.0 / 3.0 | 621 / 222 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-readthrough | identical | 274 | 274 | 274 | none | 0 / no fmt step (formatter findings 0 / 0) | 33.1 / 3.3 | 115.6 / 9.8 | 562 / 218 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-migrate | identical | 274 | 274 | 274 | none | 0 / 0 | 33.1 / 1.5 | 115.6 / 5.0 | 562 / 113 |
| zeromicro/go-zero | 33450 | none | 1026 | vxc-readthrough | identical | 808 | 808 | 808 | none | 7 / no fmt step (formatter findings 0 / 0) | 121.5 / 13.1 | 431.7 / 42.9 | 1601 / 1119 |
| zeromicro/go-zero | 33450 | none | 1026 | vxc-migrate | identical | 808 | 808 | 808 | none | 7 / 7 | 121.5 / 6.5 | 431.7 / 20.9 | 1601 / 926 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 111.6 / 8.0 | 317.5 / 24.9 | 776 / 330 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / 0 | 111.6 / 6.2 | 317.5 / 17.9 | 776 / 276 |
| projectdiscovery/nuclei | 33386 | none | 1122 | vxc-readthrough | identical | 0 | 0 | 0 | none | 31 / no fmt step (formatter findings 0 / 0) | 338.8 / 66.9 | 1216.5 / 216.8 | 2669 / 1470 |
| projectdiscovery/nuclei | 33386 | none | 1122 | vxc-migrate | identical | 0 | 0 | 0 | none | 31 / 31 | 338.8 / 48.0 | 1216.5 / 159.2 | 2669 / 1341 |
| labstack/echo | 32849 | v2 | 115 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 25.2 / 5.6 | 80.2 / 15.3 | 485 / 540 |
| labstack/echo | 32849 | v2 | 115 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 25.2 / 5.0 | 80.2 / 14.7 | 485 / 470 |
| cockroachdb/cockroach | 32640 | none | 9439 | vxc-readthrough | known (typecheck 1 / 3, no benchmark) | 1 | 1 | 3 | known 2 | 9 / no fmt step (formatter findings 0 / 0) | 230.9 / 33.1 | 818.9 / 75.0 | 2807 / 1478 |
| cockroachdb/cockroach | 32640 | none | 9439 | vxc-migrate | known (typecheck 1 / 3, no benchmark) | 1 | 1 | 3 | known 2 | 9 / 9 | 230.9 / 32.0 | 818.9 / 72.7 | 2807 / 1389 |
| beego/beego | 32429 | none | 363 | vxc-readthrough | identical | 710 | 710 | 710 | none | 0 / no fmt step (formatter findings 0 / 0) | 64.0 / 3.2 | 174.8 / 11.1 | 813 / 350 |
| beego/beego | 32429 | none | 363 | vxc-migrate | identical | 710 | 710 | 710 | none | 0 / 0 | 64.0 / 0.9 | 174.8 / 2.9 | 813 / 247 |
| grafana/k6 | 32427 | none | 913 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 69.1 / 38.3 | 235.1 / 136.1 | 1493 / 1444 |
| grafana/k6 | 32427 | none | 913 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 69.1 / 36.1 | 235.1 / 130.7 | 1493 / 1120 |
| kubernetes/minikube | 32278 | v2 | 819 | vxc-readthrough | identical | 0 | 0 | 0 | none | 8 / no fmt step (formatter findings 0 / 0) | 144.6 / 11.9 | 508.4 / 38.5 | 4228 / 925 |
| kubernetes/minikube | 32278 | v2 | 819 | vxc-migrate | identical | 0 | 0 | 0 | none | 8 / 8 | 144.6 / 10.7 | 508.4 / 36.1 | 4228 / 955 |
| iawia002/lux | 31860 | v1 | 122 | vxc-readthrough | identical | 70 | 70 | 70 | none | 0 / no fmt step (formatter findings 0 / 0) | 46.2 / 6.6 | 132.1 / 15.8 | 991 / 426 |
| iawia002/lux | 31860 | v1 | 122 | vxc-migrate | identical | 70 | 70 | 70 | none | 0 / 0 | 46.2 / 5.0 | 132.1 / 16.6 | 991 / 677 |
| abiosoft/colima | 31866 | v2 | 115 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 21.9 / 2.7 | 59.6 / 8.2 | 420 / 365 |
| abiosoft/colima | 31866 | v2 | 115 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 21.9 / 1.2 | 59.6 / 3.3 | 420 / 262 |
| gitleaks/gitleaks | 31395 | v2 | 214 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 28.6 / 3.8 | 87.2 / 10.6 | 633 / 496 |
| gitleaks/gitleaks | 31395 | v2 | 214 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 28.6 / 3.1 | 87.2 / 8.7 | 633 / 439 |
| netbirdio/netbird | 31335 | v2 | 2989 | vxc-readthrough | identical (typecheck 2 / 2, no benchmark) | 2 | 2 | 2 | none | 20 / no fmt step (formatter findings 0 / 0) | 304.7 / 55.0 | 1099.7 / 195.5 | 2550 / 1234 |
| netbirdio/netbird | 31335 | v2 | 2989 | vxc-migrate | identical (typecheck 2 / 2, no benchmark) | 2 | 2 | 2 | none | 20 / 20 | 304.7 / 55.0 | 1099.7 / 195.0 | 2550 / 1237 |
| opentofu/opentofu | 31025 | v2 | 1946 | vxc-readthrough | identical | 0 | 0 | 0 | none | 4 / no fmt step (formatter findings 0 / 0) | 196.5 / 15.8 | 701.1 / 52.5 | 2340 / 873 |
| opentofu/opentofu | 31025 | v2 | 1946 | vxc-migrate | identical | 0 | 0 | 0 | none | 4 / 4 | 196.5 / 6.7 | 701.1 / 21.6 | 2340 / 836 |
| chubin/wttr.in | 30827 | v1 | 101 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 12 / no fmt step (formatter findings 0 / 0) | 43.1 / 3.4 | 91.6 / 11.6 | 719 / 381 |
| chubin/wttr.in | 30827 | v1 | 101 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 12 / 12 | 43.1 / 3.2 | 91.6 / 10.9 | 719 / 365 |
| spf13/viper | 30557 | v2 | 33 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 20.1 / 1.8 | 54.8 / 6.0 | 488 / 206 |
| spf13/viper | 30557 | v2 | 33 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 20.1 / 1.6 | 54.8 / 5.4 | 488 / 204 |
| helm/helm | 30505 | v2 | 559 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 137.7 / 11.4 | 493.6 / 38.4 | 3784 / 589 |
| helm/helm | 30505 | v2 | 559 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 137.7 / 10.0 | 493.6 / 35.0 | 3784 / 542 |
| XIU2/CloudflareSpeedTest | 30306 | none | 8 | vxc-readthrough | identical | 29 | 29 | 29 | none | 2 / no fmt step (formatter findings 0 / 0) | 16.0 / 1.3 | 36.2 / 3.8 | 403 / 195 |
| XIU2/CloudflareSpeedTest | 30306 | none | 8 | vxc-migrate | identical | 29 | 29 | 29 | none | 2 / 2 | 16.0 / 0.1 | 36.2 / 0.2 | 403 / 140 |
| sipeed/picoclaw | 30176 | v2 | 868 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 110.7 / 21.1 | 364.0 / 77.8 | 4195 / 1437 |
| sipeed/picoclaw | 30176 | v2 | 868 | vxc-migrate | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 1 | 1 / 1 | 110.7 / 18.5 | 364.0 / 68.6 | 4195 / 1351 |
| hashicorp/consul | 30127 | v2 | 2481 | vxc-readthrough | identical | 34 | 34 | 34 | none | 1 / no fmt step (formatter findings 1 / 1) | 306.4 / 41.0 | 1140.7 / 141.9 | 5658 / 1560 |
| hashicorp/consul | 30127 | v2 | 2481 | vxc-migrate | identical | 34 | 34 | 34 | none | 1 / 1 | 306.4 / 28.8 | 1140.7 / 100.3 | 5658 / 1697 |
| micro-editor/micro | 29990 | none | 97 | vxc-readthrough | identical | 254 | 254 | 254 | none | 0 / no fmt step (formatter findings 0 / 0) | 33.0 / 4.1 | 91.3 / 11.0 | 575 / 392 |
| micro-editor/micro | 29990 | none | 97 | vxc-migrate | identical | 254 | 254 | 254 | none | 0 / 0 | 33.0 / 0.9 | 91.3 / 2.1 | 575 / 171 |
| goharbor/harbor | 29817 | v2 | 1617 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 137.8 / 39.2 | 442.4 / 138.2 | 2860 / 562 |
| goharbor/harbor | 29817 | v2 | 1617 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / 0 | 137.8 / 38.6 | 442.4 / 136.4 | 2860 / 590 |

Timings are one run each on a shared machine with warm caches where an earlier run left them: read them as orders of magnitude, not as a benchmark.

## prometheus/prometheus, vxc-readthrough

Commit `ccdfcea89903f5966d3f6b73631f1b37f907dbeb`, verdict **identical**, 1 findings matched exactly.

## prometheus/prometheus, vxc-migrate

Commit `ccdfcea89903f5966d3f6b73631f1b37f907dbeb`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## rclone/rclone, vxc-readthrough

Commit `311d5270607240dac5774f0a7dd727ca5c02f943`, verdict **identical**, 0 findings matched exactly.

## rclone/rclone, vxc-migrate

Commit `311d5270607240dac5774f0a7dd727ca5c02f943`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## charmbracelet/bubbletea, vxc-readthrough

Commit `f510168f189558d57c36ea990c4509c7ba9778f1`, verdict **identical**, 0 findings matched exactly.

## charmbracelet/bubbletea, vxc-migrate

Commit `f510168f189558d57c36ea990c4509c7ba9778f1`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## authelia/authelia, vxc-readthrough

Commit `c1c01b7cfc2a10d9720e3cd9b5fc244519702f5e`, verdict **identical**, 9 findings matched exactly.

## authelia/authelia, vxc-migrate

Commit `c1c01b7cfc2a10d9720e3cd9b5fc244519702f5e`, verdict **identical**, 9 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## go-playground/validator, vxc-readthrough

Commit `5e29d8d3e539a4175fa1b7bc2d8826f0d0d5802f`, verdict **identical**, 0 findings matched exactly.

## go-playground/validator, vxc-migrate

Commit `5e29d8d3e539a4175fa1b7bc2d8826f0d0d5802f`, verdict **identical**, 0 findings matched exactly.

## jesseduffield/lazydocker, vxc-readthrough

Commit `596fd59df6b088bb1e38c5bb08cd4fbf28b3ebfb`, verdict **identical**, 36 findings matched exactly.

## jesseduffield/lazydocker, vxc-migrate

Commit `596fd59df6b088bb1e38c5bb08cd4fbf28b3ebfb`, verdict **identical**, 36 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## TheAlgorithms/Go, vxc-readthrough

Commit `5ba447ec5ff3d1213de65b92e726ee74c5d5cc19`, verdict **identical**, 32 findings matched exactly.

## TheAlgorithms/Go, vxc-migrate

Commit `5ba447ec5ff3d1213de65b92e726ee74c5d5cc19`, verdict **identical**, 32 findings matched exactly.

## robertkrimen/otto, vxc-readthrough

Commit `c96866b0bbd17b9b3d06a06984c546bf6715b4b7`, verdict **identical**, 2267 findings matched exactly.

## robertkrimen/otto, vxc-migrate

Commit `c96866b0bbd17b9b3d06a06984c546bf6715b4b7`, verdict **identical**, 2267 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have
- golangci-lint run reports 1 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## 99designs/aws-vault, vxc-readthrough

Commit `74e2f7ac256f4da1efbc8a48a4c0c364e454acd4`, verdict **identical**, 198 findings matched exactly.

## 99designs/aws-vault, vxc-migrate

Commit `74e2f7ac256f4da1efbc8a48a4c0c364e454acd4`, verdict **identical**, 198 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## segmentio/kafka-go, vxc-readthrough

Commit `2e0b3968aa51b16beb4e221876499a6ff816cd91`, verdict **identical**, 52 findings matched exactly.

## segmentio/kafka-go, vxc-migrate

Commit `2e0b3968aa51b16beb4e221876499a6ff816cd91`, verdict **identical**, 52 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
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

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration

## kubernetes/kubernetes, vxc-readthrough

Commit `ce9710e510979a14cdbe27f70fd695cf5a703db7`, verdict **identical**, 7025 findings matched exactly.

## kubernetes/kubernetes, vxc-migrate

Commit `ce9710e510979a14cdbe27f70fd695cf5a703db7`, verdict **identical**, 7025 findings matched exactly.

## JuliusBrussee/caveman, vxc-readthrough

Commit `e74a11ccdb38b98d15c9f9545787c907dd15f0ab`, verdict **identical**, 662 findings matched exactly.

## JuliusBrussee/caveman, vxc-migrate

Commit `e74a11ccdb38b98d15c9f9545787c907dd15f0ab`, verdict **identical**, 662 findings matched exactly.

## fatedier/frp, vxc-readthrough

Commit `a2c975efb5e55102068065d61cfc17ffe34e939d`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `web/frpc/embed.go:11:12` typecheck (vxc-readthrough only): "pattern dist: no matching files found"

## fatedier/frp, vxc-migrate

Commit `a2c975efb5e55102068065d61cfc17ffe34e939d`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `web/frpc/embed.go:11:12` typecheck (vxc-migrate only): "pattern dist: no matching files found"

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## infiniflow/ragflow, vxc-readthrough

Commit `70ed4c95d7eb4af7d893da7d340a4a02550a3b50`, verdict **identical**, 1 findings matched exactly.

## infiniflow/ragflow, vxc-migrate

Commit `70ed4c95d7eb4af7d893da7d340a4a02550a3b50`, verdict **identical**, 1 findings matched exactly.

## syncthing/syncthing, vxc-readthrough

Commit `1107b3cd11dbe267a8b80bbe1f89fb86a070b5c3`, verdict **identical**, 1 findings matched exactly.

## syncthing/syncthing, vxc-migrate

Commit `1107b3cd11dbe267a8b80bbe1f89fb86a070b5c3`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## gohugoio/hugo, vxc-readthrough

Commit `37e1b7712ce641ca1e12d381be302a3ba4cb7cc6`, verdict **identical**, 993 findings matched exactly.

## gohugoio/hugo, vxc-migrate

Commit `37e1b7712ce641ca1e12d381be302a3ba4cb7cc6`, verdict **identical**, 993 findings matched exactly.

## gin-gonic/gin, vxc-readthrough

Commit `0f09c3a9b4626d9fe9979cf4d0521d6ae32ab646`, verdict **identical**, 10 findings matched exactly.

## gin-gonic/gin, vxc-migrate

Commit `0f09c3a9b4626d9fe9979cf4d0521d6ae32ab646`, verdict **identical**, 10 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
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

- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## netdata/netdata, vxc-readthrough

Commit `071786b5b91181bcd2ea2f0063fe2f7ff963af19`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `plugin/ibm.d/pkg/odbcwrapper/wrapper.go:1:0` typecheck (vxc-readthrough only): ": # github.com/netdata/netdata/go/plugins/plugin/ibm.d/pkg/odbcwrapper\nplug...

## netdata/netdata, vxc-migrate

Commit `071786b5b91181bcd2ea2f0063fe2f7ff963af19`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `plugin/ibm.d/pkg/odbcwrapper/wrapper.go:1:0` typecheck (vxc-migrate only): ": # github.com/netdata/netdata/go/plugins/plugin/ibm.d/pkg/odbcwrapper\nplugin/i...

## caddyserver/caddy, vxc-readthrough

Commit `679806f92d49e5b494200f2e90a93f228203a418`, verdict **identical**, 4 findings matched exactly.

## caddyserver/caddy, vxc-migrate

Commit `679806f92d49e5b494200f2e90a93f228203a418`, verdict **identical**, 4 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## nektos/act, vxc-readthrough

Commit `9ae6f10002ba61c3af7112d2a2df1458e22d872a`, verdict **identical**, 7 findings matched exactly.

## nektos/act, vxc-migrate

Commit `9ae6f10002ba61c3af7112d2a2df1458e22d872a`, verdict **identical**, 7 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## moby/moby, vxc-readthrough

Commit `645f1c4c50c2d98934d5b099d65811f0f0e71129`, verdict **identical**, 13 findings matched exactly.

## moby/moby, vxc-migrate

Commit `645f1c4c50c2d98934d5b099d65811f0f0e71129`, verdict **identical**, 13 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## traefik/traefik, vxc-readthrough

Commit `8fcaa7cda47c139b76e02ab3d115c168d093ac04`, verdict **identical**, 4 findings matched exactly.

## traefik/traefik, vxc-migrate

Commit `8fcaa7cda47c139b76e02ab3d115c168d093ac04`, verdict **identical**, 4 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## usememos/memos, vxc-readthrough

Commit `08e22da2ebbf6c2dd4d9e8666dc5fc5973bcea8d`, verdict **identical**, 2 findings matched exactly.

## usememos/memos, vxc-migrate

Commit `08e22da2ebbf6c2dd4d9e8666dc5fc5973bcea8d`, verdict **identical**, 2 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## FiloSottile/mkcert, vxc-readthrough

Commit `1c1dc4ed27ed5936046b6398d39cab4d657a2d8e`, verdict **identical**, 18 findings matched exactly.

## FiloSottile/mkcert, vxc-migrate

Commit `1c1dc4ed27ed5936046b6398d39cab4d657a2d8e`, verdict **identical**, 18 findings matched exactly.

## router-for-me/CLIProxyAPI, vxc-readthrough

Commit `dbe641f286a489ecb39e3c041c554371e6add864`, verdict **identical**, 1563 findings matched exactly.

## router-for-me/CLIProxyAPI, vxc-migrate

Commit `dbe641f286a489ecb39e3c041c554371e6add864`, verdict **identical**, 1563 findings matched exactly.

## go-gitea/gitea, vxc-readthrough

Commit `f9a13b6ce24900e0426f2dde8102704835eda987`, verdict **identical**, 0 findings matched exactly.

## go-gitea/gitea, vxc-migrate

Commit `f9a13b6ce24900e0426f2dde8102704835eda987`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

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

- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## MHSanaei/3x-ui, vxc-readthrough

Commit `88bda304d8b8e6275308945151466d0a139d7d3c`, verdict **identical**, 1 findings matched exactly.

## MHSanaei/3x-ui, vxc-migrate

Commit `88bda304d8b8e6275308945151466d0a139d7d3c`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## mudler/LocalAI, vxc-readthrough

Commit `8249bb94e7e75834a939f30749cbc26c973e2c6e`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/fmt: 2

Samples:

- known: would be exit-code: golangci-lint and the vxc side fail the same way (the same steps exit with the same status): no side completed, so there is nothing to co...
- known: would be exit-code: golangci-lint and the vxc side fail the same way (the same steps exit with the same status): no side completed, so there is nothing to co...

Error: golangci: level=error msg="[linters_context] typechecking error: no non-test Go files in $ACCEPT_CACHE/work/mudler__LocalAI/golangci/tree/pkg/grpc/proto"

Error: vxc-readthrough: level=warning msg="Can't process result by diff processor: git merge-base origin/master HEAD: exit status 128: fatal: Not a valid object nam...

Error: vxc-readthrough: typechecking error: no non-test Go files in $ACCEPT_CACHE/work/mudler__LocalAI/vxc-readthrough/tree/pkg/grpc/proto

## mudler/LocalAI, vxc-migrate

Commit `8249bb94e7e75834a939f30749cbc26c973e2c6e`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/fmt: 2

Samples:

- known: would be exit-code: golangci-lint and the vxc side fail the same way (the same steps exit with the same status): no side completed, so there is nothing to co...
- known: would be exit-code: golangci-lint and the vxc side fail the same way (the same steps exit with the same status): no side completed, so there is nothing to co...

Error: golangci: level=error msg="[linters_context] typechecking error: no non-test Go files in $ACCEPT_CACHE/work/mudler__LocalAI/golangci/tree/pkg/grpc/proto"

Error: vxc-migrate: level=warning msg="Can't process result by diff processor: git merge-base origin/master HEAD: exit status 128: fatal: Not a valid object name or...

Error: vxc-migrate: typed: packages=3681 roots=791 checked=2614 cached=1067 prefiltered=0 facts=2890 skipped=0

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

Commit `43bf2190ee540967c0564fddfd9ae8168a37d0c1`, verdict **identical**, 1 findings matched exactly.

## gogs/gogs, vxc-migrate

Commit `43bf2190ee540967c0564fddfd9ae8168a37d0c1`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## cli/cli, vxc-readthrough

Commit `aec38089147ae38264668843fa6126022c56a0e4`, verdict **identical**, 0 findings matched exactly.

## cli/cli, vxc-migrate

Commit `aec38089147ae38264668843fa6126022c56a0e4`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration

## v2ray/v2ray-core, vxc-readthrough

Commit `d80440f3d57b45c829dbf513306f7adf9a0f3f76`, verdict **identical**, 606 findings matched exactly.

## v2ray/v2ray-core, vxc-migrate

Commit `d80440f3d57b45c829dbf513306f7adf9a0f3f76`, verdict **identical**, 606 findings matched exactly.

## milvus-io/milvus, vxc-readthrough

Commit `abf63e92a565e5b28e9804bcea3e151187b00099`, verdict **identical**, 1 findings matched exactly.

## milvus-io/milvus, vxc-migrate

Commit `abf63e92a565e5b28e9804bcea3e151187b00099`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## Wei-Shaw/sub2api, vxc-readthrough

Commit `4233cc3d8018bf2f399c4c366d94067c42eb697e`, verdict **identical**, 12 findings matched exactly.

## Wei-Shaw/sub2api, vxc-migrate

Commit `4233cc3d8018bf2f399c4c366d94067c42eb697e`, verdict **identical**, 12 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration

## juanfont/headscale, vxc-readthrough

Commit `00822e6361eb65d14ed0d24521693bb46dcfe985`, verdict **identical**, 6 findings matched exactly.

## juanfont/headscale, vxc-migrate

Commit `00822e6361eb65d14ed0d24521693bb46dcfe985`, verdict **identical**, 6 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## spf13/cobra, vxc-readthrough

Commit `adbc8813901bba65827259daa8e22ff94ec1f30e`, verdict **identical**, 0 findings matched exactly.

## spf13/cobra, vxc-migrate

Commit `adbc8813901bba65827259daa8e22ff94ec1f30e`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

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

## pingcap/tidb, vxc-readthrough

Commit `727915525b98b6fabf74f4455f451cee299f4a75`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- missing-finding/typecheck: 1

Samples:

- missing-finding: `pkg/util/tls/tls.go:1:0` typecheck (golangci only): ": mkdir $ACCEPT_CACHE/tmp/pingcap__tidb/go-build2180161257/b9605/: no space left...
- extra-finding: `pkg/mvservice/backpressure.go:1:0` typecheck (vxc-readthrough only): ": # github.com/pingcap/tidb/pkg/mvservice [github.com/pingcap/tidb/pkg/mvservice.test]...

## pingcap/tidb, vxc-migrate

Commit `727915525b98b6fabf74f4455f451cee299f4a75`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- missing-linter/typecheck: 1

Samples:

- missing-linter: `pkg/util/tls/tls.go:1:0` typecheck (golangci only): ": mkdir $ACCEPT_CACHE/tmp/pingcap__tidb/go-build2180161257/b9605/: no space left...
- extra-finding: `pkg/mvservice/backpressure.go:1:0` typecheck (vxc-migrate only): ": # github.com/pingcap/tidb/pkg/mvservice [github.com/pingcap/tidb/pkg/mvservice.test]\npk...

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## photoprism/photoprism, vxc-readthrough

Commit `024443c4c8722459d9df484d8cfb40386ecc063a`, verdict **identical**, 3 findings matched exactly.

## photoprism/photoprism, vxc-migrate

Commit `024443c4c8722459d9df484d8cfb40386ecc063a`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `internal/ai/tensorflow/image.go:9:5` typecheck: golangci-lint "could not import github.com/wamuir/graft/tensorflow (-: # github.com/wamuir/graft/tensorflow\...
- known: `internal/ai/tensorflow/image.go:10:2` typecheck: golangci-lint "could not import github.com/wamuir/graft/tensorflow/op (~/go/pkg/mod/github.com/w...

## gofiber/fiber, vxc-readthrough

Commit `0d4d872a29e844159a59b0b9f4cd7afab6ec624a`, verdict **identical**, 9 findings matched exactly.

## gofiber/fiber, vxc-migrate

Commit `0d4d872a29e844159a59b0b9f4cd7afab6ec624a`, verdict **identical**, 9 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- vxlint migrate: run.modules-download-mode partial: vxc.yml has no modules setting: vxlint applies it when it reads this golangci-lint config, else export GOF...

## SagerNet/sing-box, vxc-readthrough

Commit `64417bc8e802367a2fb25edaddf6dee06bbed29c`, verdict **identical**, 2 findings matched exactly.

## SagerNet/sing-box, vxc-migrate

Commit `64417bc8e802367a2fb25edaddf6dee06bbed29c`, verdict **identical**, 2 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration

## evanw/esbuild, vxc-readthrough

Commit `f6058f8364fe7ab91ca57a83e02577ed74c9cae4`, verdict **identical**, 151 findings matched exactly.

## evanw/esbuild, vxc-migrate

Commit `f6058f8364fe7ab91ca57a83e02577ed74c9cae4`, verdict **identical**, 151 findings matched exactly.

## go-gorm/gorm, vxc-readthrough

Commit `ead4e04ba7c6a49654649131e587133b1d9f3eca`, verdict **identical**, 510 findings matched exactly.

## go-gorm/gorm, vxc-migrate

Commit `ead4e04ba7c6a49654649131e587133b1d9f3eca`, verdict **identical**, 510 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- golangci-lint run reports 5 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## aquasecurity/trivy, vxc-readthrough

Commit `e7c7720564f96b2c53b9837c95f6431f3a5690a1`, verdict **identical**, 2 findings matched exactly.

## aquasecurity/trivy, vxc-migrate

Commit `e7c7720564f96b2c53b9837c95f6431f3a5690a1`, verdict **identical**, 2 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## The-Vibe-Company/quivr, vxc-readthrough

Commit `40794762ba9acbf9d460d6325f29c6bc5ac33211`, verdict **identical**, 536 findings matched exactly.

## The-Vibe-Company/quivr, vxc-migrate

Commit `40794762ba9acbf9d460d6325f29c6bc5ac33211`, verdict **identical**, 536 findings matched exactly.

## tailscale/tailscale, vxc-readthrough

Commit `091ebe8543c48a8e6cca3cd2766be4e390ce991a`, verdict **identical**, 56 findings matched exactly.

## tailscale/tailscale, vxc-migrate

Commit `091ebe8543c48a8e6cca3cd2766be4e390ce991a`, verdict **identical**, 56 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- vxlint migrate: staticcheck unsupported: no check is migrated; keep running staticcheck
- golangci-lint run reports 10 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## docker/compose, vxc-readthrough

Commit `60046ef6022f64924562cb01806aaee0353ea5a1`, verdict **identical**, 1 findings matched exactly.

## docker/compose, vxc-migrate

Commit `60046ef6022f64924562cb01806aaee0353ea5a1`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## harness/harness, vxc-readthrough

Commit `494686becbacbe1d78dd5e45d03d8639cd8dc0be`, verdict **identical**, 1 findings matched exactly.

## harness/harness, vxc-migrate

Commit `494686becbacbe1d78dd5e45d03d8639cd8dc0be`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## istio/istio, vxc-readthrough

Commit `2692ea6e9eab87c513f5a105f106f9a18575d433`, verdict **identical**, 1254 findings matched exactly.

## istio/istio, vxc-migrate

Commit `2692ea6e9eab87c513f5a105f106f9a18575d433`, verdict **identical**, 1254 findings matched exactly.

## glanceapp/glance, vxc-readthrough

Commit `53aec7f392ca72143870dcb45526ec7c80a68f32`, verdict **identical**, 44 findings matched exactly.

## glanceapp/glance, vxc-migrate

Commit `53aec7f392ca72143870dcb45526ec7c80a68f32`, verdict **identical**, 44 findings matched exactly.

## Tencent/WeKnora, vxc-readthrough

Commit `c3786353b79b0541ebd5c37b40b6fbd905053ef6`, verdict **known**, 5158 findings matched exactly.

Largest differences (class/linter: count):

- known/revive: 27

Samples:

- known: `internal/im/dingtalk/adapter.go:85:41` revive: golangci-lint "unused-parameter: parameter 'c' seems to be unused, consider removing or renaming it as _" at ...
- known: `internal/im/dingtalk/adapter.go:865:60` revive: golangci-lint "unused-parameter: parameter 'incoming' seems to be unused, consider removing or renaming it a...
- known: `internal/im/dingtalk/adapter.go:901:55` revive: golangci-lint "unused-parameter: parameter 'incoming' seems to be unused, consider removing or renaming it a...

## Tencent/WeKnora, vxc-migrate

Commit `c3786353b79b0541ebd5c37b40b6fbd905053ef6`, verdict **known**, 5158 findings matched exactly.

Largest differences (class/linter: count):

- known/revive: 27

Samples:

- known: `internal/im/dingtalk/adapter.go:85:41` revive: golangci-lint "unused-parameter: parameter 'c' seems to be unused, consider removing or renaming it as _" at ...
- known: `internal/im/dingtalk/adapter.go:865:60` revive: golangci-lint "unused-parameter: parameter 'incoming' seems to be unused, consider removing or renaming it a...
- known: `internal/im/dingtalk/adapter.go:901:55` revive: golangci-lint "unused-parameter: parameter 'incoming' seems to be unused, consider removing or renaming it a...

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- golangci-lint run reports 68 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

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

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration

## wailsapp/wails, vxc-readthrough

Commit `bb5f5a6f603f846719079d4d2ab71b8c6cb25632`, verdict **identical**, 1 findings matched exactly.

## wailsapp/wails, vxc-migrate

Commit `bb5f5a6f603f846719079d4d2ab71b8c6cb25632`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have
- vxlint migrate: run.modules-download-mode partial: vxc.yml has no modules setting: vxlint applies it when it reads this golangci-lint config, else export GOF...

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

Commit `f2a23b1d3838372b70a6cadb0f0c236775d11269`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `test/server.go:5:2` typecheck (golangci only): "could not import heckel.io/ntfy/v2/server (server/server.go:169:13: pattern docs: no matching files found)"
- known: `server/server.go:169:13` typecheck (vxc-readthrough only): "pattern docs: no matching files found"

## binwiederhier/ntfy, vxc-migrate

Commit `f2a23b1d3838372b70a6cadb0f0c236775d11269`, verdict **known**, 0 findings matched exactly.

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

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## vxcontrol/pentagi, vxc-readthrough

Commit `cffed9485aa1cca70762cd08a57ac62a80406258`, verdict **identical**, 4 findings matched exactly.

## vxcontrol/pentagi, vxc-migrate

Commit `cffed9485aa1cca70762cd08a57ac62a80406258`, verdict **identical**, 4 findings matched exactly.

## v2fly/v2ray-core, vxc-readthrough

Commit `1a3ef0d307ce17fddafda88be5f24cc8c4d1c009`, verdict **identical**, 1098 findings matched exactly.

## v2fly/v2ray-core, vxc-migrate

Commit `1a3ef0d307ce17fddafda88be5f24cc8c4d1c009`, verdict **identical**, 1098 findings matched exactly.

## github/github-mcp-server, vxc-readthrough

Commit `1a3b6a7a9151343200f3566ac24ea5db29f7319e`, verdict **identical**, 3 findings matched exactly.

## github/github-mcp-server, vxc-migrate

Commit `1a3b6a7a9151343200f3566ac24ea5db29f7319e`, verdict **identical**, 3 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## k3s-io/k3s, vxc-readthrough

Commit `9b575d910f0ac0052a199f8b86e0c6ccc7c22e47`, verdict **identical**, 178 findings matched exactly.

## k3s-io/k3s, vxc-migrate

Commit `9b575d910f0ac0052a199f8b86e0c6ccc7c22e47`, verdict **identical**, 178 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## ehang-io/nps, vxc-readthrough

Commit `ab648d6f0c618c690a7a79948a7ebd686e1cdafc`, verdict **identical**, 1 findings matched exactly.

## ehang-io/nps, vxc-migrate

Commit `ab648d6f0c618c690a7a79948a7ebd686e1cdafc`, verdict **identical**, 1 findings matched exactly.

## halfrost/LeetCode-Go, vxc-readthrough

Commit `1dde49c8ab37a08f21a4fb249d7bd90af4a9c58e`, verdict **identical**, 274 findings matched exactly.

## halfrost/LeetCode-Go, vxc-migrate

Commit `1dde49c8ab37a08f21a4fb249d7bd90af4a9c58e`, verdict **identical**, 274 findings matched exactly.

## zeromicro/go-zero, vxc-readthrough

Commit `c669688265c5d714e8f5a68e4ea5e3b45316a4a3`, verdict **identical**, 808 findings matched exactly.

## zeromicro/go-zero, vxc-migrate

Commit `c669688265c5d714e8f5a68e4ea5e3b45316a4a3`, verdict **identical**, 808 findings matched exactly.

## podman-container-tools/podman, vxc-readthrough

Commit `fb80e70998d721ce6f52ed150e0afc2b3d042776`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `libpod/driver/driver.go:5:2` typecheck (vxc-readthrough only): "could not import go.podman.io/storage (~/go/pkg/mod/go.podman.io/storage@v1.65.2-...

## podman-container-tools/podman, vxc-migrate

Commit `fb80e70998d721ce6f52ed150e0afc2b3d042776`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `libpod/driver/driver.go:5:2` typecheck (vxc-migrate only): "could not import go.podman.io/storage (~/go/pkg/mod/go.podman.io/storage@v1.65.2-0.20...

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- vxlint migrate: run.modules-download-mode partial: vxc.yml has no modules setting: vxlint applies it when it reads this golangci-lint config, else export GOF...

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

Commit `d30c905fff79ef825adc96bcc647f1872a90f2ff`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `pkg/cloud/cloudpb/external_storage.go:1:0` typecheck (vxc-readthrough only): ": # github.com/cockroachdb/cockroach/pkg/cloud/cloudpb\npkg/cloud/cloudpb/exte...
- known: `pkg/util/optional/duration.go:1:0` typecheck (vxc-readthrough only): ": # github.com/cockroachdb/cockroach/pkg/util/optional\npkg/util/optional/duration.go:...

## cockroachdb/cockroach, vxc-migrate

Commit `d30c905fff79ef825adc96bcc647f1872a90f2ff`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `pkg/cloud/cloudpb/external_storage.go:1:0` typecheck (vxc-migrate only): ": # github.com/cockroachdb/cockroach/pkg/cloud/cloudpb\npkg/cloud/cloudpb/external...
- known: `pkg/util/optional/duration.go:1:0` typecheck (vxc-migrate only): ": # github.com/cockroachdb/cockroach/pkg/util/optional\npkg/util/optional/duration.go:11:4...

## beego/beego, vxc-readthrough

Commit `939cfde380bb9f15844ad633b84f037f7da21584`, verdict **identical**, 710 findings matched exactly.

## beego/beego, vxc-migrate

Commit `939cfde380bb9f15844ad633b84f037f7da21584`, verdict **identical**, 710 findings matched exactly.

## grafana/k6, vxc-readthrough

Commit `14c4018eb64d3f9f3a3d1bf16471ea40cb0f5027`, verdict **identical**, 1 findings matched exactly.

## grafana/k6, vxc-migrate

Commit `14c4018eb64d3f9f3a3d1bf16471ea40cb0f5027`, verdict **identical**, 1 findings matched exactly.

## kubernetes/minikube, vxc-readthrough

Commit `61e410233d20e551ff1ec58895ef3d09051300ad`, verdict **identical**, 0 findings matched exactly.

## kubernetes/minikube, vxc-migrate

Commit `61e410233d20e551ff1ec58895ef3d09051300ad`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## iawia002/lux, vxc-readthrough

Commit `dd00f6d258d80b6684a0b9402d7124e5c18ef42f`, verdict **identical**, 70 findings matched exactly.

## iawia002/lux, vxc-migrate

Commit `dd00f6d258d80b6684a0b9402d7124e5c18ef42f`, verdict **identical**, 70 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## abiosoft/colima, vxc-readthrough

Commit `49dfe87aecc1645905d0fb8a0e43ce29e12138f6`, verdict **identical**, 0 findings matched exactly.

## abiosoft/colima, vxc-migrate

Commit `49dfe87aecc1645905d0fb8a0e43ce29e12138f6`, verdict **identical**, 0 findings matched exactly.

## gitleaks/gitleaks, vxc-readthrough

Commit `5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c`, verdict **identical**, 2 findings matched exactly.

## gitleaks/gitleaks, vxc-migrate

Commit `5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c`, verdict **identical**, 2 findings matched exactly.

## netbirdio/netbird, vxc-readthrough

Commit `f9f6bc56ba6e174a2d8e0d0afed23870205ae753`, verdict **identical**, 2 findings matched exactly.

## netbirdio/netbird, vxc-migrate

Commit `f9f6bc56ba6e174a2d8e0d0afed23870205ae753`, verdict **identical**, 2 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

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

- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have

## spf13/viper, vxc-readthrough

Commit `528f7416c4b56a4948673984b190bf8713f0c3c4`, verdict **identical**, 1 findings matched exactly.

## spf13/viper, vxc-migrate

Commit `528f7416c4b56a4948673984b190bf8713f0c3c4`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

## helm/helm, vxc-readthrough

Commit `2952f151ad7d0948282367907ddcec375cec1f32`, verdict **identical**, 0 findings matched exactly.

## helm/helm, vxc-migrate

Commit `2952f151ad7d0948282367907ddcec375cec1f32`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## XIU2/CloudflareSpeedTest, vxc-readthrough

Commit `50b42c7f95cfb06413740ce6e1967578ebe63380`, verdict **identical**, 29 findings matched exactly.

## XIU2/CloudflareSpeedTest, vxc-migrate

Commit `50b42c7f95cfb06413740ce6e1967578ebe63380`, verdict **identical**, 29 findings matched exactly.

## sipeed/picoclaw, vxc-readthrough

Commit `bbf6893ca7afad27f1d00a0f5a45982a549c6ed6`, verdict **identical**, 1 findings matched exactly.

## sipeed/picoclaw, vxc-migrate

Commit `bbf6893ca7afad27f1d00a0f5a45982a549c6ed6`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `pkg/channels/matrix/matrix.go:23:2` typecheck: golangci-lint "could not import maunium.net/go/mautrix/crypto/cryptohelper (~/go/pkg/mod/maunium.n...

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: golines unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration

## hashicorp/consul, vxc-readthrough

Commit `98fd79d3186d9f524bf5a413cab8703ba96cb8ba`, verdict **identical**, 34 findings matched exactly.

## hashicorp/consul, vxc-migrate

Commit `98fd79d3186d9f524bf5a413cab8703ba96cb8ba`, verdict **identical**, 34 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- golangci-lint run reports 1 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## micro-editor/micro, vxc-readthrough

Commit `fbbc7cc94e3ccea3b81035a89e5faf05ca6b129f`, verdict **identical**, 254 findings matched exactly.

## micro-editor/micro, vxc-migrate

Commit `fbbc7cc94e3ccea3b81035a89e5faf05ca6b129f`, verdict **identical**, 254 findings matched exactly.

## goharbor/harbor, vxc-readthrough

Commit `3cc8b5c161d34de16b27c17d1b2fc4bc5a7a046f`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `server/v2.0/handler/handler.go:29:2` typecheck (vxc-readthrough only): "could not import github.com/goharbor/harbor/src/server/v2.0/restapi (server/v2.0/han...

## goharbor/harbor, vxc-migrate

Commit `3cc8b5c161d34de16b27c17d1b2fc4bc5a7a046f`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `server/v2.0/handler/handler.go:29:2` typecheck (vxc-migrate only): "could not import github.com/goharbor/harbor/src/server/v2.0/restapi (server/v2.0/handler...

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## golangci-lint reuse

Accounted for 100 of 100 planned repositories. Would reuse 0 of 100 golangci-lint sides in shadow checks. 0 would give a different result. Reused 0, verified 0, audited 0, verification errors 0.

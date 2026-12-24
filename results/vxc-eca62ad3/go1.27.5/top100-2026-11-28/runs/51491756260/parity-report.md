# Acceptance run 2026-12-24-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept`. Go: go1.27.5.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.16.0 built with go1.27.5 from (unknown, modified: ?, mod sum: "h1:Er6YTUyprObczJMwYGBKo1VGQQL8SkVxeDUWCXrGnl8=") on (unknown) | `5a3bb10bc4d42f7632e93688e04fceff6618a89baae95f54031c6843fce624e0` |
| vxc | vxc (devel) (commit eca62ad35e3dd7a0a3c2796123058d33f0f75b1e) | `cb38b5479cc8414c337b037412b7647fabc437d8ce7b0371068bc33c752ed54c` |
| vxlint | vxlint (devel) (commit eca62ad35e3dd7a0a3c2796123058d33f0f75b1e) | `8a576b3f09483da81e187d4876cd70083dc8f9c5a35048346decfd73df53482b` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), swaggo (github.com/golangci/swaggoswag 77f2aca3143e), gci v0.14.0 w... | `b27f672f4a2647cad84cec0d1db76a0f421a4a2bf13e8586d36d9c0c41c85eb9` |

Repositories: 100 run, 5 excluded. Verdicts: different 2, identical 179, known 19. Differences: known 33, missing-linter 1, extra-finding 2, missing-finding 1.

| vxc path | identical | known | different | failed |
| --- | ---: | ---: | ---: | ---: |
| vxc-readthrough | 89 | 10 | 1 | 0 |
| vxc-migrate | 90 | 9 | 1 | 0 |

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
| prometheus/prometheus | 67907 | v2 | 769 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 442.3 / 30.2 | 1569.6 / 97.5 | 5818 / 975 |
| prometheus/prometheus | 67907 | v2 | 769 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 442.3 / 26.1 | 1569.6 / 86.2 | 5818 / 968 |
| rclone/rclone | 61331 | v2 | 1226 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 150.9 / 19.3 | 528.1 / 64.8 | 5753 / 996 |
| rclone/rclone | 61331 | v2 | 1226 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 150.9 / 18.0 | 528.1 / 61.7 | 5753 / 887 |
| charmbracelet/bubbletea | 45904 | v2 | 126 | vxc-readthrough | identical | 0 | 0 | 0 | none | 2 / no fmt step (formatter findings 0 / 0) | 10.6 / 1.2 | 31.4 / 3.5 | 371 / 157 |
| charmbracelet/bubbletea | 45904 | v2 | 126 | vxc-migrate | identical | 0 | 0 | 0 | none | 2 / 2 | 10.6 / 1.1 | 31.4 / 3.2 | 371 / 153 |
| authelia/authelia | 29756 | v2 | 1083 | vxc-readthrough | identical | 9 | 9 | 9 | none | 1 / no fmt step (formatter findings 0 / 0) | 199.6 / 17.1 | 623.6 / 58.7 | 5031 / 1115 |
| authelia/authelia | 29756 | v2 | 1083 | vxc-migrate | identical | 9 | 9 | 9 | none | 1 / 1 | 199.6 / 15.9 | 623.6 / 54.5 | 5031 / 1118 |
| go-playground/validator | 20250 | v2 | 86 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 23.8 / 2.6 | 73.9 / 7.1 | 561 / 216 |
| go-playground/validator | 20250 | v2 | 86 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 23.8 / 1.2 | 73.9 / 4.1 | 561 / 189 |
| jesseduffield/lazydocker | 53473 | v1 | 87 | vxc-readthrough | identical | 36 | 36 | 36 | none | 0 / no fmt step (formatter findings 0 / 0) | 25.5 / 2.9 | 87.5 / 9.3 | 423 / 216 |
| jesseduffield/lazydocker | 53473 | v1 | 87 | vxc-migrate | identical | 36 | 36 | 36 | none | 0 / 0 | 25.5 / 1.0 | 87.5 / 3.3 | 423 / 161 |
| TheAlgorithms/Go | 18278 | v1 | 494 | vxc-readthrough | identical | 32 | 32 | 32 | none | 0 / no fmt step (formatter findings 0 / 0) | 10.4 / 1.1 | 31.2 / 2.9 | 311 / 153 |
| TheAlgorithms/Go | 18278 | v1 | 494 | vxc-migrate | identical | 32 | 32 | 32 | none | 0 / 0 | 10.4 / 0.4 | 31.2 / 1.1 | 311 / 141 |
| robertkrimen/otto | 8464 | v1 | 135 | vxc-readthrough | identical | 2267 | 2267 | 2267 | none | 1 / no fmt step (formatter findings 1 / 1) | 36.5 / 3.8 | 116.4 / 12.5 | 930 / 326 |
| robertkrimen/otto | 8464 | v1 | 135 | vxc-migrate | identical | 2267 | 2267 | 2267 | none | 1 / 1 | 36.5 / 4.1 | 116.4 / 11.6 | 930 / 322 |
| 99designs/aws-vault | 8994 | v1 | 55 | vxc-readthrough | identical | 198 | 198 | 198 | none | 0 / no fmt step (formatter findings 0 / 0) | 30.1 / 2.2 | 81.1 / 7.3 | 628 / 195 |
| 99designs/aws-vault | 8994 | v1 | 55 | vxc-migrate | identical | 198 | 198 | 198 | none | 0 / 0 | 30.1 / 2.1 | 81.1 / 6.8 | 628 / 187 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-readthrough | identical | 52 | 52 | 52 | none | 6 / no fmt step (formatter findings 4 / 4) | 19.5 / 1.9 | 60.1 / 6.4 | 882 / 286 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-migrate | identical | 52 | 52 | 52 | none | 6 / 6 | 19.5 / 1.8 | 60.1 / 5.8 | 882 / 224 |
| avelino/awesome-go | 196388 | none | 19 | vxc-readthrough | identical | 8 | 8 | 8 | none | 1 / no fmt step (formatter findings 0 / 0) | 17.0 / 1.5 | 45.2 / 4.5 | 435 / 241 |
| avelino/awesome-go | 196388 | none | 19 | vxc-migrate | identical | 8 | 8 | 8 | none | 1 / 1 | 17.0 / 0.2 | 45.2 / 0.4 | 435 / 140 |
| ollama/ollama | 188337 | v2 | 1179 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 96.3 / 13.6 | 339.0 / 48.1 | 1912 / 904 |
| ollama/ollama | 188337 | v2 | 1179 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 96.3 / 10.1 | 339.0 / 36.1 | 1912 / 779 |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-readthrough | identical | 7025 | 7025 | 7025 | none | 4 / no fmt step (formatter findings 0 / 0) | 611.5 / 34.6 | 2246.8 / 116.0 | 6577 / 1626 |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-migrate | identical | 7025 | 7025 | 7025 | none | 4 / 4 | 611.5 / 29.5 | 2246.8 / 99.9 | 6577 / 1617 |
| JuliusBrussee/caveman | 123340 | none | 712 | vxc-readthrough | identical | 662 | 662 | 662 | none | 9 / no fmt step (formatter findings 0 / 0) | 58.9 / 8.7 | 207.4 / 27.4 | 2225 / 1411 |
| JuliusBrussee/caveman | 123340 | none | 712 | vxc-migrate | identical | 662 | 662 | 662 | none | 9 / 9 | 58.9 / 4.2 | 207.4 / 13.7 | 2225 / 661 |
| fatedier/frp | 110838 | v2 | 383 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 1 / no fmt step (formatter findings 0 / 0) | 45.7 / 5.5 | 144.9 / 18.7 | 725 / 418 |
| fatedier/frp | 110838 | v2 | 383 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 1 / 1 | 45.7 / 5.1 | 144.9 / 17.1 | 725 / 434 |
| infiniflow/ragflow | 94840 | none | 3620 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 227.5 / 48.0 | 860.9 / 175.7 | 3805 / 1979 |
| infiniflow/ragflow | 94840 | none | 3620 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / 0 | 227.5 / 33.0 | 860.9 / 122.2 | 3805 / 1881 |
| syncthing/syncthing | 90932 | v2 | 548 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 68.3 / 5.5 | 166.1 / 17.5 | 586 / 424 |
| syncthing/syncthing | 90932 | v2 | 548 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / 1 | 68.3 / 4.8 | 166.1 / 16.3 | 586 / 427 |
| gohugoio/hugo | 90579 | none | 916 | vxc-readthrough | identical | 993 | 993 | 993 | none | 0 / no fmt step (formatter findings 0 / 0) | 902.8 / 19.6 | 3326.3 / 68.0 | 4124 / 830 |
| gohugoio/hugo | 90579 | none | 916 | vxc-migrate | identical | 993 | 993 | 993 | none | 0 / 0 | 902.8 / 15.2 | 3326.3 / 54.2 | 4124 / 689 |
| gin-gonic/gin | 89605 | v2 | 99 | vxc-readthrough | identical | 10 | 10 | 10 | none | 3 / no fmt step (formatter findings 1 / 1) | 34.6 / 2.6 | 97.1 / 8.4 | 1180 / 304 |
| gin-gonic/gin | 89605 | v2 | 99 | vxc-migrate | identical | 10 | 10 | 10 | none | 3 / 3 | 34.6 / 2.3 | 97.1 / 7.6 | 1180 / 329 |
| junegunn/fzf | 84522 | none | 91 | vxc-readthrough | identical | 132 | 132 | 132 | none | 0 / no fmt step (formatter findings 0 / 0) | 19.3 / 2.4 | 57.1 / 7.0 | 399 / 372 |
| junegunn/fzf | 84522 | none | 91 | vxc-migrate | identical | 132 | 132 | 132 | none | 0 / 0 | 19.3 / 1.2 | 57.1 / 3.1 | 399 / 308 |
| jesseduffield/lazygit | 84138 | v2 | 1366 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 64.5 / 7.1 | 224.4 / 22.7 | 2671 / 389 |
| jesseduffield/lazygit | 84138 | v2 | 1366 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 64.5 / 6.4 | 224.4 / 21.6 | 2671 / 357 |
| netdata/netdata | 81668 | none | 4644 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 325.1 / 9.0 | 1129.8 / 26.1 | 2604 / 550 |
| netdata/netdata | 81668 | none | 4644 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / 0 | 325.1 / 9.0 | 1129.8 / 26.0 | 2604 / 528 |
| caddyserver/caddy | 79637 | v2 | 429 | vxc-readthrough | identical | 4 | 4 | 4 | none | 22 / no fmt step (formatter findings 0 / 0) | 54.7 / 5.7 | 186.9 / 19.6 | 1330 / 500 |
| caddyserver/caddy | 79637 | v2 | 429 | vxc-migrate | identical | 4 | 4 | 4 | none | 22 / 22 | 54.7 / 5.2 | 186.9 / 18.0 | 1330 / 461 |
| nektos/act | 72815 | v2 | 151 | vxc-readthrough | identical | 7 | 7 | 7 | none | 0 / no fmt step (formatter findings 0 / 0) | 56.6 / 5.0 | 180.8 / 17.2 | 866 / 389 |
| nektos/act | 72815 | v2 | 151 | vxc-migrate | identical | 7 | 7 | 7 | none | 0 / 0 | 56.6 / 5.5 | 180.8 / 16.3 | 866 / 419 |
| moby/moby | 72316 | v2 | 2384 | vxc-readthrough | identical | 13 | 13 | 13 | none | 1 / no fmt step (formatter findings 0 / 0) | 230.8 / 26.9 | 801.1 / 91.7 | 2822 / 887 |
| moby/moby | 72316 | v2 | 2384 | vxc-migrate | identical | 13 | 13 | 13 | none | 1 / 1 | 230.8 / 25.7 | 801.1 / 88.9 | 2822 / 975 |
| traefik/traefik | 65764 | v2 | 809 | vxc-readthrough | identical | 4 | 4 | 4 | none | 0 / no fmt step (formatter findings 0 / 0) | 765.0 / 28.6 | 2473.2 / 102.3 | 7185 / 1146 |
| traefik/traefik | 65764 | v2 | 809 | vxc-migrate | identical | 4 | 4 | 4 | none | 0 / 0 | 765.0 / 26.2 | 2473.2 / 93.8 | 7185 / 1135 |
| usememos/memos | 64751 | v2 | 576 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 159.2 / 12.4 | 588.7 / 42.7 | 6041 / 1257 |
| usememos/memos | 64751 | v2 | 576 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 159.2 / 11.2 | 588.7 / 39.7 | 6041 / 1283 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-readthrough | identical | 18 | 18 | 18 | none | 0 / no fmt step (formatter findings 0 / 0) | 11.7 / 0.9 | 27.2 / 2.8 | 377 / 207 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-migrate | identical | 18 | 18 | 18 | none | 0 / 0 | 11.7 / 0.1 | 27.2 / 0.2 | 377 / 141 |
| router-for-me/CLIProxyAPI | 59628 | none | 2523 | vxc-readthrough | identical | 1563 | 1563 | 1563 | none | 2 / no fmt step (formatter findings 0 / 0) | 166.7 / 20.7 | 590.7 / 69.0 | 3163 / 1858 |
| router-for-me/CLIProxyAPI | 59628 | none | 2523 | vxc-migrate | identical | 1563 | 1563 | 1563 | none | 2 / 2 | 166.7 / 15.3 | 590.7 / 53.7 | 3163 / 1806 |
| go-gitea/gitea | 59321 | v2 | 3231 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 329.3 / 34.0 | 1160.4 / 115.0 | 6429 / 1251 |
| go-gitea/gitea | 59321 | v2 | 3231 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 329.3 / 31.2 | 1160.4 / 104.4 | 6429 / 1344 |
| multica-ai/multica | 58217 | none | 2986 | vxc-readthrough | identical | 3907 | 3907 | 3907 | none | 13 / no fmt step (formatter findings 0 / 0) | 190.9 / 18.5 | 669.9 / 58.4 | 3233 / 1588 |
| multica-ai/multica | 58217 | none | 2986 | vxc-migrate | identical | 3907 | 3907 | 3907 | none | 13 / 13 | 190.9 / 14.8 | 669.9 / 47.5 | 3233 / 1575 |
| alibaba/open-code-review | 56934 | none | 593 | vxc-readthrough | identical | 464 | 464 | 464 | none | 0 / no fmt step (formatter findings 0 / 0) | 64.5 / 5.0 | 222.9 / 16.0 | 1585 / 575 |
| alibaba/open-code-review | 56934 | none | 593 | vxc-migrate | identical | 464 | 464 | 464 | none | 0 / 0 | 64.5 / 1.8 | 222.9 / 5.6 | 1585 / 456 |
| wagoodman/dive | 54773 | v2 | 145 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 53.9 / 4.5 | 180.1 / 15.4 | 645 / 278 |
| wagoodman/dive | 54773 | v2 | 145 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 53.9 / 0.7 | 180.1 / 1.7 | 645 / 155 |
| etcd-io/etcd | 52661 | none | 1107 | vxc-readthrough | identical | 65 | 65 | 65 | none | 0 / no fmt step (formatter findings 0 / 0) | 36.7 / 2.8 | 115.2 / 9.2 | 624 / 293 |
| etcd-io/etcd | 52661 | none | 1107 | vxc-migrate | identical | 65 | 65 | 65 | none | 0 / 0 | 36.7 / 0.6 | 115.2 / 1.6 | 624 / 191 |
| QuantumNous/new-api | 52662 | none | 1152 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 142.5 / 14.1 | 508.2 / 44.7 | 2039 / 1329 |
| QuantumNous/new-api | 52662 | none | 1152 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / 1 | 142.5 / 5.6 | 508.2 / 19.4 | 2039 / 654 |
| ethereum/go-ethereum | 51489 | v2 | 1472 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 126.8 / 17.3 | 441.4 / 44.0 | 2291 / 847 |
| ethereum/go-ethereum | 51489 | v2 | 1472 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 126.8 / 16.5 | 441.4 / 41.1 | 2291 / 821 |
| MHSanaei/3x-ui | 50819 | v2 | 1145 | vxc-readthrough | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 2 | 0 / no fmt step (formatter findings 0 / 0) | 103.7 / 10.4 | 365.2 / 34.0 | 4378 / 1266 |
| MHSanaei/3x-ui | 50819 | v2 | 1145 | vxc-migrate | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 2 | 0 / 0 | 103.7 / 5.5 | 365.2 / 16.4 | 4378 / 1283 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-readthrough | known | 0 | 0 | 0 | known 2 | 59 / no fmt step (formatter findings 0 / 0) | 387.9 / 48.9 | 1381.2 / 151.6 | 939 / 1734 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-migrate | known | 0 | 0 | 0 | known 2 | 59 / 59 | 387.9 / 42.2 | 1381.2 / 129.9 | 939 / 1625 |
| AlistGo/alist | 50495 | none | 804 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 24 / no fmt step (formatter findings 0 / 0) | 156.4 / 13.6 | 493.5 / 45.8 | 760 / 749 |
| AlistGo/alist | 50495 | none | 804 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 24 / 24 | 156.4 / 4.1 | 493.5 / 13.0 | 760 / 581 |
| hashicorp/terraform | 50369 | none | 2094 | vxc-readthrough | identical | 1927 | 1927 | 1927 | none | 0 / no fmt step (formatter findings 0 / 0) | 191.8 / 14.3 | 712.7 / 50.1 | 2961 / 1097 |
| hashicorp/terraform | 50369 | none | 2094 | vxc-migrate | identical | 1927 | 1927 | 1927 | none | 0 / 0 | 191.8 / 6.4 | 712.7 / 22.3 | 2961 / 1248 |
| gogs/gogs | 48011 | v2 | 499 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 87.3 / 9.1 | 303.7 / 30.0 | 3265 / 1295 |
| gogs/gogs | 48011 | v2 | 499 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 87.3 / 3.0 | 303.7 / 9.8 | 3265 / 543 |
| cli/cli | 47276 | v2 | 1130 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 106.1 / 8.5 | 344.3 / 26.1 | 833 / 347 |
| cli/cli | 47276 | v2 | 1130 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 106.1 / 4.1 | 344.3 / 13.1 | 833 / 302 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-readthrough | identical | 606 | 606 | 606 | none | 130 / no fmt step (formatter findings 0 / 0) | 29.1 / 3.6 | 85.8 / 10.8 | 572 / 364 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-migrate | identical | 606 | 606 | 606 | none | 130 / 130 | 29.1 / 2.1 | 85.8 / 5.2 | 572 / 301 |
| milvus-io/milvus | 46752 | v2 | 5681 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 65 / no fmt step (formatter findings 0 / 0) | 261.0 / 84.2 | 933.9 / 287.5 | 4292 / 1520 |
| milvus-io/milvus | 46752 | v2 | 5681 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 65 / 65 | 261.0 / 74.1 | 933.9 / 250.4 | 4292 / 1409 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-readthrough | identical | 12 | 12 | 12 | none | 0 / no fmt step (formatter findings 0 / 0) | 274.5 / 36.0 | 800.6 / 110.5 | 6721 / 3247 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-migrate | identical | 12 | 12 | 12 | none | 0 / 0 | 274.5 / 26.3 | 800.6 / 77.1 | 6721 / 3277 |
| juanfont/headscale | 46173 | v2 | 499 | vxc-readthrough | identical | 6 | 6 | 6 | none | 0 / no fmt step (formatter findings 0 / 0) | 133.9 / 14.2 | 496.4 / 50.5 | 5959 / 1638 |
| juanfont/headscale | 46173 | v2 | 499 | vxc-migrate | identical | 6 | 6 | 6 | none | 0 / 0 | 133.9 / 12.9 | 496.4 / 47.4 | 5959 / 1181 |
| spf13/cobra | 44859 | v2 | 36 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 11.5 / 1.1 | 34.1 / 3.4 | 374 / 220 |
| spf13/cobra | 44859 | v2 | 36 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 11.5 / 1.0 | 34.1 / 3.0 | 374 / 166 |
| danielmiessler/Fabric | 44790 | none | 269 | vxc-readthrough | identical | 316 | 316 | 316 | none | 0 / no fmt step (formatter findings 0 / 0) | 165.9 / 7.6 | 521.0 / 25.2 | 2591 / 649 |
| danielmiessler/Fabric | 44790 | none | 269 | vxc-migrate | identical | 316 | 316 | 316 | none | 0 / 0 | 165.9 / 1.4 | 521.0 / 3.9 | 2591 / 398 |
| XTLS/Xray-core | 43210 | none | 1080 | vxc-readthrough | identical | 1653 | 1653 | 1653 | none | 0 / no fmt step (formatter findings 0 / 0) | 81.4 / 19.4 | 268.7 / 64.8 | 1094 / 719 |
| XTLS/Xray-core | 43210 | none | 1080 | vxc-migrate | identical | 1653 | 1653 | 1653 | none | 0 / 0 | 81.4 / 15.1 | 268.7 / 51.1 | 1094 / 583 |
| schollz/croc | 41065 | none | 240 | vxc-readthrough | identical | 607 | 607 | 607 | none | 1 / no fmt step (formatter findings 0 / 0) | 156.8 / 6.6 | 564.3 / 21.3 | 879 / 423 |
| schollz/croc | 41065 | none | 240 | vxc-migrate | identical | 607 | 607 | 607 | none | 1 / 1 | 156.8 / 1.6 | 564.3 / 4.8 | 879 / 324 |
| yetone/magpie | 42585 | none | 7285 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 68.0 / 3.8 | 236.8 / 7.9 | 904 / 252 |
| yetone/magpie | 42585 | none | 7285 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / 2 | 68.0 / 3.7 | 236.8 / 7.7 | 904 / 198 |
| pingcap/tidb | 40782 | v2 | 4615 | vxc-readthrough | different (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | extra-finding 1, missing-finding 1 | 15 / no fmt step (formatter findings 0 / 0) | 3171.1 / 183.3 | 11719.4 / 595.6 | 3118 / 6366 |
| pingcap/tidb | 40782 | v2 | 4615 | vxc-migrate | different (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | missing-linter 1, extra-finding 1 | 15 / 15 | 3171.1 / 177.9 | 11719.4 / 574.5 | 3118 / 5041 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-readthrough | known (typecheck 1 / 3, no benchmark) | 0 | 1 | 3 | known 4 | 0 / no fmt step (formatter findings 0 / 0) | 105.3 / 18.9 | 308.0 / 64.7 | 1227 / 1750 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-migrate | known (typecheck 1 / 3, no benchmark) | 0 | 1 | 3 | known 4 | 0 / 0 | 105.3 / 18.2 | 308.0 / 63.3 | 1227 / 1420 |
| gofiber/fiber | 40344 | v2 | 425 | vxc-readthrough | identical | 9 | 9 | 9 | none | 0 / no fmt step (formatter findings 0 / 0) | 60.2 / 18.8 | 210.5 / 61.1 | 2756 / 1215 |
| gofiber/fiber | 40344 | v2 | 425 | vxc-migrate | identical | 9 | 9 | 9 | none | 0 / 0 | 60.2 / 16.4 | 210.5 / 54.1 | 2756 / 1500 |
| SagerNet/sing-box | 40390 | v2 | 1235 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 142.7 / 14.0 | 489.4 / 44.0 | 1480 / 794 |
| SagerNet/sing-box | 40390 | v2 | 1235 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 142.7 / 8.2 | 489.4 / 23.9 | 1480 / 811 |
| evanw/esbuild | 40195 | none | 157 | vxc-readthrough | identical | 151 | 151 | 151 | none | 1 / no fmt step (formatter findings 0 / 0) | 27.9 / 3.1 | 93.0 / 10.3 | 635 / 321 |
| evanw/esbuild | 40195 | none | 157 | vxc-migrate | identical | 151 | 151 | 151 | none | 1 / 1 | 27.9 / 2.1 | 93.0 / 5.5 | 635 / 288 |
| go-gorm/gorm | 39999 | v2 | 162 | vxc-readthrough | identical | 510 | 510 | 510 | none | 10 / no fmt step (formatter findings 5 / 5) | 56.6 / 1.9 | 92.7 / 5.9 | 428 / 259 |
| go-gorm/gorm | 39999 | v2 | 162 | vxc-migrate | identical | 510 | 510 | 510 | none | 10 / 10 | 56.6 / 0.8 | 92.7 / 2.4 | 428 / 212 |
| aquasecurity/trivy | 39833 | v2 | 1657 | vxc-readthrough | identical | 2 | 2 | 2 | none | 5 / no fmt step (formatter findings 0 / 0) | 389.1 / 36.4 | 1384.4 / 123.3 | 11019 / 1415 |
| aquasecurity/trivy | 39833 | v2 | 1657 | vxc-migrate | identical | 2 | 2 | 2 | none | 5 / 5 | 389.1 / 34.1 | 1384.4 / 118.5 | 11019 / 1453 |
| The-Vibe-Company/quivr | 39669 | none | 957 | vxc-readthrough | identical | 536 | 536 | 536 | none | 4 / no fmt step (formatter findings 0 / 0) | 82.4 / 8.1 | 299.1 / 27.8 | 1488 / 565 |
| The-Vibe-Company/quivr | 39669 | none | 957 | vxc-migrate | identical | 536 | 536 | 536 | none | 4 / 4 | 82.4 / 3.8 | 299.1 / 12.9 | 1488 / 501 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-readthrough | identical | 56 | 56 | 56 | none | 13 / no fmt step (formatter findings 10 / 10) | 645.8 / 19.9 | 2335.9 / 66.4 | 2970 / 1050 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-migrate | identical | 56 | 56 | 56 | none | 13 / 13 | 645.8 / 16.3 | 2335.9 / 55.0 | 2970 / 1137 |
| docker/compose | 38977 | v2 | 460 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 79.2 / 9.4 | 242.4 / 23.2 | 1249 / 396 |
| docker/compose | 38977 | v2 | 460 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 79.2 / 7.0 | 242.4 / 23.3 | 1249 / 496 |
| harness/harness | 38988 | v2 | 3531 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 127.8 / 29.6 | 471.8 / 104.5 | 2076 / 1293 |
| harness/harness | 38988 | v2 | 3531 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / 2 | 127.8 / 29.2 | 471.8 / 102.7 | 2076 / 1387 |
| istio/istio | 38539 | none | 2090 | vxc-readthrough | identical | 1254 | 1254 | 1254 | none | 0 / no fmt step (formatter findings 0 / 0) | 677.8 / 25.1 | 2434.1 / 83.8 | 4535 / 851 |
| istio/istio | 38539 | none | 2090 | vxc-migrate | identical | 1254 | 1254 | 1254 | none | 0 / 0 | 677.8 / 12.5 | 2434.1 / 39.2 | 4535 / 719 |
| glanceapp/glance | 38403 | none | 53 | vxc-readthrough | identical | 44 | 44 | 44 | none | 2 / no fmt step (formatter findings 0 / 0) | 38.2 / 4.0 | 102.6 / 12.7 | 585 / 472 |
| glanceapp/glance | 38403 | none | 53 | vxc-migrate | identical | 44 | 44 | 44 | none | 2 / 2 | 38.2 / 0.5 | 102.6 / 1.1 | 585 / 157 |
| Tencent/WeKnora | 38386 | v2 | 3919 | vxc-readthrough | identical | 5185 | 5185 | 5185 | none | 87 / no fmt step (formatter findings 68 / 68) | 294.2 / 27.9 | 1057.7 / 99.1 | 6693 / 2022 |
| Tencent/WeKnora | 38386 | v2 | 3919 | vxc-migrate | identical | 5185 | 5185 | 5185 | none | 87 / 87 | 294.2 / 25.2 | 1057.7 / 89.2 | 6693 / 2077 |
| IceWhaleTech/CasaOS | 37750 | none | 146 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 4 / no fmt step (formatter findings 0 / 0) | 30.9 / 0.3 | 99.5 / 0.7 | 533 / 152 |
| IceWhaleTech/CasaOS | 37750 | none | 146 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 4 / 4 | 30.9 / 0.2 | 99.5 / 0.5 | 533 / 140 |
| 1Panel-dev/1Panel | 37537 | none | 769 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 127.8 / 12.0 | 407.2 / 38.4 | 3094 / 1298 |
| 1Panel-dev/1Panel | 37537 | none | 769 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / 3 | 127.8 / 4.3 | 407.2 / 12.4 | 3094 / 909 |
| restic/restic | 37515 | v2 | 560 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 64.8 / 4.7 | 218.7 / 16.7 | 1342 / 371 |
| restic/restic | 37515 | v2 | 560 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 64.8 / 4.9 | 218.7 / 15.8 | 1342 / 365 |
| wailsapp/wails | 37219 | v1 | 443 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 114 / no fmt step (formatter findings 0 / 0) | 42.5 / 3.4 | 139.3 / 6.7 | 458 / 295 |
| wailsapp/wails | 37219 | v1 | 443 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 114 / 114 | 42.5 / 2.9 | 139.3 / 5.7 | 458 / 220 |
| hashicorp/vault | 36569 | v2 | 2642 | vxc-readthrough | identical | 4050 | 4050 | 4050 | none | 0 / no fmt step (formatter findings 0 / 0) | 441.9 / 35.5 | 1663.7 / 109.9 | 6899 / 2098 |
| hashicorp/vault | 36569 | v2 | 2642 | vxc-migrate | identical | 4050 | 4050 | 4050 | none | 0 / 0 | 441.9 / 9.8 | 1663.7 / 32.8 | 6899 / 2302 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 358.4 / 48.1 | 1293.6 / 157.0 | 2654 / 2241 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / 3 | 358.4 / 32.7 | 1293.6 / 106.2 | 2654 / 1642 |
| binwiederhier/ntfy | 35794 | none | 302 | vxc-readthrough | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 2 | 0 / no fmt step (formatter findings 0 / 0) | 91.1 / 5.8 | 248.6 / 19.6 | 883 / 544 |
| binwiederhier/ntfy | 35794 | none | 302 | vxc-migrate | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 2 | 0 / 0 | 91.1 / 2.0 | 248.6 / 5.4 | 883 / 363 |
| derailed/k9s | 35094 | v2 | 536 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 193.5 / 11.5 | 692.6 / 37.4 | 6708 / 1273 |
| derailed/k9s | 35094 | v2 | 536 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 193.5 / 10.1 | 692.6 / 34.4 | 6708 / 1232 |
| vxcontrol/pentagi | 35188 | v2 | 761 | vxc-readthrough | identical | 4 | 4 | 4 | none | 6 / no fmt step (formatter findings 0 / 0) | 182.1 / 12.5 | 563.3 / 39.7 | 1857 / 930 |
| vxcontrol/pentagi | 35188 | v2 | 761 | vxc-migrate | identical | 4 | 4 | 4 | none | 6 / 6 | 182.1 / 6.4 | 563.3 / 20.8 | 1857 / 1008 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-readthrough | identical | 1098 | 1098 | 1098 | none | 1 / no fmt step (formatter findings 0 / 0) | 58.2 / 11.9 | 192.1 / 40.4 | 1407 / 724 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-migrate | identical | 1098 | 1098 | 1098 | none | 1 / 1 | 58.2 / 8.2 | 192.1 / 28.1 | 1407 / 667 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-readthrough | identical | 3 | 3 | 3 | none | 0 / no fmt step (formatter findings 0 / 0) | 52.5 / 6.3 | 174.8 / 19.7 | 1717 / 784 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-migrate | identical | 3 | 3 | 3 | none | 0 / 0 | 52.5 / 6.0 | 174.8 / 18.6 | 1717 / 789 |
| k3s-io/k3s | 34540 | v2 | 344 | vxc-readthrough | identical | 178 | 178 | 178 | none | 5 / no fmt step (formatter findings 0 / 0) | 487.4 / 15.6 | 1755.7 / 50.5 | 4104 / 906 |
| k3s-io/k3s | 34540 | v2 | 344 | vxc-migrate | identical | 178 | 178 | 178 | none | 5 / 5 | 487.4 / 14.3 | 1755.7 / 46.3 | 4104 / 883 |
| ehang-io/nps | 34256 | none | 62 | vxc-readthrough | known (typecheck 2 / 1, no benchmark) | 1 | 2 | 1 | known 1 | 22 / no fmt step (formatter findings 0 / 0) | 37.0 / 6.5 | 117.4 / 18.0 | 630 / 389 |
| ehang-io/nps | 34256 | none | 62 | vxc-migrate | known (typecheck 2 / 1, no benchmark) | 1 | 2 | 1 | known 1 | 22 / 22 | 37.0 / 2.5 | 117.4 / 5.2 | 630 / 236 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-readthrough | identical | 274 | 274 | 274 | none | 0 / no fmt step (formatter findings 0 / 0) | 39.9 / 3.6 | 135.8 / 11.9 | 582 / 201 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-migrate | identical | 274 | 274 | 274 | none | 0 / 0 | 39.9 / 1.8 | 135.8 / 5.9 | 582 / 114 |
| zeromicro/go-zero | 33450 | none | 1026 | vxc-readthrough | identical | 808 | 808 | 808 | none | 7 / no fmt step (formatter findings 0 / 0) | 137.4 / 9.8 | 493.7 / 33.0 | 1688 / 542 |
| zeromicro/go-zero | 33450 | none | 1026 | vxc-migrate | identical | 808 | 808 | 808 | none | 7 / 7 | 137.4 / 2.1 | 493.7 / 6.6 | 1688 / 349 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-readthrough | identical (typecheck 2 / 2, no benchmark) | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 73.8 / 5.2 | 215.9 / 16.0 | 878 / 369 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-migrate | identical (typecheck 2 / 2, no benchmark) | 2 | 2 | 2 | none | 0 / 0 | 73.8 / 4.0 | 215.9 / 11.7 | 878 / 281 |
| projectdiscovery/nuclei | 33386 | none | 1122 | vxc-readthrough | identical | 0 | 0 | 0 | none | 31 / no fmt step (formatter findings 0 / 0) | 229.0 / 17.2 | 828.0 / 52.7 | 2696 / 1384 |
| projectdiscovery/nuclei | 33386 | none | 1122 | vxc-migrate | identical | 0 | 0 | 0 | none | 31 / 31 | 229.0 / 3.8 | 828.0 / 11.2 | 2696 / 733 |
| labstack/echo | 32849 | v2 | 115 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 27.3 / 2.2 | 65.7 / 6.7 | 459 / 303 |
| labstack/echo | 32849 | v2 | 115 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 27.3 / 2.1 | 65.7 / 6.4 | 459 / 229 |
| cockroachdb/cockroach | 32640 | none | 9439 | vxc-readthrough | known (typecheck 1 / 3, no benchmark) | 1 | 1 | 3 | known 2 | 9 / no fmt step (formatter findings 0 / 0) | 244.2 / 38.3 | 867.8 / 85.4 | 2853 / 1451 |
| cockroachdb/cockroach | 32640 | none | 9439 | vxc-migrate | known (typecheck 1 / 3, no benchmark) | 1 | 1 | 3 | known 2 | 9 / 9 | 244.2 / 38.6 | 867.8 / 85.5 | 2853 / 1421 |
| beego/beego | 32429 | none | 363 | vxc-readthrough | identical | 710 | 710 | 710 | none | 0 / no fmt step (formatter findings 0 / 0) | 60.4 / 3.6 | 170.9 / 11.7 | 812 / 402 |
| beego/beego | 32429 | none | 363 | vxc-migrate | identical | 710 | 710 | 710 | none | 0 / 0 | 60.4 / 1.0 | 170.9 / 3.0 | 812 / 244 |
| grafana/k6 | 32427 | none | 913 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 100.5 / 52.6 | 350.3 / 188.5 | 1418 / 1141 |
| grafana/k6 | 32427 | none | 913 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 100.5 / 49.8 | 350.3 / 180.8 | 1418 / 1406 |
| kubernetes/minikube | 32278 | v2 | 819 | vxc-readthrough | identical | 0 | 0 | 0 | none | 8 / no fmt step (formatter findings 0 / 0) | 156.2 / 10.4 | 563.2 / 34.5 | 4578 / 652 |
| kubernetes/minikube | 32278 | v2 | 819 | vxc-migrate | identical | 0 | 0 | 0 | none | 8 / 8 | 156.2 / 9.3 | 563.2 / 32.1 | 4578 / 824 |
| iawia002/lux | 31860 | v1 | 122 | vxc-readthrough | identical | 70 | 70 | 70 | none | 0 / no fmt step (formatter findings 0 / 0) | 45.9 / 5.8 | 131.9 / 14.6 | 985 / 448 |
| iawia002/lux | 31860 | v1 | 122 | vxc-migrate | identical | 70 | 70 | 70 | none | 0 / 0 | 45.9 / 4.5 | 131.9 / 15.6 | 985 / 748 |
| abiosoft/colima | 31866 | v2 | 115 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 22.1 / 2.3 | 56.5 / 6.0 | 433 / 221 |
| abiosoft/colima | 31866 | v2 | 115 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 22.1 / 0.4 | 56.5 / 1.0 | 433 / 141 |
| gitleaks/gitleaks | 31395 | v2 | 214 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 37.3 / 4.4 | 117.0 / 11.3 | 583 / 360 |
| gitleaks/gitleaks | 31395 | v2 | 214 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 37.3 / 3.6 | 117.0 / 10.7 | 583 / 347 |
| netbirdio/netbird | 31335 | v2 | 2989 | vxc-readthrough | identical (typecheck 2 / 2, no benchmark) | 2 | 2 | 2 | none | 20 / no fmt step (formatter findings 0 / 0) | 372.5 / 69.3 | 1338.5 / 243.4 | 2554 / 1303 |
| netbirdio/netbird | 31335 | v2 | 2989 | vxc-migrate | identical (typecheck 2 / 2, no benchmark) | 2 | 2 | 2 | none | 20 / 20 | 372.5 / 69.0 | 1338.5 / 243.5 | 2554 / 1272 |
| opentofu/opentofu | 31025 | v2 | 1946 | vxc-readthrough | identical | 0 | 0 | 0 | none | 4 / no fmt step (formatter findings 0 / 0) | 249.2 / 18.9 | 891.3 / 62.9 | 2293 / 827 |
| opentofu/opentofu | 31025 | v2 | 1946 | vxc-migrate | identical | 0 | 0 | 0 | none | 4 / 4 | 249.2 / 7.5 | 891.3 / 25.2 | 2293 / 904 |
| chubin/wttr.in | 30827 | v1 | 101 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 12 / no fmt step (formatter findings 0 / 0) | 63.7 / 4.9 | 137.6 / 14.5 | 694 / 338 |
| chubin/wttr.in | 30827 | v1 | 101 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 12 / 12 | 63.7 / 4.0 | 137.6 / 13.5 | 694 / 329 |
| spf13/viper | 30557 | v2 | 33 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 27.3 / 2.8 | 85.8 / 9.0 | 495 / 215 |
| spf13/viper | 30557 | v2 | 33 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 27.3 / 3.1 | 85.8 / 8.4 | 495 / 199 |
| helm/helm | 30505 | v2 | 559 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 135.1 / 10.6 | 474.1 / 35.7 | 3460 / 571 |
| helm/helm | 30505 | v2 | 559 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 135.1 / 9.5 | 474.1 / 33.0 | 3460 / 583 |
| XIU2/CloudflareSpeedTest | 30306 | none | 8 | vxc-readthrough | identical | 29 | 29 | 29 | none | 2 / no fmt step (formatter findings 0 / 0) | 16.1 / 1.3 | 34.0 / 3.5 | 358 / 197 |
| XIU2/CloudflareSpeedTest | 30306 | none | 8 | vxc-migrate | identical | 29 | 29 | 29 | none | 2 / 2 | 16.1 / 0.1 | 34.0 / 0.2 | 358 / 140 |
| sipeed/picoclaw | 30176 | v2 | 868 | vxc-readthrough | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 1 | 1 / no fmt step (formatter findings 0 / 0) | 119.2 / 24.4 | 393.1 / 87.5 | 4102 / 1357 |
| sipeed/picoclaw | 30176 | v2 | 868 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / 1 | 119.2 / 22.4 | 393.1 / 79.6 | 4102 / 1391 |
| hashicorp/consul | 30127 | v2 | 2481 | vxc-readthrough | identical | 34 | 34 | 34 | none | 1 / no fmt step (formatter findings 1 / 1) | 229.7 / 18.8 | 856.6 / 65.6 | 5525 / 1552 |
| hashicorp/consul | 30127 | v2 | 2481 | vxc-migrate | identical | 34 | 34 | 34 | none | 1 / 1 | 229.7 / 9.7 | 856.6 / 34.1 | 5525 / 1320 |
| micro-editor/micro | 29990 | none | 97 | vxc-readthrough | identical | 254 | 254 | 254 | none | 0 / no fmt step (formatter findings 0 / 0) | 20.0 / 2.1 | 60.3 / 7.2 | 531 / 384 |
| micro-editor/micro | 29990 | none | 97 | vxc-migrate | identical | 254 | 254 | 254 | none | 0 / 0 | 20.0 / 0.4 | 60.3 / 1.1 | 531 / 144 |
| goharbor/harbor | 29817 | v2 | 1617 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 145.2 / 41.6 | 495.3 / 151.6 | 2940 / 555 |
| goharbor/harbor | 29817 | v2 | 1617 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / 0 | 145.2 / 41.8 | 495.3 / 151.4 | 2940 / 588 |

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

- known: `plugin/ibm.d/pkg/odbcbridge/sqldriver.go:1:0` typecheck (vxc-readthrough only): ": # github.com/netdata/netdata/go/plugins/plugin/ibm.d/pkg/odbcbridge\nbrid...

## netdata/netdata, vxc-migrate

Commit `071786b5b91181bcd2ea2f0063fe2f7ff963af19`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `plugin/ibm.d/pkg/odbcbridge/sqldriver.go:1:0` typecheck (vxc-migrate only): ": # github.com/netdata/netdata/go/plugins/plugin/ibm.d/pkg/odbcbridge\nbridge.c...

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

Commit `88bda304d8b8e6275308945151466d0a139d7d3c`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `main.go:28:2` typecheck (golangci only): "could not import github.com/mhsanaei/3x-ui/v3/internal/web (internal/web/web.go:60:12: pattern all:dist: no matchi...
- known: `internal/web/web.go:60:12` typecheck (vxc-readthrough only): "pattern all:dist: no matching files found"

## MHSanaei/3x-ui, vxc-migrate

Commit `88bda304d8b8e6275308945151466d0a139d7d3c`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `main.go:28:2` typecheck (golangci only): "could not import github.com/mhsanaei/3x-ui/v3/internal/web (internal/web/web.go:60:12: pattern all:dist: no matchi...
- known: `internal/web/web.go:60:12` typecheck (vxc-migrate only): "pattern all:dist: no matching files found"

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

Error: vxc-migrate: typed: packages=3681 roots=791 checked=2615 cached=1066 prefiltered=0 facts=2890 skipped=0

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

- missing-finding: `pkg/util/tls/tls.go:1:0` typecheck (golangci only): ": mkdir $ACCEPT_CACHE/tmp/pingcap__tidb/go-build3152987184/b9605/: no space left...
- extra-finding: `pkg/mvservice/backpressure.go:1:0` typecheck (vxc-readthrough only): ": # github.com/pingcap/tidb/pkg/mvservice [github.com/pingcap/tidb/pkg/mvservice.test]...

## pingcap/tidb, vxc-migrate

Commit `727915525b98b6fabf74f4455f451cee299f4a75`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- missing-linter/typecheck: 1

Samples:

- missing-linter: `pkg/util/tls/tls.go:1:0` typecheck (golangci only): ": mkdir $ACCEPT_CACHE/tmp/pingcap__tidb/go-build3152987184/b9605/: no space left...
- extra-finding: `pkg/mvservice/backpressure.go:1:0` typecheck (vxc-migrate only): ": # github.com/pingcap/tidb/pkg/mvservice [github.com/pingcap/tidb/pkg/mvservice.test]\npk...

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## photoprism/photoprism, vxc-readthrough

Commit `024443c4c8722459d9df484d8cfb40386ecc063a`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 4

Samples:

- known: `internal/thumb/filter.go:4:2` typecheck (golangci only): "could not import github.com/davidbyttow/govips/v2/vips (-: # github.com/davidbyttow/govips/v2/vips...
- known: `internal/ai/tensorflow/image.go:9:5` typecheck (vxc-readthrough only): "could not import github.com/wamuir/graft/tensorflow (-: # github.com/wamuir/graft/te...
- known: `internal/ai/tensorflow/image.go:10:2` typecheck (vxc-readthrough only): "could not import github.com/wamuir/graft/tensorflow/op (~/go/pkg/mod/git...

## photoprism/photoprism, vxc-migrate

Commit `024443c4c8722459d9df484d8cfb40386ecc063a`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 4

Samples:

- known: `internal/thumb/filter.go:4:2` typecheck (golangci only): "could not import github.com/davidbyttow/govips/v2/vips (-: # github.com/davidbyttow/govips/v2/vips...
- known: `internal/ai/tensorflow/image.go:9:5` typecheck (vxc-migrate only): "could not import github.com/wamuir/graft/tensorflow (-: # github.com/wamuir/graft/tensor...
- known: `internal/ai/tensorflow/image.go:10:2` typecheck (vxc-migrate only): "could not import github.com/wamuir/graft/tensorflow/op (~/go/pkg/mod/github....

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

Commit `c3786353b79b0541ebd5c37b40b6fbd905053ef6`, verdict **identical**, 5185 findings matched exactly.

## Tencent/WeKnora, vxc-migrate

Commit `c3786353b79b0541ebd5c37b40b6fbd905053ef6`, verdict **identical**, 5185 findings matched exactly.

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

Commit `ab648d6f0c618c690a7a79948a7ebd686e1cdafc`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `gui/npc/npc.go:10:2` typecheck (golangci only): "could not import fyne.io/fyne/v2/app (~/go/pkg/mod/fyne.io/fyne/v2@v2.0.2/app/app_gl.go:7:2: cou...

## ehang-io/nps, vxc-migrate

Commit `ab648d6f0c618c690a7a79948a7ebd686e1cdafc`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `gui/npc/npc.go:10:2` typecheck (golangci only): "could not import fyne.io/fyne/v2/app (~/go/pkg/mod/fyne.io/fyne/v2@v2.0.2/app/app_gl.go:7:2: cou...

## halfrost/LeetCode-Go, vxc-readthrough

Commit `1dde49c8ab37a08f21a4fb249d7bd90af4a9c58e`, verdict **identical**, 274 findings matched exactly.

## halfrost/LeetCode-Go, vxc-migrate

Commit `1dde49c8ab37a08f21a4fb249d7bd90af4a9c58e`, verdict **identical**, 274 findings matched exactly.

## zeromicro/go-zero, vxc-readthrough

Commit `c669688265c5d714e8f5a68e4ea5e3b45316a4a3`, verdict **identical**, 808 findings matched exactly.

## zeromicro/go-zero, vxc-migrate

Commit `c669688265c5d714e8f5a68e4ea5e3b45316a4a3`, verdict **identical**, 808 findings matched exactly.

## podman-container-tools/podman, vxc-readthrough

Commit `fb80e70998d721ce6f52ed150e0afc2b3d042776`, verdict **identical**, 2 findings matched exactly.

## podman-container-tools/podman, vxc-migrate

Commit `fb80e70998d721ce6f52ed150e0afc2b3d042776`, verdict **identical**, 2 findings matched exactly.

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

- known: `pkg/crosscluster/logical/txnpb/ldr_txn_id.go:1:0` typecheck (vxc-readthrough only): ": # github.com/cockroachdb/cockroach/pkg/crosscluster/logical/txnpb\npk...
- known: `pkg/util/optional/duration.go:1:0` typecheck (vxc-readthrough only): ": # github.com/cockroachdb/cockroach/pkg/util/optional\npkg/util/optional/duration.go:...

## cockroachdb/cockroach, vxc-migrate

Commit `d30c905fff79ef825adc96bcc647f1872a90f2ff`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `pkg/crosscluster/logical/txnpb/ldr_txn_id.go:1:0` typecheck (vxc-migrate only): ": # github.com/cockroachdb/cockroach/pkg/crosscluster/logical/txnpb\npkg/cr...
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

Commit `bbf6893ca7afad27f1d00a0f5a45982a549c6ed6`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `pkg/channels/matrix/matrix.go:23:2` typecheck: golangci-lint "could not import maunium.net/go/mautrix/crypto/cryptohelper (~/go/pkg/mod/maunium.n...

## sipeed/picoclaw, vxc-migrate

Commit `bbf6893ca7afad27f1d00a0f5a45982a549c6ed6`, verdict **identical**, 1 findings matched exactly.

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

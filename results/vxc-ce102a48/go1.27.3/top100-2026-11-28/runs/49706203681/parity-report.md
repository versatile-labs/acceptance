# Acceptance run 2026-12-16-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept`. Go: go1.27.3.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown) | `4c3d751538401771362f3b9ae0be09346b550007bbf21ee473cfa9f1a6a585fb` |
| vxc | vxc (devel) (commit ce102a4803e21ce84e25982f17ecbdbabb78c7bd) | `3ef34e1563255cdb4a3d966cabeecd7617f9c545418d482de96d3c737c35a078` |
| vxlint | vxlint (devel) (commit ce102a4803e21ce84e25982f17ecbdbabb78c7bd) | `355e154d68119363df2703540d6e7c28bae9eef54240c63e88fc6a91c44d7517` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), swaggo (github.com/golangci/swaggoswag 77f2aca3143e), gci v0.14.0 w... | `6a6d915d622e3525c32e7ba2f007f7cd2285a05bf36d9f4b04b12f1490389e3b` |

Repositories: 100 run, 5 excluded. Verdicts: different 2, identical 181, known 17. Differences: known 83, missing-linter 1, extra-finding 2, missing-finding 1.

| vxc path | identical | known | different | failed |
| --- | ---: | ---: | ---: | ---: |
| vxc-readthrough | 90 | 9 | 1 | 0 |
| vxc-migrate | 91 | 8 | 1 | 0 |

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
| prometheus/prometheus | 67907 | v2 | 769 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 427.2 / 128.0 | 1523.2 / 443.8 | 6508 / 2763 |
| prometheus/prometheus | 67907 | v2 | 769 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 427.2 / 32.6 | 1523.2 / 107.7 | 6508 / 1986 |
| rclone/rclone | 61331 | v2 | 1226 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 142.6 / 115.4 | 508.7 / 413.9 | 4786 / 1491 |
| rclone/rclone | 61331 | v2 | 1226 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 142.6 / 35.5 | 508.7 / 127.5 | 4786 / 1035 |
| charmbracelet/bubbletea | 45904 | v2 | 126 | vxc-readthrough | identical | 0 | 0 | 0 | none | 2 / no fmt step (formatter findings 0 / 0) | 10.7 / 2.1 | 31.5 / 5.9 | 307 / 251 |
| charmbracelet/bubbletea | 45904 | v2 | 126 | vxc-migrate | identical | 0 | 0 | 0 | none | 2 / 2 | 10.7 / 1.4 | 31.5 / 4.1 | 307 / 145 |
| authelia/authelia | 29756 | v2 | 1083 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 156.1 / 121.5 | 501.0 / 309.8 | 5742 / 3755 |
| authelia/authelia | 29756 | v2 | 1083 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 156.1 / 22.0 | 501.0 / 80.0 | 5742 / 2407 |
| go-playground/validator | 20250 | v2 | 86 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 19.4 / 2.8 | 65.5 / 6.6 | 544 / 215 |
| go-playground/validator | 20250 | v2 | 86 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 19.4 / 0.9 | 65.5 / 2.9 | 544 / 192 |
| jesseduffield/lazydocker | 53473 | v1 | 87 | vxc-readthrough | identical | 36 | 36 | 36 | none | 0 / no fmt step (formatter findings 0 / 0) | 21.8 / 2.4 | 73.9 / 7.7 | 570 / 280 |
| jesseduffield/lazydocker | 53473 | v1 | 87 | vxc-migrate | identical | 36 | 36 | 36 | none | 0 / 0 | 21.8 / 0.7 | 73.9 / 2.4 | 570 / 192 |
| TheAlgorithms/Go | 18278 | v1 | 494 | vxc-readthrough | identical | 32 | 32 | 32 | none | 0 / no fmt step (formatter findings 0 / 0) | 14.0 / 1.0 | 44.8 / 3.1 | 304 / 149 |
| TheAlgorithms/Go | 18278 | v1 | 494 | vxc-migrate | identical | 32 | 32 | 32 | none | 0 / 0 | 14.0 / 0.4 | 44.8 / 1.2 | 304 / 154 |
| robertkrimen/otto | 8464 | v1 | 135 | vxc-readthrough | identical | 2265 | 2265 | 2265 | none | 1 / no fmt step (formatter findings 1 / 1) | 25.5 / 8.7 | 81.4 / 25.5 | 1651 / 612 |
| robertkrimen/otto | 8464 | v1 | 135 | vxc-migrate | identical | 2265 | 2265 | 2265 | none | 1 / 1 | 25.5 / 3.2 | 81.4 / 10.2 | 1651 / 353 |
| 99designs/aws-vault | 8994 | v1 | 55 | vxc-readthrough | identical | 198 | 198 | 198 | none | 0 / no fmt step (formatter findings 0 / 0) | 28.1 / 2.8 | 91.7 / 8.4 | 699 / 273 |
| 99designs/aws-vault | 8994 | v1 | 55 | vxc-migrate | identical | 198 | 198 | 198 | none | 0 / 0 | 28.1 / 2.0 | 91.7 / 6.1 | 699 / 202 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-readthrough | identical | 52 | 52 | 52 | none | 6 / no fmt step (formatter findings 4 / 4) | 21.6 / 2.3 | 69.8 / 7.3 | 476 / 285 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-migrate | identical | 52 | 52 | 52 | none | 6 / 6 | 21.6 / 2.2 | 69.8 / 6.6 | 476 / 225 |
| avelino/awesome-go | 196388 | none | 19 | vxc-readthrough | identical | 8 | 8 | 8 | none | 1 / no fmt step (formatter findings 0 / 0) | 12.5 / 15.6 | 41.2 / 48.3 | 382 / 529 |
| avelino/awesome-go | 196388 | none | 19 | vxc-migrate | identical | 8 | 8 | 8 | none | 1 / 1 | 12.5 / 0.4 | 41.2 / 1.0 | 382 / 195 |
| ollama/ollama | 188337 | v2 | 1179 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 106.8 / 61.4 | 377.5 / 152.7 | 2212 / 1025 |
| ollama/ollama | 188337 | v2 | 1179 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 106.8 / 40.7 | 377.5 / 71.5 | 2212 / 683 |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-readthrough | identical | 7025 | 7025 | 7025 | none | 4 / no fmt step (formatter findings 0 / 0) | 609.8 / 240.5 | 2246.6 / 860.1 | 12053 / 1521 |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-migrate | identical | 7025 | 7025 | 7025 | none | 4 / 4 | 609.8 / 190.3 | 2246.6 / 679.8 | 12053 / 2463 |
| JuliusBrussee/caveman | 123340 | none | 712 | vxc-readthrough | identical | 662 | 662 | 662 | none | 9 / no fmt step (formatter findings 0 / 0) | 53.6 / 68.7 | 193.6 / 211.0 | 2422 / 1968 |
| JuliusBrussee/caveman | 123340 | none | 712 | vxc-migrate | identical | 662 | 662 | 662 | none | 9 / 9 | 53.6 / 13.1 | 193.6 / 43.6 | 2422 / 943 |
| fatedier/frp | 110838 | v2 | 383 | vxc-readthrough | identical (typecheck 2 / 2, no benchmark) | 2 | 2 | 2 | none | 1 / no fmt step (formatter findings 0 / 0) | 35.4 / 10.5 | 124.6 / 35.6 | 723 / 603 |
| fatedier/frp | 110838 | v2 | 383 | vxc-migrate | identical (typecheck 2 / 2, no benchmark) | 2 | 2 | 2 | none | 1 / 1 | 35.4 / 9.9 | 124.6 / 34.7 | 723 / 663 |
| infiniflow/ragflow | 94840 | none | 3620 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 283.7 / 62.2 | 1035.0 / 219.9 | 4065 / 2026 |
| infiniflow/ragflow | 94840 | none | 3620 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / 0 | 283.7 / 43.5 | 1035.0 / 153.5 | 4065 / 1916 |
| syncthing/syncthing | 90932 | v2 | 548 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 64.1 / 5.0 | 162.6 / 17.4 | 628 / 457 |
| syncthing/syncthing | 90932 | v2 | 548 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / 1 | 64.1 / 5.0 | 162.6 / 15.6 | 628 / 468 |
| gohugoio/hugo | 90579 | none | 916 | vxc-readthrough | identical | 993 | 993 | 993 | none | 0 / no fmt step (formatter findings 0 / 0) | 1130.6 / 125.8 | 4253.5 / 467.9 | 6809 / 1570 |
| gohugoio/hugo | 90579 | none | 916 | vxc-migrate | identical | 993 | 993 | 993 | none | 0 / 0 | 1130.6 / 98.1 | 4253.5 / 366.0 | 6809 / 1537 |
| gin-gonic/gin | 89605 | v2 | 99 | vxc-readthrough | identical | 9 | 9 | 9 | none | 3 / no fmt step (formatter findings 1 / 1) | 43.7 / 4.0 | 145.5 / 13.4 | 1604 / 350 |
| gin-gonic/gin | 89605 | v2 | 99 | vxc-migrate | identical | 9 | 9 | 9 | none | 3 / 3 | 43.7 / 3.8 | 145.5 / 12.1 | 1604 / 341 |
| junegunn/fzf | 84522 | none | 91 | vxc-readthrough | identical | 132 | 132 | 132 | none | 0 / no fmt step (formatter findings 0 / 0) | 13.3 / 12.1 | 42.3 / 36.3 | 400 / 616 |
| junegunn/fzf | 84522 | none | 91 | vxc-migrate | identical | 132 | 132 | 132 | none | 0 / 0 | 13.3 / 2.2 | 42.3 / 5.7 | 400 / 462 |
| jesseduffield/lazygit | 84138 | v2 | 1366 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 47.6 / 25.8 | 168.1 / 79.6 | 3454 / 654 |
| jesseduffield/lazygit | 84138 | v2 | 1366 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 47.6 / 8.8 | 168.1 / 28.7 | 3454 / 574 |
| netdata/netdata | 81668 | none | 4644 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 204.3 / 5.5 | 710.6 / 15.7 | 2927 / 541 |
| netdata/netdata | 81668 | none | 4644 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / 0 | 204.3 / 5.4 | 710.6 / 15.4 | 2927 / 495 |
| caddyserver/caddy | 79637 | v2 | 429 | vxc-readthrough | identical | 0 | 0 | 0 | none | 22 / no fmt step (formatter findings 0 / 0) | 70.9 / 63.9 | 250.5 / 228.0 | 2352 / 933 |
| caddyserver/caddy | 79637 | v2 | 429 | vxc-migrate | identical | 0 | 0 | 0 | none | 22 / 22 | 70.9 / 15.8 | 250.5 / 48.6 | 2352 / 781 |
| nektos/act | 72815 | v2 | 151 | vxc-readthrough | identical | 3 | 3 | 3 | none | 0 / no fmt step (formatter findings 0 / 0) | 47.3 / 23.7 | 169.5 / 82.7 | 1372 / 774 |
| nektos/act | 72815 | v2 | 151 | vxc-migrate | identical | 3 | 3 | 3 | none | 0 / 0 | 47.3 / 4.5 | 169.5 / 14.4 | 1372 / 728 |
| moby/moby | 72316 | v2 | 2384 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 234.0 / 129.9 | 824.3 / 456.6 | 8412 / 1484 |
| moby/moby | 72316 | v2 | 2384 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 234.0 / 110.1 | 824.3 / 391.3 | 8412 / 1528 |
| traefik/traefik | 65764 | v2 | 809 | vxc-readthrough | identical | 4 | 4 | 4 | none | 0 / no fmt step (formatter findings 0 / 0) | 697.8 / 31.5 | 2355.5 / 102.4 | 9970 / 1281 |
| traefik/traefik | 65764 | v2 | 809 | vxc-migrate | identical | 4 | 4 | 4 | none | 0 / 0 | 697.8 / 24.2 | 2355.5 / 85.9 | 9970 / 1154 |
| usememos/memos | 64751 | v2 | 576 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 119.1 / 55.7 | 431.1 / 190.2 | 6464 / 1458 |
| usememos/memos | 64751 | v2 | 576 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 119.1 / 11.9 | 431.1 / 40.6 | 6464 / 1352 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-readthrough | identical | 18 | 18 | 18 | none | 0 / no fmt step (formatter findings 0 / 0) | 10.2 / 2.5 | 31.1 / 4.9 | 379 / 279 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-migrate | identical | 18 | 18 | 18 | none | 0 / 0 | 10.2 / 0.1 | 31.1 / 0.2 | 379 / 138 |
| router-for-me/CLIProxyAPI | 59628 | none | 2523 | vxc-readthrough | identical | 1563 | 1563 | 1563 | none | 2 / no fmt step (formatter findings 0 / 0) | 214.4 / 56.5 | 759.0 / 195.7 | 3093 / 2154 |
| router-for-me/CLIProxyAPI | 59628 | none | 2523 | vxc-migrate | identical | 1563 | 1563 | 1563 | none | 2 / 2 | 214.4 / 27.8 | 759.0 / 97.5 | 3093 / 1592 |
| go-gitea/gitea | 59321 | v2 | 3231 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 254.3 / 136.1 | 917.1 / 471.7 | 12493 / 2467 |
| go-gitea/gitea | 59321 | v2 | 3231 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 254.3 / 51.0 | 917.1 / 168.3 | 12493 / 1285 |
| multica-ai/multica | 58217 | none | 2986 | vxc-readthrough | identical | 3907 | 3907 | 3907 | none | 13 / no fmt step (formatter findings 0 / 0) | 171.5 / 117.5 | 596.5 / 375.1 | 3312 / 3335 |
| multica-ai/multica | 58217 | none | 2986 | vxc-migrate | identical | 3907 | 3907 | 3907 | none | 13 / 13 | 171.5 / 57.4 | 596.5 / 182.6 | 3312 / 3558 |
| alibaba/open-code-review | 56934 | none | 593 | vxc-readthrough | identical | 464 | 464 | 464 | none | 0 / no fmt step (formatter findings 0 / 0) | 85.4 / 57.2 | 298.6 / 192.5 | 1515 / 2349 |
| alibaba/open-code-review | 56934 | none | 593 | vxc-migrate | identical | 464 | 464 | 464 | none | 0 / 0 | 85.4 / 7.0 | 298.6 / 23.4 | 1515 / 1015 |
| wagoodman/dive | 54773 | v2 | 145 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 51.9 / 4.2 | 180.9 / 14.3 | 775 / 313 |
| wagoodman/dive | 54773 | v2 | 145 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 51.9 / 0.5 | 180.9 / 1.4 | 775 / 153 |
| etcd-io/etcd | 52661 | none | 1107 | vxc-readthrough | identical | 65 | 65 | 65 | none | 0 / no fmt step (formatter findings 0 / 0) | 49.1 / 5.7 | 169.8 / 16.7 | 672 / 306 |
| etcd-io/etcd | 52661 | none | 1107 | vxc-migrate | identical | 65 | 65 | 65 | none | 0 / 0 | 49.1 / 0.9 | 169.8 / 2.6 | 672 / 172 |
| QuantumNous/new-api | 52662 | none | 1152 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 101.8 / 44.9 | 375.0 / 150.6 | 2164 / 1989 |
| QuantumNous/new-api | 52662 | none | 1152 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / 1 | 101.8 / 38.7 | 375.0 / 132.7 | 2164 / 2015 |
| ethereum/go-ethereum | 51489 | v2 | 1472 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 185.4 / 101.7 | 677.0 / 312.9 | 2312 / 1141 |
| ethereum/go-ethereum | 51489 | v2 | 1472 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 185.4 / 72.6 | 677.0 / 182.9 | 2312 / 884 |
| MHSanaei/3x-ui | 50819 | v2 | 1145 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 112.8 / 30.3 | 396.2 / 103.6 | 2953 / 1912 |
| MHSanaei/3x-ui | 50819 | v2 | 1145 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / 0 | 112.8 / 24.5 | 396.2 / 83.9 | 2953 / 2048 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-readthrough | known | 0 | 0 | 0 | known 2 | 59 / no fmt step (formatter findings 0 / 0) | 286.0 / 37.9 | 1034.4 / 116.9 | 893 / 1818 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-migrate | known | 0 | 0 | 0 | known 2 | 59 / 59 | 286.0 / 33.2 | 1034.4 / 102.1 | 893 / 1619 |
| AlistGo/alist | 50495 | none | 804 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 24 / no fmt step (formatter findings 0 / 0) | 159.6 / 13.4 | 509.9 / 44.2 | 777 / 755 |
| AlistGo/alist | 50495 | none | 804 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 24 / 24 | 159.6 / 4.1 | 509.9 / 12.8 | 777 / 612 |
| hashicorp/terraform | 50369 | none | 2094 | vxc-readthrough | identical | 1927 | 1927 | 1927 | none | 0 / no fmt step (formatter findings 0 / 0) | 305.9 / 35.6 | 1081.5 / 110.5 | 3687 / 1396 |
| hashicorp/terraform | 50369 | none | 2094 | vxc-migrate | identical | 1927 | 1927 | 1927 | none | 0 / 0 | 305.9 / 9.3 | 1081.5 / 30.9 | 3687 / 1094 |
| gogs/gogs | 48011 | v2 | 499 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 66.8 / 46.8 | 239.5 / 156.2 | 1954 / 1695 |
| gogs/gogs | 48011 | v2 | 499 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 66.8 / 4.0 | 239.5 / 12.8 | 1954 / 757 |
| cli/cli | 47276 | v2 | 1130 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 58.5 / 33.2 | 215.2 / 115.3 | 842 / 807 |
| cli/cli | 47276 | v2 | 1130 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 58.5 / 4.1 | 215.2 / 13.3 | 842 / 571 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-readthrough | identical | 606 | 606 | 606 | none | 130 / no fmt step (formatter findings 0 / 0) | 30.9 / 4.8 | 106.7 / 13.1 | 627 / 340 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-migrate | identical | 606 | 606 | 606 | none | 130 / 130 | 30.9 / 2.3 | 106.7 / 6.1 | 627 / 280 |
| milvus-io/milvus | 46752 | v2 | 5681 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 65 / no fmt step (formatter findings 0 / 0) | 176.1 / 55.1 | 637.3 / 190.9 | 5999 / 1635 |
| milvus-io/milvus | 46752 | v2 | 5681 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 65 / 65 | 176.1 / 48.5 | 637.3 / 166.8 | 5999 / 1415 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-readthrough | identical | 12 | 12 | 12 | none | 0 / no fmt step (formatter findings 0 / 0) | 353.2 / 157.0 | 1030.5 / 513.6 | 7239 / 6614 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-migrate | identical | 12 | 12 | 12 | none | 0 / 0 | 353.2 / 82.3 | 1030.5 / 230.9 | 7239 / 5808 |
| juanfont/headscale | 46173 | v2 | 499 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 207.0 / 54.4 | 739.0 / 188.9 | 7013 / 2166 |
| juanfont/headscale | 46173 | v2 | 499 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 207.0 / 19.7 | 739.0 / 63.7 | 7013 / 1251 |
| spf13/cobra | 44859 | v2 | 36 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 11.5 / 1.5 | 35.0 / 4.3 | 306 / 205 |
| spf13/cobra | 44859 | v2 | 36 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 11.5 / 0.9 | 35.0 / 2.9 | 306 / 170 |
| danielmiessler/Fabric | 44790 | none | 269 | vxc-readthrough | identical | 316 | 316 | 316 | none | 0 / no fmt step (formatter findings 0 / 0) | 164.7 / 47.5 | 537.5 / 87.8 | 2569 / 824 |
| danielmiessler/Fabric | 44790 | none | 269 | vxc-migrate | identical | 316 | 316 | 316 | none | 0 / 0 | 164.7 / 30.9 | 537.5 / 34.6 | 2569 / 499 |
| XTLS/Xray-core | 43210 | none | 1080 | vxc-readthrough | identical | 1653 | 1653 | 1653 | none | 0 / no fmt step (formatter findings 0 / 0) | 57.4 / 42.3 | 205.0 / 147.3 | 1163 / 928 |
| XTLS/Xray-core | 43210 | none | 1080 | vxc-migrate | identical | 1653 | 1653 | 1653 | none | 0 / 0 | 57.4 / 11.2 | 205.0 / 38.5 | 1163 / 608 |
| schollz/croc | 41065 | none | 240 | vxc-readthrough | identical | 607 | 607 | 607 | none | 1 / no fmt step (formatter findings 0 / 0) | 121.2 / 16.6 | 441.6 / 52.6 | 1073 / 762 |
| schollz/croc | 41065 | none | 240 | vxc-migrate | identical | 607 | 607 | 607 | none | 1 / 1 | 121.2 / 1.3 | 441.6 / 3.9 | 1073 / 379 |
| yetone/magpie | 42585 | none | 7285 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 64.9 / 3.9 | 226.2 / 8.0 | 785 / 215 |
| yetone/magpie | 42585 | none | 7285 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / 2 | 64.9 / 3.9 | 226.2 / 7.8 | 785 / 193 |
| pingcap/tidb | 40782 | v2 | 4615 | vxc-readthrough | different (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | extra-finding 1, missing-finding 1 | 15 / no fmt step (formatter findings 0 / 0) | 2650.0 / 140.2 | 9909.3 / 462.6 | 4249 / 5166 |
| pingcap/tidb | 40782 | v2 | 4615 | vxc-migrate | different (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | missing-linter 1, extra-finding 1 | 15 / 15 | 2650.0 / 136.1 | 9909.3 / 446.4 | 4249 / 6493 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-readthrough | known (typecheck 4 / 3, no benchmark) | 1 | 4 | 3 | known 3 | 0 / no fmt step (formatter findings 0 / 0) | 79.3 / 14.7 | 246.6 / 50.6 | 2262 / 1437 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-migrate | known (typecheck 4 / 3, no benchmark) | 3 | 4 | 3 | known 1 | 0 / 0 | 79.3 / 14.3 | 246.6 / 50.7 | 2262 / 2085 |
| gofiber/fiber | 40344 | v2 | 425 | vxc-readthrough | identical | 8 | 8 | 8 | none | 0 / no fmt step (formatter findings 0 / 0) | 92.5 / 37.8 | 320.2 / 127.4 | 5097 / 1437 |
| gofiber/fiber | 40344 | v2 | 425 | vxc-migrate | identical | 8 | 8 | 8 | none | 0 / 0 | 92.5 / 19.1 | 320.2 / 63.9 | 5097 / 1229 |
| SagerNet/sing-box | 40390 | v2 | 1235 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 121.4 / 36.5 | 442.8 / 126.6 | 1775 / 1104 |
| SagerNet/sing-box | 40390 | v2 | 1235 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 121.4 / 7.9 | 442.8 / 24.0 | 1775 / 780 |
| evanw/esbuild | 40195 | none | 157 | vxc-readthrough | identical | 151 | 151 | 151 | none | 1 / no fmt step (formatter findings 0 / 0) | 29.1 / 3.3 | 96.8 / 10.8 | 639 / 375 |
| evanw/esbuild | 40195 | none | 157 | vxc-migrate | identical | 151 | 151 | 151 | none | 1 / 1 | 29.1 / 1.7 | 96.8 / 5.4 | 639 / 283 |
| go-gorm/gorm | 39999 | v2 | 162 | vxc-readthrough | identical | 510 | 510 | 510 | none | 10 / no fmt step (formatter findings 5 / 5) | 54.2 / 28.8 | 98.1 / 32.6 | 428 / 485 |
| go-gorm/gorm | 39999 | v2 | 162 | vxc-migrate | identical | 510 | 510 | 510 | none | 10 / 10 | 54.2 / 0.6 | 98.1 / 1.8 | 428 / 191 |
| aquasecurity/trivy | 39833 | v2 | 1657 | vxc-readthrough | identical | 0 | 0 | 0 | none | 5 / no fmt step (formatter findings 0 / 0) | 246.6 / 115.1 | 919.8 / 384.6 | 9974 / 1587 |
| aquasecurity/trivy | 39833 | v2 | 1657 | vxc-migrate | identical | 0 | 0 | 0 | none | 5 / 5 | 246.6 / 59.8 | 919.8 / 194.2 | 9974 / 1510 |
| The-Vibe-Company/quivr | 39669 | none | 957 | vxc-readthrough | identical | 536 | 536 | 536 | none | 4 / no fmt step (formatter findings 0 / 0) | 73.5 / 75.9 | 259.2 / 250.9 | 1416 / 1586 |
| The-Vibe-Company/quivr | 39669 | none | 957 | vxc-migrate | identical | 536 | 536 | 536 | none | 4 / 4 | 73.5 / 18.4 | 259.2 / 58.1 | 1416 / 848 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-readthrough | identical | 56 | 56 | 56 | none | 13 / no fmt step (formatter findings 10 / 10) | 563.1 / 133.7 | 2054.1 / 484.7 | 6327 / 2324 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-migrate | identical | 56 | 56 | 56 | none | 13 / 13 | 563.1 / 132.6 | 2054.1 / 480.1 | 6327 / 2297 |
| docker/compose | 38977 | v2 | 460 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 60.3 / 7.6 | 188.5 / 19.0 | 1482 / 369 |
| docker/compose | 38977 | v2 | 460 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 60.3 / 5.0 | 188.5 / 17.0 | 1482 / 595 |
| harness/harness | 38988 | v2 | 3531 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 155.4 / 78.0 | 559.5 / 273.7 | 2013 / 1368 |
| harness/harness | 38988 | v2 | 3531 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / 2 | 155.4 / 77.2 | 559.5 / 269.7 | 2013 / 1357 |
| istio/istio | 38539 | none | 2090 | vxc-readthrough | identical | 1254 | 1254 | 1254 | none | 0 / no fmt step (formatter findings 0 / 0) | 423.4 / 142.2 | 1561.6 / 518.4 | 7059 / 2270 |
| istio/istio | 38539 | none | 2090 | vxc-migrate | identical | 1254 | 1254 | 1254 | none | 0 / 0 | 423.4 / 43.9 | 1561.6 / 152.5 | 7059 / 1931 |
| glanceapp/glance | 38403 | none | 53 | vxc-readthrough | identical | 44 | 44 | 44 | none | 2 / no fmt step (formatter findings 0 / 0) | 30.3 / 26.2 | 94.3 / 86.0 | 667 / 682 |
| glanceapp/glance | 38403 | none | 53 | vxc-migrate | identical | 44 | 44 | 44 | none | 2 / 2 | 30.3 / 2.1 | 94.3 / 6.0 | 667 / 505 |
| Tencent/WeKnora | 38386 | v2 | 3919 | vxc-readthrough | known | 5155 | 5185 | 5185 | known 30 | 87 / no fmt step (formatter findings 68 / 68) | 397.2 / 73.3 | 1431.2 / 250.8 | 7422 / 2938 |
| Tencent/WeKnora | 38386 | v2 | 3919 | vxc-migrate | known | 5155 | 5185 | 5185 | known 30 | 87 / 87 | 397.2 / 68.7 | 1431.2 / 233.9 | 7422 / 3433 |
| IceWhaleTech/CasaOS | 37750 | none | 146 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 4 / no fmt step (formatter findings 0 / 0) | 27.4 / 0.3 | 98.2 / 0.7 | 526 / 149 |
| IceWhaleTech/CasaOS | 37750 | none | 146 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 4 / 4 | 27.4 / 0.2 | 98.2 / 0.5 | 526 / 154 |
| 1Panel-dev/1Panel | 37537 | none | 769 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 122.9 / 18.9 | 393.9 / 60.2 | 3469 / 1424 |
| 1Panel-dev/1Panel | 37537 | none | 769 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / 3 | 122.9 / 11.3 | 393.9 / 34.7 | 3469 / 1420 |
| restic/restic | 37515 | v2 | 560 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 61.0 / 5.6 | 226.7 / 18.2 | 1990 / 368 |
| restic/restic | 37515 | v2 | 560 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 61.0 / 4.6 | 226.7 / 15.7 | 1990 / 372 |
| wailsapp/wails | 37219 | v1 | 443 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 114 / no fmt step (formatter findings 0 / 0) | 41.2 / 3.5 | 132.3 / 6.6 | 411 / 292 |
| wailsapp/wails | 37219 | v1 | 443 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 114 / 114 | 41.2 / 2.9 | 132.3 / 5.6 | 411 / 237 |
| hashicorp/vault | 36569 | v2 | 2642 | vxc-readthrough | identical | 4050 | 4050 | 4050 | none | 0 / no fmt step (formatter findings 0 / 0) | 461.6 / 239.4 | 1677.7 / 818.8 | 8541 / 5925 |
| hashicorp/vault | 36569 | v2 | 2642 | vxc-migrate | identical | 4050 | 4050 | 4050 | none | 0 / 0 | 461.6 / 26.8 | 1677.7 / 83.4 | 8541 / 3029 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 335.9 / 46.1 | 1253.4 / 155.5 | 3375 / 2043 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / 3 | 335.9 / 32.2 | 1253.4 / 105.9 | 3375 / 1685 |
| binwiederhier/ntfy | 35794 | none | 302 | vxc-readthrough | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 2 | 0 / no fmt step (formatter findings 0 / 0) | 73.9 / 8.9 | 202.5 / 28.8 | 1086 / 890 |
| binwiederhier/ntfy | 35794 | none | 302 | vxc-migrate | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 2 | 0 / 0 | 73.9 / 5.0 | 202.5 / 16.4 | 1086 / 687 |
| derailed/k9s | 35094 | v2 | 536 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 187.1 / 92.1 | 679.9 / 315.9 | 6041 / 1725 |
| derailed/k9s | 35094 | v2 | 536 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 187.1 / 33.4 | 679.9 / 108.0 | 6041 / 1464 |
| vxcontrol/pentagi | 35188 | v2 | 761 | vxc-readthrough | identical | 4 | 4 | 4 | none | 6 / no fmt step (formatter findings 0 / 0) | 180.6 / 37.9 | 572.3 / 124.2 | 2186 / 1940 |
| vxcontrol/pentagi | 35188 | v2 | 761 | vxc-migrate | identical | 4 | 4 | 4 | none | 6 / 6 | 180.6 / 31.3 | 572.3 / 102.8 | 2186 / 2135 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-readthrough | identical | 1098 | 1098 | 1098 | none | 1 / no fmt step (formatter findings 0 / 0) | 87.3 / 41.8 | 304.4 / 150.9 | 1568 / 937 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-migrate | identical | 1098 | 1098 | 1098 | none | 1 / 1 | 87.3 / 8.6 | 304.4 / 30.4 | 1568 / 615 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 48.2 / 43.5 | 163.6 / 144.2 | 1695 / 2813 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 48.2 / 23.3 | 163.6 / 77.8 | 1695 / 2844 |
| k3s-io/k3s | 34540 | v2 | 344 | vxc-readthrough | identical | 178 | 178 | 178 | none | 5 / no fmt step (formatter findings 0 / 0) | 359.7 / 209.4 | 1318.5 / 695.4 | 4095 / 2507 |
| k3s-io/k3s | 34540 | v2 | 344 | vxc-migrate | identical | 178 | 178 | 178 | none | 5 / 5 | 359.7 / 12.4 | 1318.5 / 39.9 | 4095 / 1148 |
| ehang-io/nps | 34256 | none | 62 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 22 / no fmt step (formatter findings 0 / 0) | 18.8 / 3.3 | 67.3 / 10.0 | 579 / 474 |
| ehang-io/nps | 34256 | none | 62 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 22 / 22 | 18.8 / 1.3 | 67.3 / 3.0 | 579 / 244 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-readthrough | identical | 274 | 274 | 274 | none | 0 / no fmt step (formatter findings 0 / 0) | 45.3 / 3.9 | 153.2 / 13.1 | 597 / 276 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-migrate | identical | 274 | 274 | 274 | none | 0 / 0 | 45.3 / 1.9 | 153.2 / 5.8 | 597 / 111 |
| zeromicro/go-zero | 33450 | none | 1026 | vxc-readthrough | identical | 808 | 808 | 808 | none | 7 / no fmt step (formatter findings 0 / 0) | 150.3 / 35.4 | 539.2 / 124.7 | 2155 / 1880 |
| zeromicro/go-zero | 33450 | none | 1026 | vxc-migrate | identical | 808 | 808 | 808 | none | 7 / 7 | 150.3 / 5.1 | 539.2 / 17.7 | 2155 / 927 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 71.4 / 5.1 | 208.8 / 15.5 | 1999 / 324 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / 0 | 71.4 / 3.7 | 208.8 / 11.0 | 1999 / 287 |
| projectdiscovery/nuclei | 33386 | none | 1122 | vxc-readthrough | identical | 0 | 0 | 0 | none | 31 / no fmt step (formatter findings 0 / 0) | 221.1 / 296.4 | 815.6 / 899.2 | 3539 / 1925 |
| projectdiscovery/nuclei | 33386 | none | 1122 | vxc-migrate | identical | 0 | 0 | 0 | none | 31 / 31 | 221.1 / 49.2 | 815.6 / 162.6 | 3539 / 1327 |
| labstack/echo | 32849 | v2 | 115 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 17.4 / 16.0 | 58.3 / 50.4 | 479 / 643 |
| labstack/echo | 32849 | v2 | 115 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 17.4 / 3.6 | 58.3 / 10.6 | 479 / 469 |
| cockroachdb/cockroach | 32640 | none | 9439 | vxc-readthrough | known (typecheck 1 / 3, no benchmark) | 1 | 1 | 3 | known 2 | 9 / no fmt step (formatter findings 0 / 0) | 210.3 / 30.0 | 777.8 / 72.1 | 2738 / 1459 |
| cockroachdb/cockroach | 32640 | none | 9439 | vxc-migrate | known (typecheck 1 / 3, no benchmark) | 1 | 1 | 3 | known 2 | 9 / 9 | 210.3 / 30.1 | 777.8 / 72.0 | 2738 / 1460 |
| beego/beego | 32429 | none | 363 | vxc-readthrough | identical | 710 | 710 | 710 | none | 0 / no fmt step (formatter findings 0 / 0) | 74.0 / 34.7 | 216.7 / 50.8 | 886 / 500 |
| beego/beego | 32429 | none | 363 | vxc-migrate | identical | 710 | 710 | 710 | none | 0 / 0 | 74.0 / 1.0 | 216.7 / 3.3 | 886 / 236 |
| grafana/k6 | 32427 | none | 913 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 101.3 / 51.5 | 359.7 / 184.9 | 1536 / 1129 |
| grafana/k6 | 32427 | none | 913 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 101.3 / 38.2 | 359.7 / 140.3 | 1536 / 1291 |
| kubernetes/minikube | 32278 | v2 | 819 | vxc-readthrough | identical | 0 | 0 | 0 | none | 8 / no fmt step (formatter findings 0 / 0) | 131.1 / 10.9 | 477.4 / 35.8 | 4709 / 906 |
| kubernetes/minikube | 32278 | v2 | 819 | vxc-migrate | identical | 0 | 0 | 0 | none | 8 / 8 | 131.1 / 9.8 | 477.4 / 33.1 | 4709 / 780 |
| iawia002/lux | 31860 | v1 | 122 | vxc-readthrough | identical | 70 | 70 | 70 | none | 0 / no fmt step (formatter findings 0 / 0) | 31.0 / 27.8 | 99.0 / 87.1 | 847 / 862 |
| iawia002/lux | 31860 | v1 | 122 | vxc-migrate | identical | 70 | 70 | 70 | none | 0 / 0 | 31.0 / 5.0 | 99.0 / 16.5 | 847 / 772 |
| abiosoft/colima | 31866 | v2 | 115 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 22.9 / 4.1 | 75.2 / 10.4 | 424 / 353 |
| abiosoft/colima | 31866 | v2 | 115 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 22.9 / 1.5 | 75.2 / 4.1 | 424 / 248 |
| gitleaks/gitleaks | 31395 | v2 | 214 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 25.6 / 15.8 | 83.7 / 52.4 | 662 / 691 |
| gitleaks/gitleaks | 31395 | v2 | 214 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 25.6 / 2.5 | 83.7 / 7.7 | 662 / 403 |
| netbirdio/netbird | 31335 | v2 | 2989 | vxc-readthrough | identical (typecheck 2 / 2, no benchmark) | 2 | 2 | 2 | none | 20 / no fmt step (formatter findings 0 / 0) | 259.8 / 46.3 | 951.9 / 165.4 | 2956 / 1216 |
| netbirdio/netbird | 31335 | v2 | 2989 | vxc-migrate | identical (typecheck 2 / 2, no benchmark) | 2 | 2 | 2 | none | 20 / 20 | 259.8 / 48.4 | 951.9 / 173.5 | 2956 / 1233 |
| opentofu/opentofu | 31025 | v2 | 1946 | vxc-readthrough | identical | 0 | 0 | 0 | none | 4 / no fmt step (formatter findings 0 / 0) | 258.8 / 29.4 | 922.8 / 95.8 | 3407 / 903 |
| opentofu/opentofu | 31025 | v2 | 1946 | vxc-migrate | identical | 0 | 0 | 0 | none | 4 / 4 | 258.8 / 7.7 | 922.8 / 25.9 | 3407 / 880 |
| chubin/wttr.in | 30827 | v1 | 101 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 12 / no fmt step (formatter findings 0 / 0) | 55.9 / 5.5 | 128.0 / 16.7 | 711 / 390 |
| chubin/wttr.in | 30827 | v1 | 101 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 12 / 12 | 55.9 / 4.6 | 128.0 / 15.8 | 711 / 363 |
| spf13/viper | 30557 | v2 | 33 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 22.5 / 3.5 | 75.4 / 10.0 | 542 / 304 |
| spf13/viper | 30557 | v2 | 33 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 22.5 / 2.5 | 75.4 / 7.7 | 542 / 217 |
| helm/helm | 30505 | v2 | 559 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 130.1 / 10.6 | 485.3 / 36.7 | 9061 / 540 |
| helm/helm | 30505 | v2 | 559 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 130.1 / 9.3 | 485.3 / 33.6 | 9061 / 545 |
| XIU2/CloudflareSpeedTest | 30306 | none | 8 | vxc-readthrough | identical | 29 | 29 | 29 | none | 2 / no fmt step (formatter findings 0 / 0) | 14.1 / 2.7 | 42.3 / 7.3 | 385 / 270 |
| XIU2/CloudflareSpeedTest | 30306 | none | 8 | vxc-migrate | identical | 29 | 29 | 29 | none | 2 / 2 | 14.1 / 0.2 | 42.3 / 0.3 | 385 / 138 |
| sipeed/picoclaw | 30176 | v2 | 868 | vxc-readthrough | known (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | known 1 | 1 / no fmt step (formatter findings 0 / 0) | 125.7 / 25.7 | 417.1 / 91.2 | 4302 / 1407 |
| sipeed/picoclaw | 30176 | v2 | 868 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 1 / 1 | 125.7 / 22.8 | 417.1 / 81.4 | 4302 / 1303 |
| hashicorp/consul | 30127 | v2 | 2481 | vxc-readthrough | identical | 33 | 33 | 33 | none | 1 / no fmt step (formatter findings 1 / 1) | 353.5 / 87.0 | 1273.3 / 316.5 | 6375 / 1820 |
| hashicorp/consul | 30127 | v2 | 2481 | vxc-migrate | identical | 33 | 33 | 33 | none | 1 / 1 | 353.5 / 21.4 | 1273.3 / 74.6 | 6375 / 1617 |
| micro-editor/micro | 29990 | none | 97 | vxc-readthrough | identical | 254 | 254 | 254 | none | 0 / no fmt step (formatter findings 0 / 0) | 20.8 / 21.1 | 68.3 / 63.6 | 560 / 645 |
| micro-editor/micro | 29990 | none | 97 | vxc-migrate | identical | 254 | 254 | 254 | none | 0 / 0 | 20.8 / 0.8 | 68.3 / 2.0 | 560 / 174 |
| goharbor/harbor | 29817 | v2 | 1617 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 149.2 / 43.1 | 503.6 / 156.2 | 2797 / 539 |
| goharbor/harbor | 29817 | v2 | 1617 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / 0 | 149.2 / 42.7 | 503.6 / 154.6 | 2797 / 559 |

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

Commit `c1c01b7cfc2a10d9720e3cd9b5fc244519702f5e`, verdict **identical**, 0 findings matched exactly.

## authelia/authelia, vxc-migrate

Commit `c1c01b7cfc2a10d9720e3cd9b5fc244519702f5e`, verdict **identical**, 0 findings matched exactly.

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

Commit `c96866b0bbd17b9b3d06a06984c546bf6715b4b7`, verdict **identical**, 2265 findings matched exactly.

## robertkrimen/otto, vxc-migrate

Commit `c96866b0bbd17b9b3d06a06984c546bf6715b4b7`, verdict **identical**, 2265 findings matched exactly.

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

Commit `a2c975efb5e55102068065d61cfc17ffe34e939d`, verdict **identical**, 2 findings matched exactly.

## fatedier/frp, vxc-migrate

Commit `a2c975efb5e55102068065d61cfc17ffe34e939d`, verdict **identical**, 2 findings matched exactly.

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

Commit `0f09c3a9b4626d9fe9979cf4d0521d6ae32ab646`, verdict **identical**, 9 findings matched exactly.

## gin-gonic/gin, vxc-migrate

Commit `0f09c3a9b4626d9fe9979cf4d0521d6ae32ab646`, verdict **identical**, 9 findings matched exactly.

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

Commit `679806f92d49e5b494200f2e90a93f228203a418`, verdict **identical**, 0 findings matched exactly.

## caddyserver/caddy, vxc-migrate

Commit `679806f92d49e5b494200f2e90a93f228203a418`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## nektos/act, vxc-readthrough

Commit `9ae6f10002ba61c3af7112d2a2df1458e22d872a`, verdict **identical**, 3 findings matched exactly.

## nektos/act, vxc-migrate

Commit `9ae6f10002ba61c3af7112d2a2df1458e22d872a`, verdict **identical**, 3 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## moby/moby, vxc-readthrough

Commit `645f1c4c50c2d98934d5b099d65811f0f0e71129`, verdict **identical**, 0 findings matched exactly.

## moby/moby, vxc-migrate

Commit `645f1c4c50c2d98934d5b099d65811f0f0e71129`, verdict **identical**, 0 findings matched exactly.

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

Error: vxc-migrate: typed: packages=3680 roots=791 checked=2615 cached=1065 prefiltered=0 facts=2889 skipped=0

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

Commit `00822e6361eb65d14ed0d24521693bb46dcfe985`, verdict **identical**, 0 findings matched exactly.

## juanfont/headscale, vxc-migrate

Commit `00822e6361eb65d14ed0d24521693bb46dcfe985`, verdict **identical**, 0 findings matched exactly.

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

- missing-finding: `pkg/util/tls/tls.go:1:0` typecheck (golangci only): ": mkdir $ACCEPT_CACHE/tmp/pingcap__tidb/go-build1650089286/b9604/: no space left...
- extra-finding: `pkg/mvservice/backpressure.go:1:0` typecheck (vxc-readthrough only): ": # github.com/pingcap/tidb/pkg/mvservice [github.com/pingcap/tidb/pkg/mvservice.test]...

## pingcap/tidb, vxc-migrate

Commit `727915525b98b6fabf74f4455f451cee299f4a75`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- missing-linter/typecheck: 1

Samples:

- missing-linter: `pkg/util/tls/tls.go:1:0` typecheck (golangci only): ": mkdir $ACCEPT_CACHE/tmp/pingcap__tidb/go-build1650089286/b9604/: no space left...
- extra-finding: `pkg/mvservice/backpressure.go:1:0` typecheck (vxc-migrate only): ": # github.com/pingcap/tidb/pkg/mvservice [github.com/pingcap/tidb/pkg/mvservice.test]\npk...

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## photoprism/photoprism, vxc-readthrough

Commit `024443c4c8722459d9df484d8cfb40386ecc063a`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 3

Samples:

- known: `internal/ai/tensorflow/image.go:9:5` typecheck: golangci-lint "could not import github.com/wamuir/graft/tensorflow (-: # github.com/wamuir/graft/tensorflow\...
- known: `internal/ai/tensorflow/image.go:10:2` typecheck: golangci-lint "could not import github.com/wamuir/graft/tensorflow/op (~/go/pkg/mod/github.com/w...
- known: `internal/thumb/filter.go:4:2` typecheck (golangci only): "could not import github.com/davidbyttow/govips/v2/vips (-: # github.com/davidbyttow/govips/v2/vips...

## photoprism/photoprism, vxc-migrate

Commit `024443c4c8722459d9df484d8cfb40386ecc063a`, verdict **known**, 3 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `internal/thumb/filter.go:4:2` typecheck (golangci only): "could not import github.com/davidbyttow/govips/v2/vips (-: # github.com/davidbyttow/govips/v2/vips...

## gofiber/fiber, vxc-readthrough

Commit `0d4d872a29e844159a59b0b9f4cd7afab6ec624a`, verdict **identical**, 8 findings matched exactly.

## gofiber/fiber, vxc-migrate

Commit `0d4d872a29e844159a59b0b9f4cd7afab6ec624a`, verdict **identical**, 8 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: gofumpt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- vxlint migrate: run.modules-download-mode partial: vxc.yml has no modules setting: vxlint applies it when it reads this golangci-lint config, else export GOF...

## SagerNet/sing-box, vxc-readthrough

Commit `64417bc8e802367a2fb25edaddf6dee06bbed29c`, verdict **identical**, 0 findings matched exactly.

## SagerNet/sing-box, vxc-migrate

Commit `64417bc8e802367a2fb25edaddf6dee06bbed29c`, verdict **identical**, 0 findings matched exactly.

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

Commit `e7c7720564f96b2c53b9837c95f6431f3a5690a1`, verdict **identical**, 0 findings matched exactly.

## aquasecurity/trivy, vxc-migrate

Commit `e7c7720564f96b2c53b9837c95f6431f3a5690a1`, verdict **identical**, 0 findings matched exactly.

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

Commit `60046ef6022f64924562cb01806aaee0353ea5a1`, verdict **identical**, 0 findings matched exactly.

## docker/compose, vxc-migrate

Commit `60046ef6022f64924562cb01806aaee0353ea5a1`, verdict **identical**, 0 findings matched exactly.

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

Commit `c3786353b79b0541ebd5c37b40b6fbd905053ef6`, verdict **known**, 5155 findings matched exactly.

Largest differences (class/linter: count):

- known/revive: 30

Samples:

- known: `internal/application/service/agent_service.go:37:7` revive: golangci-lint "var-naming: don't use ALL_CAPS in Go names; use CamelCase" at 37:7, vxlint "expor...
- known: `internal/types/chat_manage.go:397:2` revive: golangci-lint "var-naming: don't use ALL_CAPS in Go names; use CamelCase" at 397:2, vxlint "exported: exported ...
- known: `internal/im/dingtalk/adapter.go:85:41` revive: golangci-lint "unused-parameter: parameter 'c' seems to be unused, consider removing or renaming it as _" at ...

## Tencent/WeKnora, vxc-migrate

Commit `c3786353b79b0541ebd5c37b40b6fbd905053ef6`, verdict **known**, 5155 findings matched exactly.

Largest differences (class/linter: count):

- known/revive: 30

Samples:

- known: `internal/application/service/agent_service.go:37:7` revive: golangci-lint "var-naming: don't use ALL_CAPS in Go names; use CamelCase" at 37:7, vxlint "expor...
- known: `internal/types/chat_manage.go:397:2` revive: golangci-lint "var-naming: don't use ALL_CAPS in Go names; use CamelCase" at 397:2, vxlint "exported: exported ...
- known: `internal/im/dingtalk/adapter.go:85:41` revive: golangci-lint "unused-parameter: parameter 'c' seems to be unused, consider removing or renaming it as _" at ...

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
- known: `pkg/crosscluster/logical/txnpb/ldr_txn_id.go:1:0` typecheck (vxc-readthrough only): ": # github.com/cockroachdb/cockroach/pkg/crosscluster/logical/txnpb\npk...

## cockroachdb/cockroach, vxc-migrate

Commit `d30c905fff79ef825adc96bcc647f1872a90f2ff`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `pkg/cloud/cloudpb/external_storage.go:1:0` typecheck (vxc-migrate only): ": # github.com/cockroachdb/cockroach/pkg/cloud/cloudpb\npkg/cloud/cloudpb/external...
- known: `pkg/crosscluster/logical/txnpb/ldr_txn_id.go:1:0` typecheck (vxc-migrate only): ": # github.com/cockroachdb/cockroach/pkg/crosscluster/logical/txnpb\npkg/cr...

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

Commit `98fd79d3186d9f524bf5a413cab8703ba96cb8ba`, verdict **identical**, 33 findings matched exactly.

## hashicorp/consul, vxc-migrate

Commit `98fd79d3186d9f524bf5a413cab8703ba96cb8ba`, verdict **identical**, 33 findings matched exactly.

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

Accounted for 100 of 100 planned repositories. Would reuse 6 of 100 golangci-lint sides in shadow checks. 0 would give a different result. Reused 65, verified 0, audited 6, verification errors 0.

For these repositories golangci-lint timings and memory come from the original run.

- kubernetes/kubernetes reused from run 49683707931
- moby/moby reused from run 49683707931
- router-for-me/CLIProxyAPI reused from run 49683707931
- go-gitea/gitea reused from run 49683707931
- multica-ai/multica reused from run 49683707931
- Wei-Shaw/sub2api reused from run 49683707931
- hashicorp/vault reused from run 49683707931
- k3s-io/k3s reused from run 49683707931
- prometheus/prometheus reused from run 49683707931
- rclone/rclone reused from run 49683707931
- charmbracelet/bubbletea reused from run 49683707931
- authelia/authelia reused from run 49683707931
- go-playground/validator reused from run 49683707931
- jesseduffield/lazydocker reused from run 49683707931
- TheAlgorithms/Go reused from run 49683707931
- robertkrimen/otto reused from run 49683707931
- 99designs/aws-vault reused from run 49683707931
- avelino/awesome-go reused from run 49683707931
- ollama/ollama reused from run 49683707931
- JuliusBrussee/caveman reused from run 49683707931
- gohugoio/hugo reused from run 49683707931
- junegunn/fzf reused from run 49683707931
- jesseduffield/lazygit reused from run 49683707931
- caddyserver/caddy reused from run 49683707931
- nektos/act reused from run 49683707931
- traefik/traefik reused from run 49683707931
- usememos/memos reused from run 49683707931
- FiloSottile/mkcert reused from run 49683707931
- alibaba/open-code-review reused from run 49683707931
- wagoodman/dive reused from run 49683707931
- etcd-io/etcd reused from run 49683707931
- ethereum/go-ethereum reused from run 49683707931
- hashicorp/terraform reused from run 49683707931
- gogs/gogs reused from run 49683707931
- cli/cli reused from run 49683707931
- juanfont/headscale reused from run 49683707931
- spf13/cobra reused from run 49683707931
- danielmiessler/Fabric reused from run 49683707931
- XTLS/Xray-core reused from run 49683707931
- schollz/croc reused from run 49683707931
- gofiber/fiber reused from run 49683707931
- SagerNet/sing-box reused from run 49683707931
- go-gorm/gorm reused from run 49683707931
- aquasecurity/trivy reused from run 49683707931
- The-Vibe-Company/quivr reused from run 49683707931
- docker/compose reused from run 49683707931
- istio/istio reused from run 49683707931
- glanceapp/glance reused from run 49683707931
- restic/restic reused from run 49683707931
- derailed/k9s reused from run 49683707931
- v2fly/v2ray-core reused from run 49683707931
- github/github-mcp-server reused from run 49683707931
- halfrost/LeetCode-Go reused from run 49683707931
- zeromicro/go-zero reused from run 49683707931
- projectdiscovery/nuclei reused from run 49683707931
- labstack/echo reused from run 49683707931
- beego/beego reused from run 49683707931
- grafana/k6 reused from run 49683707931
- iawia002/lux reused from run 49683707931
- gitleaks/gitleaks reused from run 49683707931
- opentofu/opentofu reused from run 49683707931
- spf13/viper reused from run 49683707931
- XIU2/CloudflareSpeedTest reused from run 49683707931
- hashicorp/consul reused from run 49683707931
- micro-editor/micro reused from run 49683707931

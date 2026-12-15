# Acceptance run 2026-12-01-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept`. Go: go1.27.3.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown) | `4c3d751538401771362f3b9ae0be09346b550007bbf21ee473cfa9f1a6a585fb` |
| vxc | vxc (devel) (commit fdaafd389a5a1a8b34340c5caef6231f2ad91132) | `2114ac2160d14042af25018b7579500a3aa27468f0c40aafa7c0f4f28b48071e` |
| vxlint | vxlint (devel) (commit fdaafd389a5a1a8b34340c5caef6231f2ad91132) | `92e0d9b007ff439dd56bb894d9a9b43a2756d0d1c17adf1d883b835ab1f3a87e` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), gci v0.14.0 with the toolchain's standard packages, golines (github... | `7fca909b8679422bb169fc6283a692a42f7fd97a952020af807df843ffdf2a02` |

Repositories: 100 run, 5 excluded. Verdicts: different 6, identical 165, known 29. Differences: known 4000, message 1, extra-finding 60, missing-finding 56.

| vxc path | identical | known | different | failed |
| --- | ---: | ---: | ---: | ---: |
| vxc-readthrough | 82 | 15 | 3 | 0 |
| vxc-migrate | 83 | 14 | 3 | 0 |

Failed: a side of the comparison failed (a step did not run, exited with an error, or left no output), so it is never identical; it is counted apart from different. Known: every difference is a known one or an accepted cause (accept/causes.jsonl), including the same failure on both sides.

## Causes across repositories

Every difference that is not known, grouped by the first line of `accept/causes.jsonl` that matches it, or by class, linter and check when none does (`auto/...`), ranked by the repositories it hits. 4 causes; the first 4:

| # | Cause | Issue | Repos | readthrough / migrate | Differences | Example |
| ---: | --- | --- | ---: | --- | ---: | --- |
| 1 | `typecheck-unloadable`: a package does not load at the pinned commit (embed pattern of a build output, cgo header, generated package missing): golangci-lint reports a typecheck find... | [#1083](https://github.com/versatile-sh/vxc/issues/1083) | 2 | 2 / 2 | 5 | ehang-io/nps (vxc-readthrough): `cmd/npc/npc.go:1:0` typecheck (vxc-readthrough only): ": # ehang.io/nps/cmd/npc\ncmd/npc/sdk.go:46:6: main redeclared in thi... |
| 2 | `auto/missing-finding/revive/unused-parameter`: missing-finding/revive/unused-parameter (no cause line matched) |  | 1 | 1 / 1 | 56 | Tencent/WeKnora (vxc-readthrough): `internal/im/dingtalk/adapter.go:85:41` revive (golangci only): "unused-parameter: parameter 'c' seems to be unused, consi... |
| 3 | `auto/extra-finding/revive/exported`: extra-finding/revive/exported (no cause line matched) |  | 1 | 1 / 1 | 54 | Tencent/WeKnora (vxc-readthrough): `internal/im/dingtalk/adapter.go:85:1` revive (vxc-readthrough only): "exported: exported method Adapter.HandleURLVerifica... |
| 4 | `auto/extra-finding/revive/receiver-naming`: extra-finding/revive/receiver-naming (no cause line matched) |  | 1 | 1 / 1 | 2 | Tencent/WeKnora (vxc-readthrough): `internal/types/mcp.go:238:1` revive (vxc-readthrough only): "receiver-naming: receiver name m should be consistent with p... |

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
| prometheus/prometheus | 67907 | v2 | 769 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 414.0 / 32.1 | 1478.5 / 111.1 | 6711 / 2539 |
| prometheus/prometheus | 67907 | v2 | 769 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 414.0 / 11.9 | 1478.5 / 37.9 | 6711 / 2283 |
| rclone/rclone | 61331 | v2 | 1226 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 119.8 / 18.3 | 440.6 / 59.3 | 5519 / 4017 |
| rclone/rclone | 61331 | v2 | 1226 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 119.8 / 14.0 | 440.6 / 43.9 | 5519 / 3623 |
| charmbracelet/bubbletea | 45904 | v2 | 126 | vxc-readthrough | identical | 0 | 0 | 0 | none | 2 / no fmt step (formatter findings 0 / 0) | 15.1 / 2.8 | 45.2 / 8.5 | 339 / 607 |
| charmbracelet/bubbletea | 45904 | v2 | 126 | vxc-migrate | identical | 0 | 0 | 0 | none | 2 / 2 | 15.1 / 1.6 | 45.2 / 4.4 | 339 / 396 |
| authelia/authelia | 29756 | v2 | 1083 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 206.1 / 121.7 | 649.0 / 384.7 | 6049 / 2731 |
| authelia/authelia | 29756 | v2 | 1083 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 206.1 / 23.0 | 649.0 / 51.1 | 6049 / 2808 |
| go-playground/validator | 20250 | v2 | 86 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 13.7 / 1.7 | 46.9 / 5.2 | 558 / 510 |
| go-playground/validator | 20250 | v2 | 86 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 13.7 / 0.8 | 46.9 / 2.4 | 558 / 424 |
| jesseduffield/lazydocker | 53473 | v1 | 87 | vxc-readthrough | known | 6 | 36 | 6 | known 30 | 0 / no fmt step (formatter findings 0 / 0) | 30.4 / 4.7 | 100.9 / 13.8 | 603 / 587 |
| jesseduffield/lazydocker | 53473 | v1 | 87 | vxc-migrate | known | 6 | 36 | 6 | known 30 | 0 / 0 | 30.4 / 1.1 | 100.9 / 3.5 | 603 / 471 |
| TheAlgorithms/Go | 18278 | v1 | 494 | vxc-readthrough | known | 0 | 32 | 0 | known 33 | 0 / no fmt step (formatter findings 0 / 0) | 15.5 / 1.6 | 50.8 / 4.3 | 286 / 360 |
| TheAlgorithms/Go | 18278 | v1 | 494 | vxc-migrate | known | 0 | 32 | 0 | known 33 | 0 / 0 | 15.5 / 0.7 | 50.8 / 2.0 | 286 / 188 |
| robertkrimen/otto | 8464 | v1 | 135 | vxc-readthrough | known | 415 | 2265 | 416 | known 1851 | 1 / no fmt step (formatter findings 1 / 1) | 37.1 / 5.5 | 119.4 / 18.0 | 919 / 624 |
| robertkrimen/otto | 8464 | v1 | 135 | vxc-migrate | known | 415 | 2265 | 416 | known 1851 | 1 / 1 | 37.1 / 3.9 | 119.4 / 10.4 | 919 / 516 |
| 99designs/aws-vault | 8994 | v1 | 55 | vxc-readthrough | known | 147 | 198 | 147 | known 51 | 0 / no fmt step (formatter findings 0 / 0) | 32.7 / 3.9 | 103.4 / 11.8 | 675 / 544 |
| 99designs/aws-vault | 8994 | v1 | 55 | vxc-migrate | known | 147 | 198 | 147 | known 51 | 0 / 0 | 32.7 / 2.3 | 103.4 / 6.6 | 675 / 448 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-readthrough | known | 44 | 52 | 44 | known 8 | 6 / no fmt step (formatter findings 4 / 4) | 28.3 / 4.6 | 93.7 / 15.0 | 491 / 606 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-migrate | known | 44 | 52 | 44 | known 8 | 6 / 6 | 28.3 / 2.6 | 93.7 / 7.7 | 491 / 505 |
| avelino/awesome-go | 196388 | none | 19 | vxc-readthrough | identical | 8 | 8 | 8 | none | 1 / no fmt step (formatter findings 0 / 0) | 22.9 / 3.0 | 73.3 / 8.6 | 393 / 527 |
| avelino/awesome-go | 196388 | none | 19 | vxc-migrate | identical | 8 | 8 | 8 | none | 1 / 1 | 22.9 / 0.3 | 73.3 / 0.5 | 393 / 142 |
| ollama/ollama | 188337 | v2 | 1179 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 141.6 / 76.7 | 494.2 / 212.3 | 2048 / 2254 |
| ollama/ollama | 188337 | v2 | 1179 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 141.6 / 14.9 | 494.2 / 51.0 | 2048 / 1894 |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-readthrough | identical | 7025 | 7025 | 7025 | none | 4 / no fmt step (formatter findings 0 / 0) | 561.6 / 28.0 | 2079.2 / 92.9 | 12041 / 2104 |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-migrate | identical | 7025 | 7025 | 7025 | none | 4 / 4 | 561.6 / 22.9 | 2079.2 / 76.4 | 12041 / 1958 |
| JuliusBrussee/caveman | 123340 | none | 712 | vxc-readthrough | identical | 662 | 662 | 662 | none | 9 / no fmt step (formatter findings 0 / 0) | 66.6 / 13.4 | 236.9 / 35.5 | 2425 / 1660 |
| JuliusBrussee/caveman | 123340 | none | 712 | vxc-migrate | identical | 662 | 662 | 662 | none | 9 / 9 | 66.6 / 4.5 | 236.9 / 14.2 | 2425 / 1218 |
| fatedier/frp | 110838 | v2 | 383 | vxc-readthrough | known | 1 | 1 | 2 | known 1 | 1 / no fmt step (formatter findings 0 / 0) | 51.9 / 8.6 | 183.0 / 29.2 | 772 / 835 |
| fatedier/frp | 110838 | v2 | 383 | vxc-migrate | known | 1 | 1 | 2 | known 1 | 1 / 1 | 51.9 / 3.1 | 183.0 / 8.0 | 772 / 721 |
| infiniflow/ragflow | 94840 | none | 3620 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 362.0 / 76.8 | 1312.9 / 261.3 | 3994 / 3529 |
| infiniflow/ragflow | 94840 | none | 3620 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 362.0 / 51.4 | 1312.9 / 178.9 | 3994 / 3286 |
| syncthing/syncthing | 90932 | v2 | 548 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 91.5 / 48.6 | 238.1 / 75.4 | 544 / 1633 |
| syncthing/syncthing | 90932 | v2 | 548 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 91.5 / 8.3 | 238.1 / 27.5 | 544 / 1604 |
| gohugoio/hugo | 90579 | none | 916 | vxc-readthrough | identical | 993 | 993 | 993 | none | 0 / no fmt step (formatter findings 0 / 0) | 801.3 / 15.4 | 2989.6 / 52.6 | 6683 / 1859 |
| gohugoio/hugo | 90579 | none | 916 | vxc-migrate | identical | 993 | 993 | 993 | none | 0 / 0 | 801.3 / 10.9 | 2989.6 / 39.2 | 6683 / 1648 |
| gin-gonic/gin | 89605 | v2 | 99 | vxc-readthrough | identical | 9 | 9 | 9 | none | 3 / no fmt step (formatter findings 1 / 1) | 37.8 / 4.3 | 122.1 / 12.6 | 1185 / 560 |
| gin-gonic/gin | 89605 | v2 | 99 | vxc-migrate | identical | 9 | 9 | 9 | none | 3 / 3 | 37.8 / 0.9 | 122.1 / 2.2 | 1185 / 439 |
| junegunn/fzf | 84522 | none | 91 | vxc-readthrough | identical | 132 | 132 | 132 | none | 0 / no fmt step (formatter findings 0 / 0) | 12.8 / 2.3 | 42.0 / 6.1 | 399 / 485 |
| junegunn/fzf | 84522 | none | 91 | vxc-migrate | identical | 132 | 132 | 132 | none | 0 / 0 | 12.8 / 1.2 | 42.0 / 2.1 | 399 / 397 |
| jesseduffield/lazygit | 84138 | v2 | 1366 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 68.7 / 11.4 | 237.5 / 37.1 | 2778 / 1255 |
| jesseduffield/lazygit | 84138 | v2 | 1366 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 68.7 / 4.4 | 237.5 / 14.9 | 2778 / 1566 |
| netdata/netdata | 81668 | none | 4644 | vxc-readthrough | known | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 218.2 / 5.9 | 758.2 / 16.8 | 2793 / 516 |
| netdata/netdata | 81668 | none | 4644 | vxc-migrate | known | 1 | 1 | 2 | known 1 | 0 / 0 | 218.2 / 5.5 | 758.2 / 16.2 | 2793 / 576 |
| caddyserver/caddy | 79637 | v2 | 429 | vxc-readthrough | identical | 0 | 0 | 0 | none | 22 / no fmt step (formatter findings 0 / 0) | 71.8 / 23.9 | 253.6 / 81.0 | 2173 / 2545 |
| caddyserver/caddy | 79637 | v2 | 429 | vxc-migrate | identical | 0 | 0 | 0 | none | 22 / 22 | 71.8 / 6.3 | 253.6 / 21.4 | 2173 / 1509 |
| nektos/act | 72815 | v2 | 151 | vxc-readthrough | identical | 3 | 3 | 3 | none | 0 / no fmt step (formatter findings 0 / 0) | 29.8 / 4.1 | 104.2 / 12.6 | 1485 / 717 |
| nektos/act | 72815 | v2 | 151 | vxc-migrate | identical | 3 | 3 | 3 | none | 0 / 0 | 29.8 / 2.9 | 104.2 / 9.0 | 1485 / 730 |
| moby/moby | 72316 | v2 | 2384 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 237.8 / 36.9 | 841.4 / 127.1 | 9661 / 2454 |
| moby/moby | 72316 | v2 | 2384 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 237.8 / 25.0 | 841.4 / 85.4 | 9661 / 2431 |
| traefik/traefik | 65764 | v2 | 809 | vxc-readthrough | identical | 4 | 4 | 4 | none | 0 / no fmt step (formatter findings 0 / 0) | 840.2 / 36.4 | 2827.2 / 126.1 | 9790 / 2856 |
| traefik/traefik | 65764 | v2 | 809 | vxc-migrate | identical | 4 | 4 | 4 | none | 0 / 0 | 840.2 / 28.7 | 2827.2 / 97.7 | 9790 / 2938 |
| usememos/memos | 64751 | v2 | 576 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 119.3 / 11.6 | 442.0 / 40.1 | 5804 / 2504 |
| usememos/memos | 64751 | v2 | 576 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 119.3 / 3.4 | 442.0 / 11.3 | 5804 / 1787 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-readthrough | identical | 18 | 18 | 18 | none | 0 / no fmt step (formatter findings 0 / 0) | 13.2 / 2.2 | 41.1 / 6.2 | 358 / 400 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-migrate | identical | 18 | 18 | 18 | none | 0 / 0 | 13.2 / 0.2 | 41.1 / 0.3 | 358 / 99 |
| router-for-me/CLIProxyAPI | 59628 | none | 2523 | vxc-readthrough | identical | 1563 | 1563 | 1563 | none | 2 / no fmt step (formatter findings 0 / 0) | 141.7 / 90.1 | 522.2 / 330.4 | 3013 / 4891 |
| router-for-me/CLIProxyAPI | 59628 | none | 2523 | vxc-migrate | identical | 1563 | 1563 | 1563 | none | 2 / 2 | 141.7 / 85.0 | 522.2 / 313.8 | 3013 / 5142 |
| go-gitea/gitea | 59321 | v2 | 3231 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 258.5 / 157.7 | 935.9 / 563.5 | 6153 / 3638 |
| go-gitea/gitea | 59321 | v2 | 3231 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 258.5 / 24.9 | 935.9 / 81.1 | 6153 / 2827 |
| multica-ai/multica | 58217 | none | 2986 | vxc-readthrough | identical | 3907 | 3907 | 3907 | none | 13 / no fmt step (formatter findings 0 / 0) | 241.8 / 23.0 | 822.4 / 68.9 | 3251 / 2510 |
| multica-ai/multica | 58217 | none | 2986 | vxc-migrate | identical | 3907 | 3907 | 3907 | none | 13 / 13 | 241.8 / 18.2 | 822.4 / 54.1 | 3251 / 2767 |
| alibaba/open-code-review | 56934 | none | 593 | vxc-readthrough | identical | 464 | 464 | 464 | none | 0 / no fmt step (formatter findings 0 / 0) | 70.0 / 5.4 | 243.7 / 18.2 | 1546 / 1122 |
| alibaba/open-code-review | 56934 | none | 593 | vxc-migrate | identical | 464 | 464 | 464 | none | 0 / 0 | 70.0 / 2.1 | 243.7 / 6.2 | 1546 / 716 |
| wagoodman/dive | 54773 | v2 | 145 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 40.6 / 4.5 | 142.8 / 13.4 | 815 / 745 |
| wagoodman/dive | 54773 | v2 | 145 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 40.6 / 0.6 | 142.8 / 1.6 | 815 / 267 |
| etcd-io/etcd | 52661 | none | 1107 | vxc-readthrough | identical | 65 | 65 | 65 | none | 0 / no fmt step (formatter findings 0 / 0) | 33.2 / 3.3 | 119.8 / 10.3 | 646 / 550 |
| etcd-io/etcd | 52661 | none | 1107 | vxc-migrate | identical | 65 | 65 | 65 | none | 0 / 0 | 33.2 / 0.7 | 119.8 / 1.7 | 646 / 312 |
| QuantumNous/new-api | 52662 | none | 1152 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 104.6 / 10.1 | 382.6 / 31.9 | 2398 / 2117 |
| QuantumNous/new-api | 52662 | none | 1152 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 104.6 / 3.8 | 382.6 / 12.8 | 2398 / 1245 |
| ethereum/go-ethereum | 51489 | v2 | 1472 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 201.0 / 68.3 | 714.4 / 238.7 | 2211 / 1215 |
| ethereum/go-ethereum | 51489 | v2 | 1472 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 201.0 / 21.2 | 714.4 / 49.1 | 2211 / 967 |
| MHSanaei/3x-ui | 50819 | v2 | 1145 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 102.8 / 37.2 | 363.0 / 76.0 | 5092 / 2023 |
| MHSanaei/3x-ui | 50819 | v2 | 1145 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 102.8 / 5.1 | 363.0 / 15.7 | 5092 / 2124 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-readthrough | known | 0 | 0 | 0 | known 2 | 59 / no fmt step (formatter findings 0 / 0) | 350.1 / 85.5 | 1268.7 / 190.7 | 901 / 2873 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-migrate | known | 0 | 0 | 0 | known 2 | 59 / 59 | 350.1 / 35.8 | 1268.7 / 106.7 | 901 / 2422 |
| AlistGo/alist | 50495 | none | 804 | vxc-readthrough | identical | 1 | 1 | 1 | none | 24 / no fmt step (formatter findings 0 / 0) | 171.2 / 57.8 | 541.8 / 95.7 | 977 / 1572 |
| AlistGo/alist | 50495 | none | 804 | vxc-migrate | identical | 1 | 1 | 1 | none | 24 / 24 | 171.2 / 4.4 | 541.8 / 12.8 | 977 / 948 |
| hashicorp/terraform | 50369 | none | 2094 | vxc-readthrough | identical | 1927 | 1927 | 1927 | none | 0 / no fmt step (formatter findings 0 / 0) | 193.5 / 13.6 | 698.2 / 45.6 | 3703 / 2044 |
| hashicorp/terraform | 50369 | none | 2094 | vxc-migrate | identical | 1927 | 1927 | 1927 | none | 0 / 0 | 193.5 / 6.5 | 698.2 / 21.5 | 3703 / 2069 |
| gogs/gogs | 48011 | v2 | 499 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 81.8 / 10.8 | 290.5 / 36.6 | 3298 / 2320 |
| gogs/gogs | 48011 | v2 | 499 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 81.8 / 2.7 | 290.5 / 8.8 | 3298 / 1307 |
| cli/cli | 47276 | v2 | 1130 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 71.1 / 7.1 | 254.5 / 24.2 | 837 / 718 |
| cli/cli | 47276 | v2 | 1130 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 71.1 / 3.3 | 254.5 / 9.9 | 837 / 651 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-readthrough | identical | 606 | 606 | 606 | none | 130 / no fmt step (formatter findings 0 / 0) | 24.0 / 3.5 | 84.3 / 10.6 | 593 / 675 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-migrate | identical | 606 | 606 | 606 | none | 130 / 130 | 24.0 / 1.8 | 84.3 / 4.5 | 593 / 436 |
| milvus-io/milvus | 46752 | v2 | 5681 | vxc-readthrough | identical | 1 | 1 | 1 | none | 65 / no fmt step (formatter findings 0 / 0) | 200.3 / 72.4 | 714.7 / 253.3 | 6241 / 1324 |
| milvus-io/milvus | 46752 | v2 | 5681 | vxc-migrate | identical | 1 | 1 | 1 | none | 65 / 65 | 200.3 / 58.8 | 714.7 / 193.8 | 6241 / 1550 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-readthrough | identical | 12 | 12 | 12 | none | 0 / no fmt step (formatter findings 0 / 0) | 372.7 / 53.6 | 1094.4 / 169.6 | 7555 / 3757 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-migrate | identical | 12 | 12 | 12 | none | 0 / 0 | 372.7 / 36.2 | 1094.4 / 99.9 | 7555 / 4292 |
| juanfont/headscale | 46173 | v2 | 499 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 156.0 / 19.5 | 565.6 / 68.4 | 7008 / 2773 |
| juanfont/headscale | 46173 | v2 | 499 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 156.0 / 12.9 | 565.6 / 45.0 | 7008 / 2686 |
| spf13/cobra | 44859 | v2 | 36 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 10.1 / 1.9 | 32.4 / 5.4 | 406 / 365 |
| spf13/cobra | 44859 | v2 | 36 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 10.1 / 1.2 | 32.4 / 3.0 | 406 / 452 |
| danielmiessler/Fabric | 44790 | none | 269 | vxc-readthrough | identical | 316 | 316 | 316 | none | 0 / no fmt step (formatter findings 0 / 0) | 161.3 / 39.0 | 525.0 / 57.3 | 2579 / 1599 |
| danielmiessler/Fabric | 44790 | none | 269 | vxc-migrate | identical | 316 | 316 | 316 | none | 0 / 0 | 161.3 / 1.4 | 525.0 / 3.5 | 2579 / 587 |
| XTLS/Xray-core | 43210 | none | 1080 | vxc-readthrough | identical | 1653 | 1653 | 1653 | none | 0 / no fmt step (formatter findings 0 / 0) | 68.9 / 19.2 | 251.0 / 63.3 | 1169 / 1459 |
| XTLS/Xray-core | 43210 | none | 1080 | vxc-migrate | identical | 1653 | 1653 | 1653 | none | 0 / 0 | 68.9 / 13.1 | 251.0 / 45.7 | 1169 / 1159 |
| schollz/croc | 41065 | none | 240 | vxc-readthrough | identical | 607 | 607 | 607 | none | 1 / no fmt step (formatter findings 0 / 0) | 129.4 / 6.0 | 471.3 / 18.4 | 1076 / 931 |
| schollz/croc | 41065 | none | 240 | vxc-migrate | identical | 607 | 607 | 607 | none | 1 / 1 | 129.4 / 1.3 | 471.3 / 3.9 | 1076 / 477 |
| yetone/magpie | 42585 | none | 7285 | vxc-readthrough | identical | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 57.2 / 2.9 | 207.1 / 5.9 | 946 / 236 |
| yetone/magpie | 42585 | none | 7285 | vxc-migrate | identical | 1 | 1 | 1 | none | 2 / 2 | 57.2 / 2.9 | 207.1 / 5.8 | 946 / 269 |
| pingcap/tidb | 40782 | v2 | 4615 | vxc-readthrough | identical | 1 | 1 | 1 | none | 15 / no fmt step (formatter findings 0 / 0) | 3460.5 / 243.1 | 12767.1 / 801.2 | 14478 / 11855 |
| pingcap/tidb | 40782 | v2 | 4615 | vxc-migrate | identical | 1 | 1 | 1 | none | 15 / 15 | 3460.5 / 203.7 | 12767.1 / 656.9 | 14478 / 11569 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-readthrough | known | 1 | 3 | 3 | known 2 | 0 / no fmt step (formatter findings 0 / 0) | 87.6 / 47.5 | 269.0 / 92.9 | 1273 / 2840 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-migrate | identical | 3 | 3 | 3 | none | 0 / 0 | 87.6 / 12.8 | 269.0 / 45.6 | 1273 / 2833 |
| gofiber/fiber | 40344 | v2 | 425 | vxc-readthrough | identical | 8 | 8 | 8 | none | 0 / no fmt step (formatter findings 0 / 0) | 59.7 / 40.0 | 216.2 / 147.5 | 2814 / 4159 |
| gofiber/fiber | 40344 | v2 | 425 | vxc-migrate | identical | 8 | 8 | 8 | none | 0 / 0 | 59.7 / 18.0 | 216.2 / 59.8 | 2814 / 3417 |
| SagerNet/sing-box | 40390 | v2 | 1235 | vxc-readthrough | known | 0 | 0 | 2 | known 3 | 0 / no fmt step (formatter findings 0 / 0) | 137.8 / 15.9 | 485.9 / 47.6 | 1740 / 1964 |
| SagerNet/sing-box | 40390 | v2 | 1235 | vxc-migrate | known | 0 | 0 | 2 | known 3 | 0 / 0 | 137.8 / 8.0 | 485.9 / 23.1 | 1740 / 1110 |
| evanw/esbuild | 40195 | none | 157 | vxc-readthrough | identical | 151 | 151 | 151 | none | 1 / no fmt step (formatter findings 0 / 0) | 22.9 / 3.0 | 78.1 / 9.7 | 583 / 721 |
| evanw/esbuild | 40195 | none | 157 | vxc-migrate | identical | 151 | 151 | 151 | none | 1 / 1 | 22.9 / 1.5 | 78.1 / 4.4 | 583 / 560 |
| go-gorm/gorm | 39999 | v2 | 162 | vxc-readthrough | identical | 510 | 510 | 510 | none | 10 / no fmt step (formatter findings 5 / 5) | 57.0 / 40.6 | 104.5 / 49.4 | 428 / 506 |
| go-gorm/gorm | 39999 | v2 | 162 | vxc-migrate | identical | 510 | 510 | 510 | none | 10 / 10 | 57.0 / 1.3 | 104.5 / 3.4 | 428 / 378 |
| aquasecurity/trivy | 39833 | v2 | 1657 | vxc-readthrough | identical | 0 | 0 | 0 | none | 5 / no fmt step (formatter findings 0 / 0) | 391.0 / 65.6 | 1408.2 / 193.0 | 11339 / 2771 |
| aquasecurity/trivy | 39833 | v2 | 1657 | vxc-migrate | identical | 0 | 0 | 0 | none | 5 / 5 | 391.0 / 38.5 | 1408.2 / 108.5 | 11339 / 2848 |
| The-Vibe-Company/quivr | 39669 | none | 957 | vxc-readthrough | identical | 536 | 536 | 536 | none | 4 / no fmt step (formatter findings 0 / 0) | 96.7 / 9.3 | 339.9 / 29.1 | 1450 / 1256 |
| The-Vibe-Company/quivr | 39669 | none | 957 | vxc-migrate | identical | 536 | 536 | 536 | none | 4 / 4 | 96.7 / 4.0 | 339.9 / 12.8 | 1450 / 895 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-readthrough | identical | 56 | 56 | 56 | none | 13 / no fmt step (formatter findings 10 / 10) | 632.0 / 34.5 | 2299.7 / 118.6 | 5475 / 2493 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-migrate | identical | 56 | 56 | 56 | none | 13 / 13 | 632.0 / 9.1 | 2299.7 / 28.2 | 5475 / 1714 |
| docker/compose | 38977 | v2 | 460 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 51.3 / 6.7 | 163.9 / 22.2 | 1482 / 1707 |
| docker/compose | 38977 | v2 | 460 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 51.3 / 4.9 | 163.9 / 16.7 | 1482 / 1254 |
| harness/harness | 38988 | v2 | 3531 | vxc-readthrough | identical | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 187.1 / 142.4 | 689.9 / 512.6 | 3594 / 2722 |
| harness/harness | 38988 | v2 | 3531 | vxc-migrate | identical | 1 | 1 | 1 | none | 2 / 2 | 187.1 / 41.1 | 689.9 / 144.4 | 3594 / 3285 |
| istio/istio | 38539 | none | 2090 | vxc-readthrough | identical | 1254 | 1254 | 1254 | none | 0 / no fmt step (formatter findings 0 / 0) | 535.3 / 19.1 | 1887.2 / 57.5 | 6691 / 1969 |
| istio/istio | 38539 | none | 2090 | vxc-migrate | identical | 1254 | 1254 | 1254 | none | 0 / 0 | 535.3 / 8.3 | 1887.2 / 26.9 | 6691 / 1600 |
| glanceapp/glance | 38403 | none | 53 | vxc-readthrough | identical | 44 | 44 | 44 | none | 2 / no fmt step (formatter findings 0 / 0) | 24.8 / 5.5 | 76.8 / 10.8 | 652 / 739 |
| glanceapp/glance | 38403 | none | 53 | vxc-migrate | identical | 44 | 44 | 44 | none | 2 / 2 | 24.8 / 0.4 | 76.8 / 0.8 | 652 / 164 |
| Tencent/WeKnora | 38386 | v2 | 3919 | vxc-readthrough | different | 5157 | 5185 | 5185 | extra-finding 28, missing-finding 28 | 87 / no fmt step (formatter findings 68 / 68) | 448.3 / 93.4 | 1602.2 / 242.0 | 7889 / 3285 |
| Tencent/WeKnora | 38386 | v2 | 3919 | vxc-migrate | different | 5157 | 5185 | 5185 | extra-finding 28, missing-finding 28 | 87 / 87 | 448.3 / 21.0 | 1602.2 / 73.0 | 7889 / 4145 |
| IceWhaleTech/CasaOS | 37750 | none | 146 | vxc-readthrough | identical | 1 | 1 | 1 | none | 4 / no fmt step (formatter findings 0 / 0) | 44.3 / 0.5 | 152.7 / 1.0 | 486 / 139 |
| IceWhaleTech/CasaOS | 37750 | none | 146 | vxc-migrate | identical | 1 | 1 | 1 | none | 4 / 4 | 44.3 / 0.4 | 152.7 / 0.8 | 486 / 111 |
| 1Panel-dev/1Panel | 37537 | none | 769 | vxc-readthrough | identical | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 113.6 / 11.4 | 377.9 / 34.2 | 3478 / 2304 |
| 1Panel-dev/1Panel | 37537 | none | 769 | vxc-migrate | identical | 1 | 1 | 1 | none | 3 / 3 | 113.6 / 4.0 | 377.9 / 10.2 | 3478 / 1447 |
| restic/restic | 37515 | v2 | 560 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 72.3 / 6.2 | 260.0 / 22.1 | 1544 / 901 |
| restic/restic | 37515 | v2 | 560 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 72.3 / 1.9 | 260.0 / 5.6 | 1544 / 838 |
| wailsapp/wails | 37219 | v1 | 443 | vxc-readthrough | identical | 1 | 1 | 1 | none | 114 / no fmt step (formatter findings 0 / 0) | 44.5 / 3.8 | 141.6 / 8.3 | 434 / 234 |
| wailsapp/wails | 37219 | v1 | 443 | vxc-migrate | identical | 1 | 1 | 1 | none | 114 / 114 | 44.5 / 3.1 | 141.6 / 5.8 | 434 / 232 |
| hashicorp/vault | 36569 | v2 | 2642 | vxc-readthrough | identical | 4050 | 4050 | 4050 | none | 0 / no fmt step (formatter findings 0 / 0) | 563.6 / 41.3 | 2037.2 / 120.6 | 7517 / 2881 |
| hashicorp/vault | 36569 | v2 | 2642 | vxc-migrate | identical | 4050 | 4050 | 4050 | none | 0 / 0 | 563.6 / 12.6 | 2037.2 / 38.5 | 7517 / 2665 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-readthrough | identical | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 240.9 / 35.9 | 908.1 / 123.9 | 3532 / 2853 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-migrate | identical | 1 | 1 | 1 | none | 3 / 3 | 240.9 / 26.9 | 908.1 / 90.8 | 3532 / 2584 |
| binwiederhier/ntfy | 35794 | none | 302 | vxc-readthrough | known | 0 | 1 | 1 | known 2 | 0 / no fmt step (formatter findings 0 / 0) | 108.9 / 46.2 | 305.8 / 65.3 | 1064 / 885 |
| binwiederhier/ntfy | 35794 | none | 302 | vxc-migrate | known | 0 | 1 | 1 | known 2 | 0 / 0 | 108.9 / 2.1 | 305.8 / 6.0 | 1064 / 525 |
| derailed/k9s | 35094 | v2 | 536 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 194.4 / 31.6 | 698.8 / 101.2 | 8032 / 2357 |
| derailed/k9s | 35094 | v2 | 536 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 194.4 / 11.2 | 698.8 / 36.6 | 8032 / 2594 |
| vxcontrol/pentagi | 35188 | v2 | 761 | vxc-readthrough | identical | 4 | 4 | 4 | none | 6 / no fmt step (formatter findings 0 / 0) | 178.3 / 49.1 | 552.3 / 78.6 | 2099 / 2261 |
| vxcontrol/pentagi | 35188 | v2 | 761 | vxc-migrate | identical | 4 | 4 | 4 | none | 6 / 6 | 178.3 / 6.5 | 552.3 / 18.9 | 2099 / 1333 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-readthrough | identical | 1098 | 1098 | 1098 | none | 1 / no fmt step (formatter findings 0 / 0) | 87.0 / 20.8 | 303.0 / 68.1 | 1574 / 1798 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-migrate | identical | 1098 | 1098 | 1098 | none | 1 / 1 | 87.0 / 13.7 | 303.0 / 47.1 | 1574 / 905 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 58.6 / 7.6 | 185.9 / 20.9 | 1691 / 2173 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 58.6 / 5.3 | 185.9 / 14.3 | 1691 / 1744 |
| k3s-io/k3s | 34540 | v2 | 344 | vxc-readthrough | identical | 178 | 178 | 178 | none | 5 / no fmt step (formatter findings 0 / 0) | 458.3 / 63.4 | 1669.0 / 167.9 | 4381 / 1954 |
| k3s-io/k3s | 34540 | v2 | 344 | vxc-migrate | identical | 178 | 178 | 178 | none | 5 / 5 | 458.3 / 3.5 | 1669.0 / 8.2 | 4381 / 907 |
| ehang-io/nps | 34256 | none | 62 | vxc-readthrough | different | 0 | 1 | 1 | known 1, extra-finding 1 | 22 / no fmt step (formatter findings 0 / 0) | 31.4 / 5.7 | 106.8 / 16.9 | 616 / 647 |
| ehang-io/nps | 34256 | none | 62 | vxc-migrate | different | 0 | 1 | 1 | known 1, extra-finding 1 | 22 / 22 | 31.4 / 2.0 | 106.8 / 4.3 | 616 / 241 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-readthrough | identical | 274 | 274 | 274 | none | 0 / no fmt step (formatter findings 0 / 0) | 34.7 / 4.1 | 116.8 / 11.0 | 583 / 526 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-migrate | identical | 274 | 274 | 274 | none | 0 / 0 | 34.7 / 2.5 | 116.8 / 5.4 | 583 / 279 |
| zeromicro/go-zero | 33450 | none | 1026 | vxc-readthrough | identical | 808 | 808 | 808 | none | 7 / no fmt step (formatter findings 0 / 0) | 116.9 / 7.2 | 423.2 / 24.8 | 2188 / 1188 |
| zeromicro/go-zero | 33450 | none | 1026 | vxc-migrate | identical | 808 | 808 | 808 | none | 7 / 7 | 116.9 / 2.0 | 423.2 / 5.0 | 2188 / 592 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-readthrough | different | 1 | 1 | 2 | extra-finding 1 | 0 / no fmt step (formatter findings 0 / 0) | 101.3 / 53.4 | 295.6 / 108.9 | 1548 / 932 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-migrate | different | 0 | 1 | 2 | message 1, extra-finding 1 | 0 / 0 | 101.3 / 114.7 | 295.6 / 221.4 | 1548 / 820 |
| projectdiscovery/nuclei | 33386 | none | 1122 | vxc-readthrough | identical | 0 | 0 | 0 | none | 31 / no fmt step (formatter findings 0 / 0) | 318.4 / 60.0 | 1165.8 / 110.1 | 3502 / 3107 |
| projectdiscovery/nuclei | 33386 | none | 1122 | vxc-migrate | identical | 0 | 0 | 0 | none | 31 / 31 | 318.4 / 4.7 | 1165.8 / 14.5 | 3502 / 1432 |
| labstack/echo | 32849 | v2 | 115 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 26.6 / 3.8 | 85.5 / 9.9 | 476 / 451 |
| labstack/echo | 32849 | v2 | 115 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 26.6 / 0.8 | 85.5 / 2.2 | 476 / 323 |
| cockroachdb/cockroach | 32640 | none | 9439 | vxc-readthrough | known | 1 | 1 | 3 | known 2 | 9 / no fmt step (formatter findings 0 / 0) | 209.3 / 33.1 | 774.6 / 76.1 | 2857 / 2226 |
| cockroachdb/cockroach | 32640 | none | 9439 | vxc-migrate | known | 1 | 1 | 3 | known 2 | 9 / 9 | 209.3 / 33.4 | 774.6 / 76.3 | 2857 / 2059 |
| beego/beego | 32429 | none | 363 | vxc-readthrough | identical | 710 | 710 | 710 | none | 0 / no fmt step (formatter findings 0 / 0) | 85.8 / 42.6 | 252.1 / 62.3 | 831 / 914 |
| beego/beego | 32429 | none | 363 | vxc-migrate | identical | 710 | 710 | 710 | none | 0 / 0 | 85.8 / 1.4 | 252.1 / 4.1 | 831 / 505 |
| grafana/k6 | 32427 | none | 913 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 100.5 / 56.7 | 358.7 / 194.8 | 1676 / 2243 |
| grafana/k6 | 32427 | none | 913 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 100.5 / 54.2 | 358.7 / 188.4 | 1676 / 3026 |
| kubernetes/minikube | 32278 | v2 | 819 | vxc-readthrough | identical | 0 | 0 | 0 | none | 8 / no fmt step (formatter findings 0 / 0) | 137.0 / 14.6 | 509.9 / 50.0 | 6000 / 1799 |
| kubernetes/minikube | 32278 | v2 | 819 | vxc-migrate | identical | 0 | 0 | 0 | none | 8 / 8 | 137.0 / 2.7 | 509.9 / 8.0 | 6000 / 1196 |
| iawia002/lux | 31860 | v1 | 122 | vxc-readthrough | known | 58 | 70 | 58 | known 12 | 0 / no fmt step (formatter findings 0 / 0) | 44.1 / 6.0 | 138.0 / 20.8 | 1135 / 1788 |
| iawia002/lux | 31860 | v1 | 122 | vxc-migrate | known | 58 | 70 | 58 | known 12 | 0 / 0 | 44.1 / 4.9 | 138.0 / 14.8 | 1135 / 1408 |
| abiosoft/colima | 31866 | v2 | 115 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 24.1 / 3.3 | 77.2 / 9.9 | 405 / 575 |
| abiosoft/colima | 31866 | v2 | 115 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 24.1 / 0.9 | 77.2 / 1.8 | 405 / 226 |
| gitleaks/gitleaks | 31395 | v2 | 214 | vxc-readthrough | identical | 2 | 2 | 2 | none | 0 / no fmt step (formatter findings 0 / 0) | 21.2 / 4.0 | 71.1 / 8.4 | 665 / 554 |
| gitleaks/gitleaks | 31395 | v2 | 214 | vxc-migrate | identical | 2 | 2 | 2 | none | 0 / 0 | 21.2 / 0.3 | 71.1 / 0.7 | 665 / 204 |
| netbirdio/netbird | 31335 | v2 | 2989 | vxc-readthrough | identical | 2 | 2 | 2 | none | 20 / no fmt step (formatter findings 0 / 0) | 408.4 / 115.6 | 1472.7 / 305.3 | 3152 / 1282 |
| netbirdio/netbird | 31335 | v2 | 2989 | vxc-migrate | identical | 2 | 2 | 2 | none | 20 / 20 | 408.4 / 71.7 | 1472.7 / 252.2 | 3152 / 1281 |
| opentofu/opentofu | 31025 | v2 | 1946 | vxc-readthrough | identical | 0 | 0 | 0 | none | 4 / no fmt step (formatter findings 0 / 0) | 195.3 / 13.7 | 702.8 / 45.3 | 3412 / 2179 |
| opentofu/opentofu | 31025 | v2 | 1946 | vxc-migrate | identical | 0 | 0 | 0 | none | 4 / 4 | 195.3 / 5.9 | 702.8 / 18.4 | 3412 / 1563 |
| chubin/wttr.in | 30827 | v1 | 101 | vxc-readthrough | identical | 1 | 1 | 1 | none | 12 / no fmt step (formatter findings 0 / 0) | 45.4 / 30.0 | 105.3 / 40.9 | 687 / 883 |
| chubin/wttr.in | 30827 | v1 | 101 | vxc-migrate | identical | 1 | 1 | 1 | none | 12 / 12 | 45.4 / 2.8 | 105.3 / 9.4 | 687 / 670 |
| spf13/viper | 30557 | v2 | 33 | vxc-readthrough | identical | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 21.5 / 3.4 | 72.5 / 10.9 | 572 / 825 |
| spf13/viper | 30557 | v2 | 33 | vxc-migrate | identical | 1 | 1 | 1 | none | 0 / 0 | 21.5 / 2.4 | 72.5 / 7.7 | 572 / 721 |
| helm/helm | 30505 | v2 | 559 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 180.0 / 16.4 | 643.3 / 54.4 | 9190 / 1903 |
| helm/helm | 30505 | v2 | 559 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 180.0 / 11.6 | 643.3 / 39.5 | 9190 / 1781 |
| XIU2/CloudflareSpeedTest | 30306 | none | 8 | vxc-readthrough | identical | 29 | 29 | 29 | none | 2 / no fmt step (formatter findings 0 / 0) | 14.2 / 2.2 | 43.5 / 5.7 | 375 / 504 |
| XIU2/CloudflareSpeedTest | 30306 | none | 8 | vxc-migrate | identical | 29 | 29 | 29 | none | 2 / 2 | 14.2 / 0.2 | 43.5 / 0.3 | 375 / 120 |
| sipeed/picoclaw | 30176 | v2 | 868 | vxc-readthrough | known | 0 | 1 | 1 | known 1 | 1 / no fmt step (formatter findings 0 / 0) | 177.9 / 79.5 | 581.6 / 186.2 | 4835 / 3199 |
| sipeed/picoclaw | 30176 | v2 | 868 | vxc-migrate | known | 0 | 1 | 1 | known 1 | 1 / 1 | 177.9 / 29.7 | 581.6 / 103.8 | 4835 / 2761 |
| hashicorp/consul | 30127 | v2 | 2481 | vxc-readthrough | identical | 33 | 33 | 33 | none | 1 / no fmt step (formatter findings 1 / 1) | 230.0 / 19.2 | 863.3 / 67.2 | 6290 / 2660 |
| hashicorp/consul | 30127 | v2 | 2481 | vxc-migrate | identical | 33 | 33 | 33 | none | 1 / 1 | 230.0 / 8.6 | 863.3 / 29.9 | 6290 / 2571 |
| micro-editor/micro | 29990 | none | 97 | vxc-readthrough | identical | 254 | 254 | 254 | none | 0 / no fmt step (formatter findings 0 / 0) | 18.0 / 2.5 | 60.6 / 8.0 | 576 / 943 |
| micro-editor/micro | 29990 | none | 97 | vxc-migrate | identical | 254 | 254 | 254 | none | 0 / 0 | 18.0 / 0.4 | 60.6 / 1.0 | 576 / 218 |
| goharbor/harbor | 29817 | v2 | 1617 | vxc-readthrough | known | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 182.7 / 55.4 | 558.5 / 192.2 | 2962 / 603 |
| goharbor/harbor | 29817 | v2 | 1617 | vxc-migrate | known | 1 | 1 | 2 | known 1 | 0 / 0 | 182.7 / 50.3 | 558.5 / 174.5 | 2962 / 559 |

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

Commit `596fd59df6b088bb1e38c5bb08cd4fbf28b3ebfb`, verdict **known**, 6 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 30

Samples:

- known: `pkg/commands/image.go:60:14` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"
- known: `pkg/commands/os.go:223:9` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"
- known: `pkg/commands/ssh/ssh.go:47:7` staticcheck (golangci only): "ST1006: receiver name should be a reflection of its identity; don't use generic names such as \"...

## jesseduffield/lazydocker, vxc-migrate

Commit `596fd59df6b088bb1e38c5bb08cd4fbf28b3ebfb`, verdict **known**, 6 findings matched exactly.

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

Commit `5ba447ec5ff3d1213de65b92e726ee74c5d5cc19`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 32
- known/fmt: 1

Samples:

- known: `conversion/binarytodecimal.go:34:19` staticcheck (golangci only): "ST1023: should omit type int from declaration; it will be inferred from the right-hand side"
- known: `conversion/decimaltobinary.go:41:13` staticcheck (golangci only): "ST1023: should omit type string from declaration; it will be inferred from the right-hand...
- known: `dynamic/wildcardmatching.go:25:4` staticcheck (golangci only): "QF1003: could use tagged switch on p[j-1]"

## TheAlgorithms/Go, vxc-migrate

Commit `5ba447ec5ff3d1213de65b92e726ee74c5d5cc19`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 32
- known/fmt: 1

Samples:

- known: `conversion/binarytodecimal.go:34:19` staticcheck (golangci only): "ST1023: should omit type int from declaration; it will be inferred from the right-hand side"
- known: `conversion/decimaltobinary.go:41:13` staticcheck (golangci only): "ST1023: should omit type string from declaration; it will be inferred from the right-hand...
- known: `dynamic/wildcardmatching.go:25:4` staticcheck (golangci only): "QF1003: could use tagged switch on p[j-1]"

## robertkrimen/otto, vxc-readthrough

Commit `c96866b0bbd17b9b3d06a06984c546bf6715b4b7`, verdict **known**, 415 findings matched exactly.

Largest differences (class/linter: count):

- known/wsl_v5: 1651
- known/exhaustruct_v5: 194
- known/staticcheck: 5
- known/modernize: 1

Samples:

- known: `ast/comments.go:111:15` exhaustruct_v5 (golangci only): "ast.Comments is missing fields Comments, Current, future, wasLineBreak, primary, afterBlock"
- known: `ast/comments.go:183:2` wsl_v5 (golangci only): "missing whitespace above this line (invalid statement above range)"
- known: `ast/comments.go:197:2` wsl_v5 (golangci only): "missing whitespace above this line (invalid statement above assign)"

## robertkrimen/otto, vxc-migrate

Commit `c96866b0bbd17b9b3d06a06984c546bf6715b4b7`, verdict **known**, 415 findings matched exactly.

Largest differences (class/linter: count):

- known/wsl_v5: 1651
- known/exhaustruct_v5: 194
- known/staticcheck: 5
- known/modernize: 1

Samples:

- known: `ast/comments.go:111:15` exhaustruct_v5 (golangci only): "ast.Comments is missing fields Comments, Current, future, wasLineBreak, primary, afterBlock"
- known: `ast/comments.go:183:2` wsl_v5 (golangci only): "missing whitespace above this line (invalid statement above range)"
- known: `ast/comments.go:197:2` wsl_v5 (golangci only): "missing whitespace above this line (invalid statement above assign)"

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have
- vxlint migrate: issues.exclude unsupported: message filters are not migrated
- golangci-lint run reports 1 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## 99designs/aws-vault, vxc-readthrough

Commit `74e2f7ac256f4da1efbc8a48a4c0c364e454acd4`, verdict **known**, 147 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 51

Samples:

- known: `cli/add.go:57:10` staticcheck (golangci only): "ST1005: error strings should not be capitalized"
- known: `cli/add.go:63:11` staticcheck (golangci only): "ST1005: error strings should not be capitalized"
- known: `cli/add.go:66:11` staticcheck (golangci only): "ST1005: error strings should not be capitalized"

## 99designs/aws-vault, vxc-migrate

Commit `74e2f7ac256f4da1efbc8a48a4c0c364e454acd4`, verdict **known**, 147 findings matched exactly.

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

Commit `2e0b3968aa51b16beb4e221876499a6ff816cd91`, verdict **known**, 44 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 8

Samples:

- known: `builder_test.go:233:6` staticcheck (golangci only): "QF1008: could remove embedded field \"writeBuffer\" from selector"
- known: `describegroups.go:220:14` staticcheck (golangci only): "ST1005: error strings should not be capitalized"
- known: `describegroups.go:278:14` staticcheck (golangci only): "ST1005: error strings should not be capitalized"

## segmentio/kafka-go, vxc-migrate

Commit `2e0b3968aa51b16beb4e221876499a6ff816cd91`, verdict **known**, 44 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 8

Samples:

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

- known: `web/frps/embed.go:11:12` typecheck (vxc-readthrough only): "pattern dist: no matching files found"

## fatedier/frp, vxc-migrate

Commit `a2c975efb5e55102068065d61cfc17ffe34e939d`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `web/frps/embed.go:11:12` typecheck (vxc-migrate only): "pattern dist: no matching files found"

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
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

- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have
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

## traefik/traefik, vxc-readthrough

Commit `8fcaa7cda47c139b76e02ab3d115c168d093ac04`, verdict **identical**, 4 findings matched exactly.

## traefik/traefik, vxc-migrate

Commit `8fcaa7cda47c139b76e02ab3d115c168d093ac04`, verdict **identical**, 4 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: (every other linter) unsupported: enable-all or default all turns on linters vxlint does not have
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## usememos/memos, vxc-readthrough

Commit `08e22da2ebbf6c2dd4d9e8666dc5fc5973bcea8d`, verdict **identical**, 2 findings matched exactly.

## usememos/memos, vxc-migrate

Commit `08e22da2ebbf6c2dd4d9e8666dc5fc5973bcea8d`, verdict **identical**, 2 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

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

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: exhaustruct_v5 unsupported: keep running golangci-lint for it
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

Commit `d80440f3d57b45c829dbf513306f7adf9a0f3f76`, verdict **identical**, 606 findings matched exactly.

## v2ray/v2ray-core, vxc-migrate

Commit `d80440f3d57b45c829dbf513306f7adf9a0f3f76`, verdict **identical**, 606 findings matched exactly.

## milvus-io/milvus, vxc-readthrough

Commit `abf63e92a565e5b28e9804bcea3e151187b00099`, verdict **identical**, 1 findings matched exactly.

## milvus-io/milvus, vxc-migrate

Commit `abf63e92a565e5b28e9804bcea3e151187b00099`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## Wei-Shaw/sub2api, vxc-readthrough

Commit `4233cc3d8018bf2f399c4c366d94067c42eb697e`, verdict **identical**, 12 findings matched exactly.

## Wei-Shaw/sub2api, vxc-migrate

Commit `4233cc3d8018bf2f399c4c366d94067c42eb697e`, verdict **identical**, 12 findings matched exactly.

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

## pingcap/tidb, vxc-readthrough

Commit `727915525b98b6fabf74f4455f451cee299f4a75`, verdict **identical**, 1 findings matched exactly.

## pingcap/tidb, vxc-migrate

Commit `727915525b98b6fabf74f4455f451cee299f4a75`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## photoprism/photoprism, vxc-readthrough

Commit `024443c4c8722459d9df484d8cfb40386ecc063a`, verdict **known**, 1 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 2

Samples:

- known: `internal/ai/tensorflow/image.go:9:5` typecheck: golangci-lint "could not import github.com/wamuir/graft/tensorflow (-: # github.com/wamuir/graft/tensorflow\...
- known: `internal/ai/tensorflow/image.go:10:2` typecheck: golangci-lint "could not import github.com/wamuir/graft/tensorflow/op (~/go/pkg/mod/github.com/w...

## photoprism/photoprism, vxc-migrate

Commit `024443c4c8722459d9df484d8cfb40386ecc063a`, verdict **identical**, 3 findings matched exactly.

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
- vxlint migrate: run.modules-download-mode partial: vxc.yml has no modules setting: vxlint applies it when it reads this golangci-lint config, else export GOF...

## SagerNet/sing-box, vxc-readthrough

Commit `64417bc8e802367a2fb25edaddf6dee06bbed29c`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/modernize: 2
- known/fmt: 1

Samples:

- known: `cmd/internal/app_store_connect/main.go:652:58` modernize (vxc-readthrough only): "newexpr: call of Ptr(x) can be simplified to new(x)"
- known: `common/dialer/default.go:136:24` modernize (vxc-readthrough only): "newexpr: call of Ptr(x) can be simplified to new(x)"
- known: would be exit-code: open single-repository cause tracked in #1155: the lint exit follows from the finding it tracks

## SagerNet/sing-box, vxc-migrate

Commit `64417bc8e802367a2fb25edaddf6dee06bbed29c`, verdict **known**, 0 findings matched exactly.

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

Commit `f6058f8364fe7ab91ca57a83e02577ed74c9cae4`, verdict **identical**, 151 findings matched exactly.

## evanw/esbuild, vxc-migrate

Commit `f6058f8364fe7ab91ca57a83e02577ed74c9cae4`, verdict **identical**, 151 findings matched exactly.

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

## tailscale/tailscale, vxc-readthrough

Commit `091ebe8543c48a8e6cca3cd2766be4e390ce991a`, verdict **identical**, 56 findings matched exactly.

## tailscale/tailscale, vxc-migrate

Commit `091ebe8543c48a8e6cca3cd2766be4e390ce991a`, verdict **identical**, 56 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- vxlint migrate: staticcheck unsupported: no check is migrated; keep running staticcheck
- golangci-lint run reports 10 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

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

## Tencent/WeKnora, vxc-readthrough

Commit `c3786353b79b0541ebd5c37b40b6fbd905053ef6`, verdict **different**, 5157 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/revive: 28
- missing-finding/revive: 28

Samples:

- missing-finding: `internal/im/dingtalk/adapter.go:85:41` revive (golangci only): "unused-parameter: parameter 'c' seems to be unused, consider removing or renaming it as _"
- missing-finding: `internal/im/dingtalk/adapter.go:865:60` revive (golangci only): "unused-parameter: parameter 'incoming' seems to be unused, consider removing or renaming it...
- missing-finding: `internal/im/dingtalk/adapter.go:901:55` revive (golangci only): "unused-parameter: parameter 'incoming' seems to be unused, consider removing or renaming it...
- extra-finding: `internal/im/dingtalk/adapter.go:85:1` revive (vxc-readthrough only): "exported: exported method Adapter.HandleURLVerification should have comment or be unex...
- extra-finding: `internal/im/dingtalk/adapter.go:865:1` revive (vxc-readthrough only): "exported: exported method Adapter.UpdateStreamContent should have comment or be unexp...
- extra-finding: `internal/im/dingtalk/adapter.go:901:1` revive (vxc-readthrough only): "exported: exported method Adapter.FinalizeStream should have comment or be unexported"

## Tencent/WeKnora, vxc-migrate

Commit `c3786353b79b0541ebd5c37b40b6fbd905053ef6`, verdict **different**, 5157 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/revive: 28
- missing-finding/revive: 28

Samples:

- missing-finding: `internal/im/dingtalk/adapter.go:85:41` revive (golangci only): "unused-parameter: parameter 'c' seems to be unused, consider removing or renaming it as _"
- missing-finding: `internal/im/dingtalk/adapter.go:865:60` revive (golangci only): "unused-parameter: parameter 'incoming' seems to be unused, consider removing or renaming it...
- missing-finding: `internal/im/dingtalk/adapter.go:901:55` revive (golangci only): "unused-parameter: parameter 'incoming' seems to be unused, consider removing or renaming it...
- extra-finding: `internal/im/dingtalk/adapter.go:85:1` revive (vxc-migrate only): "exported: exported method Adapter.HandleURLVerification should have comment or be unexported"
- extra-finding: `internal/im/dingtalk/adapter.go:865:1` revive (vxc-migrate only): "exported: exported method Adapter.UpdateStreamContent should have comment or be unexported"
- extra-finding: `internal/im/dingtalk/adapter.go:901:1` revive (vxc-migrate only): "exported: exported method Adapter.FinalizeStream should have comment or be unexported"

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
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

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## wailsapp/wails, vxc-readthrough

Commit `bb5f5a6f603f846719079d4d2ab71b8c6cb25632`, verdict **identical**, 1 findings matched exactly.

## wailsapp/wails, vxc-migrate

Commit `bb5f5a6f603f846719079d4d2ab71b8c6cb25632`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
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

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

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

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## ehang-io/nps, vxc-readthrough

Commit `ab648d6f0c618c690a7a79948a7ebd686e1cdafc`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- known/typecheck: 1

Samples:

- known: `gui/npc/npc.go:10:2` typecheck (golangci only): "could not import fyne.io/fyne/v2/app (~/go/pkg/mod/fyne.io/fyne/v2@v2.0.2/app/app_gl.go:7:2: cou...
- extra-finding: `cmd/npc/npc.go:1:0` typecheck (vxc-readthrough only): ": # ehang.io/nps/cmd/npc\ncmd/npc/sdk.go:46:6: main redeclared in this block\n\tcmd/npc/npc.go:44:6: ...

## ehang-io/nps, vxc-migrate

Commit `ab648d6f0c618c690a7a79948a7ebd686e1cdafc`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- known/typecheck: 1

Samples:

- known: `gui/npc/npc.go:10:2` typecheck (golangci only): "could not import fyne.io/fyne/v2/app (~/go/pkg/mod/fyne.io/fyne/v2@v2.0.2/app/app_gl.go:7:2: cou...
- extra-finding: `cmd/npc/npc.go:1:0` typecheck (vxc-migrate only): ": # ehang.io/nps/cmd/npc\ncmd/npc/sdk.go:46:6: main redeclared in this block\n\tcmd/npc/npc.go:44:6: othe...

## halfrost/LeetCode-Go, vxc-readthrough

Commit `1dde49c8ab37a08f21a4fb249d7bd90af4a9c58e`, verdict **identical**, 274 findings matched exactly.

## halfrost/LeetCode-Go, vxc-migrate

Commit `1dde49c8ab37a08f21a4fb249d7bd90af4a9c58e`, verdict **identical**, 274 findings matched exactly.

## zeromicro/go-zero, vxc-readthrough

Commit `c669688265c5d714e8f5a68e4ea5e3b45316a4a3`, verdict **identical**, 808 findings matched exactly.

## zeromicro/go-zero, vxc-migrate

Commit `c669688265c5d714e8f5a68e4ea5e3b45316a4a3`, verdict **identical**, 808 findings matched exactly.

## podman-container-tools/podman, vxc-readthrough

Commit `fb80e70998d721ce6f52ed150e0afc2b3d042776`, verdict **different**, 1 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1

Samples:

- extra-finding: `libpod/layers/layer.go:3:17` typecheck (vxc-readthrough only): "could not import go.podman.io/storage (~/go/pkg/mod/go.podman.io/storage@v1.65.2-...

## podman-container-tools/podman, vxc-migrate

Commit `fb80e70998d721ce6f52ed150e0afc2b3d042776`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- message/typecheck: 1

Samples:

- message: `libpod/driver/driver.go:5:2` typecheck: golangci-lint "could not import go.podman.io/storage (~/go/pkg/mod/go.podman.io/storage@v1.65.2-0.2026111...
- extra-finding: `libpod/layers/layer.go:3:17` typecheck (vxc-migrate only): "could not import go.podman.io/storage (vendor/go.podman.io/storage/store.go:20:4: could not impo...

Configuration gaps reported by migrate:

- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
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

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## iawia002/lux, vxc-readthrough

Commit `dd00f6d258d80b6684a0b9402d7124e5c18ef42f`, verdict **known**, 58 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 12

Samples:

- known: `extractors/bcy/bcy.go:60:11` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"
- known: `extractors/extractors.go:42:3` staticcheck (golangci only): "QF1003: could use tagged switch on u.Host"
- known: `extractors/haokan/haokan.go:49:13` staticcheck (golangci only): "QF1004: could use strings.ReplaceAll instead"

## iawia002/lux, vxc-migrate

Commit `dd00f6d258d80b6684a0b9402d7124e5c18ef42f`, verdict **known**, 58 findings matched exactly.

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

Commit `bbf6893ca7afad27f1d00a0f5a45982a549c6ed6`, verdict **known**, 0 findings matched exactly.

Largest differences (class/linter: count):

- known/typecheck: 1

Samples:

- known: `pkg/channels/matrix/matrix.go:23:2` typecheck: golangci-lint "could not import maunium.net/go/mautrix/crypto/cryptohelper (~/go/pkg/mod/maunium.n...

## sipeed/picoclaw, vxc-migrate

Commit `bbf6893ca7afad27f1d00a0f5a45982a549c6ed6`, verdict **known**, 0 findings matched exactly.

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

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

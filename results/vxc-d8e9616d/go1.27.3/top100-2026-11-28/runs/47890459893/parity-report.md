# Acceptance run 2026-12-07-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept -- -only kubernetes/kubernetes,infiniflow/ragflow,netdata/netdata,moby/moby,router-for-me/CLIProxyAPI,go-gitea/gitea,multica-ai/multica,mudler/LocalAI,milvus-io/milvus,Wei-Shaw/sub2api,yetone/magpie,photoprism/photoprism,tailscale/tailscale,harness/harness,Tencent/WeKnora,seaweedfs/seaweedfs`. Go: go1.27.3.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown) | `4c3d751538401771362f3b9ae0be09346b550007bbf21ee473cfa9f1a6a585fb` |
| vxc | vxc (devel) (commit d8e9616df0a81e0ab9187f6c3282310dbb68a56c) | `02c3fa9a1c5bccb940bfa9ad4dc4c860fd0738a0b2676a24ae08cb5f08dce4cc` |
| vxlint | vxlint (devel) (commit d8e9616df0a81e0ab9187f6c3282310dbb68a56c) | `df954f75ff493f92d78f07c310ab948b40850e34c4ffeca552cfdf5f0aa5fa2d` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), gci v0.14.0 with the toolchain's standard packages, golines (github... | `7dc030ec8d26985c10d5f3f764138830336a2a057ee344e4abc9a20d4a35b013` |

Repositories: 16 run, 0 excluded. Verdicts: identical 24, known 8. Differences: known 72.

| vxc path | identical | known | different | failed |
| --- | ---: | ---: | ---: | ---: |
| vxc-readthrough | 12 | 4 | 0 | 0 |
| vxc-migrate | 12 | 4 | 0 | 0 |

Failed: a side of the comparison failed (a step did not run, exited with an error, or left no output), so it is never identical; it is counted apart from different. Known: every difference is a known one or an accepted cause (accept/causes.jsonl), including the same failure on both sides.

## Repositories

| Repository | Stars | Config | Go files | vxc path | Verdict | Matched | golangci-lint | vxlint | Differences | fmt files (gl / vx) | lint wall s (gl / vx) | lint CPU s (gl / vx) | peak RSS MiB (gl / vx) |
| --- | ---: | --- | ---: | --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-readthrough | identical | 7025 | 7025 | 7025 | none | 4 / no fmt step (formatter findings 0 / 0) | 704.6 / 38.4 | 2555.9 / 122.9 | 11461 / 1649 |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-migrate | identical | 7025 | 7025 | 7025 | none | 4 / 4 | 704.6 / 31.1 | 2555.9 / 106.1 | 11461 / 1317 |
| infiniflow/ragflow | 94840 | none | 3620 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / no fmt step (formatter findings 0 / 0) | 378.4 / 83.8 | 1364.2 / 291.5 | 4171 / 1999 |
| infiniflow/ragflow | 94840 | none | 3620 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 0 / 0 | 378.4 / 58.3 | 1364.2 / 203.2 | 4171 / 1607 |
| netdata/netdata | 81668 | none | 4644 | vxc-readthrough | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / no fmt step (formatter findings 0 / 0) | 199.4 / 5.4 | 731.8 / 16.2 | 2750 / 628 |
| netdata/netdata | 81668 | none | 4644 | vxc-migrate | known (typecheck 1 / 2, no benchmark) | 1 | 1 | 2 | known 1 | 0 / 0 | 199.4 / 5.3 | 731.8 / 15.8 | 2750 / 441 |
| moby/moby | 72316 | v2 | 2384 | vxc-readthrough | identical | 0 | 0 | 0 | none | 1 / no fmt step (formatter findings 0 / 0) | 211.4 / 27.4 | 747.1 / 94.5 | 7596 / 1325 |
| moby/moby | 72316 | v2 | 2384 | vxc-migrate | identical | 0 | 0 | 0 | none | 1 / 1 | 211.4 / 25.5 | 747.1 / 87.4 | 7596 / 1251 |
| router-for-me/CLIProxyAPI | 59628 | none | 2523 | vxc-readthrough | identical | 1563 | 1563 | 1563 | none | 2 / no fmt step (formatter findings 0 / 0) | 167.0 / 23.0 | 595.6 / 75.8 | 3084 / 1673 |
| router-for-me/CLIProxyAPI | 59628 | none | 2523 | vxc-migrate | identical | 1563 | 1563 | 1563 | none | 2 / 2 | 167.0 / 17.1 | 595.6 / 60.3 | 3084 / 1800 |
| go-gitea/gitea | 59321 | v2 | 3231 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 330.3 / 39.2 | 1180.6 / 131.5 | 5768 / 1977 |
| go-gitea/gitea | 59321 | v2 | 3231 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 330.3 / 36.6 | 1180.6 / 124.6 | 5768 / 2031 |
| multica-ai/multica | 58217 | none | 2986 | vxc-readthrough | identical | 3907 | 3907 | 3907 | none | 13 / no fmt step (formatter findings 0 / 0) | 187.7 / 20.2 | 639.9 / 64.0 | 3227 / 1736 |
| multica-ai/multica | 58217 | none | 2986 | vxc-migrate | identical | 3907 | 3907 | 3907 | none | 13 / 13 | 187.7 / 16.3 | 639.9 / 51.2 | 3227 / 1828 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-readthrough | known | 0 | 0 | 0 | known 2 | 59 / no fmt step (formatter findings 0 / 0) | 281.6 / 37.5 | 1019.8 / 117.5 | 982 / 1859 |
| mudler/LocalAI | 50592 | v2 | 6296 | vxc-migrate | known | 0 | 0 | 0 | known 2 | 59 / 59 | 281.6 / 32.0 | 1019.8 / 99.6 | 982 / 1604 |
| milvus-io/milvus | 46752 | v2 | 5681 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 65 / no fmt step (formatter findings 0 / 0) | 205.5 / 67.1 | 741.5 / 228.1 | 3421 / 1506 |
| milvus-io/milvus | 46752 | v2 | 5681 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 65 / 65 | 205.5 / 58.8 | 741.5 / 199.3 | 3421 / 1396 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-readthrough | identical | 12 | 12 | 12 | none | 0 / no fmt step (formatter findings 0 / 0) | 412.9 / 56.6 | 1153.8 / 175.4 | 7171 / 3647 |
| Wei-Shaw/sub2api | 46724 | v2 | 3340 | vxc-migrate | identical | 12 | 12 | 12 | none | 0 / 0 | 412.9 / 37.3 | 1153.8 / 107.6 | 7171 / 3133 |
| yetone/magpie | 42585 | none | 7285 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 86.9 / 5.2 | 303.7 / 10.8 | 769 / 251 |
| yetone/magpie | 42585 | none | 7285 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / 2 | 86.9 / 5.1 | 303.7 / 10.6 | 769 / 189 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-readthrough | known (typecheck 1 / 3, no benchmark) | 0 | 1 | 3 | known 4 | 0 / no fmt step (formatter findings 0 / 0) | 92.5 / 21.1 | 283.4 / 72.4 | 1553 / 1968 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-migrate | known (typecheck 1 / 3, no benchmark) | 0 | 1 | 3 | known 4 | 0 / 0 | 92.5 / 15.5 | 283.4 / 53.9 | 1553 / 2389 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-readthrough | identical | 56 | 56 | 56 | none | 13 / no fmt step (formatter findings 10 / 10) | 381.0 / 12.7 | 1414.0 / 42.6 | 6285 / 1040 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-migrate | identical | 56 | 56 | 56 | none | 13 / 13 | 381.0 / 5.9 | 1414.0 / 19.7 | 6285 / 911 |
| harness/harness | 38988 | v2 | 3531 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / no fmt step (formatter findings 0 / 0) | 197.8 / 49.0 | 702.9 / 168.5 | 1901 / 1217 |
| harness/harness | 38988 | v2 | 3531 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 2 / 2 | 197.8 / 47.1 | 702.9 / 162.4 | 1901 / 1407 |
| Tencent/WeKnora | 38386 | v2 | 3919 | vxc-readthrough | known | 5156 | 5185 | 5185 | known 29 | 87 / no fmt step (formatter findings 68 / 68) | 272.0 / 29.6 | 975.6 / 102.0 | 7754 / 2966 |
| Tencent/WeKnora | 38386 | v2 | 3919 | vxc-migrate | known | 5156 | 5185 | 5185 | known 29 | 87 / 87 | 272.0 / 14.5 | 975.6 / 49.6 | 7754 / 3710 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-readthrough | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / no fmt step (formatter findings 0 / 0) | 238.7 / 33.3 | 878.9 / 110.2 | 3497 / 2117 |
| seaweedfs/seaweedfs | 36298 | none | 3943 | vxc-migrate | identical (typecheck 1 / 1, no benchmark) | 1 | 1 | 1 | none | 3 / 3 | 238.7 / 22.9 | 878.9 / 73.7 | 3497 / 1592 |

Timings are one run each on a shared machine with warm caches where an earlier run left them: read them as orders of magnitude, not as a benchmark.

## kubernetes/kubernetes, vxc-readthrough

Commit `ce9710e510979a14cdbe27f70fd695cf5a703db7`, verdict **identical**, 7025 findings matched exactly.

## kubernetes/kubernetes, vxc-migrate

Commit `ce9710e510979a14cdbe27f70fd695cf5a703db7`, verdict **identical**, 7025 findings matched exactly.

## infiniflow/ragflow, vxc-readthrough

Commit `70ed4c95d7eb4af7d893da7d340a4a02550a3b50`, verdict **identical**, 1 findings matched exactly.

## infiniflow/ragflow, vxc-migrate

Commit `70ed4c95d7eb4af7d893da7d340a4a02550a3b50`, verdict **identical**, 1 findings matched exactly.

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

## moby/moby, vxc-readthrough

Commit `645f1c4c50c2d98934d5b099d65811f0f0e71129`, verdict **identical**, 0 findings matched exactly.

## moby/moby, vxc-migrate

Commit `645f1c4c50c2d98934d5b099d65811f0f0e71129`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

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
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- vxlint migrate: run.timeout unsupported: vxlint has no run timeout; the run is never cut short

## multica-ai/multica, vxc-readthrough

Commit `105434734b00f89c5aa8846c6d49a7f2134f5a9d`, verdict **identical**, 3907 findings matched exactly.

## multica-ai/multica, vxc-migrate

Commit `105434734b00f89c5aa8846c6d49a7f2134f5a9d`, verdict **identical**, 3907 findings matched exactly.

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

Error: vxc-migrate: typed: packages=3680 roots=791 checked=2614 cached=1066 prefiltered=0

Error: vxc-migrate: typechecking error: no non-test Go files in $ACCEPT_CACHE/work/mudler__LocalAI/vxc-migrate/tree/pkg/grpc/proto

Error: vxc-migrate: files=6255 excluded=0 bytes=0 findings=0 errors=0 warnings=0 cached=0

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

## yetone/magpie, vxc-readthrough

Commit `0d310af00f2934b4331609251340e7336a1f9d0c`, verdict **identical**, 1 findings matched exactly.

## yetone/magpie, vxc-migrate

Commit `0d310af00f2934b4331609251340e7336a1f9d0c`, verdict **identical**, 1 findings matched exactly.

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

## tailscale/tailscale, vxc-readthrough

Commit `091ebe8543c48a8e6cca3cd2766be4e390ce991a`, verdict **identical**, 56 findings matched exactly.

## tailscale/tailscale, vxc-migrate

Commit `091ebe8543c48a8e6cca3cd2766be4e390ce991a`, verdict **identical**, 56 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting
- vxlint migrate: run.timeout unsupported: vxlint has no run timeout; the run is never cut short
- vxlint migrate: staticcheck unsupported: no check is migrated; keep running staticcheck
- golangci-lint run reports 10 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## harness/harness, vxc-readthrough

Commit `494686becbacbe1d78dd5e45d03d8639cd8dc0be`, verdict **identical**, 1 findings matched exactly.

## harness/harness, vxc-migrate

Commit `494686becbacbe1d78dd5e45d03d8639cd8dc0be`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gci unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## Tencent/WeKnora, vxc-readthrough

Commit `c3786353b79b0541ebd5c37b40b6fbd905053ef6`, verdict **known**, 5156 findings matched exactly.

Largest differences (class/linter: count):

- known/revive: 29

Samples:

- known: `internal/application/service/agent_service.go:37:7` revive: golangci-lint "var-naming: don't use ALL_CAPS in Go names; use CamelCase" at 37:7, vxlint "expor...
- known: `internal/types/chat_manage.go:397:2` revive: golangci-lint "var-naming: don't use ALL_CAPS in Go names; use CamelCase" at 397:2, vxlint "exported: exported ...
- known: `internal/im/dingtalk/adapter.go:85:41` revive: golangci-lint "unused-parameter: parameter 'c' seems to be unused, consider removing or renaming it as _" at ...

## Tencent/WeKnora, vxc-migrate

Commit `c3786353b79b0541ebd5c37b40b6fbd905053ef6`, verdict **known**, 5156 findings matched exactly.

Largest differences (class/linter: count):

- known/revive: 29

Samples:

- known: `internal/application/service/agent_service.go:37:7` revive: golangci-lint "var-naming: don't use ALL_CAPS in Go names; use CamelCase" at 37:7, vxlint "expor...
- known: `internal/types/chat_manage.go:397:2` revive: golangci-lint "var-naming: don't use ALL_CAPS in Go names; use CamelCase" at 397:2, vxlint "exported: exported ...
- known: `internal/im/dingtalk/adapter.go:85:41` revive: golangci-lint "unused-parameter: parameter 'c' seems to be unused, consider removing or renaming it as _" at ...

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: gofumpt unsupported: formatter: delegated to golangci-lint, which reports unformatted files; vxfmt formats with it
- golangci-lint run reports 68 unformatted files as findings; with vxc.yml the formatters move to fmt: and vxlint reports none (the fmt comparison covers them)

## seaweedfs/seaweedfs, vxc-readthrough

Commit `4cf028f6833763d56e25aa0c41daf60793c376f7`, verdict **identical**, 1 findings matched exactly.

## seaweedfs/seaweedfs, vxc-migrate

Commit `4cf028f6833763d56e25aa0c41daf60793c376f7`, verdict **identical**, 1 findings matched exactly.

## Infra-failed on GitHub-hosted runners

These repositories gave no verdict on a runner (no false verdict is recorded for them):

- pingcap/tidb: environment, the job left no status.json (cancelled, or the runner was lost)
- hashicorp/vault: environment, the job left no status.json (cancelled, or the runner was lost)
- k3s-io/k3s: environment, the job left no status.json (cancelled, or the runner was lost)
- cockroachdb/cockroach: environment, the job left no status.json (cancelled, or the runner was lost)
- netbirdio/netbird: environment, the job left no status.json (cancelled, or the runner was lost)
- prometheus/prometheus: environment, the job left no status.json (cancelled, or the runner was lost)
- rclone/rclone: environment, the job left no status.json (cancelled, or the runner was lost)
- charmbracelet/bubbletea: environment, the job left no status.json (cancelled, or the runner was lost)
- authelia/authelia: environment, the job left no status.json (cancelled, or the runner was lost)
- go-playground/validator: environment, the job left no status.json (cancelled, or the runner was lost)
- jesseduffield/lazydocker: environment, the job left no status.json (cancelled, or the runner was lost)
- TheAlgorithms/Go: environment, the job left no status.json (cancelled, or the runner was lost)
- robertkrimen/otto: environment, the job left no status.json (cancelled, or the runner was lost)
- 99designs/aws-vault: environment, the job left no status.json (cancelled, or the runner was lost)
- segmentio/kafka-go: environment, the job left no status.json (cancelled, or the runner was lost)
- avelino/awesome-go: environment, the job left no status.json (cancelled, or the runner was lost)
- ollama/ollama: environment, the job left no status.json (cancelled, or the runner was lost)
- fatedier/frp: environment, the job left no status.json (cancelled, or the runner was lost)
- syncthing/syncthing: environment, the job left no status.json (cancelled, or the runner was lost)
- gin-gonic/gin: environment, the job left no status.json (cancelled, or the runner was lost)
- junegunn/fzf: environment, the job left no status.json (cancelled, or the runner was lost)
- jesseduffield/lazygit: environment, the job left no status.json (cancelled, or the runner was lost)
- caddyserver/caddy: environment, the job left no status.json (cancelled, or the runner was lost)
- nektos/act: environment, the job left no status.json (cancelled, or the runner was lost)
- traefik/traefik: environment, the job left no status.json (cancelled, or the runner was lost)
- usememos/memos: environment, the job left no status.json (cancelled, or the runner was lost)
- FiloSottile/mkcert: environment, the job left no status.json (cancelled, or the runner was lost)
- alibaba/open-code-review: environment, the job left no status.json (cancelled, or the runner was lost)
- wagoodman/dive: environment, the job left no status.json (cancelled, or the runner was lost)
- etcd-io/etcd: environment, the job left no status.json (cancelled, or the runner was lost)
- QuantumNous/new-api: environment, the job left no status.json (cancelled, or the runner was lost)
- MHSanaei/3x-ui: environment, the job left no status.json (cancelled, or the runner was lost)
- AlistGo/alist: environment, the job left no status.json (cancelled, or the runner was lost)
- hashicorp/terraform: environment, the job left no status.json (cancelled, or the runner was lost)
- gogs/gogs: environment, the job left no status.json (cancelled, or the runner was lost)
- cli/cli: environment, the job left no status.json (cancelled, or the runner was lost)
- v2ray/v2ray-core: environment, the job left no status.json (cancelled, or the runner was lost)
- juanfont/headscale: environment, the job left no status.json (cancelled, or the runner was lost)
- danielmiessler/Fabric: environment, the job left no status.json (cancelled, or the runner was lost)
- XTLS/Xray-core: environment, the job left no status.json (cancelled, or the runner was lost)
- schollz/croc: environment, the job left no status.json (cancelled, or the runner was lost)
- gofiber/fiber: environment, the job left no status.json (cancelled, or the runner was lost)
- SagerNet/sing-box: environment, the job left no status.json (cancelled, or the runner was lost)
- evanw/esbuild: environment, the job left no status.json (cancelled, or the runner was lost)
- go-gorm/gorm: environment, the job left no status.json (cancelled, or the runner was lost)
- aquasecurity/trivy: environment, the job left no status.json (cancelled, or the runner was lost)
- The-Vibe-Company/quivr: environment, the job left no status.json (cancelled, or the runner was lost)
- docker/compose: environment, the job left no status.json (cancelled, or the runner was lost)
- istio/istio: environment, the job left no status.json (cancelled, or the runner was lost)
- glanceapp/glance: environment, the job left no status.json (cancelled, or the runner was lost)
- IceWhaleTech/CasaOS: environment, the job left no status.json (cancelled, or the runner was lost)
- 1Panel-dev/1Panel: environment, the job left no status.json (cancelled, or the runner was lost)
- restic/restic: environment, the job left no status.json (cancelled, or the runner was lost)
- wailsapp/wails: environment, the job left no status.json (cancelled, or the runner was lost)
- binwiederhier/ntfy: environment, the job left no status.json (cancelled, or the runner was lost)
- derailed/k9s: environment, the job left no status.json (cancelled, or the runner was lost)
- vxcontrol/pentagi: environment, the job left no status.json (cancelled, or the runner was lost)
- v2fly/v2ray-core: environment, the job left no status.json (cancelled, or the runner was lost)
- github/github-mcp-server: environment, the job left no status.json (cancelled, or the runner was lost)
- ehang-io/nps: environment, the job left no status.json (cancelled, or the runner was lost)
- halfrost/LeetCode-Go: environment, the job left no status.json (cancelled, or the runner was lost)
- zeromicro/go-zero: environment, the job left no status.json (cancelled, or the runner was lost)
- podman-container-tools/podman: environment, the job left no status.json (cancelled, or the runner was lost)
- projectdiscovery/nuclei: environment, the job left no status.json (cancelled, or the runner was lost)
- labstack/echo: environment, the job left no status.json (cancelled, or the runner was lost)
- beego/beego: environment, the job left no status.json (cancelled, or the runner was lost)
- grafana/k6: environment, the job left no status.json (cancelled, or the runner was lost)
- kubernetes/minikube: environment, the job left no status.json (cancelled, or the runner was lost)
- iawia002/lux: environment, the job left no status.json (cancelled, or the runner was lost)
- abiosoft/colima: environment, the job left no status.json (cancelled, or the runner was lost)
- gitleaks/gitleaks: environment, the job left no status.json (cancelled, or the runner was lost)
- opentofu/opentofu: environment, the job left no status.json (cancelled, or the runner was lost)
- chubin/wttr.in: environment, the job left no status.json (cancelled, or the runner was lost)
- spf13/viper: environment, the job left no status.json (cancelled, or the runner was lost)
- helm/helm: environment, the job left no status.json (cancelled, or the runner was lost)
- XIU2/CloudflareSpeedTest: environment, the job left no status.json (cancelled, or the runner was lost)
- sipeed/picoclaw: environment, the job left no status.json (cancelled, or the runner was lost)
- hashicorp/consul: environment, the job left no status.json (cancelled, or the runner was lost)
- micro-editor/micro: environment, the job left no status.json (cancelled, or the runner was lost)
- goharbor/harbor: environment, the job left no status.json (cancelled, or the runner was lost)

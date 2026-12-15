# Acceptance run 2026-11-29-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept -- -only photoprism/photoprism,segmentio/kafka-go,FiloSottile/mkcert,v2ray/v2ray-core,evanw/esbuild,v2fly/v2ray-core,halfrost/LeetCode-Go,podman-container-tools/podman,beego/beego`. Go: go1.27.3.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown) | `4c3d751538401771362f3b9ae0be09346b550007bbf21ee473cfa9f1a6a585fb` |
| vxc | vxc (devel) (commit 48f4fc43f414edfcc0716ca4fd73514d9e805fb1) | `c20ee615a5ddad5536013f64a674a09fa96e7f63280c0edf3039a89cbd751908` |
| vxlint | vxlint (devel) (commit 48f4fc43f414edfcc0716ca4fd73514d9e805fb1) | `c5531da1bcd7e2a981d49e69d6e9f70f27c43eeb7296412ab5162a772a6525f4` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), gci v0.14.0 with the toolchain's standard packages, golines (github... | `932b0f43c21b15310f2c51958b48c45591aee3b30bf796072777a008888c69db` |

Repositories: 9 run, 0 excluded. Verdicts: different 4, identical 14. Differences: known 16, missing-linter 1, message 2, extra-finding 8, missing-finding 1.

| vxc path | identical | different | failed |
| --- | ---: | ---: | ---: |
| vxc-readthrough | 7 | 2 | 0 |
| vxc-migrate | 7 | 2 | 0 |

Failed: a side of the comparison failed (a step did not run, exited with an error, or left no output), so it is never identical; it is counted apart from different.

## Causes across repositories

Every difference that is not known, grouped by the first line of `accept/causes.jsonl` that matches it, or by class, linter and check when none does (`auto/...`), ranked by the repositories it hits. 1 causes; the first 1:

| # | Cause | Issue | Repos | readthrough / migrate | Differences | Example |
| ---: | --- | --- | ---: | --- | ---: | --- |
| 1 | `typecheck-unloadable`: a package does not load at the pinned commit (embed pattern of a build output, cgo header, generated package missing): golangci-lint reports a typecheck find... | [#1083](https://github.com/versatile-sh/vxc/issues/1083) | 2 | 2 / 2 | 12 | photoprism/photoprism (vxc-readthrough): `internal/thumb/filter.go:4:2` typecheck (golangci only): "could not import github.com/davidbyttow/govips/v2/vips (-... |

## Repositories

| Repository | Stars | Config | Go files | vxc path | Verdict | Matched | golangci-lint | vxlint | Differences | fmt files (gl / vx) | lint wall s (gl / vx) | lint CPU s (gl / vx) | peak RSS MiB (gl / vx) |
| --- | ---: | --- | ---: | --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-readthrough | identical | 44 | 52 | 44 | known 8 | 6 / no fmt step (formatter findings 4 / 4) | 18.1 / 2.8 | 61.6 / 9.3 | 532 / 501 |
| segmentio/kafka-go | 8644 | v1 | 269 | vxc-migrate | identical | 44 | 52 | 44 | known 8 | 6 / 6 | 18.1 / 1.6 | 61.6 / 5.1 | 532 / 577 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-readthrough | identical | 18 | 18 | 18 | none | 0 / no fmt step (formatter findings 0 / 0) | 8.0 / 1.4 | 26.1 / 3.8 | 402 / 424 |
| FiloSottile/mkcert | 59940 | none | 7 | vxc-migrate | identical | 18 | 18 | 18 | none | 0 / 0 | 8.0 / 0.1 | 26.1 / 0.2 | 402 / 94 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-readthrough | identical | 606 | 606 | 606 | none | 130 / no fmt step (formatter findings 0 / 0) | 39.3 / 5.9 | 135.7 / 17.3 | 604 / 525 |
| v2ray/v2ray-core | 46909 | none | 643 | vxc-migrate | identical | 606 | 606 | 606 | none | 130 / 130 | 39.3 / 2.9 | 135.7 / 7.4 | 604 / 447 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-readthrough | different | 0 | 1 | 3 | extra-finding 3, missing-finding 1 | 0 / no fmt step (formatter findings 0 / 0) | 102.7 / 53.1 | 314.3 / 106.8 | 1241 / 2778 |
| photoprism/photoprism | 40484 | v2 | 3204 | vxc-migrate | different | 0 | 1 | 3 | missing-linter 1, extra-finding 3 | 0 / 0 | 102.7 / 15.3 | 314.3 / 52.2 | 1241 / 2756 |
| evanw/esbuild | 40195 | none | 157 | vxc-readthrough | identical | 151 | 151 | 151 | none | 1 / no fmt step (formatter findings 0 / 0) | 23.1 / 3.4 | 77.8 / 9.9 | 727 / 666 |
| evanw/esbuild | 40195 | none | 157 | vxc-migrate | identical | 151 | 151 | 151 | none | 1 / 1 | 23.1 / 1.3 | 77.8 / 4.1 | 727 / 514 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-readthrough | identical | 1098 | 1098 | 1098 | none | 1 / no fmt step (formatter findings 0 / 0) | 74.5 / 17.7 | 270.9 / 59.6 | 1626 / 1923 |
| v2fly/v2ray-core | 34814 | none | 1301 | vxc-migrate | identical | 1098 | 1098 | 1098 | none | 1 / 1 | 74.5 / 11.7 | 270.9 / 41.4 | 1626 / 860 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-readthrough | identical | 274 | 274 | 274 | none | 0 / no fmt step (formatter findings 0 / 0) | 33.0 / 3.7 | 112.4 / 10.6 | 585 / 510 |
| halfrost/LeetCode-Go | 33804 | none | 1642 | vxc-migrate | identical | 274 | 274 | 274 | none | 0 / 0 | 33.0 / 2.1 | 112.4 / 5.2 | 585 / 263 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-readthrough | different | 0 | 1 | 2 | message 1, extra-finding 1 | 0 / no fmt step (formatter findings 0 / 0) | 111.7 / 130.5 | 331.4 / 326.4 | 935 / 870 |
| podman-container-tools/podman | 33411 | v2 | 1532 | vxc-migrate | different | 0 | 1 | 2 | message 1, extra-finding 1 | 0 / 0 | 111.7 / 121.5 | 331.4 / 271.3 | 935 / 832 |
| beego/beego | 32429 | none | 363 | vxc-readthrough | identical | 710 | 710 | 710 | none | 0 / no fmt step (formatter findings 0 / 0) | 93.0 / 43.0 | 273.9 / 64.5 | 881 / 1012 |
| beego/beego | 32429 | none | 363 | vxc-migrate | identical | 710 | 710 | 710 | none | 0 / 0 | 93.0 / 1.6 | 273.9 / 4.5 | 881 / 577 |

Timings are one run each on a shared machine with warm caches where an earlier run left them: read them as orders of magnitude, not as a benchmark.

## segmentio/kafka-go, vxc-readthrough

Commit `2e0b3968aa51b16beb4e221876499a6ff816cd91`, verdict **identical**, 44 findings matched exactly.

Largest differences (class/linter: count):

- known/staticcheck: 8

Samples:

- known: `builder_test.go:233:6` staticcheck (golangci only): "QF1008: could remove embedded field \"writeBuffer\" from selector"
- known: `describegroups.go:220:14` staticcheck (golangci only): "ST1005: error strings should not be capitalized"
- known: `describegroups.go:278:14` staticcheck (golangci only): "ST1005: error strings should not be capitalized"

## segmentio/kafka-go, vxc-migrate

Commit `2e0b3968aa51b16beb4e221876499a6ff816cd91`, verdict **identical**, 44 findings matched exactly.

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

## FiloSottile/mkcert, vxc-readthrough

Commit `1c1dc4ed27ed5936046b6398d39cab4d657a2d8e`, verdict **identical**, 18 findings matched exactly.

## FiloSottile/mkcert, vxc-migrate

Commit `1c1dc4ed27ed5936046b6398d39cab4d657a2d8e`, verdict **identical**, 18 findings matched exactly.

## v2ray/v2ray-core, vxc-readthrough

Commit `d80440f3d57b45c829dbf513306f7adf9a0f3f76`, verdict **identical**, 606 findings matched exactly.

## v2ray/v2ray-core, vxc-migrate

Commit `d80440f3d57b45c829dbf513306f7adf9a0f3f76`, verdict **identical**, 606 findings matched exactly.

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

## evanw/esbuild, vxc-readthrough

Commit `f6058f8364fe7ab91ca57a83e02577ed74c9cae4`, verdict **identical**, 151 findings matched exactly.

## evanw/esbuild, vxc-migrate

Commit `f6058f8364fe7ab91ca57a83e02577ed74c9cae4`, verdict **identical**, 151 findings matched exactly.

## v2fly/v2ray-core, vxc-readthrough

Commit `1a3ef0d307ce17fddafda88be5f24cc8c4d1c009`, verdict **identical**, 1098 findings matched exactly.

## v2fly/v2ray-core, vxc-migrate

Commit `1a3ef0d307ce17fddafda88be5f24cc8c4d1c009`, verdict **identical**, 1098 findings matched exactly.

## halfrost/LeetCode-Go, vxc-readthrough

Commit `1dde49c8ab37a08f21a4fb249d7bd90af4a9c58e`, verdict **identical**, 274 findings matched exactly.

## halfrost/LeetCode-Go, vxc-migrate

Commit `1dde49c8ab37a08f21a4fb249d7bd90af4a9c58e`, verdict **identical**, 274 findings matched exactly.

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

## beego/beego, vxc-readthrough

Commit `939cfde380bb9f15844ad633b84f037f7da21584`, verdict **identical**, 710 findings matched exactly.

## beego/beego, vxc-migrate

Commit `939cfde380bb9f15844ad633b84f037f7da21584`, verdict **identical**, 710 findings matched exactly.

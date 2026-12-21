# Acceptance run 2026-12-21-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept -- -only pingcap/tidb`. Go: go1.27.5.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.16.0 built with go1.27.5 from (unknown, modified: ?, mod sum: "h1:Er6YTUyprObczJMwYGBKo1VGQQL8SkVxeDUWCXrGnl8=") on (unknown) | `5a3bb10bc4d42f7632e93688e04fceff6618a89baae95f54031c6843fce624e0` |
| vxc | vxc (devel) (commit 5a18f8eb1133d3beb6604128d19962f20af8a7eb) | `16b685c7271656aa71620da130cff0b30504377eebab7c7be407b4c002f78f17` |
| vxlint | vxlint (devel) (commit 5a18f8eb1133d3beb6604128d19962f20af8a7eb) | `8debe246693ab542dd604714f2716f859c6b629f9eabcf83d0f50a3e44baa043` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), swaggo (github.com/golangci/swaggoswag 77f2aca3143e), gci v0.14.0 w... | `bb9dfc45fb2ebfcd3c722f1d595794964d35b00ef32d4e5f17c8cfb79fc2cf4e` |

Repositories: 1 run, 0 excluded. Verdicts: different 2. Differences: missing-linter 1, extra-finding 2, missing-finding 1.

| vxc path | identical | known | different | failed |
| --- | ---: | ---: | ---: | ---: |
| vxc-readthrough | 0 | 0 | 1 | 0 |
| vxc-migrate | 0 | 0 | 1 | 0 |

Failed: a side of the comparison failed (a step did not run, exited with an error, or left no output), so it is never identical; it is counted apart from different. Known: every difference is a known one or an accepted cause (accept/causes.jsonl), including the same failure on both sides.

## Causes across repositories

Every difference that is not known, grouped by the first line of `accept/causes.jsonl` that matches it, or by class, linter and check when none does (`auto/...`), ranked by the repositories it hits. 1 causes; the first 1:

| # | Cause | Issue | Repos | readthrough / migrate | Differences | Example |
| ---: | --- | --- | ---: | --- | ---: | --- |
| 1 | `typecheck-unloadable`: a package does not load at the pinned commit (embed pattern of a build output, cgo header, generated package missing): the two tools report different typeche... | [#](https://github.com/versatile-sh/vxc/issues/) | 1 | 1 / 1 | 4 | pingcap/tidb (vxc-readthrough): `pkg/util/tls/tls.go:1:0` typecheck (golangci only): ": mkdir $ACCEPT_CACHE/tmp/pingcap__tidb/go-build... |

## Repositories

| Repository | Stars | Config | Go files | vxc path | Verdict | Matched | golangci-lint | vxlint | Differences | fmt files (gl / vx) | lint wall s (gl / vx) | lint CPU s (gl / vx) | peak RSS MiB (gl / vx) |
| --- | ---: | --- | ---: | --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| pingcap/tidb | 40782 | v2 | 4615 | vxc-readthrough | different (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | extra-finding 1, missing-finding 1 | 15 / no fmt step (formatter findings 0 / 0) | 4035.4 / 226.3 | 14735.3 / 729.8 | 3135 / 6576 |
| pingcap/tidb | 40782 | v2 | 4615 | vxc-migrate | different (typecheck 1 / 1, no benchmark) | 0 | 1 | 1 | missing-linter 1, extra-finding 1 | 15 / 15 | 4035.4 / 217.4 | 14735.3 / 697.7 | 3135 / 6320 |

Timings are one run each on a shared machine with warm caches where an earlier run left them: read them as orders of magnitude, not as a benchmark.

## pingcap/tidb, vxc-readthrough

Commit `727915525b98b6fabf74f4455f451cee299f4a75`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- missing-finding/typecheck: 1

Samples:

- missing-finding: `pkg/util/tls/tls.go:1:0` typecheck (golangci only): ": mkdir $ACCEPT_CACHE/tmp/pingcap__tidb/go-build1397733835/b9605/: no space left...
- extra-finding: `pkg/mvservice/backpressure.go:1:0` typecheck (vxc-readthrough only): ": # github.com/pingcap/tidb/pkg/mvservice [github.com/pingcap/tidb/pkg/mvservice.test]...

## pingcap/tidb, vxc-migrate

Commit `727915525b98b6fabf74f4455f451cee299f4a75`, verdict **different**, 0 findings matched exactly.

Largest differences (class/linter: count):

- extra-finding/typecheck: 1
- missing-linter/typecheck: 1

Samples:

- missing-linter: `pkg/util/tls/tls.go:1:0` typecheck (golangci only): ": mkdir $ACCEPT_CACHE/tmp/pingcap__tidb/go-build1397733835/b9605/: no space left...
- extra-finding: `pkg/mvservice/backpressure.go:1:0` typecheck (vxc-migrate only): ": # github.com/pingcap/tidb/pkg/mvservice [github.com/pingcap/tidb/pkg/mvservice.test]\npk...

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...
- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## golangci-lint reuse

Accounted for 1 of 1 planned repositories. Would reuse 0 of 1 golangci-lint sides in shadow checks. 0 would give a different result. Reused 0, verified 0, audited 0, verification errors 0.

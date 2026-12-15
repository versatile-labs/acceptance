# Acceptance run 2026-11-29-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept -- -only junegunn/fzf,spf13/cobra,labstack/echo`. Go: go1.27.3.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown) | `4c3d751538401771362f3b9ae0be09346b550007bbf21ee473cfa9f1a6a585fb` |
| vxc | vxc (devel) (commit 9211744cd3f42cceb73f814e239d759cac89fadd) | `c7b93ee8823c795061b95735edd46cf9a83aa87d9001b72b3bb9857cc27613c6` |
| vxlint | vxlint (devel) (commit 9211744cd3f42cceb73f814e239d759cac89fadd) | `1dcb17d32b8a20523511046c8576a754b4b1d1ba3a329c7c2403f3ecc8de0e29` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), gci v0.14.0 with the toolchain's standard packages, golines (github... | `f8db5e23c19dde1d75aa5b563a6a857dcc4c85617e7450fbc6404478669ca603` |

Repositories: 3 run, 0 excluded. Verdicts: identical 6. Differences: none.

| vxc path | identical | different | failed |
| --- | ---: | ---: | ---: |
| vxc-readthrough | 3 | 0 | 0 |
| vxc-migrate | 3 | 0 | 0 |

Failed: a side of the comparison failed (a step did not run, exited with an error, or left no output), so it is never identical; it is counted apart from different.

## Repositories

| Repository | Stars | Config | Go files | vxc path | Verdict | Matched | golangci-lint | vxlint | Differences | fmt files (gl / vx) | lint wall s (gl / vx) | lint CPU s (gl / vx) | peak RSS MiB (gl / vx) |
| --- | ---: | --- | ---: | --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| junegunn/fzf | 84522 | none | 91 | vxc-readthrough | identical | 132 | 132 | 132 | none | 0 / no fmt step (formatter findings 0 / 0) | 10.0 / 1.8 | 33.6 / 4.7 | 381 / 427 |
| junegunn/fzf | 84522 | none | 91 | vxc-migrate | identical | 132 | 132 | 132 | none | 0 / 0 | 10.0 / 0.7 | 33.6 / 1.7 | 381 / 332 |
| spf13/cobra | 44859 | v2 | 36 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 10.2 / 2.1 | 32.1 / 5.8 | 379 / 359 |
| spf13/cobra | 44859 | v2 | 36 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 10.2 / 1.3 | 32.1 / 3.3 | 379 / 376 |
| labstack/echo | 32849 | v2 | 115 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 16.4 / 2.1 | 52.0 / 5.9 | 470 / 515 |
| labstack/echo | 32849 | v2 | 115 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 16.4 / 0.5 | 52.0 / 1.4 | 470 / 311 |

Timings are one run each on a shared machine with warm caches where an earlier run left them: read them as orders of magnitude, not as a benchmark.

## junegunn/fzf, vxc-readthrough

Commit `ed173e71e44b2a5fa6264ecf232a153dee6994d0`, verdict **identical**, 132 findings matched exactly.

## junegunn/fzf, vxc-migrate

Commit `ed173e71e44b2a5fa6264ecf232a153dee6994d0`, verdict **identical**, 132 findings matched exactly.

## spf13/cobra, vxc-readthrough

Commit `adbc8813901bba65827259daa8e22ff94ec1f30e`, verdict **identical**, 0 findings matched exactly.

## spf13/cobra, vxc-migrate

Commit `adbc8813901bba65827259daa8e22ff94ec1f30e`, verdict **identical**, 0 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint
- vxlint migrate: goimports unsupported: formatter: vxc lint runs it natively through vxfmt; vxlint alone delegates it to golangci-lint

## labstack/echo, vxc-readthrough

Commit `59aacddc4a13904b8a80a76f1ec838c495b5feca`, verdict **identical**, 1 findings matched exactly.

## labstack/echo, vxc-migrate

Commit `59aacddc4a13904b8a80a76f1ec838c495b5feca`, verdict **identical**, 1 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

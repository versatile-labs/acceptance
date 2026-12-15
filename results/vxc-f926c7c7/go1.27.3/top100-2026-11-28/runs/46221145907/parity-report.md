# Acceptance run 2026-11-29-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept -- -only junegunn/fzf,spf13/cobra,labstack/echo`. Go: go1.27.3.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.15.0 built with go1.27.3 from (unknown, modified: ?, mod sum: "h1:w94zf8HAYI7hm3164kwKsvZRuqXvY+YxeFoTbu1OLg8=") on (unknown) | `4c3d751538401771362f3b9ae0be09346b550007bbf21ee473cfa9f1a6a585fb` |
| vxc | vxc (devel) (commit f926c7c77856d9f9be852e51e686076db31cf018) | `94974bc64b610fd18b054773d423bb3a18d893536b5414241555b6af8d21ceda` |
| vxlint | vxlint (devel) (commit f926c7c77856d9f9be852e51e686076db31cf018) | `a6a2d510e4a91f0fd126a78dd392f6135110b5c5cc605631eee7115982e82a52` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), gci v0.14.0 with the toolchain's standard packages, golines (github... | `7d7367c1f655d9a2e11528528b5b35da4b82a458f6c5ce981d0f97472646b34c` |

Repositories: 3 run, 0 excluded. Verdicts: identical 6. Differences: none.

| vxc path | identical | different | failed |
| --- | ---: | ---: | ---: |
| vxc-readthrough | 3 | 0 | 0 |
| vxc-migrate | 3 | 0 | 0 |

Failed: a side of the comparison failed (a step did not run, exited with an error, or left no output), so it is never identical; it is counted apart from different.

## Repositories

| Repository | Stars | Config | Go files | vxc path | Verdict | Matched | golangci-lint | vxlint | Differences | fmt files (gl / vx) | lint wall s (gl / vx) | lint CPU s (gl / vx) | peak RSS MiB (gl / vx) |
| --- | ---: | --- | ---: | --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| junegunn/fzf | 84522 | none | 91 | vxc-readthrough | identical | 132 | 132 | 132 | none | 0 / no fmt step (formatter findings 0 / 0) | 12.4 / 2.2 | 40.6 / 6.1 | 401 / 430 |
| junegunn/fzf | 84522 | none | 91 | vxc-migrate | identical | 132 | 132 | 132 | none | 0 / 0 | 12.4 / 0.8 | 40.6 / 2.0 | 401 / 333 |
| spf13/cobra | 44859 | v2 | 36 | vxc-readthrough | identical | 0 | 0 | 0 | none | 0 / no fmt step (formatter findings 0 / 0) | 14.6 / 2.9 | 46.7 / 8.1 | 289 / 371 |
| spf13/cobra | 44859 | v2 | 36 | vxc-migrate | identical | 0 | 0 | 0 | none | 0 / 0 | 14.6 / 1.9 | 46.7 / 4.6 | 289 / 431 |
| labstack/echo | 32849 | v2 | 115 | vxc-readthrough | identical | 1 | 1 | 1 | none | 1 / no fmt step (formatter findings 0 / 0) | 20.2 / 3.1 | 64.8 / 7.4 | 488 / 499 |
| labstack/echo | 32849 | v2 | 115 | vxc-migrate | identical | 1 | 1 | 1 | none | 1 / 1 | 20.2 / 0.8 | 64.8 / 1.9 | 488 / 323 |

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

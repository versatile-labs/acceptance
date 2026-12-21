# Acceptance run 2026-12-21-gha

golangci-lint and vxc on the same pinned commits of the repositories in `accept/repos.jsonl`. Schema of the data: `accept/schema/summary.schema.json`; how to read it and rerun it: `accept/README.md`.

Command: `mise run accept -- -only kubernetes/kubernetes,moby/moby,tailscale/tailscale,gohugoio/hugo,github/github-mcp-server`. Go: go1.27.5.

| Tool | Version | sha256 |
| --- | --- | --- |
| golangci-lint | golangci-lint has version 2.16.0 built with go1.27.5 from (unknown, modified: ?, mod sum: "h1:Er6YTUyprObczJMwYGBKo1VGQQL8SkVxeDUWCXrGnl8=") on (unknown) | `5a3bb10bc4d42f7632e93688e04fceff6618a89baae95f54031c6843fce624e0` |
| vxc | vxc (devel) (commit eca62ad35e3dd7a0a3c2796123058d33f0f75b1e) | `cb38b5479cc8414c337b037412b7647fabc437d8ce7b0371068bc33c752ed54c` |
| vxlint | vxlint (devel) (commit eca62ad35e3dd7a0a3c2796123058d33f0f75b1e) | `8a576b3f09483da81e187d4876cd70083dc8f9c5a35048346decfd73df53482b` |
| vxfmt | vxfmt 0.2.0-dev (go1.27.3 gofmt, gofumpt v0.12.0, goimports (golang.org/x/tools v0.53.0), swaggo (github.com/golangci/swaggoswag 77f2aca3143e), gci v0.14.0 w... | `b27f672f4a2647cad84cec0d1db76a0f421a4a2bf13e8586d36d9c0c41c85eb9` |

Repositories: 5 run, 0 excluded. Verdicts: identical 10. Differences: none.

| vxc path | identical | known | different | failed |
| --- | ---: | ---: | ---: | ---: |
| vxc-readthrough | 5 | 0 | 0 | 0 |
| vxc-migrate | 5 | 0 | 0 | 0 |

Failed: a side of the comparison failed (a step did not run, exited with an error, or left no output), so it is never identical; it is counted apart from different. Known: every difference is a known one or an accepted cause (accept/causes.jsonl), including the same failure on both sides.

## Repositories

| Repository | Stars | Config | Go files | vxc path | Verdict | Matched | golangci-lint | vxlint | Differences | fmt files (gl / vx) | lint wall s (gl / vx) | lint CPU s (gl / vx) | peak RSS MiB (gl / vx) |
| --- | ---: | --- | ---: | --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-readthrough | identical | 7025 | 7025 | 7025 | none | 4 / no fmt step (formatter findings 0 / 0) | 684.8 / 36.4 | 2480.7 / 119.5 | 6523 / 1679 |
| kubernetes/kubernetes | 129261 | none | 13980 | vxc-migrate | identical | 7025 | 7025 | 7025 | none | 4 / 4 | 684.8 / 30.6 | 2480.7 / 102.9 | 6523 / 1535 |
| gohugoio/hugo | 90579 | none | 916 | vxc-readthrough | identical | 993 | 993 | 993 | none | 0 / no fmt step (formatter findings 0 / 0) | 1054.5 / 23.2 | 3976.6 / 83.2 | 4116 / 748 |
| gohugoio/hugo | 90579 | none | 916 | vxc-migrate | identical | 993 | 993 | 993 | none | 0 / 0 | 1054.5 / 17.9 | 3976.6 / 66.0 | 4116 / 677 |
| moby/moby | 72316 | v2 | 2384 | vxc-readthrough | identical | 13 | 13 | 13 | none | 1 / no fmt step (formatter findings 0 / 0) | 229.5 / 27.8 | 809.1 / 94.2 | 4456 / 886 |
| moby/moby | 72316 | v2 | 2384 | vxc-migrate | identical | 13 | 13 | 13 | none | 1 / 1 | 229.5 / 26.8 | 809.1 / 91.0 | 4456 / 856 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-readthrough | identical | 56 | 56 | 56 | none | 13 / no fmt step (formatter findings 10 / 10) | 677.0 / 20.2 | 2434.2 / 67.7 | 3017 / 1112 |
| tailscale/tailscale | 39752 | v2 | 2686 | vxc-migrate | identical | 56 | 56 | 56 | none | 13 / 13 | 677.0 / 16.6 | 2434.2 / 55.1 | 3017 / 1045 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-readthrough | identical | 3 | 3 | 3 | none | 0 / no fmt step (formatter findings 0 / 0) | 73.8 / 8.4 | 242.2 / 26.0 | 1671 / 797 |
| github/github-mcp-server | 34809 | v2 | 340 | vxc-migrate | identical | 3 | 3 | 3 | none | 0 / 0 | 73.8 / 8.1 | 242.2 / 25.1 | 1671 / 726 |

Timings are one run each on a shared machine with warm caches where an earlier run left them: read them as orders of magnitude, not as a benchmark.

## kubernetes/kubernetes, vxc-readthrough

Commit `ce9710e510979a14cdbe27f70fd695cf5a703db7`, verdict **identical**, 7025 findings matched exactly.

## kubernetes/kubernetes, vxc-migrate

Commit `ce9710e510979a14cdbe27f70fd695cf5a703db7`, verdict **identical**, 7025 findings matched exactly.

## gohugoio/hugo, vxc-readthrough

Commit `37e1b7712ce641ca1e12d381be302a3ba4cb7cc6`, verdict **identical**, 993 findings matched exactly.

## gohugoio/hugo, vxc-migrate

Commit `37e1b7712ce641ca1e12d381be302a3ba4cb7cc6`, verdict **identical**, 993 findings matched exactly.

## moby/moby, vxc-readthrough

Commit `645f1c4c50c2d98934d5b099d65811f0f0e71129`, verdict **identical**, 13 findings matched exactly.

## moby/moby, vxc-migrate

Commit `645f1c4c50c2d98934d5b099d65811f0f0e71129`, verdict **identical**, 13 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: gofmt unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migration
- vxlint migrate: goimports unsupported: formatter: vxlint checks it through vxfmt when reading the original config. Use the fmt section of vxc.yml after migra...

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

## github/github-mcp-server, vxc-readthrough

Commit `1a3b6a7a9151343200f3566ac24ea5db29f7319e`, verdict **identical**, 3 findings matched exactly.

## github/github-mcp-server, vxc-migrate

Commit `1a3b6a7a9151343200f3566ac24ea5db29f7319e`, verdict **identical**, 3 findings matched exactly.

Configuration gaps reported by migrate:

- vxlint migrate: formatters.exclusions.generated unsupported: golangci-lint run does not apply it; vxfmt reads it for formatting

## golangci-lint reuse

Accounted for 5 of 5 planned repositories. Would reuse 0 of 5 golangci-lint sides in shadow checks. 0 would give a different result. Reused 0, verified 0, audited 0, verification errors 0.

# acceptance.yml: lint and format over the 90 forks

Runs `golangci-lint` v2.16.0 and `vxc lint` / `vxc fmt` over the 90 forked Go repositories in `versatile-labs` and compares them.

- Run: `gh workflow run acceptance.yml -R versatile-labs/acceptance -f repos='^(spf13|ollama)/' -f vxc_tag=vxc-72848924` (empty `repos` = all 90).
- The release `vxc-<shortsha>` supplies vxc, vxc-typed and SHA256SUMS. The prepare job supplies the [pinned golangci-lint binary](baselines.md#golangci-lint-binary) built with go1.27.5. Each job uses Go 1.27.5 with `GOTOOLCHAIN=auto` for every repository, so a go.mod that needs a newer Go gets the same toolchain for both tools. The vxfmt config is written beside the golangci-lint config. A config with no formatter gives fmt `N/A`; a config with a custom plugin gives `LIMIT` (known limit, not counted).
- Jobs run on GitHub-hosted runners since the repository became public (commit `e23d59e`, 2026-11-28). `scripts/runner-loop.sh` is from the earlier self-hosted setup (`[self-hosted, vxc-accept]`, a JIT config per job).
- Per-repo logic: `scripts/run-one.sh`; the report: `scripts/aggregate.sh` (every DIFF and ERROR listed).

See also: [vxaccept.yml](vxaccept.md) for parity of findings, [vxaccept-bench.yml](bench.md) for speed and memory, [platform smoke](platform-smoke.md).

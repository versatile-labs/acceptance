# acceptance

Private. Runs `golangci-lint` v2.15.0 and `vxc lint` / `vxc fmt` over the 90 forked Go repositories in `versatile-labs` and compares them.

- Run: `gh workflow run acceptance.yml -R versatile-labs/acceptance -f repos='^(spf13|ollama)/' -f vxc_tag=vxc-72848924` (empty `repos` = all 90).
- Tools come from the release `vxc-<shortsha>` (vxc, vxc-typed, golangci-lint built with go1.27.3, SHA256SUMS). Go 1.27.3 with `GOTOOLCHAIN=local` for every repository.
- Jobs run on `[self-hosted, vxc-accept]` ephemeral runners; `scripts/runner-loop.sh` mints a JIT config per job.
- Per-repo logic: `scripts/run-one.sh`; the report: `scripts/aggregate.sh` (every DIFF and ERROR listed).

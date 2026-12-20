<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-hero-dark.svg">
    <img src="docs/assets/banner-hero-light.svg" alt="acceptance: Does vxc match golangci-lint, and how much faster? Parity and fair speed on the most-starred Go repositories." width="100%">
  </picture>
</p>

<p align="center">
  <b><a href="#quick-start">Quick start</a></b> &nbsp;·&nbsp;
  <a href="#how-it-works">How it works</a> &nbsp;·&nbsp;
  <a href="#docs">Docs</a> &nbsp;·&nbsp;
  <a href="#development-and-tests">Development</a>
</p>

Compares vxc, a fast Go linter and formatter suite, with golangci-lint v2.16.0 (built with Go 1.27.5) on the most-starred Go repositories at pinned commits: do they find the same things, and how much faster and lighter is vxc.

<a id="what-it-is"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/section-what-it-is-dark.svg">
  <img src="docs/assets/section-what-it-is-light.svg" alt="What it is" width="100%">
</picture>

Three GitHub Actions workflows, fed by a vxc release and a pinned repository list. Every golangci-lint measurement is committed with its machine, so it can be reused and rerun instead of repeated.

| Workflow | Answers | Runs on | Details |
|---|---|---|---|
| `acceptance.yml` | Do lint and fmt agree over the 90 forks? | GitHub-hosted | [acceptance](docs/acceptance.md) |
| `vxaccept.yml` | Does vxc report the same findings? | GitHub-hosted | [vxaccept](docs/vxaccept.md) |
| `vxaccept-bench.yml` | How much faster and lighter, fairly measured? | GitHub-hosted | [bench](docs/bench.md) |
| `platform-smoke.yml` | Same output on macOS and arm64? | GitHub-hosted | [platform smoke](docs/platform-smoke.md) |

Inputs: a vxc release `vxaccept-<shortsha>` with the tools, and `accept/repos.jsonl` of vxc (surveyed 2026-11-28, vxc commit `9e1ed8f4`, 105 pinned repositories).

<a id="how-it-works"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/section-how-it-works-dark.svg">
  <img src="docs/assets/section-how-it-works-light.svg" alt="How it works" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/diagram-system-dark.svg">
  <img src="docs/assets/diagram-system-light.svg" alt="The system. A vxc release named vxaccept-shortsha supplies the tools and the repository list pins 105 repositories. Three workflows read both: acceptance lints and formats the 90 forks, vxaccept checks that vxc finds what golangci-lint finds, and vxaccept-bench measures speed and memory. The benchmark reads stored golangci-lint measurements from baselines, adds to them, and writes results. Both folders are committed in this repository." width="100%">
</picture>

1. A vxc commit is built into the release `vxaccept-<shortsha>` ([release](docs/vxaccept.md#release)).
2. `vxaccept.yml` compares golangci-lint and vxc findings ([parity](docs/vxaccept.md)). `reuse_golangci` defaults to `on` after run `49694977028` reported `ready: true`. It reuses only sides an earlier live run verified equal with the same producer and native fingerprint. By default, it audits 10% of eligible sides live. Choose `verify` or `off` per dispatch.
3. By default, `vxaccept-bench.yml` checks each repository's own config against parity before scheduling the waves. It measures cold, edit and noop runs with cgroup memory and A/A noise bands ([bench](docs/bench.md)).
4. Each bench job decides from the committed baselines of the same machine; the A/A repositories always measure both tools ([how](docs/baselines.md#how-a-bench-job-decides)):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/diagram-decision-dark.svg">
  <img src="docs/assets/diagram-decision-light.svg" alt="How a bench job decides. It looks up stored golangci-lint lines from the same machine. With three or more it measures only vxc and compares against their median. With fewer it measures both tools and adds new lines to the baseline. Both paths end in a result." width="100%">
</picture>

5. Each run pushes measurements to `data/<kind>-<run id>`. [`data-land.sh`](docs/baselines.md#how-the-runs-record-themselves) tests and merges them into `main` through pull requests. `rc.sh` calls it automatically. Results live in `results/` per vxc version. A result measured at a commit can be promoted to its release after docs-only changes. `results/HISTORY.md` compares versions against the same baseline.

<a id="quick-start"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/section-quick-start-dark.svg">
  <img src="docs/assets/section-quick-start-light.svg" alt="Quick start" width="100%">
</picture>

```sh
gh workflow run acceptance.yml -R versatile-labs/acceptance -f vxc_tag=vxc-72848924 -f repos='^(spf13|ollama)/'
gh workflow run vxaccept.yml -R versatile-labs/acceptance -f vxc_tag=vxaccept-<shortsha> -f repos='^(junegunn/fzf|gohugoio/hugo|spf13/cobra)$'
gh workflow run vxaccept-bench.yml -R versatile-labs/acceptance -f vxc_tag=vxaccept-<shortsha> -f repos='^(junegunn/fzf|gohugoio/hugo|spf13/cobra)$'
scripts/vxaccept/data-land.sh --dry-run
VXC_SRC=../vxc scripts/vxaccept/rc.sh <vxc commit> v0.5.0   # before a release: release, parity, bench
gh workflow run platform-smoke.yml -R versatile-labs/acceptance -f vxc_ref=<sha>
```

Wait for parity to finish before dispatching the bench. An empty `repos` selects all eligible repositories. Both selections must include all [sentinels](docs/bench.md#planning-the-waves), by default `gohugoio/hugo` and `spf13/cobra`. Every input of each workflow is in its page under [Docs](#docs).

<a id="docs"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/section-docs-dark.svg">
  <img src="docs/assets/section-docs-light.svg" alt="Docs" width="100%">
</picture>

| Page | Covers |
|---|---|
| [docs/acceptance.md](docs/acceptance.md) | `acceptance.yml`: lint and format over the 90 forks |
| [docs/vxaccept.md](docs/vxaccept.md) | `vxaccept.yml`: release, jobs, results, classes, when a job fails |
| [docs/bench.md](docs/bench.md) | `vxaccept-bench.yml`: fair speed and memory, staticcheck, go vet and revive presets |
| [docs/baselines.md](docs/baselines.md) | Committed baselines and results, per machine, and the scripts that use them |
| [docs/platform-smoke.md](docs/platform-smoke.md) | `platform-smoke.yml`: macOS and arm64 smoke |

<a id="development-and-tests"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/section-development-and-tests-dark.svg">
  <img src="docs/assets/section-development-and-tests-light.svg" alt="Development and tests" width="100%">
</picture>

```sh
python3 -m unittest discover -s scripts/vxaccept -p 'test_*.py'
```

The README images are generated: `cd docs/assets/src && npm ci && npm run check`.

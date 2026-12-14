# Committed baselines and results

Every golangci-lint measurement and every vxc result is committed here, with the run that produced it and the machine it ran on, so a stored measurement can be found, compared and rerun without depending on Actions artifacts (kept 30 days) or the Actions cache (evicted after 7 days unused).

Status: the data, the import, the lookup, the rerun and the promotion to a release are in place, and every `vxaccept` and `vxaccept-bench` run pushes its measurements to a `data/<kind>-<run id>` branch. The bench does not read the baselines yet; wiring it to measure only vxc when the same machine has enough stored lines is the next step (see [How a bench job will decide](#how-a-bench-job-will-decide)).

## Layout

```text
repo-sets/<name>.jsonl                                the repositories and their pinned commits
baselines/<tool>-<version>/<go>/<repo set>/
  BASELINE.json                                       tool, sha256, Go, repo set, the runs imported, findings provenance and conflicts
  timings/<owner>__<name>.jsonl                       one line per measurement (bench records, unchanged, plus machine.cloud and source)
  findings/<owner>__<name>.json.gz                    golangci-lint side output of vxaccept (Git LFS)
results/vxc-<version or short commit>/<go>/<repo set>/
  RESULT.json                                         vxc commit measured, release tag, Go, repo set, the runs imported, the promotion
  records.jsonl                                       the vxc bench lines
  parity.jsonl                                        one line per repository and run: class, verdicts, machine
  parity-comparisons.jsonl                            every vxaccept comparison, one per line, per run (counts, exits, time, memory, differences)
  reports/bench-<preset>-<run>.md, parity-<run>.md    the reports of each imported run
results/HISTORY.md                                    generated: every result, its parity classes and its runs
```

- `<go>` is the Go the runner installed (`go1.27.3`). A repository whose `go.mod` asks for a newer Go runs it through `GOTOOLCHAIN=auto`; each line records the Go it used.
- `<repo set>` is a file under `repo-sets/`. `top100-2026-11-28` is the list surveyed on 2026-11-28 (vxc commit `9e1ed8f4`, `accept/repos.jsonl`, 105 repositories); a line is imported only when its repository and commit are in a registered set.
- A vxc result is named by its version when the commit is tagged in `versatile-sh/vxc` (`vxc-v0.4.0`), otherwise by its short commit, until it is [promoted](#from-a-measured-commit-to-a-release).
- Reference timings stay one file per repository (about 30 KiB each): one file for all of golangci-lint would start at 2.2 MiB and grow by about 270 KiB per full run, past the size GitHub shows as a diff. vxc lines and comparisons are one file per result: they barely grow once a version is measured (about 700 KiB and 260 KiB).
- Standalone tools have their own folders: `staticcheck-2026.2.2`, `revive-v1.17.1`, `govet-go1.27.3`.

## The machine is inside every line

Each timing line keeps the whole machine the bench recorded: CPU model, vCPUs, RAM, kernel, image, runner label, `GOMAXPROCS`, plus `cloud` (azure or aws, read from the kernel). A comparison uses only lines of the same machine: **CPU model, vCPUs, RAM in whole GiB, cloud and `GOMAXPROCS`**. A run that lands on a machine with no lines adds them, so each file grows one reference per machine.

GitHub-hosted runners cannot be pinned to a CPU. The imported data has seven CPU models; every Intel Xeon 6975P-C runner was on AWS, the rest on Azure. For the same repository and workload, golangci-lint's cold time:

| Compared | Median difference | 90% within |
|---|---|---|
| Different CPUs | 49% | 64% |
| Same CPU, image and binary, one workflow run | 3.5% | 20% |
| Same CPU, image and binary, days apart | 2.7% | 13% |
| Paired in one job (vxc / golangci-lint ratio) | 3.1% | 12.5% |

The image version and the exact kernel are recorded but are not part of the machine key: the image changes weekly, and the data does not yet show whether that moves timings (two comparable cases). The sentinel of the next step answers it.

## Findings

golangci-lint's findings do not depend on the machine but do depend on the vxc acceptance harness that ran it: of eight repositories whose stored findings differ between runs, all eight differ in the harness hash (`inputs.harness`), none with the same harness. `BASELINE.json` keeps, per repository, the run and harness of the stored findings (`findings`) and every disagreeing run (`findingsConflicts`); the newest run wins. Reusing stored findings must match the harness hash.

## How a bench job will decide

1. Read the stored golangci-lint lines of this machine for the repository, preset and workload (`baseline_lookup.py`).
2. Three or more: measure only vxc against their median and spread.
3. Fewer: measure both in the job, as today, and add the lines.
4. Each run still measures one or two repositories in full as a sentinel; a stored median outside the noise band is dropped and remeasured.

## From a measured commit to a release

The data for a release is collected before the release: run the workflows on the vxc commit, update the docs and release notes there, tag, then promote:

```sh
scripts/vxaccept/result_promote.py results/vxc-<short commit>/go1.27.3/top100-2026-11-28 v0.5.0
```

It asks GitHub to compare the measured commit with the tag and refuses unless the tag descends from it and every changed file is under `docs/` or `changes/`, a `*.md`, or a `go.mod`, `go.sum` or `go.work` change whose every line names one of vxc's own modules (the release bumps them; `go.work` builds them from the local folders, so the code is the same). Anything else, a third-party dependency included, is refused, because the numbers would no longer describe the tag. The folder becomes `results/vxc-v0.5.0/…`, `RESULT.json` gains `release` (tag, its commit, the measured commit, the commits and files in between), later imports of that commit go to the release folder, and `HISTORY.md` shows the measured commit. Checked against v0.4.0: from its parent, 2 commits and 24 files, accepted.

## How the runs record themselves

The aggregate job of `vxaccept.yml` (checked out with LFS, so stored findings can be compared) and of `vxaccept-bench.yml` runs `scripts/vxaccept/data-branch.sh`: it imports the run, commits the change as `github-actions[bot]` to `data/parity-<run id>` or `data/bench-<run id>`, pushes it and writes the link to open the pull request in the run summary. The repository does not let Actions open pull requests ("Allow GitHub Actions to create and approve pull requests" is off), so a person opens it; turning that setting on would let the script open it too. An import the script refuses (a repository outside every registered repo set, a second binary for one tool version) leaves a warning and the run green. Two data branches that append to the same file can conflict; rerun the import on the newer one.

The run outputs are written to `run-out/` (the artifacts `vxaccept-results` and `vxbench-results` keep their content), so they never mix with the committed `results/`.

## golangci-lint binary

`scripts/vxaccept/golangci.sh` downloads the release asset [`golangci-lint-v2.15.0-go1.27.3`](https://github.com/versatile-labs/acceptance/releases/tag/golangci-lint-v2.15.0-go1.27.3) and uses it when its sha256 is the pinned `4c3d7515…` (the binary every stored line was measured with); otherwise it builds from source as before and warns when the build has another sha256.

## Why not the Actions cache

The Actions cache evicts entries unused for seven days, cannot be reviewed in a pull request, and a person cannot rerun what it holds. It may speed up steps that are not measured (module downloads before the timed runs), never hold the reference.

## Scripts

| Command | Does |
|---|---|
| `scripts/vxaccept/baseline_import.py --cache <dir> --bench-run <id> --parity-run <id>` | Downloads the runs' artifacts and appends them; idempotent (a run imported twice adds nothing). `--bench-dir`, `--parity-dir` and `--run-id` import a run already on disk. `--repo-set <name> <vxaccept tag>` registers a repository list from a release |
| `scripts/vxaccept/baseline_lookup.py <baseline folder> <owner/name> [--preset P] [--machine m.json]` | Median and spread per phase of the same-machine lines (default machine: this one); exit 3 when fewer than `--min` (3) |
| `scripts/vxaccept/result_promote.py <result folder> <tag> [--allow <glob>]` | Renames a result measured at a commit after its release, when only docs, release notes or vxc module versions changed in between |
| `scripts/vxaccept/data-branch.sh bench <dir>` or `parity <dir> <report>` | Used by the workflows: imports the run and pushes it to a data branch |
| `scripts/vxaccept/rerun.sh <baseline folder> <owner/name> [preset] [vxc tag]` | Dispatches `vxaccept-bench.yml` for that repository, then compares each new golangci-lint line with the stored lines of the machine it landed on (`MAX_DEVIATION`, default 0.13) |

The import used for the first data: bench runs 47851385722, 47907593179, 47916430849, 47983968215, 48100731112, 48572586290, 48573852560, 48573858593 and parity runs 47907560397, 47907626940, 47916049615, 47971548710, 47971560499, 48100708524.

## Git LFS

`*.gz` under `baselines/` and `results/` is stored in Git LFS (`.gitattributes`); today that is the golangci-lint findings, one file per repository, so one repository can be fetched alone. Only the aggregate job of `vxaccept.yml` checks out with LFS (about 1 MB); locally, `git lfs install` once and `git lfs pull --include='baselines/**'` fetches the findings. The `.jsonl` lines stay in Git, so a pull request that adds measurements shows them as a diff.

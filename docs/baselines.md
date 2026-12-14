# Committed baselines and results

Every golangci-lint measurement and every vxc result is committed here, with the run that produced it and the machine it ran on, so a stored measurement can be found, compared and rerun without depending on Actions artifacts (kept 30 days) or the Actions cache (evicted after 7 days unused).

Status: the data, the import, the lookup and the rerun are in place. The bench does not read the baselines yet; wiring it to measure only vxc when the same machine has enough stored lines is the next step (see [How a bench job will decide](#how-a-bench-job-will-decide)).

## Layout

```text
repo-sets/<name>.jsonl                                the repositories and their pinned commits
baselines/<tool>-<version>/<go>/<repo set>/
  BASELINE.json                                       tool, sha256, Go, repo set, the runs imported, findings provenance and conflicts
  timings/<owner>__<name>.jsonl                       one line per measurement (bench records, unchanged, plus machine.cloud and source)
  findings/<owner>__<name>.json.gz                    golangci-lint side output of vxaccept (Git LFS)
results/vxc-<version or short commit>/<go>/<repo set>/
  RESULT.json                                         vxc commit, release tag, Go, repo set, the runs imported
  records/<owner>__<name>.jsonl                       the vxc bench lines
  parity.jsonl                                        one line per repository and run: class, verdicts, machine
  parity/<owner>__<name>/comparison-*.json.gz         the vxaccept comparisons (Git LFS)
  reports/bench-<preset>-<run>.md, parity-<run>.md    the reports of each imported run
results/HISTORY.md                                    generated: every result, its parity classes and its runs
```

- `<go>` is the Go the runner installed (`go1.27.3`). A repository whose `go.mod` asks for a newer Go runs it through `GOTOOLCHAIN=auto`; each line records the Go it used.
- `<repo set>` is a file under `repo-sets/`. `top100-2026-11-28` is the list surveyed on 2026-11-28 (vxc commit `9e1ed8f4`, `accept/repos.jsonl`, 105 repositories); a line is imported only when its repository and commit are in a registered set.
- A vxc result is named by its version when the commit is tagged in `versatile-sh/vxc` (`vxc-v0.4.0`), otherwise by its short commit.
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

## Scripts

| Command | Does |
|---|---|
| `scripts/vxaccept/baseline_import.py --cache <dir> --bench-run <id> --parity-run <id>` | Downloads the runs' artifacts and appends them; idempotent (a run imported twice adds nothing). `--repo-set <name> <vxaccept tag>` registers a repository list from a release |
| `scripts/vxaccept/baseline_lookup.py <baseline folder> <owner/name> [--preset P] [--machine m.json]` | Median and spread per phase of the same-machine lines (default machine: this one); exit 3 when fewer than `--min` (3) |
| `scripts/vxaccept/rerun.sh <baseline folder> <owner/name> [preset] [vxc tag]` | Dispatches `vxaccept-bench.yml` for that repository, then compares each new golangci-lint line with the stored lines of the machine it landed on (`MAX_DEVIATION`, default 0.13) |

The import used for the first data: bench runs 47851385722, 47907593179, 47916430849, 47983968215, 48100731112, 48572586290, 48573852560, 48573858593 and parity runs 47907560397, 47907626940, 47916049615, 47971548710, 47971560499, 48100708524.

## Git LFS

`*.gz` under `baselines/` and `results/` is stored in Git LFS (`.gitattributes`). The workflows check out without LFS, so a job spends no LFS bandwidth; locally, `git lfs install` once and `git lfs pull --include='baselines/**'` fetches the findings. The `.jsonl` lines stay in Git, so a pull request that adds measurements shows them as a diff.

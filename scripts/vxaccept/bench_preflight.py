import argparse
from hashlib import sha256
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp


MODES = ("export", "no-export")


def optional_file(path, parse):
    lines = path.read_text().split() if path.is_file() else []
    return parse(lines[-1]) if lines else None


def seconds(text):
    return float(text.replace(",", "."))


def compare(repo, paths, exit_codes):
    records = {}
    outputs = {}
    for mode in MODES:
        work = paths[mode]
        out = work / "out"
        workload_path = out / "workload.json"
        edit_path = work / "edit-file"
        workload = workload_path.read_bytes() if workload_path.is_file() else None
        edit = edit_path.read_bytes() if edit_path.is_file() else None
        records[mode] = {
            "benchExitCode": exit_codes[mode],
            "goListExitCode": optional_file(out / "go-list.exit", int),
            "wallSeconds": optional_file(out / "go-list.seconds", seconds),
            "workloadSha256": sha256(workload).hexdigest() if workload is not None else None,
            "editFile": edit.decode(errors="replace").removesuffix("\n") if edit is not None else None,
        }
        outputs[mode] = (workload, edit)
    equal = (all(succeeded(records[mode]) for mode in MODES)
             and outputs["export"] == outputs["no-export"])
    return {"repo": repo, **records, "equal": equal}


def succeeded(result):
    return (result["benchExitCode"] == 0 and result["goListExitCode"] == 0
            and result["workloadSha256"] is not None and result["editFile"] is not None)


def check(repo):
    root = Path(os.environ["WORK_ROOT"])
    root.mkdir(parents=True, exist_ok=True)
    job = Path(mkdtemp(prefix="preflight-", dir=root.resolve()))
    paths = {mode: job / mode for mode in MODES}
    exit_codes = {}
    bench = Path(__file__).with_name("bench.sh")
    for mode, work in paths.items():
        out = work / "out"
        print(f"== {repo} preflight {mode}", file=sys.stderr)
        env = dict(os.environ, OUT=str(out), WORK_ROOT=str(work),
                   VXBENCH_TREE=str(job / "tree"), VXBENCH_SEED=str(job / "seed"),
                   VXBENCH_PRE_CACHE="")
        exit_codes[mode] = subprocess.run(
            [str(bench), repo, f"preflight-{mode}"], env=env, stdout=sys.stderr
        ).returncode
        if exit_codes[mode] and (log := out / "go-list.log").is_file():
            print(log.read_text(errors="replace"), file=sys.stderr, end="")
        for path in work.iterdir() if work.is_dir() else ():
            if path.name not in ("out", "edit-file"):
                shutil.rmtree(path) if path.is_dir() and not path.is_symlink() else path.unlink()
    return compare(repo, paths, exit_codes)


def repo_list(repos):
    return ", ".join(f"`{repo}`" for repo in repos) or "none"


def summary(plan, records):
    planned = {row["repo"] for row in plan["repos"]}
    by_repo = {}
    for row in records:
        repo = row["repo"]
        if repo not in planned or repo in by_repo:
            raise ValueError(f"unexpected or duplicate preflight record for {repo}")
        by_repo[repo] = row
    missing = sorted(planned - by_repo.keys())
    different = []
    failures = {mode: [] for mode in MODES}
    walls = dict.fromkeys(MODES, 0.0)
    equal = 0
    for repo, row in sorted(by_repo.items()):
        both_succeeded = True
        for mode in MODES:
            result = row[mode]
            if not succeeded(result):
                failures[mode].append(repo)
                both_succeeded = False
            if result["wallSeconds"] is not None:
                walls[mode] += result["wallSeconds"]
        if both_succeeded:
            if row["equal"]:
                equal += 1
            else:
                different.append(repo)

    lines = [
        "## Benchmark preflight equivalence",
        "",
        f"- Repositories planned: {len(planned)}",
        f"- Equal: {equal}/{len(planned)}",
        f"- Different outputs ({len(different)}): {repo_list(different)}",
        f"- Missing records ({len(missing)}): {repo_list(missing)}",
    ]
    for mode in MODES:
        lines += [
            f"- Failures with `{mode}` ({len(failures[mode])}): {repo_list(failures[mode])}",
            f"- Total Go list wall time with `{mode}`: {walls[mode]:.3f} s",
        ]
    lines.append("- Wall times are informational: `export` runs first, so `no-export` starts warmer.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check").add_argument("repo")
    aggregate = commands.add_parser("summary")
    aggregate.add_argument("plan", type=Path)
    aggregate.add_argument("records", type=Path)
    args = parser.parse_args()
    if args.command == "check":
        print(json.dumps(check(args.repo)))
    else:
        records = (json.loads(line)
                   for path in sorted(args.records.rglob("preflight.jsonl"))
                   for line in path.read_text().splitlines())
        print(summary(json.loads(args.plan.read_text()), records))


if __name__ == "__main__":
    main()

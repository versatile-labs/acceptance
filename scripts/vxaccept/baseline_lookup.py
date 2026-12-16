#!/usr/bin/env python3
"""Find the stored measurements of one repository, preset and tool taken on the same machine, with their medians and spread."""
import argparse
import json
import os
import platform
import statistics
import sys
from pathlib import Path

PHASES = ("cold", "edit", "noop")
METRICS = ("wallS", "cpuS", "treePeakMiB")


def cloud(kernel):
    for name in ("azure", "aws", "gcp"):
        if (kernel or "").endswith("-" + name):
            return name
    return "unknown"


def machine_key(m):
    """The parts of a machine that change a timing: CPU model, vCPUs, RAM in GiB, cloud and GOMAXPROCS."""
    ram = m.get("ramMiB")
    return {
        "cpuModel": m.get("cpuModel") or "unknown",
        "vcpus": int(m.get("vcpus") or 0),
        "ramGiB": round(ram / 1024) if ram else 0,
        "cloud": m.get("cloud") or cloud(m.get("kernel")),
        "gomaxprocs": int(m.get("goMaxProcsEnv") or m.get("vcpus") or 0),
    }


def this_machine():
    model = "unknown"
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                model = line.split(":", 1)[1].strip()
                break
        ram = next(int(line.split()[1]) // 1024 for line in Path("/proc/meminfo").read_text().splitlines()
                   if line.startswith("MemTotal:"))
    except OSError:
        ram = 0
    vcpus = os.cpu_count() or 0
    return {"cpuModel": model, "vcpus": vcpus, "ramMiB": ram, "kernel": platform.release(),
            "goMaxProcsEnv": int(os.environ.get("GOMAXPROCS") or vcpus)}


def workload(r):
    """What was linted: the same fields the bench aggregate pairs on."""
    prep = r.get("prep") or {}
    return {"commit": r.get("commit"), "dir": r.get("dir") or "", "config": r.get("config"),
            "configVersion": r.get("configVersion"), "env": r.get("env") or {},
            "configSha256": prep.get("configSha256"), "workloadSha256": prep.get("workloadSha256"),
            "editFile": prep.get("editFile"), "editSha256": prep.get("editSha256")}


TOOLCHAIN = ("goVersion", "runnerGoVersion", "golangciSha256", "memSource")


def toolchain(r):
    """What ran it: Go, the golangci-lint binary and how memory was read; vxlintSha256 is the vxc side's."""
    return {k: r.get(k) for k in TOOLCHAIN}


METHODS = ("vxaccept-bench/record/3",)
PROBLEMS = ("findingsProblems", "workloadProblem", "releaseProblem", "peerTraceProblems")


IDENTITY = ("findingsSha256", "exit", "findings", "formatterFindings", "totalFindings")


def identity(phase):
    """What a phase found, as the bench aggregate compares two tools: fingerprint, exit and counts."""
    return [phase.get(k) for k in IDENTITY]


def usable(r, tool, preset):
    if r.get("tool") != tool or (r.get("preset") or "") != (preset or ""):
        return False
    if r.get("schema") not in METHODS or r.get("stored") or any(r.get(k) for k in PROBLEMS):
        return False
    if r.get("slot") not in (None, "main") or r.get("jobKind") not in (None, "tools"):
        return False
    return all((r.get(p) or {}).get("status") == "ok" for p in PHASES)


def spread(values):
    return round(100 * (max(values) / min(values) - 1), 1) if len(values) > 1 and min(values) > 0 else 0.0


def read_lines(baseline, repo):
    """Every stored line of one repository in a baseline folder (timings/<run id>.jsonl)."""
    return [row for _, row in read_run_lines(baseline, repo)]


def earlier_timing_files(baseline, before_run):
    files = Path(baseline, "timings").glob("*.jsonl")
    return sorted((int(f.stem), f) for f in files if f.stem.isdecimal() and int(f.stem) < before_run)


def read_run_lines(baseline, repo, *, before_run=None):
    files = (earlier_timing_files(baseline, before_run) if before_run is not None else
             ((f.stem, f) for f in sorted(Path(baseline, "timings").glob("*.jsonl"))))
    for run, f in files:
        for line in f.read_text().splitlines():
            if line.strip() and f'"{repo}"' in line:
                r = json.loads(line)
                if r.get("repo") == repo:
                    yield run, r


def line_id(r):
    source = r.get("source") or {}
    return {"run": source.get("run") or r.get("runUrl"), "attempt": source.get("attempt", r.get("runAttempt", r.get("attempt"))),
            "job": r.get("jobId"), "wave": r.get("run"), "tool": r.get("tool"), "repo": r.get("repo")}


def without_native(row):
    return {key: value for key, value in row.items() if key != "native"}


def lookup(rows, tool, preset, machine, want=None, minimum=3, tools=None, *, preflight=None, distinct_jobs=False, selected=None):
    key = machine_key(machine)
    rows = [r for r in rows if usable(r, tool, preset) and r.get("preflight") == preflight
            and machine_key(r.get("machine") or {}) == key]
    if want is not None:
        rows = [r for r in rows if workload(r) == want]
    if tools is not None:
        rows = [r for r in rows if toolchain(r) == tools]
    if distinct_jobs:
        jobs = {}
        for r in rows:
            line = line_id(r)
            if not line["run"] or not line["job"] or not line["wave"]:
                continue
            job = (line["run"], line["attempt"], line["job"])
            if job in jobs and (jobs[job] is None or without_native(jobs[job]) != without_native(r)):
                jobs[job] = None
            else:
                jobs[job] = r
        rows = [r for r in jobs.values() if r is not None]
    if selected is not None:
        selected.extend(rows)
    works = {json.dumps(workload(r), sort_keys=True) for r in rows}
    out = {"machine": key, "tool": tool, "preset": preset or "", "n": len(rows), "enough": False,
           "runs": sorted({r.get("runUrl") for r in rows if r.get("runUrl")})}
    if distinct_jobs:
        out["lines"] = [line_id(r) for r in rows]
        out["editNoopFindingsMatch"] = all(r.get("editNoopFindingsMatch") and identity(r["edit"]) == identity(r["noop"])
                                           for r in rows)
    if len(works) > 1:
        out["problem"] = "the same-machine lines measured different workloads; pass --workload to pick one"
        return out
    if works:
        out["workload"] = json.loads(works.pop())
    out["identities"] = {p: sorted({json.dumps(identity((r.get(p) or {}))) for r in rows}) for p in PHASES}
    if rows:
        mid = sorted(rows, key=lambda r: float(r["cold"]["wallS"]))[(len(rows) - 1) // 2]
        out["medianLine"] = {"runUrl": mid.get("runUrl"), "run": mid.get("run"), "tag": mid.get("tag")}
    phases = {}
    for p in PHASES:
        phases[p] = {}
        for m in METRICS:
            vals = [float(r[p][m]) for r in rows if (r.get(p) or {}).get(m) is not None]
            if vals:
                phases[p][m] = {"median": statistics.median(vals), "spreadPct": spread(vals), "n": len(vals)}
    out["phases"] = phases
    out["enough"] = len(rows) >= minimum
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("baseline", type=Path, help="a baselines/<tool>-<version>/<go>/<repo set> folder")
    ap.add_argument("repo", help="owner/name")
    ap.add_argument("--tool", default="golangci", help="golangci, staticcheck, revive or govet")
    ap.add_argument("--preset", default="", help="empty for the repository's own config, or staticcheck, govet, revive")
    ap.add_argument("--machine", type=Path, help="a JSON file with a record's machine object; default: this machine")
    ap.add_argument("--workload", type=Path, help="a JSON file with commit, config, configSha256, workloadSha256, editSha256")
    ap.add_argument("--record", type=Path, help="a measured record.json: match its machine, workload, toolchain and preflight")
    ap.add_argument("--preflight", choices=("list", "legacy"), default="list", help="preflight kind to match without --record (default: list)")
    ap.add_argument("--min", type=int, default=3, help="same-machine lines needed to use the baseline (default 3)")
    args = ap.parse_args(argv)
    machine = json.loads(args.machine.read_text()) if args.machine else this_machine()
    want = json.loads(args.workload.read_text()) if args.workload else None
    tools = None
    preflight = None if args.preflight == "legacy" else args.preflight
    if args.record:
        rec = json.loads(args.record.read_text())
        machine, want, tools = rec.get("machine") or {}, workload(rec), toolchain(rec)
        preflight = rec.get("preflight")
    res = lookup(read_lines(args.baseline, args.repo), args.tool, args.preset, machine, want, args.min, tools,
                 preflight=preflight)
    print(json.dumps(res, indent=2, sort_keys=True))
    return 0 if res["enough"] and "problem" not in res else 3


if __name__ == "__main__":
    sys.exit(main())

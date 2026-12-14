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
    prep = r.get("prep") or {}
    return {"commit": r.get("commit"), "config": r.get("config"), "configSha256": prep.get("configSha256"),
            "workloadSha256": prep.get("workloadSha256"), "editSha256": prep.get("editSha256")}


def usable(r, tool, preset):
    if r.get("tool") != tool or (r.get("preset") or "") != (preset or ""):
        return False
    if r.get("slot") not in (None, "main") or r.get("jobKind") not in (None, "tools"):
        return False
    return all((r.get(p) or {}).get("status") == "ok" for p in PHASES)


def spread(values):
    return round(100 * (max(values) / min(values) - 1), 1) if len(values) > 1 and min(values) > 0 else 0.0


def lookup(path, tool, preset, machine, want=None, minimum=3):
    rows = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()] if Path(path).exists() else []
    key = machine_key(machine)
    rows = [r for r in rows if usable(r, tool, preset) and machine_key(r.get("machine") or {}) == key]
    if want is not None:
        rows = [r for r in rows if workload(r) == want]
    works = {json.dumps(workload(r), sort_keys=True) for r in rows}
    out = {"machine": key, "tool": tool, "preset": preset or "", "n": len(rows), "enough": False,
           "runs": sorted({r.get("runUrl") for r in rows if r.get("runUrl")})}
    if len(works) > 1:
        out["problem"] = "the same-machine lines measured different workloads; pass --workload to pick one"
        return out
    if works:
        out["workload"] = json.loads(works.pop())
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
    ap.add_argument("--min", type=int, default=3, help="same-machine lines needed to use the baseline (default 3)")
    args = ap.parse_args(argv)
    machine = json.loads(args.machine.read_text()) if args.machine else this_machine()
    want = json.loads(args.workload.read_text()) if args.workload else None
    res = lookup(args.baseline / "timings" / f"{args.repo.replace('/', '__')}.jsonl", args.tool, args.preset,
                 machine, want, args.min)
    print(json.dumps(res, indent=2, sort_keys=True))
    return 0 if res["enough"] and "problem" not in res else 3


if __name__ == "__main__":
    sys.exit(main())

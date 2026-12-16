import json
import math
import statistics
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vxaccept"))
from baseline_import import VXTEST_TIMINGS, go_dir
from baseline_lookup import machine_key, read_run_lines

SCHEMA = "vxtest-bench/record/1"
MIN_JOBS = 3
KEYS = ("repo", "commit", "goVersion", "native", "imageVersion", "harness")
METRICS = ("wallS", "cpuS")
HASHES = ("packageSetSha256", "testSetSha256")


def phase_key(row, phase):
    fields = tuple(row.get(key) for key in KEYS)
    if not (all(fields) and row.get("machine") and phase.get("commit") and phase.get("goTest")):
        return None
    return fields, machine_key(row["machine"]), phase["commit"], phase["goTest"]


def timed(phase):
    return (phase.get("status") == "ok" and not phase.get("timeout") and not phase.get("oom")
            and all(type(phase.get(metric)) in (int, float) and math.isfinite(phase[metric])
                    and phase[metric] >= 0 for metric in METRICS)
            and phase["wallS"] > 0)


def go_record(row):
    return row.get("schema") == SCHEMA and row.get("tool") == "go"


def matching_jobs(history, key, name):
    jobs = {}
    for run, row in history:
        if not go_record(row) or type(row.get("rep")) is not int or row["rep"] < 1:
            continue
        phase = row.get("phases", {}).get(name, {})
        job = run, row["rep"]
        candidate = phase if timed(phase) and phase_key(row, phase) == key else None
        if job in jobs and jobs[job] != candidate:
            jobs[job] = None
        else:
            jobs[job] = candidate
    return {job: phase for job, phase in jobs.items() if phase is not None}


def timing(live, values):
    median = statistics.median(values)
    low, high = min(values), max(values)
    return {"live": live, "storedMedian": median, "ratio": live / median if median else None,
            "ratioRange": [low / median, high / median] if median else None,
            "inRange": low <= live <= high}


def compare_hash(live, stored):
    if live and any(value and value != live for value in stored):
        return "mismatch"
    return "match" if live and all(stored) else "missing"


def compare(row, name, phase, history):
    result = {"rep": row["rep"], "wouldReuse": False, "matchingJobs": 0}
    key = phase_key(row, phase)
    if key is None or not timed(phase):
        return dict(result, reason="incomplete match key or live timing")
    jobs = matching_jobs(history, key, name)
    result["matchingJobs"] = len(jobs)
    if len(jobs) < MIN_JOBS:
        return dict(result, reason=f"fewer than {MIN_JOBS} matching jobs")
    return dict(result, wouldReuse=True,
                jobs=[{"run": run, "rep": rep} for run, rep in jobs],
                timing={metric: timing(phase[metric], [s[metric] for s in jobs.values()]) for metric in METRICS},
                hashes={key: compare_hash(phase.get(key), [s.get(key) for s in jobs.values()]) for key in HASHES})


def build_shadow(records, root, current_run, planned):
    @lru_cache(maxsize=None)
    def history(repo, version):
        if current_run is None or not version:
            return []
        base = root / "baselines" / "go-test" / go_dir(version) / "vxtest-bench"
        return list(read_run_lines(base, repo, before_run=current_run))

    phases = defaultdict(list)
    for path in sorted(records.glob(VXTEST_TIMINGS)):
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if not go_record(row) or row["repo"] not in planned:
                continue
            for name, phase in row["phases"].items():
                if phase["status"] == "ok":
                    earlier = history(row["repo"], row.get("goVersion"))
                    phases[row["repo"], name].append(compare(row, name, phase, earlier))

    rows = []
    for (repo, name), reps in sorted(phases.items()):
        mismatch = any("mismatch" in rep.get("hashes", {}).values() for rep in reps)
        rows.append({"repo": repo, "phase": name, "wouldReuse": all(rep["wouldReuse"] for rep in reps),
                     "outcomeHashMismatch": mismatch, "repetitions": sorted(reps, key=lambda rep: rep["rep"])})
    reused = [row for row in rows if row["wouldReuse"]]
    wall_ratios = [statistics.median(rep["timing"]["wallS"]["ratio"] for rep in row["repetitions"])
                   for row in reused]
    return {"schema": "vxtest-bench/shadow/1", "run": current_run, "minimumJobs": MIN_JOBS,
            "totalPhases": len(rows), "reusablePhases": len(reused),
            "outcomeHashMismatches": sum(row["outcomeHashMismatch"] for row in rows),
            "medianWallRatio": statistics.median(wall_ratios) if wall_ratios else None,
            "phases": rows}


def markdown(result):
    median = result["medianWallRatio"]
    ratio = "n/a" if median is None else f"{median:.2f}x"
    return ["", "## go test reuse shadow", "",
            f"go test reuse shadow: {result['reusablePhases']} of {result['totalPhases']} phases would reuse; "
            f"{result['outcomeHashMismatches']} outcome-hash mismatches; ratio median {ratio}",
            "", "Wall ratio = live go test wall time / stored median. See `go-test-shadow.json` for per-job comparisons."]

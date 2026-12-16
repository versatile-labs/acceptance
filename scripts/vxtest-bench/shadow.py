import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vxaccept"))
from baseline_import import ImportError_, VXTEST_TIMINGS, go_dir
from baseline_lookup import earlier_timing_files, machine_key

SCHEMA = "vxtest-bench/record/1"
MIN_JOBS = 3
MIN_RUNS = 2
SCENARIOS = ("full-cold", "pr-cold", "pr-warm", "rerun", "pr-warm-prep")
PREDECESSORS = {"pr-warm": "pr-warm-prep", "rerun": "pr-warm"}
KEYS = ("repo", "commit", "goVersion", "native", "imageOS", "imageVersion", "harness")
MEMORY_FIELDS = ("cg_peak_kb", "rss_kb")
HASHES = {"package": "packageSetSha256", "outcome": "testSetSha256"}


def nonnegative(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def phase_key(row, phase):
    return {**{key: row[key] for key in KEYS}, "machine": machine_key(row["machine"]),
            "phaseCommit": phase["commit"], "goTest": phase["goTest"], "rc": phase["rc"],
            "memsrc": phase["memsrc"]}


def eligibility(phases, name):
    phase = phases.get(name)
    if phase is None:
        return "missing phase"
    if phase["status"] != "ok":
        return "skipped phase"
    if phase["timeout"] or phase["oom"] or not phase["wallS"]:
        return "unusable timing"
    predecessor = PREDECESSORS.get(name)
    if predecessor:
        prior = phases.get(predecessor, {})
        if (prior.get("status") != "ok" or prior["timeout"] or prior["oom"] or prior["rc"] != 0):
            return f"unsuccessful {predecessor}"
    return None


def validate(row):
    folder = go_dir(row["goVersion"])
    if not all(isinstance(row[key], str) and row[key] for key in KEYS):
        raise ValueError("invalid match key")
    if type(row["rep"]) is not int or row["rep"] < 1:
        raise ValueError("invalid repetition")
    machine = row["machine"]
    if not isinstance(machine, dict) or not machine:
        raise ValueError("invalid machine")
    machine_key(machine)
    for phase in row["phases"].values():
        if phase["status"] == "skipped":
            continue
        args = phase["goTest"]
        if (phase["status"] != "ok" or not isinstance(phase["commit"], str) or not phase["commit"]
                or not isinstance(args, list) or not args or not all(isinstance(arg, str) for arg in args)
                or type(phase["rc"]) is not int or phase["memsrc"] not in ("none", "cgroup")
                or any(type(phase[flag]) is not bool for flag in ("timeout", "oom"))
                or not all(nonnegative(phase[metric]) for metric in ("wallS", "cpuS", *MEMORY_FIELDS))
                or any(phase.get(key) is not None and not isinstance(phase[key], str) for key in HASHES.values())):
            raise ValueError("invalid phase")
    return folder


def load_records(path, counts, side):
    with path.open(encoding="utf-8", errors="replace") as stream:
        for line in stream:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                if row["schema"] != SCHEMA or row["tool"] != "go":
                    continue
                folder = validate(row)
            except (AttributeError, ImportError_, KeyError, OverflowError, TypeError, ValueError):
                counts[side] += 1
                continue
            yield folder, row


def index_history(root, folders, current_run, counts):
    history = defaultdict(lambda: defaultdict(list))
    if current_run is not None:
        for folder in sorted(folders):
            base = root / "baselines" / "go-test" / folder / "vxtest-bench"
            for run, path in earlier_timing_files(base, current_run):
                for _, row in load_records(path, counts, "stored"):
                    history[row["repo"]][run, row["rep"]].append(row)
    return history


def candidate(row, name):
    phase = row["phases"].get(name)
    reason = eligibility(row["phases"], name)
    return (None if reason else phase_key(row, phase)), phase, reason


def references(history, name):
    for job, rows in sorted(history.items()):
        first = candidate(rows[0], name)
        if any(candidate(row, name) != first for row in rows[1:]):
            yield job, None, None, "conflicting stored job"
        else:
            yield job, *first


def timing(live, values):
    median = statistics.median(values)
    low, high = min(values), max(values)
    return {"live": live, "storedMedian": median, "ratio": live / median if median else None,
            "ratioRange": [low / median, high / median] if median else None,
            "inRange": low <= live <= high}


def hash_evidence(live, stored):
    known = {value for value in stored if value}
    return {"missing": not live or not all(stored), "mismatch": bool(live and known - {live}),
            "storedDisagreement": len(known) > 1}


def memory(phase):
    return phase["cg_peak_kb"] or phase["rss_kb"]


def compare(rep, live, name, references):
    result = {"rep": rep, "wouldReuse": False, "matchingJobs": 0, "matchingRuns": 0}
    if len(live) != 1:
        return dict(result, reasons={"conflicting live job" if live else "missing live job": 1})
    key, phase, reason = candidate(live[0], name)
    if reason:
        return dict(result, reasons={reason: 1})
    jobs = {}
    reasons = Counter()
    for job, stored_key, stored_phase, rejected in references:
        if rejected:
            reasons[rejected] += 1
        elif stored_key != key:
            reasons.update(field for field in key if key[field] != stored_key[field])
        else:
            jobs[job] = stored_phase
    runs = len({run for run, _ in jobs})
    result.update(matchingJobs=len(jobs), matchingRuns=runs)
    if len(jobs) < MIN_JOBS or runs < MIN_RUNS:
        if not references:
            reasons["no earlier jobs"] += 1
        if len(jobs) < MIN_JOBS:
            reasons[f"fewer than {MIN_JOBS} matching jobs"] += 1
        if runs < MIN_RUNS:
            reasons[f"fewer than {MIN_RUNS} matching runs"] += 1
        return dict(result, reasons=dict(reasons))

    values = list(jobs.values())
    metrics = {metric: timing(phase[metric], [stored[metric] for stored in values])
               for metric in ("wallS", "cpuS")}
    metrics["memoryKiB"] = timing(memory(phase), [memory(stored) for stored in values])
    return dict(result, wouldReuse=True, jobs=[{"run": run, "rep": rep} for run, rep in jobs],
                timing=metrics,
                hashes={key: hash_evidence(phase.get(key), [stored.get(key) for stored in values])
                        for key in HASHES.values()})


def verdict_change(phase, row, verdict):
    if not phase["wouldReuse"] or row.get("ratio") is None:
        return None
    go_wall = statistics.median(rep["timing"]["wallS"]["storedMedian"] for rep in phase["repetitions"])
    ratio = row["vx_wall"] / go_wall
    live, stored = verdict(row), verdict({"ratio": ratio})
    return {"live": live, "withReference": stored, "flipped": live != stored,
            "liveRatio": row["ratio"], "referenceRatio": ratio}


def summarize(phases):
    compared = [rep for phase in phases for rep in phase["repetitions"] if rep["wouldReuse"]]
    ratios = {metric: [rep["timing"][metric]["ratio"] for rep in compared
                       if rep["timing"][metric]["ratio"] is not None]
              for metric in ("wallS", "cpuS", "memoryKiB")}
    wall = ratios["wallS"]
    p10 = p90 = wall[0] if wall else None
    if len(wall) > 1:
        deciles = statistics.quantiles(wall, n=10, method="inclusive")
        p10, p90 = deciles[0], deciles[-1]
    verdicts = [phase["verdict"] for phase in phases if phase["verdict"] is not None]
    reasons = Counter()
    for phase in phases:
        for rep in phase["repetitions"]:
            reasons.update(rep.get("reasons", {}))
    return {
        "totalPhases": len(phases), "reusablePhases": sum(phase["wouldReuse"] for phase in phases),
        "comparedRepetitions": len(compared), "plannedRepetitions": sum(len(phase["repetitions"]) for phase in phases),
        "medianWallRatio": statistics.median(wall) if wall else None,
        "wallP10": p10, "wallP90": p90,
        "wallWithinFivePercent": sum(0.95 <= ratio <= 1.05 for ratio in wall) / len(wall) if wall else None,
        "medianCpuRatio": statistics.median(ratios["cpuS"]) if ratios["cpuS"] else None,
        "medianMemoryRatio": statistics.median(ratios["memoryKiB"]) if ratios["memoryKiB"] else None,
        "hashes": {name: {flag: sum(rep["hashes"][key][flag] for rep in compared)
                         for flag in ("missing", "mismatch", "storedDisagreement")}
                   for name, key in HASHES.items()},
        "verdictsCompared": len(verdicts), "verdictFlips": sum(item["flipped"] for item in verdicts),
        "nonMatches": dict(reasons),
    }


def build_shadow(records, root, current_run, planned, report_rows, verdict):
    malformed = Counter(live=0, stored=0)
    live = defaultdict(lambda: defaultdict(list))
    folders = set()
    for path in sorted(records.glob(VXTEST_TIMINGS)):
        for folder, row in load_records(path, malformed, "live"):
            repo, rep = row["repo"], row["rep"]
            if repo in planned and rep in planned[repo]:
                folders.add(folder)
                group = live[repo][rep]
                if row not in group:
                    group.append(row)

    history = index_history(root, folders, current_run, malformed)
    report = {(row["repo"], row["scenario"]): row for row in report_rows}
    phases = []
    for repo, expected in sorted(planned.items()):
        for name in SCENARIOS:
            stored = list(references(history[repo], name))
            reps = [compare(rep, live[repo][rep], name, stored) for rep in sorted(expected)]
            phase = {"repo": repo, "phase": name, "repetitions": reps,
                     "wouldReuse": bool(reps) and all(rep["wouldReuse"] for rep in reps)}
            phase["verdict"] = verdict_change(phase, report.get((repo, name), {}), verdict)
            phases.append(phase)
    scenarios = {name: summarize([phase for phase in phases if phase["phase"] == name]) for name in SCENARIOS}
    return {"schema": "vxtest-bench/shadow/2", "run": current_run, "minimumJobs": MIN_JOBS,
            "minimumRuns": MIN_RUNS, "malformedRows": dict(malformed),
            "totalPhases": len(phases), "reusablePhases": sum(phase["wouldReuse"] for phase in phases),
            "scenarios": scenarios, "phases": phases}


def markdown(result):
    def fmt(value, spec=".2f"):
        return "–" if value is None else format(value, spec)

    malformed = result["malformedRows"]
    lines = ["", "## go test reuse shadow", "",
             f"{result['reusablePhases']} of {result['totalPhases']} planned Go phases would reuse. "
             f"Skipped malformed rows: {malformed['live']} live, {malformed['stored']} stored.",
             "",
             "| Scenario | Reusable phases | Reps compared | Wall median | Wall p10 / p90 | Within ±5% | CPU median | Memory median | Verdict flips |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, s in result["scenarios"].items():
        lines.append(f"| {name} | {s['reusablePhases']}/{s['totalPhases']} | "
                     f"{s['comparedRepetitions']}/{s['plannedRepetitions']} | {fmt(s['medianWallRatio'])} | "
                     f"{fmt(s['wallP10'])} / {fmt(s['wallP90'])} | {fmt(s['wallWithinFivePercent'], '.0%')} | "
                     f"{fmt(s['medianCpuRatio'])} | {fmt(s['medianMemoryRatio'])} | "
                     f"{s['verdictFlips']}/{s['verdictsCompared']} |")
    lines += ["", "| Scenario | Package missing / mismatch / stored disagreement | Outcome missing / mismatch / stored disagreement |",
              "|---|---:|---:|"]
    for name, s in result["scenarios"].items():
        package, outcome = (" / ".join(str(s["hashes"][key][flag])
                                      for flag in ("missing", "mismatch", "storedDisagreement")) for key in HASHES)
        lines.append(f"| {name} | {package} | {outcome} |")
    lines += ["", "Ratios divide live Go measurements by stored medians. Hash counts are per compared repetition.",
              "", "Non-match reasons by scenario (a candidate can fail multiple checks)", ""]
    for name, s in result["scenarios"].items():
        if s["nonMatches"]:
            details = ", ".join(f"{reason} ({count})" for reason, count in sorted(s["nonMatches"].items()))
            lines.append(f"- {name} — {details}")
    lines += ["", "See `go-test-shadow.json` for per-repetition comparisons and verdict changes."]
    return lines

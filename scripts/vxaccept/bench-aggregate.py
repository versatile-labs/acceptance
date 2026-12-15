#!/usr/bin/env python3
"""Aggregates vxaccept-bench per-job records into bench-summary.json and bench-report.md.

Writes all-records.json for imports and paired-golangci.json for reruns. Reruns use individual
qualified pairs even when there are too few waves for a repository verdict.

Fairness rules enforced:
- Same work: a cell counts only if the parity run (vxc-readthrough) had verdict == "identical"
  (no failed sides) AND both tools' measured cold runs match the parity run's lint
  exit code and findings counts. The measured diagnostics must also match across both tools
  and across runs, without applying parity waivers. The archived workload and edit must be
  constant across all pairs in a cohort, including controls. Typecheck failures and audited
  rule selection mismatches are not comparable. The plan and the report share the parity
  checks, including the v1 configuration gate.
- Same job: a pair is the two records of one job (same jobId), so both sides ran on one runner,
  in the counterbalanced order of the plan (golangci or main first on odd waves). Partners must
  also match on pin, configuration, environment, runner hardware, image, toolchain and
  measurement mode. Pairs from different CPU models may be combined, because every ratio is
  taken inside one machine; the CPU model of each pair is recorded.
- Noise: each cohort (toolchain, vCPUs, GOMAXPROCS, measurement mode), phase and execution mode
  needs same-job A/A pairs from at least two planned sentinels per tool.
  There is no directional verdict without the matching band.
- Memory: the metric is the peak of the whole process tree (cgroup v2 memory.peak, page cache
  included); the largest single-process RSS from `time -v` is kept next to it.
- Tool failures: a timeout, OOM or crash of one tool is a result, counted per tool and phase in
  the headline, never dropped. Repositories where vxlint delegated to golangci-lint are marked.
- Runs: at least MIN_RUNS valid runs per side, on a runner with EXPECTED_VCPUS vCPUs.
  The hardware inventory counts each eligible job once, including standalone preset controls.
"""

import argparse
import glob
import gzip
import hashlib
import json
import math
import os
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bench_parity import MIN_AA_REPOS, parity_reason, parity_rule_selection_reason, readthrough_entries


NOISE_FLOOR = 0.05
MIN_RUNS = 3
MIN_AA_PAIRS = 3
EXPECTED_VCPUS = 4
METRICS = ("wall", "cpu", "mem")
PHASES = ("cold", "edit", "noop")
NOT_ASSESSED = "not assessed"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def stats_of(values):
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return None
    return {
        "n": len(vals),
        "min": round(vals[0], 4),
        "median": round(statistics.median(vals), 4),
        "max": round(vals[-1], 4),
        "values": [round(v, 4) for v in values if v is not None],
    }


def safe_ratio(a, b):
    if a is None or b is None or b <= 0:
        return None
    return round(a / b, 4)


def geo_mean(values):
    pos = [v for v in values if v is not None and v > 0]
    if not pos:
        return None
    return round(math.exp(sum(math.log(v) for v in pos) / len(pos)), 4)


def median_or_none(values):
    vals = [v for v in values if v is not None]
    return statistics.median(vals) if vals else None


def rnd(v, digits=4):
    return None if v is None else round(v, digits)


def classify_ratio(ratio, noise):
    if ratio is None:
        return None
    if noise is None:
        return NOT_ASSESSED
    hi = 1.0 + max(noise, NOISE_FLOOR)
    lo = 1.0 / hi
    if lo <= ratio <= hi:
        return "tie"
    if ratio > hi:
        return "vxc faster"
    return "vxc slower"


def execution_class(sample):
    calls, runs = sample.get("peerExecs"), sample.get("peerLintRuns")
    if type(calls) is not int or type(runs) is not int or not 0 <= runs <= calls:
        return None
    if sample.get("delegated") is not (runs > 0):
        return None
    return "fallback" if runs else ("peer-probe" if calls else "native")


def read_peer_trace(record, directory):
    if record["tool"] != "vxc":
        return {}
    problems = {}
    for phase in PHASES:
        sample = record.get(phase) or {}
        if sample.get("status") != "ok":
            continue
        try:
            with open(os.path.join(directory, phase + ".peer-executions"), encoding="ascii") as stream:
                events = stream.read().splitlines()
            if (any(x not in {"lint", "other"} for x in events)
                    or len(events) != sample.get("peerExecs")
                    or events.count("lint") != sample.get("peerLintRuns")):
                problems[phase] = "archived peer execution trace does not match metrics"
        except (OSError, UnicodeError):
            problems[phase] = "missing or unreadable archived peer execution trace"
    return problems


def check_record_same_work(rec, parity_entry):
    """Returns (ok, reason_str)."""
    tool = rec["tool"]
    if reason := parity_reason(parity_entry, rec):
        return False, reason

    p_side = parity_entry.get("golangci" if tool == "golangci" else "vxc") or {}
    exp_findings = p_side.get("findings")
    exp_fmt = p_side.get("formatterFindings", 0)
    exp_exit = p_side.get("lintExit")
    exp_total = None if exp_findings is None else exp_findings + exp_fmt

    if rec.get("schema") != "vxaccept-bench/record/3":
        return False, "missing cold/edit/noop record schema"
    machine = rec.get("machine") or {}
    if "goMaxProcsEnv" in machine:
        value = machine["goMaxProcsEnv"]
        if type(value) is not int or not 0 < value <= 2147483647:
            return False, "invalid GOMAXPROCS in benchmark record"
    if rec.get("workloadProblem"):
        return False, rec["workloadProblem"]
    if rec.get("releaseProblem"):
        return False, rec["releaseProblem"]
    for phase_name in PHASES:
        ph = rec.get(phase_name) or {}
        if ph.get("status") != "ok":
            return False, f"{tool} {phase_name} status={ph.get('status')} exit={ph.get('exit')}"
        if tool == "vxc" and execution_class(ph) is None:
            return False, f"{tool} {phase_name} missing or invalid peer execution evidence"
        if reason := (rec.get("peerTraceProblems") or {}).get(phase_name):
            return False, f"{tool} {phase_name} {reason}"
        if reason := (rec.get("findingsProblems") or {}).get(phase_name):
            return False, f"{tool} {phase_name} {reason}"
        fingerprint = ph.get("findingsSha256")
        if (
            ph.get("jsonValid") is not True
            or ph.get("findingsFingerprintVersion") != 1
            or not isinstance(fingerprint, str)
            or not re.fullmatch(r"[0-9a-f]{64}", fingerprint)
        ):
            return False, f"{tool} {phase_name} missing current normalized diagnostics fingerprint"
        if any(rule.split("/", 1)[0] == "typecheck" and count for rule, count in (ph.get("byLinter") or {}).items()):
            return False, f"{tool} {phase_name} reported typecheck diagnostics"
        if phase_name != "cold":
            continue
        if exp_exit is not None and ph.get("exit") != exp_exit:
            return False, f"{tool} {phase_name} exit={ph.get('exit')} != parity {exp_exit}"
        if exp_total is not None and ph.get("totalFindings") != exp_total:
            return (
                False,
                f"{tool} {phase_name} totalFindings={ph.get('totalFindings')} != parity {exp_total}",
            )
        if exp_findings is not None and ph.get("findings") != exp_findings:
            return (
                False,
                f"{tool} {phase_name} findings={ph.get('findings')} != parity {exp_findings}",
            )
        if exp_fmt is not None and ph.get("formatterFindings") != exp_fmt:
            return (
                False,
                f"{tool} {phase_name} formatterFindings={ph.get('formatterFindings')} != parity {exp_fmt}",
            )

    if not rec.get("editNoopFindingsMatch") or phase_identity(rec["edit"]) != phase_identity(rec["noop"]):
        return False, f"{tool} edited and unchanged diagnostics differ"

    return True, ""


def phase_identity(phase):
    return tuple(phase.get(k) for k in ("findingsSha256", "exit", "findings", "formatterFindings", "totalFindings"))


def read_workload(record, directory, expected_assets=None):
    if (record.get("cold") or {}).get("status") != "ok":
        return ""
    prep = record.get("prep") or {}
    if not prep.get("editFile") or any(not re.fullmatch(r"[0-9a-f]{64}", str(prep.get(k) or ""))
                                     for k in ("configSha256", "workloadSha256", "editSha256")):
        return "missing config, package graph, or edit proof"
    try:
        with open(os.path.join(directory, "workload.json"), "rb") as f:
            raw = f.read()
        obj = json.loads(raw)
        if (hashlib.sha256(raw).hexdigest() != prep["workloadSha256"]
                or obj.get("configSha256") != prep["configSha256"]
                or not obj.get("packages")):
            return "archived workload does not match its fingerprint"
        if obj.get("assetsManifestSha256") != expected_assets:
            return "archived asset digest differs from benchmark plan"
        if expected_assets:
            with open(os.path.join(directory, "assets.json"), "rb") as f:
                asset_raw = f.read()
            with open(os.path.join(directory, "verified-assets-count.txt"), encoding="ascii") as f:
                verified_count = int(f.read().strip())
            items = json.loads(asset_raw)
            if (hashlib.sha256(asset_raw).hexdigest() != expected_assets or not isinstance(items, dict)
                    or not items or len(items) != verified_count):
                return "archived seed does not match the verified asset manifest"
    except (OSError, UnicodeError, ValueError, AttributeError):
        return "missing or invalid archived workload"
    return ""


def read_findings_proof(record, directory):
    errors = {}
    for phase in PHASES:
        sample = record.get(phase) or {}
        if sample.get("status") != "ok":
            continue
        try:
            with gzip.open(os.path.join(directory, phase + ".findings.json.gz"), "rt", encoding="ascii") as stream:
                rows = json.load(stream)
            if not isinstance(rows, list) or any(
                not isinstance(row, list) or len(row) != 5
                or not all(isinstance(row[i], str) and row[i] for i in (0, 3, 4))
                or not all(type(row[i]) is int and row[i] >= 0 for i in (1, 2))
                for row in rows
            ) or rows != sorted(rows):
                raise ValueError("invalid diagnostic tuples")
            canonical = json.dumps(rows, separators=(",", ":"), ensure_ascii=True).encode("ascii")
            if (hashlib.sha256(canonical).hexdigest() != sample.get("findingsSha256")
                    or len(rows) != sample.get("totalFindings")
                    or dict(Counter(r[3] for r in rows)) != sample.get("byLinter")):
                errors[phase] = "archived findings do not match metrics"
        except (OSError, EOFError, UnicodeError, ValueError):
            errors[phase] = "missing or invalid archived findings"
    return errors


def cpu_key(rec):
    m = rec.get("machine") or {}
    return (str(m.get("cpuModel") or "unknown"), int(m.get("vcpus") or 0))


COHORT_MACHINE = ("runnerLabel", "os", "imageOS", "imageVersion", "kernel", "ramMiB", "goMaxProcsEnv")
COHORT_TOOLCHAIN = ("goVersion", "runnerGoVersion", "golangciSha256", "vxlintSha256", "memSource")


def cohort_key(record):
    m = record.get("machine") or {}
    return cpu_key(record) + tuple(str(m.get(k) or "") for k in COHORT_MACHINE) + tuple(
        str(record.get(k) or "") for k in COHORT_TOOLCHAIN)


def work_key(record):
    prep = record.get("prep") or {}
    return (record.get("commit"), record.get("dir"), record.get("config"), record.get("configVersion"),
            json.dumps(record.get("env", {}), sort_keys=True), prep.get("configSha256"),
            prep.get("workloadSha256"), prep.get("editFile"), prep.get("editSha256"))


PAIR_WORK_MISMATCH = "pin, config, repository environment, workload, or edit differs"
COHORT_WORK_DRIFT = "pin, config, repository environment, workload, or edit differs across matched waves"
PAIR_JOB_MISMATCH = "partners were not measured in the same job"
PAIR_ORDER_MISMATCH = "order inside the job does not follow the counterbalanced plan"
BAND_MACHINE = ("runnerLabel", "goMaxProcsEnv")


def band_key(record):
    """Cohort shared across same-job pairs: toolchain and launch settings, not the CPU model."""
    m = record.get("machine") or {}
    return (int(m.get("vcpus") or 0),) + tuple(str(m.get(k) or "") for k in BAND_MACHINE) + tuple(
        str(record.get(k) or "") for k in COHORT_TOOLCHAIN)


def band_details(key):
    return dict(zip(("vcpus",) + BAND_MACHINE + COHORT_TOOLCHAIN, key, strict=True))


def job_problem(x, y, run):
    job = x.get("jobId")
    if not isinstance(job, str) or not job or job != y.get("jobId"):
        return PAIR_JOB_MISMATCH
    expected = (1, 2) if run % 2 else (2, 1)
    if (x.get("jobOrder"), y.get("jobOrder")) != expected:
        return PAIR_ORDER_MISMATCH
    return ""


def paired_by_job(recs_a, recs_b, planned_runs):
    """Use the unique same-job partner in each wave and one stable workload per cohort.

    recs_a holds the side the plan runs first on odd waves (golangci, or the main slot of A/A).
    """
    a, b = defaultdict(list), defaultdict(list)
    for record in recs_a:
        a[record["run"]].append(record)
    for record in recs_b:
        b[record["run"]].append(record)
    groups, problems = defaultdict(list), {}
    for run in range(1, planned_runs + 1):
        if len(a[run]) > 1 or len(b[run]) > 1:
            problems[run] = "duplicate result in the same wave"
        elif not a[run] or not b[run]:
            problems[run] = "missing partner in the same wave"
        else:
            x, y = a[run][0], b[run][0]
            if reason := job_problem(x, y, run):
                problems[run] = reason
            elif work_key(x) != work_key(y):
                problems[run] = PAIR_WORK_MISMATCH
            elif cpu_key(x) != cpu_key(y):
                problems[run] = "CPU model or vCPU count differs"
            elif (x.get("machine") or {}).get("goMaxProcsEnv") != (y.get("machine") or {}).get("goMaxProcsEnv"):
                problems[run] = "GOMAXPROCS differs or is unrecorded on one side"
            elif cohort_key(x) != cohort_key(y):
                problems[run] = "runner, toolchain, binary or measurement mode differs"
            else:
                groups[band_key(x)].append((x, y))
    for key, pairs in list(groups.items()):
        if len({work_key(x) for x, _ in pairs}) > 1:
            # Do not choose a workload by frequency and discard the conflicting wave.
            for x, _ in pairs:
                problems[x["run"]] = COHORT_WORK_DRIFT
            del groups[key]
    return groups, problems


def pick_cohort(groups):
    """Return the unique largest cohort by actual pair count."""
    if not groups:
        return None, "no valid same-job pairs"
    size = max(map(len, groups.values()))
    best = sorted(k for k, pairs in groups.items() if len(pairs) == size)
    if len(best) != 1:
        return None, f"ambiguous toolchain cohorts ({size} pairs on {best})"
    return best[0], ""


def cpu_models(pairs):
    return dict(sorted(Counter(cpu_key(x)[0] for x, _ in pairs).items()))


def compute_phase_block(gl_recs, vx_recs, phase, bands):
    cohort = band_key(vx_recs[0])
    classes = {execution_class(r[phase]) for r in vx_recs}
    mode = next(iter(classes)) if len(classes) == 1 else "mixed"
    reason = {
        "mixed": "VXC execution changes across the selected pairs",
        "peer-probe": "peer was invoked but did not run a lint analysis",
    }.get(mode, "")
    noise_for_phase = bands.get((cohort, phase, mode), {})
    def tool_block(recs):
        return {
            "wallS": stats_of([r[phase]["wallS"] for r in recs]),
            "cpuS": stats_of([r[phase]["cpuS"] for r in recs]),
            "memMiB": stats_of([r[phase].get("memMiB") for r in recs]),
            "maxRssMiB": stats_of([r[phase].get("rssMiB") for r in recs]),
        }

    gl_b = tool_block(gl_recs)
    vx_b = tool_block(vx_recs)
    ratios = {}
    verdicts = {}
    for metric, field in (("wall", "wallS"), ("cpu", "cpuS"), ("mem", "memMiB")):
        values = [safe_ratio(a[phase].get(field), b[phase].get(field))
                  for a, b in zip(gl_recs, vx_recs, strict=True)]
        if mode not in ("native", "fallback") or any(v is None for v in values):
            ratios[metric] = verdicts[metric] = None
            continue
        ratios[metric] = median_or_none(values)
        noise = noise_for_phase.get(metric)
        verdict = classify_ratio(ratios[metric], noise)
        if verdict in ("vxc faster", "vxc slower") and any(classify_ratio(v, noise) != verdict for v in values):
            verdict = NOT_ASSESSED
        verdicts[metric] = verdict
    return {"golangci": gl_b, "vxc": vx_b, "ratio": ratios, "verdict": verdicts,
            "executionMode": mode, "executionReason": reason, "vxlintDelegated": mode == "fallback",
            "noiseBand": noise_for_phase, "cohort": band_details(cohort)}


def planned_controls(records, plan, preset):
    """Match A/A slots to the planned sentinel, tool and wave, including standalone preset jobs."""
    planned_runs = plan["runs"]
    pins = {r["repo"]: r["commit"] for r in plan["repos"]}
    sentinels = plan.get("sentinels")
    if sentinels is None:
        sentinels = plan.get("aaIncluded", [])
    aa_repos = sorted(set(sentinels) & pins.keys())
    tools = ["golangci", "vxc"] + ([preset] if preset else [])
    expected = {(repo, tool, run): set() for repo in aa_repos for tool in tools for run in range(1, planned_runs + 1)}
    controls = defaultdict(list)
    exclusions = []
    for r in records:
        key = r["repo"], r["tool"], r["run"]
        slot = r.get("slot")
        if key not in expected or slot not in ("main", "aa"):
            exclusions.append({"repo": r["repo"], "tool": r["tool"], "run": r["run"], "slot": slot,
                               "reason": "unexpected A/A control outside the plan"})
            continue
        if pins[r["repo"]] != r.get("commit") or cpu_key(r)[1] != EXPECTED_VCPUS:
            continue
        expected[key].add(slot)
        controls[r["repo"], r["tool"]].append(r)
    for (repo, tool, run), slots in expected.items():
        if missing := {"main", "aa"} - slots:
            exclusions.append({"repo": repo, "tool": tool, "run": run, "slot": ", ".join(sorted(missing)),
                               "reason": "missing A/A control for the planned pin and vCPU count"})
    return aa_repos, controls, exclusions


def compute_aa(records, parity_map, plan, preset):
    planned_runs = plan["runs"]
    aa_repos, controls, exclusions = planned_controls(records, plan, preset)
    result = {
        "repos": {},
        "noiseBand": {ph: {m: None for m in METRICS} for ph in PHASES},
        "excludedJobs": exclusions,
    }
    dev_buckets = defaultdict(lambda: defaultdict(list))
    fields = (("wall", "wallS"), ("cpu", "cpuS"), ("mem", "memMiB"))

    for aa_repo in aa_repos:
        repo_parity = parity_map.get(aa_repo)
        result["repos"][aa_repo] = {"tools": {}}
        for tool in ("golangci", "vxc"):
            t_recs = controls[aa_repo, tool]
            main_ok, aa_ok = [], []
            excluded = []
            for r in t_recs:
                ok, reason = check_record_same_work(r, repo_parity)
                if not ok:
                    excluded.append({
                        "repo": r["repo"], "run": r["run"], "tool": tool, "slot": r["slot"],
                        "reason": f"same-work failed: {reason}",
                        "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                    })
                    continue
                if r["slot"] == "main":
                    main_ok.append(r)
                elif r["slot"] == "aa":
                    aa_ok.append(r)

            groups, pair_problems = paired_by_job(main_ok, aa_ok, planned_runs)
            cohort, cohort_problem = pick_cohort(groups)
            if cohort is None:
                for r in main_ok + aa_ok:
                    excluded.append({
                        "repo": r["repo"], "run": r["run"], "tool": tool, "slot": r["slot"],
                        "reason": pair_problems.get(r["run"], f"{cohort_problem} between main and aa"),
                        "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                    })
                result["repos"][aa_repo]["tools"][tool] = {
                    "cpuModel": None, "cpuModels": {}, "vcpus": None, "mainRuns": 0, "aaRuns": 0,
                    **dict.fromkeys(PHASES), "excludedCount": len(excluded),
                }
                result["excludedJobs"].extend(excluded)
                continue

            pairs = groups[cohort]
            m_use, a_use = (list(seq) for seq in zip(*pairs, strict=True))
            chosen = {id(r) for pair in pairs for r in pair}
            for r in main_ok + aa_ok:
                if id(r) not in chosen:
                    excluded.append({
                        "repo": r["repo"], "run": r["run"], "tool": tool, "slot": r["slot"],
                        "reason": pair_problems.get(r["run"], "outside the selected runner cohort or planned waves"),
                        "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                        "ramMiB": (r.get("machine") or {}).get("ramMiB"),
                    })

            if any(len({phase_identity(r[ph]) for r in m_use + a_use}) > 1 for ph in PHASES):
                for r in m_use + a_use:
                    excluded.append({
                        "repo": r["repo"], "run": r["run"], "tool": tool, "slot": r["slot"],
                        "reason": "normalized diagnostics differ across A/A runs",
                        "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                    })
                m_use, a_use, pairs = [], [], []

            models = cpu_models(pairs)
            t_entry = {
                "cpuModel": ", ".join(models),
                "cpuModels": models,
                "vcpus": cohort[0],
                "mainRuns": len(m_use),
                "aaRuns": len(a_use),
                "pairsCount": len(pairs),
                "excludedCount": len(excluded),
            }
            for phase in PHASES:
                ph_entry = {}
                for m_key, field in fields:
                    m_med = median_or_none([r[phase].get(field) for r in m_use])
                    a_med = median_or_none([r[phase].get(field) for r in a_use])
                    med_ratio = safe_ratio(m_med, a_med)
                    pair_ratios = [
                        safe_ratio(rm[phase].get(field), ra[phase].get(field))
                        for rm, ra in pairs
                        if rm[phase].get(field) is not None and ra[phase].get(field) is not None
                    ]
                    pair_ratios = [x for x in pair_ratios if x is not None]
                    devs = [max(r, 1.0 / r) - 1.0 for r in pair_ratios if r > 0]
                    max_dev = round(max(devs), 4) if devs else None
                    for x, y in pairs:
                        mode = "peer" if tool == "golangci" else execution_class(x[phase])
                        if tool == "vxc" and (mode not in ("native", "fallback") or mode != execution_class(y[phase])):
                            continue
                        ratio = safe_ratio(x[phase].get(field), y[phase].get(field))
                        if ratio is not None and ratio > 0:
                            dev_buckets[cohort, phase, m_key][mode].append((aa_repo, max(ratio, 1.0 / ratio) - 1.0))
                    ph_entry[m_key] = {
                        "mainMedian": rnd(m_med),
                        "aaMedian": rnd(a_med),
                        "medianRatio": med_ratio,
                        "pairRatios": pair_ratios,
                        "pairStats": stats_of(pair_ratios),
                        "maxDeviation": max_dev,
                    }
                t_entry[phase] = ph_entry
            result["repos"][aa_repo]["tools"][tool] = t_entry
            result["excludedJobs"].extend(excluded)

    bands = defaultdict(dict)
    details = []
    for (cohort, phase, metric), by_mode in sorted(dev_buckets.items()):
        for mode in ("native", "fallback"):
            peer, candidate = by_mode["peer"], by_mode[mode]
            by_tool = {"golangci": peer, "vxc": candidate}
            counts = {t: len(v) for t, v in by_tool.items()}
            repos = {t: len({repo for repo, _ in v}) for t, v in by_tool.items()}
            if any(counts[t] < MIN_AA_PAIRS or repos[t] < MIN_AA_REPOS for t in by_tool):
                continue
            value = max(NOISE_FLOOR, *(d for _, d in peer + candidate))
            bands[cohort, phase, mode][metric] = value
            details.append({"cohort": band_details(cohort), "phase": phase, "executionMode": mode,
                            "metric": metric, "noise": value, "pairs": counts, "repositories": repos})
    result["noiseBands"] = details
    # Compatibility display only. Direction always uses the matching cohort.
    for ph in PHASES:
        for metric in METRICS:
            candidates = [band[metric] for (cohort, phase, mode), band in bands.items()
                          if phase == ph and mode == "native" and metric in band]
            if len(candidates) == 1:
                result["noiseBand"][ph][metric] = candidates[0]
    result["assessed"] = any("wall" in band for band in bands.values())
    return result, bands


FAIL_REASONS = ("timeout", "oom", "crash")
LEGACY_REASONS = {"timeout": "timeout", "OOM": "oom", "error": "crash"}


def collect_failures(recs):
    out = []
    for r in recs:
        for phase in PHASES:
            ph = r.get(phase) or {}
            st = ph.get("status")
            if st == "failed":
                reason = ph.get("failReason") or "crash"
            elif st in LEGACY_REASONS:
                reason = LEGACY_REASONS[st]
            else:
                continue
            out.append({
                "repo": r["repo"], "tool": r["tool"], "phase": phase, "reason": reason,
                "run": r["run"], "slot": r.get("slot", "main"), "exit": ph.get("exit"),
            })
    return out


def summarize_failures(failures):
    out = {}
    for tool in ("golangci", "vxc"):
        items = [f for f in failures if f["tool"] == tool]
        out[tool] = {
            "repos": len({f["repo"] for f in items}),
            "events": len(items),
            "cold": sum(1 for f in items if f["phase"] == "cold"),
            "edit": sum(1 for f in items if f["phase"] == "edit"),
            "noop": sum(1 for f in items if f["phase"] == "noop"),
            "byReason": {k: sum(1 for f in items if f["reason"] == k) for k in FAIL_REASONS},
            "items": items,
        }
    return out


def summarize_overall(repo_entries, excluded=0):
    comp = [r for r in repo_entries if r["comparable"]]

    def kind_count(kind):
        return sum(1 for r in repo_entries if not r["comparable"] and r.get("notComparableKind") == kind)

    out = {
        "totalRepos": len(repo_entries) + excluded,
        "comparableRepos": len(comp),
        "notComparableRepos": len(repo_entries) - len(comp) + excluded,
        "excludedBeforeWavesRepos": excluded,
        "cpuMismatchRepos": kind_count("cpu-mismatch"),
        "sameWorkMismatchRepos": kind_count("same-work"),
        "missingRepos": kind_count("missing"),
        "toolFailedRepos": kind_count("tool-failed"),
        "tooFewRunsRepos": kind_count("too-few-runs"),
        "unpairedRepos": kind_count("unpaired"),
        "delegatedRepos": sum(1 for r in comp if r.get("vxlintDelegated")),
    }
    def phase_summary(phase, execution_mode):
        ph = {}
        eligible = [r[phase] for r in comp if r[phase] and r[phase]["executionMode"] == execution_mode]
        for m_key in METRICS:
            ratios = [p["ratio"][m_key] for p in eligible if p["ratio"][m_key] is not None]
            verdicts = [p["verdict"][m_key] for p in eligible if p["verdict"][m_key] is not None]
            st = stats_of(ratios)
            ph[m_key] = {
                "stats": st,
                "geomean": geo_mean(ratios),
                "vxcFaster": sum(1 for v in verdicts if v == "vxc faster"),
                "tie": sum(1 for v in verdicts if v == "tie"),
                "vxcSlower": sum(1 for v in verdicts if v == "vxc slower"),
                "notAssessed": sum(1 for v in verdicts if v == NOT_ASSESSED),
            }
        return ph

    phases = PHASES
    for phase in phases:
        out[phase] = phase_summary(phase, "native")
    out["fallback"] = {phase: phase_summary(phase, "fallback") for phase in phases}
    return out


def fmt_num(v, digits=1):
    if v is None:
        return "-"
    return f"{v:.{digits}f}"


def fmt_triplet(st, digits=1):
    if not st:
        return "-"
    return f"{st['min']:.{digits}f} / **{st['median']:.{digits}f}** / {st['max']:.{digits}f}"


def fmt_ratio(r, verdict=None):
    if r is None:
        return "-"
    s = f"{r:.2f}x"
    if verdict == "tie":
        s += " (tie)"
    elif verdict == "vxc slower":
        s += " (vxc slower)"
    elif verdict == NOT_ASSESSED:
        s += " (not assessed)"
    return s


def render_markdown(summary, max_excluded_rows=None):
    lines = []
    meta = summary["meta"]
    hw = summary["hardware"]
    ov = summary["overall"]
    aa = summary["aa"]

    lines.append(f"# {summary['header']}")
    lines.append("")
    lines.append(
        f"- **Release:** `{meta['tag']}` (vxc `{meta['vxcCommit'][:12]}`) | "
        f"**Go:** `{meta['goVersion']}` | **golangci-lint:** `{meta['golangciVersion']}`"
    )
    if meta.get("runUrl"):
        lines.append(f"- **Benchmark run:** {meta['runUrl']}")
    lines.append(f"- **Parity reference:** {meta['paritySource']}")
    lines.append(
        f"- **Runner label:** `{meta['runnerLabel']}` | "
        f"**Total jobs collected:** {hw['totalJobs']} | "
        f"**Global modal CPU:** `{hw['globalModalCpuModel']}` ({hw['globalModalVcpus']} vCPU)"
    )
    lines.append("")

    # Hardware distribution
    lines.append("## Runner hardware distribution")
    lines.append("")
    lines.append("| CPU model | vCPUs | Jobs | RAM MiB (min / max) |")
    lines.append("| --- | --- | --- | --- |")
    for item in hw["cpuBreakdown"]:
        lines.append(
            f"| {item['cpuModel']} | {item['vcpus']} | {item['jobs']} | "
            f"{item['ramMiBMin']} / {item['ramMiBMax']} |"
        )
    lines.append("")

    if not aa["assessed"]:
        lines.append("> **Noise band not measured, verdicts not assessed.** No A/A pair produced a usable band, "
                     "so no ratio is classified as faster, slower or tie; the ratios below are raw medians.")
        lines.append("")
    lines.append(
        "> **Memory** is the peak of the whole process tree (cgroup v2 `memory.peak`, page cache included), "
        "not the largest single process; the largest single-process RSS (`time -v`) is kept in `bench-summary.json`. "
        "Repositories marked `*` are ones where `vxlint` delegated to `golangci-lint` for linters it does not port: "
        "their wall, CPU and memory include a full `golangci-lint` run next to the typed engine."
    )
    lines.append("")

    lines.append("## A/A noise check")
    lines.append("")
    if aa["repos"]:
        lines.append(
            "Same tool run twice (`main` vs `aa`) inside one job on one runner, in alternating order by wave, "
            "matched by the toolchain cohort. Each band needs "
            f"{MIN_AA_PAIRS} pairs from at least {MIN_AA_REPOS} repositories per tool. "
            f"The largest observed deviation has a {NOISE_FLOOR * 100:.0f}% floor. "
            "Native and fallback have independent bands."
        )
        lines.append("")
        lines.append("| Repository | Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | Mem ratio (med / min..max) |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for aa_repo, aa_entry in aa["repos"].items():
            for tool in ("golangci", "vxc"):
                te = aa_entry["tools"].get(tool) or {}
                if not te.get("cold"):
                    lines.append(f"| {aa_repo} | {tool} | - | - | 0 | no same-job A/A pairs | - | - |")
                    continue
                for phase in PHASES:
                    pe = te[phase]

                    def aa_cell(m):
                        ps = pe[m]["pairStats"]
                        if ps:
                            return f"{pe[m]['medianRatio']:.3f}x ({ps['min']:.3f}..{ps['max']:.3f})"
                        return f"{fmt_num(pe[m]['medianRatio'], 3)}x"
                    lines.append(
                        f"| {aa_repo} | {tool} | {phase} | {te['cpuModel']} | {te['pairsCount']} | "
                        f"{aa_cell('wall')} | {aa_cell('cpu')} | {aa_cell('mem')} |"
                    )
        lines.append("")
        for band in aa["noiseBands"]:
            c = band["cohort"]
            lines.append(f"- {c['vcpus']} vCPU · {c['runnerLabel']} · {band['executionMode']} · "
                         f"{band['phase']}/{band['metric']} · ±{band['noise'] * 100:.1f}% "
                         f"({band['pairs']['golangci']}/{band['pairs']['vxc']} pairs)")
    else:
        lines.append("Noise band not measured: no A/A repository was included in this run.")
    lines.append("")
    if aa["excludedJobs"]:
        lines.extend(["### Missing or excluded A/A controls", "",
                      "| Repository | Tool | Wave | Slot | Reason |", "| --- | --- | --- | --- | --- |"])
        for job in aa["excludedJobs"]:
            reason = " ".join(job["reason"].splitlines()).replace("|", "/")
            lines.append(f"| {job['repo']} | {job['tool']} | {job['run']} | {job['slot']} | {reason} |")
        lines.append("")

    tf = summary["toolFailures"]
    lines.append("## Tool failures")
    lines.append("")
    lines.append(
        "A timeout, OOM or crash of one tool is a result, not a missing data point. "
        "Counts include every job (main and A/A slots); a repository with any failure is listed as `tool-failed` "
        "and left out of the medians."
    )
    lines.append("")
    lines.append("| Tool | Repositories failed | Cold | Edited | Unchanged | Timeout | OOM | Crash |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for tool in ("golangci", "vxc"):
        t = tf[tool]
        lines.append(
            f"| {tool} | {t['repos']} | {t['cold']} | {t['edit']} | {t['noop']} | "
            f"{t['byReason']['timeout']} | {t['byReason']['oom']} | {t['byReason']['crash']} |"
        )
    lines.append("")
    all_items = tf["golangci"]["items"] + tf["vxc"]["items"]
    if all_items:
        lines.append("| Repository | Tool | Phase | Reason | Run | Slot | Exit |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for f in sorted(all_items, key=lambda x: (x["repo"], x["tool"], x["run"], x["phase"])):
            lines.append(
                f"| {f['repo']} | {f['tool']} | {f['phase']} | {f['reason']} | {f['run']} | {f['slot']} | {f['exit']} |"
            )
        lines.append("")

    # Overall headline
    lines.append("## Overall summary (native lint only)")
    lines.append("")
    lines.append(
        f"Comparable repositories: **{ov['comparableRepos']} / {ov['totalRepos']}** "
        f"(not comparable: {ov['notComparableRepos']} — excluded before the waves: {ov.get('excludedBeforeWavesRepos', 0)}, tool failed: {ov['toolFailedRepos']}, "
        f"same-work: {ov['sameWorkMismatchRepos']}, machine or toolchain mismatch inside a job: {ov['cpuMismatchRepos']}, "
        f"not paired in one job: {ov['unpairedRepos']}, "
        f"fewer than {MIN_RUNS} valid runs: {ov['tooFewRunsRepos']}, missing: {ov['missingRepos']}). "
        f"vxlint delegated to golangci-lint in {ov['delegatedRepos']} comparable repositories (marked `*`)."
    )
    lines.append("")
    lines.append("| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower | Not assessed |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for phase in PHASES:
        for m_key in ("wall", "cpu", "mem"):
            b = ov[phase][m_key]
            st = b["stats"]
            if st:
                lines.append(
                    f"| {phase} | {m_key} | **{st['median']:.2f}x** | {fmt_num(b['geomean'], 2)}x | "
                    f"{st['min']:.2f}x / {st['max']:.2f}x | {b['vxcFaster']} | {b['tie']} | {b['vxcSlower']} | {b['notAssessed']} |"
                )
            else:
                lines.append(f"| {phase} | {m_key} | - | - | - | 0 | 0 | 0 | 0 |")
    lines.append("")

    lines.append("## Fallback only (separate from native)")
    lines.append("")
    for phase in PHASES:
        b = ov["fallback"][phase]["wall"]
        st = b["stats"]
        if st:
            lines.append(
                f"- {phase}: {st['n']} repositories, median wall ratio {st['median']:.2f}x, "
                f"{b['vxcFaster']} faster, {b['vxcSlower']} slower, {b['tie']} ties, "
                f"{b['notAssessed']} not assessed."
            )
        else:
            lines.append(f"- {phase}: no comparable fallback pairs.")
    lines.append("")

    # Compatibility check: repositories whose every pair ran on the global modal CPU.
    gmc = summary.get("globalModalCpuOnly")
    if gmc and gmc["comparableRepos"] > 0:
        lines.append(f"**Single-CPU check** (`{hw['globalModalCpuModel']}`): {gmc['comparableRepos']} repositories.")
        lines.append("")

    # Repositories where vxc is slower
    lines.append("## Repositories where vxc is slower (wall time, outside A/A noise)")
    lines.append("")
    if not aa["assessed"]:
        lines.append("Not assessed: noise band not measured.")
        lines.append("")
    for phase in PHASES:
        slower = summary["slowerRepos"][phase]
        lines.append(f"### {phase.capitalize()} ({len(slower)})")
        lines.append("")
        if not slower:
            lines.append("None.")
        else:
            lines.append("| Repository | CPU model | golangci med (s) | vxc med (s) | Wall ratio | CPU ratio | Mem ratio |")
            lines.append("| --- | --- | --- | --- | --- | --- | --- |")
            for item in slower:
                lines.append(
                    f"| {item['repo']} | {item['cpuModel']} | {fmt_num(item['golangciWallMedS'], 2)} | "
                    f"{fmt_num(item['vxcWallMedS'], 2)} | {fmt_num(item['wallRatio'], 2)}x | "
                    f"{fmt_num(item['cpuRatio'], 2)}x | {fmt_num(item['memRatio'], 2)}x |"
                )
        lines.append("")

    # Per-repository tables
    for phase in PHASES:
        lines.append(f"## Per-repository results — {phase}")
        lines.append("")
        lines.append(
            "| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | "
            "Wall ratio | CPU ratio | Mem ratio | Status |"
        )
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for r in summary["repos"]:
            if not r["comparable"]:
                reason = (r["reason"] or "not comparable").replace("|", "/")[:120]
                lines.append(f"| {r['repo']} | - | 0/0 | - | - | - | - | - | {r['notComparableKind']}: {reason} |")
                continue
            p = r[phase]
            mode = p["executionReason"] or p["executionMode"]
            lines.append(
                f"| {r['repo']}{'*' if p['executionMode'] == 'fallback' else ''} | {r['cpuModel']} | {r['validRuns']['golangci']}/{r['validRuns']['vxc']} | "
                f"{fmt_triplet(p['golangci']['wallS'], 2)} | {fmt_triplet(p['vxc']['wallS'], 2)} | "
                f"{fmt_ratio(p['ratio']['wall'], p['verdict']['wall'])} | "
                f"{fmt_ratio(p['ratio']['cpu'], p['verdict']['cpu'])} | "
                f"{fmt_ratio(p['ratio']['mem'], p['verdict']['mem'])} | {mode} |"
            )
        lines.append("")

    if excluded := summary.get("excluded"):
        lines.extend([f"## Excluded before the waves ({len(excluded)})", "",
                      "| Repository | Reason |", "| --- | --- |"])
        for item in excluded:
            reason = " ".join(item["reason"].splitlines()).replace("|", "/")
            lines.append(f"| {item['repo']} | {reason} |")
        lines.append("")

    # Not comparable repos
    nc = summary["notComparableRepos"]
    if nc:
        lines.append(f"## Not comparable repositories ({len(nc)})")
        lines.append("")
        lines.append("| Repository | Kind | Reason |")
        lines.append("| --- | --- | --- |")
        for item in nc:
            lines.append(f"| {item['repo']} | {item['kind']} | {item['reason'].replace('|', '/')} |")
        lines.append("")

    # Excluded jobs (different CPU model)
    ex_cpu = summary["excludedCpuJobs"]
    lines.append(f"## Excluded records (vCPU count, or CPU differs inside a job): {len(ex_cpu)}")
    lines.append("")
    if not ex_cpu:
        lines.append("None — every record ran on the expected vCPU count and matched its job partner.")
    else:
        shown = ex_cpu if max_excluded_rows is None else ex_cpu[:max_excluded_rows]
        lines.append("| Repository | Run | Tool | Slot | Job CPU model | Selected CPU model | vCPUs | RAM MiB |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for j in shown:
            lines.append(
                f"| {j['repo']} | {j['run']} | {j['tool']} | {j['slot']} | "
                f"{j['cpuModel']} | {j['selectedCpuModel'] or '-'} | {j['vcpus']} | {j['ramMiB']} |"
            )
        if max_excluded_rows is not None and len(ex_cpu) > max_excluded_rows:
            lines.append("")
            lines.append(f"*(Showing first {max_excluded_rows} of {len(ex_cpu)} excluded CPU jobs; full list in `bench-summary.json` and `bench-report.md`.)*")
    lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True, help="Directory holding downloaded vxbench-* artifacts")
    ap.add_argument("--plan", required=True, help="Path to plan.json")
    ap.add_argument("--parity", help="Path to parity summary.json (not used with --preset)")
    ap.add_argument("--preset", default="", choices=("", "staticcheck", "govet", "revive"),
                    help="The run replaced every repository configuration with a preset and added the standalone tool of the preset. "
                         "There is no acceptance parity reference: the two tools under comparison must produce identical "
                         "findings on every measured run, and the standalone tool records are left to bench-staticcheck.py")
    ap.add_argument("--parity-source", default="unknown", help="Human-readable parity run URL or path")
    ap.add_argument("--meta", required=True, help="Path to META.json from release")
    ap.add_argument("--out", required=True, help="Output directory")
    ap.add_argument("--run-url", default="", help="URL of this workflow run")
    args = ap.parse_args()

    plan = load_json(args.plan)
    meta = load_json(args.meta)
    if args.preset:
        parity = {"repos": [
            {"repo": r["repo"], "path": "vxc-readthrough", "verdict": "identical", "failed": [], "commit": r["commit"],
             "golangci": {}, "vxc": {}}
            for r in plan["repos"]]}
        if args.parity_source == "unknown":
            args.parity_source = (f"none: preset {args.preset}; golangci-lint and vxc must produce identical normalized "
                                  "findings on every measured run (a difference makes the repository not comparable)")
    elif args.parity:
        parity = load_json(args.parity)
        args.parity_source = plan.get("paritySource") or args.parity_source
    else:
        ap.error("--parity is required without --preset")
    asset_seeds = {row["repo"]: row["assetsManifestSha256"] for row in plan["repos"]
                   if row.get("assetsManifestSha256")}
    if any(not re.fullmatch(r"[0-9a-f]{64}", value) for value in asset_seeds.values()):
        raise ValueError("invalid asset digest in frozen plan")

    parity_map = readthrough_entries(parity)

    record_paths = sorted(glob.glob(os.path.join(args.records, "**", "record.json"), recursive=True))
    records = []
    for p in record_paths:
        try:
            record = load_json(p)
            directory = os.path.dirname(p)
            record["peerTraceProblems"] = read_peer_trace(record, directory)
            record["findingsProblems"] = read_findings_proof(record, directory)
            record["workloadProblem"] = read_workload(record, directory, asset_seeds.get(record["repo"]))
            record["releaseProblem"] = (
                "" if (record.get("vxcCommit"), record.get("tag")) == (meta.get("commit"), meta.get("tag"))
                else "record release or source commit does not match frozen release metadata"
            )
            records.append(record)
        except Exception as exc:
            print(f"bench-aggregate: skipping unreadable {p}: {exc}", file=sys.stderr)

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "all-records.json"), "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
        f.write("\n")

    aa_records = [r for r in records if r.get("jobKind") == "aa"]

    vcpu_excluded = []
    excluded_jobs = set()
    kept = []
    for r in records:
        m = r.get("machine") or {}
        if int(m.get("vcpus") or 0) == EXPECTED_VCPUS:
            kept.append(r)
        else:
            if r.get("jobId"):
                excluded_jobs.add(r["jobId"])
            vcpu_excluded.append({
                "repo": r["repo"], "run": r["run"], "tool": r["tool"], "slot": r.get("slot", "main"),
                "cpuModel": f"{m.get('cpuModel')} (vcpus={m.get('vcpus')}, expected {EXPECTED_VCPUS})",
                "selectedCpuModel": None, "vcpus": m.get("vcpus"), "ramMiB": m.get("ramMiB"),
            })
    records = kept

    # Hardware inventory
    cpu_counter = Counter()
    cpu_rams = defaultdict(list)
    runner_label = "ubuntu-latest"
    go_versions = Counter()
    gl_versions = Counter()
    jobs = {}
    for r in records:
        if r.get("jobId"):
            jobs.setdefault(r["jobId"], r)
    for r in jobs.values():
        k = cpu_key(r)
        cpu_counter[k] += 1
        ram = (r.get("machine") or {}).get("ramMiB")
        if ram is not None:
            cpu_rams[k].append(ram)
        if (r.get("machine") or {}).get("runnerLabel"):
            runner_label = r["machine"]["runnerLabel"]
        if r.get("runnerGoVersion"):
            go_versions[r["runnerGoVersion"]] += 1
        if r.get("golangciVersion"):
            gl_versions[r["golangciVersion"]] += 1

    global_modal_key = cpu_counter.most_common(1)[0][0] if cpu_counter else ("unknown", 0)
    cpu_breakdown = [
        {
            "cpuModel": k[0],
            "vcpus": k[1],
            "jobs": cnt,
            "ramMiBMin": min(cpu_rams[k]) if cpu_rams[k] else None,
            "ramMiBMax": max(cpu_rams[k]) if cpu_rams[k] else None,
        }
        for k, cnt in cpu_counter.most_common()
    ]

    if args.preset:
        records = [r for r in records if r.get("tool") in ("golangci", "vxc")]
    all_failures = collect_failures(records)

    # A/A check on the planned sentinels, at their frozen pins
    frozen_pins = {r["repo"]: r["commit"] for r in plan["repos"]}
    aa, noise_bands = compute_aa([r for r in aa_records if frozen_pins.get(r["repo"]) == r.get("commit")],
                                 parity_map, plan, args.preset)

    # Group main records by repo
    by_repo = defaultdict(lambda: {"golangci": [], "vxc": []})
    for r in records:
        if r.get("slot", "main") == "main" and r.get("jobKind") != "aa":
            by_repo[r["repo"]][r["tool"]].append(r)

    repo_entries = []
    paired_golangci = []
    global_modal_repo_entries = []
    excluded_cpu_jobs = list(vcpu_excluded)
    not_comparable_repos = []

    for rp in plan["repos"]:
        repo = rp["repo"]
        p_entry = parity_map.get(repo)
        p_info = None
        if p_entry:
            p_info = {
                "verdict": p_entry.get("verdict"),
                "failed": p_entry.get("failed") or [],
                "golangciFindings": (p_entry.get("golangci") or {}).get("findings"),
                "golangciFormatterFindings": (p_entry.get("golangci") or {}).get("formatterFindings"),
                "golangciExit": (p_entry.get("golangci") or {}).get("lintExit"),
                "vxcFindings": (p_entry.get("vxc") or {}).get("findings"),
                "vxcFormatterFindings": (p_entry.get("vxc") or {}).get("formatterFindings"),
                "vxcExit": (p_entry.get("vxc") or {}).get("lintExit"),
            }
            if reason := parity_rule_selection_reason(p_entry):
                p_info["ruleSelectionVeto"] = reason

        gl_all = sorted(by_repo[repo]["golangci"], key=lambda x: x["run"])
        vx_all = sorted(by_repo[repo]["vxc"], key=lambda x: x["run"])

        base = {
            "vxlintDelegated": any(r.get("vxlintDelegated") for r in vx_all),
            "repo": repo,
            "slug": rp["slug"],
            "commit": rp["commit"],
            "config": rp.get("config", "none"),
            "configVersion": rp.get("configVersion", "none"),
            "goFiles": rp.get("goFiles", 0),
            "parity": p_info,
        }

        main_failures = collect_failures(gl_all + vx_all)
        if main_failures:
            reason = "; ".join(dict.fromkeys(
                f"{f['tool']} {f['phase']} {f['reason']}" for f in main_failures
            ))
            entry = dict(base, comparable=False, status="tool-failed", notComparableKind="tool-failed", reason=reason,
                         failures=main_failures, cpuModel=None, vcpus=None,
                         validRuns={"golangci": 0, "vxc": 0}, excludedRuns=[], **dict.fromkeys(PHASES))
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "tool-failed", "reason": reason})
            continue

        if reason := parity_reason(p_entry, rp):
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="same-work", reason=reason,
                         cpuModel=None, vcpus=None, validRuns={"golangci": 0, "vxc": 0}, excludedRuns=[], **dict.fromkeys(PHASES))
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "same-work", "reason": reason})
            continue

        if not gl_all or not vx_all:
            reason = f"missing records (golangci={len(gl_all)}, vxc={len(vx_all)})"
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="missing", reason=reason,
                         cpuModel=None, vcpus=None, validRuns={"golangci": 0, "vxc": 0}, excludedRuns=[], **dict.fromkeys(PHASES))
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "missing", "reason": reason})
            continue

        # The paired records must come from the plan, not just agree with each other.
        if any(r.get("commit") != rp["commit"] for r in gl_all + vx_all):
            reason = "record pin differs from frozen plan"
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="same-work",
                         reason=reason, cpuModel=None, vcpus=None, validRuns={"golangci": 0, "vxc": 0},
                         excludedRuns=[], **dict.fromkeys(PHASES))
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "same-work", "reason": reason})
            continue

        # Same-work check
        gl_ok, vx_ok = [], []
        sw_errors = []
        excluded_runs = []
        for r in gl_all:
            ok, reason = check_record_same_work(r, p_entry)
            if ok:
                gl_ok.append(r)
            else:
                sw_errors.append(f"run {r['run']} {reason}")
                excluded_runs.append({
                    "run": r["run"], "tool": "golangci", "slot": r.get("slot", "main"),
                    "kind": "same-work", "reason": reason,
                    "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                    "ramMiB": (r.get("machine") or {}).get("ramMiB"),
                })
        for r in vx_all:
            ok, reason = check_record_same_work(r, p_entry)
            if ok:
                vx_ok.append(r)
            else:
                sw_errors.append(f"run {r['run']} {reason}")
                excluded_runs.append({
                    "run": r["run"], "tool": "vxc", "slot": r.get("slot", "main"),
                    "kind": "same-work", "reason": reason,
                    "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                    "ramMiB": (r.get("machine") or {}).get("ramMiB"),
                })

        for ph in PHASES:
            gl_set = {phase_identity(r[ph]) for r in gl_ok}
            vx_set = {phase_identity(r[ph]) for r in vx_ok}
            if len(gl_set) > 1:
                sw_errors.append(f"golangci {ph} findings differ across runs")
            if len(vx_set) > 1:
                sw_errors.append(f"vxc {ph} findings differ across runs")
            if gl_set and vx_set and gl_set != vx_set:
                sw_errors.append(f"{ph} normalized diagnostics differ between tools")

        # Strict: if ANY run failed same-work or either side has 0 valid runs -> not comparable
        if not gl_ok or not vx_ok or sw_errors:
            reason = "; ".join(dict.fromkeys(sw_errors)) or "same-work check failed"
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="same-work", reason=reason,
                         cpuModel=None, vcpus=None, validRuns={"golangci": len(gl_ok), "vxc": len(vx_ok)},
                         excludedRuns=excluded_runs, **dict.fromkeys(PHASES))
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "same-work", "reason": reason})
            continue

        # Same-job pairs
        groups, pair_problems = paired_by_job(gl_ok, vx_ok, plan["runs"])
        cohort, cohort_problem = pick_cohort(groups)
        if cohort is None:
            gl_cpus = sorted({cpu_key(r)[0] for r in gl_ok})
            vx_cpus = sorted({cpu_key(r)[0] for r in vx_ok})
            failure_modes = "; ".join(sorted(set(pair_problems.values())))
            reason = f"{cohort_problem} (golangci={gl_cpus}, vxc={vx_cpus})"
            if failure_modes:
                reason += f"; {failure_modes}"
            kind = "cpu-mismatch"
            if set(pair_problems.values()) & {PAIR_WORK_MISMATCH, COHORT_WORK_DRIFT}:
                kind = "same-work"
            elif set(pair_problems.values()) & {PAIR_JOB_MISMATCH, PAIR_ORDER_MISMATCH}:
                kind = "unpaired"
            elif all(x in {"missing partner in the same wave", "duplicate result in the same wave"}
                     for x in pair_problems.values()) and pair_problems:
                kind = "too-few-runs"
            for r in gl_ok + vx_ok:
                ex_item = {
                    "repo": repo, "run": r["run"], "tool": r["tool"], "slot": r.get("slot", "main"),
                    "cpuModel": cpu_key(r)[0], "selectedCpuModel": None,
                    "vcpus": cpu_key(r)[1], "ramMiB": (r.get("machine") or {}).get("ramMiB"),
                }
                if kind == "cpu-mismatch":
                    excluded_cpu_jobs.append(ex_item)
                excluded_runs.append(dict(ex_item, kind=kind, reason=pair_problems.get(r["run"], reason)))
            entry = dict(base, comparable=False, status="not comparable", notComparableKind=kind, reason=reason,
                         cpuModel=None, vcpus=None, validRuns={"golangci": 0, "vxc": 0},
                         excludedRuns=excluded_runs, **dict.fromkeys(PHASES))
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": kind, "reason": reason})
            continue

        selected_pairs = groups[cohort]
        models = cpu_models(selected_pairs)
        gl_use, vx_use = (list(seq) for seq in zip(*selected_pairs, strict=True))
        paired_golangci.extend(gl_use)
        chosen = {id(r) for pair in selected_pairs for r in pair}
        for r in gl_ok + vx_ok:
            if id(r) not in chosen:
                ex_item = {
                    "repo": repo, "run": r["run"], "tool": r["tool"], "slot": r.get("slot", "main"),
                    "cpuModel": cpu_key(r)[0], "selectedCpuModel": None,
                    "vcpus": cpu_key(r)[1], "ramMiB": (r.get("machine") or {}).get("ramMiB"),
                }
                excluded_runs.append(dict(ex_item, kind="unpaired",
                                          reason=pair_problems.get(r["run"], "outside the selected toolchain cohort or planned waves")))

        if len(gl_use) < MIN_RUNS or len(vx_use) < MIN_RUNS:
            reason = (
                f"fewer than {MIN_RUNS} valid same-job pairs "
                f"(golangci={len(gl_use)}, vxc={len(vx_use)})"
            )
            if pair_problems:
                reason += "; " + "; ".join(sorted(set(pair_problems.values())))
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="too-few-runs", reason=reason,
                         cpuModel=", ".join(models), cpuModels=models, vcpus=cohort[0],
                         validRuns={"golangci": len(gl_use), "vxc": len(vx_use)},
                         excludedRuns=excluded_runs, **dict.fromkeys(PHASES))
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "too-few-runs", "reason": reason})
            continue

        phase_blocks = {phase: compute_phase_block(gl_use, vx_use, phase, noise_bands) for phase in PHASES}

        entry = dict(
            base,
            comparable=True,
            status="comparable",
            notComparableKind=None,
            reason="",
            cpuModel=", ".join(models),
            cpuModels=models,
            vcpus=cohort[0],
            validRuns={"golangci": len(gl_use), "vxc": len(vx_use)},
            excludedRuns=excluded_runs,
            **phase_blocks,
        )
        repo_entries.append(entry)

        # Global-modal-CPU-only cross-check entry
        if {cpu_key(x) for pair in selected_pairs for x in pair} == {global_modal_key}:
            global_modal_repo_entries.append(dict(base, comparable=True, **phase_blocks))

    # Also include A/A-slot excluded CPU jobs (main-slot ones are already listed above)
    seen_ex = {(j["repo"], j["run"], j["tool"], j["slot"]) for j in excluded_cpu_jobs}
    sel_cpu = {
        (rn, tn): te.get("cpuModel")
        for rn, re_ in aa["repos"].items()
        for tn, te in re_["tools"].items()
    }
    for j in aa["excludedJobs"]:
        key = (j["repo"], j["run"], j["tool"], j["slot"])
        if ("CPU model" in j.get("reason", "") or "CPU cohorts" in j.get("reason", "")) and key not in seen_ex:
            seen_ex.add(key)
            excluded_cpu_jobs.append({
                "repo": j["repo"], "run": j["run"], "tool": j["tool"], "slot": j["slot"],
                "cpuModel": j["cpuModel"], "selectedCpuModel": sel_cpu.get((j["repo"], j["tool"])),
                "vcpus": j["vcpus"], "ramMiB": j.get("ramMiB"),
            })

    # Slower repos (wall time, outside A/A noise)
    slower_repos = {phase: [] for phase in PHASES}
    for phase in PHASES:
        for r in repo_entries:
            if not r["comparable"]:
                continue
            if r[phase]["verdict"]["wall"] == "vxc slower":
                slower_repos[phase].append({
                    "repo": r["repo"],
                    "cpuModel": r["cpuModel"],
                    "golangciWallMedS": r[phase]["golangci"]["wallS"]["median"],
                    "vxcWallMedS": r[phase]["vxc"]["wallS"]["median"],
                    "wallRatio": r[phase]["ratio"]["wall"],
                    "cpuRatio": r[phase]["ratio"]["cpu"],
                    "memRatio": r[phase]["ratio"]["mem"],
                })
        slower_repos[phase].sort(key=lambda x: x["wallRatio"] if x["wallRatio"] is not None else 999)

    runs_req = plan["runs"]
    header = (f"GitHub-hosted {EXPECTED_VCPUS}-vCPU runners, both tools in one job per repository and wave, "
              f"{runs_req} runs, median of same-job ratios; indicative")

    summary = {
        "schema": "vxaccept-bench/summary/2",
        "header": header,
        "meta": {
            "tag": meta.get("tag", ""),
            "vxcCommit": meta.get("commit", ""),
            "goVersion": go_versions.most_common(1)[0][0] if go_versions else meta.get("go", ""),
            "golangciVersion": gl_versions.most_common(1)[0][0] if gl_versions else meta.get("golangciLint", ""),
            "runsRequested": runs_req,
            "runUrl": args.run_url,
            "paritySource": args.parity_source,
            "runnerLabel": runner_label,
            "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "hardware": {
            "totalJobs": len(jobs),
            "vcpuExcludedJobs": len(excluded_jobs),
            "globalModalCpuModel": global_modal_key[0],
            "globalModalVcpus": global_modal_key[1],
            "cpuBreakdown": cpu_breakdown,
        },
        "aa": aa,
        "toolFailures": summarize_failures(all_failures),
        "overall": summarize_overall(repo_entries, len(plan.get("excluded", []))),
        "globalModalCpuOnly": summarize_overall(global_modal_repo_entries) if global_modal_repo_entries else None,
        "slowerRepos": slower_repos,
        "repos": repo_entries,
        "notComparableRepos": not_comparable_repos,
        "excluded": plan.get("excluded", []),
        "excludedCpuJobs": excluded_cpu_jobs,
    }

    summary_path = os.path.join(args.out, "bench-summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")

    with open(os.path.join(args.out, "paired-golangci.json"), "w", encoding="utf-8") as f:
        json.dump(paired_golangci, f)
        f.write("\n")

    full_md = render_markdown(summary)
    report_path = os.path.join(args.out, "bench-report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(full_md)

    step_summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary_path:
        md_for_step = full_md
        if len(md_for_step.encode("utf-8")) > 900_000:
            md_for_step = render_markdown(summary, max_excluded_rows=100)
        with open(step_summary_path, "a", encoding="utf-8") as f:
            f.write(md_for_step)

    print(
        f"bench-aggregate: wrote {summary_path} and {report_path} "
        f"(comparable={summary['overall']['comparableRepos']}/{summary['overall']['totalRepos']}, "
        f"excludedCpuJobs={len(excluded_cpu_jobs)})"
    )


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Reuse stored golangci-lint lines in a bench job instead of measuring golangci-lint again.

check: before timing the first side, find at least three distinct jobs matching the prepared record and toolchain.
       Require consistent findings. Print the reference and exit 0, or exit 3.
confirm: after the vxc side ran, check that vxc linted the same workload with the same Go and memory accounting as
       the stored lines, and write <out>/golangci-stored/stored.json even for a missing or unreadable vxc record.
report: verify the full set of matching committed lines against the pointer for each planned wave. Write JSON and a
       Markdown section. A wave counts only when its vxc record passes the aggregate's own same-work check (parity,
       typecheck, exit, findings proof, peer trace, workload, release), ran natively and found what the stored
       golangci-lint lines found in every phase. A failed or refused wave, inconsistent workload or diagnostics,
       or a non-comparable aggregate verdict prevents a repository median. Keep these rows apart from same-job pairs.
"""
import argparse
import glob
import importlib.util
import json
import math
import os
import statistics
import sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baseline_lookup as look  # noqa: E402
from bench_parity import readthrough_entries

PHASES = look.PHASES
MIN_JOBS = 3
ERROR_RUN = 48100731112
WORST_ERROR_PCT = {"cold": 28.97, "edit": 32.26, "noop": 36.85}
REFERENCE_KEYS = ("repo", "tool", "preset", "machine", "workload", "toolchain", "preflight", "lines", "identities")


def stored_lines(root, repo):
    rows = []
    for base in sorted(glob.glob(os.path.join(root, "baselines", "golangci-*", "*", "*"))):
        rows.extend(look.read_lines(base, repo))
    return rows


def valid_wall(r, phase):
    wall = (r.get(phase) or {}).get("wallS")
    return isinstance(wall, (float, int)) and math.isfinite(wall) and wall > 0


def reference(root, rec, lines=None, *, selected=None):
    rows = [r for r in stored_lines(root, rec["repo"])
            if (lines is None or look.line_id(r) in lines) and all(valid_wall(r, p) for p in PHASES)]
    tools = look.toolchain(rec)
    preflight = rec.get("preflight")
    res = look.lookup(rows, "golangci", rec.get("preset"), rec["machine"], look.workload(rec),
                      MIN_JOBS, tools, preflight=preflight, distinct_jobs=True, selected=selected)
    res.update(repo=rec["repo"], toolchain=tools, preflight=preflight)
    if not res["enough"]:
        return res
    for p in PHASES:
        identities = res["identities"][p]
        if len(identities) != 1 or None in json.loads(identities[0]):
            res.update(enough=False, problem=f"stored golangci-lint {p} findings differ or are incomplete")
            return res
    if not res["editNoopFindingsMatch"]:
        res.update(enough=False, problem="stored golangci-lint edited and unchanged diagnostics differ")
    return res


def check(args):
    rec = json.loads(Path(args.record).read_text())
    selected = [] if args.native is not None else None
    res = reference(args.root, rec, selected=selected)
    if res["enough"] and selected is not None:
        res["nativeShadow"] = {
            "matchingJobs": sum(bool(args.native) and r.get("native") == args.native for r in selected),
            "missingNativeLines": sum(not r.get("native") for r in selected),
        }
    print(json.dumps(res, sort_keys=True))
    return 0 if res["enough"] else 3


def verify_reference(root, rec, pointer, *, original_lines_only=False):
    if not isinstance(pointer.get("lines"), list):
        return None, ["missing stored line identities"]
    problems = []
    if look.workload(rec) != pointer.get("workload"):
        problems.append("vxc linted another workload than the stored lines")
    if look.machine_key(rec["machine"]) != pointer.get("machine"):
        problems.append("vxc ran on another machine than the stored lines")
    if look.toolchain(rec) != pointer.get("toolchain"):
        problems.append("Go, golangci-lint binary or memory accounting differs between vxc and the stored lines")
    if rec.get("preflight") != pointer.get("preflight"):
        problems.append("vxc preflight differs from the stored lines")
    if problems:
        return None, problems
    ref = reference(root, rec, pointer["lines"] if original_lines_only else None)
    if not ref["enough"]:
        return None, [ref.get("problem") or f"fewer than {MIN_JOBS} distinct measured jobs match the stored reference"]
    for key in REFERENCE_KEYS:
        if key == "lines":
            expected = Counter(json.dumps(line, sort_keys=True) for line in ref[key])
            actual = Counter(json.dumps(line, sort_keys=True) for line in pointer[key])
            if actual != expected:
                problems.append("stored lines differ from the full set of matching jobs")
        elif ref[key] != pointer.get(key):
            problems.append(f"stored {key} differs from the recomputed reference")
    return ref, problems


def aggregate_module():
    spec = importlib.util.spec_from_file_location("bench_aggregate", Path(__file__).with_name("bench-aggregate.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parity_map(args, pins):
    if args.preset:
        return {repo: {"repo": repo, "path": "vxc-readthrough", "verdict": "identical", "failed": [],
                       "commit": pin, "golangci": {}, "vxc": {}} for repo, pin in pins.items()}
    if not args.parity:
        return {}
    summary = json.loads(Path(args.parity).read_text())
    return readthrough_entries(summary)


def wave_problems(agg, rec, ref, p_entry):
    tool = rec["tool"]
    if int((rec.get("machine") or {}).get("vcpus") or 0) != agg.EXPECTED_VCPUS:
        return [f"{tool} ran with {(rec.get('machine') or {}).get('vcpus')} vCPUs, the aggregate expects {agg.EXPECTED_VCPUS}"]
    ok, reason = agg.check_record_same_work(rec, p_entry)
    if not ok:
        return [reason]
    problems = []
    for p in PHASES:
        if not valid_wall(rec, p):
            problems.append(f"{tool} {p} has no positive wall time")
        if tool == "vxc" and agg.execution_class(rec[p]) != "native":
            problems.append(f"vxc {p} did not run natively ({agg.execution_class(rec[p]) or 'no peer evidence'})")
        if ref is not None and json.loads(ref["identities"][p][0]) != look.identity(rec[p]):
            problems.append(f"vxc {p} findings differ from the stored golangci-lint findings")
    return problems


def check_live_waves(agg, records, runs, stored, p_entry, preset):
    """Check planned waves without a stored pointer as live pairs. Their times never enter the stored median."""
    waves = set(range(1, runs + 1)).difference(stored)
    live = {"golangci": [], "vxc": []}
    failed = set()
    problems = []
    for rec in records:
        if rec["run"] not in waves:
            continue
        reasons = wave_problems(agg, rec, None, p_entry)
        if (rec.get("preset") or "") != preset:
            reasons.append("record preset differs from frozen plan")
        if reasons:
            failed.add(rec["run"])
            problems.extend(f"wave {rec['run']}: {reason}" for reason in reasons)
        else:
            live[rec["tool"]].append(rec)
    groups, unpaired = agg.paired_by_job(live["golangci"], live["vxc"], runs)
    problems.extend(f"wave {w}: {unpaired[w]}" for w in waves - failed if w in unpaired)
    valid = []
    for pairs in groups.values():
        for gl, vx in pairs:
            differences = [p for p in PHASES if agg.phase_identity(gl[p]) != agg.phase_identity(vx[p])]
            if differences:
                problems.extend(f"wave {vx['run']}: {p} diagnostics differ between tools" for p in differences)
            else:
                valid.append(vx)
    return valid, problems


def confirm(args):
    ref = json.loads(Path(args.reference).read_text())
    out = {k: ref.get(k) for k in REFERENCE_KEYS}
    if "nativeShadow" in ref:
        out["nativeShadow"] = ref["nativeShadow"]
    out.update(jobId=args.job_id, run=args.run)
    try:
        vx = json.loads(Path(args.vxc_record).read_text())
        if not isinstance(vx, dict) or not isinstance(vx.get("machine"), dict) or not vx.get("repo"):
            raise ValueError("invalid record")
    except FileNotFoundError:
        problems = ["missing vxc record.json"]
    except (OSError, ValueError):
        problems = ["unreadable vxc record.json"]
    else:
        out.update(jobId=args.job_id or vx.get("jobId"), run=args.run or vx.get("run"))
        if (out["jobId"], out["run"]) != (vx.get("jobId"), vx.get("run")):
            problems = ["vxc record belongs to a different job or wave"]
        else:
            _, problems = verify_reference(args.root, vx, ref, original_lines_only=True)
    out.update(status="mismatch" if problems else "ok", problems=problems)
    d = Path(args.out, "golangci-stored")
    d.mkdir(parents=True, exist_ok=True)
    (d / "stored.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(f"bench-stored: {ref['repo']} {out['status']}" + (": " + "; ".join(problems) if problems else ""))
    return 0


def bounded_ratio(value, phase):
    error = Decimal(str(WORST_ERROR_PCT[phase])) / 100
    ratio = Decimal(str(value))
    unit = Decimal("0.0001")
    lo = (ratio * (1 - error)).quantize(unit, rounding=ROUND_FLOOR)
    hi = (ratio * (1 + error)).quantize(unit, rounding=ROUND_CEILING)
    return {"ratio": round(value, 4), "range": [float(lo), float(hi)]}


def phase_summary(ok, phase, minimum, *, consistent=True):
    waves, ratios = [], []
    for ref, rec in ok:
        stored = ref["phases"][phase]["wallS"]
        wall = rec[phase]["wallS"]
        ratio = stored["median"] / wall
        ratios.append(ratio)
        waves.append({"run": rec["run"], "machine": ref["machine"]["cpuModel"], "vxcWallS": wall,
                      "storedGolangciWallS": stored["median"], "storedSpreadPct": stored["spreadPct"],
                      "storedN": ref["n"], **bounded_ratio(ratio, phase)})
    out = {"waves": waves}
    if consistent and len(ratios) >= minimum:
        out.update(bounded_ratio(statistics.median(ratios), phase))
    return out


def format_ratio(data):
    lo, hi = data["range"]
    return f"{data['ratio']:.3f}x [{lo:.4f}, {hi:.4f}]"


def markdown(rows, minimum):
    errors = ", ".join(f"{p} {e:g}%" for p, e in WORST_ERROR_PCT.items())
    lines = ["", "## vxc against stored golangci-lint lines (not same-job pairs)", "",
             "Each ratio divides the stored golangci-lint wall median by live vxc wall time. "
             f"Each wave uses at least {MIN_JOBS} distinct jobs matching its machine, workload, toolchain and preflight. "
             f"Repository medians require at least {minimum} valid stored waves. All planned waves must pass "
             "with the same workload and diagnostics. A non-comparable aggregate verdict excludes the median.", "",
             f"Calibration compared 53 jobs from run {ERROR_RUN} with stored data excluding that run. "
             f"Ranges use the largest absolute relative error per phase, rounded up ({errors}). "
             "They describe historical variation.", "",
             "| Repository | Wave | Machine | Jobs | Cold vxc / stored (s) | Cold ratio | Edit ratio | Noop ratio |",
             "|---|---|---|---|---|---|---|---|"]
    for row in rows:
        cold = row.get("cold", {})
        for i, w in enumerate(cold.get("waves", [])):
            ratios = " | ".join(format_ratio(row[p]["waves"][i]) for p in PHASES)
            lines.append(f"| {row['repo']} | {w['run']} | {w['machine']} | {w['storedN']} | "
                         f"{w['vxcWallS']:.2f} / {w['storedGolangciWallS']:.2f} | {ratios} |")
        if "ratio" in cold:
            ratios = " | ".join(format_ratio(row[p]) for p in PHASES)
            lines.append(f"| {row['repo']} | Median | - | - | - | {ratios} |")
        for problem in row["problems"]:
            lines.append(f"| {row['repo']} | Excluded | {problem.replace('|', '/')} | - | - | - | - | - |")
    return lines


def report(args):
    agg = aggregate_module()
    plan = json.loads(Path(args.plan).read_text()) if args.plan else {}
    pins = {r["repo"]: r["commit"] for r in plan.get("repos", []) if r.get("commit")}
    preset = plan.get("preset") or ""
    pmap = parity_map(args, pins)
    records_path = Path(args.aggregate_records or Path(args.out, "all-records.json"))
    checked = agg.load_json(records_path)
    summary = records_path.with_name("bench-summary.json")
    verdicts = {r["repo"]: r for r in agg.load_json(summary)["repos"]} if summary.exists() else {}
    by_job = defaultdict(list)
    by_repo = defaultdict(list)
    for rec in checked:
        if rec.get("slot") != "main" or rec.get("jobKind") != "tools" or rec.get("tool") not in ("golangci", "vxc"):
            continue
        by_repo[rec["repo"]].append(rec)
        if rec["tool"] == "vxc" and rec.get("jobId"):
            by_job[rec["jobId"]].append(rec)
    refs = defaultdict(list)
    for f in sorted(Path(args.records).glob("**/golangci-stored/stored.json")):
        pointer = json.loads(f.read_text())
        refs[pointer.get("repo") or "unknown"].append(pointer)
    rows = []
    for repo, items in sorted(refs.items()):
        counts = Counter(s.get("run") for s in items)
        ok, problems = [], []
        for s in items:
            wave = s.get("run")
            records = by_job.get(s.get("jobId"), [])
            if s.get("status") != "ok":
                reasons = s.get("problems") or ["confirm failed"]
            elif repo not in pins:
                reasons = ["repository outside the plan"]
            elif type(wave) is not int or wave < 1 or wave > plan.get("runs", wave):
                reasons = ["wave outside the plan"]
            elif counts[wave] != 1:
                reasons = ["duplicate stored wave"]
            elif len(records) != 1 or records[0]["repo"] != repo or records[0]["run"] != wave:
                reasons = ["no unique matching vxc record in the aggregate"]
            elif records[0].get("commit") != pins[repo]:
                reasons = ["record pin differs from frozen plan"]
            elif (records[0].get("preset") or "") != preset or args.preset != preset:
                reasons = ["record or report preset differs from frozen plan"]
            else:
                rec = records[0]
                ref, reasons = verify_reference(args.root, rec, s)
                if not reasons:
                    reasons = wave_problems(agg, rec, ref, pmap.get(repo))
                if not reasons:
                    ok.append((ref, rec))
            problems.extend(f"wave {wave}: {reason}" for reason in reasons)
        matched = [rec for _, rec in ok]
        if repo in pins:
            live, errors = check_live_waves(agg, by_repo[repo], plan.get("runs", 0), counts, pmap.get(repo), preset)
            matched.extend(live)
            problems.extend(errors)
        verdict = verdicts.get(repo)
        if verdict and not verdict["comparable"]:
            kind = verdict.get("notComparableKind") or "not comparable"
            problems.append(f"no repository median: aggregate {kind}: {verdict.get('reason') or 'not comparable'}")
        if len({agg.work_key(rec) for rec in matched}) > 1:
            problems.append(f"no repository median: {agg.COHORT_WORK_DRIFT}")
        for p in PHASES:
            if len({agg.phase_identity(rec[p]) for rec in matched}) > 1:
                problems.append(f"no repository median: {p} diagnostics differ across matched waves")
        row = {"repo": repo, "waves": len(ok), "storedN": min((s["n"] for s, _ in ok), default=0),
               "machines": sorted({s["machine"]["cpuModel"] for s, _ in ok}),
               "storedRuns": sorted({u for s, _ in ok for u in s["runs"]}),
               "problems": sorted(set(problems))}
        if ok:
            row.update({p: phase_summary(ok, p, agg.MIN_RUNS, consistent=not problems) for p in PHASES})
        rows.append(row)
    out = {"schema": "vxaccept-bench/stored/2", "errorRun": ERROR_RUN, "worstErrorPct": WORST_ERROR_PCT, "repos": rows}
    Path(args.out, "bench-stored.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    sides = [side for items in refs.values() for side in items]
    if sides:
        shadows = [side["nativeShadow"] for side in sides if isinstance(side.get("nativeShadow"), dict)]
        matching_jobs = (shadow.get("matchingJobs") for shadow in shadows)
        missing_lines = (shadow.get("missingNativeLines") for shadow in shadows)
        native_matches = sum(type(n) is int and n >= MIN_JOBS for n in matching_jobs)
        native_missing = sum(n for n in missing_lines if type(n) is int)
        lines = markdown(rows, agg.MIN_RUNS)
        lines.extend([
            "",
            f"native shadow: {native_matches} of {len(sides)} reused sides have >={MIN_JOBS} stored jobs "
            f"with the live native; {native_missing} stored lines have no native",
        ])
        md = "\n".join(lines) + "\n"
        for target in filter(None, (Path(args.out, "bench-report.md"), os.environ.get("GITHUB_STEP_SUMMARY"))):
            with open(target, "a", encoding="utf-8") as f:
                f.write(md)
    print(f"bench-stored: {len(rows)} repositories against stored references, "
          f"{sum(1 for r in rows if r['problems'])} with a problem")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("root", help="the acceptance checkout holding baselines/")
    c.add_argument("--record", required=True, help="prepared workload, machine and toolchain from bench.sh")
    c.add_argument("--native", help="live native fingerprint for shadow counts")
    f = sub.add_parser("confirm")
    f.add_argument("root")
    f.add_argument("reference", help="the output of check")
    f.add_argument("vxc_record")
    f.add_argument("out", help="the job's output folder")
    f.add_argument("--run", type=int, help="planned wave, even if vxc wrote no record")
    f.add_argument("--job-id", help="pair job identity, even if vxc wrote no record")
    r = sub.add_parser("report")
    r.add_argument("records", help="the folder of downloaded job artifacts")
    r.add_argument("out", help="where bench-report.md is and bench-stored.json goes")
    r.add_argument("--root", default=Path(__file__).resolve().parents[2], help="trusted checkout holding baselines/")
    r.add_argument("--aggregate-records", help="all-records.json written by bench-aggregate.py (default: <out>/all-records.json)")
    r.add_argument("--plan", help="the run's plan.json, required to accept any wave")
    r.add_argument("--parity", help="the parity summary.json bench-aggregate.py used")
    r.add_argument("--parity-source", help="accepted and ignored, so the aggregate's arguments can be passed as they are")
    r.add_argument("--preset", default="")
    args = ap.parse_args(argv)
    return {"check": check, "confirm": confirm, "report": report}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())

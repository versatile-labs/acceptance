#!/usr/bin/env python3
"""Reuse stored golangci-lint lines in a bench job instead of measuring golangci-lint again.

check: before timing the first side, find three distinct jobs matching the prepared record and toolchain.
       Print the reference and exit 0, or exit 3.
confirm: after the vxc side ran, check that vxc linted the same workload with the same Go and memory accounting as
       the stored lines, and write <out>/golangci-stored/stored.json (status ok or mismatch).
report: reselect the committed lines and compare their medians with the checked vxc records. Write JSON and a
       Markdown section. A wave counts only when its vxc record passes the aggregate's own same-work check (parity,
       typecheck, exit, findings proof, peer trace, workload, release), ran natively and found what the stored
       golangci-lint lines found in every phase. These are never same-job pairs: the report keeps them apart.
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
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baseline_lookup as look  # noqa: E402

PHASES = look.PHASES
MIN_JOBS = 3
ERROR_RUN = 48100731112
WORST_ERROR_PCT = {"cold": 29.0, "edit": 32.3, "noop": 36.8}
REFERENCE_KEYS = ("repo", "tool", "preset", "machine", "workload", "toolchain", "lines", "identities")


def stored_lines(root, repo):
    rows = []
    for base in sorted(glob.glob(os.path.join(root, "baselines", "golangci-*", "*", "*"))):
        rows.extend(look.read_lines(base, repo))
    return rows


def valid_wall(r, phase):
    wall = (r.get(phase) or {}).get("wallS")
    return isinstance(wall, (float, int)) and math.isfinite(wall) and wall > 0


def reference(root, rec, lines=None):
    rows = [r for r in stored_lines(root, rec["repo"])
            if (lines is None or look.line_id(r) in lines) and all(valid_wall(r, p) for p in PHASES)]
    tools = look.toolchain(rec)
    res = look.lookup(rows, "golangci", rec.get("preset"), rec["machine"], look.workload(rec),
                      MIN_JOBS, tools, distinct_jobs=True)
    res.update(repo=rec["repo"], toolchain=tools)
    return res


def check(args):
    rec = json.loads(Path(args.record).read_text())
    res = reference(args.root, rec)
    print(json.dumps(res, sort_keys=True))
    return 0 if res["enough"] else 3


def verify_reference(root, rec, pointer):
    if not isinstance(pointer.get("lines"), list):
        return None, ["missing stored line identities"]
    problems = []
    if look.workload(rec) != pointer.get("workload"):
        problems.append("vxc linted another workload than the stored lines")
    if look.machine_key(rec["machine"]) != pointer.get("machine"):
        problems.append("vxc ran on another machine than the stored lines")
    if look.toolchain(rec) != pointer.get("toolchain"):
        problems.append("Go, golangci-lint binary or memory accounting differs between vxc and the stored lines")
    if problems:
        return None, problems
    ref = reference(root, rec, pointer["lines"])
    if not ref["enough"]:
        return None, [f"fewer than {MIN_JOBS} distinct measured jobs match the stored reference"]
    for key in REFERENCE_KEYS:
        if ref[key] != pointer.get(key):
            problems.append(f"stored {key} differs from the recomputed reference")
    return ref, problems


def aggregate_module():
    spec = importlib.util.spec_from_file_location("bench_aggregate", Path(__file__).with_name("bench-aggregate.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parity_map(args, plan):
    if args.preset:
        return {r["repo"]: {"repo": r["repo"], "path": "vxc-readthrough", "verdict": "identical", "failed": [],
                            "commit": r["commit"], "golangci": {}, "vxc": {}} for r in plan["repos"]}
    if not args.parity:
        return {}
    summary = json.loads(Path(args.parity).read_text())
    return {e["repo"]: e for e in summary.get("repos") or [] if e.get("path") == "vxc-readthrough"}


def wave_problems(agg, rec, ref, p_entry):
    if int((rec.get("machine") or {}).get("vcpus") or 0) != agg.EXPECTED_VCPUS:
        return [f"vxc ran with {(rec.get('machine') or {}).get('vcpus')} vCPUs, the aggregate expects {agg.EXPECTED_VCPUS}"]
    ok, reason = agg.check_record_same_work(rec, p_entry)
    if not ok:
        return [reason]
    problems = []
    for p in PHASES:
        if not valid_wall(rec, p):
            problems.append(f"vxc {p} has no positive wall time")
        if agg.execution_class(rec[p]) != "native":
            problems.append(f"vxc {p} did not run natively ({agg.execution_class(rec[p]) or 'no peer evidence'})")
        stored = (ref.get("identities") or {}).get(p) or []
        if len(stored) != 1:
            problems.append(f"stored golangci-lint {p} findings differ across their runs")
        elif json.loads(stored[0]) != look.identity(rec[p]):
            problems.append(f"vxc {p} findings differ from the stored golangci-lint findings")
    return problems


def confirm(args):
    ref = json.loads(Path(args.reference).read_text())
    vx = json.loads(Path(args.vxc_record).read_text())
    _, problems = verify_reference(args.root, vx, ref)
    out = {k: ref.get(k) for k in REFERENCE_KEYS}
    out.update(status="mismatch" if problems else "ok", problems=problems, jobId=vx.get("jobId"), run=vx.get("run"))
    d = Path(args.out, "golangci-stored")
    d.mkdir(parents=True, exist_ok=True)
    (d / "stored.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(f"bench-stored: {ref['repo']} {out['status']}" + (": " + "; ".join(problems) if problems else ""))
    return 0


def bounded_ratio(value, phase):
    error = WORST_ERROR_PCT[phase] / 100
    return {"ratio": round(value, 4), "range": [round(value * (1 - error), 4), round(value * (1 + error), 4)]}


def phase_summary(ok, phase, minimum):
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
    if len(ratios) >= minimum:
        out.update(bounded_ratio(statistics.median(ratios), phase))
    return out


def format_ratio(data):
    lo, hi = data["range"]
    return f"{data['ratio']:.3f}x [{lo:.3f}, {hi:.3f}]"


def markdown(rows, minimum):
    errors = ", ".join(f"{p} {e:g}%" for p, e in WORST_ERROR_PCT.items())
    lines = ["", "## vxc against stored golangci-lint lines (not same-job pairs)", "",
             "Each ratio divides the stored golangci-lint wall median by live vxc wall time. "
             f"Each wave uses at least {MIN_JOBS} distinct jobs matching its machine, workload and toolchain. "
             f"Repository medians require {minimum} valid waves.", "",
             f"Ranges apply the largest absolute relative error observed in 53 jobs of run {ERROR_RUN} "
             f"with that run excluded ({errors}). They describe historical variation.", "",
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
    pmap = parity_map(args, plan)
    checked = json.loads(Path(args.aggregate_records or Path(args.out, "all-records.json")).read_text())
    by_job = defaultdict(list)
    for rec in checked:
        if rec.get("tool") == "vxc" and rec.get("slot") == "main" and rec.get("jobKind") == "tools" and rec.get("jobId"):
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
            elif type(wave) is not int or wave < 1 or wave > plan.get("runs", wave):
                reasons = ["wave outside the plan"]
            elif counts[wave] != 1:
                reasons = ["duplicate stored wave"]
            elif len(records) != 1 or records[0]["repo"] != repo or records[0]["run"] != wave:
                reasons = ["no unique matching vxc record in the aggregate"]
            else:
                rec = records[0]
                ref, reasons = verify_reference(args.root, rec, s)
                if not reasons:
                    reasons = wave_problems(agg, rec, ref, pmap.get(repo))
                if not reasons:
                    ok.append((ref, rec))
            problems.extend(f"wave {wave}: {reason}" for reason in reasons)
        row = {"repo": repo, "waves": len(ok), "storedN": min((s["n"] for s, _ in ok), default=0),
               "machines": sorted({s["machine"]["cpuModel"] for s, _ in ok}),
               "storedRuns": sorted({u for s, _ in ok for u in s["runs"]}),
               "problems": sorted(set(problems))}
        if ok:
            row.update({p: phase_summary(ok, p, agg.MIN_RUNS) for p in PHASES})
        rows.append(row)
    out = {"schema": "vxaccept-bench/stored/2", "errorRun": ERROR_RUN, "worstErrorPct": WORST_ERROR_PCT, "repos": rows}
    Path(args.out, "bench-stored.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    lines = markdown(rows, agg.MIN_RUNS)
    md = "\n".join(lines) + "\n"
    if rows:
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
    f = sub.add_parser("confirm")
    f.add_argument("root")
    f.add_argument("reference", help="the output of check")
    f.add_argument("vxc_record")
    f.add_argument("out", help="the job's output folder")
    r = sub.add_parser("report")
    r.add_argument("records", help="the folder of downloaded job artifacts")
    r.add_argument("out", help="where bench-report.md is and bench-stored.json goes")
    r.add_argument("--root", default=Path(__file__).resolve().parents[2], help="trusted checkout holding baselines/")
    r.add_argument("--aggregate-records", help="all-records.json written by bench-aggregate.py (default: <out>/all-records.json)")
    r.add_argument("--plan", help="the run's plan.json (needed with --preset)")
    r.add_argument("--parity", help="the parity summary.json bench-aggregate.py used")
    r.add_argument("--parity-source", help="accepted and ignored, so the aggregate's arguments can be passed as they are")
    r.add_argument("--preset", default="")
    args = ap.parse_args(argv)
    return {"check": check, "confirm": confirm, "report": report}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())

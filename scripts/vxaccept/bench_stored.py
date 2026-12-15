#!/usr/bin/env python3
"""Reuse stored golangci-lint lines in a bench job instead of measuring golangci-lint again.

check: before any side runs, find at least --min usable golangci lines of the repository measured on this machine
       with this golangci-lint binary and this Go; prints the reference and exits 0, or exits 3.
confirm: after the vxc side ran, check that vxc linted the same workload with the same Go and memory accounting as
       the stored lines, and write <out>/golangci-stored/stored.json (status ok or mismatch).
report: after bench-aggregate.py, compare the live vxc records with their stored references; writes JSON and a
       Markdown section. A wave counts only when its vxc record passes the aggregate's own same-work check (parity,
       typecheck, exit, findings proof, peer trace, workload, release), ran natively and found what the stored
       golangci-lint lines found in every phase. These are never same-job pairs: the report keeps them apart.
"""
import argparse
import glob
import importlib.util
import json
import os
import statistics
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baseline_lookup as look  # noqa: E402

PHASES = look.PHASES
MARGIN = 0.19


def stored_lines(root, repo):
    rows = []
    for base in sorted(glob.glob(os.path.join(root, "baselines", "golangci-*", "*", "*"))):
        rows.extend(look.read_lines(base, repo))
    return rows


def check(args):
    tools = {"golangciSha256": args.golangci_sha, "runnerGoVersion": args.go}
    rows = [r for r in stored_lines(args.root, args.repo) if all(r.get(k) == v for k, v in tools.items())]
    machine = json.loads(Path(args.machine).read_text()) if args.machine else look.this_machine()
    res = look.lookup(rows, "golangci", args.preset, machine, None, args.min)
    res["repo"] = args.repo
    res["toolchain"] = tools
    print(json.dumps(res, sort_keys=True))
    return 0 if res["enough"] and "problem" not in res else 3


def aggregate_module():
    spec = importlib.util.spec_from_file_location("bench_aggregate", Path(__file__).with_name("bench-aggregate.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parity_map(args):
    if args.preset:
        plan = json.loads(Path(args.plan).read_text())
        return {r["repo"]: {"repo": r["repo"], "path": "vxc-readthrough", "verdict": "identical", "failed": [],
                            "commit": r["commit"], "golangci": {}, "vxc": {}} for r in plan["repos"]}
    if not args.parity:
        return {}
    summary = json.loads(Path(args.parity).read_text())
    return {e["repo"]: e for e in summary.get("repos") or [] if e.get("path") == "vxc-readthrough"}


def wave_problems(agg, rec, ref, p_entry):
    if rec is None:
        return ["the vxc record is not in the aggregate's records"]
    if int((rec.get("machine") or {}).get("vcpus") or 0) != agg.EXPECTED_VCPUS:
        return [f"vxc ran with {(rec.get('machine') or {}).get('vcpus')} vCPUs, the aggregate expects {agg.EXPECTED_VCPUS}"]
    ok, reason = agg.check_record_same_work(rec, p_entry)
    if not ok:
        return [reason]
    problems = []
    for p in PHASES:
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
    problems = []
    if look.workload(vx) != ref.get("workload"):
        problems.append("vxc linted another workload than the stored lines")
    if look.machine_key(vx.get("machine") or {}) != ref.get("machine"):
        problems.append("vxc ran on another machine than the stored lines")
    rows = [r for r in stored_lines(args.root, ref["repo"]) if r.get("runUrl") in set(ref.get("runs") or [])]
    want = {k: vx.get(k) for k in ("goVersion", "runnerGoVersion", "memSource", "golangciSha256")}
    if not rows or any({k: r.get(k) for k in want} != want for r in rows):
        problems.append("Go, golangci-lint binary or memory accounting differs between vxc and the stored lines")
    out = dict(ref, status="mismatch" if problems else "ok", problems=problems, jobId=vx.get("jobId"),
               run=vx.get("run"), vxcRecord=os.path.relpath(args.vxc_record, args.out))
    d = Path(args.out, "golangci-stored")
    d.mkdir(parents=True, exist_ok=True)
    (d / "stored.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(f"bench-stored: {ref['repo']} {out['status']}" + (": " + "; ".join(problems) if problems else ""))
    return 0


def report(args):
    agg = aggregate_module()
    pmap = parity_map(args)
    checked = json.loads(Path(args.aggregate_records or Path(args.out, "all-records.json")).read_text())
    by_job = {r.get("jobId"): r for r in checked if r.get("tool") == "vxc" and r.get("slot", "main") == "main"}
    refs = {}
    for f in sorted(glob.glob(os.path.join(args.records, "**", "golangci-stored", "stored.json"), recursive=True)):
        s = json.loads(Path(f).read_text())
        rec = by_job.get(s.get("jobId"))
        if s["status"] == "ok":
            s["problems"] = wave_problems(agg, rec, s, pmap.get(s["repo"]))
        refs.setdefault(s["repo"], []).append((s, rec))
    rows = []
    for repo, items in sorted(refs.items()):
        bad = [s["problems"] or ["confirm failed"] for s, v in items if s["status"] != "ok" or s["problems"]]
        ok = [(s, v) for s, v in items if s["status"] == "ok" and not s["problems"]]
        row = {"repo": repo, "waves": len(ok), "storedN": min(s["n"] for s, _ in items),
               "machines": sorted({s["machine"]["cpuModel"] for s, _ in ok}),
               "storedRuns": sorted({u for s, _ in ok for u in s["runs"]}),
               "problems": sorted({p for b in bad for p in b})}
        if ok and not bad:
            for p in PHASES:
                waves = [{"run": v.get("run"), "machine": s["machine"]["cpuModel"], "vxcWallS": v[p]["wallS"],
                          "storedGolangciWallS": s["phases"][p]["wallS"]["median"],
                          "storedSpreadPct": s["phases"][p]["wallS"]["spreadPct"]} for s, v in ok]
                ratios = [w["storedGolangciWallS"] / w["vxcWallS"] for w in waves if w["vxcWallS"]]
                speed = round(statistics.median(ratios), 2) if ratios else None
                row[p] = {"waves": waves, "speedup": speed,
                          "speedupRange": [round(min(ratios), 2), round(max(ratios), 2)] if ratios else None,
                          "withinMargin": speed is not None and 1 / (1 + MARGIN) <= speed <= 1 + MARGIN}
        rows.append(row)
    out = {"schema": "vxaccept-bench/stored/1", "marginPct": MARGIN * 100, "repos": rows}
    Path(args.out, "bench-stored.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    lines = ["", "## vxc against stored golangci-lint lines (not same-job pairs)", "",
             f"golangci-lint was not run again for {len(rows)} repositories: their reference is the median of at least 3 "
             "golangci-lint lines measured earlier on the same machine (CPU model, vCPUs, RAM, cloud, GOMAXPROCS) with "
             "the same golangci-lint binary, Go and workload. Checked against golangci-lint measured live in the same "
             "jobs (run 48100731112, its own lines left out), the stored median was 2.1% off at the median and within "
             f"{MARGIN * 100:.0f}% for 90% of 53 jobs, so a speedup within that margin is marked a tie; the headline "
             "above counts only same-job pairs.", "",
             "Each wave is compared with the stored lines of the machine it ran on; the speedup is the median of the "
             "per-wave ratios.", "",
             "| Repository | Wave: machine, cold vxc / stored golangci | Stored lines (fewest) | Cold speedup | Problem |",
             "|---|---|---|---|---|"]
    for r in rows:
        c = r.get("cold") or {}
        cell = "<br>".join(f"{w['run']}: {w['machine']}, {w['vxcWallS']:.2f}s / {w['storedGolangciWallS']:.2f}s"
                           for w in c.get("waves", [])) or "-"
        speed = "-"
        if c.get("speedup"):
            lo, hi = c["speedupRange"]
            speed = f"{c['speedup']}x" + (f" ({lo} to {hi})" if lo != hi else "") + (" tie, within margin" if c["withinMargin"] else "")
        lines.append(f"| {r['repo']} | {cell} | {r['storedN']} | {speed} | {'; '.join(r['problems']) or '-'} |")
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
    c.add_argument("repo")
    c.add_argument("--preset", default="")
    c.add_argument("--golangci-sha", required=True)
    c.add_argument("--go", required=True, help="go version output of the runner, as bench.sh records runnerGoVersion")
    c.add_argument("--min", type=int, default=3)
    c.add_argument("--machine", help="a JSON file with a record's machine object; default: this machine")
    f = sub.add_parser("confirm")
    f.add_argument("root")
    f.add_argument("reference", help="the output of check")
    f.add_argument("vxc_record")
    f.add_argument("out", help="the job's output folder")
    r = sub.add_parser("report")
    r.add_argument("records", help="the folder of downloaded job artifacts")
    r.add_argument("out", help="where bench-report.md is and bench-stored.json goes")
    r.add_argument("--aggregate-records", help="all-records.json written by bench-aggregate.py (default: <out>/all-records.json)")
    r.add_argument("--plan", help="the run's plan.json (needed with --preset)")
    r.add_argument("--parity", help="the parity summary.json bench-aggregate.py used")
    r.add_argument("--parity-source", help="accepted and ignored, so the aggregate's arguments can be passed as they are")
    r.add_argument("--preset", default="")
    args = ap.parse_args(argv)
    return {"check": check, "confirm": confirm, "report": report}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())

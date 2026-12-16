"""Aggregates the per-job cell records of a vxtest-bench run into results.json and report.md."""
import argparse, glob, json, os, statistics
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--records", required=True)
ap.add_argument("--plan", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--run-url", default="")
ap.add_argument("--run-id", default=os.getenv("GITHUB_RUN_ID"))
ap.add_argument("--baseline-root", type=Path, default=Path(__file__).resolve().parents[2])
ap.add_argument("--meta", default="")
ap.add_argument("--build", default="{}")
a = ap.parse_args()
build = json.loads(a.build)
SCEN = ["full-cold", "pr-cold", "pr-warm", "rerun"]
plan = json.load(open(a.plan))
planned = sorted({m["r"] for m in plan["matrix"]["include"]})

cells, parity, meta = [], [], {}
for d in sorted(glob.glob(os.path.join(a.records, "vxtbench-r*"))):
    rep = None
    p = os.path.join(d, "cells.jsonl")
    if os.path.exists(p):
        for ln in open(p):
            c = json.loads(ln)
            cells.append(c)
    mp = os.path.join(d, "meta.json")
    if os.path.exists(mp):
        m = json.load(open(mp))
        meta.setdefault(m["repo"], m)
    pp = os.path.join(d, "parity.json")
    if os.path.exists(pp) and os.path.exists(mp):
        m = json.load(open(mp))
        for r in json.load(open(pp)):
            r["repo"], r["rep"] = m["repo"], m["rep"]
            parity.append(r)

med = statistics.median
rows = []
for repo in planned:
    for sc in SCEN:
        g = [c for c in cells if c["repo"] == repo and c["scenario"] == sc and c.get("tag") == "t" and c["tool"] == "go" and c["status"] == "ok"]
        v = [c for c in cells if c["repo"] == repo and c["scenario"] == sc and c.get("tag") == "t" and c["tool"] == "vx" and c["status"] == "ok"]
        skipped = sorted({c.get("reason", "") for c in cells if c["repo"] == repo and c["scenario"] in (sc, "all") and c["status"] == "skipped"})
        row = {"repo": repo, "scenario": sc, "reps_go": len(g), "reps_vx": len(v), "skipped": skipped}
        if g and v:
            gw = med([c["wall"] for c in g]); vw = med([c["wall"] for c in v])
            gc = med([c["cpu"] for c in g]); vc = med([c["cpu"] for c in v])
            gm = med([c["cg_peak_kb"] or c["rss_kb"] for c in g]); vm = med([c["cg_peak_kb"] or c["rss_kb"] for c in v])
            row.update(go_wall=gw, vx_wall=vw, ratio=vw / gw if gw else None, go_cpu=gc, vx_cpu=vc, go_mem_mb=gm / 1024, vx_mem_mb=vm / 1024,
                       timeouts={"go": sum(c["timeout"] for c in g), "vx": sum(c["timeout"] for c in v)},
                       oom={"go": sum(c["oom"] for c in g), "vx": sum(c["oom"] for c in v)},
                       vx_stderr=[c["stderr_tail"] for c in v][:1])
        pr = [r for r in parity if r["repo"] == repo and r["scenario"] == sc]
        bad = [r for r in pr if not r["ok"]]
        row["parity_checked"] = len(pr)
        row["parity_ok"] = not bad and bool(pr)
        row["parity_fail"] = [{"rep": r["rep"], "diffs": r["diffs"][:5]} for r in bad]
        rows.append(row)


def phases(r):
    out_ = []
    for d in sorted(glob.glob(os.path.join(a.records, "vxtbench-r*-" + r["repo"].replace("/", "__")))):
        tp = os.path.join(d, "raw", f"trace-{r['scenario']}.json")
        if not os.path.exists(tp):
            continue
        ph = json.load(open(tp)).get("phases", {})
        tot = sum(v.get("wall_s", 0) for v in ph.values()) or 1
        top = sorted(ph.items(), key=lambda kv: -kv[1].get("wall_s", 0))[:4]
        txt = ", ".join(f"{k} {v['wall_s']:.1f}s wall/{v['cpu_s']:.1f}s cpu ({v.get('cached',0)}/{v.get('actions',0)} cached)" for k, v in top)
        out_.append(f"{os.path.basename(d)} vxtest phases: {txt}; likely cause: {top[0][0]} phase dominates ({100*top[0][1]['wall_s']/tot:.0f}%)" if top else "")
    return out_


def verdict(r):
    x = r.get("ratio")
    if x is None:
        return "n/a"
    return "win" if x < 0.95 else ("loss" if x > 1.05 else "tie")


summary = {}
for sc in SCEN:
    rs = [r for r in rows if r["scenario"] == sc and r.get("ratio") is not None]
    vs = [verdict(r) for r in rs]
    summary[sc] = {"repos": len(rs), "wins": vs.count("win"), "ties": vs.count("tie"), "losses": vs.count("loss"),
                   "median_ratio": med([r["ratio"] for r in rs]) if rs else None,
                   "median_cpu_ratio": med([r["vx_cpu"] / r["go_cpu"] for r in rs if r["go_cpu"]]) if rs else None,
                   "median_mem_ratio": med([r["vx_mem_mb"] / r["go_mem_mb"] for r in rs if r["go_mem_mb"]]) if rs else None,
                   "parity_failures": sum(1 for r in rows if r["scenario"] == sc and r["parity_fail"])}
missing = [r for r in rows if r.get("ratio") is None]
os.makedirs(a.out, exist_ok=True)
json.dump({"run_url": a.run_url, "planned_repos": planned, "reps": plan["reps"], "build": build, "summary": summary, "rows": rows, "meta": meta},
          open(os.path.join(a.out, "results.json"), "w"), indent=1)


def f(x, n=1):
    return "-" if x is None else f"{x:.{n}f}"


md = [f"# vxtest vs go test", "", f"Run: {a.run_url}", f"Repositories planned: {len(planned)}, repetitions: {plan['reps']}", ""]
md += [f"Measured: vxc {build.get('vxc_sha', 'unknown')} (ref {build.get('vxc_ref', 'unknown')}), {build.get('vxtest_version', 'unknown')}, go {build.get('go_version', 'unknown')}, runner image {build.get('runner_image', 'unknown')}", f"Inputs: repos={build.get('repos', '')!r} exclude={build.get('exclude', '')!r} reps={build.get('reps', '')} short={build.get('short', '')}", ""]
md += ["| scenario | repos | wins | ties | losses | median wall ratio | median CPU ratio | median memory ratio | parity failures |", "|---|---|---|---|---|---|---|---|---|"]
for sc in SCEN:
    s = summary[sc]
    md.append(f"| {sc} | {s['repos']} | {s['wins']} | {s['ties']} | {s['losses']} | {f(s['median_ratio'],2)} | {f(s['median_cpu_ratio'],2)} | {f(s['median_mem_ratio'],2)} | {s['parity_failures']} |")
md += ["", "Ratio = vxtest median wall / go test median wall (below 1 is faster). win < 0.95, loss > 1.05, tie otherwise.", ""]
for sc in SCEN:
    md += [f"## {sc}", "", "| repo | go test wall s | vxtest wall s | ratio | go CPU s | vxtest CPU s | go mem MB | vxtest mem MB | parity | reps |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["scenario"] != sc:
            continue
        if r.get("ratio") is None:
            why = "; ".join(r["skipped"]) or "no result"
            md.append(f"| {r['repo']} | - | - | - | - | - | - | - | - | {why} |")
            continue
        par = "ok" if r["parity_ok"] else ("DIFF" if r["parity_fail"] else "unchecked")
        t = r["timeouts"]
        flag = " (timeout)" if t["go"] or t["vx"] else ""
        md.append(f"| {r['repo']} | {f(r['go_wall'])} | {f(r['vx_wall'])} | {f(r['ratio'],2)}{flag} | {f(r['go_cpu'])} | {f(r['vx_cpu'])} | {f(r['go_mem_mb'],0)} | {f(r['vx_mem_mb'],0)} | {par} | {r['reps_go']}/{r['reps_vx']} |")
    md.append("")
md += ["## Losses (vxtest slower than go test)", ""]
losses = [r for r in rows if verdict(r) == "loss"]
if not losses:
    md.append("None.")
for r in sorted(losses, key=lambda r: -r["ratio"]):
    md.append(f"- {r['repo']} {r['scenario']}: ratio {r['ratio']:.2f} (go {r['go_wall']:.1f}s, vxtest {r['vx_wall']:.1f}s)")
    for rec in phases(r):
        md.append(f"    - {rec}")
md += ["", "## Parity differences", ""]
pf = [r for r in rows if r["parity_fail"]]
if not pf:
    md.append("None.")
for r in pf:
    for p in r["parity_fail"]:
        md.append(f"- {r['repo']} {r['scenario']} rep {p['rep']}: " + " | ".join(p["diffs"][:3]))
md += ["", "## Not measured", ""]
nm = [r for r in rows if r.get("ratio") is None]
if not nm:
    md.append("None.")
for r in nm:
    md.append(f"- {r['repo']} {r['scenario']}: {'; '.join(r['skipped']) or 'no result'}")
try:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import shadow

    run_id = int(a.run_id) if a.run_id else None
    repetitions = {repo: set() for repo in planned}
    for job in plan["matrix"]["include"]:
        repetitions[job["r"]].add(job["rep"])
    reuse = shadow.build_shadow(Path(a.records), a.baseline_root, run_id, repetitions, rows, verdict)
    shadow_md = shadow.markdown(reuse)
except Exception as exc:
    reuse = {"error": f"{type(exc).__name__}: {exc}"}
    shadow_md = ["", "## go test reuse shadow", "", f"Shadow failed: {reuse['error']}. Measurements are unaffected."]
try:
    Path(a.out, "go-test-shadow.json").write_text(json.dumps(reuse, indent=2, sort_keys=True) + "\n")
except Exception as exc:
    shadow_md += ["", f"Could not write go-test-shadow.json: {exc}"]
open(os.path.join(a.out, "report.md"), "w").write("\n".join(md + shadow_md) + "\n")
print("\n".join(md[:14]))

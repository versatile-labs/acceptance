"""Aggregates the per-job records of a vxtest-bench vet run into results.json, measure.jsonl and report.md."""
import argparse, glob, json, os, statistics

ap = argparse.ArgumentParser()
ap.add_argument("--records", required=True)
ap.add_argument("--plan", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--run-url", default="")
a = ap.parse_args()
SCEN = ["cold", "empty-vx-go-warm", "gocache-restored", "after-vxlint", "warm"]
TITLE = {"cold": "all cold", "empty-vx-go-warm": "vxtest cache empty, go GOCACHE warm",
         "gocache-restored": "GOCACHE restored from an earlier vxtest run, vxtest result cache empty", "after-vxlint": "after vxlint ./...", "warm": "warm"}
plan = json.load(open(a.plan))
planned = sorted({m["r"] for m in plan["matrix"]["include"]})
cells, parity, meta = [], [], {}
for d in sorted(glob.glob(os.path.join(a.records, "vxtbench-r*"))):
    p = os.path.join(d, "cells.jsonl")
    if os.path.exists(p):
        cells += [json.loads(l) for l in open(p)]
    mp = os.path.join(d, "meta.json")
    if os.path.exists(mp):
        m = json.load(open(mp))
        meta.setdefault(m["repo"], m)
        pp = os.path.join(d, "parity.json")
        if os.path.exists(pp):
            for r in json.load(open(pp)):
                r["repo"], r["rep"] = m["repo"], m["rep"]
                parity.append(r)

med = statistics.median
VARIANTS = [("go-test", "go", "on", "go test (vet on)"), ("go-test", "go", "off", "go test (vet off)")]
for build in ("go", "native"):
    for vet in ("off", "go", "vxlint"):
        VARIANTS.append(("vxtest", build, vet, f"vxtest -build {build} -vet {vet}"))


def mem(c):
    return (c["cg_peak_kb"] or c["rss_kb"]) * 1024


def key(c):
    return (c["repo"], c["scenario"], c["variant"], c["build"], c["vet"])


timed = {}
skips = {}
for c in cells:
    if c["status"] == "ok" and c.get("tag") == "t":
        timed.setdefault(key(c), []).append(c)
    elif c["status"] == "skipped":
        skips.setdefault(key(c), set()).add(c.get("reason", ""))

rows, records = [], []
for repo in planned:
    for sc in SCEN:
        for variant, build, vet, label in VARIANTS:
            cs = timed.get((repo, sc, variant, build, vet), [])
            row = {"repo": repo, "scenario": sc, "label": label, "n": len(cs), "note": "; ".join(sorted(skips.get((repo, sc, variant, build, vet), [])))}
            if cs:
                w = [c["wall"] for c in cs]
                m = [mem(c) for c in cs]
                row.update(wall_ms_median=med(w) * 1000, wall_ms_min=min(w) * 1000, wall_ms_max=max(w) * 1000,
                           rss_mib_median=med(m) / 1048576, rss_mib_max=max(m) / 1048576,
                           rc=sorted({c["rc"] for c in cs}), timeouts=sum(c["timeout"] for c in cs))
                m0 = meta.get(repo, {})
                records.append({"schema": "measure/1", "tool": variant, "tool_version": "", "scenario": f"vet-{sc}", "commit": m0.get("pin", ""),
                                "binary_sha256": "", "corpus": repo, "corpus_tree": m0.get("pin", ""), "mode": f"build={build},vet={vet}", "n": len(cs),
                                "samples": {"wall_s": w, "cpu_s": [c["cpu"] for c in cs], "peak_rss_bytes": m},
                                "work": {"exit": cs[0]["rc"], "counters": {}}, "env": {"go": m0.get("go", "")},
                                "method": cs[0].get("mem_method", "wait4")})
            rows.append(row)

pfail = [r for r in parity if r["status"] == "diff"]
os.makedirs(a.out, exist_ok=True)
json.dump({"run_url": a.run_url, "planned_repos": planned, "reps": plan["reps"], "rows": rows, "parity": parity, "meta": meta},
          open(os.path.join(a.out, "results.json"), "w"), indent=1)
with open(os.path.join(a.out, "measure.jsonl"), "w") as fh:
    for r in records:
        fh.write(json.dumps(r) + "\n")
if pfail:
    open(os.path.join(a.out, "parity.fail"), "w").write("\n".join(f"{r['repo']} {r['label']} {r['engine']}" for r in pfail) + "\n")


def f(x, n=0):
    return "-" if x is None else f"{x:.{n}f}"


md = ["# vxtest vet engines", "", f"Run: {a.run_url}", f"Repetitions planned: {plan['reps']}. Wall in ms (median, min-max), peak RSS in MiB (median). Main rows: `-build go`.", ""]
for repo in planned:
    md += [f"## {repo}", ""]
    for sc in SCEN:
        md += [f"### {TITLE[sc]}", "", "| variant | n | wall ms median | wall ms min-max | peak RSS MiB | note |", "|---|---|---|---|---|---|"]
        for r in rows:
            if r["repo"] != repo or r["scenario"] != sc:
                continue
            if r["n"] == 0:
                if r["note"] or r["label"].startswith("vxtest"):
                    md.append(f"| {r['label']} | 0 | - | - | - | {r['note'] or 'no result'} |")
                continue
            flag = "n<5" if r["n"] < 5 else ""
            if r["timeouts"]:
                flag += " timeout"
            md.append(f"| {r['label']} | {r['n']} | {f(r['wall_ms_median'])} | {f(r['wall_ms_min'])}-{f(r['wall_ms_max'])} | {f(r['rss_mib_median'])} | {flag.strip()} |")
        md.append("")
md += ["## Parity: go test against each vxtest vet engine", "", "| repo | rep | tree | engine | result | differences |", "|---|---|---|---|---|---|"]
for r in sorted(parity, key=lambda r: (r["repo"], r["rep"], r["label"], r["engine"])):
    md.append(f"| {r['repo']} | {r['rep']} | {r['label']} | {r['engine']} | {r['status']} | {'; '.join(r['diffs'])[:300]} |")
md += ["", "Parity failures: " + (str(len(pfail)) if pfail else "none") + ". `unavailable` means the engine is not in the vxc ref under test; it is not a failure.", ""]
slow = []
for repo in planned:
    ref = next((r for r in rows if r["repo"] == repo and r["scenario"] == "warm" and r["label"] == "go test (vet on)" and r["n"]), None)
    for r in rows:
        if ref and r["repo"] == repo and r["scenario"] == "warm" and r["label"].startswith("vxtest") and r["n"] and r["wall_ms_median"] > ref["wall_ms_median"]:
            slow.append(f"{repo} {r['label']}: {r['wall_ms_median']:.0f} ms against go test {ref['wall_ms_median']:.0f} ms")
md += ["## Warm guard", "", "A warm vxtest run slower than the cached go test run: " + ("none" if not slow else "; ".join(slow)), ""]
if slow:
    open(os.path.join(a.out, "warm.fail"), "w").write("\n".join(slow) + "\n")
heavy = []
for repo in planned:
    for sc in SCEN:
        ref = next((r for r in rows if r["repo"] == repo and r["scenario"] == sc and r["label"] == "go test (vet on)" and r["n"]), None)
        for r in rows:
            if ref and r["repo"] == repo and r["scenario"] == sc and r["label"] == "vxtest -build native -vet vxlint" and r["n"] and r["rss_mib_median"] > ref["rss_mib_median"]:
                heavy.append(f"{repo} {TITLE[sc]}: {r['rss_mib_median']:.0f} MiB against go test {ref['rss_mib_median']:.0f} MiB")
md += ["## Memory guard", "", "A vxtest vxlint run with a higher median peak RSS than go test (vet on): " + ("none" if not heavy else "; ".join(heavy)), ""]
if heavy:
    open(os.path.join(a.out, "rss.fail"), "w").write("\n".join(heavy) + "\n")
open(os.path.join(a.out, "report.md"), "w").write("\n".join(md) + "\n")
print("\n".join(md[:12]))

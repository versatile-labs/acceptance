#!/usr/bin/env python3
"""usage: sweep-aggregate.py <records-dir> <out-dir>
Reads every record.json under <records-dir>, writes <out-dir>/summary.md and <out-dir>/sweep.json.
A ratio (golangci-lint over vxc, higher is faster) counts only for a repository whose outputs are equivalent."""
import json, sys, glob, os, statistics, math


def med(xs):
    return statistics.median(xs) if xs else None


def pct(xs, p):
    if not xs:
        return None
    xs = sorted(xs)
    k = (len(xs) - 1) * p / 100
    lo, hi = math.floor(k), math.ceil(k)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def geo(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else None


def secs(x):
    if x is None:
        return "-"
    if x >= 3600:
        return f"{x/3600:.2f} h"
    if x >= 120:
        return f"{x/60:.1f} min"
    return f"{x:.2f} s"


def x_(r):
    return "-" if r is None else (f"{r:.1f}x" if r < 100 else f"{r:.0f}x")


CELLS = [("lint", "cold"), ("lint", "warm"), ("lint", "hot"), ("fmt", "cold"), ("fmt", "hot")]
NAMES = {"lint-cold": "vxlint cold (no cache)", "lint-warm": "vxlint warm (build cache, no result cache)",
         "lint-hot": "vxlint hot (rerun, all caches)", "fmt-cold": "vxfmt cold (check mode)",
         "fmt-hot": "vxfmt hot (rerun, all caches)"}

recs = []
for p in sorted(glob.glob(os.path.join(sys.argv[1], "**", "record.json"), recursive=True)):
    try:
        recs.append(json.load(open(p)))
    except Exception as e:
        print("unreadable", p, e, file=sys.stderr)
out = sys.argv[2]
os.makedirs(out, exist_ok=True)


def cell(r, k, p):
    c = (r.get(k) or {}).get("cells", {}).get(p)
    if not c or not c.get("gl") or not c.get("vx"):
        return None
    gl = [x for x in c["gl"] if x["rc"] in (0, 1)]
    vx = [x for x in c["vx"] if x["rc"] in (0, 1)]
    if not gl or not vx:
        return None
    d = {"n_gl": len(gl), "n_vx": len(vx)}
    for m in ("wall", "cpu", "rss_kb"):
        d["gl_" + m] = med([x[m] for x in gl])
        d["vx_" + m] = med([x[m] for x in vx])
        floor = 0.01 if m == "wall" else 1
        d["r_" + m] = d["gl_" + m] / max(d["vx_" + m], floor) if d["vx_" + m] is not None else None
    if k == "lint":
        d["stable"] = len({x["hash"] for x in gl}) == 1 and len({x["hash"] for x in vx}) == 1
    return d


rows = []
for r in recs:
    lint, fmt = r.get("lint") or {}, r.get("fmt") or {}
    row = {"repo": r["repo"], "status": r.get("status"), "mode": r.get("mode"), "go_files": r.get("go_files"),
           "module_go_files": r.get("module_go_files"), "sha": r.get("sha"), "pinned": r.get("pinned"),
           "reason": r.get("reason"), "elapsed_s": r.get("elapsed_s"), "runner": r.get("runner"),
           "lint_equal": lint.get("equal"), "fmt_equal": fmt.get("equal"),
           "lint_findings": [lint.get("golangci_findings"), lint.get("vxc_findings")],
           "notes": r.get("notes", []), "skipped": r.get("skipped", []), "cells": {}}
    for k, p in CELLS:
        c = cell(r, k, p)
        if c:
            row["cells"][f"{k}-{p}"] = c
    rows.append(row)


def counted(row, k, p):
    eq = row["lint_equal"] if k == "lint" else row["fmt_equal"]
    return eq is True and f"{k}-{p}" in row["cells"]


overall = {}
for k, p in CELLS:
    key = f"{k}-{p}"
    for label, sel in (("all", lambda r: True), ("native", lambda r: r["mode"] == "native")):
        if k == "fmt" and label == "native":
            continue
        use = [r for r in rows if counted(r, k, p) and sel(r)]
        c = [r["cells"][key] for r in use]
        ratios = [x["r_wall"] for x in c if x["r_wall"]]
        glt, vxt = sum(x["gl_wall"] for x in c), sum(x["vx_wall"] for x in c)
        overall[f"{key}/{label}"] = {
            "repos": len(use), "median": med(ratios), "p10": pct(ratios, 10), "p50": pct(ratios, 50), "p90": pct(ratios, 90),
            "geomean": geo(ratios), "min": min(ratios) if ratios else None, "max": max(ratios) if ratios else None,
            "cpu_median": med([x["r_cpu"] for x in c if x["r_cpu"]]), "rss_median": med([x["r_rss_kb"] for x in c if x["r_rss_kb"]]),
            "golangci_total_s": glt, "vxc_total_s": vxt, "saved_s": glt - vxt,
            "slower": [r["repo"] for r in use if r["cells"][key]["r_wall"] and r["cells"][key]["r_wall"] < 1]}

L = []
n = len(rows)
cnt = {s: sum(r["status"] == s for r in rows) for s in ("OK", "DIFF", "ERROR")}
L += ["# Ecosystem sweep: vxc against golangci-lint", "",
      f"{n} repositories: {cnt['OK']} equivalent, {cnt['DIFF']} differ, {cnt['ERROR']} errored. "
      "Ratio = golangci-lint median over vxc median (wall); higher is faster. "
      "A ratio counts only for a repository whose findings (lint) or formatted output (fmt) are equivalent.", ""]
rn = [r["runner"] for r in rows if r.get("runner")]
if rn:
    L += [f"Runner: {rn[0]['nproc']} vCPU, {rn[0]['cpu']}, {rn[0]['mem_kb']//1024//1024} GB, image {rn[0]['image']}. "
          "Jobs run on separate hosted runners; each pair is interleaved.", ""]
L += ["## Top line", "",
      "| Measurement | Repos | Median | p10 | p50 | p90 | Geomean | CPU median | Peak RSS median | golangci-lint total | vxc total | Time saved |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for k, p in CELLS:
    o = overall[f"{k}-{p}/all"]
    L.append(f"| {NAMES[f'{k}-{p}']} | {o['repos']} | {x_(o['median'])} | {x_(o['p10'])} | {x_(o['p50'])} | {x_(o['p90'])} | "
             f"{x_(o['geomean'])} | {x_(o['cpu_median'])} | {x_(o['rss_median'])} | {secs(o['golangci_total_s'])} | {secs(o['vxc_total_s'])} | {secs(o['saved_s'])} |")
L += ["", "Peak RSS ratio below 1x means vxc used more memory. Wall times are floored at 10 ms (the resolution of GNU time) before a ratio.", "",
      "### Native repositories only (no linter delegated to golangci-lint)", "",
      "| Measurement | Repos | Median | p10 | p50 | p90 |", "|---|---|---|---|---|---|"]
for k, p in CELLS[:3]:
    o = overall[f"{k}-{p}/native"]
    L.append(f"| {NAMES[f'{k}-{p}']} | {o['repos']} | {x_(o['median'])} | {x_(o['p10'])} | {x_(o['p50'])} | {x_(o['p90'])} |")

slow = {}
for key, o in overall.items():
    if key.endswith("/all"):
        for rp in o["slower"]:
            slow.setdefault(rp, []).append(key.split("/")[0])
L += ["", "## Repositories where vxc is slower", ""]
L += [f"- {rp}: {', '.join(ks)}" for rp, ks in sorted(slow.items())] or ["None."]
L += ["", "## Repositories that differ or errored", ""]
bad = sorted((r for r in rows if r["status"] != "OK"), key=lambda r: r["repo"])
for r in bad:
    d = (f"lint equal={r['lint_equal']} ({r['lint_findings'][0]} golangci-lint vs {r['lint_findings'][1]} vxc findings), "
         f"fmt equal={r['fmt_equal']}")
    L.append(f"- {r['repo']}: {r['status']}; {r.get('reason') or d}")
if not bad:
    L.append("None.")
L += ["", "## Per repository", "",
      "Wall medians, golangci-lint / vxc (ratio). Times in parentheses: output differs, not counted.", "",
      "| Repo | Go files | Mode | Lint cold | Lint warm | Lint hot | Fmt cold | Fmt hot | Lint | Fmt |",
      "|---|---|---|---|---|---|---|---|---|---|"]


def cs(row, key):
    c = row["cells"].get(key)
    if not c:
        return "-"
    s = f"{secs(c['gl_wall'])} / {secs(c['vx_wall'])} ({x_(c['r_wall'])})"
    return s if (row["lint_equal"] if key.startswith("lint") else row["fmt_equal"]) is True else f"({s})"


def vd(e):
    return "same" if e else ("DIFF" if e is False else "-")


for r in sorted(rows, key=lambda r: -(r["go_files"] or 0)):
    L.append(f"| {r['repo']} | {r['go_files'] or '-'} | {r['mode'] or '-'} | "
             + " | ".join(cs(r, k) for k in ("lint-cold", "lint-warm", "lint-hot", "fmt-cold", "fmt-hot"))
             + f" | {vd(r['lint_equal'])} | {vd(r['fmt_equal'])} |")
nts = [(r["repo"], t) for r in rows for t in r["notes"] + r["skipped"]]
if nts:
    L += ["", "## Notes", ""] + [f"- {a}: {b}" for a, b in nts]
open(os.path.join(out, "summary.md"), "w").write("\n".join(L) + "\n")
json.dump({"repos": rows, "overall": overall}, open(os.path.join(out, "sweep.json"), "w"), indent=1)
print("\n".join(L[:24]))

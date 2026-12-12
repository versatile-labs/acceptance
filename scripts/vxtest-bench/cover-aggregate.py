"""Aggregates the records of cover-cell.sh jobs into report.md: median wall and CPU per repository, scenario and tool,
the ratio to go test, and the parity checks."""
import argparse, glob, json, os, statistics

ap = argparse.ArgumentParser()
ap.add_argument("--records", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--run-url", default="")
a = ap.parse_args()

cells, parity = [], []
for d in sorted(glob.glob(os.path.join(a.records, "vxtcover-*"))):
    meta = os.path.basename(d)
    repo = meta.split("-", 2)[-1]
    p = os.path.join(d, "cells.jsonl")
    if os.path.exists(p):
        for l in open(p):
            if l.strip():
                c = json.loads(l)
                cells.append(c)
    p = os.path.join(d, "parity.json")
    if os.path.exists(p):
        for r in json.load(open(p)):
            parity.append({**r, "dir": meta})

rows = {}
for c in cells:
    if c["tag"] != "t":
        continue
    rows.setdefault((c["repo"], c["scenario"], c["tool"]), []).append(c)

lines = ["# vxtest coverage bench", "", a.run_url, "", "Median over the repetitions; ratio is the median over repetitions of the tool wall over the go test wall of the same repetition, which ran on the same runner (below 1 is faster); cpu ratio the same for CPU.", "",
         "| repository | scenario | tool | n | wall s | cpu s | rss MiB | ratio | cpu ratio | fell back | exit codes |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for (repo, sc, tool), cs in sorted(rows.items()):
    w = statistics.median(c["wall"] for c in cs)
    g = rows.get((repo, sc, "go"))
    ratio = cratio = ""
    if g and tool != "go":
        base = {c["rep"]: c for c in g}
        pairs = [c for c in cs if c["rep"] in base]
        if pairs:
            ratio = f"{statistics.median(c['wall'] / base[c['rep']]['wall'] for c in pairs):.2f}"
            cratio = f"{statistics.median(c['cpu'] / base[c['rep']]['cpu'] for c in pairs):.2f}"
    lines.append(f"| {repo} | {sc} | {tool} | {len(cs)} | {w:.2f} | {statistics.median(c['cpu'] for c in cs):.2f} | "
                 f"{statistics.median(c['rss_kb'] for c in cs) / 1024:.0f} | {ratio} | {cratio} | {sum(1 for c in cs if c.get('fell_back'))} | {sorted({c['rc'] for c in cs})} |")
lines += ["", "## Parity against go test", "", "| cell | scenario | tool | exit | mode | blocks | -func | coverage lines |", "|---|---|---|---|---|---|---|---|"]
for r in parity:
    k = r["checks"]
    lines.append(f"| {r['dir']} | {r['scenario']} | {r['tool']} | " + " | ".join("ok" if k[x] else "DIFF" for x in ("exit", "mode", "blocks", "func", "coverage")) + " |")
os.makedirs(a.out, exist_ok=True)
open(os.path.join(a.out, "report.md"), "w").write("\n".join(lines) + "\n")
json.dump({"cells": cells, "parity": parity}, open(os.path.join(a.out, "summary.json"), "w"))
print("\n".join(lines))

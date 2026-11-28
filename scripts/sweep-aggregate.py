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
        rec = json.load(open(p))
        rec["_dir"] = os.path.dirname(p)
        recs.append(rec)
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


import re, collections


def causes(d):
    """Counts the findings only golangci-lint reports (gl) or only vxc reports (vx), by linter and, for govet, analyzer."""
    c = collections.Counter()
    path = os.path.join(d, "raw", "lint.diff.trim")
    if not os.path.exists(path):
        return {}, False
    txt = open(path).read()
    for line in txt.splitlines():
        m = re.match(r"^([<>]) \S+\.go:\d+(?::\d+)?: (.*?) \(([a-z0-9_-]+)\)$", line)
        if not m:
            continue
        side, msg, lin = m.groups()
        a = re.match(r"^([a-z]+): ", msg) if lin == "govet" else None
        c[("golangci-lint only" if side == "<" else "vxc only", lin + (":" + a.group(1) if a else ""))] += 1
    return {f"{a} / {b}": n for (a, b), n in sorted(c.items())}, len(txt) >= 19000


def error_reason(r):
    """One line saying why a section errored: the go version note, the tool exit codes and the last error line."""
    d = os.path.join(r["_dir"], "raw")
    parts = [n for n in r.get("notes", []) if n.startswith(("go mod download failed", "vxfmt migrate failed", "fmt:"))]
    rcs = []
    for t in ("gl", "vx"):
        f = os.path.join(d, f"lint-cold-{t}-1.rc")
        rcs.append(open(f).read().strip() if os.path.exists(f) else "?")
    last = ""
    for t in ("gl", "vx"):
        f = os.path.join(d, f"lint-cold-{t}.err.tail")
        if os.path.exists(f):
            for line in reversed(open(f).read().splitlines()):
                if re.search(r"error|fatal|panic|requires go|cannot|failed|killed|timeout", line, re.I):
                    last = f"{t}: {line.strip()[:150]}"
                    break
        if last:
            break
    return "; ".join(parts[:1] + [f"cold exit codes golangci-lint={rcs[0]} vxc={rcs[1]}"] + ([last] if last else []))


def fmt_files(d):
    path = os.path.join(d, "raw", "fmt.diff")
    if not os.path.exists(path):
        return 0
    return sum(1 for l in open(path) if l.startswith(("< diff --git", "> diff --git")))


rows = []
for r in recs:
    lint, fmt = r.get("lint") or {}, r.get("fmt") or {}
    row = {"repo": r["repo"], "status": r.get("status"), "mode": r.get("mode"), "go_files": r.get("go_files"),
           "module_go_files": r.get("module_go_files"), "sha": r.get("sha"), "pinned": r.get("pinned"),
           "reason": r.get("reason"), "elapsed_s": r.get("elapsed_s"), "runner": r.get("runner"),
           "lint_status": lint.get("status"), "fmt_status": fmt.get("status"), "error_reason": error_reason(r) if r.get("status") == "ERROR" else "",
           "lint_equal": lint.get("equal"), "fmt_equal": fmt.get("equal"),
           "lint_findings": [lint.get("golangci_findings"), lint.get("vxc_findings")],
           "notes": r.get("notes", []), "skipped": r.get("skipped", []), "cells": {}}
    if r.get("lint", {}).get("equal") is False:
        row["lint_causes"], row["lint_causes_truncated"] = causes(r["_dir"])
    if r.get("fmt", {}).get("equal") is False:
        row["fmt_differing_files"] = fmt_files(r["_dir"])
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

def tally(rows, k):
    eq = "lint_equal" if k == "lint" else "fmt_equal"
    st = k + "_status"
    return (f"{sum(r[eq] is True for r in rows)} equivalent, {sum(r[eq] is False for r in rows)} differ, "
            f"{sum(r[st] == 'error' for r in rows)} errored, {sum(r[st] in ('skipped', 'none', None) for r in rows)} not run")


L = []
n = len(rows)
cnt = {s: sum(r["status"] == s for r in rows) for s in ("OK", "DIFF", "ERROR")}
L += ["# Ecosystem sweep: vxc against golangci-lint", "",
      f"{n} repositories. Lint: {tally(rows, 'lint')}. Fmt: {tally(rows, 'fmt')}. "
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
    if r["status"] == "ERROR":
        L.append(f"- {r['repo']}: ERROR ({r['lint_status']} lint, {r['fmt_status']} fmt); {r.get('reason') or r['error_reason']}")
        continue
    parts = []
    if r["lint_equal"] is False:
        cz = r.get("lint_causes") or {}
        parts.append(f"lint ({r['lint_findings'][0]} golangci-lint vs {r['lint_findings'][1]} vxc findings): " + (", ".join(f"{k} x{v}" for k, v in cz.items()) or "no parsable cause")
                     + (" (diff truncated, counts are lower bounds)" if r.get("lint_causes_truncated") else ""))
    if r["fmt_equal"] is False:
        parts.append(f"fmt: {r.get('fmt_differing_files', 0)} file diff lines differ between the formatters")
    L.append(f"- {r['repo']}: " + "; ".join(parts))
if not bad:
    L.append("None.")
bycause = collections.Counter()
for r in rows:
    for k in (r.get("lint_causes") or {}):
        bycause[k] += 1
if bycause:
    L += ["", "### Differences by cause (repositories affected)", ""] + [f"- {k}: {n}" for k, n in bycause.most_common()]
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
L += ["", "## How to read hot", "",
      "Hot is an unchanged rerun of the real configuration with every cache kept. vxc serves the syntax rules from its result cache, but the typed analyzers (govet, staticcheck and the like) run again each time, so on a repository with typed linters hot is close to warm. The bench.yml rerun scenario uses `-no-config -rules no-init,forbid-call,deny-import` (syntax rules only), which is why it shows a much larger ratio."]
nts = [(r["repo"], t) for r in rows for t in r["notes"] + r["skipped"]]
if nts:
    L += ["", "## Notes", ""] + [f"- {a}: {b}" for a, b in nts]
open(os.path.join(out, "summary.md"), "w").write("\n".join(L) + "\n")
json.dump({"repos": rows, "overall": overall}, open(os.path.join(out, "sweep.json"), "w"), indent=1)
print("\n".join(L[:24]))

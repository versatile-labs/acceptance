"""Builds the report of the remote-cache proof from the seed-* and read-* artifacts of one run."""
import glob, json, os, sys

root, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)


def jl(path):
    try:
        return [json.loads(l) for l in open(path) if l.strip()]
    except OSError:
        return []


def trace(d, sc):
    try:
        t = json.load(open(os.path.join(d, "raw", sc + ".trace.json")))
    except (OSError, ValueError):
        return None
    ph = t.get("phases", {})
    f = lambda k: (ph.get(k, {}).get("cached", 0), ph.get(k, {}).get("actions", 0))
    return {"compile": f("compile"), "link": f("link"), "vet": f("vet"), "test": f("test")}


ids = sorted({os.path.basename(p).split("-", 2)[2] for p in glob.glob(os.path.join(root, "rc-*-*")) if os.path.basename(p).split("-")[1] in ("seed", "read")})
md, allpar, summary, unmeasured = ["# vxtest remote cache proof", ""], [], [], []
for rid in ids:
    md += [f"## {rid}", ""]
    rows = []
    for phase in ("seed", "read"):
        d = os.path.join(root, f"rc-{phase}-{rid}")
        info = open(os.path.join(d, "info.txt")).read().splitlines()[0] if os.path.exists(os.path.join(d, "info.txt")) else ""
        if phase == "seed" and info:
            md += [f"`{info}`", ""]
        for c in jl(os.path.join(d, "cells.jsonl")):
            sc = c.get("scenario")
            if "wall" not in c:
                if sc == "conc-write":
                    md.append(f"- conc-write: two simultaneous writers on one server, exit codes {c.get('rc1')}/{c.get('rc2')}, server puts {c['server'].get('puts')}, overwrites {c['server'].get('overwrites')}")
                continue
            t = trace(d, sc)
            s = c.get("server") or {}
            rows.append((phase, sc, c["tool"], c["wall"], c["cpu"], round(c["cg_peak_kb"] / 1024) if c["cg_peak_kb"] else round(c["rss_kb"] / 1024),
                         t, s, c["rc"]))
        for p in jl(os.path.join(d, "parity.jsonl")):
            p["phase"] = phase
            allpar.append((rid, p))
        for fn, label in (("server_kb.txt", "server dir KiB"), ("server_entries.txt", "server entries")):
            fp = os.path.join(d, fn)
            if os.path.exists(fp):
                md.append(f"- {label}: {open(fp).read().strip()}")
    md += ["", "| phase | scenario | tool | rc | wall s | CPU s | peak MiB | test cached/run | compile cached/run | gets | hits | misses | puts | MiB out | MiB in |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for phase, sc, tool, wall, cpu, peak, t, s, rc in rows:
        tt = f"{t['test'][0]}/{t['test'][1]}" if t else ""
        cc = f"{t['compile'][0]}/{t['compile'][1]}" if t else ""
        mb = lambda k: round(s.get(k, 0) / 1048576, 2) if s else ""
        md.append(f"| {phase} | {sc} | {tool} | {rc} | {wall} | {cpu} | {peak} | {tt} | {cc} | {s.get('gets', '')} | {s.get('hits', '')} | {s.get('misses', '')} | {s.get('puts', '')} | {mb('bytes_out')} | {mb('bytes_in')} |")
    md.append("")
md += ["## Parity with go test", "", "| repo | comparison | ok | go rc | vxtest rc | packages | tests compared | failing (go) | diffs |", "|---|---|---|---|---|---|---|---|---|"]
for rid, p in allpar:
    verdict = "unmeasured" if p.get("unmeasured") else ("yes" if p["ok"] else "**NO**")
    md.append(f"| {rid} | {p['name']} | {verdict} | {p.get('go_rc')} | {p.get('vx_rc')} | {p.get('packages', '')} | {p.get('tests_compared', '')} | {len(p.get('go_failing', []))} | {'; '.join(p['diffs'][:3])} |")
    if p.get("unmeasured"):
        unmeasured.append(p["name"])
    else:
        summary.append(p["ok"])
md += ["", f"parity comparisons: {sum(summary)}/{len(summary)} identical, {len(unmeasured)} unmeasured (no go test reference), {len(summary) - sum(summary)} different"]
open(os.path.join(outdir, "report.md"), "w").write("\n".join(md) + "\n")
json.dump([{"repo": r, **p} for r, p in allpar], open(os.path.join(outdir, "parity.json"), "w"), indent=1)
print("\n".join(md))

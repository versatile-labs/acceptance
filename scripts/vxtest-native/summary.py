"""Medians and paired ratios (arm / go test) of run.sh cells, verdict agreement against go test."""
import json, statistics as st, sys, collections

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
probes = [r for r in rows if r.get("probe")]
seqs = [r for r in rows if not r.get("probe") and r["scenario"].startswith("seq")]
rows = [r for r in rows if not r.get("probe") and r["scenario"] != "prep" and not r["scenario"].startswith("seq")]
by = collections.defaultdict(dict)
for r in rows:
    by[(r["scenario"], r["arm"])][r["round"]] = r
arms = ["go", "vxgo", "vxnat", "vxsch", "vxnlx"]
print("| scenario | arm | n | wall s | wall / go | cpu s | peak cgroup MiB | rss / go | verdict DIFF vs go | rc |\n|---|---|---|---|---|---|---|---|---|---|")
for sc in ["cold", "warm", "empty", "edit"]:
    g = by.get((sc, "go"), {})
    for a in arms:
        d = by.get((sc, a), {})
        if not d:
            continue
        rs = sorted(d)
        ratio = [d[k]["wall"] / g[k]["wall"] for k in rs if k in g and g[k]["wall"] > 0]
        rss = [d[k]["cg_peak_kb"] / g[k]["cg_peak_kb"] for k in rs if k in g and g[k]["cg_peak_kb"] > 0]
        diff = sum(1 for k in rs if k in g and d[k]["verdict"] != g[k]["verdict"]) if sc != "edit" else "n/a"
        print(f"| {sc} | {a} | {len(rs)} | {st.median(d[k]['wall'] for k in rs):.2f} | {st.median(ratio) if ratio else float('nan'):.3f} | {st.median(d[k]['cpu'] for k in rs):.1f} | {st.median(d[k]['cg_peak_kb'] for k in rs)/1024:.0f} | {st.median(rss) if rss else float('nan'):.3f} | {diff} | {','.join(str(c) for c in sorted({d[k]['rc'] for k in rs}))} |")
print("\ngo test spawns of the native arms (untimed probe):")
for p in probes:
    print(f"- {p['arm']} vet-engine={p.get('vet_engine','go')} {p['scenario']}: {p['go_test_spawns']} {p['first']}")

print("\nrun sequence on a go-warm GOCACHE (run 1 and 2 of go test, then the engine from run 2 on; medians):")
print("| arm | run | n | wall s | cpu s | peak cgroup MiB |\n|---|---|---|---|---|---|")
g = collections.defaultdict(list)
for r in seqs:
    g[(r["arm"], r["scenario"])].append(r)
for (a, sc), rs in sorted(g.items(), key=lambda kv: (kv[0][0] != "go", kv[0][0], kv[0][1])):
    print(f"| {a} | {sc} | {len(rs)} | {st.median(x['wall'] for x in rs):.2f} | {st.median(x['cpu'] for x in rs):.1f} | {st.median(x['cg_peak_kb'] for x in rs)/1024:.0f} |")

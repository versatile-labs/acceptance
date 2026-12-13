import json, statistics, sys, collections
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
by = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    by[r["commit"]][r["arm"]].append(r)
arms = sorted({r["arm"] for r in rows if r["arm"] != "go"})
def med(rs, k): return statistics.median(x[k] for x in rs) if rs else float("nan")
print("| commit | n | go wall | " + " | ".join(f"{a} wall | {a}/go | {a} cpu/go | {a} rss/go | {a} ran" for a in arms) + " | go ran |")
print("|" + "---|" * (3 + 5 * len(arms)))
ratios = {a: {"wall": [], "cpu": [], "rss": []} for a in arms}
for c, d in by.items():
    g = d.get("go", [])
    cells = []
    for a in arms:
        x = d.get(a, [])
        w, cp, rs = med(x, "wall") / med(g, "wall"), med(x, "cpu") / med(g, "cpu"), med(x, "rss_kb") / med(g, "rss_kb")
        ratios[a]["wall"].append(w); ratios[a]["cpu"].append(cp); ratios[a]["rss"].append(rs)
        cells.append(f"{med(x,'wall'):.2f} | {w:.2f} | {cp:.2f} | {rs:.2f} | {med(x,'ran'):.0f}")
    print(f"| {c} | {len(g)} | {med(g,'wall'):.2f} | " + " | ".join(cells) + f" | {med(g,'ran'):.0f} |")
print()
for a in arms:
    r = ratios[a]
    print(f"{a}: median over commits of the per-commit median ratio to go test: wall {statistics.median(r['wall']):.3f}, cpu {statistics.median(r['cpu']):.3f}, rss {statistics.median(r['rss']):.3f}; commits where wall ratio > 1.05: {sum(1 for x in r['wall'] if x > 1.05)} of {len(r['wall'])}")

bad = [(c, a) for c, d in by.items() for a in arms if "go" in d and d.get(a) and med(d[a], "wall") > 1.05 * med(d["go"], "wall")]
if bad:
    print("\nSLOWER THAN go test BY MORE THAN 5%: " + ", ".join(f"{c}/{a}" for c, a in bad))
    sys.exit(1)

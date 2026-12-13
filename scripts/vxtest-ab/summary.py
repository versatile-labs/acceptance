"""Paired per-round ratios of the timed pr-warm runs of ab.sh."""
import json, statistics as st, sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
t = {(r["round"], r["variant"]): r for r in rows if r["tag"] == "t"}
rounds = sorted({k[0] for k in t})


def q(xs):
    xs = sorted(xs)
    if len(xs) < 4:
        return xs[0], xs[-1]
    c = st.quantiles(xs, n=4, method="inclusive")
    return c[0], c[2]


def pair(a, b, key="wall"):
    xs = [t[(r, a)][key] / t[(r, b)][key] for r in rounds if (r, a) in t and (r, b) in t and t[(r, b)][key] > 0 and t[(r, a)][key] > 0]
    if not xs:
        return "n/a"
    lo, hi = q(xs)
    return f"n={len(xs)} median {st.median(xs):.3f} IQR {lo:.3f}-{hi:.3f}"


print("| pair (wall, a / b) | paired ratio |\n|---|---|")
for a, b in [("on", "go"), ("off", "go"), ("ptrace", "go"), ("on", "off"), ("ptrace", "off"), ("on", "ptrace")]:
    print(f"| {a} / {b} | {pair(a, b)} |")
print("\n| variant | wall median s | cpu median s | peak RSS median MiB (cgroup) | max single-process RSS MiB | tracer logged | rc |\n|---|---|---|---|---|---|---|")
for v in ["go", "on", "off", "ptrace"]:
    rs = [t[(r, v)] for r in rounds if (r, v) in t]
    if not rs:
        continue
    print(f"| {v} | {st.median(x['wall'] for x in rs):.2f} | {st.median(x['cpu'] for x in rs):.2f} | {st.median(x['cg_peak_kb'] for x in rs) / 1024:.0f} | {st.median(x['rss_kb'] for x in rs) / 1024:.0f} | {','.join(sorted({x['tracer'] for x in rs}))} | {','.join(str(c) for c in sorted({x['rc'] for x in rs}))} |")
print("\nper round wall:")
for r in rounds:
    print(r, {v: t[(r, v)]["wall"] for v in ["go", "on", "off", "ptrace"] if (r, v) in t})

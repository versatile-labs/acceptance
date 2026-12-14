"""Accounts the wall time of each telemetry run to the processes and phases that held it, and prints the per-arm deltas against go test."""
import collections, glob, json, os, re, statistics as st, sys

out = sys.argv[1]
PRIO = ["testbin", "link", "compile", "asm", "cgo", "cover", "vet", "ctool", "go-list", "go-env", "go-other", "vxlint", "other"]


def cat(comm, exe, argv):
    base = os.path.basename(exe) if exe else comm
    if (exe or comm).endswith(".test") or comm.endswith(".test"):
        return "testbin"
    if base in ("compile", "link", "asm", "cgo", "vet", "cover"):
        return base
    if base == "go" or comm == "go":
        sub = argv[1] if len(argv) > 1 else ""
        return {"list": "go-list", "env": "go-env"}.get(sub, "go-other")
    if base in ("cc1", "gcc", "cc", "as", "ld", "collect2", "ld.bfd", "ld.gold") or base.startswith("x86_64-linux-gnu"):
        return "ctool"
    if base == "vxlint" or comm == "vxlint":
        return "vxlint"
    return "other"


def load(path):
    rootf = path.replace(".acct.jsonl", ".rootpid")
    if not os.path.exists(rootf):
        return None
    rootpid = int(open(rootf).read().split()[0])
    rows = [json.loads(l) for l in open(path) if l.strip()]
    exits = [r for r in rows if r["kind"] == "exit"]
    seen = collections.defaultdict(list)
    for r in rows:
        if r["kind"] == "seen":
            seen[r["pid"]].append(r)
    kids = collections.defaultdict(list)
    for r in exits:
        kids[r["ppid"]].append(r)
    root = [r for r in exits if r["pid"] == rootpid]
    if not root:
        return None
    root = root[-1]
    tree, todo, parent = [root], [root], {id(root): None}
    while todo:
        cur = todo.pop()
        for k in kids.get(cur["pid"], []):
            if k["exit_ns"] <= cur["exit_ns"] + 5_000_000 and id(k) not in parent:
                parent[id(k)] = cur
                tree.append(k)
                todo.append(k)
    t0 = root["exit_ns"] - int(root["etime_s"] * 1e9)
    t1 = root["exit_ns"]
    procs = []
    byid = {}
    for r in tree:
        start = r["exit_ns"] - int(r["etime_s"] * 1e9)
        argv, exe, hwm = [], "", 0
        for sn in seen.get(r["pid"], []):
            if abs(sn["start_ns"] - start) < 500_000_000:
                start, argv, exe, hwm = sn["start_ns"], sn.get("argv") or [], sn.get("exe") or "", sn.get("vmhwm_kb", 0)
        c = cat(r["comm"], exe, argv)
        byid[id(r)] = dict(cat=c, s=(max(start, t0) - t0) / 1e9, e=(min(r["exit_ns"], t1) - t0) / 1e9, cpu=r["user_s"] + r["sys_s"], hwm=hwm, comm=r["comm"], exe=exe, argv=argv, own=c, pid=r["pid"])
    for r in tree:
        if r is root:
            continue
        p = byid[id(r)]
        a = parent[id(r)]
        while a is not None:
            if byid[id(a)]["own"] == "testbin":
                p["cat"] = "testbin"
                p["intest"] = True
                break
            a = parent[id(a)]
        if p["e"] > p["s"]:
            procs.append(p)
    return dict(wall=(t1 - t0) / 1e9, procs=procs, t0=t0)


def account(run):
    pts = sorted({0.0, run["wall"]} | {p["s"] for p in run["procs"]} | {p["e"] for p in run["procs"]})
    excl = collections.Counter()
    for a, b in zip(pts, pts[1:]):
        active = {p["cat"] for p in run["procs"] if p["s"] < b and p["e"] > a}
        top = next((c for c in PRIO if c in active), "idle (engine alone)")
        excl[top] += b - a
    union, cpu, n, hwm = {}, collections.Counter(), collections.Counter(), collections.defaultdict(int)
    for c in PRIO:
        iv = sorted((p["s"], p["e"]) for p in run["procs"] if p["cat"] == c)
        tot, cur = 0.0, None
        for s, e in iv:
            if cur is None or s > cur[1]:
                if cur:
                    tot += cur[1] - cur[0]
                cur = [s, e]
            else:
                cur[1] = max(cur[1], e)
        if cur:
            tot += cur[1] - cur[0]
        union[c] = tot
    for p in run["procs"]:
        cpu[p["cat"]] += p["cpu"]
        n[p["cat"]] += 1
        hwm[p["cat"]] = max(hwm[p["cat"]], p["hwm"])
    return dict(excl=excl, union=union, cpu=cpu, n=n, hwm=hwm)


runs = collections.defaultdict(list)
for f in sorted(glob.glob(out + "/raw/*.acct.jsonl")):
    m = re.match(r"r(\d+)-(\w+)-(\w+)\.acct\.jsonl", os.path.basename(f))
    if not m:
        continue
    run = load(f)
    if run:
        run["acc"] = account(run)
        run["file"] = f[: -len(".acct.jsonl")]
        runs[(m[3], m[2])].append(run)

CATS = PRIO + ["idle (engine alone)"]


def med(vals):
    return st.median(vals) if vals else 0.0


for sc in ["cold", "empty"]:
    arms = [a for a in ["go", "vxgo", "vxnat", "vxnlx"] if (sc, a) in runs]
    if not arms:
        continue
    print(f"\n## {sc}: wall accounted to the process category that held the timeline (exclusive, priority order), median of n runs; accounting by pacct, no tracing; a 25 ms /proc poller adds start, argv and VmHWM and costs the same in every arm\n")
    print("| category | " + " | ".join(f"{a} excl s | {a} cpu s | {a} n | {a} max VmHWM MiB" for a in arms) + " |")
    print("|---|" + "---|" * (4 * len(arms)))
    for c in CATS:
        cells = []
        for a in arms:
            rs = runs[(sc, a)]
            cells += [f"{med([r['acc']['excl'][c] for r in rs]):.2f}", f"{med([r['acc']['cpu'][c] for r in rs]):.2f}", f"{med([r['acc']['n'][c] for r in rs]):.0f}", f"{med([r['acc']['hwm'][c] for r in rs]) / 1024:.0f}"]
        print(f"| {c} | " + " | ".join(cells) + " |")
    print("| **wall (root process)** | " + " | ".join(f"**{med([r['wall'] for r in runs[(sc, a)]]):.2f}** | {med([sum(r['acc']['cpu'].values()) for r in runs[(sc, a)]]):.1f} | n={len(runs[(sc, a)])} | " for a in arms) + " |")
    print(f"\n### {sc}: lost seconds against go test by category (excl s, arm minus go; the column sums to the wall delta)\n")
    print("| category | " + " | ".join(f"{a}" for a in arms if a != "go") + " |\n|---|" + "---|" * (len(arms) - 1))
    for c in CATS:
        print(f"| {c} | " + " | ".join(f"{med([r['acc']['excl'][c] for r in runs[(sc, a)]]) - med([r['acc']['excl'][c] for r in runs[(sc, 'go')]]):+.2f}" for a in arms if a != "go") + " |")
    print("| **wall delta** | " + " | ".join(f"**{med([r['wall'] for r in runs[(sc, a)]]) - med([r['wall'] for r in runs[(sc, 'go')]]):+.2f}**" for a in arms if a != "go") + " |")

    print(f"\n### {sc}: test binaries (wall, cpu per binary, median of n)\n")
    names = collections.Counter()
    for a in arms:
        for r in runs[(sc, a)]:
            for p in r["procs"]:
                if p["cat"] == "testbin" and not p.get("intest"):
                    names[(os.path.basename(p["exe"]) if p["exe"] else p["comm"])] += p["cpu"]
    top = [n for n, _ in names.most_common(6)]
    print("| binary | " + " | ".join(f"{a} wall s | {a} cpu s" for a in arms) + " |\n|---|" + "---|---|" * len(arms))
    for nme in top:
        cells = []
        for a in arms:
            w, c = [], []
            for r in runs[(sc, a)]:
                ps = [p for p in r["procs"] if p["cat"] == "testbin" and not p.get("intest") and (os.path.basename(p["exe"]) if p["exe"] else p["comm"]) == nme]
                w.append(sum(p["e"] - p["s"] for p in ps))
                c.append(sum(p["cpu"] for p in ps))
            cells += [f"{med(w):.2f}", f"{med(c):.2f}"]
        print(f"| {nme} | " + " | ".join(cells) + " |")

    print(f"\n### {sc}: CPU of processes spawned inside test binaries (by category, median s) and spawn tracer lines\n")
    for a in arms:
        rs = runs[(sc, a)]
        tot = collections.defaultdict(list)
        for r in rs:
            c = collections.Counter()
            for p in r["procs"]:
                if p.get("intest"):
                    c[p["own"]] += p["cpu"]
            for k in set(c) | set(["compile", "vet", "link"]):
                tot[k].append(c[k])
        print(f"- {a}: " + ", ".join(f"{k} {med(v):.2f}" for k, v in sorted(tot.items())))
        tr = r["file"] + ".tracer"
        if a != "go" and os.path.exists(tr):
            print("  tracer: " + " | ".join(sorted(set(open(tr).read().splitlines()))[:4]))
    print(f"\n### {sc}: VXTEST_PHASES (first and last event, seconds from process start, round 1)\n")
    for a in arms:
        if a == "go":
            continue
        r = next((x for x in runs[(sc, a)] if x["file"].split("/")[-1].startswith("r1-")), runs[(sc, a)][0])
        f = r["file"] + ".phases.tsv"
        if not os.path.exists(f):
            continue
        ev = collections.defaultdict(list)
        for l in open(f):
            parts = l.rstrip("\n").split("\t")
            if len(parts) == 3:
                ev[parts[1]].append((int(parts[0]) * 1000 - r["t0"]) / 1e9)
        print(f"- {a}: " + "; ".join(f"{k} n={len(v)} first {min(v):.2f} last {max(v):.2f}" for k, v in sorted(ev.items(), key=lambda kv: min(kv[1]))))

    print(f"\n### {sc}: pprof of the vxtest process (round 1)\n")
    for a in arms:
        if a == "go":
            continue
        for k in ["cpu", "heap"]:
            f = f"{out}/raw/r1-{a}-{sc}.{k}.top.txt"
            if os.path.exists(f):
                print(f"**{a} {k}**\n```")
                print("\n".join(open(f).read().splitlines()[:16]))
                print("```")

"""Parity of one vxtest run against one go test run: exit class, failing packages and every per-test outcome.

Usage: parity.py <name> <go.out.gz> <vx.out.gz> <cells.jsonl> <go scenario> <vx scenario>; prints one JSON line.
"""
import gzip, json, os, re, sys


def load(path):
    pk = {}
    try:
        lines = list(gzip.open(path, "rt", errors="replace"))
    except OSError:
        return None
    for ln in lines:
        if not ln.startswith("{"):
            continue
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        act, p = e.get("Action"), e.get("Package")
        if not p or act not in ("pass", "fail", "skip"):
            continue
        d = pk.setdefault(p, {"status": None, "tests": {}})
        t = e.get("Test")
        if t:
            d["tests"][re.sub(r"\d{6,}", "N", t)] = act
        else:
            d["status"] = act
    return pk


def rc_of(cells, out, sc):
    seed = os.path.join(out, "seed-cells.jsonl")
    if os.path.exists(seed):
        cells = cells + [json.loads(l) for l in open(seed) if l.strip()]
    for c in cells:
        if c.get("scenario") == sc and "rc" in c:
            return c["rc"]
    try:
        return int(open(os.path.join(out, "raw", sc + ".rc")).read().strip())
    except (OSError, ValueError):
        return None


def klass(rc):
    return "ok" if rc == 0 else ("timeout" if rc in (124, 137) else "fail")


name, gop, vxp, cellsp, gsc, vsc = sys.argv[1:7]
out = os.path.dirname(cellsp)
cells = [json.loads(l) for l in open(cellsp) if l.strip()]
g, v = load(gop), load(vxp)
r = {"name": name, "ok": False, "diffs": [], "go_scenario": gsc, "vx_scenario": vsc}
if g is None:
    r.update(unmeasured=True, reason="no go test reference output", diff_count=0)
    print(json.dumps(r))
    sys.exit(0)
if v is None:
    r["diffs"].append("missing json output")
    print(json.dumps(r))
    sys.exit(0)
grc, vrc = rc_of(cells, out, gsc), rc_of(cells, out, vsc)
if grc is None:
    r.update(unmeasured=True, reason="no go test exit code", diff_count=0, go_rc=None, vx_rc=vrc)
    print(json.dumps(r))
    sys.exit(0)
r.update(go_rc=grc, vx_rc=vrc, packages=len(g), tests=sum(len(d["tests"]) for d in g.values()))
if vrc is None or klass(grc) != klass(vrc):
    r["diffs"].append(f"exit class {grc} (go) vs {vrc} (vxtest)")
gf = sorted(p for p, d in g.items() if d["status"] == "fail")
vf = sorted(p for p, d in v.items() if d["status"] == "fail")
r.update(go_failing=gf, vx_failing=vf)
if gf != vf:
    r["diffs"].append(f"failing packages differ: only go {sorted(set(gf) - set(vf))}, only vxtest {sorted(set(vf) - set(gf))}")
for p in sorted(set(g) ^ set(v)):
    if (g.get(p) or v.get(p))["status"] != "skip":
        r["diffs"].append(f"{p}: only in {'go' if p in g else 'vxtest'}")
compared = 0
for p in sorted(set(g) & set(v)):
    if (g[p]["status"] or "none") != (v[p]["status"] or "none"):
        r["diffs"].append(f"{p}: package {g[p]['status']} (go) vs {v[p]['status']} (vxtest)")
        continue
    for t in sorted(set(g[p]["tests"]) | set(v[p]["tests"])):
        compared += 1
        a, b = g[p]["tests"].get(t), v[p]["tests"].get(t)
        if a != b:
            r["diffs"].append(f"{p}.{t}: {a} (go) vs {b} (vxtest)")
r["tests_compared"] = compared
r["diff_count"] = len(r["diffs"])
r["diffs"] = r["diffs"][:20]
r["ok"] = r["diff_count"] == 0
print(json.dumps(r))

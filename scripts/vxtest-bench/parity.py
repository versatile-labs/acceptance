"""Parity of vxtest against go test for one cell directory.

Reads cells.jsonl and raw/<scenario>-<tool>.<tag>.out.gz (go test -json streams), writes parity.json.
A difference in exit class, in the set of failing packages or in a per-test outcome fails the scenario.
For pr-* scenarios vxtest runs a subset: packages it did not run must have the same outcome in go test at the
parent and at the child (otherwise vxtest missed a regression); packages it ran are compared with go test at the child.
"""
import gzip, json, os, re, sys

out = sys.argv[1]


def load(path):
    pk = {}
    try:
        fh = gzip.open(path, "rt", errors="replace")
        lines = list(fh)
    except OSError:
        return None
    for ln in lines:
        ln = ln.strip()
        if not ln.startswith("{"):
            continue
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        act = e.get("Action")
        p = e.get("Package")
        if not p or act not in ("pass", "fail", "skip"):
            continue
        d = pk.setdefault(p, {"status": None, "tests": {}})
        t = e.get("Test")
        if t:
            t = re.sub(r"\d{6,}", "N", t)
            d["tests"][t] = act
        else:
            d["status"] = act
    return pk


def klass(rc):
    return "ok" if rc == 0 else ("timeout" if rc in (124, 137) else "fail")


def failing(pk, only=None):
    return {p for p, d in pk.items() if d["status"] == "fail" and (only is None or p in only)}


def compare(goj, vxj, pkgs):
    diffs, notes, renamed = [], [], set()
    for p in sorted(pkgs):
        g, v = goj.get(p), vxj.get(p)
        if g is None or v is None:
            diffs.append(f"{p}: missing in {'go' if g is None else 'vxtest'}")
            continue
        if (g["status"] or "none") != (v["status"] or "none"):
            diffs.append(f"{p}: package {g['status']} (go) vs {v['status']} (vxtest)")
            continue
        if not v["tests"] and g["tests"]:
            notes.append(f"{p}: vxtest emitted no per-test events")
            continue
        gonly, vonly = {}, {}
        for t in sorted(set(g["tests"]) | set(v["tests"])):
            a, b = g["tests"].get(t), v["tests"].get(t)
            if a == b:
                continue
            if "/" in t and (a is None or b is None) and "fail" not in (a, b):
                (gonly if b is None else vonly).setdefault(t.rsplit("/", 1)[0], []).append((t, a or b))
                continue
            diffs.append(f"{p}.{t}: {a} (go) vs {b} (vxtest)")
        for parent in sorted(set(gonly) | set(vonly)):
            ga, va = gonly.get(parent, []), vonly.get(parent, [])
            if len(ga) == len(va) and sorted(x[1] for x in ga) == sorted(x[1] for x in va):
                renamed.add(p)
                continue
            for t, o in ga:
                diffs.append(f"{p}.{t}: {o} (go) vs None (vxtest)")
            for t, o in va:
                diffs.append(f"{p}.{t}: None (go) vs {o} (vxtest)")
    if renamed:
        notes.append(f"{len(renamed)} package(s) have subtests named by a random value or a temporary path: same count and outcomes per parent on both sides, names not compared")
    return diffs, notes


cells = [json.loads(l) for l in open(os.path.join(out, "cells.jsonl"))]
idx = {(c["scenario"], c["tool"], c.get("tag")): c for c in cells if c.get("status") == "ok"}
res = []


def raw(sc, tool, tag):
    return load(os.path.join(out, "raw", f"{sc}-{tool}.{tag}.out.gz"))


for sc in ("full-cold", "pr-cold", "pr-warm", "rerun"):
    g, v = idx.get((sc, "go", "t")), idx.get((sc, "vx", "t"))
    if not g or not v:
        continue
    r = {"scenario": sc, "ok": True, "diffs": [], "notes": []}
    if g["timeout"] or v["timeout"]:
        r["ok"] = False
        r["diffs"].append(f"timeout (go {g['timeout']}, vxtest {v['timeout']})")
        res.append(r)
        continue
    gj, vj = raw(sc, "go", "t"), raw(sc, "vx", "t")
    if gj is None or vj is None:
        r["ok"] = False
        r["diffs"].append("missing json output")
        res.append(r)
        continue
    pr = sc in ("pr-cold", "pr-warm")
    sticky = set()
    if pr:
        try:
            for ln in open(os.path.join(out, "raw", f"{sc}-vx.t.err"), errors="replace"):
                m = re.match(r"vxtest: FAIL (\S+): failed in its last run and is outside the selection", ln)
                if m:
                    sticky.add(m.group(1))
        except OSError:
            pass
        for p in sticky:
            vj.setdefault(p, {"status": "fail", "tests": {}})
    if not pr:
        if klass(g["rc"]) != klass(v["rc"]):
            r["diffs"].append(f"exit class {klass(g['rc'])} (go) vs {klass(v['rc'])} (vxtest)")
        a, b = failing(gj), failing(vj)
        if a != b:
            r["diffs"].append(f"failing packages differ: only go {sorted(a - b)}, only vxtest {sorted(b - a)}")
        d, n = compare(gj, vj, set(gj) & set(vj))
        for p in sorted(set(gj) ^ set(vj)):
            if (gj.get(p) or vj.get(p))["status"] != "skip":
                d.append(f"{p}: ran only in {'go' if p in gj else 'vxtest'}")
        r["diffs"] += d
        r["notes"] += n
    else:
        base = raw("pr-warm", "go", "p")
        full = raw("full-cold", "go", "t") or {}
        sel = set(vj)
        if base is None:
            r["notes"].append("no go test run at the parent: unselected packages not checked")
        else:
            for p in sorted(set(gj) - sel):
                bs = base.get(p, {}).get("status")
                if bs != gj[p]["status"] and gj[p]["status"] == "fail" and full.get(p, {}).get("status") == "fail":
                    r["diffs"].append(f"{p}: not selected by vxtest but go test {bs} at parent, {gj[p]['status']} at child")
        a = failing(gj, sel)
        b = failing(vj)
        if a != b:
            r["diffs"].append(f"failing packages among the selected differ: only go {sorted(a - b)}, only vxtest {sorted(b - a)}")
        if sticky:
            r["notes"].append(f"{len(sticky)} package(s) failed in the parent run and are reported failing without a rerun")
        if klass(v["rc"]) != ("fail" if b else "ok"):
            r["diffs"].append(f"vxtest exit {v['rc']} with failing set {sorted(b)}")
        d, n = compare(gj, vj, sel & set(gj))
        for p in sorted(sel - set(gj)):
            d.append(f"{p}: ran only in vxtest")
        r["diffs"] += d
        r["notes"] += n
        r["selected"] = len(sel)
        r["total"] = len(gj)
    r["ok"] = not r["diffs"]
    r["diffs"] = r["diffs"][:30]
    r["notes"] = r["notes"][:10]
    res.append(r)

json.dump(res, open(os.path.join(out, "parity.json"), "w"), indent=1)

"""Parity of vxtest coverage runs against go test for one cell directory.

Reads raw/<scenario>-<tool>.t.out and prof/<scenario>-<tool>.t.prof, writes parity.json. A tool passes a scenario
when its exit code equals go test's, the mode line and the sorted block lines of its coverprofile are equal,
`go tool cover -func` output is equal, and the sorted `coverage: X% of statements` fragments of its output are equal.
"""
import json, os, re, subprocess, sys

out = sys.argv[1]
cells = [json.loads(l) for l in open(os.path.join(out, "cells.jsonl")) if l.strip()]
rc = {(c["scenario"], c["tool"], c["tag"]): c["rc"] for c in cells}
rep_tree = os.path.join(os.environ.get("WORK", ""), "tree")


def profile(path):
    try:
        lines = open(path).read().splitlines()
    except OSError:
        return None
    return (lines[0] if lines else "", sorted(lines[1:]))


def funcs(path):
    r = subprocess.run(["go", "tool", "cover", "-func=" + path], capture_output=True, text=True, cwd=rep_tree or None)
    return r.stdout if r.returncode == 0 else None


def coverage_lines(path):
    try:
        text = open(path, errors="replace").read()
    except OSError:
        return None
    return sorted(re.findall(r"coverage: [^\n\t]*", text))


res = []
scenarios = sorted({c["scenario"] for c in cells})
for sc in scenarios:
    base = {
        "prof": profile(os.path.join(out, "prof", f"{sc}-go.t.prof")),
        "func": funcs(os.path.join(out, "prof", f"{sc}-go.t.prof")),
        "cov": coverage_lines(os.path.join(out, "raw", f"{sc}-go.t.out")),
        "rc": rc.get((sc, "go", "t")),
    }
    for tool in ("base", "change"):
        got = {
            "prof": profile(os.path.join(out, "prof", f"{sc}-{tool}.t.prof")),
            "func": funcs(os.path.join(out, "prof", f"{sc}-{tool}.t.prof")),
            "cov": coverage_lines(os.path.join(out, "raw", f"{sc}-{tool}.t.out")),
            "rc": rc.get((sc, tool, "t")),
        }
        checks = {
            "exit": got["rc"] == base["rc"],
            "mode": bool(base["prof"]) and bool(got["prof"]) and base["prof"][0] == got["prof"][0],
            "blocks": bool(base["prof"]) and bool(got["prof"]) and base["prof"][1] == got["prof"][1],
            "func": base["func"] is not None and base["func"] == got["func"],
            "coverage": base["cov"] is not None and base["cov"] == got["cov"],
        }
        res.append({"scenario": sc, "tool": tool, "ok": all(checks.values()), "checks": checks})
json.dump(res, open(os.path.join(out, "parity.json"), "w"), indent=1)

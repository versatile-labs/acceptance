#!/usr/bin/env python3
"""Lists the benchmark jobs: one per corpus and pair, each with its groups of scenarios that run interleaved.

usage: bench-groups.py <scenarios.json> <corpora-regex> <pairs-regex>   prints {"include": [...]} as one JSON line
"""
import json
import re
import sys

path, corpora_re, pairs_re = sys.argv[1], re.compile(sys.argv[2] or "."), re.compile(sys.argv[3] or ".")
data = json.load(open(path))
scenarios = data["scenarios"]
CORPORA = ["cobra", "etcd", "prometheus", "hugo", "kubernetes"]
SKIP = re.compile(r"(vxtest|oss-month|daily-count1|parse-|fmt-editor|fmt-default|aa-|lint-notypes|lint-clock)")


def measurable(s, corpus):
    i = s["id"]
    if s["corpus"] != corpus or s.get("pending") or i.endswith("-ghp") or "-ghp-" in i or SKIP.match(i):
        return False
    return not i.startswith("tier-t-") or i.endswith(("-ghu-peer", "-ghu-vxlint"))


def groups(corpus):
    seen, out = set(), []
    for s in scenarios:
        if not measurable(s, corpus) or s["id"] in seen or not s.get("baseline"):
            continue
        g = [s["baseline"], s["id"]]
        if s["id"].startswith("typed-"):
            stem = s["id"].rsplit("-", 1)[0] + "-"
            g += [x["id"] for x in scenarios if x["id"].startswith(stem) and x["id"] not in g and not x.get("baseline")]
        seen.update(g)
        out.append(g)
    return out


def pair(g):
    i = g[1]
    if i.startswith("daily-ci"):
        return "lint-cold"
    if i.startswith("lint-equal"):
        return "lint-hot" if "-rerun-" in i else "lint-warm"
    if i.startswith(("typed", "tier")):
        return "typed"
    return "fmt-" + i.split("-")[1]


include = []
for corpus in CORPORA:
    if not corpora_re.search(corpus):
        continue
    by = {}
    for g in groups(corpus):
        by.setdefault(pair(g), []).append(" ".join(g))
    for name, gs in by.items():
        if pairs_re.search(name):
            include.append({"corpus": corpus, "pair": name, "groups": ";".join(gs), "n": len(gs), "id": f"{corpus}-{name}"})
if pairs_re.search("aa"):
    include.append({"corpus": "etcd", "pair": "aa", "groups": "aa-gofmt-etcd-1 aa-gofmt-etcd-2;aa-vxfmt-etcd-1 aa-vxfmt-etcd-2", "n": 2, "id": "etcd-aa"})
print(json.dumps({"include": include}, separators=(",", ":")))

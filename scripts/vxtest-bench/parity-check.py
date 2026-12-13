"""Vet parity of go test against vxtest -vet-engine vxlint (and the go engine as a control) on one repository.

Reads parity-raw/<label>-<tool>.{out.gz,rc}, writes parity.json. Compared: exit class, set of failing
packages, set of diagnostic and failure lines, and their order. Per seeded analyzer file: the count of
diagnostics each tool printed.
"""
import gzip, json, os, re, sys

out = sys.argv[1]
raw = os.path.join(out, "parity-raw")
SKIP = re.compile(r"^(vxtest:|FAIL$|ok\s|\?\s|PASS$|--- |=== |coverage:|$)")
TIME = re.compile(r"\t(\(cached\)|[0-9.]+s)(\tcoverage:.*)?$")
FAIL = re.compile(r"^FAIL\t(\S+)")
SEED = re.compile(r"zzvet_([a-z]+?)(?:_test)?\.go|zzvet_(testsx)_test\.go")


def read(label, tool):
    base = os.path.join(raw, f"{label}-{tool}")
    if os.path.exists(base + ".unavailable"):
        return None
    try:
        rc = int(open(base + ".rc").read().strip())
        text = gzip.open(base + ".out.gz", "rt", errors="replace").read()
    except (OSError, ValueError):
        return {"missing": True}
    lines, failing = [], set()
    fell = "running go test" in text and "vxtest: warning" in text
    for ln in text.splitlines():
        ln = TIME.sub("", ln.rstrip())
        if SKIP.match(ln):
            continue
        lines.append(ln)
        m = FAIL.match(ln)
        if m:
            failing.add(m.group(1))
    per = {}
    for ln in lines:
        m = re.search(r"zzvet_(\w+?)(_test)?\.go", ln)
        if m:
            per[m.group(1)] = per.get(m.group(1), 0) + 1
    return {"rc": "ok" if rc == 0 else "fail", "rcn": rc, "failing": failing, "lines": lines, "per": per, "fell": fell}


rows = []
for label in ("clean", "seeded"):
    ref = read(label, "go")
    if ref is None:
        rows.append({"label": label, "engine": "-", "status": "unavailable", "diffs": ["no seed package"]})
        continue
    for tool, name in (("vxgo", "vxtest -vet-engine go (control)"), ("vxlint", "vxtest -vet-engine vxlint"), ("vxlintgo", "vxtest -vet-engine vxlint -build go")):
        got = read(label, tool)
        r = {"label": label, "engine": name, "status": "ok", "diffs": []}
        if got is None:
            r["status"] = "unavailable"
        elif ref.get("missing") or got.get("missing"):
            r["status"], r["diffs"] = "diff", ["missing output"]
        else:
            if got["fell"]:
                r["diffs"].append("vxtest fell back to go test: the comparison is vacuous")
            if ref["rc"] != got["rc"]:
                r["diffs"].append(f"exit class {ref['rc']} ({ref['rcn']}) in go test vs {got['rc']} ({got['rcn']})")
            if ref["failing"] != got["failing"]:
                r["diffs"].append(f"failing packages: only go test {sorted(ref['failing'] - got['failing'])[:5]}, only vxtest {sorted(got['failing'] - ref['failing'])[:5]}")
            a, b = set(ref["lines"]), set(got["lines"])
            if a != b:
                r["diffs"].append(f"text: only go test {sorted(a - b)[:6]}, only vxtest {sorted(b - a)[:6]}")
            elif ref["lines"] != got["lines"]:
                r["order_only"] = True
            if label == "seeded":
                r["analyzers_go"] = ref["per"]
                r["analyzers_vx"] = got["per"]
            r["status"] = "diff" if r["diffs"] else "ok"
        r["go_lines"] = len(ref["lines"])
        rows.append(r)
if any(r["label"] == "seeded" and r["engine"] != "-" for r in rows):
    seeded_ref = read("seeded", "go")
    if seeded_ref and not seeded_ref["lines"]:
        rows.append({"label": "seeded", "engine": "-", "status": "diff", "diffs": ["seeded run printed nothing in go test: vacuous"]})
json.dump(rows, open(os.path.join(out, "parity.json"), "w"), indent=1, default=list)

"""Parity of go test against each vxtest vet engine on one repository (clean and seeded runs).

Reads parity-raw/<label>-<tool>.{out.gz,err,rc}, writes parity.json: one row per label and engine.
Compared: exit class, set of failing packages, set of vet diagnostics (file:line:col: text).
"""
import gzip, json, os, re, sys

out = sys.argv[1]
raw = os.path.join(out, "parity-raw")
DIAG = re.compile(r"^(?:vet: )?(?:\./)?(\S+\.go):(\d+):(\d+): (.*)$")


def read(label, tool):
    base = os.path.join(raw, f"{label}-{tool}")
    if os.path.exists(base + ".unavailable"):
        return None
    try:
        rc = int(open(base + ".rc").read().strip())
        text = gzip.open(base + ".out.gz", "rt", errors="replace").read()
        err = open(base + ".err", errors="replace").read()
    except (OSError, ValueError):
        return {"missing": True}
    failing, diags, lines = set(), set(), []
    for ln in text.splitlines():
        if not ln.startswith("{"):
            lines.append(ln)
            continue
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        if e.get("Action") == "fail" and e.get("Package") and not e.get("Test"):
            failing.add(e["Package"])
        if e.get("Action") == "output":
            lines += e.get("Output", "").splitlines()
    lines += err.splitlines()
    for ln in lines:
        m = DIAG.match(ln.strip())
        if m:
            diags.add((m.group(1), int(m.group(2)), int(m.group(3)), m.group(4).strip()))
    return {"rc": "ok" if rc == 0 else "fail", "failing": failing, "diags": diags}


rows = []
for label in ("clean", "seeded"):
    ref = read(label, "go")
    if ref is None:
        rows.append({"label": label, "engine": "-", "status": "unavailable", "diffs": ["no seed"]})
        continue
    for tool, name in (("vxgo", "go"), ("vxlint", "vxlint (-build native)"), ("vxlintgo", "vxlint (-build go)")):
        got = read(label, tool)
        r = {"label": label, "engine": name, "status": "ok", "diffs": []}
        if got is None:
            r["status"] = "unavailable"
        elif ref.get("missing") or got.get("missing"):
            r["status"], r["diffs"] = "diff", ["missing output"]
        else:
            if ref["rc"] != got["rc"]:
                r["diffs"].append(f"exit class {ref['rc']} (go test) vs {got['rc']} (vxtest)")
            if ref["failing"] != got["failing"]:
                r["diffs"].append(f"failing packages: only go test {sorted(ref['failing'] - got['failing'])}, only vxtest {sorted(got['failing'] - ref['failing'])}")
            if ref["diags"] != got["diags"]:
                r["diffs"].append(f"vet diagnostics: only go test {sorted(ref['diags'] - got['diags'])[:5]}, only vxtest {sorted(got['diags'] - ref['diags'])[:5]}")
            if label == "seeded" and not ref["diags"]:
                r["diffs"].append("seeded vet failure produced no diagnostic in go test: the check is vacuous")
            r["status"] = "diff" if r["diffs"] else "ok"
            r["go_diag_count"] = len(ref["diags"])
        rows.append(r)
json.dump(rows, open(os.path.join(out, "parity.json"), "w"), indent=1, default=list)

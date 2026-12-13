"""Collects parity.json of every repository job into one matrix: results/report.md and results/parity.json."""
import glob, json, os, sys

records, out, url = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
rows, md = [], []
for d in sorted(glob.glob(os.path.join(records, "vxtbench-r*"))):
    try:
        meta = json.load(open(os.path.join(d, "meta.json")))
        par = json.load(open(os.path.join(d, "parity.json")))
    except (OSError, ValueError):
        rows.append({"repo": os.path.basename(d), "error": "no parity.json"})
        continue
    for r in par:
        r.update(repo=meta["repo"], tag=meta["tag"], pkgs=meta["pkgs"])
        rows.append(r)
    meta_any = meta
json.dump(rows, open(os.path.join(out, "parity.json"), "w"), indent=1)
repos = sorted({r["repo"] for r in rows})


def cell(repo, label, engine):
    for r in rows:
        if r.get("repo") == repo and r.get("label") == label and r.get("engine") == engine:
            return "same" if r["status"] == "ok" else ("n/a" if r["status"] == "unavailable" else "DIFF")
    return "missing"


md.append(f"# vxtest vet parity against go test\n\nRun: {url}\n\nvxtest: {meta_any.get('vxtest', '?') if rows else '?'}\n")
md.append("| repo | tag | packages | clean: go engine | clean: vxlint | clean: vxlint -build go | seeded: go engine | seeded: vxlint | seeded: vxlint -build go |\n|---|---|---|---|---|---|---|---|---|")
E1, E2, E3 = "vxtest -vet-engine go (control)", "vxtest -vet-engine vxlint", "vxtest -vet-engine vxlint -build go"
for repo in repos:
    r0 = next(r for r in rows if r.get("repo") == repo)
    md.append(f"| {repo} | {r0.get('tag','')} | `{r0.get('pkgs','')}` | {cell(repo,'clean',E1)} | {cell(repo,'clean',E2)} | {cell(repo,'clean',E3)} | {cell(repo,'seeded',E1)} | {cell(repo,'seeded',E2)} | {cell(repo,'seeded',E3)} |")
md.append("\n## Seeded diagnostics per analyzer (go test count / vxlint count)\n")
names = sorted({k for r in rows for k in (r.get("analyzers_go") or {})})
md.append("| repo | " + " | ".join(names) + " |\n|---|" + "---|" * len(names))
for repo in repos:
    r = next((r for r in rows if r.get("repo") == repo and r.get("label") == "seeded" and r.get("engine") == E2 and "analyzers_go" in r), None)
    if r:
        md.append(f"| {repo} | " + " | ".join(f"{r['analyzers_go'].get(n,0)}/{r['analyzers_vx'].get(n,0)}" for n in names) + " |")
md.append("\n## Differences\n")
bad = [r for r in rows if r.get("status") == "diff" or r.get("error")]
for r in bad:
    md.append(f"- {r.get('repo')} {r.get('label','')} {r.get('engine','')}: " + "; ".join(r.get("diffs", [r.get("error", "")])))
if not bad:
    md.append("none")
open(os.path.join(out, "report.md"), "w").write("\n".join(md) + "\n")

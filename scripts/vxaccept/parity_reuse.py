#!/usr/bin/env python3
"""Compare each planned vxaccept repository with its matching golangci-lint baseline in shadow mode."""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import baseline_import as baseline


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def fingerprint(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def portable_inputs(side):
    return {k: v for k, v in side["inputs"].items() if k not in ("harness", "digest")}


def key(side, producer):
    inputs = side.get("inputs") or {}
    if not producer or not inputs.get("digest") or not inputs.get("policy") or inputs.get("unidentified"):
        return None
    return fingerprint({"domain": "vxaccept/golangci-reuse/1", "producer": producer, "inputs": portable_inputs(side)})


def failed_step(step):
    name, code = step.get("name"), step.get("exit", 0)
    if code < 0 or step.get("error"):
        return True
    if name in ("lint", "vxlint migrate", "vxfmt migrate"):
        return code > 1
    return name in ("fmt", "migrate") and code != 0


def eligible(side):
    if side.get("schema") != "vxc-accept/side/1":
        return False, "wrong schema"
    if side.get("side") != "golangci":
        return False, "wrong side"
    ci_class = (side.get("ci") or {}).get("class")
    if ci_class != "ok":
        return False, f"ci.class is {ci_class}"
    for step in side.get("steps") or []:
        if failed_step(step):
            return False, f"failed step: {step.get('name')}"
    lint = side.get("lint") or {}
    if lint.get("errors"):
        return False, "lint errors"
    if any(f.get("linter") == "typecheck" for field in ("findings", "formatterFindings") for f in lint.get(field) or []):
        return False, "typecheck finding"
    if type(lint.get("exit")) is not int or lint["exit"] not in (0, 1):
        return False, f"lint.exit is {lint.get('exit')}"
    fmt = side.get("fmt") or {}
    if fmt.get("ran") and (type(fmt.get("exit")) is not int or fmt["exit"] != 0):
        return False, f"fmt.exit is {fmt.get('exit')}"
    inputs = side.get("inputs") or {}
    if inputs.get("unidentified"):
        return False, "inputs.unidentified is non-empty"
    if not inputs.get("digest"):
        return False, "empty inputs.digest"
    return True, ""


def semantic(side):
    lint = side.get("lint") or {}
    fmt = side.get("fmt") or {}
    result = {"exit": lint.get("exit"), "presets": lint.get("presets")}
    for field in ("findings", "formatterFindings"):
        result[field] = sorted(canonical(f) for f in lint.get(field) or [])
    return fingerprint({
        "lint": result,
        "fmt": {"ran": fmt.get("ran"), "exit": fmt.get("exit"), "diffSha256": fmt.get("diffSha256"),
                "changed": sorted(fmt.get("changed") or [], key=canonical)},
        "overrides": side.get("overrides"),
    })


def quarantine(results_dir):
    return {json.loads(line)["repo"] for path in Path(results_dir).rglob("findings-conflicts.jsonl")
            for line in path.read_text().splitlines() if line.strip()}


def miss(reason):
    return {"status": "miss", "reason": reason}


def compare(live, stored, live_producer, stored_producer):
    for name, side in (("live", live), ("stored", stored)):
        ok, why = eligible(side)
        if not ok:
            return miss(f"{name} not eligible: {why}")
        if not side["inputs"].get("policy"):
            return miss(f"{name} not eligible: missing inputs.policy")
    if not live_producer or not stored_producer:
        return miss("producer unknown")
    if live_producer != stored_producer:
        return miss("producer differs")
    if key(live, live_producer) != key(stored, stored_producer):
        a, b = portable_inputs(live), portable_inputs(stored)
        fields = sorted(k for k in a.keys() | b.keys() if k not in a or k not in b or canonical(a[k]) != canonical(b[k]))
        return miss("inputs differ: " + ", ".join(fields))
    return {"status": "would-reuse", "semanticEqual": semantic(live) == semantic(stored)}


def check_cell(root, cell, repo, producers, run_producer, run_harness, sets=None):
    try:
        live = json.loads((cell / "out/golangci.json").read_text())
    except (OSError, ValueError):
        return miss("live not eligible: missing or invalid golangci.json")
    if not isinstance(live, dict) or live.get("repo") != repo:
        return miss("live not eligible: wrong repository")
    try:
        if sets is None:
            sets = baseline.load_repo_sets(root)
        location = baseline.parity_location(cell, live, sets)
    except (baseline.ImportError_, KeyError) as exc:
        return miss(f"live not eligible: {exc}")
    path, prov_path = baseline.findings_paths(root.joinpath("baselines", *location), repo)
    try:
        stored = baseline.read_findings(root, path)
        prov = baseline.read_optional(prov_path)
    except FileNotFoundError:
        return miss("no stored side")
    except (OSError, ValueError, EOFError):
        return miss("stored not eligible: unreadable side or provenance")
    if not isinstance(stored, dict) or stored.get("repo") != live["repo"]:
        return miss("stored not eligible: wrong repository")
    live_hash = (live.get("inputs") or {}).get("harness")
    stored_hash = (stored.get("inputs") or {}).get("harness")
    if not run_harness or live_hash != run_harness:
        run_producer = None
    live_producer = run_producer or producers.get(live_hash, {}).get("producer")
    stored_producer = prov.get("producer") if prov.get("harness", stored_hash) == stored_hash else None
    stored_producer = stored_producer or producers.get(stored_hash, {}).get("producer")
    return compare(live, stored, live_producer, stored_producer)


def shadow(records, out, root, tools):
    plan = json.loads((records / "vxaccept-plan/matrix.json").read_text())
    planned = {entry["repo"]: entry["slug"] for entry in plan["include"]}
    sets = baseline.load_repo_sets(root)
    producers = baseline.read_optional(root / "baselines/producers.json")
    run_producer = baseline.read_optional(tools / "META.json").get("vxacceptProducerSha256")
    run_harness = baseline.release_harness(tools)
    excluded = quarantine(root / "results")
    rows = []
    for repo, slug in planned.items():
        cell = records / f"vxaccept-{slug}" / slug
        try:
            if not cell.is_dir():
                result = miss("missing artifact")
            elif not (cell / "out/golangci.json").is_file():
                result = miss("missing golangci side")
            elif repo in excluded:
                result = miss("quarantined")
            else:
                result = check_cell(root, cell, repo, producers, run_producer, run_harness, sets)
        except Exception as exc:
            print(f"::warning::parity reuse: {repo}: {exc}", file=sys.stderr)
            result = miss("live not eligible: could not compare sides")
        rows.append({"repo": repo, **result})

    reused = sum(r["status"] == "would-reuse" for r in rows)
    different = sum(r.get("semanticEqual") is False for r in rows)
    totals = {"repositories": len(rows), "accounted": len(rows), "planned": len(planned),
              "wouldReuse": reused, "miss": len(rows) - reused, "different": different}
    baseline.write_json(out / "reuse-shadow.json", {"repos": rows, "totals": totals})
    headline = (f"Accounted for {len(rows)} of {len(planned)} planned repositories. "
                f"Would reuse {reused} of {len(planned)} golangci-lint sides. {different} would give a different result.")
    print(headline)
    section = f"\n## golangci-lint reuse (shadow mode)\n\n{headline}\n"
    if different:
        warning = "Different results for " + ", ".join(r["repo"] for r in rows if r.get("semanticEqual") is False)
        print(f"::warning::{warning}")
        section += f"\n**Warning** {warning}\n"
    for target in filter(None, (out / "report.md", os.environ.get("GITHUB_STEP_SUMMARY"))):
        with open(target, "a", encoding="utf-8") as f:
            f.write(section)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(required=True)
    report = sub.add_parser("shadow")
    report.add_argument("records", type=Path, help="downloaded vxaccept-plan and vxaccept-<slug> artifacts")
    report.add_argument("out", type=Path, help="aggregate directory containing report.md")
    report.add_argument("--root", type=Path, default=baseline.ROOT, help="checkout holding baselines/ and results/")
    report.add_argument("--tools", type=Path, help="release metadata directory (default: aggregate directory)")
    args = ap.parse_args(argv)
    try:
        shadow(args.records, args.out, args.root, args.tools or args.out)
    except Exception as exc:
        print(f"::warning::parity reuse shadow report unavailable: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Report which live golangci-lint sides could have reused stored findings and whether parity would have changed."""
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
    if not producer or not inputs.get("digest") or not inputs.get("policy"):
        return None
    return fingerprint({"domain": "vxaccept/golangci-reuse/1", "producer": producer, "inputs": portable_inputs(side)})


def eligible(side):
    if side.get("schema") != "vxc-accept/side/1":
        return False, "wrong schema"
    if side.get("side") != "golangci":
        return False, "wrong side"
    ci_class = (side.get("ci") or {}).get("class")
    if "ci" in side and ci_class != "ok":
        return False, f"ci.class is {ci_class}"
    lint = side.get("lint") or {}
    if lint.get("errors"):
        return False, "lint errors"
    if any(f.get("linter") == "typecheck" for field in ("findings", "formatterFindings") for f in lint.get(field) or []):
        return False, "typecheck finding"
    if not (side.get("inputs") or {}).get("digest"):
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


def check_cell(root, cell, producers, run_producer, run_harness):
    try:
        live = json.loads((cell / "out/golangci.json").read_text())
    except (OSError, ValueError):
        return miss("live not eligible: missing or invalid golangci.json")
    if not isinstance(live, dict) or baseline.slug(live.get("repo", "")) != cell.name:
        return miss("live not eligible: wrong repository")
    try:
        candidates = (root / "baselines").glob(f"golangci-lint-*/*/*/findings/{cell.name}.json.gz")
        paths = [(path, baseline.read_optional(path.with_name(f"{cell.name}.provenance.json"))) for path in candidates]
        if not paths:
            return miss("no stored side")
        path, prov = max(paths, key=lambda item: (item[1].get("run", 0), item[0]))
        stored = baseline.read_findings(root, path)
    except FileNotFoundError:
        return miss("no stored side")
    except (OSError, ValueError, EOFError):
        return miss("stored not eligible: unreadable side or provenance")
    if not isinstance(stored, dict) or stored.get("repo") != live["repo"]:
        return miss("stored not eligible: wrong repository")
    live_hash = (live.get("inputs") or {}).get("harness")
    stored_hash = (stored.get("inputs") or {}).get("harness")
    if run_harness and live_hash != run_harness:
        run_producer = None
    live_producer = run_producer or producers.get(live_hash, {}).get("producer")
    stored_producer = prov.get("producer") if prov.get("harness", stored_hash) == stored_hash else None
    stored_producer = stored_producer or producers.get(stored_hash, {}).get("producer")
    return compare(live, stored, live_producer, stored_producer)


def shadow(records, out, root, tools):
    producers = baseline.read_optional(root / "baselines/producers.json")
    run_producer = baseline.read_optional(tools / "META.json").get("vxacceptProducerSha256")
    run_harness = baseline.release_harness(tools)
    excluded = quarantine(root / "results")
    rows = []
    for cell in sorted(records.glob("vxaccept-*/*")):
        if not cell.is_dir() or cell.parent.name != f"vxaccept-{cell.name}":
            continue
        repo = cell.name.replace("__", "/", 1)
        try:
            result = miss("quarantined") if repo in excluded else check_cell(root, cell, producers, run_producer, run_harness)
        except Exception as exc:
            print(f"::warning::parity reuse: {repo}: {exc}", file=sys.stderr)
            result = miss("live not eligible: could not compare sides")
        rows.append({"repo": repo, **result})

    reused = sum(r["status"] == "would-reuse" for r in rows)
    different = sum(r.get("semanticEqual") is False for r in rows)
    totals = {"repositories": len(rows), "wouldReuse": reused, "miss": len(rows) - reused, "different": different}
    baseline.write_json(out / "reuse-shadow.json", {"repos": rows, "totals": totals})
    headline = f"Would reuse {reused} of {len(rows)} golangci-lint sides. {different} would give a different result."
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
    report.add_argument("records", type=Path, help="downloaded vxaccept-<slug> artifacts")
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

#!/usr/bin/env python3
"""Look up, verify and report reuse of golangci-lint parity sides."""
import argparse
import hashlib
import json
import os
import re
import subprocess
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


def semantic_fields(side):
    lint = side.get("lint") or {}
    fmt = side.get("fmt") or {}
    result = {"exit": lint.get("exit"), "presets": lint.get("presets")}
    for field in ("findings", "formatterFindings"):
        result[field] = sorted(canonical(f) for f in lint.get(field) or [])
    return {
        "lint": result,
        "fmt": {"ran": fmt.get("ran"), "exit": fmt.get("exit"), "diffSha256": fmt.get("diffSha256"),
                "changed": sorted(fmt.get("changed") or [], key=canonical)},
        "overrides": side.get("overrides"),
    }


def semantic(side):
    return fingerprint(semantic_fields(side))


def quarantine(results_dir):
    return {json.loads(line)["repo"] for path in Path(results_dir).rglob("findings-conflicts.jsonl")
            for line in path.read_text().splitlines() if line.strip()}


def miss(reason):
    return {"status": "miss", "reason": reason}


def match_inputs(live, stored, live_producer, stored_producer):
    ok, why = eligible(stored)
    if not ok:
        return miss(f"stored not eligible: {why}")
    if not stored["inputs"].get("policy"):
        return miss("stored not eligible: missing inputs.policy")
    if not live_producer or not stored_producer:
        return miss("producer unknown")
    if live_producer != stored_producer:
        return miss("producer differs")
    current = key(live, live_producer)
    if not current:
        return miss("live not eligible: missing or unidentified inputs")
    if current != key(stored, stored_producer):
        a, b = portable_inputs(live), portable_inputs(stored)
        fields = sorted(k for k in a.keys() | b.keys() if k not in a or k not in b or canonical(a[k]) != canonical(b[k]))
        return miss("inputs differ: " + ", ".join(fields))
    return None


def compare(live, stored, live_producer, stored_producer):
    ok, why = eligible(live)
    if not ok:
        return miss(f"live not eligible: {why}")
    if not live["inputs"].get("policy"):
        return miss("live not eligible: missing inputs.policy")
    mismatch = match_inputs(live, stored, live_producer, stored_producer)
    return mismatch or {"status": "would-reuse", "semanticEqual": semantic(live) == semantic(stored)}


def read_stored(root, path, fetch):
    try:
        return baseline.read_findings(root, path)
    except FileNotFoundError:
        if not fetch or not path.is_file():
            raise
        subprocess.run(["git", "lfs", "pull", f"--include={path.relative_to(root)}"], cwd=root,
                       stdout=sys.stderr, check=True, timeout=120)
        return baseline.read_findings(root, path)


def candidate(root, cell, live, sets, producers, fetch=False):
    try:
        location = baseline.parity_location(cell, live, sets)
    except (baseline.ImportError_, KeyError) as exc:
        raise ValueError(f"live not eligible: {exc}") from exc
    repo = live["repo"]
    path, prov_path = baseline.findings_paths(root.joinpath("baselines", *location), repo)
    try:
        prov = baseline.read_optional(prov_path)
        stored = read_stored(root, path, fetch)
    except FileNotFoundError as exc:
        raise ValueError("no stored side") from exc
    except (OSError, ValueError, EOFError, subprocess.SubprocessError) as exc:
        raise ValueError("stored not eligible: unreadable side or provenance") from exc
    if not isinstance(stored, dict) or stored.get("repo") != repo or prov.get("repo", repo) != repo:
        raise ValueError("stored not eligible: wrong repository")
    if stored.get("commit") != live["commit"]:
        raise ValueError("stored not eligible: wrong commit")
    harness = (stored.get("inputs") or {}).get("harness")
    producer = prov.get("producer") if prov.get("harness", harness) == harness else None
    mapped = producers.get(harness, {}).get("producer")
    return stored, prov, producer or mapped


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
        stored, _, stored_producer = candidate(root, cell, live, sets, producers)
    except ValueError as exc:
        return miss(str(exc))
    live_hash = (live.get("inputs") or {}).get("harness")
    if not run_harness or live_hash != run_harness:
        run_producer = None
    live_producer = run_producer or producers.get(live_hash, {}).get("producer")
    return compare(live, stored, live_producer, stored_producer)


def release_producer(tools, inputs):
    harness = baseline.release_harness(tools)
    if not harness or harness != inputs.get("harness"):
        return None
    with (tools / "vxaccept").open("rb") as binary:
        if hashlib.file_digest(binary, "sha256").hexdigest() != harness:
            return None
    producer = baseline.read_optional(tools / "META.json").get("vxacceptProducerSha256")
    return producer if re.fullmatch("[0-9a-f]{64}", producer or "") else None


def audit_selected(reuse_key, pct):
    if not 0 <= pct <= 100:
        raise ValueError("audit percentage must be between 0 and 100")
    return int(reuse_key, 16) % 100 < pct


def lookup(args):
    inputs = json.loads(args.inputs.read_text())
    if inputs.get("repo") != args.repo or inputs.get("commit") != args.commit or inputs.get("mode") != "golangci":
        return miss("live not eligible: wrong repository, commit or mode")
    if args.repo in quarantine(args.root / "results"):
        return miss("quarantined")
    producer = release_producer(args.tools, inputs)
    producers = baseline.read_optional(args.root / "baselines/producers.json")
    if not producer or producers.get(inputs["harness"], {}).get("producer", producer) != producer:
        return miss("producer unknown")
    live = {"inputs": inputs, "repo": args.repo, "commit": args.commit, "tools": inputs["tools"]}
    try:
        stored, prov, stored_producer = candidate(args.root, args.cell, live, baseline.load_repo_sets(args.root),
                                                  producers, fetch=True)
    except ValueError as exc:
        return miss(str(exc))
    mismatch = match_inputs(live, stored, producer, stored_producer)
    if mismatch:
        return mismatch
    harness = stored["inputs"].get("harness")
    if type(prov.get("run")) is not int or prov["run"] <= 0 or not harness or prov.get("harness") != harness:
        return miss("stored not eligible: missing or inconsistent provenance")
    if producers.get(harness, {}).get("producer", producer) != producer:
        return miss("stored not eligible: conflicting producers")
    if stored.get("tools") != inputs["tools"] or "reused" in stored["ci"]:
        return miss("stored not eligible: inconsistent tools or reused side")
    source = {"fromRun": prov["run"], "producer": producer, "key": key(live, producer)}
    action = "verify"
    if args.mode == "on":
        action = "audit" if audit_selected(source["key"], args.audit_pct) else "reuse"
    if action == "reuse":
        stored["ci"] = {"side": "golangci", "class": "ok", "reason": "", "reused": source,
                        "findings": len(stored["lint"].get("findings") or []), "lintExit": stored["lint"]["exit"]}
    baseline.write_json(args.stored, stored)
    return {"status": "hit", "reason": "matching producer and inputs", "source": source, "action": action}


def verify(live, stored, source):
    before, after = semantic(stored), semantic(live)
    if before != after:
        a, b = semantic_fields(stored), semantic_fields(live)
        fields = [f"{part}.{field}" for part in ("lint", "fmt") for field in a[part]
                  if canonical(a[part][field]) != canonical(b[part][field])]
        if canonical(a["overrides"]) != canonical(b["overrides"]):
            fields.append("overrides")
        return {"verified": "differs", "difference": {"fields": fields, "stored": before, "live": after}}
    ok, why = eligible(live)
    if not ok or key(live, source["producer"]) != source["key"]:
        return {"verificationError": why or "live inputs changed"}
    return {"verified": "equal"}


def side_status(cell):
    status = baseline.read_optional(cell / "sides/golangci.status.json")
    if status:
        return status
    try:
        side = baseline.read_optional(cell / "out/golangci.json")
    except (OSError, ValueError):
        return {}
    return (side.get("ci") or {}) if isinstance(side, dict) else {}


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
        ci = side_status(cell)
        try:
            if not cell.is_dir():
                result = miss("missing artifact")
            elif not (cell / "out/golangci.json").is_file():
                result = miss("missing golangci side")
            elif ci.get("reused"):
                result = {"status": "reused", "reused": ci["reused"]}
            elif repo in excluded:
                result = miss("quarantined")
            else:
                result = check_cell(root, cell, repo, producers, run_producer, run_harness, sets)
        except Exception as exc:
            print(f"::warning::parity reuse: {repo}: {exc}", file=sys.stderr)
            result = miss("live not eligible: could not compare sides")
        for field in ("lookup", "verified", "audited", "difference", "verificationError"):
            if field in ci:
                result[field] = ci[field]
        rows.append({"repo": repo, **result})

    possible = sum(r["status"] == "would-reuse" for r in rows)
    reused = [r for r in rows if r["status"] == "reused"]
    verified = sum(bool(r.get("verified")) and not r.get("audited") for r in rows)
    audited = sum(bool(r.get("audited")) for r in rows)
    different = {r["repo"] for r in rows if r.get("semanticEqual") is False or r.get("verified") == "differs"}
    totals = {"repositories": len(rows), "accounted": len(rows), "planned": len(planned),
              "wouldReuse": possible, "miss": sum(r["status"] == "miss" for r in rows), "different": len(different),
              "reused": len(reused), "verified": verified, "audited": audited}
    baseline.write_json(out / "reuse-shadow.json", {"repos": rows, "totals": totals})
    headline = (f"Accounted for {len(rows)} of {len(planned)} planned repositories. "
                f"Would reuse {possible} of {len(planned)} golangci-lint sides in shadow checks. "
                f"{len(different)} would give a different result. "
                f"Reused {len(reused)}, verified {verified}, audited {audited}.")
    print(headline)
    section = f"\n## golangci-lint reuse (shadow mode)\n\n{headline}\n"
    if reused:
        section += "\nFor these repositories golangci-lint timings and memory come from the original run.\n\n"
        for row in reused:
            section += f"- {row['repo']} reused from run {row['reused']['fromRun']}\n"
    failed = False
    for row in rows:
        if row["repo"] not in different and not row.get("verificationError"):
            continue
        audit = row.get("audited")
        error = audit or row.get("verified") or row.get("verificationError")
        label = "audit" if audit else "verification" if error else "shadow check"
        detail = row.get("verificationError") or "different results"
        fields = (row.get("difference") or {}).get("fields")
        if fields:
            detail += " in " + ", ".join(fields)
        message = f"golangci-lint reuse {label} for {row['repo']} found {detail}"
        print(f"::{'error' if error else 'warning'}::{message}")
        section += f"\n**{'Error' if error else 'Warning'}** {message}\n"
        if audit:
            failed = True
    for target in filter(None, (out / "report.md", os.environ.get("GITHUB_STEP_SUMMARY"))):
        with open(target, "a", encoding="utf-8") as f:
            f.write(section)
    return int(failed)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    find = sub.add_parser("lookup")
    find.add_argument("inputs", type=Path)
    find.add_argument("repo")
    find.add_argument("--commit", required=True)
    find.add_argument("--root", type=Path, default=baseline.ROOT)
    find.add_argument("--cell", type=Path, required=True)
    find.add_argument("--tools", type=Path, required=True)
    find.add_argument("--stored", type=Path, required=True)
    find.add_argument("--mode", choices=("on", "verify"), default="verify")
    find.add_argument("--audit-pct", type=int, default=10)
    check = sub.add_parser("verify")
    check.add_argument("live", type=Path)
    check.add_argument("stored", type=Path)
    check.add_argument("source", type=json.loads)
    check.add_argument("ci_class")
    report = sub.add_parser("shadow")
    report.add_argument("records", type=Path, help="downloaded vxaccept-plan and vxaccept-<slug> artifacts")
    report.add_argument("out", type=Path, help="aggregate directory containing report.md")
    report.add_argument("--root", type=Path, default=baseline.ROOT, help="checkout holding baselines/ and results/")
    report.add_argument("--tools", type=Path, help="release metadata directory (default: aggregate directory)")
    args = ap.parse_args(argv)
    try:
        if args.command == "lookup":
            print(canonical(lookup(args)))
        elif args.command == "verify":
            live = json.loads(args.live.read_text())
            live["ci"] = {"class": args.ci_class}
            print(canonical(verify(live, json.loads(args.stored.read_text()), args.source)))
        else:
            return shadow(args.records, args.out, args.root, args.tools or args.out)
    except Exception as exc:
        if args.command == "lookup":
            print(canonical(miss(f"lookup failed: {exc}")))
        elif args.command == "verify":
            print(canonical({"verificationError": str(exc)}))
        elif os.environ.get("PARITY_REUSE") == "on":
            print(f"::error::parity reuse audit report unavailable: {exc}", file=sys.stderr)
            return 1
        else:
            print(f"::warning::parity reuse shadow report unavailable: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

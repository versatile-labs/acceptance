#!/usr/bin/env python3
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


def strings(value):
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def valid_finding(finding):
    return (isinstance(finding, dict) and all(isinstance(finding.get(k), str) for k in ("file", "linter", "message"))
            and all(type(finding.get(k)) is int for k in ("line", "col"))
            and isinstance(finding.get("rule", ""), str) and isinstance(finding.get("generated", False), bool))


def valid_step(step):
    return (isinstance(step, dict) and isinstance(step.get("name"), str) and type(step.get("exit")) is int
            and isinstance(step.get("error", ""), str)
            and all(type(step.get(k)) is int for k in ("wallMs", "cpuMs", "maxRssKiB", "treeRssKiB")))


def valid_output(side):
    lint, fmt = side.get("lint"), side.get("fmt")
    tools = side.get("tools")
    return (strings(lint.get("presets")) and strings(lint.get("errors", []))
            and all(isinstance(lint.get(k), list) and all(map(valid_finding, lint[k]))
                    for k in ("findings", "formatterFindings"))
            and isinstance(fmt.get("ran"), bool) and type(fmt.get("exit")) is int
            and isinstance(fmt.get("diffSha256"), str) and isinstance(fmt.get("changed"), list)
            and all(isinstance(f, dict) and isinstance(f.get("file"), str) and isinstance(f.get("sha256"), str)
                    for f in fmt["changed"])
            and strings(side.get("overrides")) and isinstance(tools, list) and bool(tools)
            and all(isinstance(t, dict) and all(isinstance(t.get(k), str) for k in ("name", "version", "sha256"))
                    and isinstance(t.get("go", ""), str) for t in tools)
            and isinstance(side.get("goVersion"), str) and side["goVersion"] == side["inputs"].get("go")
            and tools == side["inputs"].get("tools"))


def eligible(side):
    if side.get("schema") != "vxc-accept/side/1":
        return False, "wrong schema"
    if side.get("side") != "golangci":
        return False, "wrong side"
    ci_class = side["ci"].get("class") if isinstance(side.get("ci"), dict) else None
    if ci_class != "ok":
        return False, f"ci.class is {ci_class}"
    if not isinstance(side.get("steps"), list) or not all(map(valid_step, side["steps"])):
        return False, "invalid steps"
    for step in side["steps"]:
        if failed_step(step):
            return False, f"failed step: {step.get('name')}"
    lint = side.get("lint", {})
    if not isinstance(lint, dict):
        return False, "invalid lint"
    if lint.get("errors"):
        return False, "lint errors"
    for field in ("findings", "formatterFindings"):
        findings = lint.get(field, [])
        if not isinstance(findings, list):
            return False, f"lint.{field} is not a list"
        if any(isinstance(f, dict) and str(f.get("linter")).split("/", 1)[0] == "typecheck" for f in findings):
            return False, "typecheck finding"
    if type(lint.get("exit")) is not int or lint["exit"] not in (0, 1):
        return False, f"lint.exit is {lint.get('exit')}"
    fmt = side.get("fmt", {})
    if not isinstance(fmt, dict):
        return False, "invalid fmt"
    if fmt.get("ran") and (type(fmt.get("exit")) is not int or fmt["exit"] != 0):
        return False, f"fmt.exit is {fmt.get('exit')}"
    inputs = side.get("inputs") or {}
    if not isinstance(inputs, dict):
        return False, "invalid inputs"
    if inputs.get("unidentified"):
        return False, "inputs.unidentified is non-empty"
    if not inputs.get("digest"):
        return False, "empty inputs.digest"
    if not valid_output(side):
        return False, "incomplete or invalid side output"
    return True, ""


def has_failure(side):
    return bool((side.get("lint") or {}).get("errors")) or any(failed_step(step) for step in side.get("steps") or [])


def semantic_fields(side):
    lint = side.get("lint") or {}
    fmt = side.get("fmt") or {}
    result = {"exit": lint.get("exit"), "presets": lint.get("presets", []), "hasErrors": bool(lint.get("errors"))}
    for field in ("findings", "formatterFindings"):
        result[field] = sorted(canonical(f) for f in lint.get(field) or [])
    return {
        "lint": result,
        "fmt": {"ran": fmt.get("ran"), "exit": fmt.get("exit"), "diffSha256": fmt.get("diffSha256"),
                "changed": sorted(fmt.get("changed") or [], key=canonical)},
        "overrides": side.get("overrides"),
        "hasFailedStep": any(failed_step(step) for step in side.get("steps") or []),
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
        subprocess.run(["git", "lfs", "fetch", f"--include={path.relative_to(root)}", "--exclude="], cwd=root,
                       stdout=sys.stderr, check=True, timeout=120)
        return baseline.read_findings(root, path)


def candidate(root, cell, live, sets, producers, producer=None, native=None):
    try:
        location = baseline.parity_location(cell, live, sets)
    except (baseline.ImportError_, KeyError) as exc:
        raise ValueError(f"live not eligible: {exc}") from exc
    repo = live["repo"]
    path, prov_path = baseline.findings_paths(root.joinpath("baselines", *location), repo)
    try:
        prov = baseline.import_object(prov_path)
    except baseline.ImportError_ as exc:
        raise ValueError("stored not eligible: unreadable provenance") from exc
    if not path.is_file():
        raise ValueError("no stored side")
    if prov.get("repo", repo) != repo:
        raise ValueError("stored not eligible: wrong repository")
    if native is not None and (not native or prov.get("native") != native):
        raise ValueError("native")
    if producer:
        harness = prov.get("harness")
        if type(prov.get("run")) is not int or prov["run"] <= 0 or not harness:
            raise ValueError("stored not eligible: missing or inconsistent provenance")
        mapped = producers.get(harness, {}).get("producer")
        known = prov.get("producer") or mapped
        if not known:
            raise ValueError("producer unknown")
        if known != producer:
            raise ValueError("producer differs")
        if mapped and mapped != producer:
            raise ValueError("stored not eligible: conflicting producers")
    try:
        stored = read_stored(root, path, fetch=bool(producer))
    except FileNotFoundError as exc:
        raise ValueError("no stored side") from exc
    except (OSError, ValueError, EOFError, subprocess.SubprocessError) as exc:
        raise ValueError("lfs") from exc
    if not isinstance(stored, dict) or stored.get("repo") != repo:
        raise ValueError("stored not eligible: wrong repository")
    if stored.get("commit") != live["commit"]:
        raise ValueError("stored not eligible: wrong commit")
    harness = (stored.get("inputs") or {}).get("harness")
    if producer and harness != prov["harness"]:
        raise ValueError("stored not eligible: inconsistent provenance")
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
        stored, _, stored_producer = candidate(root, cell, live, sets, producers, native=live.get("ci", {}).get("native"))
    except ValueError as exc:
        return miss(str(exc))
    live_hash = (live.get("inputs") or {}).get("harness")
    if not run_harness or live_hash != run_harness:
        run_producer = None
    live_producer = run_producer or producers.get(live_hash, {}).get("producer")
    return compare(live, stored, live_producer, stored_producer)


def release_producer(tools, inputs):
    harness = baseline.release_checksum(tools, "vxaccept")
    if not harness or harness != inputs.get("harness"):
        return None
    with (tools / "vxaccept").open("rb") as binary:
        if hashlib.file_digest(binary, "sha256").hexdigest() != harness:
            return None
    metadata = (tools / "META.json").read_bytes()
    if hashlib.sha256(metadata).hexdigest() != baseline.release_checksum(tools, "META.json"):
        return None
    producer = json.loads(metadata).get("vxacceptProducerSha256")
    return producer if re.fullmatch("[0-9a-f]{64}", producer or "") else None


def audit_selected(reuse_key, pct, seed="local"):
    if type(pct) is not int or not 0 <= pct <= 100:
        raise ValueError("audit percentage must be between 0 and 100")
    bucket = hashlib.sha256(f"{reuse_key}:{seed}".encode()).hexdigest()
    return int(bucket, 16) % 100 < pct


def lookup(args):
    if not args.native:
        return miss("native")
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
    current = key(live, producer)
    if not current:
        return miss("live not eligible: missing or unidentified inputs")
    audit = audit_selected(current, args.audit_pct, args.audit_seed)
    try:
        stored, prov, stored_producer = candidate(args.root, args.cell, live, baseline.load_repo_sets(args.root),
                                                  producers, producer, args.native)
    except ValueError as exc:
        return miss(str(exc))
    mismatch = match_inputs(live, stored, producer, stored_producer)
    if mismatch:
        return mismatch
    if "reused" in stored["ci"] or "stored" in stored["ci"]:
        return miss("stored not eligible: reused side")
    source = {"fromRun": prov["run"], "producer": producer, "key": current}
    action = "verify"
    proofs = prov.get("verified")
    if args.mode == "on" and isinstance(proofs, list) and any(
            isinstance(p, dict) and type(p.get("run")) is int and p["run"] > 0
            and p.get("producer") == producer and p.get("native") == args.native for p in proofs):
        action = "audit" if audit else "reuse"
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
        fields.extend(k for k in ("overrides", "hasFailedStep") if canonical(a[k]) != canonical(b[k]))
        return {"verified": "differs", "difference": {"fields": fields, "stored": before, "live": after}}
    ok, why = eligible(live)
    if not ok or key(live, source["producer"]) != source["key"]:
        return {"verificationError": why or "live inputs changed"}
    return {"verified": "equal"}


def verification_proof(ci, run, live, stored, prov):
    lookup = ci.get("lookup", {})
    if ci.get("verified") != "equal" or ci.get("verificationError") or lookup.get("action") not in ("verify", "audit"):
        return None
    source = lookup.get("source", {})
    producer, native = source.get("producer"), ci.get("native")
    if not producer or producer != prov.get("producer", producer) or not native or native != prov.get("native"):
        return None
    if source.get("fromRun") != prov["run"] or prov.get("harness") != (stored.get("inputs") or {}).get("harness"):
        return None
    expected = source.get("key")
    if not expected or key(live, producer) != expected or key(stored, producer) != expected:
        return None
    if not eligible(live)[0] or not eligible(stored)[0]:
        return None
    return {"run": run, "producer": producer, "native": native}


def side_status(cell):
    side = baseline.import_object(cell / "out/golangci.json")
    status = baseline.import_object(cell / "status.json")
    return reconcile(baseline.status_records(cell, side, status), side)


def reconcile(records, side):
    keys = ("native", "reused", "lookup", "verified", "audited", "difference", "verificationError")
    evidence = [{k: record[k] for k in keys if k in record} for record in records]
    ci = next((item for item in evidence if item.get("verified") == "differs"), evidence[0] if evidence else {})
    lookup = ci.get("lookup", {})
    difference = ci.get("difference", {})
    if (not isinstance(lookup, dict) or not isinstance(lookup.get("source", {}), dict)
            or not isinstance(difference, dict) or not strings(difference.get("fields", []))
            or not isinstance(ci.get("native", ""), str)
            or not isinstance(ci.get("verificationError", ""), str)
            or ("verificationError" in ci and not ci["verificationError"])):
        return {"verificationError": "invalid golangci status"}
    if any(canonical(item) != canonical(ci) for item in evidence):
        return dict(ci, verificationError="conflicting golangci status records")
    action = lookup.get("action")
    if "reused" in ci:
        source = ci["reused"]
        if len(ci) != 1 or not isinstance(source, dict) or type(source.get("fromRun")) is not int or not side:
            return {"verificationError": "invalid golangci reuse record"}
    if lookup.get("status") == "hit" and action not in ("audit", "verify"):
        ci["verificationError"] = "incomplete golangci lookup"
    if (action in ("audit", "verify") or ci.get("audited") or "verified" in ci) and not ci.get("verificationError"):
        if not side or ci.get("verified") not in ("equal", "differs"):
            ci["verificationError"] = "incomplete golangci verification"
        elif bool(ci.get("audited")) != (action == "audit"):
            ci["verificationError"] = "conflicting golangci audit status"
    return ci


def shadow(records, out, root, tools):
    plan = json.loads((records / "vxaccept-plan/matrix.json").read_text())
    planned = {entry["repo"]: entry["slug"] for entry in plan["include"]}
    sets = baseline.load_repo_sets(root)
    producers = baseline.read_optional(root / "baselines/producers.json")
    run_producer = baseline.read_optional(tools / "META.json").get("vxacceptProducerSha256")
    run_harness = baseline.release_checksum(tools, "vxaccept")
    excluded = quarantine(root / "results")
    rows = []
    for repo, slug in planned.items():
        cell = records / f"vxaccept-{slug}" / slug
        try:
            ci = side_status(cell)
            if not cell.is_dir():
                result = miss("missing artifact")
            elif not (cell / "out/golangci.json").is_file():
                result = miss("missing golangci side")
            elif ci.get("reused") and not ci.get("verificationError"):
                result = {"status": "reused", "reused": ci["reused"]}
            elif repo in excluded:
                result = miss("quarantined")
            else:
                result = check_cell(root, cell, repo, producers, run_producer, run_harness, sets)
            for field in ("lookup", "verified", "audited", "difference", "verificationError"):
                if field in ci:
                    result[field] = ci[field]
        except Exception as exc:
            result = dict(miss("invalid status or comparison"), verificationError=str(exc) or "comparison failed")
        rows.append({"repo": repo, **result})

    possible = sum(r["status"] == "would-reuse" for r in rows)
    reused = [r for r in rows if r["status"] == "reused"]
    verified = sum(r.get("verified") == "equal" and not r.get("audited") and not r.get("verificationError") for r in rows)
    errors = sum(bool(r.get("verificationError")) for r in rows)
    audited = sum(bool(r.get("audited")) for r in rows)
    different = {r["repo"] for r in rows if r.get("semanticEqual") is False or r.get("verified") == "differs"}
    totals = {"repositories": len(rows), "accounted": len(rows), "planned": len(planned),
              "wouldReuse": possible, "miss": sum(r["status"] == "miss" for r in rows), "different": len(different),
              "reused": len(reused), "verified": verified, "audited": audited, "verificationErrors": errors}
    ready = len(rows) == len(planned) and verified >= 50 and not different and errors == 0
    baseline.write_json(out / "reuse-shadow.json", {"repos": rows, "totals": totals, "ready": ready})
    headline = (f"Accounted for {len(rows)} of {len(planned)} planned repositories. "
                f"Would reuse {possible} of {len(planned)} golangci-lint sides in shadow checks. "
                f"{len(different)} would give a different result. "
                f"Reused {len(reused)}, verified {verified}, audited {audited}, verification errors {errors}.")
    print(headline)
    section = f"\n## golangci-lint reuse\n\n{headline}\n"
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
        if error:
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
    find.add_argument("--native", default="")
    find.add_argument("--audit-seed", default="local")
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
            live["lint"].setdefault("presets", [])
            print(canonical(verify(live, json.loads(args.stored.read_text()), args.source)))
        else:
            return shadow(args.records, args.out, args.root, args.tools or args.out)
    except Exception as exc:
        if args.command == "lookup":
            print(canonical(miss(f"lookup failed: {exc}")))
        elif args.command == "verify":
            print(canonical({"verificationError": str(exc)}))
        elif os.environ.get("PARITY_REUSE") in ("verify", "on"):
            print(f"::error::parity reuse report unavailable: {exc}", file=sys.stderr)
            return 1
        else:
            print(f"::warning::parity reuse shadow report unavailable: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

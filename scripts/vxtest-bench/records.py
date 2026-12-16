import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vxaccept"))
from baseline_lookup import this_machine
from native import fingerprint

HARNESS_FILES = ("cell.sh", "cgrun.sh", "plan.sh", "records.py")


def set_hash(values):
    data = json.dumps(sorted(values), separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def harness_hash(directory=Path(__file__).resolve().parent):
    return set_hash((name, hashlib.sha256((directory / name).read_bytes()).hexdigest())
                    for name in HARNESS_FILES)


def test_hashes(path):
    packages, outcomes = set(), set()
    try:
        with gzip.open(path, "rt", errors="replace") as stream:
            for line in stream:
                if not line.lstrip().startswith("{"):
                    continue
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                package = event.get("Package")
                test = event.get("Test", "")
                if not isinstance(package, str) or not package or not isinstance(test, str):
                    continue
                packages.add(package)
                action = event.get("Action")
                if action in ("pass", "fail") or (not test and action == "skip"):
                    outcomes.add((package, re.sub(r"\d{6,}", "N", test), action))
    except (OSError, EOFError, zlib.error):
        return None, None
    return set_hash(packages), set_hash(outcomes)


def records(out, go_version):
    meta = json.loads((out / "meta.json").read_text())
    common = {
        "schema": "vxtest-bench/record/1",
        "repo": meta["repo"],
        "commit": meta["pin"],
        "rep": meta["rep"],
        "goVersion": go_version,
        "harness": harness_hash(),
        "acceptanceCommit": os.getenv("GITHUB_SHA") or None,
        "machine": this_machine(),
        "native": fingerprint(),
        "imageOS": os.getenv("ImageOS", ""),
        "imageVersion": os.getenv("ImageVersion", ""),
        "runAttempt": os.getenv("GITHUB_RUN_ATTEMPT", ""),
    }
    sides = {tool: dict(common, tool=tool, phases={}) for tool in ("go", "vx")}
    sides["vx"]["vxcCommit"] = os.getenv("VXC_SHA", "")
    for line in (out / "cells.jsonl").read_text().splitlines():
        cell = json.loads(line)
        scenario, tool = cell["scenario"], cell["tool"]
        tag = cell.get("tag", "t")
        name = "pr-warm-prep" if tag == "p" else scenario
        phase = {"status": cell["status"]}
        sides[tool]["phases"][name] = phase
        if cell["status"] == "skipped":
            phase["reason"] = cell["reason"]
            continue
        commit = {"full-cold": meta["pin"], "pr-warm-prep": meta["parent"]}.get(name, meta["child"])
        packages, outcomes = test_hashes(out / "raw" / f"{scenario}-{tool}.{tag}.out.gz")
        phase.update(commit=commit, wallS=cell["wall"], cpuS=cell["cpu"], rc=cell["rc"],
                     timeout=cell["timeout"], oom=cell["oom"], cg_peak_kb=cell["cg_peak_kb"],
                     rss_kb=cell["rss_kb"], memsrc=cell["memsrc"],
                     packageSetSha256=packages, testSetSha256=outcomes)
        phase["goTest" if tool == "go" else "vxTest"] = cell["argv"]
        if tool == "vx" and tag == "t" and scenario in ("pr-cold", "pr-warm"):
            phase["since"] = meta["parent"]
    return sides.values()


def main(out, go_version):
    rows = records(Path(out), go_version)
    (Path(out) / "timings.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))


if __name__ == "__main__":
    main(*sys.argv[1:])

import gzip
import hashlib
import json
import os
from pathlib import Path
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vxaccept"))
from baseline_lookup import this_machine
from native import fingerprint


def set_hash(values):
    data = json.dumps(sorted(values), separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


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
                if not package:
                    continue
                packages.add(package)
                test, action = event.get("Test"), event.get("Action")
                if test and action in ("pass", "fail"):
                    outcomes.add((package, test, action))
    except (OSError, EOFError, zlib.error):
        return None, None
    return set_hash(packages), set_hash(outcomes)


def records(out, go_version, go_full, go_test):
    meta = json.loads((out / "meta.json").read_text())
    common = {
        "schema": "vxtest-bench/record/1",
        "repo": meta["repo"],
        "commit": meta["pin"],
        "rep": meta["rep"],
        "goVersion": go_version,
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
        phase.update(commit=commit, goTest=go_full if scenario == "full-cold" else go_test,
                     wallS=cell["wall"], cpuS=cell["cpu"], rc=cell["rc"], timeout=cell["timeout"],
                     oom=cell["oom"], packageSetSha256=packages, testSetSha256=outcomes)
        if tool == "vx" and tag == "t" and scenario in ("pr-cold", "pr-warm"):
            phase["since"] = meta["parent"]
    return sides.values()


def main(out, go_version, go_full, go_test):
    rows = records(Path(out), go_version, json.loads(go_full), json.loads(go_test))
    (Path(out) / "timings.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))


if __name__ == "__main__":
    main(*sys.argv[1:])

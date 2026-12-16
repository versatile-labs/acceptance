"""Qualify readthrough parity for the bench plan and aggregate."""

import argparse
import json
import sys
from pathlib import Path

MIN_AA_REPOS = 2


def readthrough_entries(summary):
    entries = {}
    for entry in summary.get("repos") or []:
        if entry.get("path") != "vxc-readthrough":
            continue
        repo = entry["repo"]
        if repo not in entries:
            entries[repo] = entry
        elif json.dumps(entries[repo], sort_keys=True) != json.dumps(entry, sort_keys=True):
            entries[repo] = {"repo": repo, "conflicting": True}
    return entries


def parity_typecheck_reason(entry):
    """Legacy parity summaries still require offline package preflight and the raw per-phase typecheck veto."""
    for side in ("golangci", "vxc"):
        totals = entry.get(side) or {}
        if "typecheckFindings" not in totals:
            continue
        n = totals["typecheckFindings"]
        if type(n) is not int or n < 0:
            return f"invalid acceptance typecheck count on {side}"
        if n:
            return f"acceptance reported typecheck diagnostics on {side} ({n})"
    return ""


def parity_rule_selection_reason(entry):
    if "ruleSelectionVeto" not in entry:
        return ""
    reason = entry["ruleSelectionVeto"]
    if not isinstance(reason, str) or not reason.strip():
        return "invalid rule selection veto in the acceptance evidence"
    return f"rule selection mismatch: {reason.strip()}"


def parity_reason(entry, repo):
    """Return the first refusal reason, or an empty string for a qualifying repository."""
    if entry is None:
        return "repository missing from parity summary"
    if entry.get("conflicting"):
        return "conflicting vxc-readthrough entries in parity summary"
    if entry.get("failed"):
        return f"parity run failed: {', '.join(entry['failed'])}"
    if reason := parity_typecheck_reason(entry):
        return reason
    if entry.get("verdict") != "identical":
        return f"parity verdict is {entry.get('verdict')}"
    if reason := parity_rule_selection_reason(entry):
        return reason
    configured = repo.get("config") not in (None, False, "none")
    version = str(repo.get("configVersion", "none"))
    if (configured and version == "1") or str(entry.get("configVersion")) == "1":
        return "v1 configuration requires a separate same-work migration gate"
    if configured and version != "2":
        return f"project configuration requires configVersion 2 (found {version})"
    if not entry.get("commit"):
        return "missing commit in parity summary"
    if entry["commit"] != repo.get("commit"):
        return "record does not match the acceptance commit"
    return ""


def qualify(repos, sentinels, parity_dir, prefilter, tag):
    names = [] if sentinels is None else [name.strip() for name in sentinels.split(",")]
    if sentinels is not None and len(set(names)) < MIN_AA_REPOS:
        raise ValueError(f"choose at least {MIN_AA_REPOS} distinct A/A sentinels")
    if len(names) != len(set(names)) or any(not name for name in names):
        raise ValueError("sentinels must be distinct, nonempty owner/name values")
    selected = {r["repo"] for r in repos}
    problems = [f"{name} is outside the selected repository set" for name in names if name not in selected]
    source = None
    kind = None
    entries = {}
    if parity_dir:
        metadata = parity_dir / "source.json"
        origin = json.loads(metadata.read_text()) if metadata.exists() else {}
        kind = origin.get("kind", "unknown")
        if prefilter and (kind != "workflow-run" or not tag or origin.get("tag") != tag):
            raise ValueError(f"no verified workflow run available. Please run parity for {tag or 'the requested tag'} "
                             "or dispatch with prefilter_parity=false")
        source = (parity_dir / "source.txt").read_text().strip()
        entries = readthrough_entries(json.loads((parity_dir / "summary.json").read_text()))
        if not source or not entries:
            raise ValueError("missing parity source or no vxc-readthrough entries in parity summary")
    kept, excluded = [], []
    for row in repos:
        name = row["repo"]
        reason = parity_reason(entries.get(name), row) if parity_dir else ""
        if reason and name in names:
            problems.append(f"{name}: {reason}")
        if reason and prefilter:
            excluded.append({"repo": name, "reason": reason})
        else:
            kept.append(row)
    if problems:
        raise ValueError("choose other A/A sentinels: " + "; ".join(problems))
    return {"repos": kept, "excluded": excluded, "sentinels": names,
            "paritySource": source, "paritySourceKind": kind, "prefilterParity": bool(parity_dir and prefilter)}


def main():
    parser = argparse.ArgumentParser(prog="bench-plan")
    parser.add_argument("--sentinels")
    parser.add_argument("--parity-dir", type=Path)
    parser.add_argument("--tag")
    parser.add_argument("--prefilter", choices=("true", "false"), default="true")
    args = parser.parse_args()
    try:
        plan = qualify(json.load(sys.stdin)["repos"], args.sentinels, args.parity_dir, args.prefilter == "true", args.tag)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(plan))


if __name__ == "__main__":
    main()

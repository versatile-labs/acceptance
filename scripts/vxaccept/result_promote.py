#!/usr/bin/env python3
"""Name a result measured at a vxc commit after the release tagged later, when everything between them is docs, release notes or a bump of vxc's own module versions."""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VXC = "versatile-sh/vxc"
ALLOWED = ("*.md", "docs/**.md", "docs/**.mdx", "changes/**.md")
GO_FILES = ("go.mod", "go.sum", "go.work")
OWN_MODULE = re.compile(
    r"^[+-]\s*(?:require\s+|replace\s+)?github\.com/versatile-sh/vxc(?:/[\w.-]+)*"
    r"\s+v\d[\w.+-]*(?:/go\.mod)?"
    r"(?:\s+h1:[A-Za-z0-9+/=]+|\s+=>\s+\.{1,2}/[\w./-]*)?"
    r"(?:\s*//\s*indirect)?\s*$")


def path_glob(pattern):
    """A glob where * and ? stay inside one path segment and ** crosses segments."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + r"\Z")


def own_version_bump(f):
    """True for a go.mod, go.sum or go.work change whose every changed line names one of vxc's own modules."""
    if Path(f["filename"]).name not in GO_FILES or f.get("previous_filename") or not f.get("patch"):
        return False
    changed = [l for l in f["patch"].splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---"))]
    return bool(changed) and all(OWN_MODULE.match(l) for l in changed)


def compare(base, head):
    out = subprocess.run(["gh", "api", f"repos/{VXC}/compare/{base}...{head}", "--paginate",
                          "--jq", "{status, ahead_by, behind_by, merge_base: .merge_base_commit.sha, "
                                  "head: (.commits[-1].sha // null), files: [.files[] | {filename, status, previous_filename, patch}]}"],
                         capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"result_promote: cannot compare {base} with {head} in {VXC}: {out.stderr.strip()}")
    pages = [json.loads(line) for line in out.stdout.splitlines() if line.strip()]
    first = pages[0]
    first["files"] = [f for p in pages for f in p["files"]]
    return first


def tag_commit(tag):
    out = subprocess.run(["gh", "api", f"repos/{VXC}/git/ref/tags/{tag}", "--jq", ".object.sha"],
                         capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"result_promote: {tag} is not a tag of {VXC}")
    out = subprocess.run(["gh", "api", f"repos/{VXC}/commits/{tag}", "--jq", ".sha"], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"result_promote: tag {tag} not found in {VXC}")
    return out.stdout.strip()


def blocked(files, allowed):
    bad = []
    for f in files:
        if own_version_bump(f):
            continue
        names = [f["filename"]] + ([f["previous_filename"]] if f.get("previous_filename") else [])
        if not all(any(path_glob(a).match(n) for a in allowed) for n in names):
            bad.append(f["filename"])
    return bad


def check(measured, tag, allowed, cmp=None, tag_sha=None):
    """Returns the release record when tag is measured itself or a descendant that only changed allowed paths."""
    cmp = cmp or compare(measured, tag)
    tag_sha = tag_sha or tag_commit(tag)
    if cmp["behind_by"] != 0 or cmp["merge_base"] != measured:
        raise SystemExit(f"result_promote: {tag} does not descend from {measured[:12]} (status {cmp['status']})")
    if len(cmp["files"]) >= 300:
        raise SystemExit(f"result_promote: {tag} changes {len(cmp['files'])} files after {measured[:12]}; "
                         "GitHub lists at most 300, so the change cannot be checked whole")
    bad = blocked(cmp["files"], allowed)
    if bad:
        raise SystemExit(f"result_promote: {tag} changes code after {measured[:12]}: " + ", ".join(bad[:10]))
    return {"tag": tag, "tagCommit": tag_sha, "measuredCommit": measured, "commitsAfter": cmp["ahead_by"],
            "changedFiles": sorted(f["filename"] for f in cmp["files"]), "allowed": list(allowed)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("result", type=Path, help="results/vxc-<short commit>/<go>/<repo set>")
    ap.add_argument("tag", help="the vxc release tag, e.g. v0.5.0")
    ap.add_argument("--allow", action="append", default=[], help="another path glob that may change (repeatable; * stays in one folder, ** crosses folders)")
    ap.add_argument("--root", type=Path, default=ROOT)
    args = ap.parse_args(argv)
    meta_path = args.result / "RESULT.json"
    meta = json.loads(meta_path.read_text())
    release = check(meta["vxcCommit"], args.tag, ALLOWED + tuple(args.allow))
    rel = args.result.resolve().relative_to((args.root / "results").resolve())
    dest = args.root / "results" / f"vxc-{args.tag}" / Path(*rel.parts[1:])
    if dest.exists():
        raise SystemExit(f"result_promote: {dest} exists")
    meta["release"] = release
    meta_path.write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(args.result), str(dest))
    old_top = args.root / "results" / rel.parts[0]
    if old_top.exists() and not any(old_top.rglob("*")):
        shutil.rmtree(old_top)
    print(f"result_promote: {rel} is now {dest.relative_to(args.root)} ({release['commitsAfter']} commits after the measured one, "
          f"{len(release['changedFiles'])} files, all docs, release notes or vxc module version bumps)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

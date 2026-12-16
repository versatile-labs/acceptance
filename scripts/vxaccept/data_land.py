"""Verify and land one Actions data branch at a time in a disposable worktree."""
import argparse
from contextlib import chdir, contextmanager
from dataclasses import dataclass
import json
import operator
import os
from pathlib import Path
import re
import runpy
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory

GH_REPO = "versatile-labs/acceptance"
IMPORTER = "scripts/vxaccept/baseline_import.py"
MISSING_ARTIFACTS = 3
BOT = "41898282+github-actions[bot]@users.noreply.github.com"
WORKFLOWS = {"bench": "vxaccept-bench.yml", "parity": "vxaccept.yml", "vxtest": "vxtest-bench.yml"}
HISTORY = "results/HISTORY.md"


@dataclass(frozen=True)
class Unit:
    branch: str
    head: str
    kind: str
    run: str
    attempt: int

    @property
    def name(self):
        return f"{self.kind}-{self.run}-{self.attempt}"

    @property
    def target(self):
        return f"data-land/{self.name}"

    @property
    def endpoint(self):
        return f"repos/{GH_REPO}/actions/runs/{self.run}"

    @property
    def url(self):
        return f"https://github.com/{GH_REPO}/actions/runs/{self.run}"


def output(*args):
    return subprocess.check_output(args, text=True).rstrip("\n")


LFS_FILTER = ("-c", "filter.lfs.clean=git-lfs clean -- %f", "-c", "filter.lfs.smudge=git-lfs smudge -- %f",
              "-c", "filter.lfs.process=git-lfs filter-process", "-c", "filter.lfs.required=true")


def git(*args):
    return output("git", *args)


def check_origin():
    override = os.getenv("DATA_LAND_ORIGIN")
    allowed_urls = {f"https://github.com/{GH_REPO}", f"git@github.com:{GH_REPO}", f"ssh://git@github.com/{GH_REPO}"}
    fetch = git("remote", "get-url", "origin")
    pushes = git("remote", "get-url", "--push", "--all", "origin").splitlines()
    for url in [fetch, *pushes]:
        valid = url == override if override else url.removesuffix("/").removesuffix(".git") in allowed_urls
        if not valid:
            raise ValueError(f"expected origin to point to {GH_REPO}")


def ancestor(head, base):
    result = subprocess.run(["git", "merge-base", "--is-ancestor", head, base])
    if result.returncode != 1:
        result.check_returncode()
    return result.returncode == 0


def fetch_main():
    git("fetch", "-q", "--no-tags", "origin", "refs/heads/main:refs/remotes/origin/main")
    return git("rev-parse", "refs/remotes/origin/main")


def allowed(unit, path):
    if unit.kind == "vxtest" or path.startswith("baselines/go-test/"):
        return unit.kind == "vxtest" and re.fullmatch(
            rf"baselines/go-test/go[0-9]+\.[0-9]+(?:\.[0-9]+)?/vxtest-bench/timings/{unit.run}\.jsonl", path)
    return (path == HISTORY
            or re.fullmatch(r"repo-sets/[^/]+\.jsonl", path)
            or re.fullmatch(rf"results/(?:[^/]+/)*(?:RESULT\.json|runs/{unit.run}/.+)", path)
            or re.fullmatch(rf"baselines/(?:[^/]+/)*(?:producers\.json|timings/{unit.run}\.jsonl)", path)
            or (unit.kind == "parity" and re.fullmatch(r"baselines/(?:[^/]+/)*findings/[^/]+", path)))


def changes(unit, base, head):
    entries = git("diff", "--raw", "-z", "--no-renames", base, head, "--").split("\0")
    paths = []
    for header, path in zip(entries[0:-1:2], entries[1::2], strict=True):
        old, new, _, _, status = header[1:].split()
        if status == "D":
            raise ValueError(f"deletion of {path}")
        if status not in ("A", "M") or new != "100644" or old not in ("000000", new):
            raise ValueError(f"unexpected mode {old} to {new} for {path}")
        if not allowed(unit, path):
            raise ValueError(f"unexpected path {path}")
        paths.append(path)
    if not paths:
        raise ValueError("no changes to land")
    return paths


def run_attempts(unit):
    run = json.loads(output("gh", "api", unit.endpoint))
    workflow = WORKFLOWS[unit.kind]
    if str(run["id"]) != unit.run or run["path"] != f".github/workflows/{workflow}":
        raise ValueError(f"expected workflow {workflow}")
    if run["status"] != "completed":
        raise ValueError("run has not completed")
    if not 1 <= unit.attempt <= run["run_attempt"]:
        raise ValueError(f"invalid attempt {unit.attempt}")
    return run["run_attempt"]


def verify(unit, base):
    attempt = json.loads(output("gh", "api", f"{unit.endpoint}/attempts/{unit.attempt}"))
    if attempt["run_attempt"] != unit.attempt or str(attempt["id"]) != unit.run:
        raise ValueError("unexpected run or attempt")
    parent, author, committer, message = git("show", "-s", "--format=%P%x00%ae%x00%ce%x00%B", unit.head).split("\0", 3)
    head_sha = attempt["head_sha"]
    if head_sha != parent:
        resolved = subprocess.run(
            ["git", "rev-parse", "--verify", "--quiet", "--end-of-options", f"{head_sha}^{{commit}}"],
            capture_output=True, text=True)
        head_sha = resolved.stdout.strip() if resolved.returncode == 0 else ""
    if (not parent or " " in parent or not head_sha or not ancestor(parent, base)
            or (head_sha != parent and not ancestor(head_sha, parent))):
        raise ValueError("expected one parent on origin/main at or descended from the attempt head_sha")
    if author != BOT or committer != BOT:
        raise ValueError(f"unexpected author or committer email ({author}, {committer})")
    if unit.url not in message.split():
        raise ValueError(f"missing run URL {unit.url}")
    return changes(unit, parent, unit.head)


def fields(row):
    return frozenset((key, json.dumps(value, sort_keys=True, allow_nan=False)) for key, value in row.items())


def covers_rows(expected, actual):
    if len(expected) != len(actual):
        return False
    assigned = {}

    def match(index, seen):
        for i, row in enumerate(actual):
            if i in seen or not expected[index] <= row:
                continue
            seen.add(i)
            if i not in assigned or match(assigned[i], seen):
                assigned[i] = index
                return True
        return False

    return all(match(index, set()) for index in range(len(expected)))


def measurement(rev, path, decode_findings):
    data = subprocess.check_output(["git", "cat-file", "blob", f"{rev}:{path}"])
    if path.endswith(".jsonl"):
        return [fields(json.loads(line)) for line in data.splitlines() if line.strip()]
    if path.endswith(".json.gz"):
        return fields(decode_findings(Path.cwd(), path, data))
    return fields(json.loads(data))


def check_coverage(unit, paths, tree):
    decode_findings = None
    findings = [path for path in paths if "/findings/" in path and path.endswith(".json.gz")]
    if findings:
        subprocess.run(["git", "lfs", "fetch", "--include=" + ",".join(findings), "--exclude=", "origin", unit.head],
                       check=False)
    for path in paths:
        if "/timings/" in path or path.endswith(("/bench-records.jsonl", "/parity.jsonl", "/parity-comparisons.jsonl")):
            compare = covers_rows
        elif "/findings/" in path and path.endswith(".json.gz"):
            if decode_findings is None:
                decode_findings = runpy.run_path(IMPORTER)["decode_findings"]
            compare = operator.eq
        elif "/findings/" in path and path.endswith(".provenance.json"):
            compare = operator.le
        else:
            continue
        try:
            expected = measurement(unit.head, path, decode_findings)
            actual = measurement(tree, path, decode_findings)
        except (OSError, EOFError, ValueError, AttributeError, subprocess.CalledProcessError) as exc:
            raise ValueError(f"cannot verify coverage for {path}: {exc}") from exc
        if not compare(expected, actual):
            raise ValueError(f"coverage mismatch for {path}")


@contextmanager
def worktree(unit, base):
    with TemporaryDirectory(prefix=unit.name + "-") as scratch:
        tree = Path(scratch) / "tree"
        try:
            git("worktree", "add", "-q", "--detach", tree, base)
            with chdir(tree):
                yield Path(scratch) / "cache"
        finally:
            if (tree / ".git").is_file():
                try:
                    git("-C", tree, "clean", "-fdq")
                finally:
                    git("worktree", "remove", "--force", tree)


def prepare(unit, base, attempts, cache):
    merged = subprocess.run(["git", "-c", "rerere.enabled=false", "merge", "--no-ff", "--no-commit", unit.head])
    if not merged.returncode:
        return False
    conflicts = git("diff", "--name-only", "--diff-filter=U", "-z")
    if not conflicts or merged.returncode != 1:
        raise ValueError("merge failed without a resolvable conflict")
    importer = [sys.executable, "-E", "-s", IMPORTER, "--root", Path.cwd()]
    if conflicts == HISTORY + "\0":
        print(f"data-land: regenerating {HISTORY}")
        subprocess.run([*importer, "--history-only"], check=True)
        git("add", HISTORY)
        return False
    git("reset", "-q", "--hard", base)
    git("clean", "-fdq")
    if attempts != 1:
        raise ValueError("cannot re-import a run with multiple attempts")
    result = subprocess.run([*importer, "--cache", cache, f"--{unit.kind}-run", unit.run])
    if result.returncode == MISSING_ARTIFACTS:
        raise ValueError("artifacts missing or expired")
    if result.returncode:
        raise ValueError(f"import refused or failed (exit {result.returncode})")
    if run_attempts(unit) != 1:
        raise ValueError("multiple attempts detected during re-import")
    git(*LFS_FILTER, "add", "-A", "baselines", "results", "repo-sets")
    return True


def publish(unit, tree, files, pr, reimported, dry_run):
    ref = f"refs/heads/{unit.target}"
    existing = git("ls-remote", "--heads", "origin", ref)
    if existing:
        git("fetch", "-q", "--no-tags", "origin", ref)
        sha = git("rev-parse", "FETCH_HEAD")
        if git("rev-parse", f"{sha}^{{tree}}") != tree:
            raise ValueError(f"{unit.target} has a different tree")
    elif pr:
        raise ValueError(f"missing remote target for {pr}")
    title = f"data: land {unit.kind} run {unit.run} attempt {unit.attempt}"
    how = "re-imported and checked against the source branch" if reimported else f"merged from {unit.branch}"
    body = (f"Run: {unit.url} ({how})\n\nFiles:\n" + "".join(f"- {file}\n" for file in files)
            + "\nChecks: test_baseline (import and lookup), test_parity_reuse.")
    if dry_run:
        print(f"data-land: dry-run: would run checks and land {unit.target} via {pr or title}\n{body}")
        return

    subprocess.run([sys.executable, "-E", "-s", "-m", "unittest", "test_baseline", "test_parity_reuse"],
                   cwd="scripts/vxaccept", check=True)
    if not existing:
        git("commit", "-q", "-m", title)
        sha = git("rev-parse", "HEAD")
        if git("rev-parse", "HEAD^{tree}") != tree:
            raise ValueError("commit tree changed after validation")
        git("push", "origin", f"{sha}:{ref}")
    if not pr:
        pr = output("gh", "pr", "create", "-R", GH_REPO, "--base", "main", "--head", unit.target,
                    "--title", title, "--body", body)
    subprocess.run(["gh", "pr", "merge", pr, "-R", GH_REPO, "--merge", "--delete-branch",
                    "--match-head-commit", sha], check=True)
    main = fetch_main()
    if not ancestor(sha, main):
        raise ValueError("merge not confirmed on origin/main, keeping source branch")
    if not reimported and ancestor(unit.head, main):
        source = f"refs/heads/{unit.branch}"
        git("push", "--delete", f"--force-with-lease={source}:{unit.head}", "origin", source)
    print(f"data-land: landed {unit.branch} via {pr}")


def pull_requests(target):
    pulls = json.loads(output("gh", "pr", "list", "-R", GH_REPO, "--base", "main", "--head", target,
                              "--state", "all", "--json", "url,state,isCrossRepository"))
    return {p["state"]: p["url"] for p in pulls if not p["isCrossRepository"]}


def land(unit, dry_run):
    attempts = run_attempts(unit)
    for attempt in range(attempts, unit.attempt, -1):
        target = f"data-land/{unit.kind}-{unit.run}-{attempt}"
        if "MERGED" in pull_requests(target):
            print(f"data-land: skipping {unit.branch} (superseded by merged {target})")
            return
    base = fetch_main()
    paths = verify(unit, base)
    prs = pull_requests(unit.target)
    if "MERGED" in prs or ancestor(unit.head, base):
        print(f"data-land: skipping {unit.branch} (already landed via {prs.get('MERGED', 'origin/main')})")
        return
    print(f"data-land: landing {unit.branch} as {unit.target} on origin/main ({base})")
    with worktree(unit, base) as cache:
        reimported = prepare(unit, base, attempts, cache)
        tree = git("write-tree")
        if reimported:
            check_coverage(unit, paths, tree)
        files = changes(unit, base, tree)
        publish(unit, tree, files, prs.get("OPEN"), reimported, dry_run)


def main():
    parser = argparse.ArgumentParser(prog="data-land.sh")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("runs", nargs="*")
    args = parser.parse_args()
    requested = set(args.runs)
    if any(not re.fullmatch("[0-9]+", run) for run in requested):
        parser.error("expected numeric run IDs")
    try:
        check_origin()
    except (ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    missing = requested.copy()
    git("fetch", "-q", "--no-tags", "--prune", "origin", "+refs/heads/data/*:refs/remotes/origin/data/*")
    branches = git("for-each-ref", "--sort=version:refname", "--format=%(objectname) %(refname:strip=3)",
                   "refs/remotes/origin/data/")
    failed = False
    groups = {}
    for entry in branches.splitlines():
        head, branch = entry.split(" ", 1)
        match = re.fullmatch(r"data/([a-z]+)-([0-9]+)(?:-([0-9]+))?", branch)
        if not match or match[1] not in WORKFLOWS:
            if not requested:
                print(f"data-land: refusing {branch}: unexpected branch name", file=sys.stderr)
                failed = True
            continue
        kind, run, attempt = match.groups()
        if requested and run not in requested:
            continue
        missing.discard(run)
        groups.setdefault((kind, run), []).append(Unit(branch, head, kind, run, int(attempt or 1)))
    for units in groups.values():
        latest = max(units, key=operator.attrgetter("attempt"))
        for unit in units:
            if unit != latest:
                print(f"data-land: skipping {unit.branch} (superseded by {latest.branch})")
        try:
            land(latest, args.dry_run)
        except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
            print(f"data-land: refusing {latest.branch}: {exc}", file=sys.stderr)
            failed = True
    for run in sorted(missing):
        print(f"data-land: no data branch for run {run}", file=sys.stderr)
    return int(failed or bool(missing))


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    sys.exit(main())

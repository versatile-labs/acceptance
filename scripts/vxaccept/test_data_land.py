import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from test_baseline import record


HERE = Path(__file__).resolve().parent
BOT = "41898282+github-actions[bot]@users.noreply.github.com"
URL = "https://github.com/versatile-labs/acceptance/actions/runs"
BASE = "baselines/golangci-lint-v2.16.0/go1.27.5/top-test"
RESULT = "results/vxc-12345678/go1.27.5/top-test/RESULT.json"
META = {"vxcCommit": "1234567890", "go": "go1.27.5", "repoSet": "top-test"}
TIMING = f"{BASE}/timings/77.jsonl"
VXTEST_TIMING = "baselines/go-test/go1.27.5/vxtest-bench/timings/77.jsonl"
FINDINGS = f"{BASE}/findings/spf13__cobra"


class DataLand(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = self.root = Path(tmp.name)
        self.checkout = root / "checkout"
        self.checkout.mkdir()
        self.remote = root / "origin.git"
        self.log = root / "calls"
        self.log.touch()
        self.env = dict(os.environ, PATH=f"{root}:{os.environ['PATH']}", REMOTE=str(self.remote),
                        LOG=str(self.log), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        GIT_ALLOW_PROTOCOL="file", TMPDIR=tmp.name, DATA_LAND_ORIGIN=str(self.remote))
        gh = root / "gh"
        gh.write_text(r"""#!/bin/bash
set -eu
echo "$*" >> "$LOG"
case "$1 $2" in
  "api repos/versatile-labs/acceptance/actions/runs/"*)
    id=${2##*/runs/}
    cat "$TMPDIR/${id//\//-}" ;;
  "run download")
    if [ -n "${DOWNLOAD_ERROR:-}" ]; then echo "$DOWNLOAD_ERROR" >&2; exit 1; fi
    cp -r "$TMPDIR/artifacts/." "${!#}/"
    if [ -n "${RERUN:-}" ]; then sed -i 's/"run_attempt": 1/"run_attempt": 2/' "$TMPDIR/$3"; fi ;;
  "pr list")
    while [ "$1" != --head ]; do shift; done
    if [ -f "$TMPDIR/$2" ]; then cat "$TMPDIR/$2"; else echo '[]'; fi ;;
  "pr create")
    [ "${FAIL_CREATE:-}" != 1 ] || exit 1
    while [ "$1" != --head ]; do shift; done
    mkdir -p "$TMPDIR/data-land"
    echo '[{"url":"'"$2"'","state":"OPEN","isCrossRepository":false}]' > "$TMPDIR/$2"
    echo "$2" ;;
  "pr merge")
    [ "${FAIL_MERGE:-}" != 1 ] || exit 1
    [ "${NO_MERGE:-}" != 1 ] || exit 0
    git --git-dir="$REMOTE" merge-base --is-ancestor main "$3"
    test "$(git --git-dir="$REMOTE" rev-parse "$3")" = "${!#}"
    git --git-dir="$REMOTE" update-ref refs/heads/main "${!#}"
    git --git-dir="$REMOTE" branch -D "$3"
    sed -i s/OPEN/MERGED/ "$TMPDIR/$3" ;;
  *) exit 1 ;;
esac
""")
        gh.chmod(0o755)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.com")
        self.git("init", "-q", "--bare", "-b", "main", self.remote)
        self.git("remote", "add", "origin", self.remote)
        scripts = self.scripts = self.checkout / "scripts/vxaccept"
        scripts.mkdir(parents=True)
        for name in ("data-land.sh", "data_land.py", "baseline_import.py", "parity_reuse.py"):
            shutil.copy(HERE / name, scripts)
        for name in ("test_baseline", "test_parity_reuse"):
            (scripts / f"{name}.py").write_text("""import os
from pathlib import Path
import unittest

class Check(unittest.TestCase):
    def test_merged(self):
        with open(os.environ["LOG"], "a") as log:
            print(__name__, file=log)
        self.assertNotIn("FAIL_CHECKS", os.environ)
        self.assertTrue(Path("../../.git").is_file())
""")
        self.base = self.commit({"results/HISTORY.md": "base", "baselines/shared": "base",
                                 f"{BASE}/BASELINE.json": "{}", "baselines/producers.json": "{}",
                                 "repo-sets/top-test.jsonl": json.dumps({"repo": "spf13/cobra", "commit": "abc"})})
        self.git("push", "origin", "main")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.checkout, env=self.env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, files, author=BOT, committer=BOT, message="fixture"):
        for name, data in files.items():
            path = self.checkout / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if data == "make executable":
                path.chmod(0o755)
            elif data is None:
                path.unlink()
            elif isinstance(data, bytes):
                path.write_bytes(data)
            elif isinstance(data, Path):
                path.symlink_to(data)
            else:
                path.write_text(data)
        self.git("add", ".")
        self.git("-c", f"user.email={committer}", "commit", "-qm", message,
                 "--author", f"github-actions[bot] <{author}>")
        return self.git("rev-parse", "HEAD")

    def branch(self, name, files, *, attempts=1, parent=None, head_sha=None, workflow=None, extra=False,
               status="completed", **kwargs):
        kind, run, *suffix = name.split("-")
        attempt = int(suffix[0]) if suffix else 1
        workflow = workflow or {"bench": "vxaccept-bench.yml", "parity": "vxaccept.yml",
                                "vxtest": "vxtest-bench.yml"}[kind]
        info = {"id": int(run), "path": f".github/workflows/{workflow}", "status": status, "run_attempt": attempts}
        (self.root / run).write_text(json.dumps(info))
        (self.root / f"{run}-attempts-{attempt}").write_text(json.dumps(
            dict(info, head_sha=head_sha or self.base, run_attempt=attempt)))
        self.git("switch", "-q", "--detach", parent or self.base)
        if extra:
            self.commit({"results/HISTORY.md": "extra"})
        kwargs.setdefault("message", f"data: {kind} run {run}\n\nImported from {URL}/{run}")
        sha = self.commit(files, **kwargs)
        self.git("push", "origin", f"HEAD:refs/heads/data/{name}")
        self.git("switch", "-q", "main")
        return sha

    def land(self, *args, success=True, **env):
        (self.checkout / "baselines/shared").write_text("local changes")
        before = self.git("rev-parse", "HEAD")
        result = subprocess.run([self.scripts / "data-land.sh", *args], cwd=self.checkout, env=dict(self.env, **env),
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertEqual((self.checkout / "baselines/shared").read_text(), "local changes")
        self.assertEqual(self.git("worktree", "list", "--porcelain").count("worktree "), 1)
        return result.stdout + result.stderr

    def refs(self):
        return self.git("--git-dir", self.remote, "for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines()

    def test_land_selected_run_including_attempt(self):
        head = self.branch("bench-12-2", {"baselines/a/timings/12.jsonl": "{}", "repo-sets/a.jsonl": "{}"}, attempts=2)
        self.branch("parity-123", {RESULT: "{}"})
        self.land("12")
        self.assertEqual(self.refs(), ["data/parity-123", "main"])
        self.git("merge-base", "--is-ancestor", head, "origin/main")
        self.assertEqual(self.git("show", "origin/main:baselines/a/timings/12.jsonl"), "{}")
        log = self.log.read_text()
        self.assertIn("/runs/12/attempts/2", log)
        self.assertIn("test_baseline\ntest_parity_reuse", log)
        self.assertIn("--base main --head data-land/bench-12-2 --title data: land bench run 12 attempt 2", log)
        self.assertIn(f"{URL}/12", log)
        self.assertIn("baselines/a", log)
        self.assertIn("repo-sets/a", log)
        self.assertIn("Checks:", log)
        self.assertIn("--merge --delete-branch --match-head-commit " + self.git("rev-parse", "origin/main"), log)
        self.assertNotIn("run download", log)

    def test_vxtest_lands_with_the_same_provenance_checks(self):
        row = '{"tool":"go","repo":"spf13/cobra"}'
        self.branch("vxtest-77", {VXTEST_TIMING: row})
        self.assertIn("landed data/vxtest-77", self.land("77"))
        self.assertEqual(self.git("show", f"origin/main:{VXTEST_TIMING}"), row)

    def test_vxtest_refuses_paths_outside_its_run(self):
        other_paths = ("scripts/bad", RESULT, TIMING, VXTEST_TIMING.replace("/77.jsonl", "/78.jsonl"))
        for run, path in enumerate(other_paths, 90):
            timing = VXTEST_TIMING.replace("/77.jsonl", f"/{run}.jsonl")
            self.branch(f"vxtest-{run}", {timing: "{}", path: "{}"})
        for run, path in enumerate(other_paths, 90):
            with self.subTest(path=path):
                self.assertIn(f"unexpected path {path}", self.land(str(run), success=False))
        self.assertNotIn("pr create", self.log.read_text())

    def test_bench_and_parity_refuse_go_test_paths(self):
        for kind, run in (("bench", 77), ("parity", 78)):
            with self.subTest(kind=kind):
                timing = VXTEST_TIMING.replace("/77.jsonl", f"/{run}.jsonl")
                self.branch(f"{kind}-{run}", {timing: "{}"})
                self.assertIn(f"unexpected path {timing}", self.land(str(run), success=False))
        self.assertEqual(self.refs(), ["data/bench-77", "data/parity-78", "main"])
        self.assertNotIn("pr create", self.log.read_text())

    def test_vxtest_refuses_a_parent_off_main(self):
        self.git("switch", "-q", "--detach", self.base)
        parent = self.commit({"side": "side"})
        self.branch("vxtest-77", {VXTEST_TIMING: "{}"}, parent=parent)
        self.assert_refused("parent on origin/main")

    def test_vxtest_conflict_reimports_and_checks_coverage(self):
        row = {"schema": "vxtest-bench/record/1", "tool": "go", "repo": "spf13/cobra", "goVersion": "go1.27.5"}
        self.branch("vxtest-77", {VXTEST_TIMING: json.dumps(row)})
        self.commit({VXTEST_TIMING: "{}"})
        self.git("push", "origin", "main")
        artifact = self.root / "artifacts/vxtbench-r1-spf13__cobra"
        artifact.mkdir(parents=True)
        (artifact / "timings.jsonl").write_text(json.dumps(row) + "\n")
        self.assert_refused("coverage mismatch")
        self.assertIn("run download 77", self.log.read_text())

    def test_fresh_main_for_each_run_and_regenerate_history_conflict(self):
        for run in ("21", "22"):
            base = f"results/vxc-{run}/go1/test"
            meta = {"vxcCommit": run, "go": "go1", "repoSet": "test"}
            self.branch(f"bench-{run}", {"results/HISTORY.md": run, f"{base}/RESULT.json": json.dumps(meta),
                                         f"{base}/runs/{run}/bench-records.jsonl": ""})
        self.dirty_importer()
        output = self.land()
        self.assertIn("regenerating results/HISTORY.md", output)
        self.assertEqual(self.refs(), ["main"])
        self.assertNotIn("run download", self.log.read_text())
        history = self.git("show", "origin/main:results/HISTORY.md")
        for run in ("21", "22"):
            self.assertIn(f"/actions/runs/{run}", history)

    def test_parent_on_main_after_attempt_head_lands(self):
        parent = self.commit({".github/workflows/vxaccept.yml": "updated"})
        self.git("push", "origin", "main")
        head = self.branch("bench-77", {RESULT: "{}"}, parent=parent)
        self.land("77")
        self.assertEqual(self.refs(), ["main"])
        self.git("merge-base", "--is-ancestor", head, "origin/main")
        self.assertEqual(self.git("show", f"origin/main:{RESULT}"), "{}")

    def test_parent_on_side_branch_is_refused(self):
        self.git("switch", "-q", "--detach", self.base)
        parent = self.commit({"side": "side"})
        self.branch("bench-77", {RESULT: "{}"}, parent=parent)
        self.assert_refused("parent on origin/main")

    def test_parent_on_main_outside_attempt_history_is_refused(self):
        self.git("switch", "-q", "--detach", self.base)
        head_sha = self.commit({"side": "attempt"})
        self.git("switch", "-q", "main")
        parent = self.commit({"main": "updated"})
        self.git("push", "origin", "main")
        self.branch("bench-77", {RESULT: "{}"}, parent=parent, head_sha=head_sha)
        self.assert_refused("descended from the attempt head_sha")

    def test_invalid_provenance_and_paths_are_refused_before_publication(self):
        self.branch("bench-1", {"scripts/bad": "unsafe"})
        self.branch("bench-2", {RESULT: "{}"}, author="wrong@example.com")
        self.branch("bench-3", {RESULT: "{}"}, committer="wrong@example.com")
        self.branch("bench-4", {RESULT: "{}"}, head_sha="0" * 40)
        self.branch("bench-5", {RESULT: "{}"}, message=f"{URL}/55")
        self.branch("bench-6", {"baselines/producers.json": None})
        self.branch("bench-7", {RESULT: Path("/tmp")})
        self.branch("bench-8", {TIMING: "wrong run"})
        self.branch("bench-9", {f"{FINDINGS}.json.gz": "wrong kind"})
        self.branch("bench-10", {RESULT: "{}"}, workflow="vxaccept.yml")
        self.branch("bench-11", {RESULT: "{}"}, status="in_progress")
        self.branch("bench-12", {"results/demo/runs/123/data": "wrong run"})
        self.branch("bench-13", {"repo-sets/subdir/other.jsonl": "bad"})
        self.branch("bench-14", {"baselines/producers.json": "make executable"})
        self.branch("bench-15", {RESULT: "{}"}, extra=True)
        before = self.git("ls-remote", "origin")
        output = self.land(success=False)
        for i in range(1, 16):
            self.assertIn(f"refusing data/bench-{i}:", output)
        self.assertIn("refusing data/bench-4: expected one parent on origin/main", output)
        self.assertNotIn("fatal:", output)
        for reason in ("unexpected path scripts/bad", "author", "committer", "parent", "URL", "deletion",
                       "mode", "workflow", "completed"):
            self.assertIn(reason, output)
        self.assertEqual(self.git("ls-remote", "origin"), before)
        self.assertNotIn("pr create", self.log.read_text())

    def test_missing_requested_runs_fail_even_when_another_lands(self):
        self.branch("bench-5", {RESULT: "{}"})
        self.assertIn("no data branch for run 6", self.land("5", "6", success=False))
        self.assertEqual(self.refs(), ["main"])
        self.assertIn("no data branch for run 7", self.land("7", success=False))

    def test_already_landed_by_ancestry(self):
        head = self.branch("bench-5", {RESULT: "{}"})
        self.git("merge", "--ff-only", head)
        self.git("push", "origin", "main")
        self.assertIn("skipping data/bench-5", self.land())
        self.assertNotIn("pr create", self.log.read_text())

    def test_dry_run_never_publishes(self):
        self.branch("bench-7", {RESULT: "{}"})
        before = self.git("ls-remote", "origin")
        output = self.land("--dry-run")
        self.assertIn("data-land/bench-7-1", output)
        self.assertIn(RESULT, output)
        self.assertEqual(self.git("ls-remote", "origin"), before)
        self.assertNotIn("pr create", self.log.read_text())

    def test_failed_worktree_checkout_leaves_no_registration(self):
        self.branch("bench-8", {RESULT: "{}"})
        hook = self.checkout / ".git/hooks/post-checkout"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.assert_refused("worktree")

    def wrap_git(self, body):
        wrapper = self.root / "git"
        wrapper.write_text(f'#!/bin/bash\nreal={shutil.which("git")}\n{body}\nexec "$real" "$@"\n')
        wrapper.chmod(0o755)

    def test_failed_worktree_removal_still_deletes_scratch(self):
        self.branch("bench-8", {RESULT: "{}"})
        self.wrap_git("""
if [ "$1 $2" = "worktree remove" ]; then
  dirname "$4" > "$TMPDIR/scratch-path"
  exit 1
fi
""")
        result = subprocess.run([self.scripts / "data-land.sh", "--dry-run"], cwd=self.checkout,
                                env=self.env, capture_output=True, text=True, timeout=30)
        self.assertNotEqual(result.returncode, 0)
        scratch = Path((self.root / "scratch-path").read_text().strip())
        self.assertEqual(scratch.parent, self.root)
        self.assertFalse(scratch.exists())

    def test_wrong_origin_is_refused_before_fetch(self):
        self.branch("bench-8", {RESULT: "{}"})
        trace = self.root / "trace"
        output = self.land("--dry-run", success=False, DATA_LAND_ORIGIN="", GIT_TRACE=str(trace))
        self.assertIn("versatile-labs/acceptance", output)
        self.assertIn("remote get-url origin", trace.read_text())
        self.assertNotIn("git fetch", trace.read_text())
        self.assertEqual(self.log.read_text(), "")

    def test_wrong_push_url_is_refused(self):
        self.git("remote", "set-url", "--push", "origin", "git@github.com:someone/acceptance.git")
        self.assertIn("origin", self.land("--dry-run", success=False))

    def test_github_origin_urls(self):
        self.wrap_git('if [ "$1" = fetch ]; then exit 0; fi')
        for url in ("https://github.com/versatile-labs/acceptance.git", "git@github.com:versatile-labs/acceptance",
                    "ssh://git@github.com/versatile-labs/acceptance.git"):
            with self.subTest(url=url):
                self.git("remote", "set-url", "origin", url)
                self.land("--dry-run", DATA_LAND_ORIGIN="")

    def test_failed_checks_block_push(self):
        self.branch("bench-8", {RESULT: "{}"})
        before = self.git("ls-remote", "origin")
        self.land(success=False, FAIL_CHECKS="1")
        self.assertEqual(self.git("ls-remote", "origin"), before)
        self.assertNotIn("pr create", self.log.read_text())

    def test_unconfirmed_merge_keeps_source(self):
        self.branch("bench-9", {RESULT: "{}"})
        self.assertIn("merge not confirmed", self.land(success=False, NO_MERGE="1"))
        self.assertIn("data/bench-9", self.refs())

    def two_attempts(self, **kwargs):
        self.branch("bench-77", {TIMING: '{"wallS":10}'}, attempts=2)
        self.branch("bench-77-2", {TIMING: '{"wallS":19}'}, attempts=2, **kwargs)

    def assert_latest_lands(self):
        self.two_attempts()
        self.assertIn("skipping data/bench-77 (superseded", self.land("77"))
        self.assertEqual(self.git("show", f"origin/main:{TIMING}"), '{"wallS":19}')
        self.assertEqual(self.git("show", f"origin/data/bench-77:{TIMING}"), '{"wallS":10}')
        self.assertEqual(self.refs(), ["data/bench-77", "main"])
        self.assertIn("superseded", self.land("77"))
        log = self.log.read_text()
        self.assertNotIn("/runs/77/attempts/1", log)
        self.assertIn("/runs/77/attempts/2", log)
        self.assertEqual(log.count("pr create"), 1)
        self.assertNotIn("run download", log)

    def test_latest_attempt_lands_in_ascending_order(self):
        self.assert_latest_lands()

    def test_latest_attempt_lands_in_descending_order(self):
        self.wrap_git("""
if [ "$1" = for-each-ref ]; then
  "$real" "$@" | tac
  exit
fi
""")
        self.assert_latest_lands()

    def test_refused_latest_attempt_never_falls_back(self):
        self.two_attempts(author="wrong@example.com")
        output = self.land(success=False)
        self.assertIn("refusing data/bench-77-2", output)
        self.assertIn("skipping data/bench-77 (superseded", output)
        self.assertEqual(self.refs(), ["data/bench-77", "data/bench-77-2", "main"])
        self.assertEqual(self.git("rev-parse", "origin/main"), self.base)
        self.assertNotIn("/runs/77/attempts/1", self.log.read_text())

    def test_later_attempt_without_a_branch_does_not_block_landing(self):
        self.branch("bench-77", {TIMING: '{"wallS":10}'}, attempts=3)
        self.branch("bench-77-2", {TIMING: '{"wallS":19}'}, attempts=3)
        self.land()
        self.assertEqual(self.git("show", f"origin/main:{TIMING}"), '{"wallS":19}')
        self.assertEqual(self.refs(), ["data/bench-77", "main"])

    def bench_conflict(self, records, expected=None):
        row = {"repo": "spf13/cobra", "jobId": 1, "cold": record("golangci", 1, 10)["cold"]}
        self.branch("bench-77", {TIMING: expected or json.dumps(row),
                                 RESULT: json.dumps(META), "results/HISTORY.md": "old"})
        self.commit({RESULT: json.dumps(dict(META, extra=True)), "results/HISTORY.md": "main"})
        self.git("push", "origin", "main")
        artifacts = self.root / "artifacts"
        artifacts.mkdir()
        (artifacts / "all-records.json").write_text(json.dumps(records))

    def dirty_importer(self):
        importer = self.scripts / "baseline_import.py"
        importer.write_text("""
import atexit
from pathlib import Path
Path(__file__).with_name("local-imported").touch()
if __name__ == "__main__":
    atexit.register(Path("results/HISTORY.md").write_text, "local history")
""" + importer.read_text())

    def test_reimport_runs_only_the_importer_on_main(self):
        self.bench_conflict([record("golangci", 1, 10)])
        self.dirty_importer()
        self.land("77")
        self.assertIn("# Results history", self.git("show", "origin/main:results/HISTORY.md"))
        self.assertFalse((self.scripts / "local-imported").exists())

    def test_reimport_preserves_measurements_and_skips_merged_pr(self):
        self.bench_conflict([record("golangci", 1, 10)])
        self.land("77")
        self.assertEqual(self.refs(), ["data/bench-77", "main"])
        row = json.loads(self.git("show", f"origin/main:{TIMING}"))
        self.assertEqual(row["cold"]["wallS"], 10)
        self.assertEqual(row["source"]["run"], 77)
        output = self.land("77")
        self.assertIn("skipping data/bench-77", output)
        self.assertIn("data-land/bench-77-1", output)
        self.assertEqual(self.log.read_text().count("run download"), 1)

    def assert_refused(self, reason, **env):
        before = self.git("ls-remote", "origin")
        self.assertIn(reason, self.land(success=False, **env))
        self.assertEqual(self.git("ls-remote", "origin"), before)
        self.assertNotIn("pr create", self.log.read_text())

    def test_empty_import_cannot_land_only_history(self):
        self.bench_conflict([])
        self.assert_refused("coverage")

    def test_changed_measurement_is_refused(self):
        self.bench_conflict([record("golangci", 1, 19)])
        self.assert_refused("coverage")

    def test_boolean_cannot_replace_a_number(self):
        self.bench_conflict([record("golangci", 1, 10, job=True)], '{"jobId":1}')
        self.assert_refused("coverage")

    def test_count_mismatch_is_refused(self):
        self.bench_conflict([record("golangci", 1, 10), record("golangci", 2, 19, job=2)])
        self.assert_refused("coverage")

    def test_reordered_measurements_accept_new_fields(self):
        self.bench_conflict([record("golangci", 1, 10), record("golangci", 2, 19, job=2)],
                            '{"jobId":2}\n{"jobId":1}\n')
        self.land()
        self.assertEqual(self.refs(), ["data/bench-77", "main"])

    def test_duplicate_measurements_require_distinct_matches(self):
        self.bench_conflict([record("golangci", 1, 10), record("golangci", 2, 19, job=2)],
                            '{"jobId":1}\n{"jobId":1}\n')
        self.assert_refused("coverage")

    def test_validation_refusal_stops_landing(self):
        self.bench_conflict([record("golangci", 1, 10, commit="invalid")])
        trace = self.root / "trace"
        self.assert_refused("in no registered repo set", GIT_TRACE=str(trace))
        self.assertIn("run download 77", self.log.read_text())
        self.assertEqual(trace.read_text().count("built-in: git merge "), 1)
        self.assertIn("built-in: git clean -fdq", trace.read_text())

    def test_rerun_started_during_download_blocks_publication(self):
        self.bench_conflict([record("golangci", 1, 10)])
        self.assert_refused("multiple attempts", RERUN="1")

    def test_attempt_response_must_match_the_selected_attempt(self):
        self.branch("bench-77-2", {TIMING: '{"wallS":19}'}, attempts=2)
        attempt = self.root / "77-attempts-2"
        attempt.write_text(json.dumps(dict(json.loads(attempt.read_text()), run_attempt=1)))
        self.assert_refused("attempt")

    def test_validation_and_download_errors_are_not_expiry(self):
        self.bench_conflict([record("golangci", 1, 10, commit="invalid")])
        for error in ("HTTP 503", ""):
            with self.subTest(error=error):
                result = subprocess.run(["python3", HERE / "baseline_import.py", "--root", self.checkout,
                                         "--cache", self.root / "cache", "--bench-run", "77"],
                                        env=dict(self.env, DOWNLOAD_ERROR=error), capture_output=True, text=True)
                self.assertEqual(result.returncode, 2, result.stderr)

    def test_conflicting_vxc_result_cannot_be_replaced_by_history(self):
        path = RESULT.replace("RESULT.json", "runs/77/bench-records.jsonl")
        self.branch("bench-77", {path: '{"wallS":10}', RESULT: json.dumps(META)})
        self.commit({RESULT: json.dumps(dict(META, extra=True))})
        self.git("push", "origin", "main")
        (self.root / "artifacts").mkdir()
        (self.root / "artifacts/all-records.json").write_text("[]")
        self.assert_refused("coverage")

    def test_missing_and_expired_artifacts_have_distinct_status(self):
        self.bench_conflict([])
        for error in ("no artifacts match any of the names or patterns provided", "HTTP 410: artifact expired"):
            with self.subTest(error=error):
                self.assert_refused("artifacts missing or expired", DOWNLOAD_ERROR=error)
                result = subprocess.run(["python3", HERE / "baseline_import.py", "--root", self.checkout,
                                         "--cache", self.root / "cache", "--bench-run", "77"],
                                        env=dict(self.env, DOWNLOAD_ERROR=error), capture_output=True, text=True)
                self.assertEqual(result.returncode, 3, result.stderr)

    def parity_conflict(self, value=1, harness="h", lfs=False):
        side = {"repo": "spf13/cobra", "commit": "abc", "inputs": {"go": "go1.27.5", "harness": "h"},
                "tools": [{"name": "golangci-lint", "version": "version 2.16.0"}], "value": 1}
        prov = f"{FINDINGS}.provenance.json"
        data = gzip.compress(json.dumps(side).encode())
        if lfs:
            oid = hashlib.sha256(data).hexdigest()
            obj = self.checkout / ".git/lfs/objects" / oid[:2] / oid[2:4] / oid
            obj.parent.mkdir(parents=True)
            obj.write_bytes(data)
            data = f"version https://git-lfs.github.com/spec/v1\noid sha256:{oid}\nsize {len(data)}\n"
        self.branch("parity-77", {f"{FINDINGS}.json.gz": data,
                                  prov: json.dumps({"run": 77, "harness": harness})})
        self.commit({prov: '{"run":1}', "baselines/producers.json": '{"h":{"producer":"p"}}'})
        self.git("push", "origin", "main")
        cell = self.root / "artifacts/vxaccept-cobra/cobra"
        (cell / "out").mkdir(parents=True)
        (cell / "status.json").write_text(json.dumps(META))
        (cell / "out/golangci.json").write_text(json.dumps(dict(side, value=value), indent=2))

    def test_parity_reimport_accepts_new_producer_and_equivalent_gzip(self):
        self.parity_conflict(lfs=True)
        self.commit({f"{FINDINGS}.json.gz": gzip.compress(b"{}")})
        self.git("push", "origin", "main")
        (self.scripts / "parity_reuse.py").write_text("raise SystemExit('local parity_reuse')")
        self.land(PYTHONPATH=str(self.scripts))
        self.assertEqual(self.refs(), ["data/parity-77", "main"])
        prov = json.loads(self.git("show", f"origin/main:{FINDINGS}.provenance.json"))
        self.assertEqual(prov["producer"], "p")

    def test_parity_reimport_refuses_corrupt_lfs_even_when_json_matches(self):
        self.parity_conflict(lfs=True)
        obj = next((self.checkout / ".git/lfs/objects").glob("*/*/*"))
        data = bytearray(obj.read_bytes())
        data[4] ^= 1
        obj.write_bytes(data)
        self.assert_refused("Git LFS size or sha256 mismatch")

    def test_parity_reimport_refuses_changed_side(self):
        self.parity_conflict(value=2)
        self.assert_refused("coverage")

    def test_parity_reimport_refuses_boolean_in_place_of_number(self):
        self.parity_conflict(value=True)
        self.assert_refused("coverage")

    def test_parity_reimport_refuses_changed_provenance(self):
        self.parity_conflict(harness="other")
        self.assert_refused("coverage")

    def test_resume_after_create_failure(self):
        self.branch("bench-12", {RESULT: "{}"})
        self.land(success=False, FAIL_CREATE="1")
        sha = self.git("rev-parse", "origin/data-land/bench-12-1")
        self.land(GIT_COMMITTER_DATE="2020-01-01T00:00:00Z")
        self.assertEqual(self.git("rev-parse", "origin/main"), sha)
        self.assertEqual(self.refs(), ["main"])

    def test_resume_open_pr(self):
        self.branch("bench-12", {RESULT: "{}"})
        self.land(success=False, FAIL_MERGE="1")
        self.land(GIT_COMMITTER_DATE="2020-01-01T00:00:00Z")
        self.assertEqual(self.log.read_text().count("pr create"), 1)
        self.assertEqual(self.refs(), ["main"])

    def test_divergent_remote_target_with_or_without_open_pr_is_refused(self):
        self.branch("bench-12", {RESULT: "{}"})
        target = "data-land/bench-12-1"
        self.git("push", "origin", f"main:refs/heads/{target}")
        self.assert_refused("different tree")
        (self.root / "data-land").mkdir()
        (self.root / target).write_text(json.dumps([{"url": target, "state": "OPEN", "isCrossRepository": False}]))
        self.assert_refused("different tree")
        self.assertNotIn("pr merge", self.log.read_text())

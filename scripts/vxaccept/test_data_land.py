import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest


HERE = Path(__file__).resolve().parent
BOT = "github-actions[bot]"


class DataLand(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.checkout = root / "checkout"
        self.checkout.mkdir()
        self.remote = root / "origin.git"
        self.log = root / "calls"
        self.log.touch()
        self.env = dict(os.environ, PATH=f"{root}:{os.environ['PATH']}", REMOTE=str(self.remote),
                        LOG=str(self.log), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        GIT_ALLOW_PROTOCOL="file", TMPDIR=tmp.name,
                        DATA_LAND_REIMPORT="0")
        gh = root / "gh"
        gh.write_text("""#!/bin/bash
set -eu
echo "$*" >> "$LOG"
case "$1 $2" in
  "pr create")
    while [ "$1" != --head ]; do shift; done
    echo "$2" ;;
  "pr merge")
    [ "${NO_MERGE:-}" != 1 ] || exit 0
    git --git-dir="$REMOTE" merge-base --is-ancestor main "$3"
    test "$(git --git-dir="$REMOTE" rev-parse "$3")" = "${!#}"
    git --git-dir="$REMOTE" update-ref refs/heads/main "${!#}"
    git --git-dir="$REMOTE" branch -D "$3" ;;
  *) exit 1 ;;
esac
""")
        gh.chmod(0o755)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.com")
        self.git("init", "-q", "--bare", "-b", "main", self.remote)
        self.git("remote", "add", "origin", self.remote)
        scripts = self.checkout / "scripts/vxaccept"
        scripts.mkdir(parents=True)
        shutil.copy(HERE / "baseline_import.py", scripts)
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
        self.commit({"results/HISTORY.md": "base", "baselines/shared": "base"})
        self.git("push", "origin", "main")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.checkout, env=self.env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, files, author="Fixture"):
        for name, text in files.items():
            path = self.checkout / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.git("add", ".")
        self.git("commit", "-qm", "fixture", "--author", f"{author} <fixture@example.com>")
        return self.git("rev-parse", "HEAD")

    def branch(self, name, files, author=BOT, extra=False):
        self.git("switch", "-q", "--detach", "main")
        if extra:
            self.commit({"results/extra": "extra"}, BOT)
        sha = self.commit(files, author)
        self.git("push", "origin", f"HEAD:refs/heads/data/{name}")
        self.git("switch", "-q", "main")
        return sha

    def land(self, *args, success=True, **env):
        (self.checkout / "baselines/shared").write_text("local changes")
        before = self.git("rev-parse", "HEAD")
        result = subprocess.run([HERE / "data-land.sh", *args], cwd=self.checkout, env=dict(self.env, **env),
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertEqual((self.checkout / "baselines/shared").read_text(), "local changes")
        self.assertEqual(self.git("worktree", "list", "--porcelain").count("worktree "), 1)
        return result.stdout + result.stderr

    def refs(self):
        return self.git("--git-dir", self.remote, "for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines()

    def test_land_selected_run_including_attempt(self):
        head = self.branch("bench-12-2", {"baselines/a": "line", "repo-sets/a": "pins"})
        self.branch("parity-123", {"results/b": "other"})
        self.land("12")
        self.assertEqual(self.refs(), ["data/parity-123", "main"])
        self.git("merge-base", "--is-ancestor", head, "origin/main")
        self.assertEqual(self.git("show", "origin/main:baselines/a"), "line")
        log = self.log.read_text()
        self.assertIn("test_baseline\ntest_parity_reuse\npr create", log)
        self.assertIn("--base main --head data-land/12 --title data: land bench run 12", log)
        self.assertIn("https://github.com/versatile-labs/acceptance/actions/runs/12", log)
        self.assertIn("baselines/a", log)
        self.assertIn("repo-sets/a", log)
        self.assertIn("Checks:", log)
        self.assertIn("--merge --delete-branch --match-head-commit " + self.git("rev-parse", "origin/main"), log)

    def test_reimport_falls_back_to_merge_when_artifacts_are_gone(self):
        head = self.branch("bench-77", {"baselines/a": "line"})
        self.env["DATA_LAND_REIMPORT"] = "1"
        self.land("77")
        self.git("merge-base", "--is-ancestor", head, "origin/main")
        log = self.log.read_text()
        self.assertIn("run download 77 -R versatile-labs/acceptance -p vxbench-results", log)
        self.assertIn("merged from data/bench-77", log)

    def test_fresh_main_for_each_run_and_regenerate_history_conflict(self):
        for run in ("21", "22"):
            base = f"results/vxc-{run}/go1/test"
            meta = {"vxcCommit": run, "go": "go1", "repoSet": "test"}
            self.branch(f"bench-{run}", {"results/HISTORY.md": run, f"{base}/RESULT.json": json.dumps(meta),
                                         f"{base}/runs/{run}/bench-records.jsonl": ""})
        output = self.land()
        self.assertIn("regenerating results/HISTORY.md", output)
        self.assertEqual(self.refs(), ["main"])
        history = self.git("show", "origin/main:results/HISTORY.md")
        for run in ("21", "22"):
            self.assertIn(f"/actions/runs/{run}", history)

    def test_bad_path_author_and_extra_commit_are_refused(self):
        self.branch("bench-1", {"scripts/bad": "unsafe"})
        self.branch("bench-2", {"results/b": "bad"}, "someone")
        self.branch("bench-3", {"baselines/c": "bad"}, extra=True)
        before = self.refs()
        output = self.land(success=False)
        for reason in ("unexpected path scripts/bad", "unexpected author someone", "expected one commit"):
            self.assertIn(reason, output)
        self.assertEqual(self.refs(), before)
        self.assertEqual(self.log.read_text(), "")

    def test_other_conflict_refuses_even_with_history_conflict(self):
        self.branch("parity-4", {"baselines/shared": "branch", "results/HISTORY.md": "branch"})
        self.commit({"baselines/shared": "main", "results/HISTORY.md": "main"})
        self.git("push", "origin", "main")
        self.assertIn("merge failed", self.land(success=False))
        self.assertIn("data/parity-4", self.refs())
        self.assertEqual(self.log.read_text(), "")

    def test_already_landed_by_ancestry_or_content(self):
        head = self.branch("bench-5", {"baselines/a": "line"})
        self.branch("parity-6", {"results/b": "other"})
        self.git("merge", "--ff-only", head)
        self.commit({"results/b": "other", "baselines/a": "later"})
        self.git("push", "origin", "main")
        output = self.land()
        self.assertIn("skipping data/bench-5", output)
        self.assertIn("skipping data/parity-6", output)
        self.assertEqual(self.log.read_text(), "")

    def test_dry_run_never_publishes(self):
        self.branch("bench-7", {"baselines/a": "line"})
        before = self.git("ls-remote", "origin")
        output = self.land("--dry-run")
        self.assertIn("would run checks, push data-land/7", output)
        self.assertIn("baselines/a", output)
        self.assertEqual(self.git("ls-remote", "origin"), before)
        self.assertEqual(self.log.read_text(), "")

    def test_failed_checks_block_push(self):
        self.branch("bench-8", {"baselines/a": "line"})
        before = self.git("ls-remote", "origin")
        self.land(success=False, FAIL_CHECKS="1")
        self.assertEqual(self.git("ls-remote", "origin"), before)
        self.assertNotIn("pr create", self.log.read_text())

    def test_unconfirmed_merge_keeps_source(self):
        self.branch("bench-9", {"baselines/a": "line"})
        self.assertIn("merge not confirmed", self.land(success=False, NO_MERGE="1"))
        self.assertIn("data/bench-9", self.refs())

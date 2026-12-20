import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


HERE = Path(__file__).resolve().parent
BRANCH = "refs/heads/data/bench-77"
WORKFLOW = ".github/workflows/vxaccept.yml"
RESULT = "results/measurement"
HISTORY = "results/HISTORY.md"
IMPORTER = "scripts/vxaccept/baseline_import.py"
BOT = "github-actions[bot] <41898282+github-actions[bot]@users.noreply.github.com>"
RUN_URL = "https://github.com/versatile-labs/acceptance/actions/runs/77"


class DataBranch(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.seed = root / "seed"
        self.seed.mkdir()
        self.remote = root / "origin.git"
        self.checkout = root / "checkout"
        self.summary = root / "summary"
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="file",
                        GIT_EDITOR="false",
                        GITHUB_RUN_ID="77", GITHUB_RUN_ATTEMPT="1", GITHUB_STEP_SUMMARY=str(self.summary),
                        GITHUB_SERVER_URL="https://github.com", GITHUB_REPOSITORY="versatile-labs/acceptance")
        self.git("init", "-q", "-b", "main", cwd=self.seed)
        self.git("config", "user.name", "Fixture", cwd=self.seed)
        self.git("config", "user.email", "fixture@example.com", cwd=self.seed)
        self.git("init", "--bare", "-q", "-b", "main", self.remote, cwd=self.seed)
        self.git("remote", "add", "origin", self.remote.as_uri(), cwd=self.seed)
        self.update_main({"initial": "earlier main commit"})
        self.update_main({
            WORKFLOW: "run workflow", RESULT: "base", HISTORY: "base row\n",
            "baselines/shared": "", "repo-sets/shared": "",
            ".gitattributes": "*.bin filter=lfs diff=lfs merge=lfs -text\n",
            IMPORTER: """import json
import os
from pathlib import Path

for name, content in json.loads(os.environ["IMPORT_FILES"]).items():
    path = Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
""",
        })
        self.git("clone", "-q", "--depth=1", self.remote.as_uri(), self.checkout, cwd=self.seed)
        self.git("switch", "-q", "--detach", "HEAD")
        self.run_head = self.git("rev-parse", "HEAD")
        scripts = self.checkout / "scripts/vxaccept"
        self.script = scripts / "data-branch.sh"
        shutil.copy(HERE / self.script.name, self.script)
        self.hook = self.remote / "hooks/pre-receive"
        self.hook.write_text("""#!/bin/sh
while read -r old new ref; do
    [ "$ref" = refs/heads/main ] && continue
    if ! git diff --quiet refs/heads/main "$new" -- .github/; then
        echo "workflow change refused" >&2
        exit 1
    fi
done
""")
        self.hook.chmod(0o755)

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.checkout, env=self.env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def update_main(self, files):
        for name, content in files.items():
            path = self.seed / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        self.git("add", ".", cwd=self.seed)
        self.git("commit", "-qm", "fixture", cwd=self.seed)
        self.git("push", "-q", "origin", "main", cwd=self.seed)
        return self.git("rev-parse", "HEAD", cwd=self.seed)

    def publish(self, status=0, **files):
        env = dict(self.env, IMPORT_FILES=json.dumps({RESULT: "imported", **files}))
        output = subprocess.run([self.script, "bench", "artifacts"], cwd=self.checkout, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=30)
        log = output.stdout
        self.assertEqual(output.returncode, status, log)
        return log

    def assert_published(self, parent, *paths):
        remote = ("--git-dir", self.remote)
        self.assertEqual(self.git(*remote, "rev-parse", f"{BRANCH}^"), parent)
        self.assertEqual(self.git(*remote, "show", f"{BRANCH}:{RESULT}"), "imported")
        self.assertEqual(self.git(*remote, "diff", "--name-only", parent, BRANCH).splitlines(),
                         sorted((RESULT, *paths)))
        metadata = self.git(*remote, "show", "-s", "--format=%an <%ae>%n%cn <%ce>%n%B", BRANCH)
        self.assertEqual(metadata, f"{BOT}\n{BOT}\ndata: bench run 77\n\n"
                                   f"Imported by scripts/vxaccept/data-branch.sh from {RUN_URL}")
        self.assertIn("/compare/main...data/bench-77?expand=1", self.summary.read_text())

    def assert_unpublished(self):
        self.assertEqual(self.git("--git-dir", self.remote, "for-each-ref", "--format=%(refname)", "refs/heads/data"), "")
        self.assertFalse(self.summary.exists())

    def test_push_from_run_head(self):
        self.update_main({"main": "advanced"})
        self.publish()
        self.assert_published(self.run_head)

    def test_vxtest_import_publishes_only_timing_lines(self):
        shutil.copy(HERE / "baseline_import.py", self.checkout / IMPORTER)
        (self.checkout / "results/report.md").write_text("local report")
        artifacts = self.checkout / "artifacts" / "vxtbench-r1-spf13__cobra"
        artifacts.mkdir(parents=True)
        rows = [{"schema": "vxtest-bench/record/1", "repo": "spf13/cobra", "rep": 1,
                 "goVersion": "go1.27.5", "tool": tool} for tool in ("go", "vx")]
        (artifacts / "timings.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
        result = subprocess.run([self.script, "vxtest", "artifacts"], cwd=self.checkout, env=self.env,
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        remote = ("--git-dir", self.remote)
        branch = "refs/heads/data/vxtest-77"
        timing = "baselines/go-test/go1.27.5/vxtest-bench/timings/77.jsonl"
        self.assertEqual(self.git(*remote, "rev-parse", f"{branch}^"), self.run_head)
        self.assertEqual(self.git(*remote, "diff", "--name-only", self.run_head, branch), timing)
        self.assertEqual([json.loads(line) for line in self.git(*remote, "show", f"{branch}:{timing}").splitlines()],
                         rows)
        self.assertIn("/compare/main...data/vxtest-77?expand=1", self.summary.read_text())

    def test_refused_push_retries_from_current_main(self):
        main = self.update_main({WORKFLOW: "updated workflow"})
        log = self.publish()
        self.assertLess(log.index("workflow change refused"), log.index("first push of data/bench-77 failed"))
        self.assert_published(main)

    def test_retry_regenerates_history_from_main(self):
        base = "results/vxc-123/go1/test"
        records = f"{base}/runs/77/bench-records.jsonl"
        main = self.update_main({
            WORKFLOW: "updated workflow", HISTORY: "main row\n", IMPORTER: (HERE / "baseline_import.py").read_text(),
            f"{base}/RESULT.json": '{"vxcCommit":"123", "go":"go1", "repoSet":"test"}',
        })
        log = self.publish(**{HISTORY: "imported row\n", records: ""})
        self.assertIn(f"CONFLICT (content): Merge conflict in {HISTORY}", log)
        self.assertIn(f"data-branch: regenerating {HISTORY}", log)
        self.assert_published(main, HISTORY, records)
        with TemporaryDirectory() as tmp:
            expected = Path(tmp)
            shutil.copytree(self.checkout / "results", expected / "results")
            subprocess.run([sys.executable, self.seed / IMPORTER, "--root", expected, "--history-only"],
                           env=self.env, check=True)
            pushed = subprocess.check_output(["git", "--git-dir", self.remote, "show", f"{BRANCH}:{HISTORY}"],
                                             env=self.env)
            self.assertEqual(pushed, (expected / HISTORY).read_bytes())
        self.assertIn(b"/actions/runs/77", pushed)

    def test_refused_push_from_side_branch_does_not_retry(self):
        (self.checkout / "side").write_text("side branch")
        self.git("add", "side")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.com", "commit", "-qm", "side branch")
        side_head = self.git("rev-parse", "HEAD")
        self.update_main({WORKFLOW: "updated workflow"})
        log = self.publish(status=1)
        self.assertIn("workflow change refused", log)
        self.assertIn(f"run head {side_head} is not an ancestor of origin/main", log)
        self.assertIn("::error::", log)
        self.assert_unpublished()

    def test_retry_skips_main_lfs_downloads_and_uploads_data(self):
        self.env.pop("GIT_LFS_SKIP_SMUDGE", None)
        self.git("lfs", "install", "--local", cwd=self.seed)
        main = self.update_main({WORKFLOW: "updated workflow", "main.bin": "main lfs content"})
        main_oid = hashlib.sha256(b"main lfs content").hexdigest()
        lfs_objects = self.remote / "lfs/objects"
        (lfs_objects / main_oid[:2] / main_oid[2:4] / main_oid).unlink()
        path = "results/measurement.bin"
        data_oid = hashlib.sha256(b"imported lfs content").hexdigest()
        data_object = Path("lfs/objects", data_oid[:2], data_oid[2:4], data_oid)
        self.hook.write_text(self.hook.read_text().replace('        echo "workflow change refused" >&2',
                                                          f'        rm -f "{data_object}"\n'
                                                          '        echo "workflow change refused" >&2'))
        self.assertIn("workflow change refused", self.publish(**{path: "imported lfs content"}))
        self.assert_published(main, path)
        self.assertIn(f"oid sha256:{main_oid}", (self.checkout / "main.bin").read_text())
        self.assertEqual((self.remote / data_object).read_text(), "imported lfs content")

    def test_cherry_pick_conflict_fails_job(self):
        self.update_main({WORKFLOW: "updated workflow", RESULT: "changed on main", HISTORY: "main row\n"})
        log = self.publish(status=1, **{HISTORY: "imported row\n"})
        self.assertIn("workflow change refused", log)
        self.assertIn(f"CONFLICT (content): Merge conflict in {RESULT}", log)
        self.assertIn(f"CONFLICT (content): Merge conflict in {HISTORY}", log)
        self.assertNotIn(f"regenerating {HISTORY}", log)
        self.assertIn("::error::", log)
        self.assert_unpublished()

    def test_second_refused_push_fails_job(self):
        self.update_main({WORKFLOW: "updated workflow"})
        with self.hook.open("a") as hook:
            hook.write('echo "retry refused" >&2\nexit 1\n')
        log = self.publish(status=1)
        self.assertIn("workflow change refused", log)
        self.assertIn("retry refused", log)
        self.assertIn("::error::", log)
        self.assert_unpublished()

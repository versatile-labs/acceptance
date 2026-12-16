import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest


HERE = Path(__file__).resolve().parent
BRANCH = "refs/heads/data/bench-77"
WORKFLOW = ".github/workflows/vxaccept.yml"
RESULT = "results/measurement"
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
                        GITHUB_RUN_ID="77", GITHUB_RUN_ATTEMPT="1", GITHUB_STEP_SUMMARY=str(self.summary),
                        GITHUB_SERVER_URL="https://github.com", GITHUB_REPOSITORY="versatile-labs/acceptance")
        self.git("init", "-q", "-b", "main", cwd=self.seed)
        self.git("config", "user.name", "Fixture", cwd=self.seed)
        self.git("config", "user.email", "fixture@example.com", cwd=self.seed)
        self.git("init", "--bare", "-q", "-b", "main", self.remote, cwd=self.seed)
        self.git("remote", "add", "origin", self.remote.as_uri(), cwd=self.seed)
        self.update_main({WORKFLOW: "run workflow", RESULT: "base", "baselines/shared": "", "repo-sets/shared": ""})
        self.git("clone", "-q", "--depth=1", self.remote.as_uri(), self.checkout, cwd=self.seed)
        self.git("switch", "-q", "--detach", "HEAD")
        self.run_head = self.git("rev-parse", "HEAD")
        scripts = self.checkout / "scripts/vxaccept"
        scripts.mkdir(parents=True)
        self.script = scripts / "data-branch.sh"
        shutil.copy(HERE / self.script.name, self.script)
        (scripts / "baseline_import.py").write_text(
            f"from pathlib import Path\nPath({RESULT!r}).write_text('imported')\n")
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

    def publish(self, status=0):
        output = subprocess.run([self.script, "bench", "artifacts"], cwd=self.checkout, env=self.env,
                                capture_output=True, text=True, timeout=30)
        log = output.stdout + output.stderr
        self.assertEqual(output.returncode, status, log)
        return log

    def assert_published(self, parent):
        remote = ("--git-dir", self.remote)
        self.assertEqual(self.git(*remote, "rev-parse", f"{BRANCH}^"), parent)
        self.assertEqual(self.git(*remote, "show", f"{BRANCH}:{RESULT}"), "imported")
        self.assertEqual(self.git(*remote, "diff", "--name-only", parent, BRANCH), RESULT)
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

    def test_refused_push_retries_from_current_main(self):
        main = self.update_main({WORKFLOW: "updated workflow"})
        self.assertIn("workflow change refused", self.publish())
        self.assert_published(main)

    def test_cherry_pick_conflict_fails_job(self):
        self.update_main({WORKFLOW: "updated workflow", RESULT: "changed on main"})
        log = self.publish(status=1)
        self.assertIn("workflow change refused", log)
        self.assertIn(f"CONFLICT (content): Merge conflict in {RESULT}", log)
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

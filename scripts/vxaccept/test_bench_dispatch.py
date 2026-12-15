"""Check the dispatch scripts offline, recording the arguments passed to GitHub CLI."""

import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from test_baseline import record

HERE = Path(__file__).resolve().parent


class BenchDispatch(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.log = self.root / "dispatches"
        self.env = dict(PATH=str(self.root) + ":" + os.environ["PATH"], VXC_SRC=str(self.root),
                        WORK=str(self.root), SENTINELS="x/one,x/two.go", PREFILTER_PARITY="false")
        git = self.root / "git"
        git.write_text("""#!/bin/bash
case "$*" in
  *rev-parse*) echo 0123456789 ;;
  *fetch*|ls-remote*) exit 0 ;;
  *) exit 2 ;;
esac
""")
        git.chmod(0o755)
        gh = self.root / "gh"
        gh.write_text("""#!/bin/bash
set -eu
case "$1 $2" in
  "release view"|"run watch") exit 0 ;;
  "run list") wc -l < "$WORK/dispatches" ;;
  "workflow run") printf '%s\\n' "$*" >> "$WORK/dispatches" ;;
  "run download") mkdir -p "${!#}"; cp "$WORK/all-records.json" "${!#}/" ;;
  *) exit 2 ;;
esac
""")
        gh.chmod(0o755)
        self.log.touch()

    def invoke(self, script, *args, **env):
        result = subprocess.run([HERE / script, *args], env=dict(self.env, **env),
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_rc_passes_controls_and_filter_only_to_benches(self):
        self.invoke("rc.sh", "HEAD", PRESETS="govet")
        parity, own, preset = self.log.read_text().splitlines()
        self.assertNotIn("sentinels=", parity)
        self.assertNotIn("prefilter_parity=", parity)
        for run in (own, preset):
            self.assertIn("-f sentinels=x/one,x/two.go", run)
            self.assertIn("-f prefilter_parity=false", run)
            self.assertIn("-f parity_run_id=1", run)

    def test_rerun_selects_target_and_controls_but_compares_only_target_tools_jobs(self):
        base = self.root / "base"
        (base / "timings").mkdir(parents=True)
        target = record("golangci", 1, 10, repo="x/my.repo")
        (base / "timings/1.jsonl").write_text(json.dumps(target) + "\n")
        rows = [target, dict(target, jobKind="aa"), dict(target, repo="x/one")]
        (self.root / "all-records.json").write_text(json.dumps(rows))
        for sentinels in ("x/one,x/two.go", ""):
            with self.subTest(sentinels=sentinels):
                output = self.invoke("rerun.sh", base, target["repo"], SENTINELS=sentinels)
                self.assertEqual(output.count("stored median"), 3)
                self.assertNotIn("new machine", output)
                command = self.log.read_text().splitlines()[-1]
                expected = sentinels or "gohugoio/hugo,spf13/cobra"
                self.assertIn(f"-f sentinels={expected}", command)
                self.assertIn("-f prefilter_parity=false", command)
                self.assertIn("-f reuse_golangci=false", command)
                pattern = command.split("repos=")[1].split()[0]
                for name in [target["repo"], *expected.split(",")]:
                    self.assertRegex(name, pattern)
                self.assertNotRegex("x/myXrepo", pattern)
                self.assertNotRegex("x/twoXgo", pattern)

    def test_rerun_never_reports_success_for_controls_alone(self):
        (self.root / "timings").mkdir()
        (self.root / "timings/1.jsonl").write_text(json.dumps(record("golangci", 1, 10)))
        (self.root / "all-records.json").write_text(json.dumps([record("golangci", 1, 10, repo="x/one")]))
        result = subprocess.run([HERE / "rerun.sh", self.root, "spf13/cobra"], env=self.env,
                                capture_output=True, text=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no live golangci-lint measurement for spf13/cobra", result.stderr)


if __name__ == "__main__":
    unittest.main()

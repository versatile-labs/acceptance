"""Check the dispatch scripts offline, recording the arguments passed to GitHub CLI."""

import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from test_baseline import record
from test_bench_aggregate import pair, run_agg

HERE = Path(__file__).resolve().parent


class BenchDispatch(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.log = self.root / "dispatches"
        self.env = dict(PATH=str(self.root) + ":" + os.environ["PATH"], VXC_SRC=str(self.root),
                        WORK=str(self.root), SENTINELS="x/one,x/two.go")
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
  "release view") exit 0 ;;
  "run watch")
    echo "watch $3" >> "$WORK/run-events"
    [ "$3" != "${WATCH_FAIL:-}" ] ;;
  "run view")
    case "${WATCH_STATUS:-}" in
      completed) echo "${WATCH_CONCLUSION:-failure}" ;;
      pending) exit 0 ;;
      *) exit 2 ;;
    esac ;;
  "api repos/versatile-labs/acceptance/actions/runs/"*)
    id=${2##*/}
    wf=vxaccept-bench.yml
    [ "$id" != 1 ] || wf=vxaccept.yml
    branch=main
    created=2099-01-01T00:00:00Z
    case "$id-${BAD_RUN:-}" in
      1-workflow) wf=vxaccept-bench.yml ;;
      2-branch) branch=other ;;
      3-time) created=2000-01-01T00:00:00Z ;;
    esac
    echo '{"path":".github/workflows/'"$wf"'","head_branch":"'"$branch"'","created_at":"'"$created"'"}' ;;
  "run list") awk 'END {print NR}' "$WORK/dispatches" ;;
  "workflow run")
    echo "dispatch $3" >> "$WORK/run-events"
    printf '%s\\n' "$*" >> "$WORK/dispatches" ;;
  "run download") mkdir -p "${!#}"; cp "$WORK/"*.json "${!#}/" ;;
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

    def rc_fixture(self):
        scripts = self.root / "scripts/vxaccept"
        scripts.mkdir(parents=True)
        shutil.copy(HERE / "rc.sh", scripts)
        land = scripts / "data-land.sh"
        land.write_text('#!/bin/sh\necho "$*" >> "$WORK/land"\n')
        land.chmod(0o755)
        return scripts / "rc.sh"

    def test_rc_refuses_unrelated_dispatches_before_landing(self):
        script = self.rc_fixture()
        for bad in ("workflow", "branch", "time"):
            with self.subTest(bad=bad):
                self.log.write_text("")
                result = subprocess.run([script, "HEAD"], env=dict(self.env, BAD_RUN=bad, PRESETS="govet"),
                                        capture_output=True, text=True, timeout=10)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("refusing", result.stderr)
                self.assertFalse((self.root / "land").exists())
                if bad == "workflow":
                    self.assertEqual(len(self.log.read_text().splitlines()), 1)

    def test_rc_passes_controls_and_filter_only_to_benches(self):
        self.invoke(self.rc_fixture(), "HEAD", PRESETS="govet", PREFILTER_PARITY="false")
        self.assertEqual((self.root / "land").read_text(), "1 2 3\n")
        self.assertEqual((self.root / "run-events").read_text().splitlines(), [
            "dispatch vxaccept.yml", "watch 1",
            "dispatch vxaccept-bench.yml", "watch 2",
            "dispatch vxaccept-bench.yml", "watch 3",
        ])
        parity, own, preset = self.log.read_text().splitlines()
        self.assertNotIn("reuse_golangci=", parity)
        self.assertNotIn("parity_reuse_audit_pct=", parity)
        self.assertNotIn("sentinels=", parity)
        self.assertNotIn("prefilter_parity=", parity)
        for run in (own, preset):
            self.assertIn("-f sentinels=x/one,x/two.go", run)
            self.assertIn("-f prefilter_parity=false", run)
            self.assertIn("-f parity_run_id=1", run)

    def test_rc_stops_if_failed_watch_cannot_confirm_completion(self):
        script = self.rc_fixture()
        for run, status in (("1", ""), ("2", "pending")):
            with self.subTest(run=run, status=status):
                self.log.write_text("")
                result = subprocess.run(
                    [script, "HEAD"],
                    env=dict(self.env, RC_LAND="0", PRESETS="govet revive", WATCH_FAIL=run, WATCH_STATUS=status),
                    capture_output=True, text=True, timeout=10,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"could not confirm run {run} completed", result.stderr)
                self.assertEqual(len(self.log.read_text().splitlines()), int(run))

    def test_rc_continues_after_confirmed_completion_of_failed_run(self):
        output = self.invoke("rc.sh", "HEAD", RC_LAND="0", PRESETS="govet",
                             WATCH_FAIL="2", WATCH_STATUS="completed")
        self.assertIn("scripts/vxaccept/data-land.sh 1 2 3", output)

    def test_rc_stops_after_cancelled_run(self):
        script = self.rc_fixture()
        for run in ("1", "2"):
            with self.subTest(run=run):
                self.log.write_text("")
                result = subprocess.run(
                    [script, "HEAD"],
                    env=dict(self.env, PRESETS="govet revive", WATCH_FAIL=run,
                             WATCH_STATUS="completed", WATCH_CONCLUSION="cancelled"),
                    capture_output=True, text=True, timeout=10,
                )
                self.assertEqual(result.returncode, 1)
                self.assertIn(f"run {run} was cancelled; stopping before any further dispatch", result.stderr)
                self.assertEqual(len(self.log.read_text().splitlines()), int(run))
                self.assertFalse((self.root / "land").exists())

    def test_rc_rejects_invalid_parity_percent_before_dispatch(self):
        for value in ("-1", "101", "0.5", "bad"):
            result = subprocess.run([HERE / "rc.sh", "HEAD"], capture_output=True,
                                    env=dict(self.env, PARITY_REUSE_AUDIT_PCT=value, RC_LAND="0"))
            self.assertEqual(result.returncode, 2)
            self.assertEqual(self.log.read_text(), "")

    def test_rc_passes_parity_reuse_separately_from_bench(self):
        self.invoke("rc.sh", "HEAD", RC_LAND="0", PARITY_REUSE="on", PARITY_REUSE_AUDIT_PCT="0",
                    REUSE_GOLANGCI="false")
        parity, bench = self.log.read_text().splitlines()
        self.assertIn("-f reuse_golangci=on", parity)
        self.assertIn("-f parity_reuse_audit_pct=0", parity)
        self.assertIn("-f reuse_golangci=false", bench)
        self.assertNotIn("parity_reuse_audit_pct", bench)

    def test_rc_can_skip_landing(self):
        output = self.invoke("rc.sh", "HEAD", RC_LAND="0")
        self.assertIn("scripts/vxaccept/data-land.sh 1 2", output)

    def test_rerun_selects_target_and_controls_but_compares_only_target_tools_jobs(self):
        base = self.root / "base"
        (base / "timings").mkdir(parents=True)
        target = record("golangci", 1, 10, repo="x/my.repo")
        (base / "timings/1.jsonl").write_text(json.dumps(target) + "\n")
        rows = [target, dict(target, jobKind="aa"), dict(target, repo="x/one"), dict(target, tag="other"),
                dict(target, preset="govet"), dict(target, stored=True)]
        (self.root / "all-records.json").write_text(json.dumps(rows))
        (self.root / "paired-golangci.json").write_text(json.dumps(rows))
        for sentinels, env in [("x/one,x/two.go", {}), ("", {"PREFILTER_PARITY": "true"})]:
            with self.subTest(sentinels=sentinels, env=env):
                output = self.invoke("rerun.sh", base, target["repo"], SENTINELS=sentinels, **env)
                self.assertEqual(output.count("stored median"), 3)
                self.assertNotIn("new machine", output)
                command = self.log.read_text().splitlines()[-1]
                expected = sentinels or "gohugoio/hugo,spf13/cobra"
                self.assertIn(f"-f sentinels={expected}", command)
                self.assertEqual(command.count("-f prefilter_parity="), 1)
                self.assertIn("-f prefilter_parity=" + env.get("PREFILTER_PARITY", "false"), command)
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
        (self.root / "paired-golangci.json").write_text("[]")
        result = subprocess.run([HERE / "rerun.sh", self.root, "spf13/cobra"], env=self.env,
                                capture_output=True, text=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no live golangci-lint measurement for spf13/cobra", result.stderr)

    def rerun(self, records, **kwargs):
        repo = "x/target"
        run_agg(records, [repo], runs=2, out=self.root, **kwargs)
        return subprocess.run([HERE / "rerun.sh", self.root, repo, "", "vxaccept-test"], env=self.env,
                              capture_output=True, text=True, timeout=10)

    def baseline(self):
        run_agg(pair("x/target", 20, 10, runs=(1,)), ["x/target"], out=self.root)
        target = json.loads((self.root / "all-records.json").read_text())[0]
        timings = self.root / "timings"
        timings.mkdir()
        path = timings / "1.jsonl"
        path.write_text(json.dumps(target) + "\n")
        return path

    def test_rerun_uses_only_qualified_pairs_even_below_three_waves(self):
        self.baseline()
        records = pair("x/target", 20, 10, runs=(1, 2), aa=True)
        records[3]["jobId"] = "another job"
        result = self.rerun(records)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count(": OK"), 3)

    def test_rerun_refuses_failed_or_unqualified_target(self):
        self.baseline()
        for case in ("status", "findings", "parity", "vcpus", "release", "cross-tool"):
            with self.subTest(case=case):
                records = pair("x/target", 20, 10, runs=(2,))
                kwargs = {}
                if case == "status":
                    records[0]["noop"]["status"] = "failed"
                elif case == "findings":
                    kwargs["damage_findings"] = True
                elif case == "parity":
                    kwargs["parity"] = []
                elif case == "vcpus":
                    records[0]["machine"]["vcpus"] = 2
                elif case == "release":
                    records[0]["vxcCommit"] = "wrong"
                else:
                    records[1]["cold"]["findingsSha256"] = "different"
                result = self.rerun(records, **kwargs)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("no live golangci-lint measurement for x/target", result.stderr)
                self.assertNotIn(": OK", result.stdout)
                self.assertNotIn("new machine", result.stdout)

    def test_rerun_requires_positive_finite_wall_times_in_every_phase(self):
        path = self.baseline()
        for phase, value in [("cold", 0), ("edit", -1), ("noop", None), ("noop", float("inf")), ("edit", True)]:
            with self.subTest(phase=phase, value=value):
                records = pair("x/target", 20, 10, runs=(1,))
                records[0][phase]["wallS"] = value
                result = self.rerun(records)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("no live golangci-lint measurement", result.stderr)
                self.assertNotIn(": OK", result.stdout)
        stored = json.loads(path.read_text())
        stored["noop"]["wallS"] = 0
        path.write_text(json.dumps(stored))
        result = self.rerun(pair("x/target", 20, 10, runs=(1,)))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid stored", result.stderr)
        self.assertNotIn(": OK", result.stdout)

    def test_rerun_distinguishes_no_match_from_lookup_failure(self):
        path = self.baseline()
        records = pair("x/target", 20, 10, runs=(1,))
        for rec in records:
            rec["machine"]["cpuModel"] = "Unseen"
        result = self.rerun(records)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("new machine: Unseen", result.stdout)
        path.write_text('{"repo":"x/target",')
        result = self.rerun(records)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("lookup failed", result.stderr)
        self.assertNotIn("new machine", result.stdout)


if __name__ == "__main__":
    unittest.main()

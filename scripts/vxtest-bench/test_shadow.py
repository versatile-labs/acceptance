import hashlib
import json
import os
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from shadow import build_shadow

REPO = "owner/repo"
PHASE = "full-cold"


def record(rep=1, wall=10, cpu=20):
    phase = {"status": "ok", "commit": "phase-pin", "goTest": ["go", "test", "-json", "./..."],
             "wallS": wall, "cpuS": cpu, "rc": 0, "timeout": False, "oom": False, "memsrc": "cgroup",
             "cg_peak_kb": 2048, "rss_kb": 1024, "packageSetSha256": "packages", "testSetSha256": "tests"}
    return {"schema": "vxtest-bench/record/1", "tool": "go", "repo": REPO, "rep": rep, "commit": "pin",
            "goVersion": "go1.27.5", "native": "native", "imageOS": "ubuntu26", "imageVersion": "image", "harness": "harness",
            "machine": {"cpuModel": "Xeon", "vcpus": 4, "ramMiB": 16384, "kernel": "7.0-azure"},
            "phases": {PHASE: phase}}


def write_rows(path, rows):
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))


class GoTestShadow(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.records = self.root / "records"
        self.artifact = self.records / "vxtbench-r1-owner__repo"
        self.artifact.mkdir(parents=True)
        write_rows(self.artifact / "timings.jsonl", [record()])
        self.timings = self.root / "baselines/go-test/go1.27.5/vxtest-bench/timings"
        self.timings.mkdir(parents=True)

    def store(self, run, *rows):
        write_rows(self.timings / f"{run}.jsonl", rows)

    def shadow(self, *expected):
        return build_shadow(self.records, self.root, 100, {REPO: expected or (1,)}, [], None)

    def reference(self, *rows):
        self.store(9, rows[0])
        self.store(10, *rows[1:])

    def repetitions(self, phase=PHASE, *expected):
        return next(row["repetitions"] for row in self.shadow(*expected)["phases"] if row["phase"] == phase)

    def test_each_matching_field_excludes_a_different_record(self):
        self.store(9, record(1), record(2))
        cases = [
            (("schema",), "vxtest-bench/record/2"),
            (("tool",), "vx"),
            (("repo",), "owner/other"),
            (("commit",), "other-pin"),
            (("goVersion",), "go1.28.0"),
            (("native",), "other-native"),
            (("imageOS",), "other-os"),
            (("imageVersion",), "other-image"),
            (("harness",), "other-harness"),
            (("machine", "cpuModel"), "EPYC"),
            (("machine", "vcpus"), 8),
            (("machine", "ramMiB"), 8192),
            (("machine", "kernel"), "7.0-aws"),
            (("machine", "goMaxProcsEnv"), 2),
            (("phases",), {"pr-cold": record()["phases"][PHASE]}),
            (("phases", PHASE, "commit"), "other-phase-pin"),
            (("phases", PHASE, "goTest"), ["go", "test", "-short", "-json", "./..."]),
            (("phases", PHASE, "rc"), 1),
            (("phases", PHASE, "memsrc"), "none"),
            (("phases", PHASE, "timeout"), True),
            (("phases", PHASE, "oom"), True),
        ]
        for keys, value in cases:
            with self.subTest(keys=keys):
                different = record()
                parent = different
                for key in keys[:-1]:
                    parent = parent[key]
                parent[keys[-1]] = value
                self.store(8, different)
                result = self.shadow()
                self.assertEqual(result["reusablePhases"], 0)
                self.assertEqual(result["phases"][0]["repetitions"][0]["matchingJobs"], 2)

    def test_exit_code_matches_exactly_even_for_nonzero_status(self):
        failed = record()
        failed["phases"][PHASE]["rc"] = 1
        write_rows(self.artifact / "timings.jsonl", [failed])
        self.reference(failed, failed, dict(failed, rep=2), record(3))
        rep, = self.repetitions()
        self.assertTrue(rep["wouldReuse"])
        self.assertEqual(rep["matchingJobs"], 3)

    def test_duplicates_and_current_or_later_runs_do_not_supply_a_third_job(self):
        self.store(9, record(1), record(1), record(2))
        self.store(100, record(3))
        self.store(101, record(4))
        self.assertEqual(self.shadow()["phases"][0]["repetitions"][0]["matchingJobs"], 2)
        self.store(8, record(1), record(1, wall=11), record(1))
        self.assertEqual(self.shadow()["reusablePhases"], 0)
        self.store(8, record(1))
        self.assertEqual(self.shadow()["reusablePhases"], 1)

    def test_numeric_run_order_and_cross_run_threshold(self):
        self.store(9, record(1), record(2), record(3))
        rep, = self.repetitions()
        self.assertEqual((rep["matchingJobs"], rep["matchingRuns"]), (3, 1))
        self.assertEqual(rep["reasons"], {"fewer than 2 matching runs": 1})
        self.store(10, record(1))
        rep, = self.repetitions()
        self.assertTrue(rep["wouldReuse"])
        self.assertEqual((rep["matchingJobs"], rep["matchingRuns"]), (4, 2))
        self.assertEqual([job["run"] for job in rep["jobs"]], [9, 9, 9, 10])
        self.assertIsInstance(self.shadow()["run"], int)

    def test_prerequisite_must_exit_as_expected_in_stored_and_live_jobs(self):
        for name, predecessor in (("pr-warm", "pr-warm-prep"), ("rerun", "pr-warm")):
            warm = record()
            warm["phases"][name] = deepcopy(warm["phases"][PHASE])
            warm["phases"][predecessor] = deepcopy(warm["phases"][PHASE])
            for changes in ({"rc": 1}, {"timeout": True}, {"oom": True}, {"status": "skipped"}, None):
                with self.subTest(phase=name, predecessor=changes):
                    bad = deepcopy(warm)
                    if changes is None:
                        del bad["phases"][predecessor]
                    else:
                        bad["phases"][predecessor].update(changes)
                    self.reference(bad, warm, dict(warm, rep=2))
                    write_rows(self.artifact / "timings.jsonl", [warm])
                    rep, = self.repetitions(name)
                    self.assertEqual(rep["matchingJobs"], 2)
                    self.assertIn(f"unsuccessful {predecessor}", rep["reasons"])
                    self.reference(warm, warm, dict(warm, rep=2))
                    write_rows(self.artifact / "timings.jsonl", [bad])
                    rep, = self.repetitions(name)
                    self.assertEqual(rep["reasons"], {f"unsuccessful {predecessor}": 1})
                    write_rows(self.artifact / "timings.jsonl", [warm])
                    self.assertTrue(self.repetitions(name)[0]["wouldReuse"])

    def test_malformed_rows_are_skipped_and_counted_once_per_side(self):
        no_repo = record()
        del no_repo["repo"]
        no_status = record()
        del no_status["phases"][PHASE]["status"]
        bad = [None, dict(record(), phases=None), no_repo, no_status, dict(record(), goVersion="odd")]
        write_rows(self.artifact / "timings.jsonl", [record(), *bad])
        self.reference(record(), record(), record(2), *bad)
        for path in (self.artifact / "timings.jsonl", self.timings / "10.jsonl"):
            with path.open("a") as stream:
                stream.write("{malformed\n")
        result = self.shadow()
        self.assertEqual(result["malformedRows"], {"live": 6, "stored": 6})
        self.assertEqual(result["reusablePhases"], 1)

    def test_medians_ranges_and_hash_evidence_by_scenario(self):
        first, second, third = record(1, 8, 10), record(2, 10, 12), record(1, 11, 14)
        third["machine"].update(ramMiB=16500, kernel="7.1-azure", goMaxProcsEnv=4)
        first["phases"][PHASE].update(testSetSha256="changed-tests", packageSetSha256="changed-packages")
        second["phases"][PHASE]["packageSetSha256"] = None
        for row in (first, second, third):
            row["phases"][PHASE]["cg_peak_kb"] = 1024
            row["phases"]["pr-warm-prep"] = deepcopy(row["phases"][PHASE])
        self.store(8, first, second)
        self.store(9, third)
        live = [record(1, wall=9), record(2, wall=10), record(3, wall=12)]
        for row in live:
            row["phases"][PHASE]["testSetSha256"] = None
        live[0]["phases"]["pr-warm-prep"] = deepcopy(live[0]["phases"][PHASE])
        write_rows(self.artifact / "timings.jsonl", live)
        result = self.shadow(1, 2, 3)
        cold = result["scenarios"][PHASE]
        self.assertEqual((cold["reusablePhases"], cold["comparedRepetitions"]), (1, 3))
        self.assertEqual((cold["medianWallRatio"], cold["wallWithinFivePercent"]), (1, 1 / 3))
        self.assertAlmostEqual(cold["wallP10"], 0.92)
        self.assertAlmostEqual(cold["wallP90"], 1.16)
        self.assertEqual((cold["medianCpuRatio"], cold["medianMemoryRatio"]), (20 / 12, 2))
        self.assertEqual(cold["hashes"], {"package": {"missing": 3, "mismatch": 3, "storedDisagreement": 3},
                                          "outcome": {"missing": 3, "mismatch": 0, "storedDisagreement": 3}})
        self.assertEqual(result["scenarios"]["pr-warm-prep"]["comparedRepetitions"], 1)
        rep = self.repetitions(PHASE, 1, 2, 3)[0]
        self.assertEqual(rep["timing"]["wallS"], {"live": 9, "storedMedian": 10, "ratio": 0.9,
                                                 "ratioRange": [0.8, 1.1], "inRange": True})

    def test_all_planned_repetitions_must_have_a_reference(self):
        live = record()
        live["phases"]["pr-warm-prep"] = deepcopy(live["phases"][PHASE])
        skipped = record(2)
        skipped["phases"][PHASE] = {"status": "skipped"}
        other_machine = record(3)
        other_machine["machine"]["cpuModel"] = "EPYC"
        write_rows(self.artifact / "timings.jsonl", [live, skipped, other_machine])
        self.reference(live, live, dict(live, rep=2))
        result = self.shadow(1, 2, 3, 4)
        cold = result["scenarios"][PHASE]
        prep = result["scenarios"]["pr-warm-prep"]
        self.assertEqual((result["totalPhases"], result["reusablePhases"]), (5, 0))
        self.assertEqual((cold["comparedRepetitions"], cold["plannedRepetitions"]), (1, 4))
        self.assertEqual((prep["comparedRepetitions"], prep["plannedRepetitions"]), (1, 4))
        reps = self.repetitions(PHASE, 1, 2, 3, 4)
        self.assertEqual([rep["wouldReuse"] for rep in reps], [True, False, False, False])
        self.assertEqual(reps[1]["reasons"], {"skipped phase": 1})
        self.assertEqual(reps[2]["reasons"]["machine"], 3)
        self.assertEqual(reps[3]["reasons"], {"missing live job": 1})

    def aggregate_args(self):
        plan = self.root / "plan.json"
        plan.write_text(json.dumps({"matrix": {"include": [{"r": REPO, "rep": 1, "c": "pin"}]}, "reps": 1}))
        cells = [{"repo": REPO, "scenario": PHASE, "tag": "t", "tool": tool, "status": "ok",
                  "wall": wall, "cpu": 20, "cg_peak_kb": 2048, "rss_kb": 1024,
                  "timeout": False, "oom": False, "stderr_tail": ""}
                 for tool, wall in (("go", 10), ("vx", 11))]
        write_rows(self.artifact / "cells.jsonl", cells)
        return ["--records", str(self.records), "--plan", str(plan), "--out", str(self.root / "out"),
                "--run-url", "https://example/runs/10", "--build", '{"go_version":"go1.27.5"}']

    def assert_original_outputs(self):
        out = self.root / "out"
        report, section = (out / "report.md").read_bytes().split(b"\n## go test reuse shadow\n")
        self.assertEqual(hashlib.sha256(report).hexdigest(),
                         "ae6eb86ebe74a3e30b2c064bdf7aefadbd9f509cfe05f5eb0114878e0dd6801e")
        self.assertEqual(hashlib.sha256((out / "results.json").read_bytes()).hexdigest(),
                         "d2f5f02447815c8e57b9b05803b2f7d45b64df7f3c0e9641ff4a82dd6faf0963")
        return section

    def aggregate(self, *extra, script=None, run_id="100"):
        script = script or Path(__file__).with_name("aggregate.py")
        subprocess.run([sys.executable, "-I", str(script), *self.aggregate_args(),
                        "--baseline-root", str(self.root), *extra],
                       env=dict(os.environ, GITHUB_RUN_ID=run_id), check=True, capture_output=True)
        return self.root / "out" / "go-test-shadow.json"

    def test_aggregate_appends_shadow_and_preserves_existing_report_bytes(self):
        self.reference(record(1, wall=12), record(1, wall=12), record(2, wall=12))
        result = json.loads(self.aggregate("--run-id", "100", run_id="").read_text())
        section = self.assert_original_outputs()
        self.assertIn(b"| full-cold | 1/1 | 1/1 | 0.83 | 0.83 / 0.83 | 0% | 1.00 | 1.00 | 1/1 |", section)
        self.assertEqual(result["scenarios"][PHASE]["verdictFlips"], 1)
        self.assertEqual(result["phases"][0]["verdict"],
                         {"live": "loss", "withReference": "win", "flipped": True,
                          "liveRatio": 11 / 10, "referenceRatio": 11 / 12})
        self.assertEqual(result["scenarios"]["pr-warm-prep"]["verdictsCompared"], 0)

    def test_run_id_and_shadow_import_failures_leave_live_report_available(self):
        empty = json.loads(self.aggregate(run_id="").read_text())
        self.assertIsNone(empty["run"])
        self.assertEqual(empty["reusablePhases"], 0)
        self.assert_original_outputs()

        invalid = json.loads(self.aggregate("--run-id", "invalid").read_text())
        self.assertIn("ValueError", invalid["error"])
        self.assert_original_outputs()

        script = self.root / "aggregate.py"
        script.write_bytes(Path(__file__).with_name("aggregate.py").read_bytes())
        (self.root / "shadow.py").write_text("raise ImportError('fixture')\n")
        failure = json.loads(self.aggregate(script=script).read_text())
        self.assertEqual(failure["error"], "ImportError: fixture")
        self.assert_original_outputs()

    def test_shadow_artifact_write_failure_leaves_live_report_available(self):
        (self.root / "out" / "go-test-shadow.json").mkdir(parents=True)
        self.aggregate()
        self.assertIn(b"Could not write go-test-shadow.json", self.assert_original_outputs())

    def test_shadow_checkout_allows_failure(self):
        workflow = Path(__file__).resolve().parents[2] / ".github/workflows/vxtest-bench.yml"
        checkout = workflow.read_text().split("path: shadow-baselines")[0].rsplit("- uses: actions/checkout@v4", 1)[1]
        self.assertIn("continue-on-error: true", checkout)

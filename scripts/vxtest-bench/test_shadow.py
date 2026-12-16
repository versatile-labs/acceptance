import hashlib
import json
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
             "wallS": wall, "cpuS": cpu, "packageSetSha256": "packages", "testSetSha256": "tests"}
    return {"schema": "vxtest-bench/record/1", "tool": "go", "repo": REPO, "rep": rep, "commit": "pin",
            "goVersion": "go1.27.3", "native": "native", "imageVersion": "image", "harness": "harness",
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
        self.timings = self.root / "baselines/go-test/go1.27.3/vxtest-bench/timings"
        self.timings.mkdir(parents=True)

    def store(self, run, *rows):
        write_rows(self.timings / f"{run}.jsonl", rows)

    def shadow(self):
        return build_shadow(self.records, self.root, 10, [REPO])

    def test_each_matching_field_excludes_a_different_record(self):
        self.store(9, record(1), record(2))
        cases = [
            (("schema",), "vxtest-bench/record/2"),
            (("tool",), "vx"),
            (("repo",), "owner/other"),
            (("commit",), "other-pin"),
            (("goVersion",), "go1.28.0"),
            (("native",), "other-native"),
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

    def test_duplicates_and_current_or_later_runs_do_not_supply_a_third_job(self):
        self.store(9, record(1), record(1), record(2))
        self.store(10, record(3))
        self.store(11, record(4))
        self.assertEqual(self.shadow()["phases"][0]["repetitions"][0]["matchingJobs"], 2)
        self.store(8, record(1), record(1, wall=11))
        self.assertEqual(self.shadow()["reusablePhases"], 0)
        self.store(8, record(1))
        self.assertEqual(self.shadow()["reusablePhases"], 1)

    def test_per_phase_medians_ranges_and_hash_mismatches(self):
        first, second, third = record(1, 8, 10), record(2, 9, 12), record(1, 11, 14)
        third["machine"].update(ramMiB=16500, kernel="7.1-azure", goMaxProcsEnv=4)
        first["phases"][PHASE]["testSetSha256"] = "changed-tests"
        second["phases"][PHASE]["packageSetSha256"] = None
        self.store(8, first, second)
        self.store(9, third)
        result = self.shadow()
        self.assertEqual((result["reusablePhases"], result["totalPhases"], result["outcomeHashMismatches"]), (1, 1, 1))
        rep = result["phases"][0]["repetitions"][0]
        self.assertEqual(rep["timing"]["wallS"], {"live": 10, "storedMedian": 9, "ratio": 10 / 9,
                                                 "ratioRange": [8 / 9, 11 / 9], "inRange": True})
        self.assertEqual(rep["timing"]["cpuS"]["ratio"], 20 / 12)
        self.assertFalse(rep["timing"]["cpuS"]["inRange"])
        self.assertEqual(rep["hashes"], {"packageSetSha256": "missing", "testSetSha256": "mismatch"})
        self.assertEqual(result["medianWallRatio"], 10 / 9)

    def test_repetitions_match_independently_and_preparation_is_included(self):
        live = record()
        live["phases"]["pr-warm-prep"] = deepcopy(live["phases"][PHASE])
        live["phases"]["rerun"] = {"status": "skipped"}
        other_machine = record(2)
        other_machine["machine"]["cpuModel"] = "EPYC"
        write_rows(self.artifact / "timings.jsonl", [live, other_machine])
        rows = [deepcopy(live) for _ in range(3)]
        for rep, row in enumerate(rows, 1):
            row["rep"] = rep
        self.store(9, *rows)
        result = self.shadow()
        self.assertEqual((result["totalPhases"], result["reusablePhases"]), (2, 1))
        cold, prep = result["phases"]
        self.assertEqual([rep["wouldReuse"] for rep in cold["repetitions"]], [True, False])
        self.assertEqual(prep["phase"], "pr-warm-prep")
        self.assertTrue(prep["wouldReuse"])

    def aggregate_args(self):
        plan = self.root / "plan.json"
        plan.write_text(json.dumps({"matrix": {"include": [{"r": REPO, "rep": 1, "c": "pin"}]}, "reps": 1}))
        cells = [{"repo": REPO, "scenario": PHASE, "tag": "t", "tool": tool, "status": "ok",
                  "wall": wall, "cpu": 20, "cg_peak_kb": 2048, "rss_kb": 1024,
                  "timeout": False, "oom": False, "stderr_tail": ""}
                 for tool, wall in (("go", 10), ("vx", 11))]
        write_rows(self.artifact / "cells.jsonl", cells)
        return ["--records", str(self.records), "--plan", str(plan), "--out", str(self.root / "out"),
                "--run-url", "https://example/runs/10", "--build", '{"go_version":"go1.27.3"}']

    def test_aggregate_appends_shadow_and_preserves_existing_report_bytes(self):
        self.store(9, record(1), record(2), record(3))
        script = Path(__file__).with_name("aggregate.py")
        subprocess.run([sys.executable, "-I", str(script), *self.aggregate_args(), "--run-id", "10",
                        "--baseline-root", str(self.root)], check=True, capture_output=True)
        out = self.root / "out"
        report, section = (out / "report.md").read_bytes().split(b"\n## go test reuse shadow\n")
        self.assertEqual(hashlib.sha256(report).hexdigest(),
                         "9772ef507c6ad9b43446270026ed36b691804d8b0d775b2768212f4f1666ea3f")
        self.assertEqual(hashlib.sha256((out / "results.json").read_bytes()).hexdigest(),
                         "38bd2735fb2b22e1b0266098d79f3f146d1548fe4556abc14067432d0944a6fa")
        self.assertIn(b"go test reuse shadow: 1 of 1 phases would reuse; 0 outcome-hash mismatches; ratio median 1.00x",
                      section)
        self.assertEqual(json.loads((out / "go-test-shadow.json").read_text()), self.shadow())

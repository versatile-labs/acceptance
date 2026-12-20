import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from records import HARNESS_FILES, harness_hash, main, records, set_hash, test_hashes
from baseline_lookup import machine_key


class TimingRecords(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.out = Path(scratch.name)
        (self.out / "raw").mkdir()

    def raw(self, label, events):
        path = self.out / "raw" / f"{label}.out.gz"
        with gzip.open(path, "wt") as stream:
            stream.write("plain output\n{bad json\n")
            for event in events:
                stream.write(json.dumps(event) + "\n")
        return path

    def test_writes_one_line_per_side_and_keeps_phase_timings_and_workload(self):
        meta = {"repo": "spf13/cobra", "pin": "pinned", "rep": 2, "child": "child", "parent": "parent"}
        (self.out / "meta.json").write_text(json.dumps(meta))
        full = ["go", "test", "-count=1", "-short", "-json", "./..."]
        normal = ["go", "test", "-short", "-json", "./..."]
        vx_all = ["/bench/vxbin/vxtest", "--all", "--", "-short", "-json"]
        vx_since = ["/bench/vxbin/vxtest", "--trace", "/bench/raw/trace-pr-warm.json",
                    "--since", "parent", "--", "-short", "-json"]
        cells = [
            dict(scenario="full-cold", tool="go", tag="t", argv=full),
            dict(scenario="pr-warm", tool="go", tag="p", argv=normal),
            dict(scenario="pr-warm", tool="vx", tag="p", argv=vx_all),
            dict(scenario="pr-warm", tool="vx", tag="t", argv=vx_since),
        ]
        for cell in cells:
            cell.update(status="ok", wall=1.23, cpu=4.56, rc=0, timeout=False, oom=False,
                        cg_peak_kb=2048, rss_kb=1024, memsrc="cgroup")
        cells[0].update(cg_peak_kb=0, memsrc="none")
        cells.append(dict(scenario="rerun", tool="vx", status="skipped", reason="job budget"))
        (self.out / "cells.jsonl").write_text("".join(json.dumps(cell) + "\n" for cell in cells))
        self.raw("full-cold-go.t", [
            {"Package": "pkg-a", "Test": "TestPass123456", "Action": "pass"},
            {"Package": "pkg-b", "Action": "start"},
        ])
        self.raw("pr-warm-go.p", [])
        machine = {"cpuModel": "Xeon", "vcpus": 4, "ramMiB": 16_000,
                   "kernel": "7.0-azure", "goMaxProcsEnv": 4}
        env = {"ImageOS": "ubuntu26", "ImageVersion": "20261216.1", "VXC_SHA": "vxc-sha",
               "GITHUB_SHA": "acceptance-sha", "GITHUB_RUN_ATTEMPT": "2"}
        with patch("records.this_machine", return_value=machine), patch("records.fingerprint", return_value="native"), \
                patch.dict("os.environ", env):
            main(self.out, "go1.27.5")
        go, vx = [json.loads(line) for line in (self.out / "timings.jsonl").read_text().splitlines()]
        for row, tool in ((go, "go"), (vx, "vx")):
            self.assertEqual(row["schema"], "vxtest-bench/record/1")
            self.assertEqual((row["repo"], row["commit"], row["rep"], row["tool"]), ("spf13/cobra", "pinned", 2, tool))
            self.assertEqual(row["goVersion"], "go1.27.5")
            self.assertEqual(row["harness"], harness_hash())
            self.assertEqual(row["acceptanceCommit"], "acceptance-sha")
            self.assertEqual(row["native"], "native")
            self.assertEqual((row["imageOS"], row["imageVersion"], row["runAttempt"]), ("ubuntu26", "20261216.1", "2"))
            self.assertEqual(machine_key(row["machine"]),
                             {"cpuModel": "Xeon", "vcpus": 4, "ramGiB": 16, "cloud": "azure", "gomaxprocs": 4})
        cold = go["phases"]["full-cold"]
        self.assertEqual((cold["commit"], cold["goTest"], cold["wallS"], cold["cpuS"]), ("pinned", full, 1.23, 4.56))
        self.assertEqual((cold["cg_peak_kb"], cold["rss_kb"], cold["memsrc"]), (0, 1024, "none"))
        self.assertNotIn("vxTest", cold)
        self.assertEqual(cold["packageSetSha256"], set_hash({"pkg-a", "pkg-b"}))
        self.assertEqual(cold["testSetSha256"], set_hash({("pkg-a", "TestPassN", "pass")}))
        prep = go["phases"]["pr-warm-prep"]
        self.assertEqual((prep["commit"], prep["goTest"], prep["testSetSha256"]), ("parent", normal, set_hash(set())))
        self.assertEqual(vx["phases"]["pr-warm-prep"]["vxTest"], vx_all)
        warm = vx["phases"]["pr-warm"]
        self.assertEqual((warm["commit"], warm["since"], warm["vxTest"]), ("child", "parent", vx_since))
        self.assertEqual((warm["cg_peak_kb"], warm["rss_kb"], warm["memsrc"]), (2048, 1024, "cgroup"))
        self.assertNotIn("goTest", warm)
        self.assertIsNone(warm["packageSetSha256"])
        self.assertIsNone(warm["testSetSha256"])
        self.assertEqual(vx["vxcCommit"], "vxc-sha")
        self.assertEqual(vx["phases"]["rerun"], {"status": "skipped", "reason": "job budget"})

    def test_harness_is_independent_of_github_sha(self):
        meta = {"repo": "spf13/cobra", "pin": "pinned", "rep": 2}
        (self.out / "meta.json").write_text(json.dumps(meta))
        (self.out / "cells.jsonl").touch()
        with patch("records.this_machine"), patch("records.fingerprint"), patch.dict("os.environ", clear=True):
            local, _ = records(self.out, "go1.27.5")
            with patch.dict("os.environ", {"GITHUB_SHA": "new-acceptance-tip"}):
                ci, _ = records(self.out, "go1.27.5")
        self.assertEqual(local["harness"], ci["harness"])
        self.assertIsNone(local["acceptanceCommit"])
        self.assertEqual(ci["acceptanceCommit"], "new-acceptance-tip")

    def test_harness_tracks_each_measurement_file(self):
        for name in HARNESS_FILES:
            (self.out / name).write_text(name)
        original = harness_hash(self.out)
        self.assertEqual(len(original), 64)
        for name in ("cell.sh", "cgrun.sh", "plan.sh", "records.py"):
            with self.subTest(name=name):
                (self.out / name).write_text("changed")
                self.assertNotEqual(harness_hash(self.out), original)
                (self.out / name).write_text(name)
        (self.out / "data.json").write_text("new measurements")
        self.assertEqual(harness_hash(self.out), original)

    def test_hashes_normalize_long_numeric_test_tokens(self):
        event = {"Package": "pkg", "Test": "TestA/123456/key9999999/12345", "Action": "pass"}
        first = test_hashes(self.raw("first", [event]))
        self.assertEqual(first[1], set_hash({("pkg", "TestA/N/keyN/12345", "pass")}))
        self.assertEqual(first, test_hashes(self.raw("second", [dict(event, Test="TestA/987654/key123456/12345")])))
        self.assertNotEqual(first, test_hashes(self.raw("third", [dict(event, Test="TestA/987654/key123456/54321")])))

    def test_hashes_ignore_order_and_duplicates_and_distinguish_outcomes(self):
        first = {"Package": "pkg", "Test": "TestA", "Action": "pass"}
        second = {"Package": "pkg", "Test": "TestB", "Action": "fail"}
        one = test_hashes(self.raw("one", [first, second]))
        two = test_hashes(self.raw("two", [second, first, first, {"Package": "pkg", "Test": "TestC", "Action": "skip"}]))
        self.assertEqual(one, two)
        changed = test_hashes(self.raw("changed", [first, dict(second, Action="pass")]))
        self.assertEqual(one[0], changed[0])
        self.assertNotEqual(one[1], changed[1])
        self.assertEqual(len(one[1]), 64)

    def test_hashes_include_package_outcomes(self):
        test = {"Package": "pkg", "Test": "TestA", "Action": "pass"}
        hashes = set()
        for action in ("pass", "fail", "skip"):
            with self.subTest(action=action):
                packages, outcomes = test_hashes(self.raw(action, [test, {"Package": "pkg", "Action": action}]))
                self.assertEqual(packages, set_hash({"pkg"}))
                self.assertEqual(outcomes, set_hash({("pkg", "TestA", "pass"), ("pkg", "", action)}))
                hashes.add(outcomes)
        self.assertEqual(len(hashes), 3)

    def test_hashes_ignore_events_with_non_string_package_or_test(self):
        valid = {"Package": "pkg", "Action": "fail"}
        odd = [{"Package": ["bad"], "Action": "pass"},
               {"Package": 123, "Action": "pass"},
               {"Package": "other", "Test": {"bad": True}, "Action": "fail"},
               {"Package": "other", "Test": None, "Action": "skip"}]
        self.assertEqual(test_hashes(self.raw("odd", odd + [valid])),
                         (set_hash({"pkg"}), set_hash({("pkg", "", "fail")})))


if __name__ == "__main__":
    unittest.main()

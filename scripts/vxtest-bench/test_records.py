import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from records import main, set_hash, test_hashes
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
        cells = [
            dict(scenario="full-cold", tool="go", tag="t"),
            dict(scenario="pr-warm", tool="go", tag="p"),
            dict(scenario="pr-warm", tool="vx", tag="t"),
        ]
        for cell in cells:
            cell.update(status="ok", wall=1.23, cpu=4.56, rc=0, timeout=False, oom=False)
        cells.append(dict(scenario="rerun", tool="vx", status="skipped", reason="job budget"))
        (self.out / "cells.jsonl").write_text("".join(json.dumps(cell) + "\n" for cell in cells))
        self.raw("full-cold-go.t", [
            {"Package": "pkg-a", "Test": "TestPass123456", "Action": "pass"},
            {"Package": "pkg-b", "Action": "start"},
        ])
        self.raw("pr-warm-go.p", [])
        machine = {"cpuModel": "Xeon", "vcpus": 4, "ramMiB": 16_000,
                   "kernel": "7.0-azure", "goMaxProcsEnv": 4}
        env = {"ImageOS": "ubuntu26", "ImageVersion": "20261216.1", "VXC_SHA": "vxc-sha", "GITHUB_RUN_ATTEMPT": "2"}
        full = ["go", "test", "-count=1", "-short", "-json", "./..."]
        normal = ["go", "test", "-short", "-json", "./..."]
        with patch("records.this_machine", return_value=machine), patch("records.fingerprint", return_value="native"), \
                patch.dict("os.environ", env):
            main(self.out, "go1.27.3", json.dumps(full), json.dumps(normal))
        go, vx = [json.loads(line) for line in (self.out / "timings.jsonl").read_text().splitlines()]
        for row, tool in ((go, "go"), (vx, "vx")):
            self.assertEqual(row["schema"], "vxtest-bench/record/1")
            self.assertEqual((row["repo"], row["commit"], row["rep"], row["tool"]), ("spf13/cobra", "pinned", 2, tool))
            self.assertEqual(row["goVersion"], "go1.27.3")
            self.assertEqual(row["native"], "native")
            self.assertEqual((row["imageOS"], row["imageVersion"], row["runAttempt"]), ("ubuntu26", "20261216.1", "2"))
            self.assertEqual(machine_key(row["machine"]),
                             {"cpuModel": "Xeon", "vcpus": 4, "ramGiB": 16, "cloud": "azure", "gomaxprocs": 4})
        cold = go["phases"]["full-cold"]
        self.assertEqual((cold["commit"], cold["goTest"], cold["wallS"], cold["cpuS"]), ("pinned", full, 1.23, 4.56))
        self.assertEqual(cold["packageSetSha256"], set_hash({"pkg-a", "pkg-b"}))
        self.assertEqual(cold["testSetSha256"], set_hash({("pkg-a", "TestPass123456", "pass")}))
        prep = go["phases"]["pr-warm-prep"]
        self.assertEqual((prep["commit"], prep["goTest"], prep["testSetSha256"]), ("parent", normal, set_hash(set())))
        warm = vx["phases"]["pr-warm"]
        self.assertEqual((warm["commit"], warm["since"], warm["goTest"]), ("child", "parent", normal))
        self.assertIsNone(warm["packageSetSha256"])
        self.assertIsNone(warm["testSetSha256"])
        self.assertEqual(vx["vxcCommit"], "vxc-sha")
        self.assertEqual(vx["phases"]["rerun"], {"status": "skipped", "reason": "job budget"})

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


if __name__ == "__main__":
    unittest.main()

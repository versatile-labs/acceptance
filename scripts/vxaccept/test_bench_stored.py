import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bench_stored as bs  # noqa: E402
from test_baseline import EPYC, XEON, record  # noqa: E402

GO = "go version go1.27.3 linux/amd64"


def stored(rows):
    return [dict(r, runnerGoVersion=GO, goVersion=GO, memSource="cgroup-user",
                 runUrl=f"https://example/runs/{r['run']}") for r in rows]


class StoredReuse(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        base = self.root / "baselines" / "golangci-lint-v2.15.0" / "go1.27.3" / "top100-2026-11-28" / "timings"
        base.mkdir(parents=True)
        lines = stored([record("golangci", i, w) for i, w in ((1, 10.0), (2, 11.0), (3, 12.0))])
        lines += stored([record("golangci", 9, 30.0, machine=XEON)])
        (base / "111.jsonl").write_text("".join(json.dumps(r) + "\n" for r in lines))
        self.machine = self.root / "machine.json"
        self.machine.write_text(json.dumps(EPYC))
        self.out = self.root / "out"
        (self.out / "vxc-main").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = bs.main([str(a) for a in argv])
        return code, buf.getvalue()

    def check(self, machine=None, sha="g" * 64):
        m = self.root / "m.json"
        m.write_text(json.dumps(machine or EPYC))
        return self.run_cli("check", self.root, "spf13/cobra", "--golangci-sha", sha, "--go", GO, "--machine", m)

    def vxc(self, **extra):
        r = dict(stored([record("vxc", 1, 2.0)])[0], jobId="job-1", **extra)
        f = self.out / "vxc-main" / "record.json"
        f.write_text(json.dumps(r))
        return f

    def test_check_needs_three_lines_of_this_machine_binary_and_go(self):
        code, out = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["n"], 3)
        self.assertEqual(self.check(machine=XEON)[0], 3)
        self.assertEqual(self.check(sha="h" * 64)[0], 3)

    def test_confirm_and_report_keep_stored_references_apart(self):
        ref = self.root / "ref.json"
        ref.write_text(self.check()[1])
        code, _ = self.run_cli("confirm", self.root, ref, self.vxc(), self.out)
        self.assertEqual(code, 0)
        s = json.loads((self.out / "golangci-stored" / "stored.json").read_text())
        self.assertEqual((s["status"], s["jobId"], s["vxcRecord"]), ("ok", "job-1", "vxc-main/record.json"))
        (self.out / "bench-report.md").write_text("# report\n")
        self.run_cli("report", self.out, self.out)
        rep = json.loads((self.out / "bench-stored.json").read_text())["repos"][0]
        self.assertEqual((rep["repo"], rep["waves"], rep["cold"]["speedup"]), ("spf13/cobra", 1, 5.5))
        self.assertFalse(rep["cold"]["withinMargin"])
        self.assertIn("not same-job pairs", (self.out / "bench-report.md").read_text())

    def test_each_wave_is_compared_with_its_own_machine(self):
        base = next(self.root.glob("baselines/*/*/*/timings"))
        xeon = stored([record("golangci", i, 30.0, machine=XEON) for i in (7, 8)])
        with open(base / "111.jsonl", "a") as f:
            f.write("".join(json.dumps(r) + "\n" for r in xeon))
        for wave, machine, wall in ((1, EPYC, 2.0), (2, XEON, 10.0)):
            out = self.root / f"job{wave}"
            (out / "vxc-main").mkdir(parents=True)
            r = dict(stored([record("vxc", wave, wall, machine=machine)])[0], jobId=f"job-{wave}")
            (out / "vxc-main" / "record.json").write_text(json.dumps(r))
            ref = self.root / f"ref{wave}.json"
            ref.write_text(self.check(machine=machine)[1])
            self.assertEqual(self.run_cli("confirm", self.root, ref, out / "vxc-main" / "record.json", out)[0], 0)
        self.run_cli("report", self.root, self.root)
        cold = json.loads((self.root / "bench-stored.json").read_text())["repos"][0]["cold"]
        self.assertEqual(sorted(w["machine"] for w in cold["waves"]), sorted([EPYC["cpuModel"], XEON["cpuModel"]]))
        self.assertEqual((cold["speedupRange"], cold["speedup"]), ([3.0, 5.5], 4.25))

    def test_confirm_refuses_another_workload_or_go(self):
        ref = self.root / "ref.json"
        ref.write_text(self.check()[1])
        f = self.vxc()
        r = json.loads(f.read_text())
        r["prep"]["workloadSha256"] = "other"
        f.write_text(json.dumps(r))
        self.assertEqual(self.run_cli("confirm", self.root, ref, f, self.out)[0], 3)
        self.vxc(goVersion="go version go1.28.0 linux/amd64")
        self.assertEqual(self.run_cli("confirm", self.root, ref, self.out / "vxc-main" / "record.json", self.out)[0], 3)
        self.run_cli("report", self.out, self.out)
        rep = json.loads((self.out / "bench-stored.json").read_text())["repos"][0]
        self.assertNotIn("cold", rep)
        self.assertTrue(rep["problems"])


if __name__ == "__main__":
    unittest.main()

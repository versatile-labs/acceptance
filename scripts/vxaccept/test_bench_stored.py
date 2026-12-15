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
SHA = "a" * 64


def measured(r, findings=3, sha=SHA, delegated=False):
    r = dict(r, runnerGoVersion=GO, goVersion=GO, memSource="cgroup-user", runUrl=f"https://example/runs/{r['run']}",
             editNoopFindingsMatch=True, workloadProblem="", releaseProblem="", peerTraceProblems={}, findingsProblems={})
    for p in ("cold", "edit", "noop"):
        r[p] = dict(r[p], exit=1 if findings else 0, jsonValid=True, findingsFingerprintVersion=1, findingsSha256=sha,
                    findings=findings, formatterFindings=0, totalFindings=findings, byLinter={"errcheck": findings},
                    peerExecs=1 if delegated else 0, peerLintRuns=1 if delegated else 0, delegated=delegated)
    return r


class StoredReuse(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.base = self.root / "baselines" / "golangci-lint-v2.15.0" / "go1.27.3" / "top100-2026-11-28" / "timings"
        self.base.mkdir(parents=True)
        lines = [measured(record("golangci", i, w)) for i, w in ((1, 10.0), (2, 11.0), (3, 12.0))]
        lines += [measured(record("golangci", 9, 30.0, machine=XEON))]
        self.store(lines)
        self.plan = self.root / "plan.json"
        self.plan.write_text(json.dumps({"repos": [{"repo": "spf13/cobra", "commit": "abc"}]}))
        self.jobs = []

    def tearDown(self):
        self.tmp.cleanup()

    def store(self, lines):
        with open(self.base / "111.jsonl", "a") as f:
            f.write("".join(json.dumps(r) + "\n" for r in lines))

    def run_cli(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = bs.main([str(a) for a in argv])
        return code, buf.getvalue()

    def check(self, machine=None, sha="g" * 64):
        m = self.root / "m.json"
        m.write_text(json.dumps(machine or EPYC))
        return self.run_cli("check", self.root, "spf13/cobra", "--golangci-sha", sha, "--go", GO, "--machine", m)

    def job(self, wave=1, machine=EPYC, wall=2.0, **kw):
        out = self.root / f"job{wave}"
        (out / "vxc-main").mkdir(parents=True)
        r = dict(measured(record("vxc", wave, wall, machine=machine), **kw), jobId=f"job-{wave}")
        (out / "vxc-main" / "record.json").write_text(json.dumps(r))
        ref = self.root / f"ref{wave}.json"
        ref.write_text(self.check(machine=machine)[1])
        self.run_cli("confirm", self.root, ref, out / "vxc-main" / "record.json", out)
        self.jobs.append(r)
        return out

    def report(self):
        (self.root / "all-records.json").write_text(json.dumps(self.jobs))
        (self.root / "bench-report.md").write_text("# report\n")
        self.run_cli("report", self.root, self.root, "--plan", self.plan, "--preset", "staticcheck")
        return json.loads((self.root / "bench-stored.json").read_text())["repos"][0]

    def test_check_needs_three_lines_of_this_machine_binary_and_go(self):
        code, out = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["n"], 3)
        self.assertEqual(self.check(machine=XEON)[0], 3)
        self.assertEqual(self.check(sha="h" * 64)[0], 3)

    def test_a_clean_wave_is_reported_apart_from_pairs(self):
        out = self.job()
        s = json.loads((out / "golangci-stored" / "stored.json").read_text())
        self.assertEqual((s["status"], s["jobId"]), ("ok", "job-1"))
        rep = self.report()
        self.assertEqual((rep["waves"], rep["cold"]["speedup"], rep["problems"]), (1, 5.5, []))
        self.assertFalse(rep["cold"]["withinMargin"])
        self.assertIn("not same-job pairs", (self.root / "bench-report.md").read_text())

    def test_each_wave_is_compared_with_its_own_machine(self):
        self.store([measured(record("golangci", i, 30.0, machine=XEON)) for i in (7, 8)])
        self.job(1, EPYC, 2.0)
        self.job(2, XEON, 10.0)
        cold = self.report()["cold"]
        self.assertEqual(sorted(w["machine"] for w in cold["waves"]), sorted([EPYC["cpuModel"], XEON["cpuModel"]]))
        self.assertEqual((cold["speedupRange"], cold["speedup"]), ([3.0, 5.5], 4.25))

    def test_a_delegating_vxc_gets_no_speedup(self):
        self.job(delegated=True)
        rep = self.report()
        self.assertNotIn("cold", rep)
        self.assertTrue(any("did not run natively" in p for p in rep["problems"]))

    def test_vxc_that_finds_something_else_gets_no_speedup(self):
        self.job(findings=0, sha="b" * 64)
        rep = self.report()
        self.assertNotIn("cold", rep)
        self.assertTrue(any("differ from the stored golangci-lint findings" in p for p in rep["problems"]))

    def test_typecheck_diagnostics_fail_the_aggregate_check(self):
        out = self.job()
        self.jobs[-1]["cold"]["byLinter"] = {"typecheck": 3}
        rep = self.report()
        self.assertNotIn("cold", rep)
        self.assertTrue(any("typecheck" in p for p in rep["problems"]))
        self.assertTrue(out.exists())

    def test_another_workload_or_go_is_a_mismatch(self):
        out = self.job()
        f = out / "vxc-main" / "record.json"
        r = json.loads(f.read_text())
        r["prep"]["workloadSha256"] = "other"
        r["goVersion"] = "go version go1.28.0 linux/amd64"
        f.write_text(json.dumps(r))
        self.run_cli("confirm", self.root, self.root / "ref1.json", f, out)
        s = json.loads((out / "golangci-stored" / "stored.json").read_text())
        self.assertEqual(s["status"], "mismatch")
        self.assertEqual(len(s["problems"]), 2)
        self.assertNotIn("cold", self.report())


if __name__ == "__main__":
    unittest.main()

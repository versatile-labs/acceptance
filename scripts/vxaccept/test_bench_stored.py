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
    r = dict(r, configVersion="2", prep=dict(r["prep"], editFile="main.go"), runnerGoVersion=GO, goVersion=GO,
             memSource="cgroup-user", runUrl=f"https://example/runs/{r['run']}",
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
        self.plan.write_text(json.dumps({"runs": 5, "repos": [{"repo": "spf13/cobra", "commit": "abc"}]}))
        self.parity = self.root / "parity.json"
        self.parity.write_text(json.dumps({"repos": [{"repo": "spf13/cobra", "path": "vxc-readthrough",
                                                       "verdict": "identical", "commit": "abc"}]}))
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

    def check(self, machine=None, sha="g" * 64, **changes):
        rec = measured(record("vxc", 1, 2, machine=machine or EPYC, golangciSha256=sha))
        rec.update(changes)
        path = self.root / "prepared.json"
        path.write_text(json.dumps(rec))
        return self.run_cli("check", self.root, "--record", path)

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
        self.run_cli("report", self.root, self.root, "--plan", self.plan, "--root", self.root, "--parity", self.parity)
        return json.loads((self.root / "bench-stored.json").read_text())["repos"][0]

    def test_check_needs_three_lines_of_this_machine_binary_and_go(self):
        code, out = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["n"], 3)
        self.assertEqual(self.check(machine=XEON)[0], 3)
        self.assertEqual(self.check(sha="h" * 64)[0], 3)

    def test_check_selects_the_full_prepared_workload(self):
        other = measured(record("golangci", 4, 42, commit="other"))
        self.store([other])
        self.assertEqual(json.loads(self.check()[1])["n"], 3)
        for field in ("commit", "dir", "config", "configVersion", "env", "goVersion", "memSource", "preset"):
            with self.subTest(field=field):
                self.assertEqual(self.check(**{field: "other"})[0], 3)
        for field in ("configSha256", "workloadSha256", "editFile", "editSha256"):
            with self.subTest(field=field):
                self.assertEqual(self.check(prep=dict(other["prep"], **{field: "other"}))[0], 3)

    def test_check_counts_distinct_jobs_only(self):
        row = measured(record("golangci", 9, 30, machine=XEON))
        self.store([row, dict(row, run=10), dict(row, jobId=None)])
        self.assertEqual(self.check(machine=XEON)[0], 3)

    def test_duplicates_do_not_weight_the_median_and_attempts_are_distinct(self):
        row = measured(record("golangci", 1, 10))
        self.store([row, row])
        ref = json.loads(self.check()[1])
        self.assertEqual((ref["n"], ref["phases"]["cold"]["wallS"]["median"]), (3, 11))
        self.store([dict(row, source={"run": 7, "attempt": i}) for i in (1, 2)])
        ref = json.loads(self.check()[1])
        self.assertEqual(ref["n"], 5)
        self.assertEqual([line["attempt"] for line in ref["lines"] if line["run"] == 7], [1, 2])

    def test_confirm_and_report_select_exact_lines_even_with_a_shared_url(self):
        first = dict(measured(record("golangci", 1, 99)), goVersion="other")
        self.store([dict(first, jobId="another"), dict(first, run=2), dict(first, runAttempt=2),
                    dict(first, source={"run": 42, "attempt": 2}), dict(first, tool="govet")])
        out = self.job()
        s = json.loads((out / "golangci-stored/stored.json").read_text())
        self.assertEqual((s["status"], s["jobId"]), ("ok", "job-1"))
        self.assertNotIn("phases", s)
        self.assertEqual(len(s["lines"]), 3)
        self.assertEqual(self.report()["cold"]["waves"][0]["ratio"], 5.5)

    def test_confirm_reselects_the_original_jobs_when_more_are_available(self):
        out = self.job()
        row = measured(record("golangci", 1, 100, job="other"))
        self.store([row, dict(row, jobId=1, runAttempt=2)])
        self.run_cli("confirm", self.root, self.root / "ref1.json", out / "vxc-main/record.json", out)
        self.assertEqual(self.report()["storedN"], 3)

    def test_report_recomputes_even_when_artifact_claims_other_metrics(self):
        path = self.job() / "golangci-stored/stored.json"
        pointer = json.loads(path.read_text())
        pointer.update(n=1, phases={"cold": {"wallS": {"median": 999}}})
        path.write_text(json.dumps(pointer))
        self.store([measured(record("golangci", 4, 100))])
        rep = self.report()
        self.assertEqual((rep["storedN"], rep["cold"]["waves"][0]["ratio"]), (3, 5.5))
        self.assertIn("not same-job pairs", (self.root / "bench-report.md").read_text())

    def test_report_rejects_changed_or_missing_line_identity(self):
        path = self.job() / "golangci-stored/stored.json"
        pointer = json.loads(path.read_text())
        for field in ("lines", "identities", "machine", "workload", "toolchain", "run", "preset", "repo", "jobId"):
            with self.subTest(field=field):
                path.write_text(json.dumps(dict(pointer, **{field: None})))
                rep = self.report()
                self.assertNotIn("cold", rep)
                self.assertTrue(rep["problems"])

    def test_report_needs_three_distinct_jobs_in_the_checkout(self):
        self.job()
        path = self.base / "111.jsonl"
        lines = path.read_text().splitlines()
        path.write_text("\n".join([lines[0], lines[0], lines[1]]))
        rep = self.report()
        self.assertNotIn("cold", rep)
        self.assertIn("distinct", str(rep["problems"]))

    def test_report_rejects_drift_even_if_three_jobs_remain(self):
        self.store([measured(record("golangci", 4, 14))])
        self.job()
        path = self.base / "111.jsonl"
        path.write_text(path.read_text().replace('"jobId": 1', '"jobId": 9', 1))
        self.assertNotIn("cold", self.report())

    def test_changed_trusted_findings_cannot_be_confirmed_by_the_old_pointer(self):
        self.job()
        path = self.base / "111.jsonl"
        path.write_text(path.read_text().replace(SHA, "b" * 64))
        rep = self.report()
        self.assertEqual(rep["waves"], 0)
        self.assertIn("identities", str(rep["problems"]))

    def test_invalid_wall_time_does_not_supply_a_ratio_or_a_stored_job(self):
        self.job()
        self.jobs[0]["noop"]["wallS"] = 0
        self.assertIn("wall time", str(self.report()["problems"]))
        path = self.base / "111.jsonl"
        path.write_text(path.read_text().replace('"wallS": 10.0', '"wallS": null'))
        self.assertEqual(self.check()[0], 3)

    def test_aggregate_must_have_one_main_tools_record_for_the_same_job(self):
        self.job()
        rec = self.jobs[0]
        for rows in ([], [rec, rec], [dict(rec, jobKind="aa")], [dict(rec, repo="other")], [dict(rec, run=2)]):
            self.jobs = rows
            self.assertIn("unique matching vxc record", str(self.report()["problems"]))

    def test_own_config_uses_readthrough_even_when_migration_passes(self):
        self.job()
        (self.root / "all-records.json").write_text(json.dumps(self.jobs))
        parity = self.root / "summary.json"
        parity.write_text(json.dumps({"repos": [
            {"repo": "spf13/cobra", "path": "vxc-readthrough", "verdict": "known"},
            {"repo": "spf13/cobra", "path": "vxc-migrate", "verdict": "identical"},
        ]}))
        self.run_cli("report", self.root, self.root, "--plan", self.plan, "--root", self.root, "--parity", parity)
        row = json.loads((self.root / "bench-stored.json").read_text())["repos"][0]
        self.assertEqual(row["problems"], ["wave 1: parity verdict is known"])
        self.assertNotIn("cold", row)

    def test_each_wave_is_compared_with_its_own_machine(self):
        self.store([measured(record("golangci", i, 30.0, machine=XEON)) for i in (7, 8)])
        self.job(1, EPYC, 2.0)
        self.job(2, XEON, 10.0)
        self.job(3, delegated=True)
        rep = self.report()
        self.assertEqual(rep["waves"], 2)
        self.assertIn("wave 3", str(rep["problems"]))
        self.assertEqual([(w["machine"], w["ratio"]) for w in rep["cold"]["waves"]],
                         [(EPYC["cpuModel"], 5.5), (XEON["cpuModel"], 3)])
        self.assertNotIn("ratio", rep["cold"])

    def test_duplicate_and_out_of_plan_waves_cannot_make_a_summary(self):
        for i in (1, 2, 3, 6):
            self.job(i)
        copy = self.root / "duplicate/golangci-stored"
        copy.mkdir(parents=True)
        (copy / "stored.json").write_bytes((self.root / "job1/golangci-stored/stored.json").read_bytes())
        rep = self.report()
        self.assertEqual([w["run"] for w in rep["cold"]["waves"]], [2, 3])
        self.assertNotIn("ratio", rep["cold"])

    def test_ratio_and_worst_observed_range_per_phase_and_wave_without_verdicts(self):
        for i, wall in enumerate((11, 22, 2), 1):
            self.job(i, wall=wall)
            if i < 3:
                self.assertNotIn("ratio", self.report()["cold"])
        self.job(4, findings=0)
        rep = self.report()
        md = (self.root / "bench-report.md").read_text()
        self.assertNotRegex(md.lower(), r"\b(faster|slower|tie)\b")
        self.assertIn("48100731112", md)
        for p, error in (("cold", 0.29), ("edit", 0.323), ("noop", 0.368)):
            data = rep[p]
            self.assertEqual(data["ratio"], 1)
            self.assertEqual(data["range"], [round(1 - error, 4), round(1 + error, 4)])
            self.assertNotIn("withinMargin", data)
            self.assertIn(f"{1 - error:.3f}", md)
            for wave, ratio in zip(data["waves"], (1, 0.5, 5.5), strict=True):
                self.assertEqual(wave["ratio"], ratio)
                self.assertEqual(wave["range"], [round(ratio * (1 - error), 4), round(ratio * (1 + error), 4)])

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

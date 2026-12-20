import contextlib
import io
import json
import math
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bench_stored as bs  # noqa: E402
from test_baseline import EPYC, XEON, record  # noqa: E402

GO = "go version go1.27.5 linux/amd64"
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
        self.base = self.root / "baselines" / "golangci-lint-v2.16.0" / "go1.27.5" / "top100-2026-11-28" / "timings"
        self.base.mkdir(parents=True)
        lines = [measured(record("golangci", i, w)) for i, w in ((1, 10.0), (2, 11.0), (3, 12.0))]
        lines += [measured(record("golangci", 9, 30.0, machine=XEON))]
        self.store(lines)
        self.plan = self.root / "plan.json"
        self.plan.write_text(json.dumps({"runs": 3, "repos": [{"repo": "spf13/cobra", "commit": "abc"}]}))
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

    def check(self, machine=None, sha="g" * 64, *, native=None, **changes):
        rec = measured(record("vxc", 1, 2, machine=machine or EPYC, golangciSha256=sha))
        rec.update(changes)
        path = self.root / "prepared.json"
        path.write_text(json.dumps(rec))
        shadow = [] if native is None else ["--native", native]
        return self.run_cli("check", self.root, "--record", path, *shadow)

    def job(self, wave=1, machine=EPYC, wall=2.0, workload="w", preset=None, native=None, preflight=None, **kw):
        out = self.root / f"job{wave}"
        (out / "vxc-main").mkdir(parents=True)
        r = dict(measured(record("vxc", wave, wall, machine=machine), **kw), jobId=f"job-{wave}")
        r["prep"]["workloadSha256"] = workload
        r["preset"] = preset
        if preflight is not None:
            r["preflight"] = preflight
        (out / "vxc-main" / "record.json").write_text(json.dumps(r))
        ref = self.root / f"ref{wave}.json"
        ref.write_text(self.check(machine=machine, prep=r["prep"], preset=preset, native=native, preflight=preflight)[1])
        self.run_cli("confirm", self.root, ref, out / "vxc-main" / "record.json", out)
        self.jobs.append(r)
        return out

    def report(self, preset=""):
        (self.root / "all-records.json").write_text(json.dumps(self.jobs))
        (self.root / "bench-report.md").write_text("# report\n")
        self.run_cli("report", self.root, self.root, "--plan", self.plan, "--root", self.root, "--parity", self.parity,
                     "--preset", preset)
        return json.loads((self.root / "bench-stored.json").read_text())["repos"][0]

    def test_check_needs_three_lines_of_this_machine_binary_and_go(self):
        code, out = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["n"], 3)
        self.assertEqual(self.check(machine=XEON)[0], 3)
        self.assertEqual(self.check(sha="h" * 64)[0], 3)

    def test_previous_peer_cannot_supply_a_reference_on_the_same_go(self):
        previous = self.root / "baselines/golangci-lint-v2.15.0/go1.27.5/top100-2026-11-28/timings"
        previous.mkdir(parents=True)
        old = [measured(record("golangci", i, 10, golangciVersion="golangci-lint has version 2.15.0",
                               golangciSha256="b" * 64)) for i in (4, 5, 6)]
        (previous / "100.jsonl").write_text("".join(json.dumps(r) + "\n" for r in old))
        (self.base / "111.jsonl").unlink()
        self.assertEqual(self.check(sha="b" * 64, golangciVersion=old[0]["golangciVersion"])[0], 0)
        code, out = self.check()
        self.assertEqual((code, json.loads(out)["n"]), (3, 0))

    def test_preflight_kind_controls_check_confirm_and_report(self):
        rows = [measured(record("golangci", i, 5.0, preflight="list")) for i in (1, 2, 3)]
        self.store(rows[:2])
        code, out = self.check(preflight="list")
        self.assertEqual((code, json.loads(out)["n"]), (3, 2))
        self.store(rows[2:])
        for kind, wall in ((None, 11.0), ("list", 5.0)):
            with self.subTest(preflight=kind):
                code, out = self.check(preflight=kind)
                self.assertEqual(code, 0)
                ref = json.loads(out)
                self.assertEqual((ref["n"], ref["preflight"], ref["phases"]["cold"]["wallS"]["median"]), (3, kind, wall))
        pointer_path = self.job(preflight="list") / "golangci-stored/stored.json"
        pointer = json.loads(pointer_path.read_text())
        self.assertEqual((pointer["status"], pointer["preflight"]), ("ok", "list"))
        self.assertEqual(self.report()["waves"], 1)
        del pointer["preflight"]
        pointer_path.write_text(json.dumps(pointer))
        self.assertIn("wave 1: vxc preflight differs from the stored lines", self.report()["problems"])

    def test_native_shadow_counts_selected_jobs_without_affecting_reuse(self):
        live = "a" * 64
        rows = [measured(record("golangci", i, 10, job=i)) for i in range(1, 8)]
        rows.extend([dict(rows[0]), measured(record("golangci", 8, 10, machine=XEON, job=8))])
        path = self.base / "111.jsonl"
        path.unlink()
        self.store(rows)
        before = self.check()
        for row, native in zip(rows, [live, live, live, None, "", "b" * 64, "b" * 64, live, live], strict=True):
            if native is not None:
                row["native"] = native
        path.unlink()
        self.store(rows)
        self.assertEqual(self.check(), before)
        for wave, native, matching in ((1, live, 3), (2, "", 0)):
            out = self.job(wave, native=native)
            pointer = json.loads((out / "golangci-stored/stored.json").read_text())
            self.assertEqual(pointer["status"], "ok")
            self.assertEqual(pointer["nativeShadow"], {"matchingJobs": matching, "missingNativeLines": 2})
        self.assertEqual(self.report()["waves"], 2)
        report = (self.root / "bench-report.md").read_text().splitlines()
        self.assertEqual([line for line in report if line.startswith("native shadow:")], [
            "native shadow: 1 of 2 reused sides have >=3 stored jobs with the live native; "
            "4 stored lines have no native",
        ])

    def test_report_omits_native_shadow_when_no_side_was_reused(self):
        (self.root / "all-records.json").write_text("[]")
        report = self.root / "bench-report.md"
        report.write_text("# report\n")
        code, _ = self.run_cli("report", self.root, self.root, "--plan", self.plan, "--root", self.root)
        self.assertEqual(code, 0)
        self.assertEqual(report.read_text(), "# report\n")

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

    def test_check_refuses_conflicting_findings_even_with_three_agreeing_jobs(self):
        for phase in bs.PHASES:
            with self.subTest(phase=phase):
                machine = dict(EPYC, cpuModel=f"CPU {phase}")
                rows = [measured(record("golangci", i, 10, machine=machine)) for i in range(1, 5)]
                rows[-1][phase]["findingsSha256"] = "b" * 64
                self.store(rows)
                code, out = self.check(machine)
                self.assertEqual(code, 3)
                self.assertIn(phase, json.loads(out)["problem"])

    def test_check_requires_a_complete_findings_identity(self):
        rows = [measured(record("golangci", i, 10, preset="revive")) for i in range(1, 4)]
        for row in rows:
            del row["cold"]["findingsSha256"]
        self.store(rows)
        self.assertEqual(self.check(preset="revive")[0], 3)

    def test_check_requires_edit_noop_agreement_in_every_job(self):
        for case in ("flag", "identity"):
            with self.subTest(case=case):
                machine = dict(EPYC, cpuModel=f"CPU {case}")
                rows = [measured(record("golangci", i, 10, machine=machine)) for i in range(1, 5)]
                if case == "flag":
                    rows[0]["editNoopFindingsMatch"] = False
                else:
                    for r in rows:
                        r["noop"]["exit"] = 0
                self.store(rows)
                self.assertEqual(self.check(machine)[0], 3)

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

    def test_report_rejects_an_incomplete_reference_when_more_jobs_are_available(self):
        out = self.job()
        row = measured(record("golangci", 1, 100, job="other"))
        self.store([row, dict(row, jobId=1, runAttempt=2)])
        self.run_cli("confirm", self.root, self.root / "ref1.json", out / "vxc-main/record.json", out)
        self.assertEqual(json.loads((out / "golangci-stored/stored.json").read_text())["status"], "ok")
        self.assertIn("lines", str(self.report()["problems"]))

    def test_confirm_records_unreadable_vxc_as_a_refusal(self):
        out = self.job()
        record_path = out / "vxc-main/record.json"
        for content in (b"{", b"\xff", b"null", b"{}"):
            with self.subTest(content=content):
                record_path.write_bytes(content)
                self.run_cli("confirm", self.root, self.root / "ref1.json", record_path, out,
                             "--run", 1, "--job-id", "job-1")
                pointer = json.loads((out / "golangci-stored/stored.json").read_text())
                self.assertEqual((pointer["status"], pointer["run"], pointer["jobId"]), ("mismatch", 1, "job-1"))
                self.assertIn("wave 1: unreadable vxc record", str(self.report()["problems"]))

    def test_confirm_rejects_the_wrong_job_or_wave(self):
        out = self.job()
        for key, value in (("jobId", "another"), ("run", 2)):
            with self.subTest(key=key):
                path = out / "vxc-main/record.json"
                path.write_text(json.dumps(dict(self.jobs[0], **{key: value})))
                self.run_cli("confirm", self.root, self.root / "ref1.json", path, out,
                             "--run", 1, "--job-id", "job-1")
                pointer = json.loads((out / "golangci-stored/stored.json").read_text())
                self.assertEqual((pointer["status"], pointer["run"], pointer["jobId"]), ("mismatch", 1, "job-1"))
                self.assertIn("wave 1", str(self.report()["problems"]))

    def test_pointer_cannot_select_three_of_six_jobs_for_the_median(self):
        self.store([measured(record("golangci", i, 100)) for i in (4, 5, 6)])
        path = self.job() / "golangci-stored/stored.json"
        pointer = json.loads(path.read_text())
        self.assertEqual(len(pointer["lines"]), 6)
        pointer["lines"] = pointer["lines"][3:]
        path.write_text(json.dumps(pointer))
        rep = self.report()
        self.assertEqual(rep["waves"], 0)
        self.assertIn("lines", str(rep["problems"]))

    def test_pointer_line_order_does_not_change_the_cohort(self):
        path = self.job() / "golangci-stored/stored.json"
        pointer = json.loads(path.read_text())
        pointer["lines"].reverse()
        path.write_text(json.dumps(pointer))
        self.assertEqual(self.report()["storedN"], 3)
        pointer["lines"].append(pointer["lines"][0])
        path.write_text(json.dumps(pointer))
        self.assertEqual(self.report()["waves"], 0)

    def test_report_recomputes_even_when_artifact_claims_other_metrics(self):
        path = self.job() / "golangci-stored/stored.json"
        pointer = json.loads(path.read_text())
        pointer.update(n=1, phases={"cold": {"wallS": {"median": 999}}})
        path.write_text(json.dumps(pointer))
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
        self.assertIn("wave 1: parity verdict is known", row["problems"])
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

    def test_plan_must_cover_repository_pin_and_preset(self):
        self.job()
        plan = json.loads(self.plan.read_text())
        for reason, changes in (("repository", {"repos": []}),
                                ("repository", {"repos": [{"repo": "spf13/cobra"}]}),
                                ("pin", {"repos": [{"repo": "spf13/cobra", "commit": "x"}]}),
                                ("preset", {"preset": "govet"})):
            with self.subTest(reason=reason):
                self.plan.write_text(json.dumps(dict(plan, **changes)))
                rep = self.report()
                self.assertEqual(rep["waves"], 0)
                self.assertIn(reason, str(rep["problems"]))
                if reason == "preset":
                    self.assertEqual(self.report(preset="govet")["waves"], 0)

    def test_report_without_a_plan_accepts_no_waves(self):
        self.job()
        (self.root / "all-records.json").write_text(json.dumps(self.jobs))
        self.run_cli("report", self.root, self.root, "--root", self.root, "--parity", self.parity)
        row = json.loads((self.root / "bench-stored.json").read_text())["repos"][0]
        self.assertEqual(row["waves"], 0)
        self.assertIn("plan", str(row["problems"]))

    def test_matching_preset_in_the_plan_and_record(self):
        plan = json.loads(self.plan.read_text())
        self.plan.write_text(json.dumps(dict(plan, preset="govet")))
        self.store([measured(record("golangci", i, 10, preset="govet")) for i in range(1, 4)])
        self.job(preset="govet")
        self.assertEqual(self.report(preset="govet")["waves"], 1)
        self.assertEqual(self.report()["waves"], 0)

    def assert_waves_without_median(self, reason):
        rep = self.report()
        self.assertEqual(rep["waves"], 3)
        for phase in bs.PHASES:
            self.assertEqual(len(rep[phase]["waves"]), 3)
            self.assertNotIn("ratio", rep[phase])
            self.assertNotIn("range", rep[phase])
        self.assertIn(reason, str(rep["problems"]))
        md = (self.root / "bench-report.md").read_text()
        self.assertNotIn("| Median |", md)
        self.assertIn(reason, md)
        for wave in (1, 2, 3):
            self.assertIn(f"| spf13/cobra | {wave} |", md)

    def three_valid_waves(self, runs=4):
        self.plan.write_text(json.dumps(dict(json.loads(self.plan.read_text()), runs=runs)))
        for wave in (1, 2, 3):
            self.job(wave)

    def test_fourth_wave_failure_or_refusal_blocks_median(self):
        self.three_valid_waves()
        path = self.job(4) / "golangci-stored/stored.json"
        pointer = json.loads(path.read_text())
        rec = self.jobs[-1]
        for reason, changes in (("status=failed", {"status": "failed"}),
                                ("did not run natively", {"delegated": True, "peerExecs": 1, "peerLintRuns": 1}),
                                ("findings differ", {"findingsSha256": "b" * 64}),
                                ("typecheck", {"byLinter": {"typecheck": 3}})):
            with self.subTest(reason=reason):
                self.jobs[-1] = dict(rec, cold=dict(rec["cold"], **changes))
                self.assert_waves_without_median(reason)
        self.jobs[-1] = rec
        path.write_text(json.dumps(dict(pointer, status="mismatch", problems=["wrong machine"])))
        self.assert_waves_without_median("wave 4: wrong machine")

    def test_missing_planned_wave_blocks_median(self):
        self.three_valid_waves()
        self.assert_waves_without_median("wave 4: missing")

    def test_live_wave_can_block_but_never_contribute_to_a_stored_median(self):
        self.three_valid_waves()
        self.jobs.extend([dict(measured(record(tool, 4, 50)), jobId="live", jobOrder=order)
                          for order, tool in enumerate(("vxc", "golangci"), 1)])
        self.assertEqual(self.report()["cold"]["ratio"], 5.5)
        self.jobs[-1]["cold"]["findingsSha256"] = "b" * 64
        self.assert_waves_without_median("wave 4: cold diagnostics differ between tools")
        self.jobs[-1]["cold"]["findingsSha256"] = SHA
        self.jobs[-1]["preset"] = "govet"
        self.assert_waves_without_median("wave 4: record preset differs")
        self.jobs[-1]["preset"] = None
        self.jobs[-2]["noop"].update(delegated=True, peerExecs=1, peerLintRuns=1)
        self.assert_waves_without_median("wave 4: vxc noop did not run natively")
        self.jobs[-1]["cold"]["status"] = "failed"
        self.assert_waves_without_median("golangci cold status=failed")

    def test_aggregate_verdict_blocks_only_the_affected_repository(self):
        self.three_valid_waves(runs=3)
        summary = self.root / "bench-summary.json"
        rejected = {"repo": "other/repo", "comparable": False, "notComparableKind": "tool-failed",
                    "reason": "golangci cold timeout"}
        accepted = {"repo": "spf13/cobra", "comparable": True}
        summary.write_text(json.dumps({"repos": [rejected, accepted]}))
        self.assertEqual(self.report()["cold"]["ratio"], 5.5)
        for kind in ("tool-failed", "same-work", "missing", "too-few-runs"):
            with self.subTest(kind=kind):
                summary.write_text(json.dumps({"repos": [dict(rejected, repo="spf13/cobra", notComparableKind=kind)]}))
                self.assert_waves_without_median(kind)
                self.assertIn(rejected["reason"], (self.root / "bench-report.md").read_text())

    def test_workload_drift_keeps_waves_but_blocks_repository_median(self):
        rows = [measured(record("golangci", i, 10)) for i in (4, 5, 6)]
        for r in rows:
            r["prep"]["workloadSha256"] = "other"
        self.store(rows)
        self.job(1)
        self.job(2)
        self.job(3, workload="other")
        self.assert_waves_without_median("workload")

    def test_diagnostic_drift_keeps_waves_but_blocks_repository_median(self):
        machine = dict(XEON, cpuModel="Other CPU")
        self.store([measured(record("golangci", i, 10, machine=machine), sha="b" * 64) for i in (6, 7, 8)])
        self.job(1)
        self.job(2)
        self.job(3, machine, sha="b" * 64)
        self.assert_waves_without_median("diagnostics")

    def test_ratio_and_worst_observed_range_per_phase_and_wave_without_verdicts(self):
        for i, wall in enumerate((11, 22, 2), 1):
            self.job(i, wall=wall)
            if i < 3:
                self.assertNotIn("ratio", self.report()["cold"])
        rep = self.report()
        md = (self.root / "bench-report.md").read_text()
        self.assertNotRegex(md.lower(), r"\b(faster|slower|tie)\b")
        self.assertIn("48100731112", md)
        bounds = {
            "cold": [[0.7103, 1.2897], [0.3551, 0.6449], [3.9066, 7.0934]],
            "edit": [[0.6774, 1.3226], [0.3387, 0.6613], [3.7257, 7.2743]],
            "noop": [[0.6315, 1.3685], [0.3157, 0.6843], [3.4732, 7.5268]],
        }
        for p, ranges in bounds.items():
            data = rep[p]
            self.assertEqual(data["ratio"], 1)
            self.assertEqual(data["range"], ranges[0])
            self.assertNotIn("withinMargin", data)
            for wave, ratio, expected in zip(data["waves"], (1, 0.5, 5.5), ranges, strict=True):
                self.assertEqual(wave["ratio"], ratio)
                self.assertEqual(wave["range"], expected)
                self.assertIn(f"[{expected[0]:.4f}, {expected[1]:.4f}]", md)

    def test_ranges_cover_all_same_job_ratios_from_calibration_run(self):
        root = Path(__file__).resolve().parents[2]
        live = next(root.glob("baselines/golangci-lint-*/*/*/timings/48100731112.jsonl"), None)
        results = list(root.glob("results/*/*/*/runs/48100731112/bench-records.jsonl"))
        if live is None or not results:
            self.skipTest("committed golangci-lint or vxc measurements for run 48100731112 are absent")
        replay = self.root / "replay"
        timings = live.parent
        history = replay / timings.relative_to(root)
        history.mkdir(parents=True)
        last_calibration_run = 49393617525
        for path in timings.glob("*.jsonl"):
            if path != live and int(path.stem) <= last_calibration_run:
                (history / path.name).symlink_to(path)
        golangci = {r["jobId"]: r for r in map(json.loads, live.read_text().splitlines()) if r["jobKind"] == "tools"}
        self.assertEqual(len(golangci), 207)
        worst = dict.fromkeys(bs.PHASES, 0)
        matched = 0
        for path in results:
            for vx in map(json.loads, path.read_text().splitlines()):
                if vx["jobKind"] != "tools":
                    continue
                gl = golangci[vx["jobId"]]
                ref = bs.reference(replay, vx)
                if ref["n"] < 3:
                    continue
                matched += 1
                for phase in bs.PHASES:
                    with self.subTest(repo=vx["repo"], wave=vx["run"], phase=phase):
                        wave = bs.phase_summary([(ref, vx)], phase, 3)["waves"][0]
                        actual = gl[phase]["wallS"] / vx[phase]["wallS"]
                        error = abs(gl[phase]["wallS"] / wave["storedGolangciWallS"] - 1)
                        worst[phase] = max(worst[phase], error)
                        lo, hi = wave["range"]
                        self.assertLessEqual(lo, actual)
                        self.assertGreaterEqual(hi, actual)
                        display = bs.format_ratio(wave).split("[")[1].rstrip("]")
                        lower, upper = map(float, display.split(","))
                        self.assertLessEqual(lower, actual)
                        self.assertGreaterEqual(upper, actual)
        self.assertEqual(matched, 53)
        self.assertEqual(bs.WORST_ERROR_PCT, {p: math.ceil(e * 10000) / 100 for p, e in worst.items()})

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

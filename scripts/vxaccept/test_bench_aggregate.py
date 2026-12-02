#!/usr/bin/env python3
"""Synthetic-record tests for bench-aggregate.py. Run: python3 scripts/vxaccept/test_bench_aggregate.py"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
AGG = os.path.join(HERE, "bench-aggregate.py")
CPU = "Test CPU"


def dump(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f)


def load(path, raw=False):
    with open(path) as f:
        return f.read() if raw else json.load(f)


def phase(wall, cpu, mem, status="ok", reason=None, delegated=None):
    return {
        "exit": 1, "status": status, "failReason": reason, "oom": reason == "oom", "delegated": delegated,
        "wallS": wall, "cpuS": cpu, "memMiB": mem, "rssMiB": None if mem is None else mem / 2,
        "jsonValid": True, "findings": 3, "formatterFindings": 0, "totalFindings": 3,
        "findingsFingerprintVersion": 1, "findingsSha256": "a" * 64, "byLinter": {"unused": 3},
    }


def record(repo, tool, run, slot="main", wall=10.0, mem=100.0, vcpus=4, warm=None, delegated=False, cold=None):
    cold = cold or phase(wall, wall, mem, delegated=delegated if tool == "vxc" else None)
    warm = warm or phase(wall / 2, wall / 2, mem, delegated=delegated if tool == "vxc" else None)
    return {
        "repo": repo, "slug": repo.replace("/", "__"), "tool": tool, "run": run, "slot": slot,
        "machine": {"cpuModel": CPU, "vcpus": vcpus, "ramMiB": 16000, "runnerLabel": "ubuntu-latest"},
        "runnerGoVersion": "go1.27.3", "golangciVersion": "2.15.0",
        "coldWarmFindingsMatch": True,
        "vxlintDelegated": delegated if tool == "vxc" else None,
        "cold": cold, "warm": warm,
    }


def parity_entry(repo):
    side = {"findings": 3, "formatterFindings": 0, "lintExit": 1}
    return {"repo": repo, "path": "vxc-readthrough", "verdict": "identical", "failed": [], "golangci": side, "vxc": side}


def run_agg(records, repos, parity=None, *, runs=2):
    tmp = tempfile.mkdtemp()
    rec_dir = os.path.join(tmp, "records")
    for i, r in enumerate(records):
        d = os.path.join(rec_dir, f"a{i}")
        os.makedirs(d)
        dump(r, os.path.join(d, "record.json"))
    plan = {"runs": runs, "repos": [{"repo": r, "slug": r.replace("/", "__"), "commit": "c"} for r in repos]}
    dump(plan, os.path.join(tmp, "plan.json"))
    dump({"repos": parity if parity is not None else [parity_entry(r) for r in repos]}, os.path.join(tmp, "parity.json"))
    dump({"tag": "vxaccept-test", "commit": "0" * 40}, os.path.join(tmp, "meta.json"))
    out = os.path.join(tmp, "out")
    subprocess.run(
        [sys.executable, "-I", AGG, "--records", rec_dir, "--plan", os.path.join(tmp, "plan.json"),
         "--parity", os.path.join(tmp, "parity.json"), "--meta", os.path.join(tmp, "meta.json"), "--out", out],
        check=True, capture_output=True, env={"PATH": os.environ.get("PATH", "")},
    )
    summary = load(os.path.join(out, "bench-summary.json"))
    report = load(os.path.join(out, "bench-report.md"), raw=True)
    return summary, report


def pair(repo, gl_wall, vx_wall, runs=(1, 2), aa=False, **kw):
    out = []
    slots = ("main", "aa") if aa else ("main",)
    for slot in slots:
        for n in runs:
            out.append(record(repo, "golangci", n, slot, wall=gl_wall, mem=200.0))
            out.append(record(repo, "vxc", n, slot, wall=vx_wall, mem=100.0, **kw))
    return out


def by_repo(summary):
    return {r["repo"]: r for r in summary["repos"]}


class BenchAggregate(unittest.TestCase):
    def test_same_count_at_different_locations_has_no_ratio(self):
        records = pair("x/shifted", 20.0, 10.0)
        for r in records:
            if r["tool"] == "vxc":
                for phase_name in ("cold", "warm"):
                    r[phase_name]["findingsSha256"] = "b" * 64
        summary, report = run_agg(records, ["x/shifted"])
        row = by_repo(summary)["x/shifted"]
        self.assertFalse(row["comparable"])
        self.assertEqual(row["notComparableKind"], "same-work")
        self.assertIn("diagnostics differ between tools", row["reason"])
        self.assertIn("diagnostics differ between tools", report)
        self.assertIsNone(row["cold"])
        self.assertIsNone(row["warm"])

    def test_parity_waivers_do_not_allow_32_against_zero(self):
        repo = "TheAlgorithms/Go"
        records = pair(repo, 20.0, 10.0)
        reference = parity_entry(repo)
        reference["golangci"] = {"findings": 32, "lintExit": 1}
        reference["vxc"] = {"findings": 0, "lintExit": 0}
        for r in records:
            side = reference[r["tool"]]
            for phase_name in ("cold", "warm"):
                r[phase_name].update(exit=side["lintExit"], findings=side["findings"],
                                     totalFindings=side["findings"],
                                     findingsSha256=("a" if r["tool"] == "golangci" else "b") * 64)
        summary, _ = run_agg(records, [repo], parity=[reference])
        row = by_repo(summary)[repo]
        self.assertFalse(row["comparable"])
        self.assertIsNone(row["cold"])

    def test_legacy_missing_and_unstable_fingerprints_are_not_comparable(self):
        cases = {
            "legacy": {"findingsFingerprintVersion": None},
            "missing": {"findingsSha256": None},
            "unstable": {"findingsSha256": "b" * 64},
        }
        for name, changes in cases.items():
            with self.subTest(name=name):
                records = pair("x/record", 20.0, 10.0)
                records[0]["warm"].update(changes)
                summary, _ = run_agg(records, ["x/record"])
                self.assertIsNone(by_repo(summary)["x/record"]["cold"])

    def test_equal_typecheck_errors_are_not_comparable(self):
        records = pair("x/broken", 20.0, 10.0)
        for r in records:
            for phase_name in ("cold", "warm"):
                r[phase_name]["byLinter"] = {"typecheck": 3}
        summary, _ = run_agg(records, ["x/broken"])
        row = by_repo(summary)["x/broken"]
        self.assertFalse(row["comparable"])
        self.assertIn("typecheck", row["reason"])

    def test_tool_failed_noise_floor_and_delegated(self):
        recs = pair("x/aa", 20.0, 10.0, aa=True, delegated=True)
        recs += pair("x/ok", 20.0, 10.0)
        recs += pair("x/fail", 20.0, 10.0)
        for r in recs:
            if r["repo"] == "x/fail" and r["tool"] == "vxc" and r["run"] == 1:
                r["warm"] = phase(None, None, None, status="failed", reason="oom")
        for r in recs:
            if r["repo"] == "x/fail" and r["tool"] == "golangci" and r["run"] == 2:
                r["cold"] = phase(None, None, None, status="failed", reason="timeout")
        summary, report = run_agg(recs, ["x/aa", "x/ok", "x/fail"])
        repos = by_repo(summary)
        self.assertEqual(repos["x/fail"]["notComparableKind"], "tool-failed")
        self.assertIn("vxc warm oom", repos["x/fail"]["reason"])
        self.assertIn("golangci cold timeout", repos["x/fail"]["reason"])
        tf = summary["toolFailures"]
        self.assertEqual(tf["vxc"]["byReason"]["oom"], 1)
        self.assertEqual(tf["golangci"]["byReason"]["timeout"], 1)
        self.assertEqual(tf["vxc"]["repos"], 1)
        self.assertTrue(summary["aa"]["assessed"])
        self.assertEqual(summary["aa"]["noiseBand"]["cold"]["wall"], 0.05)
        self.assertEqual(repos["x/ok"]["cold"]["verdict"]["wall"], "vxc faster")
        self.assertTrue(repos["x/aa"]["vxlintDelegated"])
        self.assertFalse(repos["x/ok"]["vxlintDelegated"])
        self.assertIn("| x/aa* |", report)
        self.assertIn("## Tool failures", report)

    def test_no_noise_band_means_not_assessed(self):
        summary, report = run_agg(pair("x/ok", 20.0, 10.0), ["x/ok"])
        self.assertFalse(summary["aa"]["assessed"])
        self.assertEqual(by_repo(summary)["x/ok"]["cold"]["verdict"]["wall"], "not assessed")
        self.assertEqual(summary["overall"]["cold"]["wall"]["vxcFaster"], 0)
        self.assertEqual(summary["overall"]["cold"]["wall"]["notAssessed"], 1)
        self.assertIn("noise band not measured, verdicts not assessed", report.lower())

    def test_missing_memory_does_not_crash_aa(self):
        recs = pair("x/aa", 20.0, 10.0, aa=True)
        for r in recs:
            r["cold"]["memMiB"] = None
            r["warm"]["memMiB"] = None
        summary, _ = run_agg(recs, ["x/aa"])
        self.assertIsNone(summary["aa"]["noiseBand"]["cold"]["mem"])
        self.assertTrue(summary["aa"]["assessed"])

    def test_aa_does_not_learn_a_noise_band_from_different_diagnostics(self):
        recs = pair("x/aa", 20.0, 10.0, aa=True)
        for r in recs:
            if r["slot"] == "aa":
                for phase_name in ("cold", "warm"):
                    r[phase_name]["findingsSha256"] = "b" * 64
        summary, _ = run_agg(recs, ["x/aa"])
        self.assertFalse(summary["aa"]["assessed"])
        self.assertTrue(by_repo(summary)["x/aa"]["comparable"])
        self.assertTrue(all("differ across A/A" in r["reason"] for r in summary["aa"]["excludedJobs"]))

    def test_equal_size_cpu_cohorts_do_not_select_a_direction(self):
        repo = "x/split-hardware"
        for labels in (("CPU A", "CPU B"), ("CPU B", "CPU A")):
            with self.subTest(labels=labels):
                records = pair(repo, 4.0, 1.0, runs=(1, 2))
                records += pair(repo, 1.0, 4.0, runs=(3, 4))
                for record in records:
                    record["machine"]["cpuModel"] = labels[record["run"] > 2]
                summary, _ = run_agg(records, [repo], runs=4)
                row = by_repo(summary)[repo]
                self.assertFalse(row["comparable"])
                self.assertIn("ambiguous shared CPU cohorts", row["reason"])
                self.assertIsNone(row["cold"])
                self.assertIsNone(row["warm"])

    def test_single_run_is_not_comparable(self):
        recs = pair("x/aa", 20.0, 10.0, aa=True) + pair("x/one", 20.0, 10.0, runs=(1,))
        summary, _ = run_agg(recs, ["x/aa", "x/one"])
        self.assertEqual(by_repo(summary)["x/one"]["notComparableKind"], "too-few-runs")

    def test_wrong_vcpus_excluded(self):
        recs = pair("x/aa", 20.0, 10.0, aa=True)
        recs.append(record("x/aa", "vxc", 3, vcpus=2))
        summary, _ = run_agg(recs, ["x/aa"])
        self.assertEqual(summary["hardware"]["vcpuExcludedJobs"], 1)
        self.assertEqual(len(summary["excludedCpuJobs"]), 1)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Synthetic-record tests for bench-aggregate.py. Run: python3 scripts/vxaccept/test_bench_aggregate.py"""

from copy import deepcopy
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
AGG = os.path.join(HERE, "bench-aggregate.py")
CPU = "Test CPU"
PHASES = ("cold", "edit", "noop")


def dump(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f)


def load(path, raw=False):
    with open(path) as f:
        return f.read() if raw else json.load(f)


def phase(wall, cpu, mem, status="ok", reason=None, delegated=None):
    return {
        "exit": 1, "status": status, "failReason": reason, "oom": reason == "oom", "delegated": delegated,
        "peerExecs": None if delegated is None else (2 if delegated else 0),
        "peerLintRuns": None if delegated is None else int(delegated),
        "memSource": "cgroup-user",
        "wallS": wall, "cpuS": cpu, "memMiB": mem, "rssMiB": None if mem is None else mem / 2,
        "jsonValid": True, "findings": 3, "formatterFindings": 0, "totalFindings": 3,
        "findingsFingerprintVersion": 1, "findingsSha256": "a" * 64, "byLinter": {"unused": 3},
    }


def record(repo, tool, run, slot="main", wall=10.0, mem=100.0, vcpus=4, warm=None, delegated=False, cold=None,
           kind=None):
    cold = cold or phase(wall, wall, mem, delegated=delegated if tool == "vxc" else None)
    warm = warm or phase(wall / 2, wall / 2, mem, delegated=delegated if tool == "vxc" else None)
    kind = kind or ("aa" if slot == "aa" else "tools")
    first = (tool == "golangci") if kind == "tools" else (slot == "main")
    return {
        "jobId": f"{repo}#r{run}#{'tools' if kind == 'tools' else 'aa-' + tool}", "jobKind": kind,
        "jobOrder": 1 if first == bool(run % 2) else 2,
        "repo": repo, "slug": repo.replace("/", "__"), "tool": tool, "run": run, "slot": slot,
        "machine": {"cpuModel": CPU, "vcpus": vcpus, "ramMiB": 16000, "runnerLabel": "ubuntu-latest",
                    "os": "Linux", "imageOS": "fixture", "imageVersion": "1", "kernel": "6.1"},
        "commit": "c", "goVersion": "go1.27.5", "vxlintSha256": "c" * 64, "golangciSha256": "d" * 64,
        "runnerGoVersion": "go1.27.5", "golangciVersion": "2.16.0",
        "editNoopFindingsMatch": True,
        "vxlintDelegated": delegated if tool == "vxc" else None,
        "cold": cold, "edit": dict(warm), "noop": warm,
        "schema": "vxaccept-bench/record/3", "tag": "vxaccept-test", "vxcCommit": "0" * 40,
    }


def parity_entry(repo):
    side = {"findings": 3, "formatterFindings": 0, "lintExit": 1}
    return {"repo": repo, "commit": "c", "path": "vxc-readthrough", "verdict": "identical",
            "failed": [], "golangci": side, "vxc": side}


def run_agg(records, repos, parity=None, *, plan=None, runs=3, damage_trace=False, damage_findings=False, out=None, preset=""):
    tmp = tempfile.mkdtemp()
    rec_dir = os.path.join(tmp, "records")
    for i, r in enumerate(records):
        d = os.path.join(rec_dir, f"a{i}")
        os.makedirs(d)
        r = deepcopy(r)
        config = "1" * 64
        proof = {"configSha256": config, "packages": [{"importPath": r["repo"]}]}
        if revision := r.pop("fixtureWorkloadRevision", None):
            proof["packages"].append({"importPath": revision})
        body = json.dumps(proof, sort_keys=True).encode("ascii")
        with open(os.path.join(d, "workload.json"), "wb") as f:
            f.write(body)
        r.setdefault("prep", {"configSha256": config, "workloadSha256": hashlib.sha256(body).hexdigest(),
                             "editFile": "fixture.go", "editSha256": "2" * 64})
        for name in PHASES:
            sample = r[name]
            symbolic = sample.get("findingsSha256")
            rows = sorted([["fixture.go", i + 1, 1, rule, f"diagnostic {symbolic}"]
                           for rule, n in sample["byLinter"].items() for i in range(n)])
            canonical = json.dumps(rows, separators=(",", ":")).encode("ascii")
            if symbolic is not None:
                sample["findingsSha256"] = hashlib.sha256(canonical).hexdigest()
            with gzip.open(os.path.join(d, name + ".findings.json.gz"), "wb") as f:
                f.write(b"[]" if damage_findings and r["run"] == 2 and name == "edit" else canonical)
            if r["tool"] == "vxc":
                calls, lints = sample.get("peerExecs"), sample.get("peerLintRuns")
                if type(calls) is int and type(lints) is int:
                    with open(os.path.join(d, name + ".peer-executions"), "w") as trace:
                        trace.write("lint\n" * lints + "other\n" * (calls - lints))
                        if damage_trace and r["run"] == 2:
                            trace.write("other\n")
        dump(r, os.path.join(d, "record.json"))
    plan = plan or {"runs": runs, "preset": preset, "sentinels": sorted({r["repo"] for r in records if r["jobKind"] == "aa"}),
                    "repos": [{"repo": r, "slug": r.replace("/", "__"), "commit": "c"} for r in repos]}
    dump(plan, os.path.join(tmp, "plan.json"))
    dump({"repos": parity if parity is not None else [parity_entry(r) for r in repos]}, os.path.join(tmp, "parity.json"))
    dump({"tag": "vxaccept-test", "commit": "0" * 40}, os.path.join(tmp, "meta.json"))
    out = out or os.path.join(tmp, "out")
    subprocess.run(
        [sys.executable, "-I", AGG, "--records", rec_dir, "--plan", os.path.join(tmp, "plan.json"),
         "--parity", os.path.join(tmp, "parity.json"), "--meta", os.path.join(tmp, "meta.json"), "--out", out,
         "--preset", preset],
        check=True, capture_output=True, env={"PATH": os.environ.get("PATH", "")},
    )
    summary = load(os.path.join(out, "bench-summary.json"))
    report = load(os.path.join(out, "bench-report.md"), raw=True)
    return summary, report


def pair(repo, gl_wall, vx_wall, runs=(1, 2, 3), aa=False, **kw):
    """One tools job per wave and, for controls, one A/A job per tool (main and aa slots)."""
    out = []
    for n in runs:
        out.append(record(repo, "golangci", n, wall=gl_wall, mem=200.0))
        out.append(record(repo, "vxc", n, wall=vx_wall, mem=100.0, **kw))
    if aa:
        for slot in ("main", "aa"):
            for n in runs:
                out.append(record(repo, "golangci", n, slot, wall=gl_wall, mem=200.0, kind="aa"))
                out.append(record(repo, "vxc", n, slot, wall=vx_wall, mem=100.0, kind="aa", **kw))
    return out


def by_repo(summary):
    return {r["repo"]: r for r in summary["repos"]}


class BenchAggregate(unittest.TestCase):
    def test_hardware_includes_standalone_preset_controls(self):
        for preset in ("staticcheck", "govet", "revive"):
            with self.subTest(preset=preset):
                repo = "spf13/cobra"
                records = pair(repo, 12, 10, aa=True)
                for wave in range(1, 4):
                    records.append(record(repo, preset, wave))
                    for slot in ("main", "aa"):
                        control = record(repo, preset, wave, slot, kind="aa")
                        control["machine"]["cpuModel"] = "Standalone CPU"
                        records.append(control)
                summary, report = run_agg(records, [repo], preset=preset)
                hw = summary["hardware"]
                self.assertEqual(hw["totalJobs"], 12)
                self.assertEqual({c["cpuModel"]: c["jobs"] for c in hw["cpuBreakdown"]}, {CPU: 9, "Standalone CPU": 3})
                self.assertIn("**Total jobs collected:** 12", report)
                self.assertEqual(summary["overall"]["comparableRepos"], 1)

    def test_hardware_counts_each_job_once(self):
        records = pair("x/y", 12, 10, aa=True)
        records += [record("x/y", tool, 4, vcpus=2) for tool in ("golangci", "vxc")]
        records.append(record("x/y", "vxc", 5))
        summary, report = run_agg(records, ["x/y"])
        hw = summary["hardware"]
        self.assertEqual((hw["totalJobs"], hw["cpuBreakdown"][0]["jobs"], hw["vcpuExcludedJobs"]), (10, 10, 1))
        self.assertIn("**Total jobs collected:** 10", report)

    def test_same_count_at_different_locations_has_no_ratio(self):
        records = pair("x/shifted", 20.0, 10.0)
        for r in records:
            if r["tool"] == "vxc":
                for phase_name in PHASES:
                    r[phase_name]["findingsSha256"] = "b" * 64
        summary, report = run_agg(records, ["x/shifted"])
        row = by_repo(summary)["x/shifted"]
        self.assertFalse(row["comparable"])
        self.assertEqual(row["notComparableKind"], "same-work")
        self.assertIn("diagnostics differ between tools", row["reason"])
        self.assertIn("diagnostics differ between tools", report)
        self.assertIsNone(row["cold"])
        self.assertIsNone(row["noop"])

    def test_parity_waivers_do_not_allow_32_against_zero(self):
        repo = "TheAlgorithms/Go"
        records = pair(repo, 20.0, 10.0)
        reference = parity_entry(repo)
        reference["golangci"] = {"findings": 32, "lintExit": 1}
        reference["vxc"] = {"findings": 0, "lintExit": 0}
        for r in records:
            side = reference[r["tool"]]
            for phase_name in PHASES:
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
                records[0]["noop"].update(changes)
                summary, _ = run_agg(records, ["x/record"])
                self.assertIsNone(by_repo(summary)["x/record"]["cold"])

    def test_parity_typecheck_counts_veto_identical_before_any_timing(self):
        repo = "ehang-io/nps"
        reference = parity_entry(repo)
        reference["golangci"]["typecheckFindings"] = 1
        reference["vxc"]["typecheckFindings"] = 1
        summary, _ = run_agg([], [repo], parity=[reference])
        row = by_repo(summary)[repo]
        self.assertFalse(row["comparable"])
        self.assertEqual(row["notComparableKind"], "same-work")
        self.assertIn("typecheck", row["reason"])
        self.assertIsNone(row["cold"])
        self.assertIsNone(row["noop"])

    def test_rule_selection_veto_excludes_matching_empty_findings_from_ratios_and_aa(self):
        repo = "x/missing-enabled-rule"
        records = pair(repo, 20.0, 2.0, aa=True)
        for record in records:
            for ph in PHASES:
                record[ph].update(exit=0, findings=0, totalFindings=0, byLinter={})
        reference = parity_entry(repo)
        for tool in ("golangci", "vxc"):
            reference[tool].update(findings=0, lintExit=0)
        reference["ruleSelectionVeto"] = "musttag was enabled only on the peer"
        summary, report = run_agg(records, [repo], parity=[reference])
        row = by_repo(summary)[repo]
        self.assertEqual(row["parity"]["verdict"], "identical")
        self.assertFalse(row["comparable"])
        self.assertEqual(row["notComparableKind"], "same-work")
        self.assertIn(reference["ruleSelectionVeto"], row["reason"])
        self.assertIn(reference["ruleSelectionVeto"], report)
        self.assertEqual(summary["overall"]["comparableRepos"], 0)
        self.assertFalse(summary["aa"]["assessed"])
        self.assertEqual(len(summary["aa"]["excludedJobs"]), 12)
        self.assertTrue(all(reference["ruleSelectionVeto"] in x["reason"] for x in summary["aa"]["excludedJobs"]))
        self.assertTrue(all(row[ph] is None for ph in PHASES))

    def test_malformed_rule_selection_veto_fails_closed(self):
        repo = "x/malformed-rule-audit"
        reference = parity_entry(repo)
        for malformed in ("  ", {}, None):
            with self.subTest(value=malformed):
                reference["ruleSelectionVeto"] = malformed
                summary, _ = run_agg(pair(repo, 20.0, 2.0), [repo], parity=[reference])
                row = by_repo(summary)[repo]
                self.assertFalse(row["comparable"])
                self.assertIn("invalid rule selection veto", row["reason"])

    def test_equal_typecheck_errors_are_not_comparable(self):
        records = pair("x/broken", 20.0, 10.0)
        for r in records:
            for phase_name in PHASES:
                r[phase_name]["byLinter"] = {"typecheck": 3}
        summary, _ = run_agg(records, ["x/broken"])
        row = by_repo(summary)["x/broken"]
        self.assertFalse(row["comparable"])
        self.assertIn("typecheck", row["reason"])

    def test_tool_failed_noise_floor_and_delegated(self):
        recs = pair("x/aa", 20.0, 10.0, aa=True, delegated=True)
        recs += pair("x/control-1", 20.0, 10.0, aa=True)
        recs += pair("x/control-2", 20.0, 10.0, aa=True)
        recs += pair("x/ok", 20.0, 10.0)
        recs += pair("x/fail", 20.0, 10.0)
        for r in recs:
            if r["repo"] == "x/fail" and r["tool"] == "vxc" and r["run"] == 1:
                r["noop"] = phase(None, None, None, status="failed", reason="oom")
        for r in recs:
            if r["repo"] == "x/fail" and r["tool"] == "golangci" and r["run"] == 2:
                r["cold"] = phase(None, None, None, status="failed", reason="timeout")
        summary, report = run_agg(recs, ["x/aa", "x/control-1", "x/control-2", "x/ok", "x/fail"])
        repos = by_repo(summary)
        self.assertEqual(repos["x/fail"]["notComparableKind"], "tool-failed")
        self.assertIn("vxc noop oom", repos["x/fail"]["reason"])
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

    def test_unplanned_control_cannot_replace_an_absent_sentinel(self):
        repos = ["x/first", "x/absent", "x/extra"]
        records = [r for repo in repos for r in pair(repo, 20, 10, aa=repo != "x/absent")]
        records = [r for r in records if not (r["jobKind"] == "aa" and r["repo"] == "x/first"
                                              and r["tool"] == "vxc" and r["run"] == 2)]
        plan = {"runs": 3, "sentinels": repos[:2], "aaIncluded": repos,
                "repos": [{"repo": name, "slug": name.replace("/", "__"), "commit": "c"} for name in repos]}
        summary, report = run_agg(records, repos, plan=plan)
        aa = summary["aa"]
        self.assertFalse(aa["assessed"])
        self.assertEqual(set(aa["repos"]), set(repos[:2]))
        self.assertEqual(by_repo(summary)["x/extra"]["cold"]["verdict"]["wall"], "not assessed")
        missing = {(e["repo"], e["tool"], e["run"]) for e in aa["excludedJobs"] if "missing" in e["reason"]}
        self.assertEqual(missing, {("x/absent", tool, wave) for tool in ("golangci", "vxc") for wave in (1, 2, 3)}
                         | {("x/first", "vxc", 2)})
        self.assertTrue(any(e["repo"] == "x/extra" and "unexpected" in e["reason"] for e in aa["excludedJobs"]))
        self.assertIn("x/first | vxc | 2 |", report)
        self.assertIn("unexpected A/A control", report)
        self.assertIn("missing A/A control", report)

    def test_legacy_controls_come_from_aa_included_and_never_from_records(self):
        repos = ["x/a", "x/b"]
        records = [r for repo in repos for r in pair(repo, 20, 10, aa=True)]
        plan = {"runs": 3, "sentinels": None, "aaIncluded": repos,
                "repos": [{"repo": name, "slug": name.replace("/", "__"), "commit": "c"} for name in repos]}
        summary, _ = run_agg(records, repos, plan=plan)
        self.assertTrue(summary["aa"]["assessed"])
        del plan["aaIncluded"]
        summary, _ = run_agg(records, repos, plan=plan)
        self.assertFalse(summary["aa"]["assessed"])

    def test_preset_reports_missing_and_unexpected_standalone_controls(self):
        repo = "x/control"
        records = pair(repo, 20, 10, aa=True)
        for slot in ("main", "aa"):
            records.append(record(repo, "govet", 1, slot, kind="aa"))
            records.append(record(repo, "govet", 4, slot, kind="aa"))
        summary, _ = run_agg(records, [repo], preset="govet")
        excluded = [e for e in summary["aa"]["excludedJobs"] if e["tool"] == "govet"]
        self.assertEqual({e["run"] for e in excluded if "missing" in e["reason"]}, {2, 3})
        self.assertEqual({e["run"] for e in excluded if "unexpected" in e["reason"]}, {4})

    def test_missing_memory_does_not_crash_aa(self):
        recs = pair("x/aa", 20.0, 10.0, aa=True) + pair("x/aa2", 20.0, 10.0, aa=True)
        for r in recs:
            r["cold"]["memMiB"] = None
            r["noop"]["memMiB"] = None
        summary, _ = run_agg(recs, ["x/aa", "x/aa2"])
        self.assertIsNone(summary["aa"]["noiseBand"]["cold"]["mem"])
        self.assertTrue(summary["aa"]["assessed"])

    def test_aa_does_not_learn_a_noise_band_from_different_diagnostics(self):
        recs = pair("x/aa", 20.0, 10.0, aa=True)
        for r in recs:
            if r["slot"] == "aa":
                for phase_name in PHASES:
                    r[phase_name]["findingsSha256"] = "b" * 64
        summary, _ = run_agg(recs, ["x/aa"])
        self.assertFalse(summary["aa"]["assessed"])
        self.assertTrue(by_repo(summary)["x/aa"]["comparable"])
        self.assertTrue(all("differ across A/A" in r["reason"] for r in summary["aa"]["excludedJobs"]))

    def test_same_job_pairs_on_different_cpu_models_are_combined(self):
        repo = "x/split-hardware"
        records = pair(repo, 4.0, 1.0, runs=(1, 2)) + pair(repo, 3.0, 1.0, runs=(3,))
        for r in records:
            r["machine"]["cpuModel"] = ("CPU A", "CPU B", "CPU C")[r["run"] - 1]
        summary, report = run_agg(records, [repo], runs=3)
        row = by_repo(summary)[repo]
        self.assertTrue(row["comparable"], row["reason"])
        self.assertEqual(row["cpuModels"], {"CPU A": 1, "CPU B": 1, "CPU C": 1})
        self.assertEqual(row["cold"]["ratio"]["wall"], 4.0)
        self.assertIsNone(summary["globalModalCpuOnly"])
        self.assertIn("CPU A, CPU B, CPU C", report)

    def test_pair_from_two_different_jobs_is_not_paired(self):
        repo = "x/two-jobs"
        records = pair(repo, 20.0, 2.0)
        for r in records:
            if r["tool"] == "vxc":
                r["jobId"] += "-other-runner"
        summary, report = run_agg(records, [repo])
        row = by_repo(summary)[repo]
        self.assertFalse(row["comparable"])
        self.assertEqual(row["notComparableKind"], "unpaired")
        self.assertIn("not measured in the same job", row["reason"])
        self.assertIsNone(row["cold"])
        self.assertEqual(summary["overall"]["unpairedRepos"], 1)
        self.assertIn("not paired in one job: 1", report)

    def test_records_without_a_job_are_not_paired(self):
        repo = "x/legacy-jobs"
        records = pair(repo, 20.0, 2.0)
        for r in records:
            r.pop("jobId")
        summary, _ = run_agg(records, [repo])
        self.assertEqual(by_repo(summary)[repo]["notComparableKind"], "unpaired")

    def test_order_inside_the_job_must_be_counterbalanced(self):
        repo = "x/fixed-order"
        records = pair(repo, 20.0, 2.0)
        for r in records:
            r["jobOrder"] = 1 if r["tool"] == "golangci" else 2
        summary, _ = run_agg(records, [repo])
        row = by_repo(summary)[repo]
        self.assertFalse(row["comparable"])
        self.assertEqual(row["notComparableKind"], "too-few-runs")
        self.assertIn("counterbalanced plan", row["reason"])
        self.assertEqual([x["run"] for x in row["excludedRuns"]], [2, 2])

    def test_counterbalanced_pairs_alternate_the_first_tool(self):
        records = pair("x/order", 20.0, 2.0, runs=(1, 2, 3, 4))
        first = {r["run"]: r["tool"] for r in records if r["jobOrder"] == 1}
        self.assertEqual(first, {1: "golangci", 2: "vxc", 3: "golangci", 4: "vxc"})
        summary, _ = run_agg(records, ["x/order"], runs=4)
        self.assertTrue(by_repo(summary)["x/order"]["comparable"])

    def test_aa_controls_pair_only_inside_their_own_job(self):
        repos = ["x/aa1", "x/aa2"]
        records = sum((pair(repo, 20.0, 10.0, aa=True) for repo in repos), [])
        summary, _ = run_agg(records, repos)
        self.assertTrue(summary["aa"]["assessed"])
        for r in records:
            if r["slot"] == "aa":
                r["jobId"] += "-other-runner"
        summary, _ = run_agg(records, repos)
        self.assertFalse(summary["aa"]["assessed"])
        self.assertTrue(all("same job" in x["reason"] for x in summary["aa"]["excludedJobs"]))
        self.assertTrue(by_repo(summary)["x/aa1"]["comparable"])

    def test_disjoint_waves_are_not_pairs_even_on_the_same_cpu(self):
        repo = "x/disjoint-waves"
        records = [record(repo, "golangci", n, wall=20.0) for n in (1, 2)]
        records.extend(record(repo, "vxc", n, wall=2.0) for n in (3, 4))
        summary, _ = run_agg(records, [repo], runs=4)
        row = by_repo(summary)[repo]
        self.assertFalse(row["comparable"])
        self.assertIsNone(row["noop"])

    def test_same_cpu_model_cannot_hide_mismatched_go_parallelism(self):
        repo = "x/parallelism"
        for other in (1, None):
            with self.subTest(other=other):
                records = pair(repo, 20.0, 2.0)
                for r in records:
                    value = 4 if r["tool"] == "golangci" else other
                    if value is not None:
                        r["machine"]["goMaxProcsEnv"] = value
                summary, _ = run_agg(records, [repo])
                row = by_repo(summary)[repo]
                self.assertFalse(row["comparable"])
                self.assertIn("GOMAXPROCS differs", row["reason"])
                self.assertIsNone(row["cold"])

    def test_controls_do_not_calibrate_different_go_parallelism(self):
        repos = ["x/control-1", "x/control-2", "x/measured"]
        records = sum((pair(repo, 20.0, 2.0, aa=repo != repos[2]) for repo in repos), [])
        for r in records:
            r["machine"]["goMaxProcsEnv"] = 4 if r["repo"] == repos[2] else 1
        summary, _ = run_agg(records, repos)
        self.assertTrue(summary["aa"]["assessed"])
        row = by_repo(summary)[repos[2]]
        self.assertEqual(row["cold"]["verdict"]["wall"], "not assessed")
        self.assertEqual(row["cold"]["noiseBand"], {})

    def test_invalid_go_parallelism_is_not_treated_as_legacy(self):
        repo = "x/invalid-parallelism"
        for value in (0, True, "4"):
            with self.subTest(value=value):
                records = pair(repo, 20.0, 2.0)
                for r in records:
                    r["machine"]["goMaxProcsEnv"] = value
                summary, _ = run_agg(records, [repo])
                row = by_repo(summary)[repo]
                self.assertIn("invalid GOMAXPROCS", row["reason"])
                self.assertIsNone(row["cold"])

    def test_cannot_mix_workloads_across_otherwise_matched_waves(self):
        repo = "x/workload-drift"
        records = pair(repo, 20.0, 2.0, runs=(1, 2, 3, 4, 5))
        for rec in records:
            if rec["run"] == 5:
                rec["fixtureWorkloadRevision"] = "fixture/extra-package"
        summary, report = run_agg(records, [repo], runs=5)
        row = by_repo(summary)[repo]
        self.assertFalse(row["comparable"])
        self.assertEqual(row["notComparableKind"], "same-work")
        self.assertIn("differs across matched waves", row["reason"])
        self.assertIn("differs across matched waves", report)
        for phase in PHASES:
            self.assertIsNone(row[phase])
        self.assertEqual(len(row["excludedRuns"]), 10)

    def test_cannot_calibrate_aa_from_a_mixed_workload(self):
        repo = "x/aa-workload-drift"
        records = pair(repo, 20.0, 2.0, runs=(1, 2, 3), aa=True)
        for rec in records:
            if rec["run"] == 2:
                rec["fixtureWorkloadRevision"] = "fixture/extra-package"
        summary, _ = run_agg(records, [repo])
        controls = summary["aa"]["repos"][repo]["tools"]
        self.assertEqual(controls["vxc"]["mainRuns"], 0)
        self.assertEqual(controls["golangci"]["aaRuns"], 0)
        self.assertFalse(summary["aa"]["assessed"])
        excluded = summary["aa"]["excludedJobs"]
        self.assertEqual(len(excluded), 12)
        self.assertTrue(all("differs across matched waves" in e["reason"] for e in excluded))

    def test_duplicate_wave_cannot_count_twice(self):
        repo = "x/duplicate-wave"
        records = pair(repo, 20.0, 2.0, runs=(1,)) * 3
        summary, _ = run_agg(records, [repo], runs=3)
        row = by_repo(summary)[repo]
        self.assertFalse(row["comparable"])
        self.assertIsNone(row["cold"])

    def test_disjoint_aa_slots_do_not_set_a_noise_band(self):
        repo = "x/disjoint-aa"
        records = pair(repo, 20.0, 10.0, runs=(1, 2, 3))
        records += [record(repo, tool, n, slot="aa") for tool in ("golangci", "vxc")
                    for n in (4, 5)]
        summary, _ = run_agg(records, [repo], runs=5)
        self.assertTrue(by_repo(summary)[repo]["comparable"])
        self.assertFalse(summary["aa"]["assessed"])
        self.assertIsNone(summary["aa"]["noiseBand"]["cold"]["wall"])

    def test_ratio_uses_paired_samples_not_independent_medians(self):
        repo = "x/paired-ratios"
        records = [record(repo, tool, wave, wall=seconds)
                   for tool, timings in (("golangci", (1, 100, 200)), ("vxc", (2, 1, 100)))
                   for wave, seconds in enumerate(timings, 1)]
        summary, _ = run_agg(records, [repo], runs=3)
        row = by_repo(summary)[repo]
        self.assertTrue(row["comparable"])
        self.assertEqual(row["cold"]["ratio"]["wall"], 2.0)
        self.assertEqual(summary["globalModalCpuOnly"]["cold"]["wall"]["stats"]["median"], 2.0)

    def test_one_aa_repository_does_not_release_a_direction(self):
        recs = pair("x/aa", 20.0, 10.0, runs=(1, 2, 3), aa=True)
        summary, _ = run_agg(recs, ["x/aa"], runs=3)
        self.assertFalse(summary["aa"]["assessed"])
        self.assertEqual(by_repo(summary)["x/aa"]["cold"]["verdict"]["wall"], "not assessed")

    def test_same_job_noise_band_applies_on_another_cpu_but_not_another_binary(self):
        recs = pair("x/aa1", 20.0, 10.0, runs=(1, 2, 3), aa=True)
        recs += pair("x/aa2", 20.0, 10.0, runs=(1, 2, 3), aa=True)
        other_cpu = pair("x/other-cpu", 20.0, 10.0, runs=(1, 2, 3))
        for r in other_cpu:
            r["machine"]["cpuModel"] = "another CPU"
        other_binary = pair("x/other-binary", 20.0, 10.0, runs=(1, 2, 3))
        for r in other_binary:
            r["golangciSha256"] = "f" * 64
        repos = ["x/aa1", "x/aa2", "x/other-cpu", "x/other-binary"]
        summary, _ = run_agg(recs + other_cpu + other_binary, repos, runs=3)
        rows = by_repo(summary)
        self.assertEqual(rows["x/aa1"]["cold"]["verdict"]["wall"], "vxc faster")
        self.assertEqual(rows["x/other-cpu"]["cold"]["verdict"]["wall"], "vxc faster")
        self.assertEqual(rows["x/other-binary"]["cold"]["verdict"]["wall"], "not assessed")

    def test_native_noise_band_is_not_used_for_fallback(self):
        recs = pair("x/aa1", 20.0, 10.0, runs=(1, 2, 3), aa=True)
        recs += pair("x/aa2", 20.0, 10.0, runs=(1, 2, 3), aa=True)
        recs += pair("x/fallback", 20.0, 10.0, runs=(1, 2, 3), delegated=True)
        summary, _ = run_agg(recs, ["x/aa1", "x/aa2", "x/fallback"], runs=3)
        rows = by_repo(summary)
        self.assertEqual(rows["x/aa1"]["cold"]["verdict"]["wall"], "vxc faster")
        self.assertEqual(rows["x/fallback"]["cold"]["verdict"]["wall"], "not assessed")

    def test_mixed_vxc_execution_cannot_produce_a_ratio(self):
        recs = pair("x/mixed", 20.0, 10.0, runs=(1, 2, 3))
        for r in recs:
            if r["tool"] == "vxc" and r["run"] == 2:
                r["cold"].update(delegated=True, peerExecs=2, peerLintRuns=1)
        summary, _ = run_agg(recs, ["x/mixed"], runs=3)
        row = by_repo(summary)["x/mixed"]
        self.assertIsNone(row["cold"]["ratio"]["wall"])
        self.assertIsNotNone(row["noop"]["ratio"]["wall"])

    def test_missing_peer_trace_cannot_be_called_native(self):
        recs = pair("x/unproven", 20.0, 10.0, runs=(1, 2, 3))
        for r in recs:
            if r["tool"] == "vxc" and r["run"] == 2:
                r["noop"].pop("peerExecs")
        summary, _ = run_agg(recs, ["x/unproven"], runs=3)
        self.assertFalse(by_repo(summary)["x/unproven"]["comparable"])

    def test_reported_peer_counts_must_match_the_archived_trace(self):
        recs = pair("x/damaged-proof", 20.0, 10.0, runs=(1, 2, 3))
        summary, _ = run_agg(recs, ["x/damaged-proof"], runs=3, damage_trace=True)
        row = by_repo(summary)["x/damaged-proof"]
        self.assertFalse(row["comparable"])
        self.assertIn("archived peer execution trace", row["reason"])

    def test_headline_keeps_fallback_out_of_native_ratios(self):
        recs = pair("x/native", 20.0, 10.0, runs=(1, 2, 3))
        recs += pair("x/fallback", 20.0, 1.0, runs=(1, 2, 3), delegated=True)
        summary, _ = run_agg(recs, ["x/native", "x/fallback"], runs=3)
        self.assertEqual(summary["overall"]["cold"]["wall"]["stats"]["median"], 2.0)
        self.assertEqual(summary["overall"]["fallback"]["cold"]["wall"]["stats"]["median"], 20.0)

    def test_same_cpu_does_not_pair_different_toolchain_binaries(self):
        recs = pair("x/mixed-binaries", 20.0, 10.0, runs=(1, 2, 3))
        for r in recs:
            if r["tool"] == "vxc":
                r["vxlintSha256"] = "e" * 64
        summary, _ = run_agg(recs, ["x/mixed-binaries"], runs=3)
        row = by_repo(summary)["x/mixed-binaries"]
        self.assertFalse(row["comparable"])
        self.assertIn("binary or measurement mode differs", row["reason"])

    def test_same_unplanned_pin_on_both_tools_is_not_enough(self):
        recs = pair("x/bad-pin", 20.0, 10.0, runs=(1, 2, 3))
        for r in recs:
            r["commit"] = "not planned"
        summary, _ = run_agg(recs, ["x/bad-pin"], runs=3)
        self.assertIn("differs from frozen plan", by_repo(summary)["x/bad-pin"]["reason"])

    def test_edited_pair_can_change_diagnostics_from_cold_but_not_from_partner(self):
        repo = "x/changed-output"
        records = pair(repo, 20.0, 10.0)
        for r in records:
            for name in ("edit", "noop"):
                r[name].update(findings=4, totalFindings=4, byLinter={"unused": 4})
        summary, _ = run_agg(records, [repo])
        self.assertTrue(by_repo(summary)[repo]["comparable"])
        for r in records:
            if r["tool"] == "vxc":
                for name in ("edit", "noop"):
                    r[name]["findingsSha256"] = "changed"
        summary, _ = run_agg(records, [repo])
        self.assertIn("edit normalized diagnostics differ between tools", by_repo(summary)[repo]["reason"])

    def test_corrupt_archived_diagnostics_cannot_qualify(self):
        repo = "x/corrupt"
        summary, _ = run_agg(pair(repo, 20.0, 10.0), [repo], damage_findings=True)
        self.assertIn("archived findings do not match metrics", by_repo(summary)[repo]["reason"])

    def test_same_unplanned_release_on_both_tools_is_not_enough(self):
        repo = "x/wrong-release"
        records = pair(repo, 20.0, 10.0)
        for r in records:
            r["vxcCommit"] = "1" * 40
        summary, _ = run_agg(records, [repo])
        self.assertIn("does not match frozen release", by_repo(summary)[repo]["reason"])

    def test_two_pairs_are_diagnostics_only(self):
        repo = "x/two"
        summary, _ = run_agg(pair(repo, 20.0, 10.0, runs=(1, 2)), [repo])
        row = by_repo(summary)[repo]
        self.assertEqual(row["notComparableKind"], "too-few-runs")
        self.assertIsNone(row["edit"])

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

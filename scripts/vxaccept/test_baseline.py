"""Regression tests for the committed baselines: import placement, idempotence, conflicts and same-machine lookup."""
import gzip
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(file))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


imp = load("baseline_import", "baseline_import.py")
look = load("baseline_lookup", "baseline_lookup.py")
promote = load("result_promote", "result_promote.py")

EPYC = {"cpuModel": "AMD EPYC 7763 64-Core Processor", "vcpus": 4, "ramMiB": 15983, "kernel": "7.0.0-1020-azure",
        "goMaxProcsEnv": 4}
XEON = dict(EPYC, cpuModel="Intel(R) Xeon(R) 6975P-C")
PREP = {"configSha256": "c", "workloadSha256": "w", "editSha256": "e"}


def record(tool, run, wall, machine=EPYC, job=1, **extra):
    phase = {"status": "ok", "wallS": wall, "cpuS": wall * 3, "treePeakMiB": 100.0}
    r = {"tool": tool, "repo": "spf13/cobra", "commit": "abc", "config": ".golangci.yml", "preset": None,
         "slot": "main", "jobKind": "tools", "run": run, "jobId": job, "machine": dict(machine), "prep": dict(PREP),
         "runUrl": "https://example/runs/1", "tag": "vxaccept-12345678", "vxcCommit": "1234567890",
         "runnerGoVersion": "go version go1.27.3 linux/amd64",
         "golangciVersion": "golangci-lint has version 2.15.0 built with go1.27.3",
         "golangciSha256": "g" * 64, "vxlintSha256": "v" * 64,
         "cold": dict(phase), "edit": dict(phase, wallS=wall / 10), "noop": dict(phase, wallS=wall / 100)}
    r.update(extra)
    return r


class Import(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "repo-sets").mkdir()
        (self.root / "repo-sets" / "top-test.jsonl").write_text(json.dumps({"repo": "spf13/cobra", "commit": "abc"}) + "\n")
        self.sets = imp.load_repo_sets(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def test_reference_and_vxc_lines_go_to_baselines_and_results_by_go_version(self):
        imp.import_bench_records(self.root, [record("golangci", 1, 10.0), record("vxc", 1, 2.0)], 7, {}, self.sets)
        base = self.root / "baselines/golangci-lint-v2.15.0/go1.27.3/top-test"
        self.assertTrue((base / "timings/spf13__cobra.jsonl").exists())
        self.assertEqual(json.loads((base / "BASELINE.json").read_text())["sha256"], "g" * 64)
        res = self.root / "results/vxc-12345678/go1.27.3/top-test"
        self.assertTrue((res / "records.jsonl").exists())

    def test_tagged_vxc_commit_is_named_by_its_version(self):
        imp.import_bench_records(self.root, [record("vxc", 1, 2.0)], 7, {"1234567890": "v0.4.0"}, self.sets)
        self.assertTrue((self.root / "results/vxc-v0.4.0/go1.27.3/top-test/RESULT.json").exists())

    def test_importing_the_same_run_twice_adds_nothing(self):
        recs = [record("golangci", 1, 10.0), record("golangci", 2, 11.0, job=2)]
        first = imp.import_bench_records(self.root, recs, 7, {}, self.sets)
        again = imp.import_bench_records(self.root, recs, 7, {}, self.sets)
        self.assertEqual(sum(first.values()), 2)
        self.assertEqual(sum(again.values()), 0)

    def test_machine_lines_keep_the_cloud(self):
        imp.import_bench_records(self.root, [record("golangci", 1, 10.0, machine=dict(EPYC, kernel="7.0.0-1018-aws"))], 7, {}, self.sets)
        line = (self.root / "baselines/golangci-lint-v2.15.0/go1.27.3/top-test/timings/spf13__cobra.jsonl").read_text()
        self.assertEqual(json.loads(line)["machine"]["cloud"], "aws")

    def test_a_different_golangci_binary_of_the_same_version_is_refused(self):
        imp.import_bench_records(self.root, [record("golangci", 1, 10.0)], 7, {}, self.sets)
        with self.assertRaises(imp.ImportError_):
            imp.import_bench_records(self.root, [record("golangci", 1, 10.0, golangciSha256="h" * 64, jobId=9)], 8, {}, self.sets)

    def test_a_repository_outside_every_registered_set_is_refused(self):
        with self.assertRaises(imp.ImportError_):
            imp.import_bench_records(self.root, [record("golangci", 1, 10.0, commit="other")], 7, {}, self.sets)

    def test_parity_keeps_the_newest_findings_and_records_a_conflict(self):
        def cell(run, rule, harness):
            d = self.root / f"cells/{run}/spf13__cobra"
            (d / "out").mkdir(parents=True)
            (d / "status.json").write_text(json.dumps({"vxcCommit": "1234567890", "class": "identical", "tag": "t"}))
            (d / "header.txt").write_text("go version go1.27.3 linux/amd64\ngolangci-lint build: go1.27.3 sha256 " + "g" * 64 + "\n")
            (d / "out/comparison-vxc-migrate.json").write_text(json.dumps({"verdict": "identical", "run": run}))
            (d / "out/golangci.json").write_text(json.dumps({
                "repo": "spf13/cobra", "commit": "abc", "inputs": {"harness": harness},
                "tools": [{"name": "golangci-lint", "version": "golangci-lint has version 2.15.0"}],
                "lint": {"findings": [{"rule": rule}]}}))
            return d
        imp.import_parity_cell(self.root, cell(20, "new", "h2"), 20, {}, self.sets)
        imp.import_parity_cell(self.root, cell(10, "old", "h1"), 10, {}, self.sets)
        base = self.root / "baselines/golangci-lint-v2.15.0/go1.27.3/top-test"
        kept = json.loads(gzip.decompress((base / "findings/spf13__cobra.json.gz").read_bytes()))
        self.assertEqual(kept["lint"]["findings"][0]["rule"], "new")
        meta = json.loads((base / "BASELINE.json").read_text())
        self.assertEqual(meta["findingsConflicts"], [{"repo": "spf13/cobra", "kept": 20, "dropped": 10, "sameHarness": False}])
        comps = (self.root / "results/vxc-12345678/go1.27.3/top-test/parity-comparisons.jsonl").read_text().splitlines()
        self.assertEqual(sorted(json.loads(c)["comparison"]["run"] for c in comps), [10, 20])

    def test_stored_findings_are_byte_stable(self):
        self.assertEqual(imp.gzip_bytes(b"x"), imp.gzip_bytes(b"x"))


class Lookup(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()

    def write(self, recs):
        path = Path(self.tmp.name) / "lines.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in recs))
        return path

    def tearDown(self):
        self.tmp.cleanup()

    def test_only_lines_of_the_same_machine_count(self):
        path = self.write([record("golangci", 1, 10.0), record("golangci", 2, 12.0), record("golangci", 3, 11.0),
                           record("golangci", 1, 40.0, machine=XEON)])
        res = look.lookup(path, "golangci", "", EPYC)
        self.assertEqual(res["n"], 3)
        self.assertTrue(res["enough"])
        self.assertEqual(res["phases"]["cold"]["wallS"]["median"], 11.0)
        self.assertEqual(res["phases"]["cold"]["wallS"]["spreadPct"], 20.0)

    def test_a_new_machine_has_no_reference(self):
        path = self.write([record("golangci", 1, 10.0)])
        res = look.lookup(path, "golangci", "", XEON)
        self.assertEqual(res["n"], 0)
        self.assertFalse(res["enough"])

    def test_fewer_than_the_minimum_is_not_enough(self):
        path = self.write([record("golangci", 1, 10.0), record("golangci", 2, 10.5)])
        self.assertFalse(look.lookup(path, "golangci", "", EPYC)["enough"])

    def test_aa_controls_failed_phases_and_other_presets_are_left_out(self):
        bad = record("golangci", 3, 10.0)
        bad["cold"]["status"] = "timeout"
        path = self.write([record("golangci", 1, 10.0, slot="aa", jobKind="aa"), bad,
                           record("golangci", 2, 10.0, preset="staticcheck")])
        self.assertEqual(look.lookup(path, "golangci", "", EPYC)["n"], 0)

    def test_two_workloads_on_one_machine_need_a_choice(self):
        other = record("golangci", 2, 10.0)
        other["prep"]["workloadSha256"] = "w2"
        path = self.write([record("golangci", 1, 10.0), other])
        self.assertIn("problem", look.lookup(path, "golangci", "", EPYC))
        want = {"commit": "abc", "config": ".golangci.yml", "configSha256": "c", "workloadSha256": "w2", "editSha256": "e"}
        self.assertEqual(look.lookup(path, "golangci", "", EPYC, want, 1)["n"], 1)

    def test_ram_is_compared_in_whole_gib(self):
        self.assertEqual(look.machine_key(dict(EPYC, ramMiB=15983)), look.machine_key(dict(EPYC, ramMiB=16010)))


class Promote(unittest.TestCase):
    M = "a" * 40

    def cmp(self, files, behind=0, base=None):
        return {"status": "ahead", "ahead_by": 2, "behind_by": behind, "merge_base": base or self.M,
                "files": [{"filename": f} for f in files]}

    def test_docs_and_release_notes_after_the_measured_commit_keep_the_result(self):
        rel = promote.check(self.M, "v0.5.0", promote.ALLOWED,
                            self.cmp(["docs/guide.md", "changes/v0.5.0.md", "CHANGELOG.md", "README.md"]), "b" * 40)
        self.assertEqual(rel["measuredCommit"], self.M)
        self.assertEqual(rel["commitsAfter"], 2)

    def test_any_code_change_after_the_measured_commit_is_refused(self):
        with self.assertRaises(SystemExit) as e:
            promote.check(self.M, "v0.5.0", promote.ALLOWED, self.cmp(["docs/a.md", "cmd/vxlint/main.go"]), "b" * 40)
        self.assertIn("cmd/vxlint/main.go", str(e.exception))

    def test_a_tag_that_does_not_descend_from_the_measured_commit_is_refused(self):
        with self.assertRaises(SystemExit):
            promote.check(self.M, "v0.5.0", promote.ALLOWED, self.cmp(["docs/a.md"], behind=1, base="c" * 40), "b" * 40)

    def test_a_file_moved_out_of_docs_is_refused(self):
        cmp = self.cmp([])
        cmp["files"] = [{"filename": "docs/x.go", "previous_filename": "lint/x.go"}]
        with self.assertRaises(SystemExit):
            promote.check(self.M, "v0.5.0", promote.ALLOWED, cmp, "b" * 40)

    def test_a_bump_of_vxc_own_module_versions_is_allowed(self):
        cmp = self.cmp(["CHANGELOG.md"])
        cmp["files"].append({"filename": "bench/go.mod", "patch": "@@ -1 +1 @@\n-\tgithub.com/versatile-sh/vxc/kit v0.1.0\n+\tgithub.com/versatile-sh/vxc/kit v0.4.0"})
        cmp["files"].append({"filename": "go.work", "patch": "-\tgithub.com/versatile-sh/vxc/fmt v0.1.0 => ../fmt\n+\tgithub.com/versatile-sh/vxc/fmt v0.4.0 => ../fmt"})
        self.assertEqual(promote.check(self.M, "v0.4.0", promote.ALLOWED, cmp, "b" * 40)["tag"], "v0.4.0")

    def test_a_third_party_dependency_change_is_refused(self):
        cmp = self.cmp([])
        cmp["files"] = [{"filename": "lint/go.mod", "patch": "-\tgolang.org/x/tools v0.30.0\n+\tgolang.org/x/tools v0.31.0"}]
        with self.assertRaises(SystemExit):
            promote.check(self.M, "v0.4.0", promote.ALLOWED, cmp, "b" * 40)

    def test_later_imports_of_a_promoted_commit_go_to_the_release_folder(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            d = root / "results/vxc-v0.5.0/go1.27.3/top"
            d.mkdir(parents=True)
            (d / "RESULT.json").write_text(json.dumps({"vxcCommit": "1234567890", "release": {
                "tag": "v0.5.0", "measuredCommit": "1234567890"}}))
            self.assertEqual(imp.promoted(root), {"1234567890": "v0.5.0"})


if __name__ == "__main__":
    unittest.main()

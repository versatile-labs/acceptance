"""Regression tests for the committed baselines: import placement, idempotence, conflicts and same-machine lookup."""
import gzip
import importlib.util
import json
import subprocess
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
    r = {"schema": "vxaccept-bench/record/3", "tool": tool, "repo": "spf13/cobra", "commit": "abc", "config": ".golangci.yml", "preset": None,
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
        self.base = self.root / "baselines/golangci-lint-v2.15.0/go1.27.3/top-test"

    def tearDown(self):
        self.tmp.cleanup()

    def bench(self, recs, run=7, tags=None):
        return imp.import_bench_records(self.root, recs, run, tags or {}, self.sets)

    def test_each_run_is_one_file_in_baselines_and_one_folder_in_results(self):
        self.bench([record("golangci", 1, 10.0), record("vxc", 1, 2.0)])
        self.assertTrue((self.base / "timings/7.jsonl").exists())
        self.assertEqual(json.loads((self.base / "BASELINE.json").read_text())["sha256"], "g" * 64)
        self.assertTrue((self.root / "results/vxc-12345678/go1.27.3/top-test/runs/7/bench-records.jsonl").exists())

    def test_tagged_vxc_commit_is_named_by_its_version(self):
        self.bench([record("vxc", 1, 2.0)], tags={"1234567890": "v0.4.0"})
        self.assertTrue((self.root / "results/vxc-v0.4.0/go1.27.3/top-test/RESULT.json").exists())

    def test_importing_the_same_run_twice_adds_nothing(self):
        recs = [record("golangci", 1, 10.0), record("golangci", 2, 11.0, job=2)]
        first, _ = self.bench(recs)
        again, _ = self.bench(recs)
        self.assertEqual(sum(first.values()), 2)
        self.assertEqual(sum(again.values()), 0)

    def test_vxtest_import_skips_blank_lines_and_sorts_repetitions_numerically(self):
        directory = self.root / "artifacts"
        rows = [{"schema": "vxtest-bench/record/1", "repo": "spf13/cobra", "goVersion": "go1.27.3",
                 "rep": rep, "tool": tool} for rep in (2, 10) for tool in ("go", "vx")]
        for row in rows:
            artifact = directory / f"vxtbench-r{row['rep']}-spf13__cobra" / "timings.jsonl"
            artifact.parent.mkdir(parents=True, exist_ok=True)
            with artifact.open("a") as stream:
                stream.write("\n" + json.dumps(row) + "\n  \n")
        self.assertEqual(imp.import_vxtest_dir(self.root, directory, 7), len(rows))
        timing = self.root / "baselines/go-test/go1.27.3/vxtest-bench/timings/7.jsonl"
        self.assertEqual([json.loads(line) for line in timing.read_text().splitlines()], rows)

    def test_machine_lines_keep_the_cloud(self):
        self.bench([record("golangci", 1, 10.0, machine=dict(EPYC, kernel="7.0.0-1018-aws"))])
        self.assertEqual(json.loads((self.base / "timings/7.jsonl").read_text())["machine"]["cloud"], "aws")

    def test_import_preserves_optional_native_fingerprint(self):
        native = "a" * 64
        _, refused = self.bench([record("golangci", 1, 10.0, native=native), record("golangci", 2, 11.0)])
        self.assertEqual(refused, [])
        rows = look.read_lines(self.base, "spf13/cobra")
        self.assertEqual(rows[0]["native"], native)
        self.assertNotIn("native", rows[1])

    def test_import_preserves_preflight_kind(self):
        _, refused = self.bench([record("golangci", 1, 10.0, preflight="list"), record("golangci", 2, 11.0)])
        self.assertEqual(refused, [])
        rows = look.read_lines(self.base, "spf13/cobra")
        self.assertEqual(rows[0]["preflight"], "list")
        self.assertNotIn("preflight", rows[1])

    def test_a_different_golangci_binary_of_the_same_version_is_refused(self):
        self.bench([record("golangci", 1, 10.0)])
        with self.assertRaises(imp.ImportError_):
            self.bench([record("golangci", 1, 10.0, golangciSha256="h" * 64)], run=8)

    def test_a_repository_outside_every_registered_set_is_refused(self):
        with self.assertRaises(imp.ImportError_):
            self.bench([record("golangci", 1, 10.0, commit="other")])

    def test_another_method_a_flagged_line_and_a_reused_reference_never_become_reference_data(self):
        recs = [record("golangci", 1, 10.0, schema="vxaccept-bench/record/2"),
                record("golangci", 2, 10.0, job=2, findingsProblems=["cold: fingerprint differs"]),
                record("golangci", 3, 10.0, job=3, stored={"n": 3}),
                record("golangci", 4, 10.0, job=4)]
        counts, refused = self.bench(recs)
        self.assertEqual(sum(counts.values()), 1)
        self.assertEqual(sorted(x["run"] for x in refused), [1, 2, 3])

    def test_vet_needs_the_effective_go_version_and_binary_hash(self):
        runner = "go version go1.27.3 linux/amd64"
        selected = "go version go1.27.4 linux/amd64"
        vet = record("govet", 1, 10, goVersion=selected, peerVersion="go vet of " + selected, peerSha256="a" * 64)
        counts, refused = self.bench([vet, dict(vet, goVersion=runner, peerVersion="go vet of " + runner),
                                      dict(vet, peerVersion="go vet of " + runner), dict(vet, goVersion=None),
                                      dict(vet, peerVersion=None), dict(vet, peerSha256=None), dict(vet, peerSha256="bad"),
                                      dict(vet, goVersion="unknown", peerVersion="go vet of unknown")])
        self.assertEqual(len(refused), 6)
        self.assertTrue(all("vet" in x["reason"] for x in refused))
        self.assertEqual(sorted(counts), [f"baselines/govet-go1.27.{v}/go1.27.3/top-test/timings/7.jsonl" for v in (3, 4)])

    def cell(self, run, rule, harness, stored=None):
        d = self.root / f"cells/{run}/vxaccept-spf13__cobra/spf13__cobra"
        (d / "out").mkdir(parents=True)
        (d / "sides").mkdir()
        (d / "status.json").write_text(json.dumps({"vxcCommit": "1234567890", "class": "identical", "tag": "t"}))
        (d / "header.txt").write_text("go version go1.27.3 linux/amd64\ngolangci-lint build: go1.27.3 sha256 " + "g" * 64 + "\n")
        (d / "sides/golangci.status.json").write_text(json.dumps({"class": "ok", "stored": stored} if stored else {"class": "ok"}))
        (d / "out/comparison-vxc-migrate.json").write_text(json.dumps({"verdict": "identical", "run": run}))
        (d / "out/golangci.json").write_text(json.dumps({
            "repo": "spf13/cobra", "commit": "abc", "inputs": {"harness": harness},
            "tools": [{"name": "golangci-lint", "version": "golangci-lint has version 2.15.0"}],
            "lint": {"findings": [{"rule": rule}]}}))
        return self.root / f"cells/{run}"

    def parity(self, run, rule, harness, stored=None):
        return imp.import_parity_dir(self.root, self.cell(run, rule, harness, stored), Path("/none"), run, {}, self.sets)

    def findings(self):
        return json.loads(gzip.decompress((self.base / "findings/spf13__cobra.json.gz").read_bytes()))

    def test_parity_keeps_the_newest_findings_and_records_the_conflict_in_either_order(self):
        self.parity(20, "new", "h2")
        self.parity(10, "old", "h1")
        self.assertEqual(self.findings()["lint"]["findings"][0]["rule"], "new")
        res = self.root / "results/vxc-12345678/go1.27.3/top-test/runs"
        self.assertEqual(json.loads((res / "10/findings-conflicts.jsonl").read_text()),
                         {"repo": "spf13/cobra", "kept": 20, "dropped": 10, "sameHarness": False})
        self.parity(30, "newest", "h2")
        self.assertEqual(self.findings()["lint"]["findings"][0]["rule"], "newest")
        self.assertEqual(json.loads((res / "30/findings-conflicts.jsonl").read_text())["dropped"], 20)

    def test_a_cell_that_reused_stored_findings_does_not_replace_them(self):
        self.parity(20, "measured", "h2")
        self.parity(30, "reused", "h3", stored={"run": 20})
        self.assertEqual(self.findings()["lint"]["findings"][0]["rule"], "measured")
        line = json.loads((self.root / "results/vxc-12345678/go1.27.3/top-test/runs/30/parity.jsonl").read_text())
        self.assertEqual(line["golangciSide"], {"stored": {"run": 20}})

    def test_parity_comparisons_are_kept_per_run(self):
        self.parity(20, "a", "h")
        self.parity(21, "a", "h")
        res = self.root / "results/vxc-12345678/go1.27.3/top-test/runs"
        self.assertEqual([json.loads(l)["comparison"]["run"] for l in (res / "21/parity-comparisons.jsonl").read_text().splitlines()], [21])
        self.assertTrue((res / "20/parity-comparisons.jsonl").exists())

    def test_stored_findings_are_byte_stable(self):
        self.assertEqual(imp.gzip_bytes(b"x"), imp.gzip_bytes(b"x"))


class Lookup(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()

    def write(self, recs):
        return recs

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

    def test_read_run_lines_only_loads_numeric_runs_before_cutoff(self):
        base = Path(self.tmp.name)
        timings = base / "timings"
        timings.mkdir()
        row = record("golangci", 1, 10.0)
        (timings / "9.jsonl").write_text(json.dumps(row))
        (timings / "10.jsonl").write_text(json.dumps(row))
        for run in ("11", "12", "unknown"):
            (timings / f"{run}.jsonl").write_text(f'{{"repo": "{row["repo"]}"')
        self.assertEqual(list(look.read_run_lines(base, row["repo"], before_run=11)), [(9, row), (10, row)])

    def test_cli_lookup_uses_only_the_selected_preflight_kind(self):
        base = Path(self.tmp.name)
        timings = base / "timings"
        timings.mkdir()
        old = record("golangci", 1, 12.0)
        new = record("golangci", 1, 5.0, preflight="list")
        (timings / "1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in (old, new)))
        live = base / "record.json"
        machine = base / "machine.json"
        machine.write_text(json.dumps(EPYC))
        command = ["python3", look.__file__, base, old["repo"], "--machine", machine, "--min", "1"]

        def assert_match(options, row):
            result = subprocess.run(command + options, check=True, capture_output=True, text=True)
            match = json.loads(result.stdout)
            self.assertEqual(match["n"], 1)
            self.assertEqual(match["phases"]["cold"]["wallS"]["median"], row["cold"]["wallS"])

        for options, row in (([], new), (["--preflight", "list"], new), (["--preflight", "legacy"], old)):
            with self.subTest(options=options):
                assert_match(options, row)
        for row, opposite in ((old, "list"), (dict(old, preflight=None), "list"), (new, "legacy")):
            with self.subTest(record=row):
                live.write_text(json.dumps(row))
                assert_match(["--record", live, "--preflight", opposite], row)

    def test_native_does_not_change_lookup_even_for_duplicate_jobs(self):
        rows = [record("golangci", i, 10.0 + i, job=i) for i in range(1, 4)]
        rows.append(rows[0])
        with_native = [dict(r, native=str(i) * 64) for i, r in enumerate(rows)]
        for distinct in (False, True):
            with self.subTest(distinct_jobs=distinct):
                before = look.lookup(rows, "golangci", "", EPYC, distinct_jobs=distinct)
                after = look.lookup(with_native, "golangci", "", EPYC, distinct_jobs=distinct)
                self.assertTrue(before["enough"])
                self.assertEqual(json.dumps(before, sort_keys=True), json.dumps(after, sort_keys=True))

    def test_lines_of_other_methods_flagged_or_reused_are_left_out(self):
        path = self.write([record("golangci", 1, 10.0, schema="old"), record("golangci", 2, 10.0, workloadProblem="x"),
                           record("golangci", 3, 10.0, stored={"n": 3})])
        self.assertEqual(look.lookup(path, "golangci", "", EPYC)["n"], 0)

    def test_lines_of_one_repository_are_read_from_every_run_file(self):
        d = Path(self.tmp.name) / "b"
        (d / "timings").mkdir(parents=True)
        (d / "timings/1.jsonl").write_text(json.dumps(record("golangci", 1, 10.0), separators=(",", ":")) + "\n")
        other = record("golangci", 1, 10.0, repo="spf13/cobra-cli")
        (d / "timings/2.jsonl").write_text(json.dumps(record("golangci", 2, 11.0), separators=(",", ":")) + "\n"
                                           + json.dumps(other, separators=(",", ":")) + "\n")
        self.assertEqual(len(look.read_lines(d, "spf13/cobra")), 2)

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
        self.assertEqual(look.lookup(path, "golangci", "", EPYC, look.workload(other), 1)["n"], 1)

    def test_another_golangci_binary_or_go_is_not_the_same_reference(self):
        rows = [record("golangci", i, 10.0 + i, goVersion="go1.27.3") for i in (1, 2, 3)]
        tools = look.toolchain(rows[0])
        self.assertTrue(look.lookup(rows, "golangci", "", EPYC, look.workload(rows[0]), 3, tools)["enough"])
        other = dict(tools, golangciSha256="h" * 64)
        self.assertEqual(look.lookup(rows, "golangci", "", EPYC, None, 3, other)["n"], 0)
        self.assertEqual(look.lookup(rows, "golangci", "", EPYC, None, 3, dict(tools, goVersion="go1.28.0"))["n"], 0)

    def test_the_median_line_is_a_real_measured_line(self):
        rows = [record("golangci", i, w, runUrl=f"https://example/runs/{i}") for i, w in ((1, 12.0), (2, 10.0), (3, 11.0))]
        self.assertEqual(look.lookup(rows, "golangci", "", EPYC)["medianLine"]["runUrl"], "https://example/runs/3")

    def test_ram_is_compared_in_whole_gib(self):
        self.assertEqual(look.machine_key(dict(EPYC, ramMiB=15983)), look.machine_key(dict(EPYC, ramMiB=16010)))


class History(unittest.TestCase):
    def test_history_only_rebuilds_from_local_results(self):
        with TemporaryDirectory() as d:
            base = Path(d, "results/vxc-12345678/go1.27.3/top100")
            run = base / "runs/42"
            run.mkdir(parents=True)
            (run / "bench-records.jsonl").touch()
            (base / "RESULT.json").write_text(json.dumps({"vxcCommit": "12345678", "go": "go1.27.3", "repoSet": "top100"}))
            path = Path(d, "results/HISTORY.md")
            path.write_text("<<<<<<< stale")
            self.assertEqual(imp.main(["--root", d, "--history-only"]), 0)
            self.assertIn("[42](https://github.com/versatile-labs/acceptance/actions/runs/42)", path.read_text())
            self.assertNotIn("<<<<<<<", path.read_text())

    def test_a_partial_rerun_keeps_the_other_repositories_classes(self):
        with TemporaryDirectory() as d:
            base = Path(d, "results", "vxc-12345678", "go1.27.3", "top100")
            for run, rows in (("100", [("a/a", "identical"), ("b/b", "known")]), ("200", [("a/a", "real difference")])):
                (base / "runs" / run).mkdir(parents=True)
                (base / "runs" / run / "parity.jsonl").write_text("".join(json.dumps({"repo": r, "class": c}) + "\n" for r, c in rows))
            (base / "RESULT.json").write_text(json.dumps({"vxcCommit": "1234567890ab", "go": "go1.27.3", "repoSet": "top100"}))
            imp.history(Path(d))
            self.assertIn("| known 1, real difference 1 |", Path(d, "results", "HISTORY.md").read_text())


class CommittedData(unittest.TestCase):
    def test_every_committed_gz_is_a_git_lfs_pointer(self):
        root = Path(__file__).resolve().parents[2]
        ls = subprocess.run(["git", "-C", str(root), "ls-files", "-s", "--", "baselines", "results"],
                            capture_output=True, text=True)
        if ls.returncode != 0:
            self.skipTest("not a git checkout")
        blobs = [line.split()[1] for line in ls.stdout.splitlines() if line.endswith(".gz")]
        if not blobs:
            self.skipTest("no committed findings")
        out = subprocess.run(["git", "-C", str(root), "cat-file", "--batch"], input=("\n".join(blobs) + "\n").encode(),
                             capture_output=True).stdout
        self.assertEqual(out.count(b"version https://git-lfs.github.com/spec/v1"), len(blobs),
                         "a findings .gz was committed as a binary; add it with the Git LFS filter")


class PromoteReview(unittest.TestCase):
    def files(self, *names):
        return [{"filename": n, "status": "modified", "patch": "+x"} for n in names]

    def test_code_under_docs_or_an_embedded_markdown_is_blocked(self):
        bad = promote.blocked(self.files("docs/tools/gen.go", "changes/x.sh", "internal/rules/prompt.md",
                                         "lint/testdata/golden.md", "docs/site/app.ts"), promote.ALLOWED)
        self.assertEqual(len(bad), 5)

    def test_release_files_of_v0_4_0_pass(self):
        ok = self.files("CHANGELOG.md", "changes/release-0.4.0.md", "docs/site/content/docs/guide/releases.mdx")
        self.assertEqual(promote.blocked(ok, promote.ALLOWED), [])

    def test_only_own_module_versions_and_local_replaces_count_as_a_bump(self):
        def bump(*lines):
            return promote.own_version_bump({"filename": "go.mod", "patch": "\n".join(lines)})
        self.assertTrue(bump("-\tgithub.com/versatile-sh/vxc/kit v0.1.0", "+\tgithub.com/versatile-sh/vxc/kit v0.4.0 // indirect"))
        self.assertTrue(bump("+\tgithub.com/versatile-sh/vxc/fmt v0.4.0 => ../fmt", "+github.com/versatile-sh/vxc/fmt v0.4.0/go.mod h1:abc+/=",
                             "+github.com/versatile-sh/vxc/fmt v0.4.0 h1:abc="))
        self.assertFalse(bump("+replace github.com/versatile-sh/vxc/fmt => github.com/other/fmt v1.0.0"))
        self.assertFalse(bump("+\tgithub.com/versatile-sh/vxc/fmt v0.4.0 => github.com/other/fmt v1.0.0"))
        self.assertFalse(bump("+\tgithub.com/versatile-sh/vxc/kit v0.4.0", "+\tgolang.org/x/tools v0.30.0"))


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

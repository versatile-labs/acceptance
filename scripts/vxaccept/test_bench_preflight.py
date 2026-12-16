from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bench_preflight import compare, optional_file, seconds, summary


class PreflightComparison(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def record(self, repo, export=(b"{}\n", b"main.go\n"), no_export=(b"{}\n", b"main.go\n")):
        paths = {}
        exits = {}
        for mode, outputs, wall in (("export", export, "2.500"), ("no-export", no_export, "0.125")):
            work = self.root / repo / mode
            out = work / "out"
            out.mkdir(parents=True, exist_ok=True)
            paths[mode] = work
            if outputs is None:
                exits[mode] = 1
                continue
            if isinstance(outputs, int):
                exits[mode] = 1
                (out / "go-list.exit").write_text(f"{outputs}\n")
            else:
                exits[mode] = 0
                (out / "go-list.exit").write_text("0\n")
                (out / "workload.json").write_bytes(outputs[0])
                (work / "edit-file").write_bytes(outputs[1])
            (out / "go-list.seconds").write_text(f"{wall}\n")
        return compare(repo, paths, exits)

    def test_wall_time_reads_the_last_line_in_any_decimal_format(self):
        path = self.root / "go-list.seconds"
        path.write_text("+ list_packages\n+ cd /work\n0,031\n")
        self.assertEqual(optional_file(path, seconds), 0.031)
        path.write_text("")
        self.assertIsNone(optional_file(path, seconds))

    def test_compare_requires_byte_identical_workload_and_edit(self):
        equal = self.record("fixture/equal")
        self.assertTrue(equal["equal"])
        self.assertEqual(equal["export"]["workloadSha256"], sha256(b"{}\n").hexdigest())
        self.assertEqual(equal["no-export"]["editFile"], "main.go")
        self.assertEqual(equal["no-export"]["wallSeconds"], 0.125)
        for name, output in (("workload", (b"{}", b"main.go\n")),
                             ("edit", (b"{}\n", b"main.go"))):
            with self.subTest(output=name):
                self.assertFalse(self.record(f"fixture/{name}", no_export=output)["equal"])

    def test_failed_and_unattempted_lists_have_distinct_records(self):
        row = self.record("fixture/failed", export=2, no_export=None)
        self.assertFalse(row["equal"])
        self.assertEqual(row["export"]["goListExitCode"], 2)
        self.assertEqual(row["export"]["wallSeconds"], 2.5)
        self.assertIsNone(row["export"]["workloadSha256"])
        self.assertIsNone(row["no-export"]["goListExitCode"])
        self.assertIsNone(row["no-export"]["wallSeconds"])

    def test_summary_counts_planned_repos_and_sums_attempted_lists(self):
        rows = [
            self.record("fixture/equal"),
            self.record("fixture/different", no_export=(b"[]\n", b"main.go\n")),
            self.record("fixture/compile-failed", export=2),
            self.record("fixture/setup-failed", export=None, no_export=None),
        ]
        plan = {"repos": [{"repo": repo} for repo in [*(row["repo"] for row in rows), "fixture/missing"]]}
        self.assertEqual(summary(plan, rows).splitlines()[2:], [
            "- Repositories planned: 5",
            "- Equal: 1/5",
            "- Different outputs (1): `fixture/different`",
            "- Missing records (1): `fixture/missing`",
            "- Failures with `export` (2): `fixture/compile-failed`, `fixture/setup-failed`",
            "- Total Go list wall time with `export`: 7.500 s",
            "- Failures with `no-export` (1): `fixture/setup-failed`",
            "- Total Go list wall time with `no-export`: 0.375 s",
            "- Wall times are informational: `export` runs first, so `no-export` starts warmer.",
        ])

    def test_summary_rejects_duplicate_and_unplanned_records(self):
        row = self.record("fixture/equal")
        with self.assertRaisesRegex(ValueError, "unexpected or duplicate"):
            summary({"repos": [{"repo": row["repo"]}]}, [row, row])
        with self.assertRaisesRegex(ValueError, "unexpected or duplicate"):
            summary({"repos": []}, [row])

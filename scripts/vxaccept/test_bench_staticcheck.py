"""bench-staticcheck.py: same-job ratios of golangci-lint and standalone staticcheck against vxc, A/A tie band, parity."""

import gzip
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("bench_staticcheck", HERE / "bench-staticcheck.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

MACHINE = {"runnerLabel": "ubuntu-latest", "cpuModel": "cpu", "vcpus": 4, "ramMiB": 16000, "os": "Ubuntu",
           "imageOS": "ubuntu24", "imageVersion": "1", "kernel": "k", "goMaxProcsEnv": 4}
GL_ROW = ["<REPO>/a.go", 3, 1, "staticcheck", "SA1019: x is deprecated"]
QF_ROW = ["<REPO>/a.go", 9, 1, "staticcheck", "QF1008: could remove embedded field"]
NOLINT_ROW = ["<REPO>/b.go", 5, 2, "staticcheck", "SA1029: should not use built-in type string as key"]


def sample(wall, cpu, mem, rss, rows, vxc=False, mode="native"):
    out = {"status": "ok", "jsonValid": True, "wallS": wall, "cpuS": cpu, "memMiB": mem, "rssMiB": rss,
           "totalFindings": len(rows), "findingsSha256": "h" + str(sorted(rows)), "exit": int(bool(rows))}
    if vxc:
        out.update(peerExecs=0 if mode == "native" else 1, peerLintRuns=0 if mode == "native" else 1)
    return out


def write(root, name, rec, rows, near=None):
    directory = root / name / rec["tool"]
    directory.mkdir(parents=True)
    rec["_rows"] = None
    (directory / "record.json").write_text(json.dumps(rec))
    with gzip.open(directory / "cold.findings.json.gz", "wt", encoding="ascii") as stream:
        json.dump(sorted(rows), stream)
    if near is not None:
        (directory / "cold.nolint-near.json").write_text(json.dumps(near))


def record(tool, repo, run, job, kind, slot, scale, rows, mode="native"):
    wall = {"vxc": 1.0, "golangci": 3.0, "staticcheck": 2.0}[tool] * scale
    phases = {p: sample(wall * f, wall * f * 4, 100 * scale, 80 * scale, rows, vxc=tool == "vxc", mode=mode)
              for p, f in (("cold", 1.0), ("edit", 0.2), ("noop", 0.05))}
    return {"schema": "vxaccept-bench/record/3", "preset": "staticcheck", "repo": repo, "run": run, "tool": tool,
            "slot": slot, "jobId": job, "jobKind": kind, "commit": "c", "dir": "", "config": "preset:staticcheck",
            "configVersion": "2", "env": {}, "goVersion": "go1.27.5", "runnerGoVersion": "go1.27.5", "machine": MACHINE,
            "prep": {"configSha256": "a", "workloadSha256": "b", "editFile": "x.go", "editSha256": "d"},
            "staticcheckVersion": "staticcheck 2026.2.2 (0.8.2)", **phases}


class StaticcheckSummary(unittest.TestCase):
    def build(self, root, fallback_runs=(), sc_extra=None):
        sc_rows = [GL_ROW, NOLINT_ROW] + (sc_extra or [])
        for repo in ("a/one", "b/two"):
            for run in (1, 2, 3):
                job = f"{repo}-{run}"
                jitter = 1.0 + 0.01 * run
                mode = "fallback" if (repo, run) in fallback_runs else "native"
                write(root, f"r{run}-{repo[0]}-tools", record("vxc", repo, run, job, "tools", "main", jitter, [GL_ROW, QF_ROW], mode), [GL_ROW, QF_ROW])
                write(root, f"r{run}-{repo[0]}-tools", record("golangci", repo, run, job, "tools", "main", jitter, [GL_ROW, QF_ROW]), [GL_ROW, QF_ROW])
                write(root, f"r{run}-{repo[0]}-tools", record("staticcheck", repo, run, job, "tools", "main", jitter, sc_rows), sc_rows,
                      near=[["b.go", 5, "SA1029"]])
                for tool in ("golangci", "vxc", "staticcheck"):
                    aa_job = f"{repo}-{run}-aa-{tool}"
                    for slot, scale in (("main", 1.0), ("aa", 1.02)):
                        write(root, f"r{run}-{repo[0]}-aa-{tool}-{slot}", record(tool, repo, run, aa_job, "aa", slot, scale, [GL_ROW]), [GL_ROW])

    def summarize(self, records, comparable=("a/one", "b/two"), sentinels=("a/one", "b/two")):
        aggregate = Path(records) / "agg.json"
        aggregate.write_text(json.dumps({
            "meta": {"tag": "vxaccept-test", "vxcCommit": "0" * 40, "runsRequested": 3, "golangciVersion": "golangci-lint 2.16.0"},
            "aa": {"repos": {name: {} for name in sentinels}},
            "repos": [{"repo": r, "commit": "c", "goFiles": 10, "comparable": r in comparable, "reason": "" if r in comparable else "x differs"}
                      for r in ("a/one", "b/two")]}))
        out = Path(records) / "out"
        import sys
        old = sys.argv
        sys.argv = ["x", "--records", str(records), "--aggregate", str(aggregate), "--out", str(out)]
        try:
            mod.main()
        finally:
            sys.argv = old
        return json.loads((out / "staticcheck-summary.json").read_text()), (out / "staticcheck-report.md").read_text()

    def test_ratios_are_other_over_vxc_and_ties_follow_the_aa_band(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build(Path(tmp))
            summary, report = self.summarize(tmp)
            sc = summary["overall"]["staticcheck/vxc"]["cold"]["wall"]
            gl = summary["overall"]["golangci/vxc"]["cold"]["wall"]
            self.assertAlmostEqual(sc["medianRatio"], 2.0)
            self.assertAlmostEqual(gl["medianRatio"], 3.0)
            self.assertEqual((sc["repos"], sc["vxcFaster"], sc["tie"], sc["vxcSlower"]), (2, 2, 0, 0))
            band = summary["noiseBands"]["staticcheck/vxc"]["cold"]["wall"]
            self.assertAlmostEqual(band["noise"], 0.05)
            self.assertEqual(band["pairs"], {"staticcheck": 6, "vxc": 6})
            self.assertIn("staticcheck/vxc", report)

    def test_preset_noise_uses_only_the_aggregates_planned_controls_and_waves(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build(Path(tmp))
            for tool in ("golangci", "vxc", "staticcheck"):
                for slot in ("main", "aa"):
                    write(Path(tmp), f"extra-{slot}", record(tool, "a/one", 4, "extra", "aa", slot, 1, [GL_ROW]), [GL_ROW])
            summary, _ = self.summarize(tmp, sentinels=("a/one", "c/absent"))
            for bands in summary["noiseBands"].values():
                band = bands["cold"]["wall"]
                self.assertIsNone(band["noise"])
                self.assertEqual(band["pairs"]["vxc"], 3)

    def test_a_ratio_inside_the_band_is_a_tie(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(mod.classify(1.04, 0.01), "tie")
            self.assertEqual(mod.classify(1.2, 0.01), "vxc faster")
            self.assertEqual(mod.classify(0.8, 0.01), "vxc slower")
            self.assertEqual(mod.classify(1.2, None), mod.NOT_ASSESSED)

    def test_golangci_comparison_follows_the_aggregate_and_fallback_is_not_native(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build(Path(tmp), fallback_runs={("b/two", 2)})
            summary, _ = self.summarize(tmp, comparable=("a/one",))
            rows = {r["repo"]: r for r in summary["repos"]}
            self.assertFalse(rows["b/two"]["golangciVsvxc"]["comparable"])
            self.assertEqual(rows["b/two"]["golangciVsvxc"]["reason"], "x differs")
            self.assertTrue(rows["a/one"]["golangciVsvxc"]["comparable"])
            self.assertFalse(rows["b/two"]["staticcheckVsvxc"]["comparable"])
            self.assertIn("did not run natively", rows["b/two"]["staticcheckVsvxc"]["reason"])

    def test_parity_removes_quickfix_findings_and_attributes_the_rest_to_nolint(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build(Path(tmp))
            summary, _ = self.summarize(tmp)
            parity = summary["parity"]["staticcheckVsVxc"]
            self.assertEqual(parity["checked"], 2)
            self.assertEqual(parity["identical"], 0)
            self.assertEqual((parity["onlyStaticcheck"], parity["onlyStaticcheckNearNolint"], parity["onlyVxcWithoutQF"]), (2, 2, 0))
            self.assertEqual(parity["vxcQuickfixFindings"], 2)
            self.assertEqual(summary["parity"]["golangciVsVxc"]["identical"], 2)

    def test_a_standalone_only_finding_without_nolint_is_reported_as_other(self):
        extra = ["<REPO>/c.go", 1, 1, "staticcheck", "SA4006: this value is never used"]
        with tempfile.TemporaryDirectory() as tmp:
            self.build(Path(tmp), sc_extra=[extra])
            summary, _ = self.summarize(tmp)
            row = summary["parity"]["staticcheckVsVxc"]["repos"]["a/one"]
            self.assertEqual((row["onlyStaticcheck"], row["onlyStaticcheckNearNolint"], row["onlyStaticcheckOther"]), (2, 1, 1))


if __name__ == "__main__":
    unittest.main()

"""Exercise parity selection, planning and aggregation with local release and run artifacts."""

import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from bench_parity import parity_reason
from test_bench_aggregate import pair, parity_entry, record, run_agg

HERE = Path(__file__).resolve().parent
TAG = "vxaccept-test"
CONTROLS = ["x/a", "x/b"]


class BenchParity(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tools = self.root / "tools"
        self.vxc = self.tools / "root/vxc"
        self.accept = self.vxc / "accept"
        self.accept.mkdir(parents=True)
        self.plan_dir = self.root / "records/vxbench-plan"
        self.parity = self.plan_dir / "parity"
        self.parity.mkdir(parents=True)
        self.env = dict(PATH=str(self.root) + ":" + os.environ["PATH"], PARITY_DIR=str(self.parity),
                        SENTINELS="x/a, x/b", GITHUB_REPOSITORY="fixture/project", TAG=TAG)
        self.repos = CONTROLS + ["x/ok", "x/type", "x/old", "x/known", "x/fail", "x/missing", "x/veto", "x/pin"]
        self.rows = {name: dict(repo=name, commit="c") for name in self.repos}
        self.rows["x/old"].update(configVersion="1", config=".golangci.yml")
        self.rows["x/ok"].update(configVersion="2", config=".golangci.yaml")
        (self.accept / "repos.jsonl").write_text("".join(json.dumps(r) + "\n" for r in self.rows.values()))
        self.entries = {name: parity_entry(name) for name in self.repos}
        self.entries["x/type"]["vxc"] = {"typecheckFindings": 2}
        self.entries["x/known"]["verdict"] = "known"
        self.entries["x/fail"]["failed"] = ["golangci", "vxc-readthrough"]
        self.entries["x/missing"]["path"] = "vxc-migrate"
        self.entries["x/veto"]["ruleSelectionVeto"] = "rule differs"
        self.entries["x/pin"]["commit"] = "other"
        self.reasons = {
            "x/type": "acceptance reported typecheck diagnostics on vxc (2)",
            "x/old": "v1 configuration requires a separate same-work migration gate",
            "x/known": "parity verdict is known",
            "x/fail": "parity run failed: golangci, vxc-readthrough",
            "x/missing": "repository missing from parity summary",
            "x/veto": "rule selection mismatch: rule differs",
            "x/pin": "record does not match the acceptance commit",
        }
        (self.parity / "summary.json").write_text(json.dumps({"repos": list(self.entries.values())}))
        (self.parity / "source.txt").write_text("fixture run\n")

    def plan(self, include="", exclude="", preset="", **env):
        return subprocess.run([HERE / "bench-plan.sh", self.vxc, include, exclude, "3", preset, "1"],
                              env=dict(self.env, **env), capture_output=True, text=True, timeout=10)

    def planned(self, *args, **kwargs):
        result = self.plan(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_predicate_and_refusal_priority(self):
        for name, row in self.rows.items():
            with self.subTest(repo=name):
                entry = None if name == "x/missing" else self.entries[name]
                self.assertEqual(parity_reason(entry, row), self.reasons.get(name, ""))
        entry = dict(self.entries["x/type"], verdict="known")
        self.assertEqual(parity_reason(entry, {}), self.reasons["x/type"])
        self.assertEqual(parity_reason(dict(entry, failed=["vxc"]), {}), "parity run failed: vxc")
        self.assertIn("invalid", parity_reason(dict(entry, golangci={"typecheckFindings": False}), {}))
        self.assertIn("v1", parity_reason(dict(self.entries["x/ok"], configVersion=1), {}))

    def test_wave_and_report_exclude_exactly_what_survey_aggregate_refuses(self):
        plan = self.planned()
        self.assertEqual((plan["count"], plan["waveSize"]), (3, 7))
        self.assertTrue(plan["prefilterParity"])
        self.assertEqual(plan["sentinels"], CONTROLS)
        self.assertEqual(plan["paritySource"], "fixture run")
        self.assertEqual({r["repo"]: r["reason"] for r in plan["excluded"]}, self.reasons)
        jobs = [j for chunk in plan["wave"].values() for j in chunk["include"]]
        self.assertEqual({j["r"]: j["u"] for j in jobs if j["k"] == "tools"},
                         {"x/a": False, "x/b": False, "x/ok": True})
        self.assertCountEqual([(j["r"], j["k"]) for j in jobs if j["k"] != "tools"],
                              [(n, k) for n in CONTROLS for k in ("aa-golangci", "aa-vxc")])
        survey = self.planned(PREFILTER_PARITY="false")
        self.assertFalse(survey["prefilterParity"])
        self.assertEqual(survey["excluded"], [])
        self.assertEqual(survey["waveSize"], len(self.repos) + 4)
        self.assertEqual({r["repo"] for r in survey["repos"]}, set(self.repos))
        self.assertEqual(next(r for r in survey["repos"] if r["repo"] == "x/old")["config"], ".golangci.yml")
        records = [r for name in self.repos for r in pair(name, 20, 10)]
        summary, _ = run_agg(records, self.repos, list(self.entries.values()), plan=survey)
        self.assertEqual({r["repo"]: r["reason"] for r in summary["notComparableRepos"]}, self.reasons)
        summary, report = run_agg(records, self.repos, list(self.entries.values()), plan=plan)
        self.assertEqual(summary["overall"]["totalRepos"], 3)
        self.assertEqual(summary["overall"]["comparableRepos"], 3)
        self.assertEqual(summary["excluded"], plan["excluded"])
        self.assertIn("Excluded before the waves (7)", report)
        for name, reason in self.reasons.items():
            self.assertIn(f"| {name} | {reason} |", report)

    def test_controls_must_be_distinct_selected_and_qualified_even_for_surveys(self):
        for names, message in [("x/a", "at least 2"), ("x/a,x/a", "distinct"), ("x/a,x/b,", "nonempty"),
                               ("x/a,x/absent", "x/absent"), ("x/a,x/old", "x/old: v1")]:
            with self.subTest(names=names):
                failure = self.plan(SENTINELS=names)
                self.assertNotEqual(failure.returncode, 0)
                self.assertIn(message, failure.stderr)
        for prefilter in ("true", "false"):
            failure = self.plan(SENTINELS="x/known,x/type", PREFILTER_PARITY=prefilter)
            self.assertNotEqual(failure.returncode, 0)
            for name in ("x/known", "x/type"):
                self.assertIn(f"{name}: {self.reasons[name]}", failure.stderr)
        for preset in ("", "govet"):
            failure = self.plan(exclude="^x/a$", preset=preset)
            self.assertNotEqual(failure.returncode, 0)
            self.assertIn("x/a is outside", failure.stderr)

    def test_preset_never_fetches_or_filters_parity(self):
        plan = self.planned(preset="revive", TOOLS=str(self.tools), PARITY_RUN_ID="invalid", SENTINELS="x/old,x/fail")
        self.assertEqual(plan["count"], len(self.repos))
        self.assertEqual(plan["excluded"], [])
        self.assertTrue(all(r["configVersion"] == "2" for r in plan["repos"]))
        self.assertFalse((self.parity / "candidates.json").exists())

    def test_release_fallback_and_no_summary(self):
        failure = self.plan(TOOLS=str(self.tools))
        self.assertNotEqual(failure.returncode, 0)
        self.assertIn(f"no parity summary found for {TAG}", failure.stderr)
        fallback = self.accept / "results/local"
        fallback.mkdir(parents=True)
        (fallback / "summary.json").write_text("{}")
        failure = self.plan(TOOLS=str(self.tools))
        self.assertNotEqual(failure.returncode, 0)
        self.assertIn("no vxc-readthrough", failure.stderr)
        (fallback / "summary.json").write_text(json.dumps({"repos": list(self.entries.values())}))
        plan = self.planned(TOOLS=str(self.tools))
        self.assertEqual(plan["paritySource"], f"accept/results/local/summary.json ({TAG})")

    def test_same_tag_coverage_before_filtering_explicit_override_and_frozen_replay(self):
        gh = self.root / "gh"
        gh.write_text("""#!/bin/bash
set -eu
case "$1 $2" in
  "run list") touch "$FIXTURE/listed"; printf '3\\n2\\n1\\n' ;;
  "run download") cp "$FIXTURE/$3/"*.json "${!#}/" ;;
  "release download") cp "$FIXTURE/META.json" "$9/" ;;
  *) exit 2 ;;
esac
""")
        gh.chmod(0o755)
        self.env.update(TOOLS=str(self.tools), GH_TOKEN="fixture", FIXTURE=str(self.root))
        for rid, tag, names in [("3", "other", self.repos), ("2", TAG, CONTROLS), ("1", TAG, self.repos)]:
            folder = self.root / rid
            folder.mkdir()
            (folder / "runs.json").write_text(json.dumps([{}, {"tag": tag}]))
            (folder / "summary.json").write_text(json.dumps({"repos": [self.entries[n] for n in names]}))
        plan = self.planned(include="^x/(a|b|known)$")
        self.assertTrue(plan["paritySource"].endswith("/runs/1"))
        self.assertEqual(plan["excluded"], [{"repo": "x/known", "reason": self.reasons["x/known"]}])
        self.assertEqual((self.parity / "summary.json").read_bytes(), (self.root / "1/summary.json").read_bytes())
        self.assertTrue(self.planned(PARITY_RUN_ID="2")["paritySource"].endswith("/runs/2"))
        for rid, message in [("3", "must be for vxaccept-test"), ("bad", "invalid parity_run_id")]:
            failure = self.plan(PARITY_RUN_ID=rid)
            self.assertNotEqual(failure.returncode, 0)
            self.assertIn(message, failure.stderr)
        frozen = self.planned(PARITY_RUN_ID="1")
        (self.plan_dir / "plan.json").write_text(json.dumps(frozen))
        (self.root / "META.json").write_text(json.dumps({"tag": TAG, "commit": "0" * 40}))
        job = self.root / "records/vxbench-r1-x__a-tools"
        job.mkdir()
        (job / "record.json").write_text(json.dumps(record("x/a", "golangci", 1)))
        out = self.root / "out"
        (self.root / "listed").unlink()
        result = subprocess.run([HERE / "reaggregate.sh", "42", job.parent, out], env=self.env,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "listed").exists())
        summary = json.loads((out / "bench-summary.json").read_text())
        self.assertEqual(summary["meta"]["paritySource"], frozen["paritySource"])
        self.assertEqual(summary["excluded"], frozen["excluded"])


if __name__ == "__main__":
    unittest.main()

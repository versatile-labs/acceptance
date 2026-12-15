"""Portable golangci-lint reuse keys, shadow reports and release provenance."""
import gzip
import hashlib
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import baseline_import as baseline
import parity_reuse as reuse


HERE = Path(__file__).resolve().parent
HARNESS = "a" * 64
PRODUCER = "b" * 64
COMMIT = "c" * 40
META = {"tag": "vxaccept-cccccccc", "commit": COMMIT, "go": "go1.27.3", "vxacceptProducerSha256": PRODUCER}


def side(repo="owner/repo"):
    tools = [{"name": "golangci-lint", "sha256": "d" * 64, "version": "golangci-lint has version 2.15.0"}]
    return {"schema": "vxc-accept/side/1", "side": "golangci", "repo": repo, "commit": "abc",
            "ci": {"class": "ok"}, "tools": tools,
            "inputs": {"harness": HARNESS, "digest": "salted", "policy": "vxc-accept/inputs/4", "repo": repo,
                       "configSha256": "config", "tools": tools, "env": {"lint": ["CC=gcc"]}, "go": "go1.27.3"},
            "lint": {"exit": 1, "findings": [{"linter": "govet", "message": m} for m in ("a", "b", "a")],
                     "formatterFindings": [{"file": "a.go"}, {"file": "b.go"}], "presets": ["one"]},
            "fmt": {"ran": True, "exit": 0, "changed": [{"file": "a.go"}, {"file": "b.go"}], "diffSha256": "diff"},
            "overrides": ["rule"]}


class Identity(unittest.TestCase):
    def test_key_hashes_all_inputs_except_harness_and_digest(self):
        original = side()
        inputs = original["inputs"].copy()
        del inputs["harness"], inputs["digest"]
        data = {"domain": "vxaccept/golangci-reuse/1", "producer": PRODUCER, "inputs": inputs}
        expected = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.assertEqual(reuse.key(original, PRODUCER), expected)
        changed = side()
        changed["inputs"].update(harness="other", digest="another salt")
        self.assertEqual(reuse.key(changed, PRODUCER), expected)
        self.assertNotEqual(reuse.key(original, "other"), expected)
        for field in (*inputs, "newField"):
            with self.subTest(field=field):
                changed = side()
                if field == "tools":
                    changed["inputs"]["tools"][0]["sha256"] = "new"
                else:
                    changed["inputs"][field] = "new"
                self.assertNotEqual(reuse.key(changed, PRODUCER), expected)

    def test_unidentified_inputs_have_no_key(self):
        self.assertIsNone(reuse.key(side(), None))
        for inputs in (None, {}, {"policy": "p", "digest": ""}, {"digest": "d"}):
            self.assertIsNone(reuse.key(dict(side(), inputs=inputs), PRODUCER))
        missing = side()
        del missing["inputs"]
        self.assertIsNone(reuse.key(missing, PRODUCER))

    def test_eligibility(self):
        clean = side()
        self.assertTrue(reuse.eligible(clean)[0])
        del clean["ci"]
        self.assertTrue(reuse.eligible(clean)[0])
        for change, why in [({"schema": "old"}, "schema"), ({"side": "vxc"}, "side"),
                            ({"ci": {"class": "timeout"}}, "timeout"), ({"ci": {}}, "ci.class"),
                            ({"lint": {"errors": ["failed"]}}, "errors"), ({"inputs": {"digest": ""}}, "digest"),
                            ({"lint": {"findings": [{"linter": "typecheck"}]}}, "typecheck"),
                            ({"lint": {"formatterFindings": [{"linter": "typecheck"}]}}, "typecheck")]:
            with self.subTest(change=change):
                ok, reason = reuse.eligible(dict(clean, **change))
                self.assertFalse(ok)
                self.assertIn(why, reason)

    def test_semantic_ignores_order_and_measurements(self):
        changed = side()
        changed["lint"]["findings"].append(changed["lint"]["findings"].pop(0))
        changed["lint"]["formatterFindings"].reverse()
        changed["fmt"]["changed"].reverse()
        changed.update(steps=[{"wallMs": 4567}], ci={"peakRssKiB": 3000}, tools=[], inputs={})
        self.assertEqual(reuse.semantic(changed), reuse.semantic(side()))

    def test_semantic_preserves_duplicates_and_every_result_field(self):
        original = reuse.semantic(side())
        changed = side()
        changed["lint"]["findings"][0]["message"] = "new"
        self.assertNotEqual(reuse.semantic(changed), original)
        for section, field, value in [("lint", "findings", side()["lint"]["findings"][:-1]),
                                      ("lint", "formatterFindings", []), ("lint", "exit", 0), ("lint", "presets", []),
                                      ("fmt", "changed", []), ("fmt", "diffSha256", "new"),
                                      ("fmt", "ran", False), ("fmt", "exit", 1)]:
            with self.subTest(field=field):
                changed = side()
                changed[section][field] = value
                self.assertNotEqual(reuse.semantic(changed), original)
        self.assertNotEqual(reuse.semantic(dict(side(), overrides=[])), original)


class Artifacts(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.records = self.root / "records"
        self.out = self.root / "run-out"
        self.out.mkdir()
        self.summary = self.root / "summary.md"
        self.findings = self.root / "baselines/golangci-lint-v2.15.0/go1.27.3/top-test/findings"
        self.findings.mkdir(parents=True)
        self.producers = self.root / "baselines/producers.json"

    def cell(self, live):
        slug = baseline.slug(live["repo"])
        cell = self.records / f"vxaccept-{slug}" / slug
        baseline.write_json(cell / "out/golangci.json", live)
        baseline.write_json(cell / "status.json", {"repo": live["repo"], "vxcCommit": COMMIT})
        (cell / "header.txt").write_text("golangci-lint build: go1.27.3 sha256 " + "d" * 64 + "\n")
        return cell

    def store(self, stored, pointer=False, missing=False):
        slug = baseline.slug(stored["repo"])
        path = self.findings / f"{slug}.json.gz"
        data = gzip.compress(json.dumps(stored).encode())
        if not pointer:
            path.write_bytes(data)
            return
        oid = hashlib.sha256(data).hexdigest()
        path.write_text(f"version https://git-lfs.github.com/spec/v1\noid sha256:{oid}\nsize {len(data)}\n")
        if not missing:
            obj = self.root / ".git/lfs/objects" / oid[:2] / oid[2:4] / oid
            obj.parent.mkdir(parents=True, exist_ok=True)
            obj.write_bytes(data)

    def shadow(self, *args):
        return subprocess.run([sys.executable, HERE / "parity_reuse.py", "shadow", self.records, self.out,
                               "--root", self.root, *args], text=True, capture_output=True, check=True,
                              env=dict(os.environ, GITHUB_STEP_SUMMARY=str(self.summary)))

    def test_shadow_compares_lfs_and_checked_out_sides_before_import(self):
        self.summary.write_text("Previous summary\n")
        (self.out / "report.md").write_text("Previous report\n")
        baseline.write_json(self.out / "META.json", META)
        baseline.write_json(self.producers, {"old": {"producer": PRODUCER}})
        for repo in ("o/equal", "o/different", "o/absent", "o/quarantined"):
            self.cell(side(repo))
            stored = side(repo)
            stored["inputs"].update(harness="old", digest="old salt")
            if repo == "o/different":
                stored["lint"]["findings"].pop()
                stored["inputs"]["harness"] = "unmapped"
                baseline.write_json(self.findings / "o__different.provenance.json", {"producer": PRODUCER})
            self.store(stored, pointer=repo != "o/different", missing=repo == "o/absent")
        for run, repo in enumerate(("o/quarantined", "o/earlier")):
            baseline.write_lines(self.root / f"results/vxc-test/go/set/runs/{run}/findings-conflicts.jsonl",
                                 [{"repo": repo, "sameHarness": bool(run)}])
        self.assertEqual(reuse.quarantine(self.root / "results"), {"o/quarantined", "o/earlier"})
        proc = self.shadow()
        report = json.loads((self.out / "reuse-shadow.json").read_text())
        self.assertEqual(report["totals"], {"repositories": 4, "wouldReuse": 2, "different": 1, "miss": 2})
        rows = {r["repo"]: r for r in report["repos"]}
        self.assertEqual(rows["o/equal"]["status"], "would-reuse")
        self.assertTrue(rows["o/equal"]["semanticEqual"])
        self.assertFalse(rows["o/different"]["semanticEqual"])
        self.assertEqual(rows["o/absent"]["reason"], "no stored side")
        self.assertEqual(rows["o/quarantined"]["reason"], "quarantined")
        self.assertIn("::warning::", proc.stdout)
        for path in (self.out / "report.md", self.summary):
            md = path.read_text()
            self.assertTrue(md.startswith("Previous"))
            self.assertIn("Would reuse 2 of 4", md)
            self.assertIn("1 would give a different result", md)
            self.assertIn("**Warning**", md)
            self.assertIn("o/different", md)

    def test_map_fallback_miss_reasons_and_missing_live_artifacts(self):
        baseline.write_json(self.producers, {HARNESS: {"producer": PRODUCER}, "other": {"producer": "different"}})
        for name in ("equal", "unknown", "producer", "inputs", "stored", "live", "policy", "missing", "invalid"):
            live, stored = side(f"o/{name}"), side(f"o/{name}")
            if name == "unknown":
                live["inputs"]["harness"] = "unknown"
            if name == "producer":
                stored["inputs"]["harness"] = "other"
            if name == "inputs":
                stored["inputs"].update(configSha256="other", env={}, digest="new", extra=None)
            if name == "stored":
                stored["lint"]["errors"] = ["failed"]
            if name == "live":
                live["ci"]["class"] = "crash"
            if name == "policy":
                del live["inputs"]["policy"], stored["inputs"]["policy"]
            cell = self.cell(live)
            if name == "missing":
                (cell / "out/golangci.json").unlink()
            if name == "invalid":
                (cell / "out/golangci.json").write_text("{")
            self.store(stored)
        proc = self.shadow()
        self.assertNotIn("::warning::", proc.stdout)
        report = json.loads((self.out / "reuse-shadow.json").read_text())
        self.assertEqual(report["totals"]["wouldReuse"], 1)
        self.assertEqual({r["repo"]: r["reason"] for r in report["repos"] if r["status"] == "miss"}, {
            "o/unknown": "producer unknown", "o/producer": "producer differs",
            "o/inputs": "inputs differ: configSha256, env, extra", "o/stored": "stored not eligible: lint errors",
            "o/live": "live not eligible: ci.class is crash", "o/policy": "live not eligible: missing inputs.policy",
            "o/missing": "live not eligible: missing or invalid golangci.json",
            "o/invalid": "live not eligible: missing or invalid golangci.json"})

    def test_reporting_failure_is_a_warning_but_bad_arguments_fail(self):
        self.producers.write_text("{")
        self.assertIn("::warning::", self.shadow().stderr)
        with self.assertRaises(subprocess.CalledProcessError) as error:
            self.shadow("--unknown")
        self.assertEqual(error.exception.returncode, 2)

    def test_newest_stored_side_and_matching_provenance(self):
        tools = self.root / "tools"
        baseline.write_json(tools / "META.json", META)
        self.cell(side())
        self.store(side())
        prov = self.findings / "owner__repo.provenance.json"
        baseline.write_json(prov, {"producer": PRODUCER, "run": 3, "harness": HARNESS})
        older = self.findings.parents[1] / "other" / "findings"
        baseline.write_json(older / prov.name, {"run": 1})
        (older / "owner__repo.json.gz").write_bytes(b"unreadable")
        self.shadow("--tools", tools)
        report = self.out / "reuse-shadow.json"
        self.assertEqual(json.loads(report.read_text())["totals"]["wouldReuse"], 1)
        baseline.write_json(prov, {"producer": PRODUCER, "run": 3, "harness": "stale"})
        self.shadow("--tools", tools)
        self.assertEqual(json.loads(report.read_text())["repos"][0]["reason"], "producer unknown")

    def import_run(self, run):
        return baseline.import_parity_dir(self.root, self.records, self.out / "report.md", run, {},
                                          {"top-test": {"owner/repo": "abc"}})

    def test_aggregate_preserves_release_metadata_for_shadow_and_import(self):
        tools = self.root / "tools"
        baseline.write_json(tools / "META.json", META)
        (tools / "SHA256SUMS").write_text(f"{'f' * 64}  vxc\n{HARNESS}  vxaccept\n")
        baseline.write_lines(tools / "root/vxc/accept/repos.jsonl", [{"repo": "owner/repo"}])
        plan = self.records / "vxaccept-plan/matrix.json"
        baseline.write_json(plan, {"include": []})
        env = dict(os.environ, TOOLS=str(tools), ACCEPT_CACHE=str(self.root / "cache"), GITHUB_RUN_ID="",
                   GITHUB_STEP_SUMMARY="", DEBUG="")
        subprocess.run([HERE / "aggregate.sh", self.records, plan, self.out], check=True, env=env, capture_output=True)
        for name in ("META.json", "SHA256SUMS"):
            self.assertEqual((self.out / name).read_bytes(), (tools / name).read_bytes())
        self.cell(side())
        self.store(side(), pointer=True)
        prov = self.findings / "owner__repo.provenance.json"
        baseline.write_json(prov, {"producer": PRODUCER, "run": 2, "harness": HARNESS})
        self.shadow()
        self.import_run(7)
        self.assertEqual(json.loads(self.producers.read_text()), {HARNESS: {
            "producer": PRODUCER, "vxcCommit": COMMIT, "tag": META["tag"], "go": META["go"],
            "source": "release META.json and SHA256SUMS"}})
        self.assertEqual(json.loads(prov.read_text())["producer"], PRODUCER)
        run = self.root / "results/vxc-cccccccc/go1.27.3/top-test/runs/7"
        self.assertEqual((run / "reuse-shadow.json").read_bytes(), (self.out / "reuse-shadow.json").read_bytes())
        self.assertIn("Would reuse 1 of 1", (run / "parity-report.md").read_text())
        before = self.producers.read_bytes(), prov.read_bytes()
        self.import_run(7)
        self.assertEqual(before, (self.producers.read_bytes(), prov.read_bytes()))

    def test_backfill_needs_both_hashes_and_matches_the_stamped_binary(self):
        self.cell(side())
        prov = self.findings / "owner__repo.provenance.json"
        baseline.write_json(self.out / "META.json", META)
        self.import_run(1)
        self.assertFalse(self.producers.exists())
        self.assertNotIn("producer", json.loads(prov.read_text()))
        (self.out / "SHA256SUMS").write_text(f"{'f' * 64}  vxaccept\n")
        self.import_run(1)
        self.assertNotIn("producer", json.loads(prov.read_text()))
        self.shadow()
        self.assertEqual(json.loads((self.out / "reuse-shadow.json").read_text())["repos"][0]["reason"], "producer unknown")
        (self.out / "SHA256SUMS").write_text(f"{HARNESS}  vxaccept\n")
        self.import_run(1)
        self.assertEqual(json.loads(prov.read_text())["producer"], PRODUCER)
        self.assertEqual(list(json.loads(self.producers.read_text())), [HARNESS, "f" * 64])
        baseline.write_json(self.out / "META.json", dict(META, vxacceptProducerSha256="e" * 64))
        with self.assertRaises(baseline.ImportError_):
            self.import_run(1)


class Integration(unittest.TestCase):
    def test_committed_provenance_matches_known_producers(self):
        base = baseline.ROOT / "baselines"
        producers = json.loads((base / "producers.json").read_text())
        seed = producers["2f436b8891283eee364cf80041ab9ac1b0dae460ccb22cdbb622b08a696f4b9e"]
        self.assertEqual(seed["producer"], "e22d2289bd995149a5228b03c47b735a57f1164dc48f2f605906addd6fd71351")
        for path in base.glob("golangci-lint-*/*/*/findings/*.provenance.json"):
            prov = json.loads(path.read_text())
            if prov["harness"] in producers:
                self.assertEqual(prov["producer"], producers[prov["harness"]]["producer"], path)

    def test_release_builds_both_variants_and_keeps_unstamped_binary_out_of_dist(self):
        script = (HERE / "release.sh").read_text()
        self.assertEqual(script.count("./bench/cmd/vxaccept"), 1)
        self.assertIn('go build -trimpath -buildvcs="$1" -o "$2" ./bench/cmd/vxaccept', script)
        self.assertIn('build_vxaccept true "$work/dist/vxaccept"', script)
        self.assertIn('build_vxaccept false "$work/vxaccept"', script)
        self.assertIn('producer=$(sha256sum "$work/vxaccept"', script)
        self.assertIn('--arg producer "$producer"', script)
        self.assertIn("vxacceptProducerSha256: $producer", script)

    def test_shadow_runs_after_aggregation_before_upload_and_import(self):
        workflow = (baseline.ROOT / ".github/workflows/vxaccept.yml").read_text()
        aggregate = workflow.index("run: scripts/vxaccept/aggregate.sh")
        shadow = workflow.index("parity_reuse.py shadow records run-out", aggregate)
        upload = workflow.index("name: vxaccept-results", shadow)
        self.assertLess(upload, workflow.index("data-branch.sh parity records run-out/report.md"))
        self.assertIn("always()", workflow[aggregate:shadow])
        self.assertIn("continue-on-error: true", workflow[aggregate:shadow])


if __name__ == "__main__":
    unittest.main()

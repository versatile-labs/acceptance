"""Portable golangci-lint reuse keys, baseline selection, shadow reports and producer imports."""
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
META = {"tag": "vxaccept-cccccccc", "commit": COMMIT, "go": "go1.27.5", "vxacceptProducerSha256": PRODUCER}


def step(name, code):
    return {"name": name, "exit": code, "wallMs": 4300, "cpuMs": 2100, "maxRssKiB": 1200, "treeRssKiB": 1250}


def side(repo="owner/repo"):
    tools = [{"name": "golangci-lint", "sha256": "d" * 64, "version": "golangci-lint has version 2.16.0"}]

    def finding(message, file="a.go"):
        return {"file": file, "line": 1, "col": 2, "linter": "govet", "message": message}

    return {"goVersion": "go1.27.5", "steps": [], "schema": "vxc-accept/side/1", "side": "golangci", "repo": repo, "commit": "abc",
            "ci": {"class": "ok"}, "tools": tools,
            "inputs": {"harness": HARNESS, "digest": "salted", "policy": "vxc-accept/inputs/4", "repo": repo,
                       "configSha256": "config", "tools": tools, "env": {"lint": ["CC=gcc"]}, "go": "go1.27.5"},
            "lint": {"exit": 1, "findings": [finding(m) for m in ("a", "b", "a")],
                     "formatterFindings": [finding("fmt"), finding("fmt", "b.go")], "presets": ["one"]},
            "fmt": {"ran": True, "exit": 0, "changed": [{"file": f, "sha256": "hash"} for f in ("a.go", "b.go")], "diffSha256": "diff"},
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
        unknown = side()
        unknown["inputs"]["unidentified"] = ["missing config"]
        self.assertIsNone(reuse.key(unknown, PRODUCER))

    def test_both_sides_require_identified_inputs_and_valid_result_exits(self):
        for section, field, value in (("inputs", "unidentified", ["unknown tool"]),
                                      ("lint", "exit", -1), ("lint", "exit", 2),
                                      ("fmt", "exit", -1), ("fmt", "exit", 1),
                                      ("lint", "exit", None), ("fmt", "exit", None),
                                      ("lint", "exit", True), ("fmt", "exit", False)):
            bad = side()
            if value is None:
                del bad[section][field]
            else:
                bad[section][field] = value
            for name, live, stored in (("live", bad, side()), ("stored", side(), bad)):
                with self.subTest(name=name, section=section, value=value):
                    result = reuse.compare(live, stored, PRODUCER, PRODUCER)
                    self.assertEqual(result["status"], "miss")
                    self.assertIn(f"{name} not eligible: {section}.{field}", result["reason"])

    def test_empty_unidentified_and_skipped_formatter_are_allowed(self):
        clean = side()
        clean["inputs"]["unidentified"] = []
        clean["fmt"].update(ran=False, exit=1)
        for code in (0, 1):
            clean["lint"]["exit"] = code
            self.assertIsNotNone(reuse.key(clean, PRODUCER))
            self.assertEqual(reuse.compare(clean, clean, PRODUCER, PRODUCER)["status"], "would-reuse")

    def test_eligibility(self):
        clean = side()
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

    def test_both_sides_require_ci_and_successful_steps(self):
        missing_ci = side()
        del missing_ci["ci"]
        failed = dict(side(), steps=[step("lint", 1), step("fmt", 1)])
        for bad, reason in ((missing_ci, "ci.class"), (failed, "fmt")):
            for name, live, stored in (("live", bad, side()), ("stored", side(), bad)):
                with self.subTest(name=name, reason=reason):
                    result = reuse.compare(live, stored, PRODUCER, PRODUCER)
                    self.assertEqual(result["status"], "miss")
                    self.assertIn(f"{name} not eligible", result["reason"])
                    self.assertIn(reason, result["reason"])

    def test_step_failures_follow_harness_exit_rules(self):
        for name, allowed, refused in (("lint", 1, 2), ("vxlint migrate", 1, 2), ("vxfmt migrate", 1, 2),
                                       ("fmt", 0, 1), ("migrate", 0, 1), ("setup", 2, -1)):
            with self.subTest(name=name):
                self.assertTrue(reuse.eligible(dict(side(), steps=[step(name, allowed)]))[0])
                self.assertFalse(reuse.eligible(dict(side(), steps=[step(name, refused)]))[0])
        self.assertFalse(reuse.eligible(dict(side(), steps=[dict(step("setup", 0), error="killed")]))[0])

    def test_replay_rejects_incomplete_metrics_and_nested_output(self):
        candidate = dict(side(), steps=[step("lint", 1)])
        self.assertTrue(reuse.eligible(candidate)[0])
        for item, key in ((candidate["steps"][0], "wallMs"), (candidate["tools"][0], "sha256"),
                          (candidate["lint"]["findings"][0], "line"), (candidate["fmt"]["changed"][0], "file")):
            value = item.pop(key)
            self.assertFalse(reuse.eligible(candidate)[0])
            item[key] = value

    def test_semantic_ignores_order_and_measurements(self):
        changed = side()
        changed["lint"]["findings"].append(changed["lint"]["findings"].pop(0))
        changed["lint"]["formatterFindings"].reverse()
        changed["fmt"]["changed"].reverse()
        changed.update(steps=[{"wallMs": 4567}], ci={"peakRssKiB": 3000}, tools=[], inputs={})
        self.assertEqual(reuse.semantic(changed), reuse.semantic(side()))

    def test_failure_state_does_not_depend_on_messages(self):
        broken = side()
        broken["lint"]["errors"] = ["first"]
        broken["steps"] = [{"name": "lint", "error": "one"}]
        before = reuse.semantic(broken)
        self.assertNotEqual(before, reuse.semantic(side()))
        broken["lint"]["errors"] = ["second"]
        broken["steps"][0]["error"] = "two"
        self.assertEqual(before, reuse.semantic(broken))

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


class ParityFixture(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.records = self.root / "records"
        self.plan = self.records / "vxaccept-plan/matrix.json"
        self.include = []
        self.out = self.root / "run-out"
        self.out.mkdir()
        self.summary = self.root / "summary.md"
        self.findings = self.root / "baselines/golangci-lint-v2.16.0/go1.27.5/top-test/findings"
        self.findings.mkdir(parents=True)
        self.producers = self.root / "baselines/producers.json"

    def cell(self, live, planned=True):
        slug = baseline.slug(live["repo"])
        if planned:
            self.include.append({"repo": live["repo"], "slug": slug})
            baseline.write_json(self.plan, {"include": self.include})
            pins = self.root / "repo-sets/top-test.jsonl"
            pins.parent.mkdir(exist_ok=True)
            with pins.open("a") as f:
                f.write(json.dumps({"repo": live["repo"], "commit": live["commit"]}) + "\n")
        cell = self.records / f"vxaccept-{slug}" / slug
        baseline.write_json(cell / "out/golangci.json", live)
        baseline.write_json(cell / "status.json", {"repo": live["repo"], "vxcCommit": COMMIT})
        (cell / "header.txt").write_text("golangci-lint build: go1.27.5 sha256 " + "d" * 64 + "\n")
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

    def shadow(self, *args, mode="off", check=True):
        return subprocess.run([sys.executable, HERE / "parity_reuse.py", "shadow", self.records, self.out,
                               "--root", self.root, *args], text=True, capture_output=True, check=check,
                              env=dict(os.environ, PARITY_REUSE=mode, GITHUB_STEP_SUMMARY=str(self.summary)))

    def import_run(self, run):
        return baseline.import_parity_dir(self.root, self.records, self.out / "report.md", run, {},
                                          {"top-test": {"owner/repo": "abc"}})


class Artifacts(ParityFixture):
    def test_rollout_gate_rejects_one_error_after_fifty_equal(self):
        for n in range(50):
            self.cell(dict(side(f"o/{n}"), ci={"class": "ok", "verified": "equal"}))
        self.shadow(mode="verify")
        report = self.out / "reuse-shadow.json"
        self.assertTrue(baseline.read_optional(report)["ready"])
        self.assertIn("## golangci-lint reuse\n", (self.out / "report.md").read_text())
        self.cell(dict(side("o/failed"), ci={"verificationError": "live inputs changed"}))
        for mode in ("on", "verify"):
            result = self.shadow(mode=mode, check=False)
            self.assertEqual(result.returncode, 1)
            self.assertIn("verification errors 1", result.stdout)
            data = baseline.read_optional(report)
            self.assertFalse(data["ready"])
            self.assertEqual(data["totals"]["verified"], 50)
            self.assertEqual(data["totals"]["verificationErrors"], 1)
        self.plan.unlink()
        for mode in ("on", "verify"):
            self.assertEqual(self.shadow(mode=mode, check=False).returncode, 1)

    def test_shadow_compares_lfs_and_checked_out_sides_before_import(self):
        self.summary.write_text("Previous summary\n")
        (self.out / "report.md").write_text("Previous report\n")
        baseline.write_json(self.out / "META.json", META)
        (self.out / "SHA256SUMS").write_text(f"{HARNESS}  vxaccept\n")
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
        self.assertEqual(report["totals"], {"repositories": 4, "accounted": 4, "planned": 4,
                                            "wouldReuse": 2, "different": 1, "miss": 2,
                                            "reused": 0, "verified": 0, "audited": 0, "verificationErrors": 0})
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

    def test_shadow_and_import_keep_missing_planned_repositories(self):
        self.cell(side())
        lost = self.cell(side("o/lost"))
        lost.rename(self.root / "removed")
        (self.cell(side("o/partial")) / "out/golangci.json").unlink()
        proc = self.shadow()
        report = json.loads((self.out / "reuse-shadow.json").read_text())
        self.assertCountEqual(report["repos"], [
            {"repo": "owner/repo", "status": "miss", "reason": "no stored side"},
            {"repo": "o/lost", "status": "miss", "reason": "missing artifact"},
            {"repo": "o/partial", "status": "miss", "reason": "missing golangci side"}])
        self.assertEqual(report["totals"]["miss"], 3)
        for text in (proc.stdout, (self.out / "report.md").read_text(), self.summary.read_text()):
            self.assertIn("Accounted for 3 of 3 planned repositories", text)
            self.assertIn("Would reuse 0 of 3", text)
        self.import_run(8)
        imported = self.root / "results/vxc-cccccccc/go1.27.5/top-test/runs/8/reuse-shadow.json"
        self.assertEqual(json.loads(imported.read_text()), report)

    def test_shadow_counts_each_planned_repository_once_and_ignores_extra_artifacts(self):
        self.cell(side())
        self.cell(side())
        self.cell(side("o/extra"), planned=False)
        self.shadow()
        report = json.loads((self.out / "reuse-shadow.json").read_text())
        self.assertEqual([r["repo"] for r in report["repos"]], ["owner/repo"])
        self.assertEqual(report["totals"]["planned"], 1)

    def test_shadow_warns_without_a_plan_instead_of_guessing_coverage(self):
        self.cell(side(), planned=False)
        proc = self.shadow()
        self.assertIn("::warning::", proc.stderr)
        self.assertIn("matrix.json", proc.stderr)
        self.assertFalse((self.out / "reuse-shadow.json").exists())

    def test_live_producer_requires_a_matching_release_hash_or_mapping(self):
        live = side()
        self.cell(live)
        self.store(side())
        baseline.write_json(self.findings / "owner__repo.provenance.json", {"producer": PRODUCER})
        baseline.write_json(self.out / "META.json", META)
        sums = self.out / "SHA256SUMS"
        report = self.out / "reuse-shadow.json"
        for binary in ("vxc", "vxaccept"):
            with self.subTest(binary=binary):
                sums.write_text(f"{'f' * 64}  {binary}\n")
                baseline.write_json(self.producers, {})
                self.shadow()
                self.assertEqual(json.loads(report.read_text())["repos"][0].get("reason"), "producer unknown")
                baseline.write_json(self.producers, {HARNESS: {"producer": "different"}})
                self.shadow()
                self.assertEqual(json.loads(report.read_text())["repos"][0]["reason"], "producer differs")
        sums.write_text(f"{HARNESS}  vxaccept\n")
        self.shadow()
        self.assertEqual(json.loads(report.read_text())["totals"]["wouldReuse"], 1)
        sums.unlink()
        del live["inputs"]["harness"]
        self.cell(live, planned=False)
        self.shadow()
        self.assertEqual(json.loads(report.read_text())["repos"][0].get("reason"), "producer unknown")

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
        proc = self.shadow(check=False, mode="verify")
        self.assertEqual(proc.returncode, 1)
        report = json.loads((self.out / "reuse-shadow.json").read_text())
        self.assertEqual(report["totals"]["wouldReuse"], 1)
        self.assertEqual({r["repo"]: r["reason"] for r in report["repos"] if r["status"] == "miss"}, {
            "o/unknown": "producer unknown", "o/producer": "producer differs",
            "o/inputs": "inputs differ: configSha256, env, extra", "o/stored": "stored not eligible: lint errors",
            "o/live": "live not eligible: ci.class is crash", "o/policy": "live not eligible: missing inputs.policy",
            "o/missing": "missing golangci side",
            "o/invalid": "invalid status or comparison"})

    def test_reporting_failure_is_a_warning_but_bad_arguments_fail(self):
        self.cell(side())
        self.producers.write_text("{")
        self.assertIn("::warning::", self.shadow().stderr)
        with self.assertRaises(subprocess.CalledProcessError) as error:
            self.shadow("--unknown")
        self.assertEqual(error.exception.returncode, 2)

    def test_shadow_ignores_newer_runs_and_corrupt_provenance_outside_import_folder(self):
        baseline.write_json(self.producers, {HARNESS: {"producer": PRODUCER}})
        for name, folder in (("tool", "golangci-lint-v2.17.0/go1.27.5/top-test"),
                             ("go", "golangci-lint-v2.16.0/go1.28.0/top-test"),
                             ("set", "golangci-lint-v2.16.0/go1.27.5/other"),
                             ("corrupt", "golangci-lint-v2.16.0/go1.27.5/other")):
            live = side(f"o/{name}")
            if name == "go":
                live["goVersion"] = live["inputs"]["go"] = "go1.28.0"
            cell = self.cell(live)
            if name == "go":
                (cell / "header.txt").write_text("go version go1.27.5 linux/amd64\n")
            self.store(live)
            other = self.root / "baselines" / folder / "findings"
            prov = other / f"o__{name}.provenance.json"
            baseline.write_json(prov, {"run": 99, "producer": "wrong"})
            if name == "corrupt":
                prov.write_text("{")
            (other / f"o__{name}.json.gz").write_bytes((self.findings / f"o__{name}.json.gz").read_bytes())
        baseline.write_lines(self.root / "repo-sets/other.jsonl", [{"repo": "o/set", "commit": "abc"}])
        self.shadow()
        report = json.loads((self.out / "reuse-shadow.json").read_text())
        self.assertEqual(report["totals"]["wouldReuse"], 4, report["repos"])

    def test_shadow_never_falls_back_to_another_folder(self):
        baseline.write_json(self.producers, {HARNESS: {"producer": PRODUCER}})
        self.store(side())
        live = side()
        live["tools"][0]["version"] = "golangci-lint has version 2.17.0"
        self.cell(live)
        self.store(side("o/unregistered"))
        self.cell(side("o/unregistered"))
        (self.root / "repo-sets/top-test.jsonl").write_text('{"repo":"owner/repo","commit":"abc"}\n')
        self.shadow()
        rows = json.loads((self.out / "reuse-shadow.json").read_text())["repos"]
        self.assertEqual(rows[0].get("reason"), "no stored side")
        self.assertIn("no registered repo set", rows[1]["reason"])

    def test_matching_provenance(self):
        tools = self.root / "tools"
        baseline.write_json(tools / "META.json", META)
        (tools / "SHA256SUMS").write_text(f"{HARNESS}  vxaccept\n")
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

    def test_import_names_unfetched_lfs_file_and_preserves_pointer(self):
        self.cell(side())
        self.store(side(), pointer=True, missing=True)
        dest = self.findings / "owner__repo.json.gz"
        pointer = dest.read_bytes()
        prov = self.findings / "owner__repo.provenance.json"
        for run in (1, 2, None):
            with self.subTest(run=run):
                if run:
                    baseline.write_json(prov, {"run": run, "harness": HARNESS})
                else:
                    prov.unlink()
                with self.assertRaisesRegex(baseline.ImportError_, r"owner__repo\.json\.gz.*fetch.*LFS"):
                    self.import_run(2)
                self.assertEqual(dest.read_bytes(), pointer)
                self.assertEqual(prov.exists(), run is not None)

    def test_import_rejects_missing_provenance_run(self):
        self.cell(side())
        self.store(side())
        baseline.write_json(self.findings / "owner__repo.provenance.json", {"harness": HARNESS})
        with self.assertRaisesRegex(baseline.ImportError_, r"owner__repo\.provenance\.json.*run"):
            self.import_run(2)

    def test_producer_import_requires_release_fields_before_writing(self):
        (self.out / "SHA256SUMS").write_text(f"{HARNESS}  vxaccept\n")
        for field in ("commit", "tag", "go"):
            with self.subTest(field=field):
                baseline.write_json(self.out / "META.json", {k: v for k, v in META.items() if k != field})
                with self.assertRaisesRegex(baseline.ImportError_, f"META.json.*{field}"):
                    baseline.import_producers(self.root, self.out)
                self.assertFalse(self.producers.exists())

    def test_producer_import_checks_existing_entries_before_backfill(self):
        baseline.write_json(self.out / "META.json", META)
        (self.out / "SHA256SUMS").write_text(f"{HARNESS}  vxaccept\n")
        prov = self.findings / "owner__repo.provenance.json"
        baseline.write_json(prov, {"harness": HARNESS})
        for harness in (HARNESS, "old"):
            with self.subTest(harness=harness):
                baseline.write_json(self.producers, {harness: {"tag": "old"}})
                baseline.write_json(self.findings / "other.provenance.json", {"harness": harness})
                before = self.producers.read_bytes(), prov.read_bytes()
                with self.assertRaisesRegex(baseline.ImportError_, f"producers.json.*{harness}.*producer"):
                    baseline.import_producers(self.root, self.out)
                self.assertEqual((self.producers.read_bytes(), prov.read_bytes()), before)

    def test_producer_import_validates_provenance_before_writing(self):
        baseline.write_json(self.out / "META.json", META)
        (self.out / "SHA256SUMS").write_text(f"{HARNESS}  vxaccept\n")
        prov = self.findings / "owner__repo.provenance.json"
        baseline.write_json(prov, {"harness": HARNESS})
        damaged = self.findings / "other.provenance.json"
        for data in ("{", "[]"):
            with self.subTest(data=data):
                damaged.write_text(data)
                with self.assertRaisesRegex(baseline.ImportError_, "other.provenance.json"):
                    baseline.import_producers(self.root, self.out)
                self.assertFalse(self.producers.exists())
                self.assertNotIn("producer", json.loads(prov.read_text()))

    def test_producer_import_stages_all_writes_before_replacing_files(self):
        baseline.write_json(self.out / "META.json", META)
        (self.out / "SHA256SUMS").write_text(f"{HARNESS}  vxaccept\n")
        prov = self.findings / "owner__repo.provenance.json"
        baseline.write_json(prov, {"harness": HARNESS, "extra": "x" * 2048})
        before = prov.read_bytes()
        script = """
import errno, resource, sys
from pathlib import Path
import baseline_import

resource.setrlimit(resource.RLIMIT_FSIZE, (1024, 1024))
try:
    baseline_import.import_producers(Path(sys.argv[1]), Path(sys.argv[2]))
except OSError as exc:
    if exc.errno != errno.EFBIG:
        raise
else:
    sys.exit("expected a file size limit error")
"""
        subprocess.run([sys.executable, "-c", script, self.root, self.out], cwd=HERE, check=True)
        self.assertFalse(self.producers.exists())
        self.assertEqual(prov.read_bytes(), before)

    def test_import_ignores_finding_and_changed_file_order(self):
        live = side()
        self.cell(live)
        self.import_run(1)
        live["lint"]["findings"].append(live["lint"]["findings"].pop(0))
        live["lint"]["formatterFindings"].reverse()
        live["fmt"]["changed"].reverse()
        self.cell(live)
        self.import_run(2)
        self.assertEqual(reuse.quarantine(self.root / "results"), set())

    def test_import_quarantines_semantic_changes_with_unchanged_lint_findings(self):
        live = side()
        self.cell(live)
        self.import_run(1)
        for run, (section, field, value) in enumerate((
                ("lint", "exit", 0), ("lint", "formatterFindings", []), ("lint", "presets", []),
                ("fmt", "diffSha256", "new"), ("fmt", "changed", []), ("fmt", "exit", 1),
                ("fmt", "ran", False), (None, "overrides", [])), start=2):
            with self.subTest(field=field, section=section):
                (live[section] if section else live)[field] = value
                self.cell(live)
                self.import_run(run)
                path = self.root / f"results/vxc-cccccccc/go1.27.5/top-test/runs/{run}/findings-conflicts.jsonl"
                self.assertTrue(path.exists())
                self.assertEqual(json.loads(path.read_text()), {"repo": "owner/repo", "kept": run,
                                                               "dropped": run - 1, "sameHarness": True})
        self.assertEqual(reuse.quarantine(self.root / "results"), {"owner/repo"})

    def test_aggregate_preserves_release_metadata_for_shadow_and_import(self):
        tools = self.root / "tools"
        baseline.write_json(tools / "META.json", META)
        (tools / "SHA256SUMS").write_text(f"{'f' * 64}  vxc\n{HARNESS}  vxaccept\n")
        baseline.write_lines(tools / "root/vxc/accept/repos.jsonl", [{"repo": "owner/repo"}])
        baseline.write_json(self.plan, {"include": []})
        env = dict(os.environ, TOOLS=str(tools), ACCEPT_CACHE=str(self.root / "cache"), GITHUB_RUN_ID="",
                   GITHUB_STEP_SUMMARY="", DEBUG="")
        subprocess.run([HERE / "aggregate.sh", self.records, self.plan, self.out], check=True, env=env, capture_output=True)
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
        run = self.root / "results/vxc-cccccccc/go1.27.5/top-test/runs/7"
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
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            src, dist = root / "src", root / "dist"
            (src / "accept").mkdir(parents=True)
            (src / "accept/repos.jsonl").touch()
            git = ["git", "-C", src]
            subprocess.run([*git, "init", "-q"], check=True)
            subprocess.run([*git, "add", "accept"], check=True)
            subprocess.run([*git, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.com",
                            "-c", "commit.gpgsign=false", "commit", "-qm", "fixture"], check=True)
            revision = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
            go = root / "go"
            go.write_text("""#!/bin/sh
set -eu
case "$1 $2" in
  "env GOVERSION") echo go1.27.5 ;;
  "version -m") echo "vcs.revision=$REVISION vcs.modified=false" ;;
  "build "*)
    shift
    while [ "$#" -gt 0 ]; do
      case "$1" in
        -buildvcs=true) data=stamped ;;
        -buildvcs=false) data=unstamped ;;
        -o) shift; out=$1 ;;
        ./bench/cmd/vxaccept) printf %s "$data" >"$out" ;;
        ./*) touch "$out/${1##*/}" ;;
      esac
      shift
    done ;;
  *) exit 1 ;;
esac
""")
            go.chmod(0o755)
            env = dict(os.environ, PATH=f"{root}:{os.environ['PATH']}", TMPDIR=tmp, VXC_SRC=str(src),
                       DIST=str(dist), REVISION=revision)
            subprocess.run([HERE / "release.sh", revision], env=env, check=True, capture_output=True)
            meta = json.loads((dist / "META.json").read_text())
            self.assertEqual((meta["golangciLint"], meta["go"]), ("2.16.0", "go1.27.5"))
            self.assertEqual(meta["vxacceptProducerSha256"], hashlib.sha256(b"unstamped").hexdigest())
            self.assertEqual((dist / "vxaccept").read_bytes(), b"stamped")
            assets = {"vxc", "vxc-typed", "vxlint", "vxfmt", "vxaccept", "META.json", "accept.tar.gz"}
            self.assertEqual({p.name for p in dist.iterdir()}, assets | {"SHA256SUMS"})
            sums = (dist / "SHA256SUMS").read_text().splitlines()
            self.assertCountEqual(sums, [f"{hashlib.sha256((dist / name).read_bytes()).hexdigest()}  {name}"
                                         for name in assets])

    def test_workflow_defaults_to_parity_reuse_on(self):
        workflow = (baseline.ROOT / ".github/workflows/vxaccept.yml").read_text()
        self.assertRegex(workflow, r"(?m)^      reuse_golangci:\n(?: {8}[^\n]*\n)* {8}default: 'on'$")

    def test_shadow_runs_after_aggregation_before_upload_and_import(self):
        workflow = (baseline.ROOT / ".github/workflows/vxaccept.yml").read_text()
        aggregate = workflow.index("run: scripts/vxaccept/aggregate.sh")
        shadow = workflow.index("parity_reuse.py shadow records run-out", aggregate)
        upload = workflow.index("name: vxaccept-results", shadow)
        self.assertLess(upload, workflow.index("data-branch.sh parity records run-out/report.md"))
        self.assertIn("always()", workflow[aggregate:shadow])
        self.assertNotIn("continue-on-error: true", workflow[aggregate:shadow])
        self.assertIn("!cancelled()", workflow[upload:])
        self.assertIn("- name: golangci-lint reuse\n", workflow)
        self.assertLess(workflow.index("validate parity_reuse_audit_pct"), workflow.index("build golangci-lint"))
        self.assertIn("PARITY_REUSE: ${{ inputs.reuse_golangci }}", workflow)
        self.assertIn("PARITY_REUSE_AUDIT_PCT: ${{ inputs.parity_reuse_audit_pct }}", workflow)


if __name__ == "__main__":
    unittest.main()

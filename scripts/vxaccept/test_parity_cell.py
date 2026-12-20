import hashlib
import json
import os
import shutil
import subprocess
import sys
import unittest
from unittest import mock

import baseline_import as baseline
import parity_reuse as reuse
from test_parity_reuse import HARNESS, HERE, META, PRODUCER, ParityFixture, side, step


class ParityCell(ParityFixture):
    def setUp(self):
        super().setUp()
        self.tools = self.root / "tools"
        self.scripts = self.root / "scripts/vxaccept"
        self.scripts.mkdir(parents=True)
        for name in ("parity_reuse.py", "cell.sh", "versions.env", "baseline_import.py", "native.py"):
            shutil.copy(HERE / name, self.scripts)
        self.live = dict(side(), steps=[step("lint", 1)])
        self.repo = self.live["repo"]
        self.live["inputs"].update(commit="abc", mode="golangci")
        self.folder = self.cell(self.live)
        self.side_path = self.folder / "out/golangci.json"
        self.side_path.unlink()
        self.path = self.findings / "owner__repo.json.gz"
        self.store(self.live)
        self.prov = self.findings / "owner__repo.provenance.json"
        self.provenance = {"repo": self.repo, "run": 10, "harness": HARNESS, "producer": PRODUCER}
        baseline.write_json(self.tools / "META.json", META)
        baseline.write_lines(self.tools / "root/vxc/accept/repos.jsonl", [{"repo": self.repo, "commit": "abc"}])
        self.binary = self.tools / "vxaccept"
        self.binary.write_text("""#!/bin/bash
set -eu
echo "$1 ${ACCEPT_SIDE:-}" >> "$TOOLS/calls"
if [[ -n ${REAL_REPLAY:-} && ( $1 == all || $1 == compare ) ]]; then exec "$VXACCEPT_BIN" "$@"; fi
case "$1" in
  inputs|side)
    test "$2" = -root && test "$3" = "$TOOLS/root/vxc" && test "$4" = owner/repo || exit 3
    if [ "$1" = inputs ]; then
      test "$ACCEPT_SIDE" = golangci
      if [ -n "${OLD_RELEASE:-}" ]; then echo usage >&2; exit 2; fi
      jq .inputs "$TOOLS/live"
    else
      if [ -n "${FAIL_SIDE:-}" ]; then exit 2; fi
      if [ "$ACCEPT_SIDE" = golangci ]; then "$ACCEPT_GOLANGCI" run; fi
      mkdir -p "$ACCEPT_CACHE/out/owner__repo"
      jq --arg s "$ACCEPT_SIDE" '.side=$s | del(.ci)' "$TOOLS/live" >"$ACCEPT_CACHE/out/owner__repo/$ACCEPT_SIDE.json"
    fi ;;
  compare)
    jq -n --slurpfile g "$4" --slurpfile v "$5" '{path:$v[0].side, verdict:(if $g[0].lint == $v[0].lint and $g[0].fmt == $v[0].fmt then "identical" else "different" end), classes:{}, differences:[]}' ;;
  *) exit 2 ;;
esac
""")
        self.binary.chmod(0o755)
        for name, command in (("golangci-lint", 'echo "golangci-lint $1" >> "$TOOLS/calls"'),
                              ("dpkg-query", "echo \"ii |libc6 amd64 1\""), ("sudo", "exit 1"), ("sleep", "exit 0")):
            path = self.tools / name
            path.write_text("#!/bin/sh\n" + command + "\n")
            path.chmod(0o755)
        self.harness = hashlib.sha256(self.binary.read_bytes()).hexdigest()
        meta_hash = hashlib.sha256((self.tools / "META.json").read_bytes()).hexdigest()
        (self.tools / "SHA256SUMS").write_text(f"{self.harness}  vxaccept\n{meta_hash}  META.json\n")
        self.native = subprocess.check_output([sys.executable, HERE / "native.py"], text=True,
                                              env=dict(os.environ, PATH=f"{self.tools}:{os.environ['PATH']}")).strip()
        self.provenance.update(native=self.native, verified=[{"run": 11, "producer": PRODUCER, "native": self.native}])
        baseline.write_json(self.prov, self.provenance)
        self.live["inputs"].update(harness=self.harness, digest="new salt")
        self.cache = self.root / "cache"
        self.env = dict(os.environ, TOOLS=str(self.tools), TAG=META["tag"], OUT=str(self.folder.parent),
                        ACCEPT_CACHE=str(self.cache), GITHUB_STEP_SUMMARY=str(self.summary), DEBUG="")
        self.calls = self.tools / "calls"
        self.source = {"fromRun": 10, "producer": PRODUCER, "key": reuse.key(self.live, PRODUCER)}

    def lookup(self):
        inputs = self.root / "inputs.json"
        baseline.write_json(inputs, self.live["inputs"])
        result = subprocess.run([sys.executable, HERE / "parity_reuse.py", "lookup", inputs, self.repo,
                                 "--commit", "abc", "--root", self.root, "--tools", self.tools, "--cell", self.folder,
                                 "--native", self.native, "--stored", self.root / "candidate"], check=True, capture_output=True)
        return json.loads(result.stdout)

    def test_lookup_requires_authenticated_release_and_matching_provenance(self):
        self.assertEqual(self.lookup()["source"], self.source)
        for producer, reason in ((None, "producer unknown"), ("f" * 64, "producer differs")):
            baseline.write_json(self.prov, dict(self.provenance, producer=producer))
            self.assertEqual(self.lookup(), reuse.miss(reason))
        baseline.write_json(self.prov, self.provenance)
        baseline.write_json(self.tools / "META.json", dict(META, vxacceptProducerSha256=None))
        baseline.write_json(self.producers, {self.harness: {"producer": PRODUCER}})
        self.assertEqual(self.lookup(), reuse.miss("producer unknown"))
        baseline.write_json(self.tools / "META.json", META)
        self.binary.write_bytes(self.binary.read_bytes() + b"\n")
        self.assertEqual(self.lookup(), reuse.miss("producer unknown"))

    def test_lookup_rejects_ineligible_and_quarantined_and_lists_changed_inputs(self):
        self.live["inputs"].update(configSha256="new", env={}, extra=None)
        self.assertEqual(self.lookup(), reuse.miss("inputs differ: configSha256, env, extra"))
        self.store(dict(self.live, inputs=dict(self.live["inputs"], harness=HARNESS), ci={"class": "timeout"}))
        self.assertEqual(self.lookup(), reuse.miss("stored not eligible: ci.class is timeout"))
        baseline.write_lines(self.root / "results/other/go/set/runs/2/findings-conflicts.jsonl", [{"repo": self.repo}])
        self.assertEqual(self.lookup(), reuse.miss("quarantined"))

    def test_lookup_never_searches_another_folder(self):
        header = self.folder / "header.txt"
        header.write_text("go version go1.28.0 linux/amd64\n")
        self.assertEqual(self.lookup(), reuse.miss("no stored side"))
        header.unlink()
        tool = self.live["inputs"]["tools"][0]
        previous = self.root / "baselines/golangci-lint-v2.15.0/go1.27.5/top-test/findings"
        previous.parent.mkdir(parents=True)
        self.findings.rename(previous)
        self.assertEqual(self.lookup(), reuse.miss("no stored side"))
        previous.rename(self.findings)
        with mock.patch.dict(tool, sha256="f" * 64):
            self.assertEqual(self.lookup(), reuse.miss("inputs differ: tools"))
        baseline.write_lines(self.root / "repo-sets/z.jsonl", [{"repo": self.repo, "commit": "abc"}])
        self.assertEqual(self.lookup(), reuse.miss("no stored side"))
        (self.findings / "owner__repo.json.gz").unlink()
        (self.root / "repo-sets/z.jsonl").unlink()
        self.assertEqual(self.lookup(), reuse.miss("no stored side"))

    def run_cell(self, *args, mode="on", pct="0", **env):
        baseline.write_json(self.tools / "live", self.live)
        return subprocess.run([self.scripts / "cell.sh", *args, self.repo], capture_output=True, text=True, check=True,
                              env=dict(self.env, PARITY_REUSE=mode, PARITY_REUSE_AUDIT_PCT=pct, **env))

    def golangci(self, **env):
        self.run_cell("side", "golangci", **env)
        status = baseline.read_optional(self.folder / "sides/golangci.status.json")
        self.assertEqual(status, baseline.read_optional(self.side_path)["ci"])
        return status

    def test_reuse_fetches_only_matching_lfs_object_and_preserves_provenance(self):
        path = self.findings / "owner__repo.json.gz"
        self.store(baseline.read_findings(self.root, path), pointer=True)
        obj = next((self.root / ".git/lfs/objects").glob("*/*/*"))
        obj.rename(self.tools / "object")
        git = self.tools / "git"
        git.write_text(f'#!/bin/bash\nset -eu\necho "$*" >> "$TOOLS/calls"\ncp "$TOOLS/object" "{obj}"\n')
        git.chmod(0o755)
        status = self.golangci()
        self.assertEqual(status["reused"], self.source)
        self.assertNotIn("wallS", status)
        self.assertEqual(self.calls.read_text().splitlines(),
                         ["inputs golangci", f"lfs fetch --include={path.relative_to(self.root)} --exclude="])
        self.assertEqual(self.side_path.read_bytes(), (self.cache / "out/owner__repo/golangci.json").read_bytes())
        self.assertIn("reused from run 10", self.summary.read_text())
        self.shadow("--tools", self.tools)
        report = baseline.read_optional(self.out / "reuse-shadow.json")
        self.assertEqual(report["totals"]["reused"], 1)
        self.assertNotIn("semanticEqual", report["repos"][0])
        self.assertIn("owner/repo reused from run 10", (self.out / "report.md").read_text())
        before = path.read_bytes(), self.prov.read_bytes()
        self.import_run(15)
        self.assertEqual(before, (path.read_bytes(), self.prov.read_bytes()))
        line = json.loads(next(self.root.glob("results/**/parity.jsonl")).read_text())
        self.assertEqual(line["golangciSide"], {"stored": self.source})

    def test_missing_status_still_skips_reused_side_and_backfill(self):
        baseline.write_json(self.prov, {k: v for k, v in self.provenance.items() if k != "producer"})
        baseline.write_json(self.producers, {HARNESS: {"producer": PRODUCER}})
        before = self.prov.read_bytes()
        self.golangci()
        (self.folder / "sides/golangci.status.json").unlink()
        self.shadow("--tools", self.tools)
        self.assertEqual(baseline.read_optional(self.out / "reuse-shadow.json")["totals"]["reused"], 1)
        self.import_run(15)
        self.assertEqual(self.prov.read_bytes(), before)

    def test_on_miss_and_old_release_run_live(self):
        self.live["inputs"]["configSha256"] = "new"
        for env, reason in (({}, "inputs differ: configSha256"), ({"OLD_RELEASE": "1"}, "vxaccept inputs exited 2")):
            self.calls.write_text("")
            self.assertEqual(self.golangci(**env)["lookup"], reuse.miss(reason))
            self.assertEqual(self.calls.read_text().splitlines(), ["inputs golangci", "side golangci", "golangci-lint run"])

    def test_verify_records_equal_then_reports_difference_and_imports_live(self):
        self.assertEqual(self.golangci(mode="verify")["verified"], "equal")
        self.live["lint"]["findings"].pop()
        status = self.golangci(mode="verify")
        self.assertEqual(status["verified"], "differs")
        self.assertEqual(status["difference"]["fields"], ["lint.findings"])
        self.assertEqual(self.calls.read_text().count("golangci-lint run"), 2)
        self.assertIn("**Error**", self.summary.read_text())
        result = self.shadow("--tools", self.tools, mode="verify", check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("::error::", result.stdout)
        self.assertIn("lint.findings", (self.out / "report.md").read_text())
        self.assertEqual(baseline.read_optional(self.out / "reuse-shadow.json")["totals"]["verified"], 0)
        self.import_run(15)
        self.assertEqual(baseline.read_optional(self.prov)["run"], 15)

    def test_failed_live_audit_cannot_report_an_earlier_hit_as_equal(self):
        self.golangci()
        self.run_cell("side", "golangci", pct="100", FAIL_SIDE="yes")
        self.assertFalse(self.side_path.exists())
        status = baseline.read_optional(self.folder / "sides/golangci.status.json")
        self.assertIn("verificationError", status)
        self.assertNotIn("verified", status)
        with self.assertRaises(subprocess.CalledProcessError):
            self.shadow("--tools", self.tools)

    def test_default_sample_repeats_by_key_across_cache_salts(self):
        for selected in (True, False):
            for index in range(1000):
                self.live["inputs"]["configSha256"] = str(index)
                if reuse.audit_selected(reuse.key(self.live, PRODUCER), 10, "local") == selected:
                    break
            stored = dict(self.live, inputs=dict(self.live["inputs"], harness=HARNESS))
            self.store(stored)
            for salt in ("one", "two"):
                self.live["inputs"]["digest"] = salt
                status = self.golangci(pct="", GITHUB_RUN_ID="")
                self.assertEqual(bool(status.get("audited")), selected)
                self.assertEqual("reused" in status, not selected)

    def test_audit_selection_and_failure_quarantine(self):
        bucket = int(hashlib.sha256((self.source["key"] + ":local").encode()).hexdigest(), 16) % 100
        for pct in (bucket, bucket + 1, 0, 100, 10):
            self.assertEqual(reuse.audit_selected(self.source["key"], pct), bucket < pct)
        self.assertEqual(self.golangci(pct="100")["verified"], "equal")
        self.shadow("--tools", self.tools)
        self.live["fmt"]["diffSha256"] = "changed"
        status = self.golangci(pct="100")
        self.assertTrue(status["audited"])
        self.assertEqual(status["verified"], "differs")
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            self.shadow("--tools", self.tools)
        self.assertEqual(failure.exception.returncode, 1)
        self.assertIn("::error::golangci-lint reuse audit for owner/repo", failure.exception.stdout)
        report = baseline.read_optional(self.out / "reuse-shadow.json")
        self.assertEqual(report["totals"]["audited"], 1)
        self.assertEqual(report["totals"]["different"], 1)
        self.import_run(15)
        self.assertEqual(baseline.read_optional(self.prov)["run"], 15)
        self.assertEqual(self.lookup(), reuse.miss("quarantined"))

    def test_compare_verdict_is_unchanged_and_only_golangci_looks_up(self):
        self.golangci(mode="off")
        for name in ("vxc-migrate", "vxc-readthrough"):
            self.run_cell("side", name)
        self.run_cell("compare")
        repro = (self.folder / "repro.sh").read_text()
        self.assertIn("golangci-lint 2.16.0, Go 1.27.5", repro)
        self.assertIn("versions.env", repro)
        live = baseline.read_optional(self.folder / "status.json")
        self.assertEqual(live["class"], "identical")
        self.assertNotIn("inputs", self.calls.read_text())
        self.golangci()
        self.run_cell("compare")
        reused = baseline.read_optional(self.folder / "status.json")
        self.assertEqual(reused["sides"]["golangci"]["reused"], self.source)
        for field in ("class", "verdicts", "infraFailed"):
            self.assertEqual(live[field], reused[field])
        self.import_run(15)
        comparisons = next(self.root.glob("results/**/parity-comparisons.jsonl")).read_text().splitlines()
        self.assertEqual(len(comparisons), 2)
        for line in comparisons:
            self.assertEqual(json.loads(line)["golangciSide"], {"stored": self.source})

    def test_native_is_required_recorded_and_imported(self):
        self.assertRegex(self.native, "^[0-9a-f]{64}$")
        for value in (None, "f" * 64):
            prov = dict(self.provenance, native=value)
            if value is None:
                del prov["native"]
            baseline.write_json(self.prov, prov)
            self.assertEqual(self.golangci()["lookup"], reuse.miss("native"))
        status = self.golangci(mode="off")
        self.assertEqual(status["native"], self.native)
        self.import_run(15)
        self.assertEqual(baseline.read_optional(self.prov)["native"], self.native)
        (self.tools / "dpkg-query").write_text("#!/bin/sh\nexit 1\n")
        status = self.golangci()
        self.assertEqual(status["native"], "")
        self.assertEqual(status["lookup"], reuse.miss("native"))

    def test_on_verifies_until_matching_proof_and_audit_appends_once(self):
        original = self.path.read_bytes()
        proof = self.provenance["verified"][0]
        for entries in ([], [dict(proof, native="bad")], [dict(proof, producer="bad")], [dict(proof, run=0)]):
            baseline.write_json(self.prov, dict(self.provenance, verified=entries))
            status = self.golangci(pct="100")
            self.assertEqual(status["lookup"]["action"], "verify")
            self.assertEqual(status["verified"], "equal")
        baseline.write_json(self.prov, dict(self.provenance, verified=[]))
        self.import_run(15)
        self.import_run(15)
        self.assertEqual(self.golangci()["reused"], self.source)
        self.assertTrue(self.golangci(pct="100")["audited"])
        self.import_run(16)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(baseline.read_optional(self.prov), dict(self.provenance, verified=[dict(proof, run=r) for r in (15, 16)]))

    def test_empty_presets_survive_live_import_and_verification(self):
        self.path.unlink()
        del self.live["lint"]["presets"]
        self.golangci(mode="off")
        self.import_run(15)
        self.assertEqual(baseline.read_findings(self.root, self.path)["lint"]["presets"], [])
        baseline.write_json(self.producers, {self.harness: {"producer": PRODUCER}})
        self.assertEqual(self.golangci()["verified"], "equal")
        self.import_run(16)
        self.assertEqual(self.golangci()["reused"]["fromRun"], 15)

    def test_changed_destination_cannot_inherit_proof(self):
        self.golangci(mode="verify")
        baseline.write_json(self.prov, dict(self.provenance, run=14, verified=[]))
        self.import_run(15)
        self.assertFalse(baseline.read_optional(self.prov).get("verified"))

    def test_audit_rotates_by_run(self):
        def bucket(seed):
            return int(hashlib.sha256(f"{self.source['key']}:{seed}".encode()).hexdigest(), 16) % 100
        for selected in (True, False):
            seed = next(str(n) for n in range(1000) if (bucket(n) < 50) == selected)
            for _ in range(2):
                self.assertEqual(bool(self.golangci(pct="50", GITHUB_RUN_ID=seed).get("audited")), selected)

    def test_observed_disagreement_survives_redirected_import(self):
        self.live["lint"]["findings"].pop()
        status = self.golangci(pct="100")
        baseline.import_parity_dir(self.root, self.records, self.out / "report.md", 15, {},
                                   {"z": {self.repo: "abc"}})
        conflict = json.loads(next(self.root.glob("results/**/findings-conflicts.jsonl")).read_text())
        self.assertEqual(conflict["source"], self.source)
        self.assertEqual(conflict["difference"], status["difference"])
        self.assertEqual(self.lookup(), reuse.miss("quarantined"))

    def test_errors_and_failed_steps_quarantine_and_preserve_clean_side(self):
        original = self.path.read_bytes()
        self.live["lint"]["errors"] = ["missing output"]
        for run, field in ((15, "lint.hasErrors"), (16, "hasFailedStep")):
            status = self.golangci(mode="verify")
            self.assertEqual(status["verified"], "differs")
            self.assertEqual(status["difference"]["fields"], [field])
            self.import_run(run)
            self.assertEqual(self.path.read_bytes(), original)
            self.assertEqual(reuse.quarantine(self.root / "results"), {self.repo})
            if run == 15:
                (self.root / "results").rename(self.root / "previous")
                del self.live["lint"]["errors"]
                self.live["steps"][0]["exit"] = 2

    def test_bad_lfs_bytes_and_sizes_miss(self):
        self.store(baseline.read_findings(self.root, self.path), pointer=True)
        obj = next((self.root / ".git/lfs/objects").glob("*/*/*"))
        data = obj.read_bytes()
        obj.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
        self.assertEqual(self.lookup(), reuse.miss("lfs"))
        obj.write_bytes(data)
        self.path.write_text(self.path.read_text().replace(f"size {len(data)}", "size 1"))
        self.assertEqual(self.lookup(), reuse.miss("lfs"))
        with self.assertRaises(baseline.ImportError_):
            self.golangci(mode="off")
            self.import_run(15)

    def test_smudged_bytes_checked_against_head(self):
        self.store(baseline.read_findings(self.root, self.path), pointer=True)
        (self.root / ".git/HEAD").touch()
        pointer = self.path.read_bytes()
        self.store(self.live)
        git = self.tools / "git"
        git.write_text('#!/bin/sh\necho "$*" >> "$TOOLS/calls"\ncat "$TOOLS/pointer"\n')
        git.chmod(0o755)
        (self.tools / "pointer").write_bytes(pointer)
        self.assertEqual(self.golangci()["lookup"], reuse.miss("lfs"))
        self.assertIn(f"HEAD:{self.path.relative_to(self.root)}", self.calls.read_text())

    def test_lookup_validates_output_shape_and_typecheck_prefix(self):
        stored = baseline.read_findings(self.root, self.path)
        for parent, fields in (("", ["fmt", "steps", "overrides", "tools", "goVersion"]),
                               ("lint", ["exit", "findings", "formatterFindings", "presets"]),
                               ("fmt", ["exit", "changed", "diffSha256", "ran"])):
            for field in fields:
                for value in (None, {}):
                    with self.subTest(parent=parent, field=field, value=value):
                        candidate = json.loads(json.dumps(stored))
                        target = candidate[parent] if parent else candidate
                        if value is None:
                            del target[field]
                        else:
                            target[field] = value
                        self.store(candidate)
                        self.assertEqual(self.lookup()["status"], "miss")
        self.store(dict(stored, goVersion="go1.18.0"))
        self.assertEqual(self.lookup()["status"], "miss")
        stored["lint"]["findings"][0]["linter"] = "typecheck/compiler"
        self.store(stored)
        self.assertIn("typecheck", self.lookup()["reason"])

    def test_invalid_or_contradictory_status_is_local_and_import_fails_cleanly(self):
        status = self.golangci(pct="100")
        other = self.cell(side("o/other"))
        standalone = self.folder / "sides/golangci.status.json"
        cell = self.folder / "status.json"
        baseline.write_json(cell, dict(baseline.read_optional(cell), sides={"golangci": status}))
        for path, value in ((standalone, ""), (standalone, "[]"), (standalone, '{"class":"ok"}'),
                            (cell, '{"sides":{"golangci":null}}'), (self.side_path, '{"ci":[]}')):
            original = path.read_bytes()
            path.write_text(value)
            result = self.shadow("--tools", self.tools, check=False, mode="on")
            self.assertEqual(result.returncode, 1)
            report = baseline.read_optional(self.out / "reuse-shadow.json")
            self.assertEqual(report["totals"]["verificationErrors"], 1)
            self.assertEqual(len(report["repos"]), 2)
            self.assertIn("verificationError", report["repos"][0])
            path.write_bytes(original)
        other.rename(self.root / "other")
        standalone.write_text("{")
        with mock.patch.object(baseline, "vxc_tags", return_value={}), mock.patch("sys.stderr") as stderr:
            self.assertEqual(baseline.main(["--root", str(self.root), "--parity-dir", str(self.records), "--run-id", "15"]), 2)
        self.assertIn("golangci.status.json", str(stderr.write.call_args_list))
        standalone.unlink()
        self.side_path.unlink()
        self.assertEqual(self.shadow(check=False, mode="on").returncode, 1)

    def test_provenance_and_identity_rejected_before_fetch(self):
        self.store(self.live, pointer=True, missing=True)
        git = self.tools / "git"
        git.write_text('#!/bin/sh\necho "$*" >> "$TOOLS/calls"\nexit 1\n')
        git.chmod(0o755)
        for change in ({"producer": "f" * 64}, {"run": 0}, {"native": ""}, {}):
            baseline.write_json(self.prov, dict(self.provenance, **change))
            if not change:
                self.live["inputs"]["unidentified"] = ["tool"]
            self.assertEqual(self.golangci()["lookup"]["status"], "miss")
        self.assertNotIn("lfs", self.calls.read_text())

    def test_meta_checksum_and_invalid_audit_percent(self):
        for pct in ("-1", "101", "1.5"):
            self.assertEqual(self.golangci(pct=pct)["lookup"]["status"], "miss")
        baseline.write_json(self.tools / "META.json", dict(META, tag="tampered"))
        self.assertEqual(self.lookup(), reuse.miss("producer unknown"))

    def test_invalid_lookup_output_preserves_live_ci(self):
        (self.scripts / "parity_reuse.py").write_text('print("bad")\n')
        self.assertEqual(self.golangci()["class"], "ok")

    def test_reused_side_keeps_asymmetric_failure_visible(self):
        status = self.golangci()
        baseline.write_json(self.folder / "status.json",
                            {"repo": self.repo, "slug": "owner__repo", "infraFailed": True,
                             "sides": {"golangci": status, "vxc-migrate": {"class": "crash", "reason": "panic"}}})
        subprocess.run([HERE / "aggregate.sh", self.records, self.plan, self.out], check=True, capture_output=True,
                       env=dict(self.env, GITHUB_RUN_ID=""))
        self.assertIn("| owner/repo | ok (reused) | vxc-migrate | crash |", (self.out / "vs-baseline.md").read_text())

    @unittest.skipUnless(os.environ.get("VXACCEPT_BIN"), "set VXACCEPT_BIN to run real vxaccept compare and replay")
    def test_real_harness_replays_identical_verdicts_counts_failures_and_metadata(self):
        self.env.update(REAL_REPLAY="1", GITHUB_RUN_ID="", LABEL="replay")
        for name in ("known-differences.jsonl", "causes.jsonl"):
            (self.tools / "root/vxc/accept" / name).touch()
        self.run_cell("side", "vxc-migrate")
        self.run_cell("side", "vxc-readthrough")
        migrate = self.folder / "out/vxc-migrate.json"
        failed = baseline.read_optional(migrate)
        failed["lint"]["errors"] = ["missing output"]
        failed["lint"]["findings"][0]["linter"] = "typecheck/compiler"
        baseline.write_json(migrate, failed)

        def replay():
            self.run_cell("compare")
            result = subprocess.run([HERE / "aggregate.sh", self.records, self.plan, self.out],
                                    env=self.env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 1, result.stderr)
            return (baseline.read_optional(self.out / "summary.json"), (self.out / "report.md").read_text(),
                    [baseline.read_optional(p) for p in sorted(self.folder.glob("out/comparison-*.json"))])

        self.golangci(mode="off")
        original = replay()
        summary, _, comparisons = original
        self.assertEqual(len(comparisons), 2)
        self.assertEqual(summary["goVersion"], self.live["goVersion"])
        self.assertEqual(sum(h["failed"] for h in summary["headline"]), 1)
        self.assertEqual(sum(r["vxc"]["typecheckFindings"] for r in summary["repos"]), 1)
        self.assertEqual(self.golangci()["reused"], self.source)
        self.assertEqual(replay(), original)
        stored = baseline.read_findings(self.root, self.path)
        self.store({k: v for k, v in stored.items() if k != "fmt"})
        self.assertEqual(self.golangci()["lookup"]["status"], "miss")
        self.assertEqual(replay(), original)
        self.store(stored, pointer=True)
        obj = next((self.root / ".git/lfs/objects").glob("*/*/*"))
        stored["lint"]["findings"].pop()
        obj.write_bytes(baseline.gzip_bytes(json.dumps(stored).encode()))
        self.assertEqual(self.golangci()["lookup"], reuse.miss("lfs"))
        self.assertEqual(replay(), original)

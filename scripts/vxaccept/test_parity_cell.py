"""Exercise cell lookup, comparison, verification and import with an offline tools directory."""
import hashlib
import json
import os
import shutil
import subprocess
import sys

import baseline_import as baseline
import parity_reuse as reuse
from test_parity_reuse import HARNESS, HERE, META, PRODUCER, ParityFixture, side


class ParityCell(ParityFixture):
    def setUp(self):
        super().setUp()
        self.tools = self.root / "tools"
        self.scripts = self.root / "scripts/vxaccept"
        self.scripts.mkdir(parents=True)
        for name in ("parity_reuse.py", "cell.sh", "baseline_import.py"):
            shutil.copy(HERE / name, self.scripts)
        self.live = dict(side(), steps=[{"name": "lint", "exit": 1, "wallMs": 4300}])
        self.repo = self.live["repo"]
        self.live["inputs"].update(commit="abc", mode="golangci")
        self.folder = self.cell(self.live)
        self.side_path = self.folder / "out/golangci.json"
        self.side_path.unlink()
        self.store(self.live)
        self.prov = self.findings / "owner__repo.provenance.json"
        self.provenance = {"repo": self.repo, "run": 10, "harness": HARNESS, "producer": PRODUCER}
        baseline.write_json(self.prov, self.provenance)
        baseline.write_json(self.tools / "META.json", META)
        baseline.write_lines(self.tools / "root/vxc/accept/repos.jsonl", [{"repo": self.repo, "commit": "abc"}])
        self.binary = self.tools / "vxaccept"
        self.binary.write_text("""#!/bin/bash
set -eu
echo "$1 ${ACCEPT_SIDE:-}" >> "$TOOLS/calls"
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
                              ("sudo", "exit 1"), ("sleep", "exit 0")):
            path = self.tools / name
            path.write_text("#!/bin/sh\n" + command + "\n")
            path.chmod(0o755)
        self.harness = hashlib.sha256(self.binary.read_bytes()).hexdigest()
        (self.tools / "SHA256SUMS").write_text(f"{self.harness}  vxaccept\n")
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
                                 "--stored", self.root / "candidate"], check=True, capture_output=True)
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
        self.store(dict(self.live, ci={"class": "timeout"}))
        self.assertEqual(self.lookup(), reuse.miss("stored not eligible: ci.class is timeout"))
        baseline.write_lines(self.root / "results/other/go/set/runs/2/findings-conflicts.jsonl", [{"repo": self.repo}])
        self.assertEqual(self.lookup(), reuse.miss("quarantined"))

    def test_lookup_never_searches_another_folder(self):
        header = self.folder / "header.txt"
        header.write_text("go version go1.28.0 linux/amd64\n")
        self.assertEqual(self.lookup(), reuse.miss("no stored side"))
        header.unlink()
        tool = self.live["inputs"]["tools"][0]
        version = tool["version"]
        tool["version"] = "golangci-lint has version 2.16.0"
        self.assertEqual(self.lookup(), reuse.miss("no stored side"))
        tool["version"] = version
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
        next((self.root / ".git/lfs/objects").glob("*/*/*")).rename(self.tools / "object")
        git = self.tools / "git"
        git.write_text('#!/bin/bash\nset -eu\necho "$*" >> "$TOOLS/calls"\ncp "$TOOLS/object" "${3#--include=}"\n')
        git.chmod(0o755)
        status = self.golangci()
        self.assertEqual(status["reused"], self.source)
        self.assertNotIn("wallS", status)
        self.assertEqual(self.calls.read_text().splitlines(),
                         ["inputs golangci", f"lfs pull --include={path.relative_to(self.root)}"])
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
        result = self.shadow("--tools", self.tools)
        self.assertIn("::error::", result.stdout)
        self.assertIn("lint.findings", (self.out / "report.md").read_text())
        self.assertEqual(baseline.read_optional(self.out / "reuse-shadow.json")["totals"]["verified"], 1)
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
                if (int(reuse.key(self.live, PRODUCER), 16) % 100 < 10) == selected:
                    break
            stored = dict(self.live, inputs=dict(self.live["inputs"], harness=HARNESS))
            self.store(stored)
            for salt in ("one", "two"):
                self.live["inputs"]["digest"] = salt
                status = self.golangci(pct="")
                self.assertEqual(bool(status.get("audited")), selected)
                self.assertEqual("reused" in status, not selected)

    def test_audit_selection_and_failure_quarantine(self):
        bucket = int(self.source["key"], 16) % 100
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

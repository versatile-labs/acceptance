import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from bench_assets import ROOTS, materialize, read_manifest


class Seeds(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.tree = self.base / "tree"
        self.seed = self.base / "seed"
        self.tree.mkdir()
        self.repo = "fatedier/frp"
        self.roots = ROOTS[self.repo]
        self.names = [root + "/index.html" for root in self.roots]
        self.git("init", "-q")
        (self.tree / ".gitignore").write_text("".join("/" + p + "/\n" for p in self.roots))
        self.git("add", ".gitignore")
        self.git("-c", "commit.gpgsign=false", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "test seed")
        self.pin = self.git("rev-parse", "HEAD").decode().strip()
        self.items = {}
        for path in self.names:
            file = self.seed / "assets" / path
            file.parent.mkdir(parents=True)
            file.write_bytes(path.encode())
            self.items[path] = hashlib.sha256(path.encode()).hexdigest()

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.tree)

    def freeze(self, raw=None):
        raw = json.dumps(self.items).encode() if raw is None else raw
        (self.seed / "assets.json").write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def test_both_runs_get_same_ignored_bytes_and_detect_post_run_change(self):
        sha = self.freeze()
        self.assertEqual(materialize("install", self.tree, self.seed, sha, self.repo, self.pin), 2)
        self.assertEqual(self.git("status", "--porcelain"), b"")
        self.assertEqual(materialize("verify", self.tree, self.seed, sha, self.repo, self.pin), 2)
        with self.assertRaisesRegex(ValueError, "replace"):
            materialize("install", self.tree, self.seed, sha, self.repo, self.pin)
        (self.tree / self.names[0]).write_text("changed")
        with self.assertRaisesRegex(ValueError, "bench asset content differs"):
            materialize("verify", self.tree, self.seed, sha, self.repo, self.pin)

    def test_rejects_mismatched_pin_archive_digest_and_unsafe_paths(self):
        sha = self.freeze()
        with self.assertRaisesRegex(ValueError, "frozen repository"):
            materialize("install", self.tree, self.seed, sha, self.repo, "0"*40)
        with self.assertRaisesRegex(ValueError, "manifest digest"):
            read_manifest(self.seed, "0"*64, self.repo)
        sha = self.freeze(b'{"dup":"x","dup":"x"}')
        with self.assertRaisesRegex(ValueError, "duplicate"):
            read_manifest(self.seed, sha, self.repo)
        self.items[self.roots[0] + "/../not-an-asset"] = "0"*64
        with self.assertRaisesRegex(ValueError, "unqualified"):
            read_manifest(self.seed, self.freeze(), self.repo)

    def test_extra_and_malformed_asset_bytes_stop_before_copy(self):
        sha = self.freeze()
        side = self.seed / "assets" / self.names[0]
        extra = side.with_name("extra.js")
        extra.write_bytes(b"x")
        with self.assertRaisesRegex(ValueError, "missing or extra"):
            materialize("install", self.tree, self.seed, sha, self.repo, self.pin)
        extra.unlink()
        side.write_bytes(b"under-edited")
        with self.assertRaisesRegex(ValueError, "asset content differs"):
            materialize("install", self.tree, self.seed, sha, self.repo, self.pin)
        self.assertFalse((self.tree / self.roots[0]).exists())

    def test_aggregate_requires_plan_digest_and_final_verified_count(self):
        spec = importlib.util.spec_from_file_location("aggregate", Path(__file__).with_name("bench-aggregate.py"))
        aggregate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(aggregate)
        manifest = self.freeze()
        packet = {"packages": [{"name": "work"}], "configSha256": "1"*64, "assetsManifestSha256": manifest}
        raw = json.dumps(packet).encode()
        record = {"cold": {"status": "ok"}, "prep": {"editFile": "a.go", "editSha256": "2"*64,
                  "configSha256": "1"*64, "workloadSha256": hashlib.sha256(raw).hexdigest()}}
        (self.seed / "workload.json").write_bytes(raw)
        count = self.seed / "verified-assets-count.txt"
        count.write_text("2")
        self.assertEqual(aggregate.read_workload(record, self.seed, manifest), "")
        self.assertIn("differs from benchmark plan", aggregate.read_workload(record, self.seed))
        self.assertIn("differs from benchmark plan", aggregate.read_workload(record, self.seed, "9"*64))
        count.write_text("1")
        self.assertIn("does not match", aggregate.read_workload(record, self.seed, manifest))

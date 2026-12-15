import gzip
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

import baseline_import


def git(root, *args):
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True)


class ReadFindings(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q")
        self.path = self.root / "findings/a.json.gz"
        self.path.parent.mkdir()
        self.path.write_bytes(gzip.compress(json.dumps({"run": 1}).encode()))
        git(self.root, "add", "-A")
        git(self.root, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-qm", "x")

    def tearDown(self):
        self.tmp.cleanup()

    def test_committed_file_reads(self):
        self.assertEqual(baseline_import.read_findings(self.root, self.path), {"run": 1})

    def test_uncommitted_rewrite_reads_the_new_bytes(self):
        self.path.write_bytes(gzip.compress(json.dumps({"run": 2}).encode()))
        os.utime(self.path, (1, 1))
        self.assertEqual(baseline_import.read_findings(self.root, self.path), {"run": 2})

    def test_new_file_reads(self):
        other = self.root / "findings/b.json.gz"
        other.write_bytes(gzip.compress(json.dumps({"run": 3}).encode()))
        self.assertEqual(baseline_import.read_findings(self.root, other), {"run": 3})


if __name__ == "__main__":
    unittest.main()

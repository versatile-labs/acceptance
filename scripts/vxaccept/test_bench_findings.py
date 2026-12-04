"""Tests for the diagnostic fingerprint serialized by bench.sh."""

import json
import tempfile
import unittest
from pathlib import Path

from bench_findings import parse_findings


class BenchFindings(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.raw = Path(self.temp.name) / "raw.json"

    def parse(self, tool, payload, root="/runner/a/repo"):
        self.raw.write_text(json.dumps(payload), encoding="utf-8")
        return parse_findings(self.raw, tool, root + "/nested", [("REPO", root)])

    def test_aliases_paths_and_order_are_normalized(self):
        old = {
            "Pos": {"Filename": "/runner/a/repo/nested/a.go", "Line": 3, "Column": 1},
            "FromLinter": "gochecknoinits", "Text": "see /runner/a/repo/nested/a.go:3",
        }
        new = {"file": "./a.go", "line": 3, "col": 1, "rule": "no-init",
               "message": "see /runner/b/repo/nested/a.go:3"}
        left = self.parse("golangci", {"Issues": [old, old | {"Text": "another message"}]})
        right = self.parse("vxc", [new | {"message": "another message"}, new], "/runner/b/repo")
        self.assertEqual(left["findingsFingerprintVersion"], 1)
        self.assertTrue(left["jsonValid"] and right["jsonValid"])
        self.assertEqual(left["findingsSha256"], right["findingsSha256"])

    def test_keeps_semantic_differences_and_multiplicity(self):
        issue = {"file": "a.go", "line": 3, "col": 1, "rule": "no-init", "message": "don't use init function"}
        baseline = self.parse("vxc", [issue])["findingsSha256"]
        for key, changed in (("line", 4), ("col", 2), ("file", "b.go"),
                             ("rule", "forbidigo"), ("message", "different message")):
            with self.subTest(key=key):
                self.assertNotEqual(baseline, self.parse("vxc", [issue | {key: changed}])["findingsSha256"])
        self.assertNotEqual(baseline, self.parse("vxc", [issue, issue])["findingsSha256"])

    def test_real_empty_output_is_valid_but_malformed_output_is_not(self):
        base = self.parse("golangci", {"Issues": None})
        self.assertTrue(base["jsonValid"])
        self.assertEqual(base["findingsSha256"], self.parse("vxc", None)["findingsSha256"])
        for tool, payload in (("golangci", {}), ("golangci", {"Issues": {}}),
                              ("golangci", {"Issues": [None]}), ("vxc", [{}])):
            with self.subTest(tool=tool, payload=payload):
                invalid = self.parse(tool, payload)
                self.assertFalse(invalid["jsonValid"])
                self.assertIsNone(invalid["findingsSha256"])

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

    def parse_staticcheck(self, lines, root="/runner/a/repo"):
        self.raw.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
        return parse_findings(self.raw, "staticcheck", root + "/nested", [("REPO", root)])

    def test_standalone_staticcheck_matches_golangci_text_and_paths(self):
        golangci = {"Pos": {"Filename": "/runner/a/repo/nested/a.go", "Line": 3, "Column": 1},
                    "FromLinter": "staticcheck", "Text": "SA1019: x is deprecated"}
        line = {"code": "SA1019", "severity": "error", "message": "x is deprecated",
                "location": {"file": "/runner/b/repo/nested/a.go", "line": 3, "column": 1},
                "end": {"file": "/runner/b/repo/nested/a.go", "line": 3, "column": 2}}
        left = self.parse("golangci", {"Issues": [golangci]})
        right = self.parse_staticcheck([line], "/runner/b/repo")
        self.assertEqual(left["findingsSha256"], right["findingsSha256"])
        self.assertEqual(right["byLinter"], {"staticcheck": 1})

    def test_standalone_staticcheck_empty_output_is_valid_and_a_load_error_is_a_typecheck_finding(self):
        self.raw.write_text("", encoding="utf-8")
        empty = parse_findings(self.raw, "staticcheck", "/runner/a/repo", [("REPO", "/runner/a/repo")])
        self.assertTrue(empty["jsonValid"])
        self.assertEqual(empty["totalFindings"], 0)
        broken = self.parse_staticcheck([{"code": "compile", "severity": "error", "message": "pattern ./...: no modules",
                                          "location": {"file": "", "line": 0, "column": 0}}])
        self.assertEqual(broken["byLinter"], {"typecheck": 1})
        self.raw.write_text("not json\n", encoding="utf-8")
        self.assertFalse(parse_findings(self.raw, "staticcheck", "/runner/a/repo", [])["jsonValid"])

    def test_standalone_govet_and_revive_match_golangci_text_and_paths(self):
        vet = {"Pos": {"Filename": "/runner/a/repo/nested/a.go", "Line": 3, "Column": 1},
               "FromLinter": "govet", "Text": "printf: non-constant format string in call to fmt.Printf"}
        self.raw.write_text(
            "# example.com/p\n" + json.dumps({"example.com/p": {"printf": [
                {"posn": "/runner/b/repo/nested/a.go:3:1", "message": "non-constant format string in call to fmt.Printf"}] * 2}}, indent=1)
            + "\n# example.com/q\n{}\n", encoding="utf-8")
        right = parse_findings(self.raw, "govet", "/runner/b/repo/nested", [("REPO", "/runner/b/repo")])
        self.assertEqual(self.parse("golangci", {"Issues": [vet]})["findingsSha256"], right["findingsSha256"])
        self.assertEqual(right["byLinter"], {"govet": 1})
        self.raw.write_text("", encoding="utf-8")
        self.assertEqual(parse_findings(self.raw, "govet", "/runner/a/repo", [])["totalFindings"], 0)
        self.raw.write_text("vet: broken\n", encoding="utf-8")
        self.assertFalse(parse_findings(self.raw, "govet", "/runner/a/repo", [])["jsonValid"])
        rev = {"Pos": {"Filename": "/runner/a/repo/nested/a.go", "Line": 7, "Column": 2},
               "FromLinter": "revive", "Text": "exported: exported function F should have comment or be unexported"}
        item = {"Severity": "warning", "Failure": "exported function F should have comment or be unexported",
                "RuleName": "exported", "Category": "comments", "Confidence": 1,
                "Position": {"Start": {"Filename": "a.go", "Offset": 9, "Line": 7, "Column": 2}, "End": {}}}
        self.assertEqual(self.parse("golangci", {"Issues": [rev]})["findingsSha256"], self.parse("revive", [item])["findingsSha256"])
        self.assertEqual(self.parse("revive", None)["totalFindings"], 0)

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

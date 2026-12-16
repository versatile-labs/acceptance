"""Regression tests for source identity in the archived Go package graph."""
import importlib.util
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest


spec = importlib.util.spec_from_file_location("workload", Path(__file__).with_name("bench-workload.py"))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class Workload(unittest.TestCase):
    def test_generated_test_file_retains_content_identity_not_cache_root(self):
        a, b = Path("/wave/a/cache"), Path("/wave/b/cache")
        path = Path("01/0123456789-d")
        x = module.canonical_path(str(a / path), [("GOCACHE", a)])
        y = module.canonical_path(str(b / path), [("GOCACHE", b)])
        self.assertEqual(x, y)
        self.assertEqual(x, "<GOCACHE>/01/0123456789-d")
        self.assertNotEqual(x, module.canonical_path(str(b / "01/another-d"), [("GOCACHE", b)]))

    def freeze_fixture(self, root, content, **fields):
        root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        (root / "main.go").write_text("package example\n")
        (root / ".gitignore").write_text("dist/\n")
        subprocess.run(["git", "add", "main.go", ".gitignore"], cwd=root, check=True)
        (root / "dist").mkdir()
        (root / "dist" / "index.html").write_bytes(content)
        package_file = root / "package-graph.json"
        package_file.write_text(json.dumps(dict(Dir=str(root), ImportPath="example.test/module",
                                               GoFiles=["main.go"], EmbedFiles=["dist/index.html"], **fields)))
        env_file = root / "go-env.json"
        env_file.write_text("{}")
        return module.freeze(root, package_file, env_file, "same-config", False)

    def test_preflight_status_fields_leave_workload_and_edit_unchanged(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            plain = self.freeze_fixture(root / "plain", b"same asset")
            checked = self.freeze_fixture(root / "checked", b"same asset", Error=None, DepsErrors=[], Incomplete=False)
            self.assertEqual(plain, checked)

    def test_ignored_embed_bytes_are_part_of_the_frozen_workload(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            a, edit_a = self.freeze_fixture(root / "a", b"first asset")
            b, edit_b = self.freeze_fixture(root / "b", b"second asset")
            self.assertEqual(edit_a, edit_b)
            self.assertNotEqual(a, b)

    def test_content_fingerprint_does_not_include_absolute_workspace_path(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            (root / "1-golangci-main").mkdir()
            a, _ = self.freeze_fixture(root / "1-golangci-main/repo", b"same asset")
            b, _ = self.freeze_fixture(root / "tree", b"same asset")
            self.assertEqual(a, b)
            self.assertEqual(a["packages"][0]["files"]["EmbedFiles"], ["dist/index.html"])
            self.assertNotIn(str(root), json.dumps(a))

    def test_only_known_root_is_relocated(self):
        path = "/wave/a/cache-elsewhere/generated.go"
        self.assertEqual(module.canonical_path(path, [("GOCACHE", Path("/wave/a/cache"))]), path)
        self.assertEqual(module.canonical_path("ordinary.go", []), "ordinary.go")

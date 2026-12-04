"""Freeze the compiled Go package graph and choose a tracked source for the edit."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def packages(text):
    decoder = json.JSONDecoder()
    whitespace = re.compile(r"\s*")
    pos = 0
    while (pos := whitespace.match(text, pos).end()) < len(text):
        package, pos = decoder.raw_decode(text, pos)
        yield package


def canonical_path(name, roots):
    if not name or not Path(name).is_absolute():
        return name
    path = Path(os.path.normpath(name))
    for role, root in roots:
        if path.is_relative_to(root):
            return f"<{role}>/{path.relative_to(root).as_posix()}"
    return name


def freeze(root, package_file, go_env, config, tests):
    tracked = set(subprocess.check_output(
        ["git", "ls-files", "-z", "--", "*.go"], cwd=root
    ).decode().split("\0"))
    roots = [("REPO", root)]
    for role in ("GOCACHE", "GOMODCACHE"):
        if value := os.environ.get(role):
            roots.append((role, Path(value)))
    roots.sort(key=lambda x: len(x[1].parts), reverse=True)
    editable = set()
    content = {}
    graph = []
    for package in packages(package_file.read_text()):
        directory = Path(package["Dir"])
        rel = directory.relative_to(root) if directory.is_relative_to(root) else None
        fields = ("GoFiles", "CgoFiles", "CFiles", "CXXFiles", "MFiles", "HFiles", "FFiles",
                  "SFiles", "SwigFiles", "SwigCXXFiles", "SysoFiles", "EmbedFiles")
        if tests:
            fields += ("TestGoFiles", "XTestGoFiles", "TestEmbedFiles", "XTestEmbedFiles")
        files = {key: sorted(canonical_path(name, roots) for name in (package.get(key) or ()))
                 for key in fields}
        if rel is not None:
            for field in fields:
                for name in package.get(field) or ():
                    path = Path(os.path.normpath(directory / name))
                    if not path.is_relative_to(root):
                        continue
                    local = path.relative_to(root).as_posix()
                    if local not in content:
                        if not path.resolve().is_relative_to(root):
                            raise ValueError(f"compiled input escapes the workload root: {local}")
                        with path.open("rb") as stream:
                            content[local] = hashlib.file_digest(stream, "sha256").hexdigest()
        module = package.get("Module") or {}
        replacement = module.get("Replace") or {}
        graph.append({
            "importPath": package["ImportPath"], "files": files,
            "dir": rel.as_posix() if rel is not None else None,
            "imports": sorted(package.get("Imports") or ()),
            "importMap": package.get("ImportMap") or {},
            "module": [module.get("Path"), module.get("Version"), canonical_path(replacement.get("Path"), roots), replacement.get("Version")],
            "forTest": package.get("ForTest"), "depOnly": bool(package.get("DepOnly")),
        })
        if rel is None or package.get("DepOnly") or package.get("ForTest") or package["ImportPath"].endswith(".test"):
            continue
        for name in files["GoFiles"]:
            path = rel / name
            if (path.as_posix() not in tracked or (root / path).is_symlink()
                    or set(path.parts) & {"vendor", "testdata", "third_party", "node_modules"}):
                continue
            if not re.search(rb"(?mi)^//.*(?:code generated|do not edit)", (root / path).read_bytes()):
                editable.add(path.as_posix())
    if not graph or not editable:
        raise ValueError("no editable compiled Go sources")
    graph.sort(key=lambda p: json.dumps(p, sort_keys=True))
    return {"packages": graph, "go": json.loads(go_env.read_text()), "configSha256": config,
            "localFileSha256": content}, sorted(editable)[-1]


if __name__ == "__main__":
    base, package_file, go_env, out, edit_file = map(Path, sys.argv[1:6])
    work, edit = freeze(base.resolve(), package_file, go_env, sys.argv[6], sys.argv[7] == "true")
    if len(sys.argv) == 9:
        work["assetsManifestSha256"] = sys.argv[8]
    out.write_text(json.dumps(work, sort_keys=True, separators=(",", ":")) + "\n")
    edit_file.write_text(edit + "\n")

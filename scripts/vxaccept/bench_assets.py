"""Validate and materialize frozen, Git-ignored embed assets outside timing."""

import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys


ROOTS = {
    "binwiederhier/ntfy": ("server/docs", "server/site"),
    "fatedier/frp": ("web/frpc/dist", "web/frps/dist"),
}


def unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate manifest entry: {key}")
        out[key] = value
    return out


def paths_beneath(root, rel):
    path = root
    for piece in PurePosixPath(rel).parts:
        path /= piece
        if path.is_symlink():
            raise ValueError(f"symlink in frozen asset: {rel}")
    return path


def digest(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_manifest(case, expected, repo):
    roots = ROOTS.get(repo)
    if not roots:
        raise ValueError(f"no generated asset allowlist for {repo}")
    manifest_file = case / "assets.json"
    raw = manifest_file.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("manifest digest differs from the frozen plan")
    items = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(items, dict) or not items:
        raise ValueError("empty or malformed generated asset manifest")
    for name, sha in items.items():
        if (not isinstance(name, str) or PurePosixPath(name).as_posix() != name
                or name.startswith("/") or ".." in PurePosixPath(name).parts
                or any(ch in name for ch in "\n\r\0")
                or not any(name.startswith(r + "/") for r in roots)
                or not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{64}", sha)):
            raise ValueError(f"unqualified generated path or digest: {name!r}")
    if any(not any(n.startswith(root + "/") for n in items) for root in roots):
        raise ValueError("a required embed directory is absent from the manifest")
    return tuple(roots), items


def inventory(root, roots):
    all_names = set()
    for rel in roots:
        start = paths_beneath(root, rel)
        if not start.is_dir():
            raise ValueError(f"missing embed directory: {rel}")
        for p in start.rglob("*"):
            if p.is_symlink() or not (p.is_file() or p.is_dir()):
                raise ValueError(f"non-regular asset path: {p.relative_to(root)}")
            if p.is_file():
                all_names.add(p.relative_to(root).as_posix())
    return all_names


def materialize(mode, tree, case, expected, repo, pin):
    tree, case = map(Path.resolve, (tree, case))
    if subprocess.check_output(["git", "-C", str(tree), "rev-parse", "HEAD"], text=True).strip() != pin:
        raise ValueError("materialization must target the frozen repository commit")
    roots, items = read_manifest(case, expected, repo)
    if mode == "install":
        source = paths_beneath(case, "assets")
        if inventory(source, roots) != set(items):
            raise ValueError("prepared archive contains missing or extra asset files")
        if any(paths_beneath(tree, rel).exists() for rel in roots):
            raise ValueError("assets would replace the checked-out files")
        for name, sha in items.items():
            if digest(paths_beneath(source, name)) != sha:
                raise ValueError(f"prepared asset content differs: {name}")
        encoded = b"".join(n.encode() + b"\0" for n in sorted(items))
        ignored = subprocess.check_output(
            ["git", "-C", str(tree), "check-ignore", "-z", "--stdin"], input=encoded)
        if ignored != encoded:
            raise ValueError("prepared assets are not all ignored by Git")
        for rel in roots:
            out = paths_beneath(tree, rel)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source / rel, out)
    elif mode != "verify":
        raise ValueError(f"unknown asset operation: {mode}")
    if inventory(tree, roots) != set(items):
        raise ValueError("bench tree contains missing or extra assets")
    for name, sha in items.items():
        if digest(paths_beneath(tree, name)) != sha:
            raise ValueError(f"bench asset content differs: {name}")
    return len(items)


if __name__ == "__main__":
    mode, tree, case, expected, repo, pin = sys.argv[1:]
    try:
        print(materialize(mode, Path(tree), Path(case), expected, repo, pin))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(str(exc))

#!/usr/bin/env python3
"""Lists the findings of a standalone staticcheck run that sit next to a //nolint directive.

golangci-lint honours //nolint comments; standalone staticcheck only honours //lint:ignore. A finding that standalone
staticcheck reports and golangci-lint does not is therefore explained, most of the time, by a nolint comment on its line,
on one of the two lines above it, or before the package clause. This is an informational approximation (golangci-lint
also lets a directive on a declaration cover the whole declaration), computed after the timed run.

Usage: bench-nolint-near.py <findings .json.gz of the run> <repository root> <output .json>
Writes [[file, line, check], ...] with file relative to the repository root.
"""

import gzip
import json
import re
import sys
from pathlib import Path

NOLINT = re.compile(r"//\s*nolint\b")


def main():
    archive, root, out = sys.argv[1:4]
    root = Path(root)
    with gzip.open(archive, "rt", encoding="ascii") as stream:
        rows = json.load(stream)
    cache = {}
    near = []
    for file, line, _col, _rule, message in rows:
        if not file.startswith("<REPO>/"):
            continue
        rel = file[len("<REPO>/"):]
        if rel not in cache:
            try:
                cache[rel] = (root / rel).read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                cache[rel] = None
        lines = cache[rel]
        if not lines or line < 1:
            continue
        package_line = next((i for i, text in enumerate(lines, 1) if text.startswith("package ")), 0)
        window = lines[max(0, line - 3):min(len(lines), line)]
        header = lines[:package_line - 1] if package_line else []
        if any(NOLINT.search(text) for text in window) or any(NOLINT.search(text) for text in header):
            near.append([rel, line, message.split(":", 1)[0]])
    Path(out).write_text(json.dumps(sorted(near)) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
